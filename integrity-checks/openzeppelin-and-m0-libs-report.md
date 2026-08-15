# Vendored Dependency Integrity Check

Scope: byte-level verification of vendored third-party library source (OpenZeppelin Contracts,
OpenZeppelin Contracts Upgradeable, M0 Labs `evm-m-extensions`, M0 Labs `common`) bundled inside
the Etherscan-extracted source trees for the StakedUSDat / USDat / SaturnTimelock / StrcPriceOracle /
WithdrawalQueue contract set, against the real upstream GitHub repositories.

Date of check: 2026-08-15. All upstream code was fetched live from `github.com` /
`raw.githubusercontent.com` (git clone of tagged releases / specific commits), never from any
copy bundled in this repo.

## Bottom line

**No backdoors, weakened checks, or functional code modifications were found in any vendored
dependency file.** Every single byte-level difference discovered (25 files total, all inside the
`openzeppelin-contracts` trees) is a one-line, comment-only change to the auto-generated
`// OpenZeppelin Contracts (last updated vX.Y.Z) (path/File.sol)` version-marker string, with the
surrounding code byte-identical to the real release. This is fully explained and reproduced below:
OpenZeppelin's release automation bumps that comment across the whole repo in a dedicated,
code-free commit at tag time, and the vendored snapshot here was evidently pulled from a commit
that already contains the target release's code but pre-dates that cosmetic bump commit (typical
of `forge install`/`git submodule` pinning a specific commit rather than a tag). Two independent
libraries (`openzeppelin-contracts-upgradeable` and M0 Labs' `evm-m-extensions`/`common`) matched
their respective upstream sources **100.0% byte-for-byte**, tag comments included, with **zero**
diffs of any kind.

## Summary table

| # | Source tree | Library | Version identified | Files checked | Matching | Differing | Unresolved |
|---|---|---|---|---|---|---|---|
| 1 | `extracted_impl` | openzeppelin-contracts | content-identical to **v5.5.0** (pre-tag-bump commit — see §1) | 32 | 18 exact + 14 cosmetic-only | 0 code-level | 0 |
| 2 | `extracted_impl` | openzeppelin-contracts-upgradeable | **v5.5.0** (exact tag, byte-identical) | 11 | 11 | 0 | 0 |
| 3 | `extracted_impl_v1` | openzeppelin-contracts | content-identical to **v5.5.0** (identical snapshot to #1) | 32 | 18 exact + 14 cosmetic-only | 0 code-level | 0 |
| 4 | `extracted_impl_v1` | openzeppelin-contracts-upgradeable | **v5.5.0** (exact tag, byte-identical) | 11 | 11 | 0 | 0 |
| 5 | `extracted_withdrawal_queue` | openzeppelin-contracts | content-identical to **v5.5.0** (pre-tag-bump commit) | 32 | 21 exact + 11 cosmetic-only | 0 code-level | 0 |
| 6 | `extracted_withdrawal_queue` | openzeppelin-contracts-upgradeable | **v5.5.0** (exact tag, byte-identical) | 8 | 8 | 0 | 0 |
| 7 | `extracted_strc_oracle` | openzeppelin-contracts | **v5.4.0 or v5.5.0** — content identical in both (see §3) | 5 | 5 | 0 | 0 (version digit ambiguous, content verified clean) |
| 8 | `extracted_timelock` | @openzeppelin/contracts (npm, plain) | **v5.6.0 or v5.6.1** — content identical in both; confirmed **not** v5.7.0 (see §4) | 13 | 13 | 0 | 0 (version digit ambiguous, content verified clean) |
| 9 | `extracted_usdat` | m0-foundation/evm-m-extensions | commit `bd27438` — "chore: merge JMI (#74)", 2025-12-11 (exact, no tags exist upstream) | 14 | 14 | 0 | 0 |
| 10 | `extracted_usdat` | m0-foundation/common | **v1.4.0** (exact tag, byte-identical) | 13 | 13 | 0 | 0 |
| 11 | `extracted_usdat` | openzeppelin-contracts-upgradeable (nested in common) | **v5.3.0** (exact tag, byte-identical) | 5 | 5 | 0 | 0 |
| 12 | `extracted_usdat` | openzeppelin-contracts (nested twice, in common's oz-upgradeable) | **v5.3.0** (exact tag, byte-identical) | 7 | 7 | 0 | 0 |
| 13 | `extracted_usdat` | openzeppelin-contracts (top-level orphan, 2 files — see §5) | **v5.4.0–v5.7.0** — content identical across the whole range | 2 | 2 | 0 | 0 (version digit ambiguous, content verified clean) |
| | **Total** | | | **185** | **185** | **0 code-level (25 cosmetic tag-comment-only)** | **0** |

`extracted_impl_v1/lib` was additionally confirmed **byte-for-byte identical to `extracted_impl/lib`**
(`diff -rq` over the whole `lib/` tree returns no differences at all), so rows 1–2 and 3–4 are the
same vendored snapshot deployed twice; only the project's own `StakedUSDat.sol` differs between the
two, which is expected (they are different implementation versions) and out of scope for this check.

No `foundry.lock`, `foundry.toml`, `package.json`, `.gitmodules`, or `remappings.txt` exists anywhere
in the extracted trees (Etherscan's flattened/extracted output never includes them), so every version
was pinned from NatSpec "last updated" headers plus exhaustive content diffing against multiple
candidate releases, cross-checked against the real upstream repos' own commit history — never guessed.

---

## 1. `extracted_impl` and `extracted_impl_v1` — StakedUSDat's OpenZeppelin dependencies

### 1a. `lib/openzeppelin-contracts` (32 files)

**Version identification.** NatSpec headers show a mix of `v5.0.0` through `v5.4.0` tags (e.g.
`utils/Address.sol` tagged `v5.4.0`, `utils/LowLevelCall.sol` / `utils/Memory.sol` present but
carrying **no** version tag at all). Diffing against the real `v5.4.0` tag showed 12 real code
differences (e.g. `Address.sol` missing the `LowLevelCall` refactor that ships in `v5.5.0`) plus 2
files (`LowLevelCall.sol`, `Memory.sol`) that don't exist in `v5.4.0` at all. Diffing against the
real `v5.5.0` tag instead produced **zero code differences** — the only remaining deltas are 14
files where the vendored copy's version-marker comment lags behind (see below).

**Root cause of the 14 comment diffs, verified directly against OpenZeppelin's own history:**
commit [`fcbae5394`](https://github.com/OpenZeppelin/openzeppelin-contracts/commit/fcbae5394ae8ad52d8e580a3477db99814b9d565)
("Release v5.5.0 (#6033)", 2025-10-31) is OpenZeppelin's release-automation commit that tags
`v5.5.0`. Inspecting that commit's diff for `contracts/utils/Address.sol` confirms it changes
**only** the comment line, nothing else:
```diff
 // SPDX-License-Identifier: MIT
-// OpenZeppelin Contracts (last updated v5.5.0-rc.0) (utils/Address.sol)
+// OpenZeppelin Contracts (last updated v5.5.0) (utils/Address.sol)
```
and `git log -- contracts/utils/Address.sol` shows the actual functional change (adding the
`LowLevelCall` library) landed in an earlier commit (`8f8d61c`, "Implement LowLevelCall library
(#5094)") that did **not** touch the tag comment — the comment stayed stuck at `v5.4.0` (its value
since the `v5.4.0` release-merge commit) until the later `v5.5.0-rc.0`/`v5.5.0` tag-bump commits
touched it. The vendored copy here was evidently pulled from a commit that already has the
`LowLevelCall` code (and everything else in `v5.5.0`) but predates those tag-bump commits —
consistent with a Foundry `forge install` pinned to a specific pre-tag commit hash rather than the
`v5.5.0` tag itself. This is a normal artifact of dependency pinning, not tampering.

**All 14 files, in full** (same 14 files affected in `extracted_impl` and `extracted_impl_v1` —
the two are byte-identical):

```diff
--- upstream/interfaces/IERC4626.sol
+++ vendored/interfaces/IERC4626.sol
@@ -1,5 +1,5 @@
 // SPDX-License-Identifier: MIT
-// OpenZeppelin Contracts (last updated v5.5.0) (interfaces/IERC4626.sol)
+// OpenZeppelin Contracts (last updated v5.4.0) (interfaces/IERC4626.sol)

--- upstream/interfaces/draft-IERC6093.sol
+++ vendored/interfaces/draft-IERC6093.sol
@@ -1,5 +1,5 @@
 // SPDX-License-Identifier: MIT
-// OpenZeppelin Contracts (last updated v5.5.0) (interfaces/draft-IERC6093.sol)
+// OpenZeppelin Contracts (last updated v5.4.0) (interfaces/draft-IERC6093.sol)

--- upstream/proxy/utils/UUPSUpgradeable.sol
+++ vendored/proxy/utils/UUPSUpgradeable.sol
@@ -1,5 +1,5 @@
 // SPDX-License-Identifier: MIT
-// OpenZeppelin Contracts (last updated v5.5.0) (proxy/utils/UUPSUpgradeable.sol)
+// OpenZeppelin Contracts (last updated v5.3.0) (proxy/utils/UUPSUpgradeable.sol)

--- upstream/token/ERC20/extensions/IERC20Permit.sol
+++ vendored/token/ERC20/extensions/IERC20Permit.sol
@@ -1,5 +1,5 @@
 // SPDX-License-Identifier: MIT
-// OpenZeppelin Contracts (last updated v5.5.0) (token/ERC20/extensions/IERC20Permit.sol)
+// OpenZeppelin Contracts (last updated v5.4.0) (token/ERC20/extensions/IERC20Permit.sol)

--- upstream/token/ERC20/utils/SafeERC20.sol
+++ vendored/token/ERC20/utils/SafeERC20.sol
@@ -1,5 +1,5 @@
 // SPDX-License-Identifier: MIT
-// OpenZeppelin Contracts (last updated v5.5.0) (token/ERC20/utils/SafeERC20.sol)
+// OpenZeppelin Contracts (last updated v5.3.0) (token/ERC20/utils/SafeERC20.sol)

--- upstream/utils/Address.sol
+++ vendored/utils/Address.sol
@@ -1,5 +1,5 @@
 // SPDX-License-Identifier: MIT
-// OpenZeppelin Contracts (last updated v5.5.0) (utils/Address.sol)
+// OpenZeppelin Contracts (last updated v5.4.0) (utils/Address.sol)

--- upstream/utils/Bytes.sol
+++ vendored/utils/Bytes.sol
@@ -1,5 +1,5 @@
 // SPDX-License-Identifier: MIT
-// OpenZeppelin Contracts (last updated v5.5.0) (utils/Bytes.sol)
+// OpenZeppelin Contracts (last updated v5.4.0) (utils/Bytes.sol)

--- upstream/utils/LowLevelCall.sol
+++ vendored/utils/LowLevelCall.sol
@@ -1,5 +1,4 @@
 // SPDX-License-Identifier: MIT
-// OpenZeppelin Contracts (last updated v5.5.0) (utils/LowLevelCall.sol)
 
 pragma solidity ^0.8.20;

--- upstream/utils/Memory.sol
+++ vendored/utils/Memory.sol
@@ -1,5 +1,4 @@
 // SPDX-License-Identifier: MIT
-// OpenZeppelin Contracts (last updated v5.5.0) (utils/Memory.sol)
 
 pragma solidity ^0.8.24;

--- upstream/utils/ReentrancyGuard.sol
+++ vendored/utils/ReentrancyGuard.sol
@@ -1,5 +1,5 @@
 // SPDX-License-Identifier: MIT
-// OpenZeppelin Contracts (last updated v5.5.0) (utils/ReentrancyGuard.sol)
+// OpenZeppelin Contracts (last updated v5.1.0) (utils/ReentrancyGuard.sol)

--- upstream/utils/Strings.sol
+++ vendored/utils/Strings.sol
@@ -1,5 +1,5 @@
 // SPDX-License-Identifier: MIT
-// OpenZeppelin Contracts (last updated v5.5.0) (utils/Strings.sol)
+// OpenZeppelin Contracts (last updated v5.4.0) (utils/Strings.sol)

--- upstream/utils/cryptography/ECDSA.sol
+++ vendored/utils/cryptography/ECDSA.sol
@@ -1,5 +1,5 @@
 // SPDX-License-Identifier: MIT
-// OpenZeppelin Contracts (last updated v5.5.0) (utils/cryptography/ECDSA.sol)
+// OpenZeppelin Contracts (last updated v5.1.0) (utils/cryptography/ECDSA.sol)

--- upstream/utils/cryptography/MessageHashUtils.sol
+++ vendored/utils/cryptography/MessageHashUtils.sol
@@ -1,5 +1,5 @@
 // SPDX-License-Identifier: MIT
-// OpenZeppelin Contracts (last updated v5.5.0) (utils/cryptography/MessageHashUtils.sol)
+// OpenZeppelin Contracts (last updated v5.3.0) (utils/cryptography/MessageHashUtils.sol)

--- upstream/utils/math/Math.sol
+++ vendored/utils/math/Math.sol
@@ -1,5 +1,5 @@
 // SPDX-License-Identifier: MIT
-// OpenZeppelin Contracts (last updated v5.5.0) (utils/math/Math.sol)
+// OpenZeppelin Contracts (last updated v5.3.0) (utils/math/Math.sol)
```

**Functional read:** all 14 are non-functional. Each is a single comment-line change to a version
marker; every other byte of every file (imports, logic, NatSpec prose, whitespace) is identical to
the real `v5.5.0` release. Verified with a plain byte-equality diff (not a fuzzy/whitespace-tolerant
one), so nothing is being hidden by ignoring meaningful whitespace changes.

Files: `/tmp/claude-0/-home-user-susdat/86cd4643-1bd3-5219-9adb-5612dbfe11fd/scratchpad/raw/extracted_impl/lib/openzeppelin-contracts/contracts/**`
and the equivalent path under `extracted_impl_v1`.

### 1b. `lib/openzeppelin-contracts-upgradeable` (11 files)

Diffed against the real `v5.5.0` tag (commit `aa677e9d28ed78fc427ec47ba2baef2030c58e7c`,
"Transpile fcbae5394", itself transpiled from the exact `openzeppelin-contracts` v5.5.0 commit).
**Result: 11/11 files byte-for-byte identical, zero differences of any kind** (including the
version-tag comments — these match exactly). Files: `AccessControlUpgradeable.sol`,
`Initializable.sol`, `UUPSUpgradeable.sol`, `ERC20Upgradeable.sol`, `ERC20PermitUpgradeable.sol`,
`ERC4626Upgradeable.sol`, `ContextUpgradeable.sol`, `NoncesUpgradeable.sol`,
`PausableUpgradeable.sol`, `EIP712Upgradeable.sol`, `ERC165Upgradeable.sol`.

---

## 2. `extracted_withdrawal_queue` — WithdrawalQueue's OpenZeppelin dependencies

Same two libraries, same conclusion.

- `lib/openzeppelin-contracts` (32 files): content-identical to `v5.5.0`. 21 files match exactly
  including their tag comment; 11 files show the exact same class of cosmetic pre-tag-bump diff
  described in §1a (10 overlap with the list above — `IERC4626.sol`, `draft-IERC6093.sol`,
  `UUPSUpgradeable.sol`, `SafeERC20.sol`, `Address.sol`, `Bytes.sol`, `LowLevelCall.sol`,
  `ReentrancyGuard.sol`, `Strings.sol`, `Math.sol` — plus one new one specific to this tree because
  it vendors the ERC-721 module that StakedUSDat doesn't need:

  ```diff
  --- upstream/token/ERC721/utils/ERC721Utils.sol
  +++ vendored/token/ERC721/utils/ERC721Utils.sol
  @@ -1,5 +1,5 @@
   // SPDX-License-Identifier: MIT
  -// OpenZeppelin Contracts (last updated v5.5.0) (token/ERC721/utils/ERC721Utils.sol)
  +// OpenZeppelin Contracts (last updated v5.4.0) (token/ERC721/utils/ERC721Utils.sol)
  ```
  Same functional read as §1a: comment-only, non-functional.

- `lib/openzeppelin-contracts-upgradeable` (8 files — `AccessControlUpgradeable.sol`,
  `Initializable.sol`, `UUPSUpgradeable.sol`, `ERC721Upgradeable.sol`,
  `ERC721EnumerableUpgradeable.sol`, `ContextUpgradeable.sol`, `PausableUpgradeable.sol`,
  `ERC165Upgradeable.sol`): **8/8 byte-for-byte identical to v5.5.0, zero differences.**

Files: `/tmp/claude-0/-home-user-susdat/86cd4643-1bd3-5219-9adb-5612dbfe11fd/scratchpad/raw/extracted_withdrawal_queue/lib/**`

---

## 3. `extracted_strc_oracle` — StrcPriceOracle's OpenZeppelin dependency

Only 5 files are vendored (plain, non-upgradeable OZ): `access/AccessControl.sol`,
`access/IAccessControl.sol`, `utils/Context.sol`, `utils/introspection/ERC165.sol`,
`utils/introspection/IERC165.sol`. Header tags top out at `v5.4.0`.

Diffed against **both** the real `v5.4.0` and `v5.5.0` tags: **5/5 files byte-for-byte identical
in both cases** — this small file set happens not to include anything that changed between those
two releases, so the exact minor version can't be pinned down to a single digit from content alone.
This is reported as content-verified-clean rather than "unresolved": I did not guess a version and
diff against it once — I diffed against every plausible candidate release and all of them matched
with zero deviation, so I'm confident these 5 files are unmodified regardless of which of the two
releases was actually pinned.

Files: `/tmp/claude-0/-home-user-susdat/86cd4643-1bd3-5219-9adb-5612dbfe11fd/scratchpad/raw/extracted_strc_oracle/lib/openzeppelin-contracts/contracts/**`

---

## 4. `extracted_timelock` — SaturnTimelock's plain OpenZeppelin dependency (npm/node_modules)

13 files under `node_modules/@openzeppelin/contracts/`: `access/AccessControl.sol`,
`access/IAccessControl.sol`, `governance/TimelockController.sol`,
`token/ERC1155/IERC1155Receiver.sol`, `token/ERC1155/utils/ERC1155Holder.sol`,
`token/ERC721/IERC721Receiver.sol`, `token/ERC721/utils/ERC721Holder.sol`, `utils/Address.sol`,
`utils/Context.sol`, `utils/Errors.sol`, `utils/LowLevelCall.sol`,
`utils/introspection/ERC165.sol`, `utils/introspection/IERC165.sol`. Header tags top out at
`v5.6.0` (on `AccessControl.sol`, `TimelockController.sol`, `LowLevelCall.sol`) — a materially
newer pin than every other tree in this repo.

Diffed against `v5.6.0`, `v5.6.1`, and `v5.7.0`:
- **`v5.6.0`: 13/13 byte-for-byte identical.**
- **`v5.6.1`: 13/13 byte-for-byte identical** (this patch release only touched
  `InteroperableAddress.sol`, which isn't vendored here, so it's indistinguishable from `v5.6.0`
  for this file set).
- `v5.7.0`: 1 file differs (`access/AccessControl.sol`) — confirms the vendored copy predates
  `v5.7.0`:
  ```diff
  --- upstream/access/AccessControl.sol   (v5.7.0)
  +++ vendored/access/AccessControl.sol
  @@ -1,5 +1,5 @@
   // SPDX-License-Identifier: MIT
  -// OpenZeppelin Contracts (last updated v5.7.0) (access/AccessControl.sol)
  +// OpenZeppelin Contracts (last updated v5.6.0) (access/AccessControl.sol)
  @@ -143,7 +143,8 @@
  -     * Emits a {RoleRevoked} event if the calling account had `role` and this call successfully revoked it.
  +     * If the calling account had been revoked `role`, emits a {RoleRevoked}
  +     * event.
  ```
  (a NatSpec wording tweak in `v5.7.0`, not present in the vendored copy — confirms the vendored
  copy is older than `v5.7.0`, not that it's missing anything from `v5.7.0`).

**Conclusion: version is v5.6.0 or v5.6.1 (byte-identical either way — no `package.json`/lockfile
present in the extracted tree to disambiguate the exact resolved patch version), confirmed clean,
confirmed not v5.7.0.** No deviations of any kind from either candidate.

Files: `/tmp/claude-0/-home-user-susdat/86cd4643-1bd3-5219-9adb-5612dbfe11fd/scratchpad/raw/extracted_timelock/node_modules/@openzeppelin/contracts/**`

---

## 5. `extracted_usdat` — USDat / M0 Labs `evm-m-extensions` dependency chain

This tree has the deepest dependency nesting and required reconstructing the actual pin chain
(no lockfiles were present in the extracted tree itself, so every hop below was cross-checked
directly against the real upstream repos' own submodule/lockfile metadata, not assumed):

```
extracted_usdat (USDat.sol, IUSDat.sol — project's own code, out of scope)
 └─ lib/m-extensions/src/**                          → github.com/m0-foundation/evm-m-extensions
     └─ lib/common/src/**                            → github.com/m0-foundation/common
         └─ lib/openzeppelin-contracts-upgradeable/  → github.com/OpenZeppelin/openzeppelin-contracts-upgradeable
             └─ lib/openzeppelin-contracts/           → github.com/OpenZeppelin/openzeppelin-contracts
 └─ lib/openzeppelin-contracts-upgradeable/lib/openzeppelin-contracts/  (top-level "orphan", see 5e)
```

The repo identity itself (`m0-foundation/evm-m-extensions`, note: **not** `m-extensions` — that's
just the local directory alias used in this checkout) and `m0-foundation/common` were confirmed via
web search and cross-checked by cloning both and finding perfect content and structural matches
(file tree shape, `@author M0 Labs` NatSpec tags, matching BUSL-1.1 / GPL-3.0 SPDX headers, the
distinctive "JUST MINT IT" ASCII-art banner in `JMIExtension.sol`, etc.).

### 5a. `lib/m-extensions/src/**` (14 files) → `m0-foundation/evm-m-extensions`

No tags exist in this repo (verified via `git ls-remote --tags` — empty). Diffing against the
repo's current `main` HEAD (`3951962`) initially showed 4 of 14 files differing (`ForcedTransferable.sol`,
`IForcedTransferable.sol`, `Freezable.sol`, `Pausable.sol`) — all real, but explainable: `git log`
on those files shows they were changed by two specific later commits
(`e892ec4` "Add hooks for freeze/unfreeze, pause/unpause (#104)" and
`551c840` "refactor: extract ArrayLengthMismatch into shared IArrayErrors interface (#117)").
Walking back to the commit immediately before those, **`bd2743807893dc3fa61b69d1ca316f5ae04c4791`**
("chore: merge JMI (#74)", 2025-12-11), and re-diffing:

**Result: 14/14 files byte-for-byte identical**, including `MExtension.sol`,
`components/forcedTransferable/{ForcedTransferable,IForcedTransferable}.sol`,
`components/freezable/{Freezable,IFreezable}.sol`, `components/pausable/{Pausable,IPausable}.sol`,
`interfaces/{IMExtension,IMTokenLike}.sol`, `projects/jmi/{JMIExtension,IJMIExtension}.sol`,
`projects/yieldToOne/{MYieldToOne,interfaces/IMYieldToOne}.sol`, `swap/interfaces/ISwapFacility.sol`.

Version pin: **commit `bd27438` exactly**, zero differences.

### 5b. `lib/m-extensions/lib/common/src/**` (13 files) → `m0-foundation/common`

`evm-m-extensions`'s own `foundry.lock` **at that exact commit** (`bd27438`) pins
`lib/common` to `{"tag": "v1.4.0", "rev": "613d2d95a476612270324ecbe92317eb5e9bc98f"}` — and that
rev independently matches the real `v1.4.0` git tag on `github.com/m0-foundation/common`
(confirmed via `git ls-remote --tags`). Cloned that tag and diffed all 13 files
(`ERC20ExtendedUpgradeable.sol`, `ERC3009Upgradeable.sol`, `ERC712ExtendedUpgradeable.sol`,
`StatefulERC712Upgradeable.sol`, 7 files under `interfaces/`, `libs/{SignatureChecker,UIntMath}.sol`):

**Result: 13/13 byte-for-byte identical.**

### 5c. `lib/m-extensions/lib/common/lib/openzeppelin-contracts-upgradeable/contracts/**` (5 files)

`m0-foundation/common@v1.4.0`'s own `.gitmodules` pins this submodule to branch `release-v5.3`; the
actual gitlink commit checked into the `common` repo's tree is `60b305a8f3ff0c7688f02ac470417b6bbf1c4d27`,
which is confirmed (via `git ls-remote --tags`) to be exactly the dereferenced commit of the
`openzeppelin-contracts-upgradeable` **`v5.3.0`** tag. Diffed `AccessControlUpgradeable.sol`,
`Initializable.sol`, `ContextUpgradeable.sol`, `PausableUpgradeable.sol`, `ERC165Upgradeable.sol`:

**Result: 5/5 byte-for-byte identical.**

### 5d. `lib/m-extensions/lib/common/lib/openzeppelin-contracts-upgradeable/lib/openzeppelin-contracts/contracts/**` (7 files)

The `openzeppelin-contracts-upgradeable` `v5.3.0` release is itself "transpiled" from a specific
`openzeppelin-contracts` commit (its own commit message literally reads "Transpile e4f70216d"); its
gitlink submodule pin (`e4f70216d759d8e6a64144a9e1f7bbeed78e7079`) is confirmed to be exactly the
`openzeppelin-contracts` **`v5.3.0`** tag. Diffed `interfaces/{IERC1363,IERC165,IERC20}.sol`,
`token/ERC20/{IERC20.sol,extensions/IERC20Metadata.sol,utils/SafeERC20.sol}`,
`utils/introspection/IERC165.sol`:

**Result: 7/7 byte-for-byte identical.**

### 5e. Top-level orphan `lib/openzeppelin-contracts-upgradeable/lib/openzeppelin-contracts/contracts/` (2 files)

This is a **separate, independent** copy of `openzeppelin-contracts` from the one nested inside
`common` (§5d) — it lives directly under `extracted_usdat/lib/`, not under
`lib/m-extensions/lib/common/lib/...`. It contains exactly two files:
`access/IAccessControl.sol` and `utils/introspection/IERC165.sol`, both tagged `v5.4.0`. This is
best explained as USDat's *own* top-level Foundry dependency, installed to satisfy the
`@openzeppelin/contracts/...` remapped imports used inside `common`'s vendored
`AccessControlUpgradeable.sol` / `ERC165Upgradeable.sol` (relative-path imports elsewhere in
`common`/`m-extensions` resolve to the §5c/5d copy instead). USDat's own `foundry.toml`/
`remappings.txt` were not present anywhere in the extracted tree (Etherscan's flattened output
doesn't include them), so the precise remapping mechanics can't be confirmed directly — only
inferred from the resulting file layout: most likely USDat's own root-level remapping table
(rather than `evm-m-extensions`'s bundled `remappings.txt`, which points at the §5c/5d path) is
what Forge applied when compiling from the USDat repo root. Practically, regardless of mechanism:
two independently-pinned copies of the same two interface files, satisfying the same logical
import from two different resolution paths — mildly unusual project hygiene, not a security issue,
and both copies check out clean against upstream (interfaces also carry no bytecode of their own).

Diffed against `v5.4.0`, `v5.5.0`, `v5.6.0`, and `v5.7.0`: **2/2 files byte-for-byte identical
against all four candidates** (these two particular files are unchanged across that whole range).
Exact patch version can't be pinned from content alone; reported as content-verified-clean, not
unresolved, for the same reason as §3/§4.

Files: `/tmp/claude-0/-home-user-susdat/86cd4643-1bd3-5219-9adb-5612dbfe11fd/scratchpad/raw/extracted_usdat/lib/**`

---

## Out-of-scope observation

An additional directory, **`extracted_apxusd_impl`**, exists alongside the requested trees under
`/tmp/claude-0/-home-user-susdat/86cd4643-1bd3-5219-9adb-5612dbfe11fd/scratchpad/raw/` (45 `.sol`
files, referencing an unrelated "apxUSD" contract plus Chainlink CCIP contracts and its own
`@openzeppelin-contracts-5.5.0` / `@openzeppelin-contracts-upgradeable-5.5.0` dependency copies).
It was **not** mentioned in the task's list of trees to check, is not part of the
StakedUSDat/USDat/SaturnTimelock/StrcPriceOracle/WithdrawalQueue system this audit covers, and was
therefore **not analyzed**. Flagging its presence here in case it was meant to be in scope for this
pass or belongs to a different, unrelated task sharing this scratchpad.

---

## Methodology

1. **File discovery**: enumerated every `.sol` file under each specified `lib/`/`node_modules/`
   tree (185 files total); confirmed no non-`.sol` vendored files and no stray `foundry.lock` /
   `foundry.toml` / `package.json` / `.gitmodules` / `remappings.txt` exist anywhere in the
   extracted trees.
2. **Version fingerprinting**: extracted every `// OpenZeppelin Contracts (last updated vX.Y.Z) (...)`
   header across each tree to get a candidate version floor, then narrowed/confirmed candidates by
   cloning real tagged releases from `github.com/OpenZeppelin/openzeppelin-contracts[-upgradeable]`
   and diffing.
3. **Upstream provenance for M0 Labs code**: identified `github.com/m0-foundation/evm-m-extensions`
   and `github.com/m0-foundation/common` via web search, then confirmed identity by structural/NatSpec
   match, then pinned exact versions using the *real* repos' own `foundry.lock` / `.gitmodules` /
   git submodule gitlink commits (not guesswork) — cross-referencing each hop's tag/rev against
   `git ls-remote --tags` on the corresponding real repo.
4. **Byte-level diff**: a Python script (`/tmp/claude-0/-home-user-susdat/86cd4643-1bd3-5219-9adb-5612dbfe11fd/scratchpad/diff_tool.py`)
   walked every vendored file, located its counterpart upstream by relative path, and compared raw
   bytes exactly — the *only* tolerance applied was a missing/extra single trailing newline at
   end-of-file (none were found in practice; every vendored file already ends the same way as
   upstream). No other whitespace normalization was applied — the 25 comment-only diffs reported
   above are genuine single-line content differences, not whitespace artifacts, and are shown in
   full rather than summarized away.
5. Every version claim in the summary table is backed by either (a) an exact tag/commit match with
   zero byte differences, or (b) an exact tag/commit match with only the documented, verified-non-functional
   comment-line diffs, or (c) an explicit "content matches N candidate versions identically, exact
   digit unresolvable from available files" note — never a version picked without diffing against it.

## Tooling/scratch artifacts

- Diff script: `/tmp/claude-0/-home-user-susdat/86cd4643-1bd3-5219-9adb-5612dbfe11fd/scratchpad/diff_tool.py`
- Raw per-library diff output: `/tmp/claude-0/-home-user-susdat/86cd4643-1bd3-5219-9adb-5612dbfe11fd/scratchpad/results_*.txt`
- Cloned upstream reference copies (for reproducibility / further spot-checking):
  `/tmp/claude-0/-home-user-susdat/86cd4643-1bd3-5219-9adb-5612dbfe11fd/scratchpad/upstream/`
  (`oz-contracts-v5.{3,4,5,6,6.1,7}.0`, `oz-upgradeable-v5.{3,5}.0`, `evm-m-extensions` (full clone +
  `bd27438` worktree), `common-v1.4.0`)

No files under `raw/` were modified — this report is the only file written there.
