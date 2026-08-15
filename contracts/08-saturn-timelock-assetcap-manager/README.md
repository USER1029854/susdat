# SaturnTimelock (asset-cap)

Address: `0x7d343d17896d2cd87a49b4fb8872298a883f78f7`

A second, independently-deployed instance of the identical `SaturnTimelock`/`TimelockController` contract as `../07-saturn-timelock-primary/` — same 5-day delay, same self-administration pattern, but a **different** sole proposer/canceller EOA: `0xa18f34a03788cfc566ce5ccb21b2715f072da3ad`.

Its only power in this system: holds USDat's `ASSET_CAP_MANAGER_ROLE` (can allow a new ERC-20 to mint USDat 1:1 up to a cap). See `/onchain-state/live-state-snapshot.json` → `"governance"."saturn_timelock_assetcap"`.
