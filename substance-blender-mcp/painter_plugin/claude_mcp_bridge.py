"""Claude MCP Bridge - Adobe Substance 3D Painter Python plugin.

Copy this file into Painter's python/plugins folder and enable it from the
Python menu. It opens a localhost TCP server that the substance-blender MCP
server talks to. Commands arrive on a background thread and run on Painter's
main (Qt) thread through a QTimer, because the substance_painter API must be
called from the main thread.
"""

import contextlib
import io
import json
import os
import queue
import socket
import threading
import traceback

import substance_painter
import substance_painter.export
import substance_painter.logging
import substance_painter.project
import substance_painter.resource
import substance_painter.textureset

try:  # Painter 10+
    from PySide6 import QtCore
except ImportError:  # older Painter
    from PySide2 import QtCore

PORT = int(os.environ.get("PAINTER_MCP_PORT", "9877"))
REQUEST_TIMEOUT = 300.0


def _log(msg):
    substance_painter.logging.info("[Claude MCP] %s" % msg)


# --------------------------------------------------------------------------- #
# Socket server (same design as the Blender add-on)
# --------------------------------------------------------------------------- #


class BridgeServer:
    def __init__(self, host, port, dispatch):
        self.host = host
        self.port = port
        self._dispatch = dispatch
        self._jobs = queue.Queue()
        self._sock = None
        self._running = False

    def start(self):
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
            return {"status": "error", "message": "Timed out waiting for Painter's main thread"}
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

project = substance_painter.project
textureset = substance_painter.textureset


def _painter_version():
    app = getattr(substance_painter, "application", None)
    if app is None:
        try:
            import substance_painter.application as app
        except ImportError:
            return None
    for name in ("version", "version_info"):
        fn = getattr(app, name, None)
        if callable(fn):
            try:
                return fn()
            except Exception:
                pass
    return None


def _texture_sets():
    sets = []
    for ts in textureset.all_texture_sets():
        entry = {"name": ts.name()}
        try:
            res = ts.get_resolution()
            entry["resolution"] = [res.width, res.height]
        except Exception:
            pass
        try:
            entry["stacks"] = [s.name() for s in ts.all_stacks()]
        except Exception:
            pass
        sets.append(entry)
    return sets


def _ready():
    try:
        return bool(project.is_open() and project.is_in_edition_state())
    except Exception:
        return bool(project.is_open())


def cmd_get_status(params):
    status = {"painter_version": _painter_version(), "project_open": project.is_open()}
    if project.is_open():
        status["ready"] = _ready()
        status["file_path"] = project.file_path()
        try:
            status["needs_saving"] = project.needs_saving()
        except Exception:
            pass
        if status["ready"]:
            status["texture_sets"] = _texture_sets()
    return status


def _close_if_needed(params):
    if project.is_open():
        if not params.get("close_current"):
            raise RuntimeError(
                "A project is already open (%s). Save it first, or pass close_current=True."
                % (project.file_path() or "unsaved")
            )
        project.close()


def cmd_create_project(params):
    mesh_path = os.path.abspath(os.path.expanduser(params["mesh_path"]))
    if not os.path.isfile(mesh_path):
        raise ValueError("Mesh file not found: %s" % mesh_path)
    _close_if_needed(params)

    normal_fmt = str(params.get("normal_map_format", "OpenGL")).lower()
    settings_kwargs = {
        "default_texture_resolution": int(params.get("resolution", 2048)),
        "normal_map_format": project.NormalMapFormat.DirectX
        if normal_fmt == "directx"
        else project.NormalMapFormat.OpenGL,
    }
    try:
        settings = project.Settings(**settings_kwargs)
    except TypeError:
        settings_kwargs.pop("normal_map_format")
        settings = project.Settings(**settings_kwargs)

    project.create(mesh_file_path=mesh_path, settings=settings)
    return {
        "mesh_path": mesh_path,
        "project_open": project.is_open(),
        "ready": _ready(),
        "note": "Painter finishes loading the mesh asynchronously; poll painter_get_status "
        "until ready is true before exporting.",
    }


def cmd_open_project(params):
    path = os.path.abspath(os.path.expanduser(params["path"]))
    if not os.path.isfile(path):
        raise ValueError("Project not found: %s" % path)
    _close_if_needed(params)
    project.open(path)
    return {"file_path": path, "ready": _ready()}


def cmd_save_project(params):
    if not project.is_open():
        raise RuntimeError("No project is open")
    path = params.get("path")
    if path:
        path = os.path.abspath(os.path.expanduser(path))
        os.makedirs(os.path.dirname(path), exist_ok=True)
        project.save_as(path)
    else:
        if not project.file_path():
            raise RuntimeError("Project has never been saved; pass a .spp path")
        project.save()
    return {"file_path": project.file_path()}


def cmd_list_texture_sets(params):
    if not _ready():
        raise RuntimeError("No project is open and ready")
    return _texture_sets()


def _preset_url(name):
    if name.startswith("resource://") or "?" in name:
        return name  # already a resource URL
    for context in ("starter_assets", "your_assets", "allegorithmic"):
        try:
            rid = substance_painter.resource.ResourceID(context=context, name=name)
            if substance_painter.resource.Resource.retrieve(rid):
                return rid.url()
        except Exception:
            continue
    return substance_painter.resource.ResourceID(context="starter_assets", name=name).url()


def cmd_export_textures(params):
    if not _ready():
        raise RuntimeError("No project is open and ready")
    out_dir = os.path.abspath(os.path.expanduser(params["output_dir"]))
    os.makedirs(out_dir, exist_ok=True)

    names = params.get("texture_sets") or [ts.name() for ts in textureset.all_texture_sets()]
    export_params = {
        "fileFormat": params.get("file_format", "png"),
        "bitDepth": str(params.get("bit_depth", 8)),
        "dithering": True,
        "paddingAlgorithm": "infinite",
    }
    resolution = params.get("resolution")
    if resolution:
        export_params["sizeLog2"] = int(resolution).bit_length() - 1

    config = {
        "exportShaderParams": False,
        "exportPath": out_dir,
        "defaultExportPreset": _preset_url(params.get("preset", "PBR Metallic Roughness")),
        "exportList": [{"rootPath": n} for n in names],
        "exportParameters": [{"parameters": export_params}],
    }
    result = substance_painter.export.export_project_textures(config)
    if result.status != substance_painter.export.ExportStatus.Success:
        raise RuntimeError("Export failed (%s): %s" % (result.status, result.message))
    files = sorted({p for paths in result.textures.values() for p in paths})
    return {"output_dir": out_dir, "texture_sets": names, "files": files}


def cmd_execute_python(params):
    namespace = {"substance_painter": substance_painter, "__name__": "__claude__"}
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


COMMANDS = {
    "ping": lambda p: "pong",
    "get_status": cmd_get_status,
    "create_project": cmd_create_project,
    "open_project": cmd_open_project,
    "save_project": cmd_save_project,
    "list_texture_sets": cmd_list_texture_sets,
    "export_textures": cmd_export_textures,
    "execute_python": cmd_execute_python,
}


def dispatch(command, params):
    handler = COMMANDS.get(command)
    if handler is None:
        raise ValueError("Unknown command '%s'. Available: %s" % (command, sorted(COMMANDS)))
    return handler(params)


# --------------------------------------------------------------------------- #
# Plugin entry points (called by Painter)
# --------------------------------------------------------------------------- #

_server = None
_timer = None


def start_plugin():
    global _server, _timer
    _server = BridgeServer("127.0.0.1", PORT, dispatch)
    try:
        _server.start()
    except OSError as exc:
        substance_painter.logging.error("[Claude MCP] Could not listen on port %d: %s" % (PORT, exc))
        _server = None
        return
    _timer = QtCore.QTimer()
    _timer.timeout.connect(_server.process_jobs)
    _timer.start(50)
    _log("Listening on 127.0.0.1:%d" % PORT)


def close_plugin():
    global _server, _timer
    if _timer is not None:
        _timer.stop()
        _timer = None
    if _server is not None:
        _server.stop()
        _server = None
    _log("Stopped")


if __name__ == "__main__":
    start_plugin()
