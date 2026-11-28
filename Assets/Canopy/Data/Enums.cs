// Canopy — shared enums. Engine-independent (pure C#) so the data layer is
// portable and unit-testable without Unity. No gameplay logic here.
namespace Canopy.Data
{
    public enum PresenceStatus { Offline, Online, InLobby, InRidge, Away }

    public enum CurrencyType { Sap, Amber }   // Sap = soft, Amber = premium

    public enum Rarity { Common, Rare, Epic, Legendary }

    public enum CosmeticSlot { Headwear, Face, Back, Body, Hands }

    public enum FriendState { None, Friends, IncomingRequest, OutgoingRequest, Blocked }

    public enum LobbyVisibility { Public, Private }

    public enum MovementMode { Teleport, Smooth }

    public enum TurnMode { Snap, Smooth }

    public enum GraphicsQuality { Low, Medium, High }
}
