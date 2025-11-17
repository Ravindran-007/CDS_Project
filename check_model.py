import pandas as pd
import joblib

# Load the training data
print("=" * 60)
print("🔍 ANALYZING FRAUD DETECTION MODEL")
print("=" * 60)

# Load processed data
data = pd.read_csv('data/processed_data.csv')
print("\n📊 Dataset Overview:")
print(f"Total records: {len(data)}")
print(f"Features: {list(data.columns)}")

# Analyze fraud patterns
fraud_data = data[data['is_fraud'] == 1]
safe_data = data[data['is_fraud'] == 0]

print(f"\n🚨 Fraud Transactions: {len(fraud_data)} ({len(fraud_data)/len(data)*100:.2f}%)")
print(f"✅ Safe Transactions: {len(safe_data)} ({len(safe_data)/len(data)*100:.2f}%)")

print("\n" + "=" * 60)
print("📈 FRAUD TRANSACTION PATTERNS:")
print("=" * 60)
print("\nAmount Statistics (Fraud):")
print(fraud_data['amount'].describe())

print("\nRisk Score Statistics (Fraud):")
print(fraud_data['risk_score'].describe())

print("\n" + "=" * 60)
print("✅ SAFE TRANSACTION PATTERNS:")
print("=" * 60)
print("\nAmount Statistics (Safe):")
print(safe_data['amount'].describe())

print("\nRisk Score Statistics (Safe):")
print(safe_data['risk_score'].describe())

# Load and test the model
print("\n" + "=" * 60)
print("🤖 MODEL TESTING:")
print("=" * 60)

model = joblib.load('src/cds_model.pkl')
print(f"\nModel expects features: {list(model.feature_names_in_)}")

# Test some sample transactions
test_cases = [
    {"amount": 100, "risk_score": 50, "label": "Low amount, Low risk"},
    {"amount": 1000, "risk_score": 100, "label": "Medium amount, Medium risk"},
    {"amount": 5000, "risk_score": 400, "label": "High amount, High risk"},
    {"amount": 10000, "risk_score": 800, "label": "Very high amount, Very high risk"},
]

print("\n🧪 Test Predictions:")
print("-" * 60)
for case in test_cases:
    test_df = pd.DataFrame([{
        'amount': case['amount'],
        'risk_score': case['risk_score']
    }])
    prediction = model.predict(test_df)[0]
    proba = model.predict_proba(test_df)[0] if hasattr(model, 'predict_proba') else [0, 0]
    
    fraud_label = "🚨 FRAUD" if prediction == 1 else "✅ SAFE"
    print(f"{case['label']:40s} → {fraud_label} (Prob: {proba[1]:.3f})")

print("\n" + "=" * 60)
print("💡 RECOMMENDATIONS:")
print("=" * 60)

if len(fraud_data) > 0:
    min_fraud_amount = fraud_data['amount'].min()
    min_fraud_risk = fraud_data['risk_score'].min()
    print(f"• Minimum fraud amount in training: ${min_fraud_amount:.2f}")
    print(f"• Minimum fraud risk score in training: {min_fraud_risk:.2f}")
    print(f"\n✅ Your dashboard should generate transactions with:")
    print(f"   - Amount > ${min_fraud_amount:.2f}")
    print(f"   - Risk Score > {min_fraud_risk:.2f}")
    print(f"   to trigger fraud detection!")
else:
    print("⚠️ Warning: No fraud cases found in training data!")
    print("Your model might not detect any fraud.")

print("\n" + "=" * 60)