import pandas as pd
import joblib
import numpy as np

# Load model and data
model = joblib.load('src/cds_model.pkl')
X_test = pd.read_csv('data/processed_data.csv').drop(columns=['transaction_id','user_id','is_fraud'])
data = pd.read_csv('data/processed_data.csv')

# Fraud probability & risk score
fraud_prob = model.predict_proba(X_test)[:,1]
risk_score = 0.7 * fraud_prob + 0.3 * data['behavioral_deviation']
data['risk_score'] = (risk_score * 100).round(2)
data['pre_fraud_alert'] = data['risk_score'] > 70

data.to_csv('data/final_results.csv', index=False)
print("Risk scoring completed!")
