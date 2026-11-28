// Canopy — the modular system contracts. Each roadmap system is an interface
// here; implementations come later, one stage at a time, behind a feature brief.
// Nothing in this file implements gameplay — these are the seams the systems
// talk through, using the shared Canopy.Data models. Server-authoritative
// operations return Task and are validated server-side in their implementations.
using System.Collections.Generic;
using System.Threading.Tasks;
using Canopy.Data;

namespace Canopy.Core
{
    public struct Result
    {
        public bool Ok;
        public string Error;           // null when Ok
        public static Result Success => new Result { Ok = true };
        public static Result Fail(string e) => new Result { Ok = false, Error = e };
    }

    public struct Result<T>
    {
        public bool Ok;
        public string Error;
        public T Value;
        public static Result<T> Success(T v) => new Result<T> { Ok = true, Value = v };
        public static Result<T> Fail(string e) => new Result<T> { Ok = false, Error = e };
    }

    // 1. Core game management is GameManager/ServiceLocator (this assembly).

    // 2 & 3. VR input / tracking + hand locomotion physics.
    public interface ILocomotionSystem : IGameService
    {
        void SetMovementMode(MovementMode mode);
        void SetTurnMode(TurnMode mode, int snapDegrees);
        void SetVignetteStrength(float strength01);
        void SetSeated(bool seated);
    }

    // 4. Player model + appearance (drives the real 3D rig + cosmetics on it).
    public interface IPlayerAppearance : IGameService
    {
        void ApplyBodyColor(ColorRGB color);
        void Equip(CosmeticSlot slot, string itemId);
        void Unequip(CosmeticSlot slot);
    }

    // 5. Multiplayer session (Netcode + Relay). Head/hand sync lives in impl.
    public interface INetworkSession : IGameService
    {
        bool IsConnected { get; }
        Task<Result> HostAsync(LobbyInfo lobby);
        Task<Result> JoinByCodeAsync(string code);
        Task LeaveAsync();
    }

    // 6. VR panel/UI routing (which screen is shown).
    public interface IPanelUI : IGameService
    {
        void Open(string screenId);
        void Close();
        void Toggle();
    }

    // 7. Player profile (server-backed).
    public interface IProfileService : IGameService
    {
        PlayerData Local { get; }                 // the single local source of truth
        Task<Result> RefreshAsync();
        Task<Result> SetDisplayNameAsync(string name);
    }

    // 8. Friends + social (incl. fist-bump). Server validates every friendship.
    public interface IFriendService : IGameService
    {
        IReadOnlyList<FriendEntry> Friends { get; }
        IReadOnlyList<FriendRequestEntry> Requests { get; }
        Task<Result<List<FriendEntry>>> SearchAsync(string query);
        Task<Result> SendRequestAsync(string playerId);
        Task<Result> RespondAsync(string playerId, bool accept);
        Task<Result> RemoveAsync(string playerId);
        // Fist-bump: clients report sustained contact; the SERVER times the hold
        // and is the only thing that creates the friendship.
        Task<Result> ReportFistBumpContactAsync(string otherPlayerId, bool inContact);
    }

    // 9. Lobby management (Unity Lobby).
    public interface ILobbyService : IGameService
    {
        Task<Result<List<LobbyInfo>>> ListPublicAsync();
        Task<Result<LobbyInfo>> CreateAsync(string name, int maxPlayers, LobbyVisibility vis);
        Task<Result> JoinAsync(string lobbyId);
        Task<Result> JoinByCodeAsync(string code);
        Task<Result> LeaveAsync();
    }

    // 10. Cosmetics inventory (server-authoritative ownership).
    public interface IInventoryService : IGameService
    {
        InventoryData Inventory { get; }
        Task<Result> EquipAsync(CosmeticSlot slot, string itemId);
        Task<Result> UnequipAsync(CosmeticSlot slot);
    }

    // 11. Shop + currency. Server validates price/balance/ownership atomically.
    public interface IShopService : IGameService
    {
        Task<Result<List<CosmeticItem>>> GetCatalogAsync(CosmeticSlot? filter);
        Task<Result> PurchaseAsync(string itemId);     // idempotent server-side
    }
    public interface ICurrencyService : IGameService
    {
        CurrencyWallet Wallet { get; }
        Task<Result> RefreshAsync();
    }

    // 12. Security / moderation.
    public interface IModerationService : IGameService
    {
        Task<Result> ReportAsync(string playerId, string reason);
        Task<Result> BlockAsync(string playerId);
        bool IsBlocked(string playerId);
    }

    // 13. Maps / gameplay (round/mode management) — contract stub for later.
    public interface IGameplayDirector : IGameService
    {
        void LoadMap(string mapId);
    }

    // 14. Audio + settings.
    public interface IAudioService : IGameService
    {
        void SetBusVolume(string bus, float volume01);   // "Master","Music","Sfx","Voice"
        void PlayUi(string soundId);
    }
    public interface ISettingsService : IGameService
    {
        SettingsData Settings { get; }
        void Apply(SettingsData settings);               // pushes to the live systems
        Task SaveAsync();
        Task LoadAsync();
        void ResetToDefaults();
    }
}
