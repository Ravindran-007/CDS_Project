from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import pandas as pd
import joblib

# Initialize the FastAPI app
app = FastAPI()

# Enable CORS for Streamlit
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Load the trained model
try:
    model = joblib.load("src/cds_model.pkl")
    print("✅ Model loaded successfully!")
    print("📊 Model expects features:", list(model.feature_names_in_))
    MODEL_FEATURES = list(model.feature_names_in_)
except Exception as e:
    print(f"⚠️ Error loading model: {e}")
    model = None
    MODEL_FEATURES = []

# Root endpoint
@app.get("/")
def home():
    return {
        "message": "Cognitive Deception Shield API is live!",
        "model_loaded": model is not None,
        "expected_features": MODEL_FEATURES
    }

# Health check endpoint
@app.get("/health")
def health():
    return {
        "status": "healthy" if model is not None else "degraded",
        "model_loaded": model is not None
    }

# Prediction endpoint
@app.post("/predict")
def predict(transaction: dict):
    try:
        if model is None:
            return {
                "transaction_id": transaction.get("transaction_id", "unknown"),
                "is_fraud": False,
                "error": "Model not loaded",
                "fraud_probability": 0.0
            }
        
        # Convert incoming JSON data into a DataFrame
        df = pd.DataFrame([transaction])
        
        # Align features with model expectations
        df = df.reindex(columns=MODEL_FEATURES, fill_value=0)
        
        # Make prediction
        prediction = model.predict(df)[0]
        
        # Get probability if available
        fraud_probability = 0.0
        if hasattr(model, 'predict_proba'):
            try:
                proba = model.predict_proba(df)[0]
                fraud_probability = float(proba[1]) if len(proba) > 1 else float(proba[0])
            except:
                fraud_probability = float(prediction)
        else:
            fraud_probability = float(prediction)
        
        # Convert prediction to boolean (CRITICAL FIX)
        is_fraud_bool = bool(int(prediction))
        
        # Return consistent response
        result = {
            "transaction_id": transaction.get("transaction_id", "unknown"),
            "is_fraud": is_fraud_bool,  # Return as boolean
            "fraud_probability": round(fraud_probability, 3),
            "risk_score": transaction.get("risk_score", 0),
            "amount": transaction.get("amount", 0)
        }
        
        # Log fraud detections
        if is_fraud_bool:
            print(f"🚨 FRAUD DETECTED: Transaction {result['transaction_id']} - Amount: {result['amount']}, Risk: {result['risk_score']}")
        
        return result
        
    except Exception as e:
        print(f"❌ Prediction error: {str(e)}")
        return {
            "transaction_id": transaction.get("transaction_id", "unknown"),
            "is_fraud": False,
            "error": str(e),
            "fraud_probability": 0.0
        }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)