import streamlit as st
import plotly.express as px

st.title("📈 AirWise Analytics Dashboard")

# Retrieve global dataset
df = st.session_state.get("dataset")

# Real Metrics from Dataset
col1, col2, col3, col4 = st.columns(4)
col1.metric("📊 Total Records", f"{len(df):,}")
col2.metric("🌡️ Avg Temp", f"{df['temperature'].mean():.1f} °C")
col3.metric("🌿 Avg PM2.5", f"{df['PM2_5'].mean():.1f} µg/m³")
col4.metric("💨 Avg Wind Speed", f"{df['wind_speed'].mean():.1f} m/s")

st.divider()

# Interactive Plot of PM2.5 Distribution
fig = px.histogram(df, x="PM2_5", nbins=30, title="Actual PM2.5 Distribution in Bengaluru")
st.plotly_chart(fig, use_container_width=True)