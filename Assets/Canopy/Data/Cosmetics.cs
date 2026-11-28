// Canopy — cosmetics catalog + inventory data models.
using System;
using System.Collections.Generic;

namespace Canopy.Data
{
    [Serializable]
    public class CosmeticItem
    {
        public string ItemId;            // stable catalog id
        public string Name;
        public string Description;
        public CosmeticSlot Slot;
        public Rarity Rarity;
        public CurrencyType PriceCurrency;
        public long Price;
        public string ModelAssetKey;     // addressable/prefab key for the real 3D model
    }

    [Serializable]
    public class InventoryData
    {
        // Owned item ids. Server-authoritative in multiplayer; this is the local mirror.
        public List<string> OwnedItemIds = new List<string>();
        public bool Owns(string itemId) => OwnedItemIds.Contains(itemId);
    }
}
