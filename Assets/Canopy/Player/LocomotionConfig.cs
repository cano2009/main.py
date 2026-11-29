// Canopy — tunable settings for the hand-based VR locomotion.
// A ScriptableObject so designers can tweak feel without touching code, and so
// the same values can be shared across test scenes. All distances are metres,
// speeds metres/second. Defaults are a sensible starting point — final feel MUST
// be tuned on a headset.
using UnityEngine;

namespace Canopy.Player
{
    [CreateAssetMenu(menuName = "Canopy/Locomotion Config", fileName = "LocomotionConfig")]
    public class LocomotionConfig : ScriptableObject
    {
        [Header("Body")]
        [Tooltip("Radius of the collision sphere that represents the player's body.")]
        public float bodyRadius = 0.22f;
        [Tooltip("Vertical offset of the body collision sphere below the head (metres).")]
        public float bodyHeightBelowHead = 0.35f;

        [Header("Hands / grip")]
        [Tooltip("Radius around each hand used to detect touching a surface.")]
        public float handRadius = 0.06f;
        [Tooltip("Max distance a hand can be from the body before its grip slips (prevents launching).")]
        public float maxArmLength = 1.0f;

        [Header("Movement")]
        [Tooltip("Gravity acceleration while airborne (negative = down).")]
        public float gravity = -9.81f;
        [Tooltip("Hard cap on body speed (m/s) to prevent unrealistic launches.")]
        public float maxVelocity = 12f;
        [Tooltip("Air drag per second applied to momentum while not gripping (0=no drag, 1=instant stop).")]
        [Range(0f, 1f)] public float airDrag = 0.06f;
        [Tooltip("Multiplier applied to release velocity when pushing off (jump strength).")]
        public float pushOffMultiplier = 1.1f;

        [Header("Collision")]
        [Tooltip("Layers the body and hands collide / climb on. Set to your environment layer(s).")]
        public LayerMask surfaceMask = ~0;
        [Tooltip("Small skin width kept between the body and surfaces to avoid jitter.")]
        public float skinWidth = 0.01f;
        [Tooltip("Max collision resolve iterations per physics step (slide along multiple walls).")]
        [Range(1, 6)] public int maxSlideIterations = 4;
        [Tooltip("If the body is penetrating geometry deeper than this, force it out (unstuck).")]
        public float unstickDistance = 0.02f;

        [Header("Comfort")]
        [Tooltip("How quickly the body re-centres horizontally under the head (m/s). Natural head tracking is never overridden.")]
        public float bodyFollowSpeed = 6f;
    }
}
