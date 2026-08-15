require("@nomicfoundation/hardhat-ethers");

module.exports = {
  solidity: "0.8.26",
  networks: {
    hardhat: {
      chainId: 1,
      forking: {
        url: "https://ethereum.publicnode.com",
      },
    },
  },
  mocha: {
    timeout: 300000,
  },
};
