#!/usr/bin/env python3
"""
Blockchain Deployment Script for Echo-Audit
==========================================

This script deploys the AuditReportRegistry smart contract to Ganache
and saves the contract configuration for the Django application.

Usage:
    python deploy_blockchain.py

Requirements:
    - Ganache running on http://127.0.0.1:7545
    - Web3.py installed
    - Solidity compiler (solc) installed
"""

import json
import os
import sys
from pathlib import Path
from web3 import Web3
from web3.middleware import ExtraDataToPOAMiddleware
from solcx import compile_standard, install_solc

# Add project root to Python path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

def install_solidity():
    """Install Solidity compiler if not present"""
    try:
        install_solc('0.8.19')
        print("Solidity 0.8.19 installed")
    except Exception as e:
        print(f"Error installing Solidity: {e}")
        return False
    return True

def compile_contract():
    """Compile the Solidity contract"""
    contract_path = project_root / "contracts" / "AuditReportRegistry.sol"
    
    if not contract_path.exists():
        print(f"Contract file not found: {contract_path}")
        return None
    
    try:
        # Read contract source
        with open(contract_path, 'r') as f:
            contract_source = f.read()
        
        # Compile contract
        compiled_sol = compile_standard(
            {
                "language": "Solidity",
                "sources": {
                    "AuditReportRegistry.sol": {
                        "content": contract_source
                    }
                },
                "settings": {
                    "outputSelection": {
                        "*": {
                            "*": ["abi", "metadata", "evm.bytecode"]
                        }
                    }
                }
            },
            solc_version="0.8.19"
        )
        
        # Extract contract data
        contract_data = compiled_sol['contracts']['AuditReportRegistry.sol']['AuditReportRegistry']
        
        # Save compiled contract
        contracts_dir = project_root / "contracts"
        contracts_dir.mkdir(exist_ok=True)
        
        contract_json = {
            'abi': contract_data['abi'],
            'bytecode': contract_data['evm']['bytecode']['object'],
            'metadata': contract_data['metadata']
        }
        
        with open(contracts_dir / "AuditReportRegistry.json", 'w') as f:
            json.dump(contract_json, f, indent=2)
        
        print("Contract compiled successfully")
        return contract_json
        
    except Exception as e:
        print(f"Error compiling contract: {e}")
        return None

def connect_to_ganache():
    """Connect to Ganache blockchain"""
    try:
        w3 = Web3(Web3.HTTPProvider('http://127.0.0.1:7545'))
        
        # Add middleware for Ganache
        w3.middleware_onion.inject(ExtraDataToPOAMiddleware, layer=0)
        
        if not w3.is_connected():
            raise ConnectionError("Failed to connect to Ganache")
        
        print(f"Connected to Ganache")
        print(f"Chain ID: {w3.eth.chain_id}")
        print(f"Accounts: {len(w3.eth.accounts)} available")
        
        return w3
        
    except Exception as e:
        print(f"Error connecting to Ganache: {e}")
        return None

def deploy_contract(w3, contract_data):
    """Deploy contract to blockchain"""
    try:
        # Create contract instance
        contract = w3.eth.contract(
            abi=contract_data['abi'],
            bytecode=contract_data['bytecode']
        )
        
        # Get first account
        account = w3.eth.accounts[0]
        print(f"Using account: {account}")
        
        # Build transaction
        transaction = contract.constructor().build_transaction({
            'from': account,
            'nonce': w3.eth.get_transaction_count(account),
            'gas': 2000000,
            'gasPrice': w3.eth.gas_price
        })
        
        # Send transaction
        print("Deploying contract...")
        tx_hash = w3.eth.send_transaction(transaction)
        
        # Wait for receipt
        print("Waiting for deployment...")
        tx_receipt = w3.eth.wait_for_transaction_receipt(tx_hash)
        
        if tx_receipt.status == 1:
            contract_address = tx_receipt.contractAddress
            print(f"Contract deployed at: {contract_address}")
            print(f"Transaction hash: {tx_hash.hex()}")
            return contract_address
        else:
            raise Exception("Contract deployment failed")
            
    except Exception as e:
        print(f"Error deploying contract: {e}")
        return None

def save_contract_config(contract_address):
    """Save contract configuration for Django"""
    config = {
        'contract_address': contract_address,
        'ganache_url': 'http://127.0.0.1:7545',
        'chain_id': 1337,  # Ganache default
        'deployed_at': str(Path(__file__).stat().st_mtime)
    }
    
    config_path = project_root / "blockchain_config.json"
    with open(config_path, 'w') as f:
        json.dump(config, f, indent=2)
    
    print(f"Configuration saved to: {config_path}")

def update_django_settings():
    """Update Django settings with blockchain config"""
    settings_path = project_root / "echo_audit" / "settings.py"
    
    if not settings_path.exists():
        print("Django settings.py not found, manual update required")
        return
    
    try:
        with open(settings_path, 'r') as f:
            content = f.read()
        
        # Add blockchain settings if not present
        blockchain_settings = """
# Blockchain Configuration
BLOCKCHAIN_CONFIG_PATH = os.path.join(BASE_DIR, 'blockchain_config.json')
GANACHE_URL = 'http://127.0.0.1:7545'
"""
        
        if 'BLOCKCHAIN_CONFIG_PATH' not in content:
            with open(settings_path, 'a') as f:
                f.write(blockchain_settings)
            print("Django settings updated")
        else:
            print("Django settings already contain blockchain config")
            
    except Exception as e:
        print(f"Error updating Django settings: {e}")

def main():
    """Main deployment function"""
    print("Starting Echo-Audit Blockchain Deployment")
    print("=" * 50)
    
    # Step 1: Install Solidity
    if not install_solidity():
        return False
    
    # Step 2: Compile contract
    contract_data = compile_contract()
    if not contract_data:
        return False
    
    # Step 3: Connect to Ganache
    w3 = connect_to_ganache()
    if not w3:
        return False
    
    # Step 4: Deploy contract
    contract_address = deploy_contract(w3, contract_data)
    if not contract_address:
        return False
    
    # Step 5: Save configuration
    save_contract_config(contract_address)
    
    # Step 6: Update Django settings
    update_django_settings()
    
    print("\n" + "=" * 50)
    print("Blockchain deployment completed successfully!")
    print(f"Contract Address: {contract_address}")
    print(f"Ganache URL: http://127.0.0.1:7545")
    print(f"Config saved to: blockchain_config.json")
    print("\nNext steps:")
    print("1. Start the Django development server")
    print("2. The blockchain service will automatically load the contract")
    print("3. Upload and analyze financial data to test the integration")
    
    return True

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
