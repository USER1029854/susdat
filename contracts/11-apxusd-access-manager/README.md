# apxUSD AccessManager

Address: `0xe167330e2eac88666de253e9607c6d9ae0ca2824`

OpenZeppelin's `AccessManager` — a role-ID-based authority contract (distinct from the `AccessControl` role-hash pattern used everywhere else in this repo). Every `restricted` function on apxUSD (`mint`, `setSupplyCap`, `pause`/`unpause`, `setDenyList`, `setCCIPAdmin`, contract upgrades) checks in here.

Resolved via full `RoleGranted`/`RoleRevoked` event replay from deployment (block 24481039) to current:

- **Role 0 (built-in ADMIN)** → `0xabdd8c8ee69e5f5180eb9352aeffc5ceead65e96`, a **4-of-6 Gnosis Safe** (`../15-apxusd-governance-safes/admin-safe-4of6-proxy/`).
- **Role 4 (mint)** → `0x2c36e1adfaa80ee0324b04cc814f5207bb7ba76e`, the `MinterV0` contract (`../12-apxusd-minter-v0/`).
- Roles 1, 6, 7, 21–25, 31, 41, 42 → resolved to holder addresses but not individually traced to their exact gated function — see `/UNRESOLVED.md` §7.

Full role table with every holder: `/onchain-state/live-state-snapshot.json` → `"apxusd_token"."access_manager"`.
