# StakedUSDat (sUSDat) — THE TARGET

Proxy: `0xD166337499E176bbC38a1FBd113Ab144e5bd2Df7` (OpenZeppelin `ERC1967Proxy`, UUPS)

An ERC-4626-style vault: deposit USDat, receive sUSDat shares. Standard `withdraw`/`redeem` are disabled; redemption goes through `requestRedeem` → an NFT escrow in `../02-withdrawal-queue/`. Tracks internal `usdatBalance` (real) and `strcBalance` (self-reported, no on-chain token — see `MAP.md` §1 and `UNRESOLVED.md` §1) with rewards vesting linearly to resist front-running.

Upgraded **twice** since genesis deployment (11 days ago as of this audit) — all three implementations are saved here in full, with an exact diff of what changed in `UPGRADE-DIFFS.md`:

| Dir | Address | Live from block |
|---|---|---|
| `implementation-v1-original-0x2e8e482e/` | `0x2e8e482eb836cdf58b94ad5c3c5fe18088287a00` | 24629457 (genesis) |
| `implementation-v2-intermediate-0x167db384/` | `0x167db384014444cbd3b59c9132c1abf0ef59ac6e` | 24742253 |
| `implementation-CURRENT-0x2005e0ca/` | `0x2005e0ca201a37694125ff267ae57872bea0a0ce` | 24778165 — **this is the live logic** |

`proxy/` holds the generic `ERC1967Proxy` source (identical template reused by several other proxies in this repo).

Current role holders, live config values, and the empirical unprivileged-caller access-control simulation are in `/onchain-state/live-state-snapshot.json` under `"target"`. Full narrative: `/MAP.md` §1.
