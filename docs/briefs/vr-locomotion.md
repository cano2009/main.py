# Feature Brief — VR Hand Locomotion

## 0. Reality check
I authored this in a headless container with **no Unity editor and no headset**, so I
**cannot compile, run, or VR-test** any of it. The C# is written to compile against
engine-core only (no hard XR/Netcode dependency). All in-editor/on-Quest testing and
feel-tuning is yours — steps are in §6/§7. Nothing here claims to be tested.

## 1. Goal
A physical, responsive, fun hand-based VR locomotion system (arm-swing walking,
climbing, jumping/push-off, momentum) for Quest 3 / 3S standalone — not joystick walking,
not teleport.

## 2. Context
- Fits the existing architecture: implements `Canopy.Core.ILocomotionSystem` and registers
  with `ServiceLocator`. New assembly `Canopy.Player` (refs Core + Data).
- Decoupled from XR packages: it reads a head `Transform` and two hand `Transform`s that
  **your OpenXR + XR Interaction Toolkit rig drives** (TrackedPoseDriver). Swap the rig
  without touching locomotion.
- Multiplayer-ready, not implemented: exposes `CurrentPose` (head+hands) for a future
  Netcode sync component; local movement is authoritative and never waits on a server.

## 3. Requirements (status)
Implemented in code (untested): hand-driven movement; hand contact detection; climbing
(any angle via sphere-cast slide); push-off/jump from released momentum; momentum +
gravity + air drag; wall/ground push (hand-delta drives it); velocity clamp; arm-length
slip; iterative sphere-cast collision (no tunnelling); `ComputePenetration` unstuck;
body-follows-head without moving the camera; FixedUpdate (frame-rate independent); no
per-frame GC (NonAlloc queries, structs).

## 4. Constraints honored
- No teleport as primary movement. No artificial camera motion (comfort). Local-first,
  server-independent movement. Clean, documented C#; only `FixedUpdate`; allocation-free
  physics queries. Does not delete/replace anything (there was no prior locomotion).

## 5. Files created
- `Assets/Canopy/Player/Canopy.Player.asmdef`
- `Assets/Canopy/Player/LocomotionConfig.cs` — ScriptableObject of tunables
- `Assets/Canopy/Player/CanopyHand.cs` — per-hand contact detection
- `Assets/Canopy/Player/CanopyLocomotion.cs` — the system (see its header for the algorithm)

## 6. Unity setup (you do this in the editor)
1. **Packages** resolve (XR Plugin Mgmt + OpenXR enabled for Android/Quest, XRI, Input System).
2. **Layers:** make an `Environment` layer; put all climbable/collidable geometry on it.
3. **Config:** Create → Canopy → Locomotion Config. Set `surfaceMask` = Environment.
4. **Rig:** an `XR Origin` (Camera = head). Add two child objects for hands with a
   `TrackedPoseDriver` each (Left/Right controller or hand-tracking pose).
5. On each hand object add **`CanopyHand`** (leave `tracked` empty to use its own transform,
   or point it at the driven pose).
6. On the **rig root** add **`CanopyLocomotion`**; assign `rig` (root), `head` (camera),
   `leftHand`, `rightHand`, `config`.
7. Add a child `BodyCollider` with a **SphereCollider** (radius ≈ config.bodyRadius,
   `isTrigger` off, on a layer that does NOT collide with Environment to avoid double
   handling — it is used only for depenetration), assign it to `bodyCollider`.
8. Build a grey-box test scene: floor + angled ramps + a climbable wall, all on Environment.
9. Project Settings → Time: Fixed Timestep `0.01111` (90 Hz) or `0.01389` (72 Hz) to match.

## 7. Verification — pass/fail (run these; none are run yet)
Editor (Play mode, move head/hands with the XR Device Simulator or headset link):
- [ ] Sweeping a touching hand backward moves the body forward; speed scales with hand speed.
- [ ] Both hands on the floor + push down/back → you rise/launch (jump/push-off).
- [ ] Pushing a hand into a wall moves the body away from the wall.
- [ ] Body never passes through floor/walls; slides along them; climbs ramps of varying angle.
- [ ] Releasing hands carries momentum, then gravity pulls you down; air feels controllable.
- [ ] Forcing the body into geometry recovers (unstuck) instead of sticking/jittering.
- [ ] Head tracking stays 1:1; the view is never rotated/moved artificially.
On device (Quest 3 and Quest 3S, standalone build):
- [ ] Stable **72 FPS** (target), ideally **90 FPS**; check with OVR Metrics / perfhud.
- [ ] Same behaviour as editor; no jitter when hands touch; consistent at 72 vs 90 Hz.
- [ ] Two players can't be verified yet (networking not built) — see §8.

## 8. Not done / limitations (honest)
- **Not compiled or tested** anywhere — expect to tune `LocomotionConfig` values (arm
  length, body radius, drag, push-off) on the headset to get the feel right.
- **No networking.** `CurrentPose` is the hook; the actual Netcode sync (replicate head+hands,
  interpolate remotes, server-side movement validation) is a separate future task. Nothing
  here fakes it.
- **Head-through-wall** is mitigated (body follows head with a wall check) but a determined
  physical lean can still clip the camera through thin geometry — a full head-collision fade
  is a later polish pass.
- **Hand-tracking vs controllers:** works with whatever drives the hand transforms; grip
  gating (only move when fist/grip pressed) is not added yet — currently any surface touch
  within `handRadius` grips. Add a grip-button gate if you want deliberate grabbing.
- `bodyCollider` depenetration assumes convex environment colliders (standard).
