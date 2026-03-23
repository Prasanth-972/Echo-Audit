# Echo-Audit: AI Financial Forensics with Blockchain Integration

## 🚀 Overview

Echo-Audit is a comprehensive financial audit system that combines AI-powered transaction analysis with blockchain-based report verification. The system analyzes financial transactions for fraud detection, generates detailed audit reports, and secures report integrity using Ethereum blockchain technology.

## 🔧 System Architecture

### Core Components
- **Django Backend**: Web framework and API server
- **Machine Learning Engine**: Fraud detection and risk scoring
- **Blockchain Integration**: Ethereum smart contracts for report verification
- **Modern Frontend**: Bootstrap 5 with Chart.js visualizations
- **PDF Report Generation**: Automated audit report creation

### Blockchain Security Features
- **SHA-256 Hashing**: Cryptographic fingerprint for each report
- **Ethereum Storage**: Immutable hash storage on blockchain
- **Tamper Detection**: Instant verification of report integrity
- **Smart Contract**: Automated hash registration and verification

## 🛠️ Installation & Setup

### Prerequisites
- Python 3.8+
- Node.js (for frontend tools)
- Ganache (local Ethereum blockchain)
- Git

### Step 1: Clone Repository
```bash
git clone <repository-url>
cd echo_audit
```

### Step 2: Install Python Dependencies
```bash
pip install -r requirements.txt
```

### Step 3: Setup Ganache Blockchain
1. Download and install [Ganache](https://trufflesuite.com/ganache/)
2. Launch Ganache
3. Note the RPC Server URL (default: `http://127.0.0.1:7545`)
4. Ensure you have test accounts available

### Step 4: Deploy Smart Contract
```bash
python deploy_blockchain.py
```
This script will:
- Compile the Solidity smart contract
- Deploy it to Ganache
- Save configuration for Django
- Update Django settings

### Step 5: Database Setup
```bash
python manage.py makemigrations
python manage.py migrate
python manage.py createsuperuser
```

### Step 6: Run Development Server
```bash
python manage.py runserver
```

Visit `http://127.0.0.1:8000` to access the application.

## 📊 Usage Guide

### 1. User Registration & Login
- Create an account or login with existing credentials
- Role-based access (Admin/Auditor)

### 2. Data Upload & Analysis
- Upload CSV financial data
- System automatically analyzes transactions using ML
- Risk scores and anomaly detection applied

### 3. Dashboard Features
- **Trust Score**: Overall financial health indicator
- **Risk Distribution**: Visual breakdown of risk categories
- **Monthly Trends**: Time-based risk analysis
- **Suspicious Transactions**: Detailed high-risk transaction list

### 4. Blockchain Verification
- **Report Generation**: Download PDF audit reports
- **Automatic Hash Storage**: Report hashes stored on blockchain
- **Integrity Verification**: Verify reports haven't been tampered with
- **Real-time Status**: Monitor blockchain connection and contract status

## 🔐 Blockchain Integration Details

### Smart Contract Features
The `AuditReportRegistry` contract provides:
- Report hash registration
- Integrity verification
- Report enumeration
- Access control
- Event logging

### Security Mechanisms
- **Hash Storage**: Only SHA-256 hashes stored (no financial data)
- **Immutable Records**: Blockchain ensures data permanence
- **Cryptographic Verification**: Mathematical proof of integrity
- **Timestamp**: Precise registration time tracking

### Verification Process
1. Report downloaded with unique ID
2. Hash calculated and stored on blockchain
3. Verification recalculates current hash
4. Comparison with stored hash
5. Status: "Verified" or "Tampered"

## 🧠 Machine Learning Pipeline

### Analysis Features
- **Anomaly Detection**: Statistical outlier identification
- **Benford's Law**: Digit frequency analysis
- **Vendor Frequency**: Unusual pattern detection
- **Risk Scoring**: Comprehensive risk assessment

### Risk Categories
- **High Risk**: Immediate investigation required
- **Medium Risk**: Monitor closely
- **Low Risk**: Normal activity
- **No Risk**: Clear transactions

## 📁 Project Structure

```
echo_audit/
├── audit_app/
│   ├── models.py          # Database models
│   ├── views.py            # Django views with blockchain
│   ├── ml_engine.py        # Machine learning algorithms
│   ├── report_generator.py # PDF generation
│   ├── blockchain.py       # Blockchain service
│   └── templates/         # HTML templates
├── contracts/
│   └── AuditReportRegistry.sol  # Smart contract
├── echo_audit/
│   └── settings.py         # Django settings
├── requirements.txt        # Python dependencies
├── deploy_blockchain.py   # Contract deployment script
└── manage.py             # Django management
```

## 🔧 Configuration

### Blockchain Settings
Edit `echo_audit/settings.py` to configure:
```python
# Blockchain Configuration
BLOCKCHAIN_CONFIG_PATH = os.path.join(BASE_DIR, 'blockchain_config.json')
GANACHE_URL = 'http://127.0.0.1:7545'
```

### Environment Variables
Create `.env` file for sensitive data:
```env
SECRET_KEY=your-secret-key
DEBUG=True
GANACHE_URL=http://127.0.0.1:7545
```

## 🧪 Testing

### Run Tests
```bash
python manage.py test
```

### Blockchain Testing
1. Ensure Ganache is running
2. Deploy contract: `python deploy_blockchain.py`
3. Test verification workflow in dashboard
4. Check blockchain status endpoint

## 📈 API Endpoints

### Core Endpoints
- `GET /` - Landing page
- `POST /upload/` - Upload and analyze data
- `GET /dashboard/` - Main dashboard
- `GET /download-report/` - Generate PDF report
- `POST /verify-report/` - Verify report integrity
- `GET /blockchain-status/` - Blockchain connection status

### Authentication
- `GET /login/` - User login
- `POST /register/` - User registration
- `POST /logout/` - User logout

## 🔍 Troubleshooting

### Common Issues

#### Blockchain Connection Failed
- Ensure Ganache is running
- Check RPC URL in settings
- Verify contract deployment

#### Contract Not Found
- Run `python deploy_blockchain.py`
- Check `blockchain_config.json` exists
- Verify contract address

#### Verification Errors
- Ensure report was downloaded after blockchain setup
- Check report ID format
- Verify blockchain connection

#### ML Pipeline Issues
- Check CSV format requirements
- Verify data preprocessing
- Check model training data

### Debug Mode
Enable debug logging:
```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

## 🚀 Deployment

### Production Setup
1. Set `DEBUG=False` in settings
2. Configure production database
3. Set up proper blockchain node (not Ganache)
4. Deploy smart contract to mainnet/testnet
5. Configure HTTPS and security headers
6. Set up monitoring and logging

### Docker Deployment
```dockerfile
# Dockerfile example
FROM python:3.9
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
EXPOSE 8000
CMD ["python", "manage.py", "runserver", "0.0.0.0:8000"]
```

## 📝 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🤝 Contributing

1. Fork the repository
2. Create feature branch
3. Make your changes
4. Add tests
5. Submit pull request

## 📞 Support

For support and questions:
- Create an issue on GitHub
- Check the troubleshooting section
- Review the API documentation

## 🔄 Version History

- **v2.0.0**: Added blockchain integration
- **v1.0.0**: Initial ML audit system

---

**⚡ Powered by AI & Blockchain for Financial Security**
