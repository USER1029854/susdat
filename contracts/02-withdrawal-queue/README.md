# WithdrawalQueueERC721

Proxy: `0x4bc9fec04f0f95e9b42a3ef18f3c96fb57923d2e` (`ERC1967Proxy`, UUPS)

Every `requestRedeem` on the target vault escrows the user's shares here and mints an ERC-721 receipt. `PROCESSOR_ROLE` later batch-settles requests via `processRequests` (validated against the same `StrcPriceOracle` tolerance mechanism as the vault). `COMPLIANCE_ROLE` can `seizeRequests`/`seizeBlacklistedFunds` — pull a blacklisted user's pending or already-processed withdrawal to an arbitrary address.

Upgraded once:

| Dir | Address | Live from block |
|---|---|---|
| `implementation-v1-original-0xe7ae4167/` | `0xe7ae41677085ef1472e9c7b947868924695d857e` | 24629457 (genesis) |
| `implementation-CURRENT-0x256fa0ba/` | `0x256fa0ba1b6dfb50ee883955c5a99d3c1b017fd5` | 24742311 — **live logic** |

Immutable `USDAT`/`STAKED_USDAT` references confirmed live to point at the real target and USDat proxies. Same `PROCESSOR_ROLE`/`COMPLIANCE_ROLE` EOAs and `SaturnTimelock #1` admin as the target vault — see `/onchain-state/live-state-snapshot.json` → `"withdrawal_queue"` and `/MAP.md` §2.1.
