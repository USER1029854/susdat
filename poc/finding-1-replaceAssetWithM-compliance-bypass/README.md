# PoC — Finding 1: `replaceAssetWithM` bypasses whitelist/freeze

Forked-mainnet Hardhat test proving that an unprivileged, never-whitelisted, **actively frozen** address can receive real USDC directly from USDat's vault, via `SwapFacility.replaceAssetWithM` → `USDat.replaceAssetWithM` (`JMIExtension._replaceAssetWithM`), while the legitimate deposit path (`wrap`) correctly refuses the exact same recipient.

Every contract exercised — `USDat`, `SwapFacility`, the real `M` token, real `USDC` — is the actual, unmodified, currently-deployed mainnet contract, reached through a local fork at the live chain head. Nothing about USDat's or SwapFacility's code is mocked, patched, or altered.

## Exposure (live on-chain data, queried 2026-08-15)

This is a value-for-value swap (attacker supplies M-equivalent value, recipient receives equivalent USDC) — not a free-money drain. What's exposed is the *compliance boundary* around the entire USDC-backing asset class, not protocol solvency:

| Metric | Value | Source |
|---|---|---|
| Current `assetCap(USDC)` — hard ceiling on USDC backing at any moment | **$10,000,000** | live `eth_call`, originally set to $100,000,000 (block 24636736), lowered (block 24871011) |
| Cumulative volume through this exact function, last ~60 days | **≥ $150,047,162** (1,000 events, API-paginated — true total is higher) | `AssetReplacedWithM` event log, blocks 24,637,000–25,071,798 |
| Per-call size observed | min $4,999.999999 / avg ≈ $150,047 / max $449,081.933002 | same event log |
| Instantaneous `assetBalanceOf(USDC)` at time of audit | $0 (just swept) | live `eth_call` — fluctuates; refills routinely per the volume above |

Read together: at any given moment, up to the full $10M cap can be sitting in the vault as USDC backing, and this exact function has moved over $150M through that exact checkpoint in two months of normal operation — with **zero** compliance check on who receives it.

## What's real vs. what's scaffolding

- **Real (the thing being tested):** `USDat` (`0x23238f20b894f29041f48d88ee91131c395aaa71`), `SwapFacility` (`0xb6807116b3b1b321a390594e31ecd6e0076f6278`), `M` (`0x866a2bf4e572cbcf37d5071a7a58503bfb36be1b`), `USDC` (`0xa0b86991c6218b36c1d19d4a2e9eb0ce3606eb48`) — all forked live, all called through their real external functions, no bytecode patched.
- **Real actions performed by real, already-existing addresses** (impersonated via Hardhat's `hardhat_impersonateAccount`, used only to stage realistic preconditions, never to perform the exploit step itself): a real USDC whale funds a real whitelisted user, who performs a real `wrap` deposit to seed the vault's actual on-chain USDC backing; the real `FREEZE_MANAGER_ROLE` holder calls the real `freeze()` function on the real recipient address; the real `SwapFacility` `DEFAULT_ADMIN_ROLE` holder calls the real `setAdminApprovedExtension`.
- **Test-only scaffolding** (`contracts/MockExtensionIn.sol`): a minimal stand-in for "some approved, non-KYC-gated M0 extension token" — required because `SwapFacility.replaceAssetWithM` needs an `extensionIn` to unwrap M from, and enumerating a real one on-chain was out of scope for this pass. It has zero privilege over USDat and plays no role in the actual defect; it is funded with real forked M (pulled from a real M holder) purely so the attacker has a source of M to swap.
- **The attacker and the recipient are freshly generated wallets** with no role, no prior whitelist status, and no cheatcode-granted powers — the one and only privileged action either of them performs is calling `SwapFacility.replaceAssetWithM` itself, from a genuinely empty, ordinary account.

## Running it

```
cd poc/finding-1-replaceAssetWithM-compliance-bypass
npm install
npx hardhat test
```

Requires network access to fork from (`hardhat.config.js` points at the public `https://ethereum.publicnode.com` RPC by default — swap in any mainnet archive RPC URL if that endpoint is unavailable).

## What it proves, step by step

1. A fresh attacker address and a fresh recipient address are created. Neither is whitelisted on USDat.
2. USDat's real `FREEZE_MANAGER_ROLE` holder freezes the recipient — `isFrozen(recipient) == true`.
3. **Negative control:** the real whitelisted user tries the legitimate deposit path (`SwapFacility.swap(USDC, USDat, ..., recipient)`) naming the frozen recipient — **it reverts**, confirming the compliance system genuinely works on that path.
4. The vault is legitimately seeded with $200,000 of real USDC backing, exactly as it accumulates in production.
5. The unprivileged attacker calls `SwapFacility.replaceAssetWithM(USDC, mockExtension, USDat, $50,000, recipient)`.
6. **Result:** $50,000 in real USDC lands in the recipient's wallet. The vault's real USDC balance and tracked backing both drop by exactly $50,000. The recipient is still frozen and still not whitelisted the entire time — their compliance status never changed. The attacker never gained any role or whitelist status.

## Actual output from a real run (2026-08-15, forked at live chain head)

```
Finding 1 PoC: USDat.replaceAssetWithM whitelist/freeze bypass
    attacker:  0xb4fbb54F1CBAA7E3AB2c60e2095a477d84B4a19e  (fresh EOA, no role, never whitelisted)
    recipient: 0x90061D708b27Ec3F71Fe2A73185d74915F0aCBbc  (fresh address, never whitelisted)
    compliance froze the recipient: isFrozen(recipient) = true
    control: SwapFacility.swap(...) to the frozen/unwhitelisted recipient correctly REVERTS
    legit deposit: USDat.assetBalanceOf(USDC) is now $200000.0

    ==== RESULT ====
    recipient USDC balance:  0.0 -> 50000.0
    USDat's real USDC held:  200000.0 -> 150000.0
    USDat's tracked backing: 200000.0 -> 150000.0
    recipient still frozen?  true
    recipient whitelisted?   false
    attacker gained any role/whitelist? whitelisted=false
    ✔ lets an unprivileged, never-whitelisted, FROZEN address receive real USDC straight from USDat's vault (6719ms)

  1 passing (7s)
```
