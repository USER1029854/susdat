# Uniswap V4 PoolManager (canonical)

Address: `0x000000000004444c5dc75CB358380D2e3dE08A90` — the real, canonical Uniswap V4 singleton pool manager, verified. Not project-specific; saved here because the target's secondary-market liquidity lives inside it as one entry among many pools.

The discovery data's "pair" identifier (`0xb3511fc5f98c6d924e80ff4ef400baba00aacb9fb019eafc99ed8450275bc0d7`) is this pool's 32-byte `poolId`, not a contract address — V4 pools aren't separate contracts. Decoded directly from the pool's `Initialize` event (block 25628627):

- `currency0` = apxUSD (`../10-apxusd-token/`)
- `currency1` = `0xd166337499e176bbc38a1fbd113ab144e5bd2df7` — **the target vault itself**
- fee = 0.19%, tickSpacing = 1
- **hooks = `address(0)` — no hooks contract in this pool's swap path**

Live reserves were not independently recomputed from V4's raw per-tick storage — see `/UNRESOLVED.md` §10. Full decode in `/onchain-state/live-state-snapshot.json` → `"market_uniswap_v4_pool"`.
