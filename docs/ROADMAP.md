# Canopy — Roadmap & Status

> **Codename "Canopy" is provisional.** It's an arm-swing climbing game set in a vertical, overgrown world. Final name/identity is an open decision — see Stage 0.

Status legend: ✅ done & verified · 🚧 in progress · ⛔ blocked · 📋 planned

## Environment reality check
This cloud container is **headless Linux with no Unity editor and no headset**. Claude authors C#, scene/prefab definitions, project config, docs, and skills here. **Building the APK, opening scenes, and all in-headset testing happen on the user's machine.** Every stage's "Verification" lists exactly what the user runs.

## Stages

### Stage 0 — Foundation & identity · 🚧
- [x] Remove legacy logger code, add CLAUDE.md, .gitignore, roadmap, brief template
- [ ] Decide game name/identity/art direction (replace "Canopy" placeholder)
- [x] **Unity project scaffold committed** — `Packages/manifest.json`, `ProjectSettings/ProjectVersion.txt`, `Assets/Canopy` (Canopy.Data shared models + Canopy.Core service locator/interfaces/bootstrap), `docs/UNITY_SETUP.md`. *Not yet opened/compiled/tested in Unity (headless env).* — **awaiting user to open & confirm packages resolve**
- [ ] Author the 7 skills under `.claude/skills/`

### Stage 1 — VR locomotion core · 📋
Hand-based arm-swing movement, grab-to-climb, collision, momentum/physics, a simple grey-box test playground. Single-player first.

### Stage 2 — Player & multiplayer sync · 📋
Networked avatar (head + two hands), transform sync, interpolation, basic room join. Server-authoritative session model chosen here.

### Stage 3 — Lobbies · 📋
Create/join lobby, matchmaking basics, disconnect/reconnect handling.

### Stage 4 — Custom menu panel · 🚧 (concept done, Unity build pending)
Left-controller menu button opens the modular VR panel: Join/Create Lobby, Shop & Game Passes, Events & Giveaways, Friends & Profile, Settings, News. Comfortable, interactive, with loading & error states.
- [x] **Design concept + 3D model** — original "field terminal" identity, built in Blender. Three connected panels (Nav/Home/System), neon trim, bezel depth, physical side buttons, concave VR arc. Renders + `.glb` + source in `art/menu_panel/`. All 10 sections present. *Verified only as renders in-container; not yet in Unity or a headset.*
- [ ] Import `.glb` bezel mesh into Unity; rebuild screens as world-space TextMeshPro/UI Toolkit (live data, crisp text)
- [ ] Open/close on left menu button, comfort animation, loading/error states, modular section router

### Stage 5 — Fist-bump friendship · 📋
Both players fist + bump + hold 5s → green glow + "HOLD STILL…" → server validates (players, distance, duration, duplicates) → green burst + sound + "YOU ARE NOW FRIENDS!". Server-authoritative; persisted friend lists.

### Stage 6 — Social & economy · 📋
Cosmetics, shop, progression, events, giveaways, profiles.

### Stage 7 — Security, moderation, optimization, release · 📋
Anti-cheat, reporting/moderation, performance passes (comfort, frame budget), release prep.

## Work log
- 2026-11-28: Repo inspected. Found a Discord IP-logger (not a VR game) — removed on branch. Exposed webhook token in history flagged for rotation. Engine chosen: Unity+Quest. Foundation files added.
- 2026-11-28: Menu panel design concept built in Blender (`art/menu_panel/`) — original Canopy "field terminal" identity, all 10 sections, renders + `.glb` + source. Concept only (not yet in Unity/headset).
