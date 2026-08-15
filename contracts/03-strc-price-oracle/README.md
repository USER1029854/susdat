# StrcPriceOracle

Address: `0x5f7ecd0d045c393da6cb6c933c671ac305a871bf` (not a proxy)

Wraps a Chainlink-pattern feed (`../04-chainlink-strc-usd-feed/`) with staleness (26h default, 36h max) and hard price-bounds ($20–$150) checks before returning a price. This is the price every `convertFromUsdat`/`convertFromStrc`/`transferInRewards` call on the target vault is validated against, within an admin-settable tolerance (currently 20%, up to 100%).

`DEFAULT_ADMIN_ROLE` — currently `SaturnTimelock #1` (`../07-saturn-timelock-primary/`) — can repoint the underlying feed (`updateOracle`) or change the bounds/staleness, 5-day delayed. See `/onchain-state/live-state-snapshot.json` → `"strc_price_oracle"` and `/MAP.md` §2.2.
