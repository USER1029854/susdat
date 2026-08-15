# Unresolved — read this before concluding the audit

Everything below genuinely resisted resolution from this repo's methods (source reading, event-log replay, live `eth_call`/`getStorageAt`, and — for the OpenZeppelin/M0 libraries — byte-level upstream diffing). Nothing on this list was skipped for convenience; each entry states the specific open question and whatever evidence bounds it.

## Off-chain components in the trust path

### 1. "STRC" — what the target vault actually converts USDat into
The vault's `strcBalance` is a plain internal `uint256`, incremented/decremented solely by whoever holds `PROCESSOR_ROLE` (currently `0x09d6e34ce24d54890ff0bc6a090b5f880f8c729f`, an EOA, not timelocked). **No on-chain STRC token contract exists anywhere in this system.** The only on-chain trace of "STRC" is a Chainlink-pattern price feed (`0xf4d2076277fff631efc4385ab36b1f7734218d23`) whose `description()` returns `"STRC / USD"`, currently pricing it at $94.775, bounded $20–$150 by `StrcPriceOracle`.
**What's open:** whether STRC purchases actually happen off-chain as the code assumes, in what size, held where, and recoverable how. This cannot be determined from chain data — it is a pure off-chain trust assumption on the `PROCESSOR_ROLE` holder. **What it risks if wrong:** the entire gap between `usdatBalance` (real, on-chain) and `strcBalance` (self-reported) is bounded by nothing on-chain except an oracle price check on the *rate*, not the *amount* — see `MAP.md` §1 for the exact mechanism.

### 2. Who actually operates the Saturn-side EOAs
`0x610182581c93687ca03f4a8e7f124f8cec61682` (sole Timelock #1 proposer/canceller), `0xa18f34a03788cfc566ce5ccb21b2715f072da3ad` (sole Timelock #2 proposer/canceller), `0x09d6e34ce24d54890ff0bc6a090b5f880f8c729f` (`PROCESSOR_ROLE` on the vault, WithdrawalQueue, and USDat's yield-recipient-manager), `0x10d59f776db12b4b271b2609cb8b7ddd0a82703b` (`COMPLIANCE_ROLE` everywhere, plus USDat's freeze/pause/forced-transfer/whitelist manager) are each single, unlabeled EOAs. Whether each is a hot wallet, hardware-secured, an individual, or an operational multisig-behind-an-EOA-facade cannot be determined on-chain.
**Specific open question:** are any of these keys shared across roles that should be independent, and what operational security protects them? Not resolvable from chain data.

### 3. M0 protocol's internal governance (TTG)
USDat wraps M0 Labs' real, external `M` token via `MinterGateway` (`0xf7f9638cb444d65e5a40bf5ff98ebe4ff319f04e`) and a `Registrar` (`0x119fbeedd4f4f4298fb59b720d5654442b81ae2c`, M0's "TTG" two-token-governance entry point). Full verified source for both is saved (`contracts/06-m0-protocol-upstream/`), but this repo did not re-derive *current* TTG membership, minter/validator whitelists, or M0's own timelock/multisig structure — that is separately-governed, external infrastructure Saturn does not control, deployed long before this vault existed (M token since block 19818438, April 2024).
**Specific open question:** who currently governs M0's minter whitelist, and could a compromise there mint M (and therefore, transitively, mintable-into USDat) beyond what USDat's own `ASSET_CAP_MANAGER_ROLE`/whitelist assumes.

### 4. The Chainlink "STRC / USD" feed's real governance
`StrcPriceOracle` wraps `0xf4d2076277fff631efc4385ab36b1f7734218d23`, a verified `EACAggregatorProxy` (Chainlink's standard pattern). Its `owner()` — `0x21f73d42eb58ba49ddb685dc29d3bf5c0f0373ca`, a small (340-byte) verified contract — can repoint which underlying aggregator answers price queries.
**Specific open question:** this repo did **not** independently confirm that `0x21f73d42...` is genuinely Chainlink's own official access controller (as opposed to a project-deployed address using the same well-known proxy pattern). If it is not genuinely Chainlink-operated infrastructure, the "STRC/USD" price feed the entire conversion-tolerance mechanism depends on could be a self-controlled, mislabeled feed. Source is saved either way; provenance of the *owner* is what's unconfirmed.

### 5. Chainlink oracle node operators
Standard for any Chainlink feed: the actual off-chain node operators who sign price updates are not identifiable on-chain beyond the aggregator contract address. Treated as canonical infrastructure, not re-derived.

### 6. apxUSD's off-chain backing
Per its own NatSpec, apxUSD is *"a stablecoin backed by off-chain preferred shares with dividend yields."* Like STRC, this backing is an off-chain claim with no on-chain proof-of-reserve mechanism found in the verified source.

## Contracts/roles resolved to an address, but not traced further

### 7. apxUSD AccessManager — roles beyond ADMIN (0) and MINT (4)
Role IDs `1`, `6`, `7`, `21`–`25`, `31`, `41`, `42` were resolved to their **current holder addresses** via full event-log replay (see `onchain-state/live-state-snapshot.json`), but this repo did not individually call `getTargetFunctionRole` for every function on every apxUSD-ecosystem contract to confirm exactly which function each role ID gates. Role `31` in particular is held by 7 different addresses (6 EOAs + 1 Safe) and its purpose was not pinned down.
**Specific open question:** what, precisely, do roles 1/6/7/21–25/31/41/42 authorize, and is any of them capable of something equivalent to role 0 (admin) or role 4 (mint) that wasn't already covered.

### 8. `YieldDistributor` (apxUSD role 6 holder, `0xdbca79adc13a0fa6f921d5cf5b3fae2b8a739c2a`)
Source fetched and saved (`contracts/13-apxusd-yield-distributor/`), but not read function-by-function in this pass.

### 9. `MinterV0`'s authorized order-signer(s)
`MinterV0` (`0x2c36e1adfaa80ee0324b04cc814f5207bb7ba76e`) requires an EIP-712-signed order to mint, validated via `validateOrder`/`hashOrder` against the `ORDER_TYPEHASH`. This repo confirmed the mechanism (signature + live rate limit, not an unconditional mint) and the live rate-limit values, but did not trace which specific address(es) are accepted as valid order signers.

### 10. Uniswap V4 pool — live reserves
The pool's identity, currencies, fee, tick spacing, and (absence of) hooks were confirmed directly from its `Initialize` event. Actual current reserves/TVL were **not** independently recomputed from V4's singleton-accounting raw storage (this requires per-tick `StateLibrary`-style reads, not a simple balance call, because V4 pools share one contract's token balance across every pool using that token). The discovery step's liquidity figures ($109,327 real quote-side / $379,578 headline, flagged `thin_quote_circular_risk`) are reproduced as given in `MAP.md` and were not independently re-verified here.

## Integrity-check coverage gap

### 11. apxUSD-side library integrity was not checked
The byte-level upstream diff (`integrity-checks/openzeppelin-and-m0-libs-report.md`) covers every OpenZeppelin/OpenZeppelin-Upgradeable/M0-Labs dependency vendored under the **Saturn-side** contracts (StakedUSDat ×3, WithdrawalQueue ×2, StrcPriceOracle, SaturnTimelock, USDat) — 185 files, zero tampering found. It does **not** cover apxUSD's own vendored OpenZeppelin v5.5.0 / `AccessManagedUpgradeable` copies (`contracts/10-apxusd-token/implementation-CURRENT-0xdd71fd67/dependencies/`), since apxUSD was discovered only after that check was already dispatched. Those files are saved in full and ready to diff; the diff itself has not been run.
**Specific next step:** run the same byte-level diff methodology (`integrity-checks/openzeppelin-and-m0-libs-report.md` documents the exact approach) against apxUSD's vendored `@openzeppelin-contracts-5.5.0` and `@openzeppelin-contracts-upgradeable-5.5.0` trees.

## Judgment explicitly withheld

Per scope: this repo does not assess exploitability. Several factual observations above (the `strcBalance` accounting gap, the single-EOA-behind-a-timelock governance shape, the non-timelocked instant-acting `PROCESSOR_ROLE`/`COMPLIANCE_ROLE`/USDat-freeze-authority) are handed to the audit as-is, with evidence, precisely so that judgment can be made with full information rather than embedded here as a conclusion.
