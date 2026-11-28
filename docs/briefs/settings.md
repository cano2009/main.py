# Feature Brief — Settings System

## 0. Reality check
Repo is **concept art only** — no Unity project, no audio/locomotion/graphics/privacy
systems, no save system. The five settings screens (`settings_audio/comfort/controls/
graphics/privacy.png`) are **design mockups** with **placeholder values**. Nothing
changes behaviour, saves, or loads in code. This is design + build plan.

## 1. Goal
A categorized VR settings screen (Audio, VR Comfort, Controls, Graphics, Privacy) whose
controls actually change game behaviour, apply live, persist across sessions, and can be
reset to defaults.

## 2. Context (connections — once they exist)
- **Panel UI** (Stage 4): Settings is the left-nav "Settings" content; a category rail.
- **Audio** (not built): mixer with Master/Music/SFX/Voice buses.
- **Locomotion/Camera** (Stage 1, not built): movement mode, turning, vignette, seated.
- **Input** (Stage 0/1): controller vs hand-tracking, grab type, menu-button hand, haptics.
- **Graphics**: quality preset, render scale, particles, trails, visible-player cap.
- **Privacy**: ties to Friends/Lobby/Voice services (who can add/join, voice source).
- **Save**: a `SettingsService` persists locally (device prefs); privacy prefs that gate
  multiplayer are also enforced server-side.

## 3. Requirements (design — met in mockups)
- Audio: master/music/SFX/voice volume sliders + mute toggles.
- VR Comfort: teleport/smooth, snap/smooth turn + angle, vignette, seated, dominant hand.
- Controls: grab type, hand input, menu-button hand, haptics, reset controls.
- Graphics: quality, render scale, particles, trails, max visible players.
- Privacy: who-can-add, who-can-join, voice source, show-online, blocked list.
- Each change gives clear feedback ("Saved"); Reset to Default; apply without restart.

## 4. Constraints
- Settings must **actually drive** their systems (not cosmetic UI). Volume moves the
  mixer bus; comfort options change locomotion; etc.
- Persist and reload reliably; apply live where possible (no needless restart).
- **Privacy prefs that affect other players are enforced server-side**, not just hidden
  in UI (e.g. "voice off" actually stops voice routing; "invite only" actually blocks joins).
- Comfortable VR layout: large controls, readable, not crowded.

## 5. Implementation plan (staged, Unity — NOT started)
1. Settings screen shell + category nav + `SettingsService` (load/save/defaults) wired
   to **Audio** (sliders move real mixer buses; mutes work); "Saved" feedback.
2. Controls (input mode, grab, menu hand, haptics, reset).
3. VR Comfort (movement/turning/vignette/seated/dominant hand) driving locomotion.
4. Graphics (quality/render scale/particles/trails/cap) driving render settings.
5. Privacy (add/join/voice/visibility) with **server enforcement** + blocked-list management.

## 6. Pass/fail checks
Design (now):
- [x] All 5 category screens render with correct widgets, readable, not crowded.
Build (pending engine; none run):
- [ ] Moving a volume slider changes that bus's loudness immediately; mute silences it.
- [ ] Comfort options change locomotion/turning/vignette in play; seated re-centres height.
- [ ] Control options change input behaviour; Reset restores defaults.
- [ ] Graphics options visibly change quality/perf; cap limits rendered players.
- [ ] Privacy options take effect **and are enforced server-side** (voice off blocks voice;
      invite-only blocks joins; blocked players can't interact).
- [ ] All settings persist across relog; "Saved" feedback shows; no restart needed.
Each labelled editor-only / in-headset / two-player. Claude cannot run any here.

## 7. Completion (this turn)
- Added: `make_settings.py`, `out/settings_audio.png`, `_comfort.png`, `_controls.png`,
  `_graphics.png`, `_privacy.png`, `out/settings_all.png` (contact sheet), this brief.
- Done & verified: the **designs** (renders).
- Not done: all §5 build + §6 build checks — blocked on the missing Unity project and
  underlying systems.
