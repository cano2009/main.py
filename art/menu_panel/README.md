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

## Wrist device + open animation (concept)
The menu is anchored to a **wrist watch** on the player's left arm (Apple-Watch-style:
body, straps, crown, emissive face showing clock / level / "OPEN MENU"). Pressing the
**left-controller menu button (≡)** unfolds the three panels out of the watch and fans
them into the arc with an ease-out overshoot, plus a sound effect.

| File | What it is |
|------|------------|
| `make_watchface.py` | Watch-face texture → `out/watch_face.png` |
| `make_sfx.py` | Synthesized `out/open_menu.wav` + `out/close_menu.wav` (numpy, no assets) |
| `build_watch_anim.py` | Forearm + watch + animated unfold → `out/anim/*.png` + `.blend` |
| `out/canopy_menu_open.mp4` | Encoded unfold with the open sound (ffmpeg) |
| `out/canopy_menu_open.gif` | Silent GIF fallback |

Rebuild the animation:
```bash
python3 art/menu_panel/make_sfx.py
python3 art/menu_panel/make_watchface.py
python3 art/menu_panel/build_watch_anim.py           # renders out/anim/f####.png
cd art/menu_panel/out && ffmpeg -y -framerate 30 -i anim/f%04d.png -i open_menu.wav \
  -c:v libx264 -pix_fmt yuv420p -crf 20 -af "adelay=300|300" -shortest canopy_menu_open.mp4
```
Note: rendered on **Cycles-CPU** because EEVEE needs a GPU/EGL this headless box lacks.
In Unity this is realtime, so neither constraint applies.

### How the open animation + SFX map to Unity
- **Anchor:** parent the menu rig to a transform on the left-hand/controller model
  (the watch), offset above the wrist. The watch mesh comes from the `.glb`.
- **Trigger:** bind the **left menu button** via the Input System / XRI
  (`<XRController>{LeftHand}/menuButton` or the OpenXR menu action).
- **Animation:** an `Animator` state (or a coroutine driving an `AnimationCurve` with
  ease-out-back) scales + fans the panels from the watch over ~0.45 s; reverse on close.
- **Sound:** an `AudioSource` on the rig plays `open_menu.wav` on open,
  `close_menu.wav` on close (spatialized, so it comes from the wrist).
- **Comfort:** open at a fixed arm's-length distance, world-locked once open (not
  head-locked), so it doesn't swim.

## Not yet done (honest status)
- Everything here is a **concept: renders, an animation clip, and a model**, verified
  only as images/video in this container. It has **not** been imported into Unity,
  built, or viewed in a headset.
- No real interaction, data binding, or input wiring yet — that's the Stage 4 build.
- The animation preview is Cycles-CPU at 1024×640; final look (bloom, framerate,
  realtime response) will differ in-engine.
