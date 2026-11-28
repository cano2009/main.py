# Canopy — Unity Project Setup

This repo now contains a **Unity project scaffold**: the package manifest, editor
version pin, and the core modular architecture (shared data models + system
interfaces + bootstrap). It is a **foundation only** — no gameplay, no VR rig, no
networking implementations yet.

> **I could not open Unity or verify package resolution** (this was authored in a
> headless Linux container with no Unity editor and no headset). Treat the package
> versions as a tested-compatible *starting point* and confirm them in the editor —
> step 2 below. The C# in `Assets/Canopy` is deliberately engine-independent /
> dependency-light so it compiles even before the XR/Netcode packages resolve.

## 1. Open it
- Install **Unity 6 LTS** (pinned: `6000.0.32f1` in `ProjectSettings/ProjectVersion.txt`).
  Any Unity 6 LTS patch is fine; Unity Hub will offer to open with your installed one.
- Open the repo root as a Unity project via Unity Hub. Unity will import and
  **generate `.meta` files** (not committed yet — commit them after first open so
  asset references stay stable).

## 2. Confirm packages (do this first)
- Open **Window → Package Manager** and let it resolve `Packages/manifest.json`.
- If any version isn't found for your editor, Package Manager will flag it — click
  **Update/!** to pick the compatible version, or adjust the manifest. Expected set:
  Input System, URP, XR Management + OpenXR + XR Interaction Toolkit, Netcode for
  GameObjects, UGC Services (Core/Authentication/Relay/Lobby), Vivox (voice), UGUI,
  Timeline, Test Framework.

## 3. Configure (manual — I can't write these binary-ish settings reliably)
- **Render pipeline:** create a URP asset (Assets → Create → Rendering → URP Asset)
  and assign it in **Project Settings → Graphics** and Quality.
- **XR:** Project Settings → **XR Plug-in Management** → enable **OpenXR** (Android
  tab for Quest), add the **Meta Quest** interaction profiles + feature group.
- **Platform:** File → Build Profiles → **Android**, texture compression ASTC, min
  API as Meta requires; set up the Android/Quest player settings.
- **Services:** Project Settings → Services → link a **Unity project ID** for
  Authentication / Relay / Lobby / Vivox when you reach the networking stage.

## 4. Architecture (what's in `Assets/Canopy`)
- `Canopy.Data` (pure C#, no engine refs): the **single shared player model**
  (`PlayerData`, `ProfileData`, `CurrencyWallet`, `InventoryData`, cosmetics, social,
  `SettingsData`) + enums. One source of truth — services read/write this, so there's
  no duplicated player data.
- `Canopy.Core` (engine): `ServiceLocator` + `IGameService`, `GameBootstrap` (single
  entry point), and `GameServices.cs` — the **interface for every roadmap system**
  (locomotion, appearance, network, panel, profile, friends, lobby, inventory, shop,
  currency, moderation, gameplay, audio, settings). Systems depend on these
  interfaces, not each other (loose coupling). Server-authoritative calls return
  `Result`/`Task` and are validated server-side **in their implementations (later)**.

## 5. What is NOT done (honest)
- No scenes, no VR rig, no player character, no locomotion, no networking code, no UI
  binding — only the contracts + data. Every system interface is currently
  **unimplemented**; each will be built in its own stage behind a 7-part brief.
- Nothing here has been **compiled, run, or VR-tested** — that happens on your machine.
- The `art/menu_panel/` Python scripts are **concept/mockup tooling**, not part of the
  Unity build; real 3D models + UI will be authored into `Assets/` in later stages.

## 6. Pass/fail for this scaffold (you run these)
- [ ] Project opens in Unity 6 LTS without console errors after package resolution.
- [ ] `Canopy.Data` and `Canopy.Core` assemblies compile (check the Console / an
      empty-scene Play with no errors).
- [ ] Package Manager shows the manifest packages resolved (or you adjusted versions).
Report back what you see and I'll build the next stage (project framework → VR rig +
hand locomotion) behind its own brief.
