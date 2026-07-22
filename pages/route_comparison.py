import streamlit as st
from utils.styles import load_css
load_css()

st.markdown(
    f"<style>{load_css()}</style>",
    unsafe_allow_html=True
)
import pandas as pd
import plotly.express as px

st.set_page_config(
    page_title="Route Comparison",
    page_icon="📊",
    layout="wide"
)
st.title("📊 Route Comparison Dashboard")

st.write(
    "Compare all available routes and choose the healthiest one."
)

st.divider()
data = {
    "Route": ["Route 1", "Route 2", "Route 3"],
    "AQI": [75, 42, 91],
    "Distance": [5.2, 5.5, 4.8],
    "Time": [18, 20, 17]
}

df = pd.DataFrame(data)
best_route = df.loc[df["AQI"].idxmin()]

st.success(
    f"""
🏆 Recommended Route

**{best_route['Route']}**

🌿 AQI: {best_route['AQI']}

📏 Distance: {best_route['Distance']} km

⏱ Time: {best_route['Time']} min
"""
)
st.subheader("Available Routes")

st.dataframe(
    df,
    use_container_width=True,
    hide_index=True
)
st.subheader("AQI Comparison")

fig = px.bar(
    df,
    x="Route",
    y="AQI",
    color="AQI",
    text="AQI",
    title="Air Quality Comparison"
)

st.plotly_chart(
    fig,
    use_container_width=True
)
st.subheader("Distance Comparison")

fig = px.bar(
    df,
    x="Route",
    y="Distance",
    text="Distance",
    title="Route Distance"
)

st.plotly_chart(
    fig,
    use_container_width=True
)
st.subheader("Travel Time")

fig = px.bar(
    df,
    x="Route",
    y="Time",
    text="Time",
    title="Travel Time"
)

st.plotly_chart(
    fig,
    use_container_width=True
)