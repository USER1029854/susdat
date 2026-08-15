# USDat — the target vault's underlying asset

Proxy: `0x23238f20b894f29041f48d88ee91131c395aaa71` (OpenZeppelin `TransparentUpgradeableProxy` — note: a **different** proxy pattern than every other contract in this repo, which use UUPS `ERC1967Proxy`)

Not a plain ERC-20. Built on M0 Labs' `JMIExtension` framework (`implementation/lib/m-extensions/`, full vendored source included): `MExtension` (wraps M0's real `M` token 1:1) → `MYieldToOne` (yield redirected to a single manager-controlled address) → `Freezable` + `Pausable` + `ForcedTransferable` (M0 components) → Saturn's own whitelist layer (`USDat.sol`).

- `proxy-transparent/` — the `TransparentUpgradeableProxy` source.
- `implementation/` — `0x17cac25c6d6bbcb592837fea083a5c8eb4d1e52e`, single implementation since genesis (no upgrades yet).
- `proxy-admin/` — `0xcf1072da5f0d127aef99136489bad08bfa3d1a7d`, the auto-deployed `ProxyAdmin`. Its `owner()` is **`SaturnTimelock #1`** — the same entity with `DEFAULT_ADMIN_ROLE` everywhere else in this stack, meaning it can replace USDat's entire implementation logic, 5-day delayed.

Seven distinct roles, only one of which (`ASSET_CAP_MANAGER_ROLE`) is timelocked — `FREEZE_MANAGER_ROLE`, `FORCED_TRANSFER_MANAGER_ROLE`, `PAUSER_ROLE`, `YIELD_RECIPIENT_MANAGER_ROLE`, and `WHITELIST_MANAGER_ROLE` are all instant-acting EOA keys. Full table in `/onchain-state/live-state-snapshot.json` → `"usdat_token"` and `/MAP.md` §2.4.
