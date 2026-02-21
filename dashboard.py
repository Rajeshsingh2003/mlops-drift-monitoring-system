import streamlit as st
import pandas as pd
import os
import glob
from streamlit_autorefresh import st_autorefresh

# -------- Page Config --------
st.set_page_config(page_title="MLOps Monitoring Dashboard", layout="wide")

# -------- Auto Refresh (every 5 sec) --------
st_autorefresh(interval=5000, key="refresh")

st.title("🚀 MLOps Monitoring Dashboard")

# -------- Paths --------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DRIFT_HISTORY_PATH = os.path.join(BASE_DIR, "api", "drift_history.csv")
MODEL_DIR = os.path.join(BASE_DIR, "ml_model")

# -------- Layout Columns --------
col1, col2, col3 = st.columns(3)

if os.path.exists(DRIFT_HISTORY_PATH):
    df_history = pd.read_csv(DRIFT_HISTORY_PATH)
    latest = df_history.iloc[-1]

    status = latest["status"]
    drift_score = round(latest["drift_score"], 4)

    # -------- Status Indicator --------
    with col1:
        if status == "High Drift":
            st.error(f"🚨 {status}")
        elif status == "Moderate Drift":
            st.warning(f"⚠ {status}")
        else:
            st.success(f"✅ {status}")

    # -------- Drift Score --------
    with col2:
        st.metric("Drift Score", drift_score)

    # -------- Model Versions --------
    model_files = glob.glob(os.path.join(MODEL_DIR, "model_*.pkl"))
    with col3:
        st.metric("Model Versions", len(model_files))

    # -------- Drift Chart --------
    st.subheader("📈 Drift Score Over Time")
    st.line_chart(df_history["drift_score"])

    # -------- Threshold Info --------
    st.markdown("""
    **Drift Thresholds:**
    - ✅ No Drift: < 1  
    - ⚠ Moderate Drift: 1 - 2  
    - 🚨 High Drift: > 2
    """)

    # -------- Drift History Table --------
    with st.expander("📋 View Full Drift History"):
        st.dataframe(df_history)

else:
    st.warning("No drift history found.")

# -------- Latest Model --------
st.subheader("🤖 Latest Model Version")

model_files = glob.glob(os.path.join(MODEL_DIR, "model_*.pkl"))

if model_files:
    latest_model = max(model_files, key=os.path.getctime)
    st.success(f"Active Model: {os.path.basename(latest_model)}")
else:
    st.warning("No versioned models found.")
