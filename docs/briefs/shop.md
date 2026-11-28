# Feature Brief — Shop & Cosmetics

## 0. Reality check
Repo is **concept art only** — no Unity project, no currency/inventory/profile code, no
networking. `shop.png` / `shop_preview.png` are **design mockups** with **placeholder
data** (items, prices, balances are examples). Nothing buys, owns, equips, saves, or
validates in code. This is design + build plan. The Cosmetics *equip* screen
(`cosmetics.png`) and Colours (`colors.png`) were designed earlier; the Shop is where
items are *acquired*.

## 1. Goal
A VR shop to browse cosmetics by category, preview them on the character, and buy them
with in-game currency — server-validated, saved to the account, and reflected in the
inventory/profile and to other players.

## 2. Context (connections — once they exist)
- **Panel UI** (Stage 4): Shop is the left-nav "Shop" content; category tabs.
- **Currency** (Stage 6 economy, not built): `SAP` (soft) + `AMBER` (premium); server
  owns balances.
- **Inventory** (not built): server-authoritative owned-set; shared with Profile +
  Customization (one source of truth, no duplication).
- **Profile/Customization**: equip/unequip reads the same inventory; preview reuses the
  avatar rig.
- **Networking**: equipped cosmetics replicate to other players.

## 3. Requirements (design — met in mockups)
- Categories: Featured, Headwear, Face, Back, Body, Special (match the real cosmetic
  system — drop any that the game doesn't actually have).
- Each item: name, preview, price, owned/unowned, equipped, short description, rarity.
- Preview: show the item on the character, rotatable, updates on selection.
- Currency: show balance, buy with the correct currency, **confirm before spending**,
  block if unaffordable.
- Inventory: owned items persist; equip/unequip; synced to other players.

## 4. Constraints (security — critical)
- **Server validates every purchase:** checks price, balance, ownership (no re-buy),
  then atomically debits + grants. The client never sets its own balance or ownership.
- Prevent currency exploits: no client-authored prices/balances, idempotent purchase
  (dedupe double-submits), reject purchases of owned/invalid items, rate-limit.
- Owned items persist across sessions (server-stored), survive relog.
- Equipped set is server-authoritative and replicated; clients can't spoof wearing
  unowned items.
- Handle network/purchase failures with clear states; never grant on a failed debit or
  debit on a failed grant.

## 5. Implementation plan (staged, Unity — NOT started)
1. Shop UI (grid + categories + rarity frames) + cosmetic preview on the avatar rig,
   against a stub catalog (clearly stubbed).
2. Inventory model + equip/unequip, wired to Profile/Customization (shared source).
3. Currency balances + buy flow UI with confirm + affordability check (local).
4. Server purchase: validate price/balance/ownership, atomic debit+grant, idempotent,
   persist; errors surfaced.
5. Sync: replicate equipped set to other players; persistence across relog verified.

## 6. Pass/fail checks
Design (now):
- [x] Shop grid + buy/preview screens render with categories, rarity, prices, states,
      balance — readable, no overlaps.
Build (pending engine; none run):
- [ ] Preview shows the selected item on the player's own character and rotates.
- [ ] Buying debits the correct currency once and grants ownership (server), with confirm.
- [ ] Can't buy if unaffordable or already owned; double-submit doesn't double-charge.
- [ ] Owned items persist after relog; equipping is visible to a second real player.
- [ ] Tampered price/balance/ownership requests are rejected server-side.
- [ ] Purchase/network failure shows a clear state and leaves balance+inventory consistent.
Each labelled editor-only / in-headset / two-player. Claude cannot run any here.

## 7. Completion (this turn)
- Added: `make_shop.py`, `out/shop.png`, `out/shop_preview.png`, this brief.
- Done & verified: the **designs** (renders).
- Not done: all §5 build + §6 build checks — blocked on the missing Unity project,
  currency, inventory, and networking.
