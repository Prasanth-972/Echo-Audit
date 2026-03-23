#!/usr/bin/env python3
"""
Blockchain Integration Test Script
=================================

This script tests the blockchain integration with the Echo-Audit system.
It verifies that the smart contract deployment, hash storage, and verification
functions work correctly with the existing ML pipeline.

Usage:
    python test_blockchain_integration.py

Requirements:
    - Ganache running on http://127.0.0.1:7545
    - Smart contract deployed
    - Django environment configured
"""

import os
import sys
import django
import hashlib
from pathlib import Path

# Setup Django environment
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'echo_audit.settings')
django.setup()

from audit_app.blockchain import blockchain_service
from audit_app.models import AuditSummary, AnalysisResult, FinancialRecord
from audit_app.report_generator import generate_pdf
from django.test import TestCase
from django.contrib.auth.models import User

class BlockchainIntegrationTest:
    """Test blockchain integration with ML pipeline"""
    
    def __init__(self):
        self.test_results = []
        self.blockchain_connected = False
        
    def log_test(self, test_name, passed, message=""):
        """Log test result"""
        status = "PASS" if passed else "FAIL"
        self.test_results.append({
            'test': test_name,
            'status': status,
            'message': message
        })
        print(f"{status}: {test_name}")
        if message:
            print(f"    {message}")
    
    def test_blockchain_connection(self):
        """Test blockchain connection"""
        try:
            connected = blockchain_service.is_connected()
            self.blockchain_connected = connected
            
            if connected:
                self.log_test("Blockchain Connection", True, 
                            f"Connected to {blockchain_service.ganache_url}")
            else:
                self.log_test("Blockchain Connection", False, 
                            "Blockchain service not connected")
                
        except Exception as e:
            self.log_test("Blockchain Connection", False, str(e))
    
    def test_contract_deployment(self):
        """Test smart contract deployment"""
        if not self.blockchain_connected:
            self.log_test("Contract Deployment", False, "Blockchain not connected")
            return
            
        try:
            if blockchain_service.contract_address:
                self.log_test("Contract Deployment", True,
                            f"Contract at {blockchain_service.contract_address}")
            else:
                self.log_test("Contract Deployment", False, "No contract address found")
                
        except Exception as e:
            self.log_test("Contract Deployment", False, str(e))
    
    def test_hash_generation(self):
        """Test SHA-256 hash generation"""
        try:
            test_content = b"Hello, Blockchain!"
            hash_hex = blockchain_service.generate_report_hash(test_content)
            
            # Verify hash format (64 hex characters)
            if len(hash_hex) == 64 and all(c in '0123456789abcdef' for c in hash_hex.lower()):
                self.log_test("Hash Generation", True, f"Generated: {hash_hex[:16]}...")
            else:
                self.log_test("Hash Generation", False, "Invalid hash format")
                
        except Exception as e:
            self.log_test("Hash Generation", False, str(e))
    
    def test_report_hash_storage(self):
        """Test storing report hash on blockchain"""
        if not self.blockchain_connected:
            self.log_test("Report Hash Storage", False, "Blockchain not connected")
            return
            
        try:
            # Create test report content
            test_content = b"Test audit report content for blockchain verification"
            report_id = f"test_report_{hashlib.sha256(test_content).hexdigest()[:16]}"
            
            # Store hash on blockchain
            tx_hash = blockchain_service.register_report_hash(report_id, test_content)
            
            if tx_hash:
                self.log_test("Report Hash Storage", True,
                            f"Transaction: {tx_hash[:16]}...")
            else:
                self.log_test("Report Hash Storage", False, "No transaction hash returned")
                
        except Exception as e:
            self.log_test("Report Hash Storage", False, str(e))
    
    def test_report_verification(self):
        """Test report integrity verification"""
        if not self.blockchain_connected:
            self.log_test("Report Verification", False, "Blockchain not connected")
            return
            
        try:
            # Use the same test content from storage test
            test_content = b"Test audit report content for blockchain verification"
            report_id = f"test_report_{hashlib.sha256(test_content).hexdigest()[:16]}"
            
            # Verify report integrity
            verification_result = blockchain_service.verify_report_integrity(report_id, test_content)
            
            if verification_result.get('is_valid') and not verification_result.get('is_tampered'):
                self.log_test("Report Verification", True, "Report verified successfully")
            else:
                self.log_test("Report Verification", False, 
                            verification_result.get('error', 'Verification failed'))
                
        except Exception as e:
            self.log_test("Report Verification", False, str(e))
    
    def test_tamper_detection(self):
        """Test tamper detection functionality"""
        if not self.blockchain_connected:
            self.log_test("Tamper Detection", False, "Blockchain not connected")
            return
            
        try:
            # Store original content
            original_content = b"Original audit report content"
            report_id = f"tamper_test_{hashlib.sha256(original_content).hexdigest()[:16]}"
            
            # Store original hash
            blockchain_service.register_report_hash(report_id, original_content)
            
            # Try to verify with modified content
            modified_content = b"Modified audit report content"
            verification_result = blockchain_service.verify_report_integrity(report_id, modified_content)
            
            if verification_result.get('is_tampered'):
                self.log_test("Tamper Detection", True, "Tampering detected correctly")
            else:
                self.log_test("Tamper Detection", False, "Tampering not detected")
                
        except Exception as e:
            self.log_test("Tamper Detection", False, str(e))
    
    def test_ml_pipeline_integration(self):
        """Test integration with existing ML pipeline"""
        try:
            # Check if ML models are available
            from audit_app.ml_engine import analyze_transactions
            import pandas as pd
            
            # Create sample data
            sample_data = {
                'transaction_id': ['TEST001', 'TEST002'],
                'date': ['2024-01-01', '2024-01-02'],
                'amount': [100.0, 200.0],
                'vendor': ['Vendor A', 'Vendor B'],
                'category': ['Office', 'Travel']
            }
            
            df = pd.DataFrame(sample_data)
            df['date'] = pd.to_datetime(df['date']).dt.date
            
            # Run ML analysis
            analyzed_df, trust_score = analyze_transactions(df)
            
            if 'anomaly_score' in analyzed_df.columns and 'risk_level' in analyzed_df.columns:
                self.log_test("ML Pipeline Integration", True,
                            f"Analysis completed, trust score: {trust_score}")
            else:
                self.log_test("ML Pipeline Integration", False, "Missing ML output columns")
                
        except Exception as e:
            self.log_test("ML Pipeline Integration", False, str(e))
    
    def test_pdf_generation_with_blockchain(self):
        """Test PDF generation with blockchain integration"""
        if not self.blockchain_connected:
            self.log_test("PDF Generation + Blockchain", False, "Blockchain not connected")
            return
            
        try:
            # Create sample data for PDF
            from audit_app.report_generator import generate_pdf
            
            # Generate test PDF
            test_file = "test_blockchain_report.pdf"
            generate_pdf(test_file, 85, [])  # 85% trust score, no suspicious transactions
            
            # Read PDF content
            with open(test_file, 'rb') as f:
                pdf_content = f.read()
            
            # Store hash on blockchain
            report_id = f"pdf_test_{hashlib.sha256(pdf_content).hexdigest()[:16]}"
            tx_hash = blockchain_service.register_report_hash(report_id, pdf_content)
            
            # Verify PDF
            verification_result = blockchain_service.verify_report_integrity(report_id, pdf_content)
            
            # Clean up
            if os.path.exists(test_file):
                os.remove(test_file)
            
            if tx_hash and verification_result.get('is_valid'):
                self.log_test("PDF Generation + Blockchain", True,
                            "PDF generated and verified successfully")
            else:
                self.log_test("PDF Generation + Blockchain", False, "PDF verification failed")
                
        except Exception as e:
            self.log_test("PDF Generation + Blockchain", False, str(e))
    
    def run_all_tests(self):
        """Run all blockchain integration tests"""
        print("Starting Blockchain Integration Tests")
        print("=" * 50)
        
        # Run tests in order
        self.test_blockchain_connection()
        self.test_contract_deployment()
        self.test_hash_generation()
        self.test_report_hash_storage()
        self.test_report_verification()
        self.test_tamper_detection()
        self.test_ml_pipeline_integration()
        self.test_pdf_generation_with_blockchain()
        
        # Print summary
        print("\n" + "=" * 50)
        print("Test Results Summary")
        print("=" * 50)
        
        passed = sum(1 for result in self.test_results if "PASS" in result['status'])
        total = len(self.test_results)
        
        for result in self.test_results:
            print(f"{result['status']}: {result['test']}")
            if result['message']:
                print(f"    {result['message']}")
        
        print(f"\nTests Passed: {passed}/{total}")
        
        if passed == total:
            print("All tests passed! Blockchain integration is working correctly.")
        else:
            print("Some tests failed. Check the configuration and try again.")
        
        return passed == total

def main():
    """Main test function"""
    print("Echo-Audit Blockchain Integration Test")
    print("========================================")
    print("This script tests the blockchain integration with the ML pipeline.")
    print("Make sure Ganache is running and the contract is deployed.\n")
    
    # Check prerequisites
    try:
        import web3
        import solcx
        print("Required packages are installed")
    except ImportError as e:
        print(f"Missing required package: {e}")
        print("Run: pip install -r requirements.txt")
        return False
    
    # Run tests
    tester = BlockchainIntegrationTest()
    success = tester.run_all_tests()
    
    return success

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
