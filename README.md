# 🧠 Verifiable RSI: Autonomous AI Self-Improvement via Web3

![Python](https://img.shields.io/badge/Python-3.9+-blue.svg)
![Solidity](https://img.shields.io/badge/Solidity-%5E0.8.20-363636.svg)
![Polygon](https://img.shields.io/badge/Network-Polygon%20Amoy-8247E5.svg)
![Groq](https://img.shields.io/badge/LLM-Llama_3.3_70B-orange.svg)

## 📌 Project Overview
**Verifiable RSI** is a zero-human-data Recursive Self-Improvement (RSI) architecture. In this system, a local Large Language Model generates its own coding problems, attempts to solve them, evaluates its own solutions, and saves the failure cases for future Parameter-Efficient Fine-Tuning (PEFT/LoRA). 

To ensure the integrity of the AI's autonomous training process, the system integrates a **Web3 verification layer**. The hashes of generated problems, solutions, and their pass rates are logged onto the **Polygon Amoy Testnet**, creating a tamper-proof, transparent track record of the model's evolution over time.

## 🏗️ System Architecture

1. **Problem Generator:** AI creates a novel coding problem along with edge-case test cases.
2. **Solver:** AI attempts to write the optimal code for the generated problem.
3. **Objective Judge:** A sandboxed Python environment runs the test cases and calculates a strict pass rate.
4. **AI Judge:** The LLM evaluates code quality, readability, and logic, providing a score out of 10.
5. **Data Collector:** If the model struggles (Pass Rate < 60% or Score < 5), the scenario is saved to a local SQLite database and exported as JSON for future LoRA fine-tuning.
6. **Blockchain Logger:** The cycle's metadata (Version, Problem Hash, Solution Hash, Pass Rate) is permanently recorded on-chain via Web3.py.

## 🛠️ Tech Stack
* **AI/Backend:** Python, Groq API (`llama-3.3-70b-versatile`) 
* **Smart Contracts:** Solidity, Hardhat, Ethers.js
* **Blockchain:** Web3.py, Polygon Amoy Testnet
* **Database:** SQLite

## 📜 Smart Contract (`RSIVerifier.sol`)
The contract is designed to be lightweight and gas-efficient. It stores arrays of training cycles mapped to the current version of the AI model.
```solidity
struct CycleData {
    string problemHash;
    string solutionHash;
    uint256 passRate; 
    uint256 timestamp;
}


## 🏗️ What We Successfully Built (Architecture)

The core Python engine runs perfectly. We built a fully modular system:

1. **Problem Generator (`problem_generator.py`):** The LLM autonomously thinks of a unique coding problem and writes strict edge-case test cases for it.
2. **Solver (`solver.py`):** The LLM acts as an engineer, attempting to solve its own generated problem.
3. **Objective Python Judge (`judge.py`):** Runs the generated code against the test cases in an isolated environment to calculate a strict mathematical pass rate (e.g., 67%).
4. **AI Quality Judge:** Evaluates the solution for time/space complexity and code cleanliness, giving a score out of 10.
5. **Database & Exporter (`database.py`):** If the model struggles (Pass Rate < 60% or AI Score < 5), the failure is logged in SQLite and exported as a clean JSON dataset ready for LoRA training.
6. **Smart Contract (`RSIVerifier.sol`):** A gas-efficient Solidity contract designed to store cycle versions, problem hashes, solution hashes, and pass rates.

---

## 🛑 The "Failed" Experiment: Web3 Gatekeeping

While the AI loop works flawlessly, **the Web3 integration was intentionally halted.** Here is what happened and why we pivoted:

Our goal was zero-cost, verifiable AI tracking. We configured Hardhat, Web3.py, and created a fresh MetaMask wallet to deploy on the **Polygon Amoy Testnet**. However, we hit a massive roadblock with modern Testnet Faucets:
* The official Polygon Faucet silently dropped requests without dispensing tokens.
* Highly reliable faucets like **Alchemy** have introduced strict anti-bot measures, now requiring developers to hold at least **0.001 ETH on the Ethereum Mainnet** just to receive free test tokens.
* Other faucets were either drained or locked behind similar mainnet-balance paywalls.

**The Conclusion:** Testnets are no longer truly "free" for indie developers or fresh wallets. Rather than spending real funds or jumping through extensive hoops just to pay testnet gas fees, we decided to pause the Web3 deployment. The blockchain code (`blockchain_logger.py`, `deploy.ts`, and the `.sol` contract) remains intact in this repository for anyone who already has funded testnet wallets.

---

🚀 Local Setup & Installation
Prerequisites
Python 3.9+

Node.js & npm

MetaMask Wallet (with Polygon Amoy configured)

1. Clone the Repository
git clone [https://github.com/yourusername/rsi_system.git](https://github.com/yourusername/rsi_system.git)

2. Setup AI Environment (Python)
pip install -r requirements.txt


2.1.Create a .env file in the root directory:
GROQ_API_KEY=your_groq_api_key
PRIVATE_KEY=your_metamask_private_key

3. Setup Web3 Environment (Hardhat)
npm install

4. Deploy Smart Contract
To deploy the RSIVerifier to the Polygon Amoy testnet (requires Amoy test POL for gas):

npx hardhat run scripts/deploy.ts --network amoy

Note: Once deployed, copy the contract address and paste it into blockchain_logger.py.

⚙️ Running the RSI System
Start the autonomous training cycles
  python main.py


Expected Output:
The terminal will display the generation, solving, and judging phases in real-time. Upon completion of a cycle, you will see a successful blockchain transaction hash:
⛓ On-chain logged! TX: 0x2f90a268301388...

🔮 Future Scope
Automated LoRA Training: Directly linking the exported JSON datasets to a Google Colab instance for automated weight updates.

Decentralized Storage: Pushing the actual training data payloads to IPFS/Arweave and storing the CID on-chain, rather than just the hashes.

Multi-Agent Evaluation: Replacing the single AI Judge with a consensus mechanism of smaller models to prevent grading bias.

🤝 Note to Developers
The Web3 infrastructure relies on testnet faucets. Due to high bot activity, faucets like Alchemy currently require mainnet Ethereum balances to dispense test tokens. If you encounter insufficient funds during deployment, you will need to fund your testnet wallet via community Discord channels or verified web3 faucets.

Built with ❤️ exploring the intersection of Autonomous AI and Web3.

