# Asset Quality Audit (2026-11-28)

Requested by the user: identify low-quality / primitive-placeholder assets before
any rebuild. No assets were changed in producing this audit.

## Current reality
- **No real 3D cosmetic or character models exist.** Cosmetics and the player
  character are 2D icons/shapes drawn with PIL primitives (ellipse/polygon/pieslice/line).
- Only two things are real 3D geometry, both primitive-based:
  - Menu panel (`out/canopy_menu_panel.blend`): beveled cubes + screen planes + cylinder buttons.
  - Watch + forearm (watch anim blends): cone + box + cylinder.
- UI panel textures are flat vector: clean layout, but primitive icons and a flat (non-3D) style.

## Improvement list (priority order)
1. Player character — replace 2D ellipses with a real 3D character (body/head/arms/hands, clean topology, materials). Base for all cosmetics.
2. Cosmetics (Leaf Crest, Bark Goggles, Moss Cape, Glider Wings, Bug Antenna, Vine Scarf, Ridge Crown, Spore Halo, Grip Gloves) — real 3D models, recognizable from all angles, proper components + materials.
3. Shop/Cosmetics item previews — render the real models (turntable) instead of flat icons.
4. Menu panel 3D — higher-detail housing: bezels, trim, screws, depth, reference-matched materials.
5. Watch 3D — shaped case, band + keeper/clasp, crown, detailed face.
6. UI icon set — custom, consistent icons replacing font glyphs / primitive shapes.
7. (Optional) UI visual style — move from flat vector toward beveled/neon 3D-framed look of the references.

## Honest constraints on fixing it
- Headless container, no GPU, no headset: assets render/export here but cannot be verified in-VR.
- Achievable here: genuinely *designed* procedural Blender models (proper silhouettes, components,
  materials, multi-angle renders, GLB export). A large jump from primitives.
- Not reliably achievable here: AAA sculpted polish (fur, baked normal-map detail) — needs a 3D
  artist or AI 3D generation.
- Options for higher fidelity: Higgsfield AI 3D generation tools (generate_3d / 3D scene builder;
  costs credits), Figma for professional UI, or imported artist assets.

## Status
List delivered for approval. No rebuild started.
