import streamlit as st
from utils.styles import load_css
load_css()

st.markdown(
    f"<style>{load_css()}</style>",
    unsafe_allow_html=True
)

st.set_page_config(
    page_title="AirWise",
    page_icon="🌿",
    layout="wide"
)

st.markdown("""
<div style="text-align:center;padding:40px">

<h1>🌿 AirWise</h1>

<h3>AI-Powered Clean Route Planner</h3>

<p style="font-size:20px">
Choose the healthiest route,
not just the fastest.
</p>

</div>
""",unsafe_allow_html=True)
st.write(
"""
Find the healthiest route for walking,
cycling and jogging using AI-powered
air pollution prediction.
"""
)
st.divider()
col1, col2 = st.columns(2)

with col1:
    st.success("🛣 Smart Route Recommendation")
    st.success("🌍 Air Pollution Prediction")

with col2:
    st.success("🗺 Interactive Maps")
    st.success("📊 Route Comparison")
st.header("About AirWise")

st.write("""
AirWise recommends the cleanest travel route
instead of simply choosing the fastest route.

It predicts air pollution using Machine Learning
and compares multiple routes before recommending
the healthiest option.
""")
st.header("Workflow")

st.markdown("""
1. Enter Source & Destination

2. Generate Multiple Routes

3. Predict Air Pollution

4. Compare Pollution Levels

5. Recommend the Cleanest Route

6. Display Interactive Map
""")
c1, c2, c3, c4 = st.columns(4)

c1.metric("Routes Compared", "3")

c2.metric("Lowest AQI", "42")

c3.metric("Distance", "5.4 km")

c4.metric("Travel Time", "18 min")
if st.button("🚀 Start Planning"):
    st.success("Navigate to the Route Planner page from the sidebar.")
    