// Canopy — the single shared player data model. One source of truth; services
// read/write this rather than each keeping their own copy (avoids the
// duplicated-player-data problem called out in the roadmap).
using System;
using System.Collections.Generic;

namespace Canopy.Data
{
    [Serializable]
    public struct ColorRGB
    {
        public float R, G, B;
        public ColorRGB(float r, float g, float b) { R = r; G = g; B = b; }
        public static ColorRGB MossGreen => new ColorRGB(0.42f, 0.94f, 0.60f);
    }

    [Serializable]
    public class ProfileData
    {
        public string PlayerId;          // server-assigned, stable
        public string DisplayName;
        public string ShortId;           // e.g. "A1B2-7F3C"
        public int Level;
        public int TotalXp;
        public int XpIntoLevel;
        public int XpForNextLevel;
        public string Rank;              // e.g. "Canopy Scout"
        public PresenceStatus Presence;
        public long PlaytimeSeconds;
        public long JoinedUnixSeconds;
    }

    [Serializable]
    public class PlayerData
    {
        public ProfileData Profile = new ProfileData();
        public ColorRGB BodyColor = ColorRGB.MossGreen;
        public CurrencyWallet Wallet = new CurrencyWallet();
        public InventoryData Inventory = new InventoryData();
        public Dictionary<CosmeticSlot, string> Equipped = new Dictionary<CosmeticSlot, string>();
        public SettingsData Settings = new SettingsData();
    }

    [Serializable]
    public class CurrencyWallet
    {
        public long Sap;
        public long Amber;
        public long Get(CurrencyType t) => t == CurrencyType.Sap ? Sap : Amber;
    }
}
