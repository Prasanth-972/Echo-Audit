import hashlib
import json
import os
from datetime import datetime
from typing import Dict, Optional, Tuple
from web3 import Web3
from web3.middleware import ExtraDataToPOAMiddleware
from eth_account import Account
from pathlib import Path

class BlockchainService:
    """Service for managing audit report hashes on Ethereum blockchain"""
    
    def __init__(self):
        self.w3 = None
        self.contract = None
        self.contract_address = None
        self.private_key = None
        self.account_address = None
        
        # Blockchain configuration
        self.ganache_url = "http://127.0.0.1:7545"
        self.contract_abi = None
        self.contract_bytecode = None
        
        self._initialize_web3()
        self._load_contract_config()
        self._load_account_config()
        
        # Auto-load contract if address is available
        if self.contract_address and self.w3 and self.w3.is_connected():
            try:
                self.load_contract(self.contract_address)
            except Exception as e:
                print(f"Warning: Could not auto-load contract: {e}")
    
    def _initialize_web3(self):
        """Initialize Web3 connection to Ganache"""
        try:
            self.w3 = Web3(Web3.HTTPProvider(self.ganache_url))
            
            # Add middleware for Ganache (POA)
            self.w3.middleware_onion.inject(ExtraDataToPOAMiddleware, layer=0)
            
            # Check connection
            if self.w3.is_connected():
                print(f"Connected to blockchain at {self.ganache_url}")
                print(f"Chain ID: {self.w3.eth.chain_id}")
                print(f"Latest block: {self.w3.eth.block_number}")
            else:
                raise ConnectionError("Failed to connect to blockchain")
                
        except Exception as e:
            print(f"Blockchain connection error: {e}")
            raise
    
    def _load_contract_config(self):
        """Load contract ABI and bytecode from compiled contract"""
        contract_file = Path(__file__).parent.parent / "contracts" / "AuditReportRegistry.json"
        
        if contract_file.exists():
            with open(contract_file, 'r') as f:
                contract_data = json.load(f)
                self.contract_abi = contract_data['abi']
                self.contract_bytecode = contract_data['bytecode']
        else:
            # Fallback: use minimal ABI for basic functions
            self.contract_abi = [
                {
                    "inputs": [
                        {"internalType": "string", "name": "_reportId", "type": "string"},
                        {"internalType": "bytes32", "name": "_reportHash", "type": "bytes32"}
                    ],
                    "name": "registerReport",
                    "outputs": [{"internalType": "bool", "name": "", "type": "bool"}],
                    "stateMutability": "nonpayable",
                    "type": "function"
                },
                {
                    "inputs": [
                        {"internalType": "string", "name": "_reportId", "type": "string"},
                        {"internalType": "bytes32", "name": "_currentHash", "type": "bytes32"}
                    ],
                    "name": "verifyReport",
                    "outputs": [{"internalType": "bool", "name": "", "type": "bool"}],
                    "stateMutability": "view",
                    "type": "function"
                },
                {
                    "inputs": [{"internalType": "string", "name": "_reportId", "type": "string"}],
                    "name": "getReport",
                    "outputs": [
                        {"internalType": "bytes32", "name": "reportHash", "type": "bytes32"},
                        {"internalType": "uint256", "name": "timestamp", "type": "uint256"},
                        {"internalType": "address", "name": "auditor", "type": "address"},
                        {"internalType": "string", "name": "reportId", "type": "string"},
                        {"internalType": "bool", "name": "isValid", "type": "bool"}
                    ],
                    "stateMutability": "view",
                    "type": "function"
                },
                {
                    "inputs": [],
                    "name": "getReportCount",
                    "outputs": [{"internalType": "uint256", "name": "", "type": "uint256"}],
                    "stateMutability": "view",
                    "type": "function"
                }
            ]
        
        # Load contract address from config
        config_file = Path(__file__).parent.parent / "blockchain_config.json"
        if config_file.exists():
            with open(config_file, 'r') as f:
                config = json.load(f)
                self.contract_address = config.get('contract_address')
    
    def _load_account_config(self):
        """Load account configuration from environment or settings"""
        # For development, use Ganache's first account
        if self.w3 and self.w3.is_connected():
            accounts = self.w3.eth.accounts
            if accounts:
                self.account_address = accounts[0]
                # Ganache provides private keys in the UI or config
                # For demo purposes, we'll use the first account
                print(f"Using account: {self.account_address}")
    
    def deploy_contract(self) -> Optional[str]:
        """Deploy the smart contract to the blockchain"""
        if not self.w3 or not self.w3.is_connected():
            raise ConnectionError("Not connected to blockchain")
        
        if not self.contract_abi:
            raise ValueError("Contract ABI not loaded")
        
        try:
            # Create contract instance
            contract = self.w3.eth.contract(
                abi=self.contract_abi,
                bytecode=self.contract_bytecode
            )
            
            # Build transaction
            transaction = contract.constructor().build_transaction({
                'from': self.account_address,
                'nonce': self.w3.eth.get_transaction_count(self.account_address),
                'gas': 5000000,  # Increased gas limit
                'gasPrice': self.w3.eth.gas_price
            })
            
            # Sign and send transaction (for demo, assuming no private key needed with Ganache)
            tx_hash = self.w3.eth.send_transaction(transaction)
            
            # Wait for transaction receipt
            tx_receipt = self.w3.eth.wait_for_transaction_receipt(tx_hash)
            
            if tx_receipt.status == 1:
                self.contract_address = tx_receipt.contractAddress
                self.contract = self.w3.eth.contract(
                    address=self.contract_address,
                    abi=self.contract_abi
                )
                
                print(f"Contract deployed at: {self.contract_address}")
                return self.contract_address
            else:
                raise Exception("Contract deployment failed")
                
        except Exception as e:
            print(f"Contract deployment error: {e}")
            raise
    
    def load_contract(self, contract_address: str):
        """Load existing contract from blockchain"""
        if not self.w3 or not self.w3.is_connected():
            raise ConnectionError("Not connected to blockchain")
        
        try:
            self.contract_address = contract_address
            self.contract = self.w3.eth.contract(
                address=contract_address,
                abi=self.contract_abi
            )
            
            # Test contract connection
            count = self.contract.functions.getReportCount().call()
            print(f"Contract loaded at: {contract_address}")
            print(f"Existing reports: {count}")
            
        except Exception as e:
            print(f"Contract loading error: {e}")
            raise
    
    def generate_report_hash(self, report_content: bytes) -> str:
        """Generate SHA-256 hash of report content"""
        return hashlib.sha256(report_content).hexdigest()
    
    def register_report_hash(self, report_id: str, report_content: bytes) -> Optional[str]:
        """Register report hash on blockchain"""
        if not self.contract:
            raise ValueError("Contract not loaded")
        
        try:
            # Generate hash
            hash_hex = self.generate_report_hash(report_content)
            hash_bytes32 = self.w3.to_bytes(hexstr=hash_hex)
            
            # Build transaction
            transaction = self.contract.functions.registerReport(
                report_id,
                hash_bytes32
            ).build_transaction({
                'from': self.account_address,
                'nonce': self.w3.eth.get_transaction_count(self.account_address),
                'gas': 500000,  # Increased gas limit
                'gasPrice': self.w3.eth.gas_price
            })
            
            # Send transaction
            tx_hash = self.w3.eth.send_transaction(transaction)
            
            # Wait for receipt
            tx_receipt = self.w3.eth.wait_for_transaction_receipt(tx_hash)
            
            if tx_receipt.status == 1:
                print(f"Report hash registered: {report_id}")
                print(f"Transaction hash: {tx_hash.hex()}")
                return tx_hash.hex()
            else:
                raise Exception("Transaction failed")
                
        except Exception as e:
            print(f"Report registration error: {e}")
            raise
    
    def verify_report_integrity(self, report_id: str, report_content: bytes) -> Dict:
        """Verify report integrity against blockchain"""
        if not self.contract:
            raise ValueError("Contract not loaded")
        
        try:
            # Generate current hash
            current_hash_hex = self.generate_report_hash(report_content)
            current_hash_bytes32 = self.w3.to_bytes(hexstr=current_hash_hex)
            
            # Get stored report info
            try:
                stored_report = self.contract.functions.getReport(report_id).call()
                stored_hash, timestamp, auditor, _, is_valid = stored_report
                
                # Verify hash
                is_valid_hash = stored_hash == current_hash_bytes32
                
                return {
                    'report_id': report_id,
                    'is_valid': is_valid and is_valid_hash,
                    'is_tampered': not is_valid_hash,
                    'stored_hash': stored_hash.hex(),
                    'current_hash': current_hash_hex,
                    'timestamp': timestamp,
                    'auditor': auditor,
                    'verification_time': datetime.now().isoformat()
                }
                
            except Exception as e:
                return {
                    'report_id': report_id,
                    'is_valid': False,
                    'is_tampered': False,
                    'error': f'Report not found on blockchain: {str(e)}',
                    'verification_time': datetime.now().isoformat()
                }
                
        except Exception as e:
            print(f"Verification error: {e}")
            raise
    
    def get_report_info(self, report_id: str) -> Optional[Dict]:
        """Get report information from blockchain"""
        if not self.contract:
            raise ValueError("Contract not loaded")
        
        try:
            report_data = self.contract.functions.getReport(report_id).call()
            stored_hash, timestamp, auditor, report_id_returned, is_valid = report_data
            
            return {
                'report_id': report_id_returned,
                'stored_hash': stored_hash.hex(),
                'timestamp': timestamp,
                'auditor': auditor,
                'is_valid': is_valid,
                'datetime': datetime.fromtimestamp(timestamp).isoformat()
            }
            
        except Exception as e:
            print(f"Error getting report info: {e}")
            return None
    
    def get_all_reports(self, offset: int = 0, limit: int = 10) -> list:
        """Get all registered reports"""
        if not self.contract:
            raise ValueError("Contract not loaded")
        
        try:
            report_ids = self.contract.functions.getReportIds(offset, limit).call()
            reports = []
            
            for report_id in report_ids:
                report_info = self.get_report_info(report_id)
                if report_info:
                    reports.append(report_info)
            
            return reports
            
        except Exception as e:
            print(f"Error getting reports: {e}")
            return []
    
    def is_connected(self) -> bool:
        """Check if connected to blockchain"""
        return self.w3 and self.w3.is_connected() and self.contract is not None

# Global blockchain service instance
blockchain_service = BlockchainService()
