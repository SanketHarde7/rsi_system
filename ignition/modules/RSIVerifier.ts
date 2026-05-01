import { buildModule } from "@nomicfoundation/hardhat-ignition/modules";

const RSIVerifierModule = buildModule("RSIVerifierModule", (m) => {
  const rsiVerifier = m.contract("RSIVerifier");
  return { rsiVerifier };
});

export default RSIVerifierModule;