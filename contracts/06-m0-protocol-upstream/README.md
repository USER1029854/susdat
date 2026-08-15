# M0 protocol — canonical upstream infrastructure

USDat wraps M0 Labs' real, pre-existing `M` token. This directory holds verified source for the pieces USDat's own code directly references, pulled for the record — not re-audited in depth, since this is external, separately-governed infrastructure that predates this vault by well over a year (M token live since block 19818438 / April 2024).

- `mtoken/` — `0x866a2bf4e572cbcf37d5071a7a58503bfb36be1b`, confirmed live via USDat's `mToken()` call.
- `minter-gateway/` — `0xf7f9638cb444d65e5a40bf5ff98ebe4ff319f04e`, M0's sole M-minting contract (referenced by `mToken.minterGateway()`).
- `ttg-registrar/` — `0x119fbeedd4f4f4298fb59b720d5654442b81ae2c`, M0's governance registrar (referenced by `mToken.ttgRegistrar()`).
- `swap-facility-proxy/` + `swap-facility-implementation/` — `0xb6807116b3b1b321a390594e31ecd6e0076f6278` → `0x45bf08d042a8958f01f8e8319b791e4584550da8`, confirmed live via USDat's `swapFacility()` call. The sole caller authorized to invoke USDat's `wrap`/`unwrap`/`replaceAssetWithM`.

**Who currently sits on M0's TTG governance and its minter/validator whitelist was not re-derived — see `/UNRESOLVED.md` §3.**
