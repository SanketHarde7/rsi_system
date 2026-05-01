import { ethers } from "ethers";
import hre from "hardhat";

async function main() {
  console.log("Deploying RSIVerifier...");

  const provider = new ethers.JsonRpcProvider("https://rpc-amoy.polygon.technology/");
  
  const privateKey = process.env.PRIVATE_KEY!;
  const wallet = new ethers.Wallet(privateKey, provider);

  console.log("Deploying from:", wallet.address);

  // Get compiled contract artifact
  const artifact = await hre.artifacts.readArtifact("RSIVerifier");
  
  const factory = new ethers.ContractFactory(artifact.abi, artifact.bytecode, wallet);
  const contract = await factory.deploy();
  
  await contract.waitForDeployment();
  
  const address = await contract.getAddress();
  console.log("RSIVerifier deployed to:", address);
}

main().catch((error) => {
  console.error(error);
  process.exit(1);
});