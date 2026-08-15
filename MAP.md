# Trust Graph Map — StakedUSDat (sUSDat)

**Target:** `0xD166337499E176bbC38a1FBd113Ab144e5bd2Df7` (Ethereum mainnet) — the proxy for **StakedUSDat**, an ERC-4626-style staking vault ("sUSDat") for the **USDat** stablecoin, operated by an entity referred to in the code as "Saturn".

This document is the map. Every contract it names has its full verified source saved under `contracts/`, organized by numbered directory in roughly the order this document introduces them. Live on-chain facts (role holders, config values, balances) are captured with sources in `onchain-state/live-state-snapshot.json`. Anything that could not be fully resolved is listed, with the specific open question, in `UNRESOLVED.md` — read that alongside this file, not after it.

All addresses below are Ethereum mainnet. All role-holder claims were verified two ways: (1) replaying every `RoleGranted`/`RoleRevoked` event for that contract from its deployment block to the current chain head, and (2) a live `hasRole()` (or Safe `getOwners()`/`getThreshold()`, or AccessManager role-membership) call against current state. Neither method is guesswork — see `onchain-state/live-state-snapshot.json` for the raw data and `scripts/etherscan_helpers.py` for the tooling.

---

## 1. The target itself

**`contracts/01-target-staked-usdat-vault/`**

The address handed over is a plain OpenZeppelin `ERC1967Proxy` (UUPS pattern). Its live implementation slot currently points to `0x2005e0ca201a37694125ff267ae57872bea0a0ce` — **not** the address the proxy's constructor originally pointed to. The vault has been upgraded **twice** since it was deployed 11 days ago:

| Block | Implementation | Note |
|---|---|---|
| 24629457 (deploy) | `0x2e8e482eb836cdf58b94ad5c3c5fe18088287a00` | genesis — `implementation-v1-original-0x2e8e482e/` |
| 24742253 | `0x167db384014444cbd3b59c9132c1abf0ef59ac6e` | 1st upgrade — `implementation-v2-intermediate-0x167db384/` |
| 24778165 | `0x2005e0ca201a37694125ff267ae57872bea0a0ce` | 2nd upgrade, **current** — `implementation-CURRENT-0x2005e0ca/` |

All three implementations are separately verified and saved in full — an auditor can diff them to see exactly what changed across upgrades, which is itself part of the security picture (two logic swaps in eleven days). `implementation-CURRENT-0x2005e0ca/src/StakedUSDat.sol` is the contract that actually runs today.

StakedUSDat is a UUPS-upgradeable ERC-4626 vault (OpenZeppelin `AccessControlUpgradeable` + `ERC4626Upgradeable` + `PausableUpgradeable`) where users deposit USDat and receive sUSDat shares. Standard `withdraw`/`redeem` are disabled (`revert OperationNotAllowed()`); redemption instead goes through `requestRedeem` → an escrow NFT minted by the WithdrawalQueue (§2), processed asynchronously.

### The mechanism that matters most: `strcBalance` has no token behind it

The vault tracks two internal `uint256` counters, `usdatBalance` and `strcBalance`, representing (nominally) real USDat sitting in the contract and the USD value of "STRC" holdings the operator has purchased off-chain. **There is no on-chain STRC token contract anywhere in this system.** `strcBalance` is incremented and decremented purely by the holder of `PROCESSOR_ROLE` calling `convertFromUsdat`/`convertFromStrc`:

- `convertFromUsdat(usdatAmount, strcAmount, strcPurchasePrice)` — sends up to the **entire live `usdatBalance`** directly to `msg.sender` (the caller), and in exchange increases `strcBalance` by a number `msg.sender` itself supplies. The only on-chain check is that the supplied `strcPurchasePrice` is within `toleranceBps` (currently 20%, admin-settable up to 100%) of the `StrcPriceOracle`'s live price — this bounds the *stated price*, not the *amount of USDat that leaves the contract*.
- Nothing on-chain ever verifies that real STRC was actually purchased, or that it exists, or that its custody is recoverable.

This is precisely the pattern this audit was asked to surface: a role, external to the token itself, with standing authority to move the vault's real backing asset to itself, bounded by a price oracle but not by an amount cap. It is fully documented in the vendored source (`_strcTotalAssets()`, `convertFromUsdat`, `convertFromStrc`, `transferInRewards` in `StakedUSDat.sol`) and confirmed empirically — see the unprivileged-caller simulation below. **This is a fact about the code as designed, not a claim about intent or exploitability; that judgment is explicitly out of scope for this repo.**

### Current role holders (target)

| Role | Holder | Type | Behind a timelock? |
|---|---|---|---|
| `DEFAULT_ADMIN_ROLE` | `0xfd5782e3bff366601da3973ae30c583de4f08a67` | **SaturnTimelock #1** (§6) | n/a — *is* the timelock |
| `PROCESSOR_ROLE` | `0x09d6e34ce24d54890ff0bc6a090b5f880f8c729f` | EOA | **No** — acts instantly |
| `COMPLIANCE_ROLE` | `0x10d59f776db12b4b271b2609cb8b7ddd0a82703b` | EOA | **No** — acts instantly |

`DEFAULT_ADMIN_ROLE` gates upgrades, `rescueTokens`, `redistributeLockedAmount` (burns a blacklisted holder's entire share balance), and all fee/tolerance/vesting config. `PROCESSOR_ROLE` and `COMPLIANCE_ROLE` are **not** timelocked at all — both can act the instant the key signs a transaction. All three roles were rotated at least once since genesis deployment; the original deployer `0x8cba689b49f15e0a3c8770496df8e88952d6851d` held two of them briefly and was fully revoked by block 24792545. Full event-by-event history is in `onchain-state/live-state-snapshot.json`.

### Empirical confirmation

An `eth_call` was simulated against the live proxy from an arbitrary address (`0x1234...5678`) that has never held any role on this contract, for every state-changing admin function. Every one of them reverted with OpenZeppelin's `AccessControlUnauthorizedAccount(address,bytes32)` — the access control behaves exactly as the source claims, confirmed against live chain state rather than assumed from reading Solidity. The ordinary user path (`deposit`) was also simulated from the same unprivileged address and reverted for an ordinary balance/allowance reason, **not** an access-control reason — confirming normal user functions are not improperly gated. Full results in `onchain-state/live-state-snapshot.json`.

---

## 2. Downstream — what the target leans on

### 2.1 WithdrawalQueueERC721 — `contracts/02-withdrawal-queue/`
`0x4bc9fec04f0f95e9b42a3ef18f3c96fb57923d2e` (proxy, also UUPS ERC1967, also upgraded once: `0xe7ae41677085ef1472e9c7b947868924695d857e` → **current** `0x256fa0ba1b6dfb50ee883955c5a99d3c1b017fd5`). This is the redemption escrow: `requestRedeem` on the target transfers the user's shares here and mints an ERC-721 receipt; `PROCESSOR_ROLE` later calls `processRequests` to settle it. Its immutable `USDAT`/`STAKED_USDAT` references were confirmed live to point at the real target and USDat proxies (no lookalike substitution). It shares the exact same `PROCESSOR_ROLE`/`COMPLIANCE_ROLE` EOAs and `SaturnTimelock #1` admin as the target. `COMPLIANCE_ROLE` here can additionally call `seizeRequests`/`seizeBlacklistedFunds` — pulling a blacklisted user's pending or already-processed withdrawal to an arbitrary address.

### 2.2 StrcPriceOracle — `contracts/03-strc-price-oracle/`
`0x5f7ecd0d045c393da6cb6c933c671ac305a871bf` (not a proxy). Wraps a Chainlink-style feed with staleness (26h default, 36h max) and price-bounds ($20–$150) checks. `DEFAULT_ADMIN_ROLE` (SaturnTimelock #1) can repoint the underlying oracle or change the bounds/staleness — a 5-day-delayed but real ability to redefine what "the price" means for every STRC conversion in the target.

### 2.3 The Chainlink "STRC / USD" feed — `contracts/04-chainlink-strc-usd-feed/`
`0xf4d2076277fff631efc4385ab36b1f7734218d23`, a verified `EACAggregatorProxy` — the standard Chainlink access-controlled-aggregator pattern, `description()` returns `"STRC / USD"`, live answer read as $94.775 at last update. Its own `owner()` (`0x21f73d42eb58ba49ddb685dc29d3bf5c0f0373ca`, a small verified contract) can repoint which underlying aggregator answers price queries. **What "STRC" actually is as a real-world instrument was not determined — it is not resolvable from chain data alone.** See `UNRESOLVED.md`.

### 2.4 USDat — `contracts/05-usdat-token/`
`0x23238f20b894f29041f48d88ee91131c395aaa71`, the asset the target vault stakes. This is **not a plain ERC-20** — it's a `TransparentUpgradeableProxy` running M0 Labs' `JMIExtension` framework (full vendored source included: `MExtension` → `MYieldToOne` → `Freezable`/`Pausable`/`ForcedTransferable` → Saturn's own whitelist layer), wrapping the M0 protocol's real `M` token 1:1 (plus, potentially, other assets an `ASSET_CAP_MANAGER_ROLE` chooses to allow). Its `ProxyAdmin` (`0xcf1072da5f0d127aef99136489bad08bfa3d1a7d`) is owned by the same `SaturnTimelock #1` that admins everything else — meaning the same single proposer key that can upgrade the vault can also, after 5 days, replace USDat's *entire implementation logic*.

USDat's own role model is richer than the vault's, and **none of it except `ASSET_CAP_MANAGER_ROLE` is timelocked**:

| Role | Holder | Power |
|---|---|---|
| `FREEZE_MANAGER_ROLE` | `0x10d59f77...` (EOA) | freeze/unfreeze any account, instantly |
| `FORCED_TRANSFER_MANAGER_ROLE` | `0x10d59f77...` (EOA) | claw back funds from any frozen account, no cap, instantly |
| `PAUSER_ROLE` | `0x10d59f77...` (EOA) | halt all wraps/unwraps/transfers, instantly |
| `YIELD_RECIPIENT_MANAGER_ROLE` | `0x09d6e34c...` (EOA) | redirect 100% of accrued M yield, instantly |
| `WHITELIST_MANAGER_ROLE` | `0x10d59f77...` (EOA) | gate who may wrap/unwrap (currently **enabled**) |
| `ASSET_CAP_MANAGER_ROLE` | `SaturnTimelock #2` (§6.2) | allow a new ERC-20 to mint USDat 1:1 up to a cap — 5-day delayed |

Because `WithdrawalQueue._requireNotBlacklisted` checks `USDAT.isFrozen(account)` too, `FREEZE_MANAGER_ROLE` on USDat can indirectly block withdrawal processing for any target-vault holder as well.

### 2.5 M0 protocol upstream — `contracts/06-m0-protocol-upstream/`
USDat's `mToken()` (`0x866a2bf4e572cbcf37d5071a7a58503bfb36be1b`) and `swapFacility()` (`0xb6807116b3b1b321a390594e31ecd6e0076f6278`, itself a `TransparentUpgradeableProxy`) are the real M0 Labs protocol contracts — external, pre-existing infrastructure Saturn does not control, deployed in April 2024 and mid-2025 respectively, long before this vault existed. Full verified source for `MToken`, `MinterGateway`, the `Registrar` (M0's "TTG" governance entry point) and the `SwapFacility` implementation is saved for the record. M0's own deep internal governance (who currently sits on TTG, minter/validator whitelisting) was **not** re-derived — it is treated as canonical, separately-governed upstream infrastructure and flagged as a trust dependency in `UNRESOLVED.md` rather than re-audited here.

---

## 3. Upstream — what holds power over the target without being the target

This is the direction most likely to hide the worst case, per the brief, so it gets restated plainly: **every `DEFAULT_ADMIN_ROLE` in this entire system — on the target, the WithdrawalQueue, the StrcPriceOracle, and (via ProxyAdmin ownership) USDat's implementation — funnels into one contract**, `SaturnTimelock #1` (`0xfd5782e3bff366601da3973ae30c583de4f08a67`, §6.1 below), and that timelock's **sole proposer and sole canceller is a single EOA** (`0x610182581c93687ca03f4a8e7f124f8cec61682`). Execution, once the 5-day delay passes, is open to anyone — so the delay (not a second signer) is the only check on that one key for the entire admin surface of the protocol.

Separately, and just as directly reachable, `PROCESSOR_ROLE` and `COMPLIANCE_ROLE` on both the vault and the WithdrawalQueue are plain EOAs with **no delay at all**. `PROCESSOR_ROLE` (`0x09d6e34c...`) is the address that can move the vault's entire live USDat balance to itself via `convertFromUsdat` (§1). `COMPLIANCE_ROLE` (`0x10d59f77...`) can blacklist, pause, and seize.

## 6. Governance — the timelocks, resolved

### 6.1 SaturnTimelock (primary) — `contracts/07-saturn-timelock-primary/`
`0xfd5782e3bff366601da3973ae30c583de4f08a67`. A one-line wrapper around OpenZeppelin's `TimelockController` (`minDelay, proposers, executors, admin=address(0)`) — self-administered, `minDelay = 432000s (5 days)`. `PROPOSER_ROLE` and `CANCELLER_ROLE`: sole holder `0x610182581c93687ca03f4a8e7f124f8cec61682` (EOA). `EXECUTOR_ROLE`: granted to `address(0)`, i.e. open to any caller once a proposal matures. Controls `DEFAULT_ADMIN_ROLE` on the target, the WithdrawalQueue, the StrcPriceOracle, and owns USDat's `ProxyAdmin`.

### 6.2 SaturnTimelock (asset-cap) — `contracts/08-saturn-timelock-assetcap-manager/`
`0x7d343d17896d2cd87a49b4fb8872298a883f78f7`. A second, independently-deployed instance of the identical contract, same 5-day delay, self-administered the same way, but with a **different** sole proposer/canceller EOA (`0xa18f34a03788cfc566ce5ccb21b2715f072da3ad`). Its only power is USDat's `ASSET_CAP_MANAGER_ROLE`.

---

## 4. Market — where the target's shares actually trade

### 4.1 Uniswap V4 pool — `contracts/09-uniswap-v4-poolmanager/`
The discovery data's "pair" identifier (`0xb3511fc5f98c6d924e80ff4ef400baba00aacb9fb019eafc99ed8450275bc0d7`) is a 32-byte value — too long to be a contract address — because Uniswap V4 pools aren't separate contracts; they're entries inside one singleton `PoolManager` (`0x000000000004444c5dc75CB358380D2e3dE08A90`, canonical, verified). The pool's `Initialize` event was located and decoded directly: it pairs **apxUSD** (`currency0`) against **the target token itself** (`currency1 = 0xd166...`, confirmed identical to the vault proxy address), 0.19% fee, tick spacing 1, and — importantly — **`hooks = address(0)`**. No custom hook contract sits in this pool's swap path, which rules out an entire class of Uniswap-V4-hook risk for this specific pool. Reserve/TVL figures were not independently recomputed from V4's raw per-tick storage; the discovery step's liquidity numbers are taken as given (see `UNRESOLVED.md`).

### 4.2 apxUSD — `contracts/10-apxusd-token/` through `contracts/15-apxusd-governance-safes/`
The pool's other side. Per its own NatSpec: *"A stablecoin backed by off-chain preferred shares with dividend yields"* — its backing, like STRC, is an off-chain claim not verifiable from chain data. It is a separate, unrelated-to-Saturn project (proxy deployed February 2026, upgraded once: `0x1d42504c...` → current `0xdd71fd67...`). Live supply 312.07M of a 750M cap.

Unlike the Saturn side, apxUSD's authority model is OpenZeppelin's `AccessManager` (role-ID based) rather than per-contract `AccessControl`, and it resolves to genuine multisigs rather than raw EOAs at the top: `ADMIN` role (supply cap, pause, upgrades) is a **4-of-6 Gnosis Safe** (`0xabdd8c8ee6...`); mint authority is delegated to a `MinterV0` contract (`0x2c36e1adfaa8...`) that requires an EIP-712-signed order plus a live rate limit rather than an unconditional mint, itself gated by the same AccessManager. A `YieldDistributor` contract and a Chainlink-CCIP-admin Safe (3-of-6, signer-overlapping with the admin Safe) round out the roles found. Full role-by-role detail, including several AccessManager role IDs whose exact gated function was not individually pinned down beyond membership, is in `onchain-state/live-state-snapshot.json` and `UNRESOLVED.md`.

### 4.3 Deploy factory — noted, not a graph node
`0x76334fcc0999f2beb2e0e10d793125594a97de81`, used once at genesis to deploy the target proxy and WithdrawalQueue proxy. Its entire logic is 8 bytes (`363d3d37363d34f0`) — a generic minimal CREATE forwarder, fully legible without decompilation. It holds no role anywhere in this system.

---

## 5. Integrity checks

See `integrity-checks/` for the byte-for-byte comparison of every vendored OpenZeppelin / OpenZeppelin-Upgradeable / M0-Labs library file against real upstream releases (not against copies bundled with this project). Results and any diffs found are reported there in full, with the actual diff shown for anything that didn't match.

---

## Reading order for the audit

1. `contracts/01-target-staked-usdat-vault/implementation-CURRENT-0x2005e0ca/src/StakedUSDat.sol` — the live logic.
2. This file, for how it's wired to everything else.
3. `onchain-state/live-state-snapshot.json` — who holds what, right now, with evidence.
4. `contracts/02-withdrawal-queue/` and `contracts/05-usdat-token/` — the two contracts the target hands real value to/through.
5. `UNRESOLVED.md` — what this repo could not pin down, and exactly what's still open about each.
