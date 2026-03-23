from django.db import models

class FinancialRecord(models.Model):
    transaction_id = models.CharField(max_length=100)
    date = models.DateField()
    amount = models.FloatField()
    vendor = models.CharField(max_length=200)
    category = models.CharField(max_length=100)

class AnalysisResult(models.Model):
    transaction = models.ForeignKey(FinancialRecord, on_delete=models.CASCADE)
    anomaly_score = models.FloatField()
    benford_score = models.FloatField()
    vendor_frequency = models.IntegerField(default=0)
    risk_level = models.CharField(max_length=50)

class AuditSummary(models.Model):
    trust_score = models.FloatField()
    created_at = models.DateTimeField(auto_now_add=True)
