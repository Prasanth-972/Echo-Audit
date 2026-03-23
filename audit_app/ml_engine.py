import pandas as pd
import numpy as np
from sklearn.ensemble import IsolationForest

# Vendor feature
def add_vendor_features(df):
    vendor_counts = df['vendor'].value_counts()
    df['vendor_frequency'] = df['vendor'].map(vendor_counts)
    return df

# Per-transaction Benford probability
def benford_probability(amount):
    if amount == 0:
        return 0
    digit = int(str(abs(int(amount)))[0])
    return np.log10(1 + 1/digit)

# Isolation Forest
def isolation_analysis(df):
    features = df[['amount', 'vendor_frequency']]
    model = IsolationForest(contamination=0.1, random_state=42)
    model.fit(features)

    df['anomaly_score'] = model.decision_function(features)
    df['anomaly_flag'] = model.predict(features)
    return df

# Main function
def analyze_transactions(df):
    df = add_vendor_features(df)
    df['benford_score'] = df['amount'].apply(benford_probability)
    df = isolation_analysis(df)

    df['risk_level'] = df.apply(
        lambda row: "High Risk" if row['anomaly_flag'] == -1 else "Safe",
        axis=1
    )

    high_risk_count = df[df['risk_level'] == "High Risk"].shape[0]
    trust_score = 100 - (high_risk_count / len(df) * 100)

    return df, trust_score
