import hashlib
from web3 import Web3
import json
import os

# YAHAN APNA DEPLOYED CONTRACT ADDRESS PASTE KARO
CONTRACT_ADDRESS = "0x099D397aF6AB1CDc5bBA82665391Fd621Ca96D48" 

# Contract ABI — RSIVerifier.sol se fetch kiya gaya
ABI = [
    {
        "inputs": [
            {"internalType": "uint256", "name": "_version", "type": "uint256"},
            {"internalType": "string", "name": "_problemHash", "type": "string"},
            {"internalType": "string", "name": "_solutionHash", "type": "string"},
            {"internalType": "uint256", "name": "_passRate", "type": "uint256"}
        ],
        "name": "saveRecord",
        "outputs": [],
        "stateMutability": "nonpayable",
        "type": "function"
    },
    {
        "inputs": [
            {"internalType": "uint256", "name": "_version", "type": "uint256"}
        ],
        "name": "getRecordCount",
        "outputs": [
            {"internalType": "uint256", "name": "", "type": "uint256"}
        ],
        "stateMutability": "view",
        "type": "function"
    }
]

class BlockchainLogger:
    def __init__(self, private_key: str):
        # Amoy Testnet RPC setup
        self.w3 = Web3(Web3.HTTPProvider("https://rpc-amoy.polygon.technology/"))
        
        # Private key check
        if private_key:
            self.account = self.w3.eth.account.from_key(private_key)
        else:
            self.account = None
            
        self.contract = self.w3.eth.contract(
            address=Web3.to_checksum_address(CONTRACT_ADDRESS),
            abi=ABI
        )
        
        connected = self.w3.is_connected()
        print(f"Blockchain connected: {connected}")
        if self.account:
            print(f"Wallet address detected: {self.account.address}")

    def hash_text(self, text: str) -> str:
        return hashlib.sha256(text.encode()).hexdigest()

    def log_record(self, version: int, problem: str, solution: str, pass_rate: float):
        if not self.account:
            print("  ⛓ Blockchain log skipped: Private Key khali hai.")
            return None
            
        try:
            problem_hash  = self.hash_text(problem)
            solution_hash = self.hash_text(solution)
            pass_rate_int = int(pass_rate * 100) 

            nonce = self.w3.eth.get_transaction_count(self.account.address)

            tx = self.contract.functions.saveRecord(
                version,
                problem_hash,
                solution_hash,
                pass_rate_int
            ).build_transaction({
                "from":     self.account.address,
                "nonce":    nonce,
                "gas":      200000,
                "gasPrice": self.w3.to_wei("30", "gwei")
            })

            signed = self.w3.eth.account.sign_transaction(tx, self.account.key)
            tx_hash = self.w3.eth.send_raw_transaction(signed.raw_transaction)

            print(f"  ⛓ On-chain logged! TX: {tx_hash.hex()[:20]}...")
            return tx_hash.hex()

        except Exception as e:
            print(f"  ⛓ Blockchain log failed: {e}")
            return None

    def get_record_count(self, version: int) -> int:
        try:
            return self.contract.functions.getRecordCount(version).call()
        except:
            return 0