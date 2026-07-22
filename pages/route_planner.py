import streamlit as st
from utils.styles import load_css
load_css()

st.markdown(
    f"<style>{load_css()}</style>",
    unsafe_allow_html=True
)
from datetime import date, datetime
from streamlit_folium import st_folium
from utils.map_utils import create_sample_map

st.set_page_config(
    page_title="Route Planner",
    page_icon="🗺️",
    layout="wide"
)

st.title("🗺️ Route Planner")
st.write("Plan your journey and find the cleanest route.")

st.divider()

# Two-column layout
left, right = st.columns(2)

with left:
    source = st.text_input("📍 Source", placeholder="Enter starting location")

    destination = st.text_input(
        "🎯 Destination",
        placeholder="Enter destination"
    )

with right:
    travel_mode = st.radio(
        "🚶 Travel Mode",
        ["Walking", "Cycling", "Jogging"]
    )

    travel_date = st.date_input(
        "📅 Travel Date",
        value=date.today()
    )

    travel_time = st.time_input(
        "⏰ Travel Time",
        value=datetime.now().time()
    )

st.divider()
if st.button("🛣️ Generate Routes", use_container_width=True):

    routes = [
        {
            "Route": "Route 1",
            "Distance": "5.4 km",
            "Time": "18 min"
        },
        {
            "Route": "Route 2",
            "Distance": "5.9 km",
            "Time": "20 min"
        },
        {
            "Route": "Route 3",
            "Distance": "4.8 km",
            "Time": "17 min"
        }
    ]
    st.subheader("🗺️ Interactive Route Map")

    st.success("Routes generated successfully!")

    st.subheader("Available Routes")

    for route in routes:
        st.info(
            f"**{route['Route']}**\n\n"
            f"📏 Distance: {route['Distance']}\n\n"
            f"⏱️ Time: {route['Time']}"
        )

st.subheader("🗺️ Interactive Route Map")

map_object = create_sample_map()
st_folium(map_object, width=None, height=600)