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
    layout="wide",
    initial_sidebar_state="expanded"
)

st.title("🌿 AirWise")
st.write("Welcome to AirWise")