import streamlit as st
import pandas as pd
import requests
import time
import plotly.express as px
from datetime import datetime

# ----------------------------------------
# ⚔️ Cognitive Deception Shield Dashboard
# ----------------------------------------
st.set_page_config(page_title="Cognitive Deception Shield", layout="wide", initial_sidebar_state="expanded")

# Custom CSS for professional styling
st.markdown("""
    <style>
    .fraud-alert {
        background-color: #ff4444;
        padding: 15px;
        border-radius: 8px;
        color: white;
        font-weight: bold;
        animation: pulse 2s infinite;
    }
    @keyframes pulse {
        0%, 100% { opacity: 1; }
        50% { opacity: 0.7; }
    }
    </style>
""", unsafe_allow_html=True)

st.title("⚔️ Cognitive Deception Shield (CDS)")
st.caption("🤖 AI-powered Real-Time Transaction Fraud Monitoring | Live Analytics Dashboard")

API_URL = "http://127.0.0.1:8000/predict"

# ----------------------------------------
# Initialize session state
# ----------------------------------------
if "data" not in st.session_state:
    st.session_state.data = pd.DataFrame(columns=[
        "transaction_id", "user_id", "amount", "avg_amount", "hesitation_time", 
        "retry_count", "impulsiveness_index", "device_switch_entropy", 
        "behavioral_deviation", "merchant", "device", "location", "is_fraud", "timestamp"
    ])
if "last_refresh" not in st.session_state:
    st.session_state.last_refresh = time.time()
if "auto_refresh_counter" not in st.session_state:
    st.session_state.auto_refresh_counter = 0
if "fraud_alerts" not in st.session_state:
    st.session_state.fraud_alerts = []

# ----------------------------------------
# Sidebar Controls
# ----------------------------------------
st.sidebar.header("⚙️ Control Center")
auto_refresh = st.sidebar.checkbox("🔄 Auto Refresh", value=True)
refresh_interval = st.sidebar.slider("⏱️ Refresh Interval (seconds)", 1, 30, 5)
simulate_txn = st.sidebar.button("🎲 Simulate New Transaction", use_container_width=True)
test_fraud = st.sidebar.button("🔥 Test Fraud Transaction", use_container_width=True, type="primary")

# Display last refresh time
if len(st.session_state.data) > 0:
    st.sidebar.success(f"✅ Last refresh: {time.strftime('%H:%M:%S', time.localtime(st.session_state.last_refresh))}")

st.sidebar.divider()
st.sidebar.subheader("📊 View Options")
show_heatmap = st.sidebar.checkbox("Show Risk Heatmap", value=True)
show_user_analytics = st.sidebar.checkbox("Show User Analytics", value=True)
show_live_chart = st.sidebar.checkbox("Show Live Trend Chart", value=True)

st.sidebar.divider()
st.sidebar.subheader("🤖 Model Info")
if st.sidebar.button("Check Model Status"):
    try:
        response = requests.get("http://127.0.0.1:8000/", timeout=2)
        if response.status_code == 200:
            info = response.json()
            st.sidebar.success("✅ Model loaded")
            st.sidebar.json(info)
        else:
            st.sidebar.error("❌ Model not responding")
    except:
        st.sidebar.error("❌ API not connected")

# ----------------------------------------
# Simulate New Transaction
# ----------------------------------------
def simulate_transaction():
    txn_id = len(st.session_state.data) + 1
    
    # Create transaction with all necessary features
    txn = {
        "transaction_id": txn_id,
        "user_id": f"U{100 + (len(st.session_state.data) % 20)}",
        "amount": 1000 + len(st.session_state.data) * 50,
        "risk_score": 30 + len(st.session_state.data) * 5,
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }
    
    try:
        response = requests.post(API_URL, json=txn, timeout=5)
        if response.status_code == 200:
            result = response.json()
            is_fraud_value = result.get("is_fraud", False)
            if isinstance(is_fraud_value, int):
                is_fraud_value = bool(is_fraud_value)
            txn["is_fraud"] = is_fraud_value
            
            if is_fraud_value:
                alert = f"🚨 Transaction #{txn_id} | User: {txn['user_id']} | Amount: ${txn['amount']} | Risk: {txn['risk_score']}"
                st.session_state.fraud_alerts.insert(0, alert)
                if len(st.session_state.fraud_alerts) > 5:
                    st.session_state.fraud_alerts.pop()
                st.sidebar.error(f"🚨 FRAUD: Txn #{txn_id}")
            else:
                st.sidebar.success(f"✅ Safe: Txn #{txn_id}")
        else:
            txn["is_fraud"] = False
            st.warning(f"API error: {response.status_code}")
    except requests.exceptions.ConnectionError:
        txn["is_fraud"] = False
        st.error("⚠️ API Connection Failed! Start FastAPI server.")
    except Exception as e:
        txn["is_fraud"] = False
        st.error(f"Error: {e}")

    new_row = pd.DataFrame([txn])
    st.session_state.data = pd.concat([st.session_state.data, new_row], ignore_index=True)

# Trigger manual simulation
if simulate_txn:
    simulate_transaction()

# Test fraud transaction
if test_fraud:
    import random
    txn_id = len(st.session_state.data) + 1
    
    # Guaranteed high-risk fraud transaction based on training patterns
    selected_merchant = random.choice(['Amazon', 'Flipkart', 'Gpay', 'PhonePe'])
    selected_device = random.choice(['desktop', 'mobile'])
    selected_location = random.choice(['Bangalore', 'Chennai', 'Delhi', 'Mumbai'])
    
    txn = {
        "transaction_id": txn_id,
        "user_id": f"U{100 + (len(st.session_state.data) % 20)}",
        "amount": 4500.0,  # High amount (fraud mean ~2691)
        "avg_amount": 3500.0,
        "hesitation_time": 150.0,  # Very high
        "retry_count": 6,  # Many retries
        "impulsiveness_index": 0.95,  # Very high
        "device_switch_entropy": 0.9,  # Suspicious
        "behavioral_deviation": 0.95,  # Very high
        "merchant_Amazon": 1 if selected_merchant == "Amazon" else 0,
        "merchant_Flipkart": 1 if selected_merchant == "Flipkart" else 0,
        "merchant_Gpay": 1 if selected_merchant == "Gpay" else 0,
        "merchant_PhonePe": 1 if selected_merchant == "PhonePe" else 0,
        "device_desktop": 1 if selected_device == "desktop" else 0,
        "device_mobile": 1 if selected_device == "mobile" else 0,
        "location_Bangalore": 1 if selected_location == "Bangalore" else 0,
        "location_Chennai": 1 if selected_location == "Chennai" else 0,
        "location_Delhi": 1 if selected_location == "Delhi" else 0,
        "location_Mumbai": 1 if selected_location == "Mumbai" else 0,
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "merchant": selected_merchant,
        "device": selected_device,
        "location": selected_location
    }
    
    try:
        response = requests.post(API_URL, json=txn, timeout=5)
        if response.status_code == 200:
            result = response.json()
            is_fraud_value = result.get("is_fraud", False)
            if isinstance(is_fraud_value, int):
                is_fraud_value = bool(is_fraud_value)
            txn["is_fraud"] = is_fraud_value
            
            st.sidebar.warning(f"🧪 Test Transaction #{txn_id} - Fraud: {is_fraud_value}")
            st.sidebar.info(f"API Response: {result}")
        else:
            txn["is_fraud"] = False
            st.warning(f"API error: {response.status_code}")
    except Exception as e:
        txn["is_fraud"] = False
        st.error(f"Error: {e}")
    
    new_row = pd.DataFrame([txn])
    st.session_state.data = pd.concat([st.session_state.data, new_row], ignore_index=True)

# ----------------------------------------
# Auto-refresh simulation
# ----------------------------------------
if auto_refresh:
    current_time = time.time()
    time_since_refresh = current_time - st.session_state.last_refresh
    
    if time_since_refresh >= refresh_interval:
        simulate_transaction()
        st.session_state.last_refresh = current_time
        st.session_state.auto_refresh_counter += 1
        time.sleep(0.1)
        st.rerun()
    
    remaining = refresh_interval - int(time_since_refresh)
    if remaining > 0:
        st.sidebar.info(f"⏱️ Next refresh: {remaining}s")

# ----------------------------------------
# Fraud Alerts Section
# ----------------------------------------
if st.session_state.fraud_alerts:
    st.markdown("### 🚨 Recent Fraud Alerts")
    for alert in st.session_state.fraud_alerts[:3]:
        st.markdown(f'<div class="fraud-alert">{alert}</div>', unsafe_allow_html=True)
    st.divider()

# ----------------------------------------
# Key Metrics Dashboard
# ----------------------------------------
if len(st.session_state.data) > 0:
    fraud_series = st.session_state.data["is_fraud"].astype(bool)
    fraud_count = int(fraud_series.sum())
    total_txn = len(st.session_state.data)
    fraud_percent = (fraud_count / total_txn * 100) if total_txn > 0 else 0
    total_amount = st.session_state.data["amount"].sum()
    fraud_amount = st.session_state.data[st.session_state.data["is_fraud"] == True]["amount"].sum()
    avg_retries = st.session_state.data["retry_count"].mean()

    col1, col2, col3, col4, col5 = st.columns(5)
    col1.metric("🚨 Fraud Detected", fraud_count, delta=f"{fraud_percent:.1f}%")
    col2.metric("📦 Total Transactions", total_txn)
    col3.metric("💰 Total Amount", f"${total_amount:,.0f}")
    col4.metric("⚠️ Fraud Loss", f"${fraud_amount:,.0f}")
    col5.metric("🔄 Avg Retries", f"{avg_retries:.1f}")
else:
    st.info("🎯 No transactions yet. Click 'Simulate New Transaction' to start monitoring!")

# ----------------------------------------
# Recent Transactions Table
# ----------------------------------------
st.markdown("### 📋 Recent Transactions")

def color_fraud(val):
    if val == "FRAUD ⚠️":
        return 'background-color: #ff3333; color: white; font-weight: bold; font-size: 14px'
    else:
        return 'background-color: #00cc66; color: white; font-weight: bold; font-size: 14px'

if len(st.session_state.data) > 0:
    display_df = st.session_state.data[[
        "transaction_id", "user_id", "amount", "merchant", "device", 
        "location", "retry_count", "is_fraud", "timestamp"
    ]].tail(10).copy()
    
    display_df["is_fraud"] = display_df["is_fraud"].astype(bool)
    display_df["is_fraud"] = display_df["is_fraud"].map({True: "FRAUD ⚠️", False: "SAFE ✓"})
    
    styled_df = display_df.style.map(color_fraud, subset=["is_fraud"])
    st.dataframe(styled_df, width="stretch", height=400)
else:
    st.info("No transaction data available.")

st.divider()

# ----------------------------------------
# Live Fraud Detection Trend Chart
# ----------------------------------------
if show_live_chart and len(st.session_state.data) > 0:
    st.markdown("### 📈 Live Fraud Detection Trend")
    
    chart_data = st.session_state.data.copy()
    chart_data["is_fraud_bool"] = chart_data["is_fraud"].astype(bool)
    chart_data["Fraud Status"] = chart_data["is_fraud_bool"].map({True: "Fraud", False: "Safe"})
    
    fig = px.bar(chart_data, 
                 x="transaction_id", 
                 y="amount",
                 color="Fraud Status",
                 color_discrete_map={"Fraud": "#ff4444", "Safe": "#44ff44"},
                 title="Transaction Amount by Status",
                 labels={"amount": "Amount ($)", "transaction_id": "Transaction ID"},
                 hover_data=["user_id", "retry_count", "merchant", "device"])
    
    fig.update_layout(
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        font=dict(color='white'),
        height=400
    )
    
    st.plotly_chart(fig, use_container_width=True)

# ----------------------------------------
# Risk Heatmap Visualization
# ----------------------------------------
if show_heatmap and len(st.session_state.data) > 0:
    st.markdown("### 🔥 Fraud Risk Heatmap")
    
    col1, col2 = st.columns(2)
    
    with col1:
        fig_risk = px.histogram(st.session_state.data, 
                                x="retry_count",
                                color="is_fraud",
                                nbins=10,
                                title="Retry Count Distribution",
                                color_discrete_map={True: "#ff4444", False: "#44ff44"},
                                labels={"retry_count": "Retry Count", "count": "Frequency"})
        fig_risk.update_layout(height=350)
        st.plotly_chart(fig_risk, use_container_width=True)
    
    with col2:
        fig_amount = px.histogram(st.session_state.data,
                                  x="amount",
                                  color="is_fraud",
                                  nbins=20,
                                  title="Transaction Amount Distribution",
                                  color_discrete_map={True: "#ff4444", False: "#44ff44"},
                                  labels={"amount": "Amount ($)", "count": "Frequency"})
        fig_amount.update_layout(height=350)
        st.plotly_chart(fig_amount, use_container_width=True)

# ----------------------------------------
# User Behavior Analytics
# ----------------------------------------
if show_user_analytics and len(st.session_state.data) > 0:
    st.markdown("### 👤 User Behavior Analytics")
    
    user_stats = st.session_state.data.groupby("user_id").agg({
        "transaction_id": "count",
        "amount": ["sum", "mean"],
        "retry_count": "mean",
        "is_fraud": lambda x: (x.astype(bool).sum())
    }).round(2)
    
    user_stats.columns = ["Txn Count", "Total Amount", "Avg Amount", "Avg Retries", "Fraud Count"]
    user_stats = user_stats.sort_values("Fraud Count", ascending=False)
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("#### 🎯 Top Risky Users")
        top_risky = user_stats.head(10).reset_index()
        
        fig_users = px.bar(top_risky,
                          x="user_id",
                          y="Fraud Count",
                          color="Avg Retries",
                          title="Users with Most Fraud Transactions",
                          color_continuous_scale="Reds")
        fig_users.update_layout(height=350)
        st.plotly_chart(fig_users, use_container_width=True)
    
    with col2:
        st.markdown("#### 💎 User Transaction Patterns")
        
        # Convert to regular pandas DataFrame to avoid narwhals issues
        scatter_data = st.session_state.data[["amount", "risk_score", "user_id", "transaction_id", "is_fraud"]].copy()
        
        fig_scatter = px.scatter(scatter_data,
                                x="amount",
                                y="risk_score",
                                color="user_id",
                                title="Amount vs Risk Score by User",
                                hover_data=["transaction_id", "is_fraud"])
        fig_scatter.update_layout(height=350)
        st.plotly_chart(fig_scatter, use_container_width=True)
    
    st.markdown("#### 📊 Detailed User Statistics")
    st.dataframe(user_stats, width="stretch")

# ----------------------------------------
# System Statistics
# ----------------------------------------
if st.sidebar.checkbox("Show System Stats", value=False):
    with st.expander("🔧 System Statistics"):
        if len(st.session_state.data) > 0:
            st.write(f"**Total Transactions:** {len(st.session_state.data)}")
            st.write(f"**Auto-refresh Count:** {st.session_state.auto_refresh_counter}")
            st.write(f"**Average Amount:** ${st.session_state.data['amount'].mean():.2f}")
            st.write(f"**Average Retry Count:** {st.session_state.data['retry_count'].mean():.1f}")
            st.write(f"**Unique Users:** {st.session_state.data['user_id'].nunique()}")
            st.write(f"**Detection Rate:** {fraud_percent:.2f}%")
        else:
            st.info("No data available yet")