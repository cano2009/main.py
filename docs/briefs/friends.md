# Feature Brief — Friends System

## 0. Reality check
Repo is **concept art only** — no Unity project, no player/profile system in code, no
networking, no panel runtime. So the Friends screens (`friends.png`,
`friends_requests.png`, `friends_search.png`) and the fist-bump sequence
(`fistbump.png`) are **design mockups** with **placeholder example data** (names,
IDs, colours are not real). Nothing saves, validates, syncs, or prevents anything
in code yet. This brief is the design + the build plan.

## 1. Goal
Let players build a friends list — browse/act on friends, send/accept requests,
search by name/ID, and become friends in VR by **bumping fists for 5 seconds** —
all server-validated and synced across the session.

## 2. Context (how it will connect — once these exist)
- **Panel UI** (Stage 4): Friends is the content for the left-nav "Friends" item;
  tabs Friends / Requests / Search.
- **Profile** (prior brief): friend rows reuse the player's colour/name/id; "View
  Profile" opens the Profile screen for that player.
- **Networking** (Stage 2/3, not built; stack TBD — Photon Fusion recommended):
  a server-authoritative `FriendService` owns the social graph and request state.
- **Fist-bump** depends on networked hand poses + a server that both clients report
  the contact to; the server is the only thing that creates the friendship.

## 3. Requirements (design — met in mockups)
- Friends list: name, colour/avatar, online/offline + activity (In Ridge/Lobby/AFK),
  joinable (JOIN), selectable row + action bar (View Profile / Join / Invite / Remove).
- Requests: incoming (Accept/Decline) + outgoing (Pending/Cancel).
- Search: by display name or player ID, clear results, **duplicate-proof** states
  (Add / Requested / Friends).
- Fist-bump: 5s hold, green glow + "HOLD STILL…" + countdown, cancel on separation,
  server confirm, green burst + sound + "YOU ARE NOW FRIENDS!", saved to both lists.

## 4. Constraints
- **Server-authoritative:** the client never declares a friendship, accepts its own
  request, or equips "friend" state locally. The server validates identity, distance,
  the full 5s hold, and that it isn't a duplicate/blocked pair, then writes both sides.
- **No fake data:** show only real social data in the build; mock values here are
  labelled examples.
- **Anti-abuse:** rate-limit requests, dedupe, respect block/privacy, reject spoofed
  player IDs. Fist-bump must resist replay/teleport/boundless-reach exploits
  (validate both players' reported poses server-side, within a sane distance + time).
- Handle disconnects mid-request / mid-bump: no half-written friendships.

## 5. Implementation plan (staged, Unity — NOT started)
1. `FriendService` data model + stub provider (example data) → build Friends/Requests/
   Search UI against it. Local only, clearly stubbed.
2. Real request flow: send/accept/decline/cancel through the server; dedupe + rate-limit;
   live list updates.
3. Search by name/ID with server lookup + duplicate/blocked state.
4. Fist-bump: detect both fists closed + in contact (networked poses) → start a
   **server-timed** 5s hold → cancel on separation → server confirms + writes both
   sides → clients play glow/burst/sound + refresh lists.
5. Sync + resilience: replicate status/joinability, handle disconnects, errors shown
   as states.

## 6. Pass/fail checks
Design (now):
- [x] Friends/Requests/Search screens render with all sections, readable, no overlaps.
- [x] Fist-bump 3-stage flow reads clearly (approach → HOLD STILL + 5s → FRIENDS!).
Build (pending engine; none run):
- [ ] Friends list shows real friends + live status; Join only when the friend's
      lobby allows it; Remove updates both sides.
- [ ] Requests: accept creates a mutual friendship server-side; decline/cancel clean up.
- [ ] Search finds real players by name/ID; already-friend/pending can't be re-requested;
      spoofed IDs rejected; requests rate-limited.
- [ ] Fist-bump with **two real players**: 5s hold confirms; moving apart cancels; the
      server (not a client) writes it; both Friends screens update; sound + visuals fire.
- [ ] Exploit attempts fail: self-bump, duplicate, teleport/reach, replayed packets,
      one client lying about the pose.
- [ ] Disconnect mid-bump / mid-request leaves no half-friendship.
Each labelled editor-only / in-headset / two-player. Claude cannot run any here.

## 7. Completion (this turn)
- Added: `make_friends.py`, `make_fistbump.py`, `out/friends.png`,
  `out/friends_requests.png`, `out/friends_search.png`, `out/fistbump.png`, this brief.
- Done & verified: the **designs** (renders). 
- Not done: all of §5 build + §6 build checks — blocked on the missing Unity project,
  player model, and networking.
