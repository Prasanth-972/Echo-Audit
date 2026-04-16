Echo-Audit is a sophisticated financial auditing platform that integrates Artificial Intelligence and Blockchain technology. It analyzes financial transaction data to detect anomalies and potential fraud, generates comprehensive audit reports, and secures the integrity of these reports on the Ethereum blockchain for tamper-proof verification.

## ✨ Key Features

-   **AI-Powered Fraud Detection**: Utilizes machine learning models, including Isolation Forest and Benford's Law analysis, to identify suspicious transactions and calculate a financial "Trust Score."
-   **Blockchain Integrity**: Generates a unique SHA-256 hash for each audit report and stores it on an Ethereum-based blockchain, ensuring reports are immutable and verifiable.
-   **Interactive Dashboard**: A user-friendly dashboard built with Django and Chart.js to visualize risk distribution, monthly trends, and high-risk transactions.
-   **Automated Data Processing**: Intelligently detects and maps columns from uploaded CSV files, accommodating various data formats without manual configuration.
-   **On-Chain Verification**: Provides a mechanism to verify the authenticity of a downloaded report against the immutable record on the blockchain.
-   **Automated PDF Reporting**: Generates professional, downloadable PDF audit reports summarizing the analysis and highlighting suspicious activities.

## 💻 Tech Stack

-   **Backend**: Django, Pandas, Scikit-learn
-   **Blockchain**: Solidity, Web3.py, Ganache (for local development)
-   **Frontend**: HTML, Bootstrap 5, Chart.js, JavaScript
-   **Database**: SQLite3
-   **Deployment**: Includes a script for easy local deployment of the `AuditReportRegistry` smart contract.

## ⚙️ Setup and Installation

Follow these steps to get a local copy of Echo-Audit up and running.

### Prerequisites

-   Python 3.8+
-   [Git](https://git-scm.com/)
-   [Ganache](https://trufflesuite.com/ganache/): A local personal Ethereum blockchain.

### 1. Clone the Repository

```bash
git clone https://github.com/prasanth-972/Echo-Audit.git
cd Echo-Audit
```

### 2. Install Dependencies

Install the required Python packages from the `requirements.txt` file.

```bash
pip install -r requirements.txt
```

### 3. Set Up Ganache

1.  Start your Ganache desktop application or CLI.
2.  Ensure it is running on the default RPC Server URL: `http://127.0.0.1:7545`.

### 4. Deploy the Smart Contract

Run the deployment script to compile and deploy the `AuditReportRegistry.sol` contract to your local Ganache instance. This script automatically configures the application to connect to the deployed contract.

```bash
python deploy_blockchain.py
```

You should see output confirming a successful connection to Ganache and deployment of the contract, ending with a "Blockchain deployment completed successfully!" message.

### 5. Set Up the Database

Apply the database migrations and create a superuser to access the admin panel.

```bash
python manage.py makemigrations
python manage.py migrate
python manage.py createsuperuser
```

### 6. Run the Development Server

Start the Django development server.

```bash
python manage.py runserver
```

The application is now running. Open your web browser and navigate to `http://127.0.0.1:8000`.

## 🚀 Usage Guide

1.  **Register & Login**: Create a new user account or log in with the superuser credentials created during setup.
2.  **Upload Data**: Navigate to the upload page. You can drag-and-drop or browse for a CSV file containing financial transactions. The system will automatically detect relevant columns like `date`, `amount`, `vendor`, and `category`.
3.  **AI Analysis**: Click "Analyze with AI". The system processes the data, runs it through the ML engine, and saves the results.
4.  **View Dashboard**: You will be redirected to the dashboard, which displays:
    -   An overall **Trust Score**.
    -   A **Risk Distribution** pie chart.
    -   A **Monthly Risk Trend** line chart.
    -   A table of **High Risk Transactions**.
5.  **Download Report**: Click the "Download Report" button on the dashboard. This generates a PDF report and registers its unique hash on the blockchain. The `X-Report-ID` and `X-Blockchain-Tx-Hash` will be included in the response headers.
6.  **Verify Report**: The application includes a backend endpoint `(/verify-report/)` to check a report's integrity. This process involves regenerating the report content, hashing it, and comparing the new hash with the one stored on the blockchain for the given Report ID.

## 🔐 Blockchain Integration Details

The integrity of audit reports is guaranteed using a custom Ethereum smart contract, `AuditReportRegistry.sol`.

-   **Hashing**: When a PDF report is generated, its content is used to create a unique SHA-256 hash.
-   **Registration**: This hash, along with a unique Report ID, is registered in the smart contract by calling the `registerReport` function. This creates an immutable, timestamped record.
-   **Verification**: To verify a report, the system re-calculates the hash of the current report file and uses the `verifyReport` function on the smart contract to compare it with the hash stored on the blockchain. Any discrepancy indicates that the report has been tampered with.
-   **Data Privacy**: Only the cryptographic hash of the report is stored on the blockchain, not the financial data itself, ensuring data privacy.

## 🧪 Testing

The repository includes an integration test script to verify that the blockchain components are working correctly with the Django application.

To run the tests, ensure Ganache is running and the contract has been deployed, then execute:

```bash
python test_blockchain_integration.py
```

This will test the blockchain connection, contract deployment, hash generation, storage, and verification functionalities.
