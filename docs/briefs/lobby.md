# Feature Brief — Lobby System

## 0. Reality check
Repo is **concept art only** — no Unity project, no networking, no profile/friends in
code. `lobby.png` / `lobby_create.png` / `lobby_friends.png` are **design mockups**
with **placeholder data** (lobby names, codes, counts are examples). Nothing creates,
joins, browses, or validates in code yet. This is design + build plan.

## 1. Goal
Let players create public/private lobbies, join by code or from a public browser, and
join friends' lobbies when permitted — server-authoritative and consistent across clients.

## 2. Context (connections — once they exist)
- **Panel UI** (Stage 4): Lobby is the content for the left-nav Join/Create items;
  tabs Join / Create / Friends.
- **Networking** (Stage 2/3, not built; Photon Fusion recommended): a relay/matchmaking
  service owns lobby creation, codes, the public list, capacity, and membership.
- **Friends** (prior brief): the Friends tab reads friend presence + joinability.
- **Profile**: players enter a lobby with their colour/cosmetics.

## 3. Requirements (design — met in mockups)
- Join: enter a code (segmented input), browse public lobbies (name, code, count,
  public/private, Join), FULL state disabled.
- Create: public/private toggle, lobby name, player limit stepper, generated code (+
  regenerate), host settings (allow friends, join-in-progress, voice, spectators).
- Friends: friends in lobbies with name/lobby/count and Join / FULL / PRIVATE /
  UNAVAILABLE states.

## 4. Constraints
- **Server-authoritative:** server generates/owns codes, enforces capacity & visibility,
  and is the single source of truth for membership. Clients can't fake a join or exceed
  the limit.
- Reject invalid/expired codes and duplicate connections; handle a lobby filling up
  between browse and join (race) with a clear error.
- Keep lobby state consistent on join/leave/host-migration/disconnect; no ghost members.
- Use the existing networking stack (once chosen); no second conflicting system.

## 5. Implementation plan (staged, Unity — NOT started)
1. Create + join a basic lobby via the networking relay (host/client), player spawn.
2. Private codes: generate unique code, join-by-code, validation + errors.
3. Public browsing: list/refresh public lobbies with live counts; Join with full/invalid
   handling.
4. Friends tab: show friends' lobbies + joinability; join a friend.
5. Host settings + resilience: capacity, join-in-progress, host migration, disconnect
   cleanup, loading indicators, error messages.

## 6. Pass/fail checks
Design (now):
- [x] Join / Create / Friends screens render with all sections, readable, no overlaps.
Build (pending engine; none run):
- [ ] Create a lobby → a second real client joins by code → both see each other.
- [ ] Public list shows real open lobbies with correct live counts; Join works.
- [ ] FULL lobby can't be joined; invalid/expired code shows a clear error; no duplicate
      connection.
- [ ] Join a friend from the Friends tab when permitted; blocked when private/full/away.
- [ ] Leave/disconnect/host-migration keeps membership consistent (no ghosts); errors
      and loading states are visible and comfortable in VR.
Each labelled editor-only / in-headset / two-player. Claude cannot run any here.

## 7. Completion (this turn)
- Added: `make_lobby.py`, `out/lobby.png`, `out/lobby_create.png`,
  `out/lobby_friends.png`, this brief.
- Done & verified: the **designs** (renders).
- Not done: all §5 build + §6 build checks — blocked on the missing Unity project and
  networking.
