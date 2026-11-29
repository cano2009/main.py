// Canopy — one tracked hand for locomotion. It follows a transform driven by the
// XR rig (TrackedPoseDriver on the controller/hand), and each physics step reports
// whether it is touching a climbable surface and where it is in world space.
// Allocation-free: a reusable buffer for the overlap query.
using UnityEngine;

namespace Canopy.Player
{
    public class CanopyHand : MonoBehaviour
    {
        [Tooltip("The tracked transform this hand follows (driven by your XR rig). " +
                 "If left empty, this GameObject's own transform is used.")]
        public Transform tracked;

        // Set by CanopyLocomotion from the config.
        float _radius = 0.06f;
        LayerMask _mask;

        readonly Collider[] _overlap = new Collider[8];

        public bool IsTouching { get; private set; }
        public Vector3 WorldPosition => tracked != null ? tracked.position : transform.position;
        public Vector3 ContactNormal { get; private set; }

        // World position of the hand at the end of the previous physics step, used to
        // measure how far a planted hand has moved so the body can follow it.
        public Vector3 LastWorldPosition;

        public void Configure(float radius, LayerMask mask)
        {
            _radius = radius;
            _mask = mask;
            LastWorldPosition = WorldPosition;
        }

        /// <summary>Returns true if the hand is within range of a surface on the mask.</summary>
        public bool DetectTouch()
        {
            Vector3 p = WorldPosition;
            int n = Physics.OverlapSphereNonAlloc(p, _radius, _overlap, _mask, QueryTriggerInteraction.Ignore);
            IsTouching = n > 0;

            if (IsTouching)
            {
                // Approximate contact normal from the nearest surface point (for push-off direction).
                float best = float.MaxValue;
                Vector3 normal = Vector3.up;
                for (int i = 0; i < n; i++)
                {
                    Vector3 cp = _overlap[i].ClosestPoint(p);
                    float d = (p - cp).sqrMagnitude;
                    if (d < best) { best = d; normal = (p - cp); }
                }
                ContactNormal = normal.sqrMagnitude > 1e-6f ? normal.normalized : Vector3.up;
            }
            return IsTouching;
        }
    }
}
