"""Claude MCP Bridge - Blender add-on.

Opens a localhost TCP server that the substance-blender MCP server talks to.
Commands arrive on a background thread and are executed on Blender's main
thread through bpy.app.timers, because bpy is not thread-safe.
"""

bl_info = {
    "name": "Claude MCP Bridge",
    "author": "substance-blender-mcp",
    "version": (1, 0, 0),
    "blender": (3, 6, 0),
    "location": "3D View > Sidebar (N) > Claude MCP",
    "description": "Lets Claude control Blender and exchange assets with Substance 3D Painter",
    "category": "Interface",
}

import contextlib
import io
import json
import os
import queue
import socket
import threading
import traceback

import bpy

DEFAULT_PORT = 9876
REQUEST_TIMEOUT = 300.0


# --------------------------------------------------------------------------- #
# Socket server (same design as the Painter plugin)
# --------------------------------------------------------------------------- #


class BridgeServer:
    def __init__(self, host, port, dispatch):
        self.host = host
        self.port = port
        self._dispatch = dispatch
        self._jobs = queue.Queue()
        self._sock = None
        self._running = False

    @property
    def running(self):
        return self._running

    def start(self):
        if self._running:
            return
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        sock.bind((self.host, self.port))
        sock.listen(5)
        sock.settimeout(1.0)
        self._sock = sock
        self._running = True
        threading.Thread(target=self._accept_loop, daemon=True).start()

    def stop(self):
        self._running = False
        if self._sock is not None:
            try:
                self._sock.close()
            except OSError:
                pass
            self._sock = None

    def _accept_loop(self):
        while self._running:
            try:
                conn, _ = self._sock.accept()
            except socket.timeout:
                continue
            except OSError:
                break
            threading.Thread(target=self._serve, args=(conn,), daemon=True).start()

    def _serve(self, conn):
        with conn:
            buf = b""
            while self._running:
                try:
                    chunk = conn.recv(1 << 16)
                except OSError:
                    return
                if not chunk:
                    return
                buf += chunk
                while b"\n" in buf:
                    line, buf = buf.split(b"\n", 1)
                    if line.strip():
                        conn.sendall((json.dumps(self._submit(line), default=str) + "\n").encode())

    def _submit(self, line):
        try:
            request = json.loads(line.decode("utf-8"))
        except ValueError as exc:
            return {"status": "error", "message": "Invalid JSON: %s" % exc}
        job = {"request": request, "done": threading.Event(), "response": None}
        self._jobs.put(job)
        if not job["done"].wait(REQUEST_TIMEOUT):
            return {"status": "error", "message": "Timed out waiting for Blender's main thread"}
        return job["response"]

    def process_jobs(self):
        """Run queued commands. Must be called on the main thread."""
        while True:
            try:
                job = self._jobs.get_nowait()
            except queue.Empty:
                return
            request = job["request"]
            try:
                result = self._dispatch(request.get("command"), request.get("params") or {})
                job["response"] = {"status": "ok", "result": result}
            except Exception as exc:  # report every failure back to Claude
                job["response"] = {
                    "status": "error",
                    "message": "%s: %s" % (type(exc).__name__, exc),
                    "traceback": traceback.format_exc(),
                }
            job["done"].set()


# --------------------------------------------------------------------------- #
# Commands
# --------------------------------------------------------------------------- #


def _get_object(name):
    obj = bpy.data.objects.get(name)
    if obj is None:
        raise ValueError("No object named '%s'" % name)
    return obj


def _vec(v):
    return [round(x, 5) for x in v]


def cmd_get_scene_info(params):
    scene = bpy.context.scene
    objects = []
    for obj in scene.objects:
        objects.append(
            {
                "name": obj.name,
                "type": obj.type,
                "location": _vec(obj.location),
                "visible": obj.visible_get(),
                "materials": [s.material.name for s in obj.material_slots if s.material],
            }
        )
    return {
        "blender_version": bpy.app.version_string,
        "file": bpy.data.filepath or None,
        "scene": scene.name,
        "frame": scene.frame_current,
        "render_engine": scene.render.engine,
        "active_object": bpy.context.view_layer.objects.active.name
        if bpy.context.view_layer.objects.active
        else None,
        "object_count": len(objects),
        "objects": objects,
    }


def cmd_get_object_info(params):
    obj = _get_object(params["name"])
    info = {
        "name": obj.name,
        "type": obj.type,
        "location": _vec(obj.location),
        "rotation_euler": _vec(obj.rotation_euler),
        "scale": _vec(obj.scale),
        "dimensions": _vec(obj.dimensions),
        "parent": obj.parent.name if obj.parent else None,
        "modifiers": [{"name": m.name, "type": m.type} for m in obj.modifiers],
        "materials": [s.material.name if s.material else None for s in obj.material_slots],
        "uv_layers": [],
    }
    if obj.type == "MESH":
        mesh = obj.data
        info.update(
            {
                "vertices": len(mesh.vertices),
                "edges": len(mesh.edges),
                "faces": len(mesh.polygons),
                "uv_layers": [uv.name for uv in mesh.uv_layers],
            }
        )
    return info


def cmd_execute_python(params):
    namespace = {"bpy": bpy, "__name__": "__claude__"}
    out = io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
        exec(compile(params["code"], "<claude>", "exec"), namespace)
    response = {"output": out.getvalue()}
    if "result" in namespace:
        try:
            json.dumps(namespace["result"])
            response["result"] = namespace["result"]
        except (TypeError, ValueError):
            response["result"] = repr(namespace["result"])
    return response


def _make_only_selected(obj):
    if bpy.context.view_layer.objects.active and bpy.context.object and bpy.context.object.mode != "OBJECT":
        bpy.ops.object.mode_set(mode="OBJECT")
    for other in bpy.context.view_layer.objects:
        other.select_set(False)
    obj.hide_set(False)
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj


def cmd_uv_unwrap(params):
    obj = _get_object(params["name"])
    if obj.type != "MESH":
        raise ValueError("'%s' is not a mesh" % obj.name)
    import math

    _make_only_selected(obj)
    bpy.ops.object.mode_set(mode="EDIT")
    try:
        bpy.ops.mesh.select_all(action="SELECT")
        bpy.ops.uv.smart_project(
            angle_limit=math.radians(float(params.get("angle_limit", 66.0))),
            island_margin=float(params.get("island_margin", 0.02)),
        )
    finally:
        bpy.ops.object.mode_set(mode="OBJECT")
    return {"name": obj.name, "uv_layers": [uv.name for uv in obj.data.uv_layers]}


def cmd_export_object(params):
    obj = _get_object(params["name"])
    filepath = os.path.abspath(os.path.expanduser(params["filepath"]))
    fmt = params.get("format", "fbx").lower()
    apply_modifiers = bool(params.get("apply_modifiers", True))
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    _make_only_selected(obj)

    if fmt == "fbx":
        bpy.ops.export_scene.fbx(
            filepath=filepath,
            use_selection=True,
            use_mesh_modifiers=apply_modifiers,
            mesh_smooth_type="FACE",
            add_leaf_bones=False,
            path_mode="AUTO",
        )
    elif fmt == "obj":
        if hasattr(bpy.ops.wm, "obj_export"):
            bpy.ops.wm.obj_export(
                filepath=filepath,
                export_selected_objects=True,
                apply_modifiers=apply_modifiers,
            )
        else:
            bpy.ops.export_scene.obj(
                filepath=filepath, use_selection=True, use_mesh_modifiers=apply_modifiers
            )
    elif fmt in ("glb", "gltf"):
        bpy.ops.export_scene.gltf(
            filepath=filepath,
            use_selection=True,
            export_apply=apply_modifiers,
            export_format="GLB" if fmt == "glb" else "GLTF_SEPARATE",
        )
    else:
        raise ValueError("Unsupported format '%s' (use fbx, obj or glb)" % fmt)

    if not os.path.exists(filepath):
        raise RuntimeError("Export reported success but %s was not written" % filepath)
    return {"filepath": filepath, "format": fmt, "bytes": os.path.getsize(filepath)}


# Texture file suffix -> channel. Longest suffixes are tested first.
_CHANNEL_ALIASES = {
    "base_color": ["basecolor", "base_color", "albedo", "diffuse", "color"],
    "metallic": ["metallic", "metalness", "metal"],
    "roughness": ["roughness", "rough"],
    "normal": ["normal_opengl", "normalgl", "normal_directx", "normaldx", "normal", "nrm"],
    "height": ["height", "displacement", "disp"],
    "emissive": ["emissive", "emission"],
    "opacity": ["opacity", "alpha"],
    "ao": ["mixed_ao", "ambientocclusion", "ambient_occlusion", "occlusion", "ao"],
}
_SUFFIXES = sorted(
    ((alias, ch) for ch, aliases in _CHANNEL_ALIASES.items() for alias in aliases),
    key=lambda pair: -len(pair[0]),
)
_IMAGE_EXT = {".png", ".jpg", ".jpeg", ".tga", ".tif", ".tiff", ".exr", ".bmp"}


def _scan_textures(folder):
    """Return {texture_set_name: {channel: path}}."""
    groups = {}
    for fname in sorted(os.listdir(folder)):
        stem, ext = os.path.splitext(fname)
        if ext.lower() not in _IMAGE_EXT:
            continue
        low = stem.lower()
        for alias, channel in _SUFFIXES:
            if low.endswith(alias):
                prefix = stem[: len(stem) - len(alias)].rstrip("_-. ")
                groups.setdefault(prefix, {})[channel] = os.path.join(folder, fname)
                break
    return groups


def _group_for(groups, name):
    """Find the texture set matching a material/texture-set name."""
    if name in groups:
        return name
    low = name.lower()
    for key in groups:
        k = key.lower()
        if k == low or k.endswith("_" + low) or k.endswith(low):
            return key
    return None


def _socket(node, *names):
    for n in names:
        if n in node.inputs:
            return node.inputs[n]
    return None


def _build_material(mat, channels):
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    out.location = (400, 0)
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.location = (0, 0)
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    warnings = []
    y = 400

    def tex(channel, non_color):
        nonlocal y
        node = nt.nodes.new("ShaderNodeTexImage")
        node.image = bpy.data.images.load(channels[channel], check_existing=True)
        if non_color:
            node.image.colorspace_settings.name = "Non-Color"
        node.label = channel
        node.location = (-700, y)
        y -= 300
        return node

    if "base_color" in channels:
        nt.links.new(tex("base_color", False).outputs["Color"], bsdf.inputs["Base Color"])
    if "metallic" in channels:
        nt.links.new(tex("metallic", True).outputs["Color"], bsdf.inputs["Metallic"])
    if "roughness" in channels:
        nt.links.new(tex("roughness", True).outputs["Color"], bsdf.inputs["Roughness"])
    if "normal" in channels:
        if "directx" in channels["normal"].lower() or "normaldx" in channels["normal"].lower():
            warnings.append("Normal map looks DirectX-style; Blender expects OpenGL (green up).")
        n_tex = tex("normal", True)
        n_map = nt.nodes.new("ShaderNodeNormalMap")
        n_map.location = (-300, -300)
        nt.links.new(n_tex.outputs["Color"], n_map.inputs["Color"])
        nt.links.new(n_map.outputs["Normal"], bsdf.inputs["Normal"])
    if "emissive" in channels:
        target = _socket(bsdf, "Emission Color", "Emission")
        if target is not None:
            nt.links.new(tex("emissive", False).outputs["Color"], target)
            strength = _socket(bsdf, "Emission Strength")
            if strength is not None:
                strength.default_value = 1.0
    if "opacity" in channels:
        nt.links.new(tex("opacity", True).outputs["Color"], bsdf.inputs["Alpha"])
        for attr, value in (("blend_method", "HASHED"), ("surface_render_method", "DITHERED")):
            if hasattr(mat, attr):
                try:
                    setattr(mat, attr, value)
                except (TypeError, ValueError):
                    pass
    if "height" in channels:
        h_tex = tex("height", True)
        disp = nt.nodes.new("ShaderNodeDisplacement")
        disp.location = (0, -500)
        disp.inputs["Scale"].default_value = 0.05
        nt.links.new(h_tex.outputs["Color"], disp.inputs["Height"])
        nt.links.new(disp.outputs["Displacement"], out.inputs["Displacement"])
    if "ao" in channels:
        warnings.append("Ambient occlusion map found but not connected (Blender computes AO itself).")
    return warnings


def cmd_apply_textures(params):
    obj = _get_object(params["name"])
    folder = os.path.abspath(os.path.expanduser(params["texture_dir"]))
    if not os.path.isdir(folder):
        raise ValueError("Texture folder does not exist: %s" % folder)
    groups = _scan_textures(folder)
    if not groups:
        raise ValueError("No recognisable PBR textures in %s" % folder)

    forced = params.get("texture_set")
    report = []

    if forced:
        key = _group_for(groups, forced)
        if key is None:
            raise ValueError("No texture set '%s' in %s (found: %s)" % (forced, folder, list(groups)))
        assignments = [(None, key)]
    else:
        assignments = []
        for idx, slot in enumerate(obj.material_slots):
            if slot.material:
                key = _group_for(groups, slot.material.name)
                if key is not None:
                    assignments.append((idx, key))
        if not assignments:
            assignments = [(None, sorted(groups)[0])]
            if len(groups) > 1:
                report.append(
                    "Several texture sets found (%s); used '%s'. Pass texture_set to choose."
                    % (", ".join(sorted(groups)), assignments[0][1])
                )

    for slot_index, key in assignments:
        if slot_index is not None:
            mat = obj.material_slots[slot_index].material
        else:
            mat_name = key or obj.name
            mat = bpy.data.materials.get(mat_name) or bpy.data.materials.new(mat_name)
            if obj.data is not None and hasattr(obj.data, "materials"):
                if len(obj.material_slots) == 0:
                    obj.data.materials.append(mat)
                else:
                    for slot in obj.material_slots:
                        slot.material = mat
        warnings = _build_material(mat, groups[key])
        report.append(
            {
                "material": mat.name,
                "texture_set": key,
                "channels": {ch: os.path.basename(p) for ch, p in groups[key].items()},
                "warnings": warnings,
            }
        )
    return {"object": obj.name, "materials": report}


COMMANDS = {
    "ping": lambda p: "pong",
    "get_scene_info": cmd_get_scene_info,
    "get_object_info": cmd_get_object_info,
    "execute_python": cmd_execute_python,
    "uv_unwrap": cmd_uv_unwrap,
    "export_object": cmd_export_object,
    "apply_textures": cmd_apply_textures,
}


def dispatch(command, params):
    handler = COMMANDS.get(command)
    if handler is None:
        raise ValueError("Unknown command '%s'. Available: %s" % (command, sorted(COMMANDS)))
    return handler(params)


# --------------------------------------------------------------------------- #
# Blender integration
# --------------------------------------------------------------------------- #

_server = None


def _timer():
    if _server is not None:
        _server.process_jobs()
    return 0.05


def start_server(port=None):
    global _server
    stop_server()
    _server = BridgeServer("127.0.0.1", port or DEFAULT_PORT, dispatch)
    _server.start()
    if not bpy.app.timers.is_registered(_timer):
        bpy.app.timers.register(_timer, persistent=True)
    print("[Claude MCP] Listening on 127.0.0.1:%d" % _server.port)


def stop_server():
    global _server
    if _server is not None:
        _server.stop()
        _server = None
    if bpy.app.timers.is_registered(_timer):
        bpy.app.timers.unregister(_timer)


class CLAUDEMCP_OT_start(bpy.types.Operator):
    bl_idname = "claude_mcp.start"
    bl_label = "Start Claude MCP Server"

    def execute(self, context):
        try:
            start_server(context.scene.claude_mcp_port)
        except OSError as exc:
            self.report({"ERROR"}, "Could not start server: %s" % exc)
            return {"CANCELLED"}
        return {"FINISHED"}


class CLAUDEMCP_OT_stop(bpy.types.Operator):
    bl_idname = "claude_mcp.stop"
    bl_label = "Stop Claude MCP Server"

    def execute(self, context):
        stop_server()
        return {"FINISHED"}


class CLAUDEMCP_PT_panel(bpy.types.Panel):
    bl_label = "Claude MCP"
    bl_idname = "CLAUDEMCP_PT_panel"
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_category = "Claude MCP"

    def draw(self, context):
        layout = self.layout
        running = _server is not None and _server.running
        layout.label(
            text=("Running on port %d" % _server.port) if running else "Stopped",
            icon="CHECKMARK" if running else "X",
        )
        layout.prop(context.scene, "claude_mcp_port")
        if running:
            layout.operator("claude_mcp.stop", icon="PAUSE")
        else:
            layout.operator("claude_mcp.start", icon="PLAY")


_classes = (CLAUDEMCP_OT_start, CLAUDEMCP_OT_stop, CLAUDEMCP_PT_panel)


def _autostart():
    try:
        start_server(DEFAULT_PORT)
    except OSError as exc:
        print("[Claude MCP] Auto-start failed: %s" % exc)
    return None


def register():
    for cls in _classes:
        bpy.utils.register_class(cls)
    bpy.types.Scene.claude_mcp_port = bpy.props.IntProperty(
        name="Port", default=DEFAULT_PORT, min=1024, max=65535
    )
    # Start once Blender has finished loading.
    bpy.app.timers.register(_autostart, first_interval=1.0)


def unregister():
    stop_server()
    for cls in reversed(_classes):
        bpy.utils.unregister_class(cls)
    del bpy.types.Scene.claude_mcp_port


if __name__ == "__main__":
    register()
