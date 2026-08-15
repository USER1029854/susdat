# Chainlink "STRC / USD" feed

`eac-aggregator-proxy/` — `0xf4d2076277fff631efc4385ab36b1f7734218d23`, a verified `EACAggregatorProxy` (Chainlink's standard access-controlled-aggregator pattern). `description()` returns `"STRC / USD"`; last read $94.775 (8 decimals). Points at a real underlying aggregator (`aggregator()` → `0x725609ae7d540a7985d7fd189e155db9d72c1d44`, not separately fetched here).

`proxy-owner-controller/` — `0x21f73d42eb58ba49ddb685dc29d3bf5c0f0373ca`, the feed's `owner()`: a small (340-byte) verified contract that can repoint which aggregator answers price queries. **Not independently confirmed to be genuine Chainlink-operated infrastructure vs. a project-controlled address using the same proxy pattern — see `/UNRESOLVED.md` §4.**

See `/onchain-state/live-state-snapshot.json` → `"strc_price_oracle".underlying_chainlink_feed` and `/MAP.md` §2.3.
