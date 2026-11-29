# CLAUDE.md

Working rulebook for this project. Keep it short. Detailed procedures live in `.claude/skills/`, not here.

## What this is
- An **original, multiplayer VR game** with Gorilla-Tag-style **hand-based locomotion** (arm-swing movement, climbing, momentum).
- A fan game *inspired by* that genre. It is **not** FieldWorks, not Gorilla Tag, and not any other existing title.
- Working codename: **Canopy** (provisional — see `docs/ROADMAP.md`).
- Player avatar is a **legless stylized ape** (rounded body, big head/eyes, long arms, big hands, no legs — it floats). Spec: `docs/CHARACTER_SPEC.md`. Keep all player models legless.
- Engine: **Unity** (OpenXR + XR Interaction Toolkit), target **standalone Meta Quest**.

## Non-negotiables
- **Stay original.** Never copy another game's maps, characters, branding, logos, sounds, UI, or assets. Give this game its own names, art, and content.
- **No tracking/grabber code.** This repo previously contained a Discord IP-logger; it was removed. Never reintroduce IP/location/device harvesting or exfiltration. Legitimate, consented multiplayer networking only.
- **Follow existing architecture and C# style** already in the repo. Match naming, folder layout, and patterns before inventing new ones.
- **Comfort and responsiveness first.** VR locomotion must stay smooth, low-latency, and nausea-safe. Multiplayer must stay reliable and server-authoritative for anything that matters (friendships, cosmetics, moderation).
- **Server-authoritative security.** Never let a client declare success for friendships, purchases, or progression. Validate on the server.

## How to work
- Make changes in **small, connected steps**. Finish and verify one stage before starting the next (`docs/ROADMAP.md`).
- Before each feature, write the **7-part brief** (Goal, Context, Requirements, Constraints, Implementation, Verification, Completion). Template: `docs/FEATURE_BRIEF_TEMPLATE.md`.
- If key info is missing, **ask one clear question** before assuming.

## Honesty
- **Never claim something works unless you verified it.** This is a headless Linux container: Claude cannot run the Unity editor, build an APK, or test in a headset here. Say so. In-editor/in-headset checks are the user's to run; always give exact steps.
- Report failures, skipped steps, and unknowns plainly. Do not invent test results.
- When you change important files, explain what changed and how to test it.

## Skills (see `.claude/skills/`)
`vr-locomotion`, `multiplayer-networking`, `vr-menu-ui`, `cosmetics-customization`, `social-friends`, `anti-cheat-moderation`, `vr-performance-testing`. Use the matching skill before working in that area.
