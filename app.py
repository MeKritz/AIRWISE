import streamlit as st

st.set_page_config(
    page_title="AirWise",
    page_icon="🌿",
    layout="wide"
)

# Define pages
home = st.Page(
    "pages/home.py",
    title="Home",
    icon="🏠"
)

planner = st.Page(
    "pages/route_planner.py",
    title="Route Planner",
    icon="🗺️"
)

comparison = st.Page(
    "pages/route_comparison.py",
    title="Route Comparison",
    icon="📊"
)

dashboard = st.Page(
    "pages/dashboard.py",
    title="Dashboard",
    icon="📈"
)

# Navigation
pg = st.navigation(
    [home, planner, comparison, dashboard]
)

pg.run()