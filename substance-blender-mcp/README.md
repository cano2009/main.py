# Substance + Blender MCP for Claude

Lets Claude control **Blender** and **Adobe Substance 3D Painter**, and move
assets between them: send a mesh from Blender into a new Painter project, then
pull the painted PBR textures back onto the Blender object's materials.

```
Claude ──MCP (stdio)──> substance-blender-mcp ──TCP 9876──> Blender add-on
                                              └─TCP 9877──> Painter plugin
```

All three pieces run on your own computer. Both bridges only listen on
`127.0.0.1`.

## 1. Install the MCP server

You need Python 3.10+ (or [uv](https://docs.astral.sh/uv/)).

```bash
cd substance-blender-mcp
pip install .            # or: uv tool install .
```

This installs the `substance-blender-mcp` command.

## 2. Install the Blender add-on

1. Blender → **Edit › Preferences › Add-ons › Install from Disk…** (in Blender
   3.x/4.0: **Install…**).
2. Pick `blender_addon/claude_mcp_bridge.py` and tick **Claude MCP Bridge**.
3. The server starts on its own. Check it under **3D View › N sidebar ›
   Claude MCP**, where you can also stop it, start it again, or change the port.

## 3. Install the Substance 3D Painter plugin

1. Copy `painter_plugin/claude_mcp_bridge.py` into Painter's plugin folder:
   - Windows: `Documents\Adobe\Adobe Substance 3D Painter\python\plugins\`
   - macOS: `~/Documents/Adobe/Adobe Substance 3D Painter/python/plugins/`
   - Linux: `~/Documents/Adobe/Adobe Substance 3D Painter/python/plugins/`
2. In Painter: **Python › Reload Plugins Folder**, then tick
   **claude_mcp_bridge**. The log window shows
   `[Claude MCP] Listening on 127.0.0.1:9877`.

## 4. Connect Claude

**Claude Desktop**: open **Settings › Developer › Edit Config** and add:

```json
{
  "mcpServers": {
    "substance-blender": {
      "command": "substance-blender-mcp"
    }
  }
}
```

If Claude can't find the command, use the full path (`which substance-blender-mcp`
on macOS/Linux, `where substance-blender-mcp` on Windows), or run it with uv without installing:
`"command": "uv", "args": ["--directory", "/path/to/substance-blender-mcp", "run", "substance-blender-mcp"]`.

**Claude Code**:

```bash
claude mcp add substance-blender -- substance-blender-mcp
```

Restart Claude Desktop. The tools show up under the 🔨 icon.

## Tools

| Tool | What it does |
|---|---|
| `blender_get_scene_info` | Objects in the scene with type, location and materials |
| `blender_get_object_info` | Transform, mesh stats, UV maps and materials of one object |
| `blender_execute_python` | Run any `bpy` code (modelling, modifiers, lights, renders…) |
| `blender_uv_unwrap` | Smart UV Project a mesh |
| `blender_export_object` | Export one object to FBX / OBJ / GLB |
| `blender_apply_textures` | Build Principled BSDF materials from a folder of PBR maps |
| `painter_get_status` | Version, open project, whether it's ready, texture sets |
| `painter_create_project` | New project from a mesh file |
| `painter_open_project` / `painter_save_project` | Open or save `.spp` files |
| `painter_list_texture_sets` | Texture sets and resolutions |
| `painter_export_textures` | Export with any export preset, format, bit depth and size |
| `painter_execute_python` | Run any `substance_painter` code (layers, fill, bake…) |
| `send_blender_object_to_painter` | Blender mesh → FBX → new Painter project |
| `send_painter_textures_to_blender` | Painter export → textures wired into Blender materials |

## Example prompts

- "Make a low-poly treasure chest in Blender, UV-unwrap it and send it to Substance Painter."
- "In Painter, add a rusty metal smart material to every texture set." (Claude uses `painter_execute_python`.)
- "Export the textures from Painter and put them on the chest in Blender, then render a preview."

## How the round trip works

1. `send_blender_object_to_painter` checks the object has a UV map (or unwraps
   it if you ask), exports it to `~/ClaudeSubstanceBridge/<object>/<object>.fbx`
   and creates a Painter project with OpenGL normals (Blender's convention).
2. Painter loads the mesh in the background, so Claude waits until
   `painter_get_status` reports `"ready": true`.
3. `send_painter_textures_to_blender` exports with the **PBR Metallic
   Roughness** preset to `~/ClaudeSubstanceBridge/<object>/textures/`. It then
   matches each texture set to the Blender material of the same name (Painter
   names texture sets after the mesh's materials) and connects Base Color,
   Metallic, Roughness, Normal, Height, Emissive and Opacity.

## Settings

Environment variables for the MCP server (in the `env` block of the Claude config):

| Variable | Default |
|---|---|
| `BLENDER_MCP_PORT` | `9876` |
| `PAINTER_MCP_PORT` | `9877` (also read by the Painter plugin) |
| `BRIDGE_TIMEOUT` | `300` seconds |
| `SUBSTANCE_BLENDER_WORKDIR` | `~/ClaudeSubstanceBridge` |

## Safety

`blender_execute_python` and `painter_execute_python` run whatever code Claude
writes, with your user's permissions. Claude Desktop asks before each tool call
unless you allow it. Save your work before long sessions, and stop the
bridges (Blender N panel, or untick the Painter plugin) when you're done.

## Troubleshooting

- **"Could not connect to Blender/Painter"**: the app isn't open, or the add-on/plugin
  isn't enabled. Check the port isn't used by something else.
- **Textures look wrong in Blender**: make sure the Painter project uses OpenGL
  normals (the pipeline tool sets this) and that you exported with a Metallic/Roughness preset.
- **Only Substance 3D Painter is supported** for now. Substance Designer and
  Sampler have different scripting APIs.
