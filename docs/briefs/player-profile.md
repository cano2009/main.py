# Feature Brief — Player Profile & Customization

## 0. Reality check (read first)
As of this brief the repo contains **concept art only** — Blender/PIL panel mockups,
renders, and sounds under `art/menu_panel/`. There is **no Unity project, no player
model, no panel code, no customization system, and no tracked player data.** So:
- `art/menu_panel/out/profile.png` is a **design mockup**. Its numbers (Level 39,
  48,210 XP, etc.) are **placeholder examples**, not real or saved data.
- The "existing panel architecture" the brief refers to does not exist in code yet;
  it exists as a *visual design* to be rebuilt in-engine.
- Nothing here saves, loads, validates on a server, or syncs between players.

This brief therefore has two parts: (1) the **design** (done, verifiable as a render),
and (2) the **build plan** for when the Unity project exists (not started).

## 1. Goal
A Player Profile & Customization screen in the Canopy multi-panel VR UI: view identity
and stats, preview the character, and open Colours / Cosmetics customization.

## 2. Context (how it will connect — once these exist)
- **Panel system:** Stage 4 Unity menu (world-space UI inset into the panel mesh).
  Profile is the content shown when the left-nav "Player Profile" item is selected.
- **Player model:** the networked avatar from Stage 2 (head + two hands + body).
  The Preview area instantiates a *copy* of that same rig so cosmetics/colour read
  identically in preview and in-world.
- **Data:** a `PlayerProfile` service (not built) owns name, id, level/xp, currencies,
  playtime, join date, equipped cosmetics, body colour — server-authoritative.

## 3. Requirements (design — met in the mockup)
A Header (name, id, online, rank, level/xp) · B large character Preview (body colour,
equipped cosmetics, rotatable) · C Info stats · D Customize nav (Colours, Cosmetics,
Headwear, Face, Back, Hands) · E Actions (Edit Profile, Change Colour, Customize,
View Friends, Close). Comfortable VR sizing, obvious selected state, easy Back/Close.

## 4. Constraints
- Only show stats the game actually tracks — so in the real build, **hide** any row
  with no data source (don't invent it). Mockup values are labelled as examples here.
- Never let a client equip an unowned cosmetic or self-grant currency/level — the
  **server validates** ownership and applies colour/cosmetic/profile changes.
- Keep profile / colour / cosmetics modular; one source of truth for player data (no
  duplication between preview and in-world avatar).
- Original art only (the mascot and layout are original; reference used for direction).

## 5. Implementation (staged, in Unity — NOT started)
1. `PlayerProfile` data model + local service with a stub provider (example data),
   clearly flagged as stub, so UI can be built before the backend.
2. Profile screen UI (A+B+C+E-close) bound to the service; Preview spawns the avatar
   rig on a turntable with a grab-to-rotate interactor.
3. Customize nav (D) + routing to sub-screens.
4. Colours sub-screen: palette, live preview on the rig, Apply/Cancel, persist colour.
5. Cosmetics sub-screen: owned grid, equip/unequip, owned/equipped/locked states,
   live preview, persist.
6. Server authority + sync: validate ownership/colour server-side; replicate equipped
   set + colour to other players; handle load/save/network errors with visible states.

## 6. Verification — pass/fail (to run in Unity/headset; NONE run yet)
Design (doable now):
- [x] Layout renders with all five areas, no overlaps, readable at panel size — PASS
      (`art/menu_panel/out/profile.png`).
Build (pending engine):
- [ ] Opens from the left-nav Player Profile item; Close returns to previous screen.
- [ ] Header/info show the **real** logged-in player's data; rows with no data source
      are hidden, not faked.
- [ ] Preview shows the player's actual body colour + equipped cosmetics and rotates.
- [ ] Preview never overlaps text/buttons at the supported panel distance.
- [ ] Colours: pick → live preview → Apply persists and updates the in-world avatar;
      Cancel reverts. Survives relog.
- [ ] Cosmetics: owned items equip/unequip, unowned cannot be equipped (server-checked),
      change is visible to a second real player.
- [ ] All interactive targets are comfortably sized; selected tab/button is obvious;
      works with the panel's existing hand/controller interaction.
- [ ] Load/save/network failures show a clear state, not a crash or silent no-op.
Each check records: editor-only / in-headset / two-player, and its result. Claude
cannot run any of these here (headless, no Unity, no headset).

## 7. Completion (this turn)
- Added: `art/menu_panel/make_profile.py`, `art/menu_panel/out/profile.png` (mockup),
  this brief.
- Done & verified: the **design** (render). 
- Not done: everything in §5 build steps and §6 build checks — blocked on the Unity
  project, player model, and data services not existing yet.
