# apxUSD governance Safes

Two genuine Gnosis Safe multisigs (both proxies of the same verified Safe singleton implementation, `safe-singleton-implementation/`), resolved via live `getOwners()`/`getThreshold()` calls:

- `admin-safe-4of6-proxy/` — `0xabdd8c8ee69e5f5180eb9352aeffc5ceead65e96`, threshold **4 of 6**. Holds apxUSD AccessManager role 0 (admin: supply cap, pause, deny-list, CCIP admin, upgrades).
- `ccip-safe-3of6-proxy/` — `0xf9862efc1704ac05e687f66e5cd8c130e5663ce2`, threshold **3 of 6**. apxUSD's CCIP (Chainlink cross-chain) admin; also holds AccessManager roles 2, 7, 21–25.

**The two Safes draw from the same pool of 6 individual signer addresses** (5 of 6 owners overlap) — full owner lists in `/onchain-state/live-state-snapshot.json` → `"apxusd_token"."governance_safes"`.
