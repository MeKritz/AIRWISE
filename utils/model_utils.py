import streamlit as st
import pandas as pd
import joblib

@st.cache_resource
def load_trained_model():
    """Loads and caches your trained machine learning model."""
    try:
        # Replace 'models/aqi_model.pkl' with your actual model path once uploaded
        model = joblib.load("models/aqi_model.pkl") 
        return model
    except FileNotFoundError:
        return None

def predict_aqi(features_df):
    """Predicts AQI using your trained model."""
    model = load_trained_model()
    
    if model is not None:
        # Make predictions using your uploaded model
        return model.predict(features_df)
    else:
        # Fallback dummy predictions until you upload your .pkl file
        return [45, 62, 88]