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
    page_title="Analytics Dashboard",
    page_icon="📈",
    layout="wide"
)
st.title("📈 AirWise Analytics Dashboard")

st.write(
    "Analyze pollution levels and compare available routes."
)

st.divider()
data = {
    "Route": ["Route 1", "Route 2", "Route 3"],
    "AQI": [75, 42, 91],
    "Distance": [5.2, 5.5, 4.8],
    "Time": [18, 20, 17]
}

df = pd.DataFrame(data)
avg_aqi = round(df["AQI"].mean())
lowest_aqi = df["AQI"].min()
avg_distance = round(df["Distance"].mean(), 1)
avg_time = round(df["Time"].mean())

c1, c2, c3, c4 = st.columns(4)

c1.metric("🛣 Total Routes", len(df))
c2.metric("🌿 Lowest AQI", lowest_aqi)
c3.metric("📏 Avg Distance", f"{avg_distance} km")
c4.metric("⏱ Avg Time", f"{avg_time} min")
left, right = st.columns(2)

with left:

    fig = px.bar(
        df,
        x="Route",
        y="AQI",
        color="AQI",
        text="AQI",
        title="AQI Comparison"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )
    with right:

     fig = px.pie(
        df,
        names="Route",
        values="Distance",
        title="Route Distance"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )
    left, right = st.columns(2)

with left:

    fig = px.bar(
        df,
        x="Route",
        y="Time",
        color="Route",
        text="Time",
        title="Travel Time"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )
    with right:

     fig = px.pie(
        df,
        names="Route",
        values="AQI",
        hole=0.5,
        title="Pollution Distribution"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )
    best_route = df.loc[df["AQI"].idxmin()]

st.divider()

st.success(
    f"""
### 🏆 Recommended Route

**{best_route['Route']}**

🌿 AQI : {best_route['AQI']}

📏 Distance : {best_route['Distance']} km

⏱ Travel Time : {best_route['Time']} min

This route has the lowest predicted pollution exposure
and is recommended for healthier outdoor travel.
"""
)
