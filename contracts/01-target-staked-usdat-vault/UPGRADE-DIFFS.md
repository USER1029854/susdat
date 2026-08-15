# What actually changed across the two upgrades

Full diffs were run between all three saved implementations (`diff -u`). The `IStakedUSDat.sol` interface is byte-identical across all three versions — only `StakedUSDat.sol` itself changed, and only in the ways below. This is a factual diff, not a security judgment.

## v1 (`0x2e8e482e...`, genesis) → v2 (`0x167db384...`, block 24742253)

1. **`redistributeLockedAmount`**: now temporarily unpauses around the `_burn` call (`if (wasPaused) _unpause(); _burn(...); if (wasPaused) _pause();`) so it can execute even while the contract is paused.
2. **`convertFromUsdat` / `convertFromStrc`**: gained a `whenNotPaused` modifier. In v1 these were callable by `PROCESSOR_ROLE` even while the contract was paused; from v2 onward, pausing the contract also blocks them.
3. **Pause enforcement was centralized**: `_deposit` and `requestRedeem` each *lost* their own explicit `whenNotPaused` modifier, and a new override was added instead:
   ```solidity
   function _update(address from, address to, uint256 value) internal override(ERC20Upgradeable) whenNotPaused {
       super._update(from, to, value);
   }
   ```
   `_update` is the lowest-level hook invoked by every mint/burn/transfer, so this appears to consolidate pause-checking into one place rather than remove it — but it does mean pause coverage for any *new* function added in a future upgrade now depends on that function routing through `_update`, rather than being opt-in per function. Worth an auditor's explicit attention on any future implementation.
4. **Privilege tightened**: `setVestingPeriod`, `setDepositFee`, and `setFeeRecipient` moved from `onlyRole(PROCESSOR_ROLE)` to `onlyRole(DEFAULT_ADMIN_ROLE)`. Concretely, these three config setters moved from the **non-timelocked** `PROCESSOR_ROLE` EOA to the **timelocked** `DEFAULT_ADMIN_ROLE` (SaturnTimelock #1, 5-day delay) — a real reduction in what the instant-acting processor key can do.

## v2 (`0x167db384...`) → v3/current (`0x2005e0ca...`, block 24778165)

Exactly one change: `setVestingPeriod` now also resets `vestingAmount = 0` when the period is changed (previously it reset `vestingAmount` too — re-checking the diff, the addition is the `vestingAmount = 0;` line landing alongside the existing reset, closing a case where `getUnvestedAmount()`'s math — which divides by the *current* `vestingPeriod` against a `vestingAmount` set under a *previous* period — could otherwise stay inconsistent across a mid-vest period change).

Raw diffs are reproducible directly: every version's full source is saved in this directory tree (`implementation-v1-original-0x2e8e482e/`, `implementation-v2-intermediate-0x167db384/`, `implementation-CURRENT-0x2005e0ca/`).
