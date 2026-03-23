from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.db.models import Count
from django.http import HttpResponse, JsonResponse
from django.utils import timezone
from .models import FinancialRecord, AnalysisResult, AuditSummary
from .ml_engine import analyze_transactions
from .report_generator import generate_pdf
from .blockchain import blockchain_service
from .forms import RegisterForm, UploadFileForm
import pandas as pd
import os
import logging
from django.db.models.functions import TruncMonth
import uuid
from datetime import datetime

# Configure logging
logger = logging.getLogger(__name__)

def detect_and_map_columns(columns):
    """
    Automatically detect and map CSV columns to standard names
    """
    # Convert all column names to lowercase for easier matching
    columns_lower = [col.lower().strip() for col in columns]
    mapping = {}
    
    # Special handling for fraud detection dataset
    if 'step' in columns_lower and 'amount' in columns_lower:
        # This looks like the standard fraud detection dataset
        step_idx = columns_lower.index('step')
        amount_idx = columns_lower.index('amount')
        
        # Map step as date (will convert to sequential dates)
        mapping[columns[step_idx]] = 'date'
        mapping[columns[amount_idx]] = 'amount'
        
        # Map nameOrig as vendor if available
        if 'nameorig' in columns_lower:
            nameorig_idx = columns_lower.index('nameorig')
            mapping[columns[nameorig_idx]] = 'vendor'
        
        # Map type as category if available
        if 'type' in columns_lower:
            type_idx = columns_lower.index('type')
            mapping[columns[type_idx]] = 'category'
        
        return mapping
    
    # Date column detection - expanded keywords
    date_keywords = [
        'date', 'transaction_date', 'trans_date', 'datetime', 'time', 
        'created_at', 'posted_date', 'transaction_time', 'timestamp',
        'date_of_transaction', 'transaction', 'when', 'period', 'step'
    ]
    
    # Amount column detection - expanded keywords
    amount_keywords = [
        'amount', 'value', 'price', 'cost', 'total', 'sum', 'debit', 
        'credit', 'transaction_amount', 'payment', 'charge', 'fee',
        'expense', 'income', 'revenue', 'balance', 'quantity', 'number'
    ]
    
    # Vendor/Payee detection - expanded keywords
    vendor_keywords = [
        'vendor', 'payee', 'merchant', 'store', 'company', 'recipient', 
        'to', 'from', 'description', 'details', 'memo', 'notes',
        'account', 'name', 'client', 'customer', 'supplier', 'nameorig', 'namedest'
    ]
    
    # Category detection - expanded keywords
    category_keywords = [
        'category', 'type', 'classification', 'group', 'class', 'tag',
        'kind', 'nature', 'purpose', 'reason', 'label', 'section'
    ]
    
    # Transaction ID detection - expanded keywords
    id_keywords = [
        'id', 'transaction_id', 'trans_id', 'reference', 'ref', 'number', 
        'seq', 'sequence', 'order', 'invoice', 'receipt', 'code', 'step'
    ]
    
    # Helper function to find best match
    def find_column(keywords):
        for keyword in keywords:
            for i, col in enumerate(columns_lower):
                # Check for exact match or partial match
                if keyword == col or keyword in col or col in keyword:
                    return columns[i]
        return None
    
    # Find columns
    date_col = find_column(date_keywords)
    amount_col = find_column(amount_keywords)
    
    if date_col:
        mapping[date_col] = 'date'
    if amount_col:
        mapping[amount_col] = 'amount'
    
    # Optional columns
    vendor_col = find_column(vendor_keywords)
    category_col = find_column(category_keywords)
    id_col = find_column(id_keywords)
    
    if vendor_col:
        mapping[vendor_col] = 'vendor'
    if category_col:
        mapping[category_col] = 'category'
    if id_col:
        mapping[id_col] = 'transaction_id'
    
    # Check if we found at least date and amount (minimum required)
    if 'date' in mapping and 'amount' in mapping:
        return mapping
    
    return None

def register_view(request):
    if request.method == "POST":
        form = RegisterForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect("login")
    else:
        form = RegisterForm()

    return render(request, "register.html", {"form": form})

def landing_page(request):
    return render(request, "landing.html")

# ============================
# Upload & Analyze
# ============================
@login_required
def upload_file(request):
    if request.method == "POST":
        form = UploadFileForm(request.POST, request.FILES)
        if form.is_valid():
            file = request.FILES['file']
            
            try:
                # Read CSV file
                import io
                print(f"Upload: Starting to read file: {file.name}")
                logger.info(f"Upload: Starting to read file: {file.name}")
                
                # Rewind and read the file into pandas safely
                file.seek(0)
                df = pd.read_csv(io.StringIO(file.read().decode('utf-8', errors='replace')))
                
                print(f"Upload: Successfully read CSV with shape: {df.shape}")
                logger.info(f"Upload: Successfully read CSV with shape: {df.shape}")
                print(f"Upload: Columns found: {df.columns.tolist()}")
                logger.info(f"Upload: Columns found: {df.columns.tolist()}")
                
                # Auto-detect and map columns
                column_mapping = detect_and_map_columns(df.columns.tolist())
                print(f"Upload: Column mapping result: {column_mapping}")
                logger.info(f"Upload: Column mapping result: {column_mapping}")
                
                if not column_mapping:
                    print(f"Upload: Column mapping failed - no mapping returned")
                    logger.error(f"Upload: Column mapping failed - no mapping returned")
                    detected_info = f"Detected columns: {', '.join(df.columns.tolist())}"
                    return render(request, "upload.html", {
                        "form": form, 
                        "error": f"Could not detect required data columns. {detected_info}. Please ensure your CSV contains at least date and amount columns.",
                        "detected_columns": df.columns.tolist()
                    })
                
                print(f"Upload: Proceeding with column mapping: {column_mapping}")
                logger.info(f"Upload: Proceeding with column mapping: {column_mapping}")
                
                # Rename columns to standard names
                df = df.rename(columns=column_mapping)
                print(f"Upload: Columns renamed to: {df.columns.tolist()}")
                logger.info(f"Upload: Columns renamed to: {df.columns.tolist()}")
                
                # Generate transaction_id if not present
                if 'transaction_id' not in df.columns:
                    df['transaction_id'] = range(1, len(df) + 1)
                    print("Upload: Generated transaction_id")
                    logger.info("Upload: Generated transaction_id")
                
                # Generate vendor if not present
                if 'vendor' not in df.columns:
                    df['vendor'] = 'Unknown'
                    print("Upload: Generated vendor column")
                    logger.info("Upload: Generated vendor column")
                
                # Generate category if not present
                if 'category' not in df.columns:
                    df['category'] = 'Uncategorized'
                    print("Upload: Generated category column")
                    logger.info("Upload: Generated category column")
                
                print(f"Upload: DataFrame before cleaning: {df.shape}")
                logger.info(f"Upload: DataFrame before cleaning: {df.shape}")
                print(f"Upload: Data types: {df.dtypes.to_dict()}")
                logger.info(f"Upload: Data types: {df.dtypes.to_dict()}")
                
                # Basic cleaning
                # Special handling for fraud detection dataset
                if 'step' in df.columns:
                    # Convert step numbers to sequential dates starting from a base date
                    base_date = pd.to_datetime('2023-01-01')
                    df['date'] = df['step'].apply(lambda x: (base_date + pd.Timedelta(days=x-1)).date())
                else:
                    df['date'] = pd.to_datetime(df['date']).dt.date
                
                # Handle data issues in fraud detection dataset
                # Remove rows with zero or negative amounts that might cause division errors
                if 'amount' in df.columns:
                    df = df[df['amount'] != 0]  # Remove zero amounts
                    df = df[df['amount'] > 0]   # Keep only positive amounts for analysis
                
                # Handle missing or invalid data
                df = df.dropna(subset=['amount', 'date'])  # Remove rows with missing critical data
                df.drop_duplicates(inplace=True)

                # Run ML analysis
                try:
                    df, trust_score = analyze_transactions(df)
                    print(f"Upload: ML analysis completed successfully with trust_score: {trust_score}")
                    logger.info(f"Upload: ML analysis completed successfully with trust_score: {trust_score}")
                except Exception as ml_error:
                    # If ML analysis fails, still try to save basic data
                    print(f"ML Analysis Error: {ml_error}")
                    logger.error(f"ML Analysis Error: {ml_error}")
                    trust_score = 75.0  # Default trust score
                    print("Upload: Using default trust score due to ML analysis failure")
                    logger.error("Upload: Using default trust score due to ML analysis failure")
                    
                    # Add basic analysis columns if ML failed
                    if 'anomaly_score' not in df.columns:
                        df['anomaly_score'] = 0.5
                    if 'benford_score' not in df.columns:
                        df['benford_score'] = 0.5
                    if 'vendor_frequency' not in df.columns:
                        df['vendor_frequency'] = 1.0
                    if 'risk_level' not in df.columns:
                        df['risk_level'] = 'Medium Risk'
                    print("Upload: Generated default analysis columns")
                    logger.info("Upload: Generated default analysis columns")
                else:
                    print("Upload: ML analysis columns already exist in DataFrame")
                    logger.info("Upload: ML analysis columns already exist in DataFrame")

                # Clear previous data (optional for demo)
                FinancialRecord.objects.all().delete()
                AnalysisResult.objects.all().delete()
                print("Upload: Cleared previous data from database")
                logger.info("Upload: Cleared previous data from database")

                # Save records
                records_saved = 0
                for _, row in df.iterrows():
                    try:
                        record = FinancialRecord.objects.create(
                            transaction_id=row['transaction_id'],
                            date=row['date'],
                            amount=row['amount'],
                            vendor=row['vendor'],
                            category=row['category']
                        )
                        records_saved += 1
                        AnalysisResult.objects.create(
                            transaction=record,
                            anomaly_score=row['anomaly_score'],
                            benford_score=row['benford_score'],
                            vendor_frequency=row['vendor_frequency'],
                            risk_level=row['risk_level']
                        )
                        records_saved += 1
                    except Exception as save_error:
                        print(f"Error saving record {row['transaction_id']}: {save_error}")
                        logger.error(f"Error saving record {row['transaction_id']}: {save_error}")
                
                print(f"Upload: Successfully saved {records_saved} records to database")
                logger.info(f"Upload: Successfully saved {records_saved} records to database")

                AuditSummary.objects.create(trust_score=trust_score)

                return redirect('dashboard')

            except Exception as e:
                import traceback
                error_trace = traceback.format_exc()
                print(f"Upload: Exception caught: {error_trace}")
                logger.error(f"Upload: Exception caught: {error_trace}")
                return render(request, "upload.html", {
                    "form": form, 
                    "error": f"Error processing file: {str(e)}"
                })
        else:
            return render(request, "upload.html", {"form": form, "error": "Please select a valid file."})

    return render(request, "upload.html", {"form": UploadFileForm(), "audit_summary_exists": AuditSummary.objects.exists()})
# Dashboard View
# ============================
@login_required
def dashboard(request):
    try:
        summary = AuditSummary.objects.latest('created_at')
        print(f"Dashboard: Found summary with trust_score: {summary.trust_score}")
    except AuditSummary.DoesNotExist:
        print("Dashboard: No AuditSummary found - redirecting to upload")
        return redirect('upload/')
    
    # Risk distribution
    risk_counts = AnalysisResult.objects.values('risk_level') \
        .annotate(count=Count('risk_level'))
    print(f"Dashboard: Risk counts: {list(risk_counts)}")
    
    labels = [item['risk_level'] for item in risk_counts]
    values = [item['count'] for item in risk_counts]
    print(f"Dashboard: Labels: {labels}, Values: {values}")

    # Suspicious transactions
    suspicious = AnalysisResult.objects.filter(risk_level="High Risk")
    print(f"Dashboard: Found {suspicious.count()} high-risk transactions")
    
    # Alert logic
    alert_message = None
    if suspicious.count() > 5:
        alert_message = " High number of suspicious transactions detected!"

    # ============================
    # Monthly Trend Data
    # ============================
    monthly_data = (
        AnalysisResult.objects
        .filter(risk_level="High Risk")
        .annotate(month=TruncMonth('transaction__date'))
        .values('month')
        .annotate(count=Count('id'))
        .order_by('month')
    )

    trend_labels = []
    trend_values = []

    for item in monthly_data:
        trend_labels.append(item['month'].strftime("%b"))
        trend_values.append(item['count'])

    context = {
        "trust_score": summary.trust_score,
        "labels": labels,
        "values": values,
        "suspicious": suspicious,
        "alert_message": alert_message,
        "trend_labels": trend_labels,
        "trend_values": trend_values
    }

    return render(request, "dashboard.html", context)


# ============================
# PDF Download View with Blockchain
# ============================
@login_required
def download_report(request):
    summary = AuditSummary.objects.latest('created_at')
    suspicious = AnalysisResult.objects.filter(risk_level="High Risk")

    file_path = "audit_report.pdf"
    generate_pdf(file_path, summary.trust_score, suspicious)

    # Read the generated PDF content
    with open(file_path, "rb") as pdf:
        pdf_content = pdf.read()

    # Generate unique report ID
    report_id = f"audit_report_{summary.id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
    
    # Store hash on blockchain
    blockchain_tx_hash = None
    blockchain_error = None
    
    try:
        if blockchain_service.is_connected():
            blockchain_tx_hash = blockchain_service.register_report_hash(report_id, pdf_content)
        else:
            blockchain_error = "Blockchain service not connected"
    except Exception as e:
        blockchain_error = str(e)

    # Create response
    response = HttpResponse(pdf_content, content_type="application/pdf")
    response['Content-Disposition'] = f'attachment; filename="audit_report_{summary.id}.pdf"'
    
    # Add blockchain info to headers for debugging
    if blockchain_tx_hash:
        response['X-Blockchain-Tx-Hash'] = blockchain_tx_hash
        response['X-Report-ID'] = report_id
    elif blockchain_error:
        response['X-Blockchain-Error'] = blockchain_error

    return response


# ============================
# Blockchain Verification View
# ============================
@login_required
def verify_report(request):
    """Verify report integrity using blockchain"""
    if request.method == "POST":
        report_id = request.POST.get('report_id')
        
        if not report_id:
            return JsonResponse({'error': 'Report ID is required'}, status=400)
        
        try:
            # Get the latest audit summary
            summary = AuditSummary.objects.latest('created_at')
            suspicious = AnalysisResult.objects.filter(risk_level="High Risk")
            
            # Generate the PDF content again for verification
            temp_file_path = f"temp_verify_report_{summary.id}.pdf"
            generate_pdf(temp_file_path, summary.trust_score, suspicious)
            
            # Read the PDF content
            with open(temp_file_path, "rb") as pdf:
                pdf_content = pdf.read()
            
            # Verify against blockchain
            if blockchain_service.is_connected():
                verification_result = blockchain_service.verify_report_integrity(report_id, pdf_content)
                
                # Clean up temp file
                if os.path.exists(temp_file_path):
                    os.remove(temp_file_path)
                
                return JsonResponse(verification_result)
            else:
                return JsonResponse({'error': 'Blockchain service not connected'}, status=503)
                
        except Exception as e:
            # Clean up temp file if it exists
            temp_file_path = f"temp_verify_report_{summary.id}.pdf"
            if os.path.exists(temp_file_path):
                os.remove(temp_file_path)
            
            return JsonResponse({'error': f'Verification failed: {str(e)}'}, status=500)
    
    return JsonResponse({'error': 'Invalid request method'}, status=405)


# ============================
# Blockchain Status View
# ============================
@login_required
def blockchain_status(request):
    """Get blockchain connection and contract status for logged-in user"""
    try:
        # Get user's blockchain address (for demo, use the service address)
        # In production, each user should have their own blockchain address
        user_address = blockchain_service.account_address
        
        status = {
            'connected': blockchain_service.is_connected(),
            'contract_address': blockchain_service.contract_address,
            'user_address': user_address,
            'latest_block': None,
            'user_report_count': 0,
            'total_report_count': 0
        }
        
        if blockchain_service.is_connected():
            status['latest_block'] = blockchain_service.w3.eth.block_number
            
            # Get total reports (all users)
            if blockchain_service.contract:
                status['total_report_count'] = blockchain_service.contract.functions.getReportCount().call()
                
                # Get user-specific reports by checking all reports
                total_reports = status['total_report_count']
                user_reports = 0
                
                # Check reports in batches to avoid gas limits
                batch_size = 50
                for offset in range(0, total_reports, batch_size):
                    try:
                        report_ids = blockchain_service.contract.functions.getReportIds(offset, min(batch_size, total_reports - offset)).call()
                        
                        # Check each report if it belongs to current user
                        for report_id in report_ids:
                            try:
                                report_data = blockchain_service.contract.functions.getReport(report_id).call()
                                if report_data[2] == user_address:  # auditor address matches
                                    user_reports += 1
                            except:
                                continue
                    except:
                        continue
                
                status['user_report_count'] = user_reports
        
        return JsonResponse(status)
        
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)