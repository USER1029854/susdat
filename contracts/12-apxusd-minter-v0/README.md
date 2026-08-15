# MinterV0

Address: `0x2c36e1adfaa80ee0324b04cc814f5207bb7ba76e`

Holds apxUSD's mint authority (AccessManager role 4). Rather than an unconditional privileged mint, this contract requires an **EIP-712-signed order** (`requestMint`/`executeMint`/`validateOrder`/`hashOrder`/`ORDER_TYPEHASH`) plus enforces a live **rate limit** (`rateLimit`, `maxMintAmount`, `rateLimitAvailable`) as a backstop. Live-read as not paused at time of audit.

**The specific address(es) authorized as valid order signers were not traced in this pass — see `/UNRESOLVED.md` §9.**
