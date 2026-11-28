// Canopy — friends / lobby data models.
using System;

namespace Canopy.Data
{
    [Serializable]
    public class FriendEntry
    {
        public string PlayerId;
        public string DisplayName;
        public ColorRGB BodyColor;
        public PresenceStatus Presence;
        public bool Joinable;
        public string CurrentLobbyId;    // null/empty if not in one
    }

    [Serializable]
    public class FriendRequestEntry
    {
        public string PlayerId;
        public string DisplayName;
        public bool Incoming;            // false = outgoing
        public string Via;               // "fist-bump" | "player id" | "search"
    }

    [Serializable]
    public class LobbyInfo
    {
        public string LobbyId;
        public string Name;
        public string Code;              // short join code
        public LobbyVisibility Visibility;
        public int PlayerCount;
        public int MaxPlayers;
        public bool JoinInProgress;
        public bool AllowFriendJoin;
        public bool IsFull => PlayerCount >= MaxPlayers;
    }
}
