// Canopy — hand-based VR locomotion (Gorilla-Tag-style).
//
// HOW IT WORKS (per physics step, in FixedUpdate so it is frame-rate independent):
//   1. Each hand checks whether it is touching a climbable surface.
//   2. A touching hand that moves relative to the world drags the BODY the opposite
//      way (plant a hand, pull it back -> you move forward; pull down -> you climb up).
//      Contributions from both touching hands are averaged.
//   3. With no hand touching, the body keeps its momentum and falls under gravity;
//      releasing a planted hand carries that velocity (push-off / jump).
//   4. The resulting movement is resolved with iterative sphere casts so the body
//      cannot tunnel through walls/floors, slides along surfaces, and climbs angles.
//   5. A penetration check pushes the body out if it ends up stuck in geometry.
//   6. The body re-centres horizontally under the head WITHOUT moving the camera, so
//      physical head tracking stays natural (no artificial view motion = comfort).
//
// The camera (head) and the two hand transforms are driven by YOUR XR rig
// (OpenXR + TrackedPoseDriver). This script only reads them, so it has no hard
// dependency on the XR packages and stays testable + swappable.
//
// NETWORKING: local movement is authoritative and instant (never waits on a server).
// CurrentPose exposes head+hand poses for a FUTURE Netcode sync component. Networking
// is NOT implemented here and nothing in this file pretends it is.
using System.Threading.Tasks;
using UnityEngine;
using Canopy.Core;
using Canopy.Data;

namespace Canopy.Player
{
    public struct PlayerPose
    {
        public Vector3 HeadPosition; public Quaternion HeadRotation;
        public Vector3 LeftHandPosition; public Quaternion LeftHandRotation;
        public Vector3 RightHandPosition; public Quaternion RightHandRotation;
    }

    [DefaultExecutionOrder(100)]
    public class CanopyLocomotion : MonoBehaviour, ILocomotionSystem
    {
        [Header("Rig references (assign from your XR rig)")]
        [Tooltip("The rig root moved by locomotion. Usually this GameObject. Head + hands must be children.")]
        public Transform rig;
        [Tooltip("The HMD / camera transform (child of the rig, driven by the headset).")]
        public Transform head;
        public CanopyHand leftHand;
        public CanopyHand rightHand;
        [Tooltip("A SphereCollider used only for robust 'unstuck' depenetration. Place it on a child of the rig.")]
        public SphereCollider bodyCollider;

        [Header("Config")]
        public LocomotionConfig config;

        // --- runtime state ---
        Vector3 _velocity;                 // world-space body velocity (m/s), carries momentum
        bool _wasGripping;
        bool _seated;
        float _seatedHeightOffset;

        readonly Collider[] _penetrationBuf = new Collider[8];
        RaycastHit _hitBuf;

        public Vector3 Velocity => _velocity;
        public bool IsGrounded { get; private set; }

        // ----------------------------------------------------- lifecycle
        void Reset() { rig = transform; }

        void Awake()
        {
            if (rig == null) rig = transform;
            if (config == null)
            {
                Debug.LogError("[CanopyLocomotion] No LocomotionConfig assigned.");
                enabled = false; return;
            }
            leftHand?.Configure(config.handRadius, config.surfaceMask);
            rightHand?.Configure(config.handRadius, config.surfaceMask);
        }

        // Registered with the service locator so other systems reach locomotion via ILocomotionSystem.
        public Task InitializeAsync() { ServiceLocator.Register<ILocomotionSystem>(this); return Task.CompletedTask; }
        public void Shutdown() { }

        // ----------------------------------------------------- main physics step
        void FixedUpdate()
        {
            if (config == null || head == null) return;
            float dt = Time.fixedDeltaTime;

            Vector3 bodyCenter = BodyCenter();

            // 1-2. hand-driven movement -----------------------------------------
            Vector3 handMove = Vector3.zero;
            int touching = 0;
            touching += AccumulateHand(leftHand, bodyCenter, ref handMove);
            touching += AccumulateHand(rightHand, bodyCenter, ref handMove);

            Vector3 desiredDelta;
            if (touching > 0)
            {
                handMove /= touching;                       // average of planted hands
                desiredDelta = handMove;
                _velocity = handMove / dt;                  // remember for release momentum
                IsGrounded = false;                         // climbing/arm-swing, not "grounded" gravity
            }
            else
            {
                // 3. airborne: momentum + gravity + light horizontal drag
                if (_wasGripping) _velocity *= config.pushOffMultiplier;  // push-off kick on release
                _velocity.y += config.gravity * dt;
                Vector3 horiz = new Vector3(_velocity.x, 0f, _velocity.z);
                horiz -= horiz * Mathf.Clamp01(config.airDrag);
                _velocity.x = horiz.x; _velocity.z = horiz.z;
                desiredDelta = _velocity * dt;
            }
            _wasGripping = touching > 0;

            // clamp so nothing launches unrealistically
            if (_velocity.magnitude > config.maxVelocity)
                _velocity = _velocity.normalized * config.maxVelocity;
            float maxStep = config.maxVelocity * dt;
            if (desiredDelta.magnitude > maxStep) desiredDelta = desiredDelta.normalized * maxStep;

            // 4. collision-resolved move (sphere cast + slide) -------------------
            Vector3 safeDelta = ResolveMovement(bodyCenter, desiredDelta);
            rig.position += safeDelta;

            // if we were stopped by a wall, kill the velocity component into it (no stick/jitter)
            if ((safeDelta - desiredDelta).sqrMagnitude > 1e-6f)
            {
                Vector3 blocked = desiredDelta - safeDelta;
                _velocity -= Vector3.Project(_velocity, blocked.normalized);
            }

            // 5. unstuck ---------------------------------------------------------
            Depenetrate();

            // 6. body follows head horizontally (camera is never moved artificially)
            FollowHead(dt);

            // store hand positions AFTER every rig move this step, for next step's delta
            if (leftHand != null) leftHand.LastWorldPosition = leftHand.WorldPosition;
            if (rightHand != null) rightHand.LastWorldPosition = rightHand.WorldPosition;
        }

        int AccumulateHand(CanopyHand hand, Vector3 bodyCenter, ref Vector3 move)
        {
            if (hand == null) return 0;
            bool touch = hand.DetectTouch();
            // arm-length slip: a planted hand too far from the body releases (prevents launching)
            if (touch && (hand.WorldPosition - bodyCenter).magnitude > config.maxArmLength)
                touch = false;
            if (!touch)
            {
                hand.LastWorldPosition = hand.WorldPosition; // keep in sync so no jump when it next grips
                return 0;
            }
            move += hand.LastWorldPosition - hand.WorldPosition; // body moves opposite the hand's motion
            return 1;
        }

        // ----------------------------------------------------- collision helpers
        Vector3 BodyCenter()
        {
            float offset = config.bodyHeightBelowHead + (_seated ? _seatedHeightOffset : 0f);
            return head.position - Vector3.up * offset;
        }

        // Iterative sphere cast: move as far as possible, slide along hits, repeat.
        Vector3 ResolveMovement(Vector3 origin, Vector3 delta)
        {
            Vector3 pos = origin;
            Vector3 remaining = delta;
            for (int i = 0; i < config.maxSlideIterations && remaining.sqrMagnitude > 1e-8f; i++)
            {
                float dist = remaining.magnitude;
                Vector3 dir = remaining / dist;
                if (Physics.SphereCast(pos, config.bodyRadius, dir, out _hitBuf,
                                       dist + config.skinWidth, config.surfaceMask, QueryTriggerInteraction.Ignore))
                {
                    float move = Mathf.Max(0f, _hitBuf.distance - config.skinWidth);
                    pos += dir * move;
                    remaining = Vector3.ProjectOnPlane(remaining - dir * move, _hitBuf.normal);
                }
                else
                {
                    pos += remaining;
                    remaining = Vector3.zero;
                }
            }
            return pos - origin;
        }

        // Push the body out of anything it is overlapping (robust unstuck).
        void Depenetrate()
        {
            if (bodyCollider == null) return;
            Vector3 center = BodyCenter();
            bodyCollider.transform.position = center;
            bodyCollider.radius = config.bodyRadius;

            int n = Physics.OverlapSphereNonAlloc(center, config.bodyRadius, _penetrationBuf,
                                                  config.surfaceMask, QueryTriggerInteraction.Ignore);
            for (int i = 0; i < n; i++)
            {
                Collider other = _penetrationBuf[i];
                if (other == bodyCollider) continue;
                if (Physics.ComputePenetration(bodyCollider, center, Quaternion.identity,
                                               other, other.transform.position, other.transform.rotation,
                                               out Vector3 dir, out float distOut))
                {
                    if (distOut > config.unstickDistance)
                    {
                        Vector3 push = dir * distOut;
                        rig.position += push;
                        center += push;
                        // cancel velocity into the surface so we don't keep driving in
                        _velocity -= Vector3.Project(_velocity, -dir);
                    }
                }
            }
        }

        // Keep the body collider under the head so you can't lean through walls — but
        // never move the camera: we move the rig, and the head stays where the player
        // physically put it (natural tracking, no induced motion sickness).
        void FollowHead(float dt)
        {
            Vector3 bodyCenter = BodyCenter();
            Vector3 headFlat = new Vector3(head.position.x, bodyCenter.y, head.position.z);
            Vector3 toHead = headFlat - bodyCenter;
            if (toHead.sqrMagnitude < 1e-6f) return;

            // only correct if the move is unobstructed (don't shove the player through a wall)
            Vector3 step = Vector3.ClampMagnitude(toHead, config.bodyFollowSpeed * dt);
            Vector3 safe = ResolveMovement(bodyCenter, step);
            rig.position += safe;
        }

        // ----------------------------------------------------- pose (for future net sync; read-only)
        public PlayerPose CurrentPose => new PlayerPose
        {
            HeadPosition = head ? head.position : Vector3.zero,
            HeadRotation = head ? head.rotation : Quaternion.identity,
            LeftHandPosition = leftHand ? leftHand.WorldPosition : Vector3.zero,
            LeftHandRotation = leftHand && leftHand.tracked ? leftHand.tracked.rotation : Quaternion.identity,
            RightHandPosition = rightHand ? rightHand.WorldPosition : Vector3.zero,
            RightHandRotation = rightHand && rightHand.tracked ? rightHand.tracked.rotation : Quaternion.identity,
        };

        // ----------------------------------------------------- ILocomotionSystem (comfort hooks)
        // Hand locomotion has no joystick walking/turning, so these are comfort options,
        // not alternative movement. They are stored and applied by the rig/UI layer.
        public MovementMode Movement { get; private set; } = MovementMode.Smooth;
        public TurnMode Turn { get; private set; } = TurnMode.Snap;
        public int SnapDegrees { get; private set; } = 45;
        public float Vignette { get; private set; }

        public void SetMovementMode(MovementMode mode) { Movement = mode; }
        public void SetTurnMode(TurnMode mode, int snapDegrees) { Turn = mode; SnapDegrees = snapDegrees; }
        public void SetVignetteStrength(float strength01) { Vignette = Mathf.Clamp01(strength01); }
        public void SetSeated(bool seated)
        {
            // Seated recentres the body under the head by remembering a vertical offset
            // so short players / seated play still reach surfaces. No view motion.
            _seated = seated;
            _seatedHeightOffset = seated ? 0.25f : 0f;
        }
    }
}
