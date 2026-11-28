# Canopy VR Menu Panel — concept asset

A 3D concept/mockup of the in-game menu panel, built in Blender (headless `bpy`)
so it reads as a real object in the VR world rather than a flat floating square.
This is a **design target** for the Stage 4 Unity implementation — not the shipped
runtime UI.

## What's here
| File | What it is |
|------|------------|
| `make_textures.py` | Generates the three screen UIs (PIL) → `out/screen_*.png` |
| `build_panel.py`   | Builds the panel in Blender, renders, exports → `out/` |
| `out/screen_*.png` | Emissive UI textures (left nav / center home / right system) |
| `out/render_*.png` | Hero / front / angle beauty renders |
| `out/canopy_menu_panel.glb` | Model for import into Unity (Stage 4) |
| `out/canopy_menu_panel.blend` | Editable Blender source |

Regenerate everything:
```bash
python3 art/menu_panel/make_textures.py   # UI textures
python3 art/menu_panel/build_panel.py      # model + renders + glb
```
Requires `bpy`, `Pillow`, `fonttools` (`pip install bpy pillow fonttools`). Renders on
CPU in this environment (~1 min); uses GPU automatically if one is present.

## Design identity (original)
- **Codename theme:** "Canopy field terminal" — rugged handheld climber's console,
  dark mossy shell, bioluminescent **green** readout with **amber** values.
- **Reference direction kept:** multiple connected dark panels, mono/pixel type,
  dashed-outline sections, organized info, physical side buttons, a status readout.
- **Deliberately different from the reference:** our own color identity, our own
  three-zone layout (Nav / Home / System rather than Buy-Levels / Daily-Quests),
  original currencies (**SAP**, **AMBER**), original tasks ("Daily Climbs" tied to
  our own mechanics incl. the fist-bump feature), original wordmark and iconography.
  Nothing is traced or copied from any existing game.

## The three zones (all 10 requested sections covered)
- **Left — Nav:** Join Lobby, Create Lobby, Shop, Game Passes, Events, Giveaways,
  Friends, Player Profile, Settings, News & Updates + player chip.
- **Center — Home:** level/XP, currencies, party, Daily Climbs. This is the content
  area each nav item swaps.
- **Right — System:** ping/region/voice, signal, and Quick Keys (Party/Mute/Recenter).
  Physical buttons on the outer edge mirror these.

## How this maps to the Stage 4 Unity build
The shipped menu will **not** use these baked textures for live data — it will be
world-space **TextMeshPro + UI Toolkit** so text is crisp at any distance and values
update at runtime. This asset defines:
1. **Form & scale** — three ~0.46 m-tall panels on a ~16° concave arc at arm's length,
   bezel depth, side controls. The `.glb` gives the exact bezel/frame mesh to import;
   screens become live UI canvases inset into each panel face.
2. **Visual system** — palette, type (JetBrains Mono), dashed-section + neon-trim
   language, iconography. These become the Unity UI theme/USS.
3. **Interaction intent** — opens on the **left-controller menu button**, modular
   sections, loading/error states, comfortable VR reading distance.

Open/comfort/animation behaviour and the live data bindings are specified in the
`vr-menu-ui` skill and will be built behind a feature brief in Stage 4.

## Not yet done (honest status)
- This is a **static concept render + model**, verified only as images in this
  container. It has **not** been imported into Unity, built, or viewed in a headset.
- No interaction, animation, data binding, or open/close yet — that's Stage 4.
