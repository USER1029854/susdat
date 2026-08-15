# SaturnTimelock (primary)

Address: `0xfd5782e3bff366601da3973ae30c583de4f08a67`

A one-line wrapper around OpenZeppelin's `TimelockController` (`SaturnTimelock.sol` is 10 lines; all real logic is the vendored `TimelockController.sol`). `minDelay = 432000s` (5 days). Self-administered (`DEFAULT_ADMIN_ROLE` granted only to itself — this OZ version uses `DEFAULT_ADMIN_ROLE` directly rather than a separate `TIMELOCK_ADMIN_ROLE` constant, confirmed by reading the vendored source and by a live call to a hypothetical `TIMELOCK_ADMIN_ROLE()` getter reverting).

**Holds `DEFAULT_ADMIN_ROLE` on the target vault, the WithdrawalQueue, and StrcPriceOracle, and owns USDat's `ProxyAdmin`** — i.e. this one contract is the apex of almost the entire Saturn-side admin surface.

- `PROPOSER_ROLE` + `CANCELLER_ROLE`: sole holder `0x610182581c93687ca03f4a8e7f124f8cec61682` (EOA).
- `EXECUTOR_ROLE`: `address(0)` — open, anyone may execute a matured proposal.

Practically: one private key can propose or cancel any admin action across the whole stack; the 5-day delay (not a second signer) is the only check on it. Full event history in `/onchain-state/live-state-snapshot.json` → `"governance"."saturn_timelock_primary"`.
