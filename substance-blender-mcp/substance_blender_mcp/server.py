"""MCP server that connects Claude to Blender and Adobe Substance 3D Painter.

Claude <--stdio/MCP--> this server <--TCP JSON--> Blender add-on   (port 9876)
                                    <--TCP JSON--> Painter plugin   (port 9877)

Both bridges listen on localhost only. Every request is one line of JSON:
    {"command": "<name>", "params": {...}}
and every reply is one line of JSON:
    {"status": "ok", "result": ...}  or  {"status": "error", "message": "..."}
"""

from __future__ import annotations

import json
import os
import socket
from pathlib import Path
from typing import Any

try:  # MCP Python SDK v2
    from mcp.server.mcpserver import MCPServer as _Server
    from mcp.server.mcpserver.exceptions import ToolError
except ImportError:  # MCP Python SDK v1
    from mcp.server.fastmcp import FastMCP as _Server
    from mcp.server.fastmcp.exceptions import ToolError


BLENDER_HOST = os.environ.get("BLENDER_MCP_HOST", "127.0.0.1")
BLENDER_PORT = int(os.environ.get("BLENDER_MCP_PORT", "9876"))
PAINTER_HOST = os.environ.get("PAINTER_MCP_HOST", "127.0.0.1")
PAINTER_PORT = int(os.environ.get("PAINTER_MCP_PORT", "9877"))
BRIDGE_TIMEOUT = float(os.environ.get("BRIDGE_TIMEOUT", "300"))
WORK_DIR = Path(
    os.environ.get("SUBSTANCE_BLENDER_WORKDIR", "~/ClaudeSubstanceBridge")
).expanduser()


class BridgeError(ToolError):
    """Shown to Claude as the tool's error message."""


class BridgeClient:
    """Sends one JSON command to an app bridge and waits for the reply."""

    def __init__(self, app: str, host: str, port: int, hint: str):
        self.app = app
        self.host = host
        self.port = port
        self.hint = hint

    def send(self, command: str, params: dict[str, Any] | None = None) -> Any:
        payload = json.dumps({"command": command, "params": params or {}}) + "\n"
        try:
            with socket.create_connection((self.host, self.port), timeout=5) as sock:
                sock.settimeout(BRIDGE_TIMEOUT)
                sock.sendall(payload.encode("utf-8"))
                buf = b""
                while b"\n" not in buf:
                    chunk = sock.recv(1 << 16)
                    if not chunk:
                        break
                    buf += chunk
        except ConnectionRefusedError as exc:
            raise BridgeError(
                f"Could not connect to {self.app} on {self.host}:{self.port}. {self.hint}"
            ) from exc
        except socket.timeout as exc:
            raise BridgeError(
                f"{self.app} did not answer within {BRIDGE_TIMEOUT:.0f}s "
                f"(command '{command}')."
            ) from exc
        except OSError as exc:
            raise BridgeError(f"Connection to {self.app} failed: {exc}") from exc

        if not buf.strip():
            raise BridgeError(f"{self.app} closed the connection without replying.")
        reply = json.loads(buf.split(b"\n", 1)[0].decode("utf-8"))
        if reply.get("status") != "ok":
            raise BridgeError(f"{self.app} error: {reply.get('message', reply)}")
        return reply.get("result")


blender = BridgeClient(
    "Blender",
    BLENDER_HOST,
    BLENDER_PORT,
    "Is Blender open with the 'Claude MCP Bridge' add-on enabled and its server "
    "started (3D View > N panel > Claude MCP)?",
)
painter = BridgeClient(
    "Substance 3D Painter",
    PAINTER_HOST,
    PAINTER_PORT,
    "Is Substance 3D Painter open with the 'claude_mcp_bridge' Python plugin "
    "enabled (Python menu > claude_mcp_bridge)?",
)


def _dump(value: Any) -> str:
    return value if isinstance(value, str) else json.dumps(value, indent=2, default=str)


def _safe_name(name: str) -> str:
    return "".join(c if c.isalnum() or c in "-_." else "_" for c in name) or "asset"


mcp = _Server(
    "substance-blender",
    instructions=(
        "Tools for Blender (blender_*) and Adobe Substance 3D Painter (painter_*), "
        "plus pipeline tools that move meshes from Blender into Painter and "
        "textures from Painter back onto Blender materials. Call blender_get_scene_info "
        "or painter_get_status first to see what is open. Meshes need UVs before "
        "texturing in Painter. After creating a Painter project, wait until "
        "painter_get_status reports ready=true before exporting textures."
    ),
)


# --------------------------------------------------------------------------- #
# Blender
# --------------------------------------------------------------------------- #


@mcp.tool()
def blender_get_scene_info() -> str:
    """List the objects in the current Blender scene with type, location and materials."""
    return _dump(blender.send("get_scene_info"))


@mcp.tool()
def blender_get_object_info(object_name: str) -> str:
    """Details of one Blender object: transform, dimensions, mesh stats, UV maps, materials."""
    return _dump(blender.send("get_object_info", {"name": object_name}))


@mcp.tool()
def blender_execute_python(code: str) -> str:
    """Run Python code inside Blender (bpy is pre-imported).

    Use this for anything the other tools don't cover: modelling, modifiers,
    lights, cameras, rendering. Anything printed is returned, and if the code
    assigns a variable named `result` its value is returned too.
    """
    return _dump(blender.send("execute_python", {"code": code}))


@mcp.tool()
def blender_uv_unwrap(
    object_name: str, angle_limit: float = 66.0, island_margin: float = 0.02
) -> str:
    """Smart-UV-project a mesh object so it can be textured in Substance Painter."""
    return _dump(
        blender.send(
            "uv_unwrap",
            {
                "name": object_name,
                "angle_limit": angle_limit,
                "island_margin": island_margin,
            },
        )
    )


@mcp.tool()
def blender_export_object(
    object_name: str,
    filepath: str,
    file_format: str = "fbx",
    apply_modifiers: bool = True,
) -> str:
    """Export one Blender object to a mesh file (fbx, obj or glb)."""
    return _dump(
        blender.send(
            "export_object",
            {
                "name": object_name,
                "filepath": str(Path(filepath).expanduser()),
                "format": file_format,
                "apply_modifiers": apply_modifiers,
            },
        )
    )


@mcp.tool()
def blender_apply_textures(
    object_name: str, texture_dir: str, texture_set: str | None = None
) -> str:
    """Build Principled BSDF materials on an object from a folder of PBR textures.

    Files are matched by suffix (BaseColor, Metallic, Roughness, Normal, Height,
    Emissive, Opacity). If the folder holds several texture sets, each is matched
    to the material slot of the same name; pass texture_set to force one.
    """
    return _dump(
        blender.send(
            "apply_textures",
            {
                "name": object_name,
                "texture_dir": str(Path(texture_dir).expanduser()),
                "texture_set": texture_set,
            },
        )
    )


# --------------------------------------------------------------------------- #
# Substance 3D Painter
# --------------------------------------------------------------------------- #


@mcp.tool()
def painter_get_status() -> str:
    """Painter version, whether a project is open and ready, its path and texture sets."""
    return _dump(painter.send("get_status"))


@mcp.tool()
def painter_create_project(
    mesh_path: str,
    resolution: int = 2048,
    normal_map_format: str = "OpenGL",
    close_current: bool = False,
) -> str:
    """Create a new Painter project from a mesh file (fbx, obj, glb, ...).

    normal_map_format is OpenGL (Blender's convention) or DirectX. Set
    close_current=True to close an already open project (unsaved changes are lost).
    """
    return _dump(
        painter.send(
            "create_project",
            {
                "mesh_path": str(Path(mesh_path).expanduser()),
                "resolution": resolution,
                "normal_map_format": normal_map_format,
                "close_current": close_current,
            },
        )
    )


@mcp.tool()
def painter_open_project(project_path: str) -> str:
    """Open an existing .spp project in Painter."""
    return _dump(
        painter.send("open_project", {"path": str(Path(project_path).expanduser())})
    )


@mcp.tool()
def painter_save_project(project_path: str | None = None) -> str:
    """Save the open Painter project, optionally to a new .spp path."""
    path = str(Path(project_path).expanduser()) if project_path else None
    return _dump(painter.send("save_project", {"path": path}))


@mcp.tool()
def painter_list_texture_sets() -> str:
    """List the texture sets of the open Painter project with their resolutions."""
    return _dump(painter.send("list_texture_sets"))


@mcp.tool()
def painter_export_textures(
    output_dir: str,
    preset: str = "PBR Metallic Roughness",
    file_format: str = "png",
    bit_depth: int = 8,
    texture_sets: list[str] | None = None,
    resolution: int | None = None,
) -> str:
    """Export textures from the open Painter project.

    preset is a starter-assets export preset name, e.g. "PBR Metallic Roughness",
    "Unreal Engine 4 (Packed)", "Unity HD Render Pipeline (Metallic Standard)".
    texture_sets defaults to all; resolution (e.g. 1024, 4096) defaults to the
    project's own size.
    """
    return _dump(
        painter.send(
            "export_textures",
            {
                "output_dir": str(Path(output_dir).expanduser()),
                "preset": preset,
                "file_format": file_format,
                "bit_depth": bit_depth,
                "texture_sets": texture_sets,
                "resolution": resolution,
            },
        )
    )


@mcp.tool()
def painter_execute_python(code: str) -> str:
    """Run Python code inside Substance 3D Painter (substance_painter is pre-imported).

    Anything printed is returned, and if the code assigns a variable named
    `result` its value is returned too.
    """
    return _dump(painter.send("execute_python", {"code": code}))


# --------------------------------------------------------------------------- #
# Pipeline
# --------------------------------------------------------------------------- #


@mcp.tool()
def send_blender_object_to_painter(
    object_name: str,
    export_dir: str | None = None,
    resolution: int = 2048,
    auto_uv_unwrap: bool = False,
    close_current: bool = False,
) -> str:
    """Export a Blender mesh as FBX and open it as a new Substance Painter project.

    Fails if the mesh has no UV map, unless auto_uv_unwrap=True (Smart UV Project).
    The FBX is written to export_dir, by default ~/ClaudeSubstanceBridge/<object>/.
    """
    info = blender.send("get_object_info", {"name": object_name})
    if info.get("type") != "MESH":
        raise BridgeError(f"'{object_name}' is a {info.get('type')}, not a mesh.")
    steps = []
    if not info.get("uv_layers"):
        if not auto_uv_unwrap:
            raise BridgeError(
                f"'{object_name}' has no UV map. Unwrap it first "
                "(or call again with auto_uv_unwrap=True)."
            )
        blender.send("uv_unwrap", {"name": object_name})
        steps.append("UV-unwrapped with Smart UV Project")

    folder = Path(export_dir).expanduser() if export_dir else WORK_DIR / _safe_name(object_name)
    fbx_path = folder / f"{_safe_name(object_name)}.fbx"
    exported = blender.send(
        "export_object",
        {"name": object_name, "filepath": str(fbx_path), "format": "fbx", "apply_modifiers": True},
    )
    steps.append(f"Exported FBX: {exported.get('filepath', fbx_path)}")

    created = painter.send(
        "create_project",
        {
            "mesh_path": str(fbx_path),
            "resolution": resolution,
            "normal_map_format": "OpenGL",
            "close_current": close_current,
        },
    )
    steps.append("Created Painter project")
    return _dump({"steps": steps, "painter": created})


@mcp.tool()
def send_painter_textures_to_blender(
    object_name: str,
    output_dir: str | None = None,
    texture_set: str | None = None,
    file_format: str = "png",
    resolution: int | None = None,
) -> str:
    """Export PBR textures from Painter and wire them into the Blender object's materials.

    Uses the "PBR Metallic Roughness" preset. Textures go to output_dir, by
    default ~/ClaudeSubstanceBridge/<object>/textures/.
    """
    folder = (
        Path(output_dir).expanduser()
        if output_dir
        else WORK_DIR / _safe_name(object_name) / "textures"
    )
    exported = painter.send(
        "export_textures",
        {
            "output_dir": str(folder),
            "preset": "PBR Metallic Roughness",
            "file_format": file_format,
            "bit_depth": 8,
            "texture_sets": [texture_set] if texture_set else None,
            "resolution": resolution,
        },
    )
    applied = blender.send(
        "apply_textures",
        {"name": object_name, "texture_dir": str(folder), "texture_set": texture_set},
    )
    return _dump({"painter_export": exported, "blender_materials": applied})


def main() -> None:
    mcp.run()


if __name__ == "__main__":
    main()
