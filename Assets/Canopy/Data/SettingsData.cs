// Canopy — player settings model (audio / comfort / controls / graphics / privacy).
using System;

namespace Canopy.Data
{
    [Serializable]
    public class SettingsData
    {
        // Audio (0..1)
        public float MasterVolume = 0.8f;
        public float MusicVolume = 0.6f;
        public float SfxVolume = 0.9f;
        public float VoiceVolume = 0.75f;
        public bool MuteAll = false;
        public bool MuteVoice = false;

        // VR comfort
        public MovementMode Movement = MovementMode.Smooth;
        public TurnMode Turn = TurnMode.Snap;
        public int SnapTurnDegrees = 45;
        public float VignetteStrength = 0.5f;
        public bool SeatedMode = false;
        public bool RightHanded = true;

        // Controls
        public bool HoldToGrab = true;
        public bool HandTracking = false;
        public bool MenuOnLeftHand = true;
        public bool Haptics = true;

        // Graphics
        public GraphicsQuality Quality = GraphicsQuality.Medium;
        public float RenderScale = 0.85f;
        public bool ParticleEffects = true;
        public bool SwingTrails = true;
        public int MaxVisiblePlayers = 16;

        // Privacy (enforced server-side in multiplayer, not just UI)
        public int WhoCanAdd = 0;        // 0 all, 1 friends-of-friends, 2 none
        public int WhoCanJoin = 1;       // 0 all, 1 friends, 2 invite-only
        public int VoiceFrom = 1;        // 0 all, 1 friends, 2 off
        public bool ShowOnlineStatus = true;
    }
}
