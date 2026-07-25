import pandas as pd
import plotly.express as px
import streamlit as st

st.title("📈 AirWise Analytics Dashboard")

df = st.session_state.get("dataset")

if df is not None:
    # 1. Top KPI Metrics
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("📊 Total Records", f"{len(df):,}")
    col2.metric("🌡️ Avg Temp", f"{df['temperature'].mean():.1f} °C")
    col3.metric("🌿 Avg PM2.5", f"{df['PM2_5'].mean():.1f} µg/m³")
    col4.metric("💨 Avg Wind Speed", f"{df['wind_speed'].mean():.1f} m/s")

    st.divider()

    # Helper function for Bengaluru locations if column isn't present
    if "location" not in df.columns:

        def get_area_name(lat, lon):
            known_areas = [
                ("Indiranagar", 12.9784, 77.6408),
                ("Koramangala", 12.9352, 77.6245),
                ("HSR Layout", 12.9121, 77.6446),
                ("Whitefield", 12.9698, 77.7500),
                ("Jayanagar", 12.9308, 77.5838),
                ("MG Road", 12.9756, 77.6066),
                ("Hebbal", 13.0358, 77.5970),
                ("Yelahanka", 13.1007, 77.5963),
                ("Electronic City", 12.8399, 77.6770),
                ("Marathahalli", 12.9591, 77.6974),
            ]
            min_dist = float("inf")
            best_area = "Bengaluru"
            for name, a_lat, a_lon in known_areas:
                dist = (lat - a_lat) ** 2 + (lon - a_lon) ** 2
                if dist < min_dist:
                    min_dist = dist
                    best_area = name
            return best_area

        df["location"] = df.apply(
            lambda r: get_area_name(r["latitude"], r["longitude"]), axis=1
        )

    # Air Quality Categorization
    def get_aqi_category(val):
        if val <= 30:
            return "Good (0-30)"
        elif val <= 60:
            return "Moderate (31-60)"
        elif val <= 90:
            return "Unhealthy (61-90)"
        else:
            return "Hazardous (>90)"

    df["Air_Quality_Category"] = df["PM2_5"].apply(get_aqi_category)

    chart_col1, chart_col2 = st.columns(2)

    # Visualization 1: Donut Chart
    with chart_col1:
        st.subheader("🟢 Particle Metrics Index")
        st.caption("Breakdown of dataset records by WHO exposure levels.")

        cat_counts = (
            df["Air_Quality_Category"]
            .value_counts()
            .reset_index()
            .rename(
                columns={
                    "Air_Quality_Category": "Category",
                    "count": "Record Count",
                }
            )
        )

        fig_donut = px.pie(
            cat_counts,
            names="Category",
            values="Record Count",
            hole=0.5,
            color="Category",
            color_discrete_map={
                "Good (0-30)": "#2ecc71",
                "Moderate (31-60)": "#f1c40f",
                "Unhealthy (61-90)": "#e67e22",
                "Hazardous (>90)": "#e74c3c",
            },
        )
        fig_donut.update_traces(
            textposition="inside",
            textinfo="percent",
            hovertemplate="%{label}: <b>%{value} records</b>",
        )
        fig_donut.update_layout(
            showlegend=True,
            legend=dict(
                orientation="h", yanchor="bottom", y=-0.25, xanchor="center", x=0.5
            ),
            height=380,
            margin=dict(t=10, b=10, l=10, r=10),
        )
        st.plotly_chart(fig_donut, use_container_width=True)

    # Visualization 2: Area Air Quality Ranking (Replaces Scatter Plot)
    with chart_col2:
        st.subheader("📍 Pollution Levels by Location")
       
        loc_df = (
            df.groupby("location")["PM2_5"]
            .mean()
            .reset_index()
            .sort_values(by="PM2_5", ascending=True)
        )

        fig_bar = px.bar(
            loc_df,
            x="PM2_5",
            y="location",
            orientation="h",
            color="PM2_5",
            color_continuous_scale="RdYlGn_r",
            labels={"PM2_5": "Avg PM2.5 (µg/m³)", "location": "Zone"},
            text_auto=".1f",
        )
        fig_bar.update_layout(
            height=380,
            showlegend=False,
            coloraxis_showscale=False,
            margin=dict(t=10, b=10, l=10, r=10),
        )
        st.plotly_chart(fig_bar, use_container_width=True)

else:
    st.error("Dataset not loaded in session state. Please restart from `app.py`.")