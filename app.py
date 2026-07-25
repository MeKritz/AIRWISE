import os
from pathlib import Path
import pickle
import joblib
import pandas as pd
import streamlit as st

st.set_page_config(
    page_title="AirWise",
    page_icon="🌿",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Define base directory (the folder containing app.py)
BASE_DIR = Path(__file__).resolve().parent

# Define absolute paths for data and model
DATASET_PATH = BASE_DIR / "bangalore_airwise_dataset.csv"
MODEL_PATH = BASE_DIR / "final_aqi_model.pkl"

# 1. Load Dataset
if "dataset" not in st.session_state:
    if DATASET_PATH.exists():
        st.session_state["dataset"] = pd.read_csv(DATASET_PATH)
    else:
        st.error(f"Dataset not found at expected path: {DATASET_PATH}")
        st.stop()

# 2. Robust Model Loader (Handles both Pickle and Joblib formats)
if "model" not in st.session_state:
    if MODEL_PATH.exists():
        try:
            # Try pickle first
            with open(MODEL_PATH, "rb") as f:
                st.session_state["model"] = pickle.load(f)
        except Exception:
            try:
                # Fallback to joblib if pickle throws 'invalid load key'
                st.session_state["model"] = joblib.load(MODEL_PATH)
            except Exception as e:
                st.warning(f"Failed to load model: {e}")
                st.session_state["model"] = None
    else:
        st.session_state["model"] = None

# 3. Setup Navigation (Use clean relative paths for Streamlit Pages)
home = st.Page("pages/home.py", title="Home", icon="🏠", default=True)
planner = st.Page("pages/route_planner.py", title="Route Planner", icon="🗺️")
comparison = st.Page("pages/route_comparison.py", title="Route Comparison", icon="📊")
dashboard = st.Page("pages/dashboard.py", title="Dashboard", icon="📈")

pg = st.navigation([home, planner, comparison, dashboard])
pg.run()