# apxUSD — the target's Uniswap pool counterparty

Proxy: `0x98a878b1cd98131b271883b390f68d2c90674665` (`ERC1967Proxy`, UUPS)

A separate, unrelated-to-Saturn project. Per its own NatSpec: *"A stablecoin backed by off-chain preferred shares with dividend yields"* — an off-chain-backed claim, same category of trust assumption as the target's own "STRC" accounting (see `/UNRESOLVED.md` §1 and §6). Live supply 312.07M of a 750M cap as of this audit.

Upgraded once:

| Dir | Address | Live from block |
|---|---|---|
| `implementation-v1-original-0x1d42504c/` | `0x1d42504c026f8f4f6809308e736646e4437f1fc0` | 24481772 (genesis) |
| `implementation-CURRENT-0xdd71fd67/` | `0xdd71fd677fde2ed2579a3c45204f41a11016ccb4` | 24770474 — **live logic** |

Authority runs through OpenZeppelin's `AccessManager` (role-ID based — see `../11-apxusd-access-manager/`), not the per-contract `AccessControl` pattern used everywhere on the Saturn side. Minting requires a signed order via `../12-apxusd-minter-v0/`, not a raw privileged call.

**This directory's vendored OpenZeppelin v5.5.0 dependencies were not covered by the integrity-check pass — see `/UNRESOLVED.md` §11.**
