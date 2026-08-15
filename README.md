# Audit-prep repository: StakedUSDat (sUSDat)

**Target:** `0xD166337499E176bbC38a1FBd113Ab144e5bd2Df7` — Ethereum mainnet

This repository is not a report *about* an audit target — it *is* the target's trust graph, assembled so a security review can be done without going back to a block explorer. Every contract that can bear on this vault's security, in both directions (what it depends on, and what has authority over it), has its full verified source saved here as real files. Nothing that's named is missing; nothing here is hand-written pseudocode for code that wasn't actually fetched.

## Start here

1. **[`MAP.md`](./MAP.md)** — the trust graph, explained. What each contract is, how it's wired to the target, current role holders, and pointers to every source directory below.
2. **[`UNRESOLVED.md`](./UNRESOLVED.md)** — everything that could not be fully pinned down, each with the specific open question and whatever evidence bounds it. Read this before treating the rest of the repo as complete.
3. **[`onchain-state/live-state-snapshot.json`](./onchain-state/live-state-snapshot.json)** — machine-readable snapshot of every role holder, proxy implementation, and config value, each captured from live chain state (not inferred from source) as of 2026-08-15.
4. **[`integrity-checks/openzeppelin-and-m0-libs-report.md`](./integrity-checks/openzeppelin-and-m0-libs-report.md)** — byte-level diff of every vendored OpenZeppelin / M0 Labs library against real upstream releases. Result: no tampering found (one coverage gap noted in `UNRESOLVED.md`).

## Repository layout

```
contracts/
  01-target-staked-usdat-vault/     the target: proxy + all 3 implementations (2 upgrades since deploy)
  02-withdrawal-queue/              redemption escrow the target hands shares to
  03-strc-price-oracle/             price oracle gating the vault's USDat<->STRC conversions
  04-chainlink-strc-usd-feed/       the underlying Chainlink-pattern feed + its owner controller
  05-usdat-token/                   the vault's underlying asset (M0 Labs JMIExtension-based)
  06-m0-protocol-upstream/          M0's real M token, MinterGateway, TTG Registrar, SwapFacility
  07-saturn-timelock-primary/       holds DEFAULT_ADMIN_ROLE across almost everything Saturn-side
  08-saturn-timelock-assetcap-manager/  second timelock, gates USDat's asset-cap role only
  09-uniswap-v4-poolmanager/        canonical V4 singleton the target's liquidity pool lives in
  10-apxusd-token/                  the target's Uniswap pool counterparty
  11-apxusd-access-manager/         apxUSD's OZ AccessManager (role-ID based authority)
  12-apxusd-minter-v0/              apxUSD's signed-order + rate-limited minter
  13-apxusd-yield-distributor/
  14-apxusd-deny-list/
  15-apxusd-governance-safes/       two Gnosis Safes (4-of-6 admin, 3-of-6 CCIP) + shared singleton

onchain-state/    live role/config/balance data, captured with evidence, alongside the code
integrity-checks/ upstream-vs-vendored diffs for every third-party library in the graph
scripts/          the Etherscan-V2-API helper used to gather everything above (reproducible)
```

## What this is not

This repo does not judge exploitability. It resolves *what exists and who controls it* — the graph, the current authorities, the live configuration — so that judgment can be made next, with nothing load-bearing left unread.
