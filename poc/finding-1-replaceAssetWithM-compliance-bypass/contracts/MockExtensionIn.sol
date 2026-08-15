// SPDX-License-Identifier: MIT
pragma solidity 0.8.26;

interface IERC20Min {
    function transfer(address to, uint256 amount) external returns (bool);
    function transferFrom(address from, address to, uint256 amount) external returns (bool);
    function balanceOf(address account) external view returns (uint256);
}

/// @notice PURE TEST SCAFFOLDING — not part of the audited system and not part of the
/// vulnerability being demonstrated. Stands in for "some approved, non-permissioned M0
/// extension token" that SwapFacility's `replaceAssetWithM` requires as `extensionIn`.
/// It is registered as an admin-approved extension on the REAL, unmodified, forked
/// SwapFacility contract during test setup (mirroring how a real third-party M0
/// extension would already be approved in production), and is pre-funded with real
/// forked $M pulled from a real on-chain $M whale. It implements nothing beyond a
/// bare ERC20 plus IMExtension.unwrap — it has NO special privilege over USDat, and
/// the actual exploited defect (the missing whitelist/freeze check) lives entirely
/// inside the real, unmodified USDat/JMIExtension contracts being tested, not here.
contract MockExtensionIn {
    IERC20Min public immutable mToken;
    mapping(address => uint256) public balanceOf;

    constructor(address mToken_) {
        mToken = IERC20Min(mToken_);
    }

    // Test-only faucet: mints the attacker some units of this mock wrapped-M token.
    // A real M0 extension would require a real wrap (depositing real M/collateral);
    // that real-world cost is irrelevant to the defect being demonstrated, which is
    // entirely on the USDat/extensionOut side of the swap.
    function faucet(address to, uint256 amount) external {
        balanceOf[to] += amount;
    }

    function transferFrom(address from, address to, uint256 amount) external returns (bool) {
        balanceOf[from] -= amount;
        balanceOf[to] += amount;
        return true;
    }

    function transfer(address to, uint256 amount) external returns (bool) {
        balanceOf[msg.sender] -= amount;
        balanceOf[to] += amount;
        return true;
    }

    function approve(address, uint256) external pure returns (bool) {
        return true;
    }

    function allowance(address, address) external pure returns (uint256) {
        return type(uint256).max;
    }

    // Mirrors real MExtension.unwrap: burns the caller's wrapped balance, sends
    // real $M to msg.sender (SwapFacility). `recipient` is intentionally unused,
    // exactly as the real upstream MExtension.unwrap does (SwapFacility's own
    // source comment: "Recipient parameter is ignored in the MExtension").
    function unwrap(address /* recipient */, uint256 amount) external {
        balanceOf[msg.sender] -= amount;
        require(mToken.transfer(msg.sender, amount), "M transfer failed");
    }
}
