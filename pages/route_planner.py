import math
import folium
import pandas as pd
import streamlit as st
from streamlit_folium import st_folium

st.title("🗺️ Route Planner")
st.write(
    "Plan your journey across Bengaluru and find the healthiest,"
    " lowest-pollution route with real-time interactive mapping."
)

df = st.session_state.get("dataset")


# 1. Distance Helper (Haversine formula in KM)
def calculate_distance(lat1, lon1, lat2, lon2):
    R = 6371.0  # Earth radius in km
    dLat = math.radians(lat2 - lat1)
    dLon = math.radians(lon2 - lon1)
    a = math.sin(dLat / 2) ** 2 + math.cos(math.radians(lat1)) * math.cos(
        math.radians(lat2)
    ) * math.sin(dLon / 2) ** 2
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    return R * c


# 2. Known Bengaluru Area Mapper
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
        ("BTM Layout", 12.9166, 77.6101),
        ("Banashankari", 12.9255, 77.5468),
        ("Rajajinagar", 12.9982, 77.5530),
        ("Malleswaram", 13.0031, 77.5643),
        ("Kalyan Nagar", 13.0280, 77.6392),
        ("Bellandur", 12.9304, 77.6784),
        ("Thanisandra", 13.0547, 77.6118),
        ("KR Puram", 13.0040, 77.6878),
        ("Nagarbhavi", 12.9620, 77.5100),
        ("Kengeri", 12.8996, 77.4827),
    ]
    min_dist = float("inf")
    best_area = "Bengaluru"
    for name, a_lat, a_lon in known_areas:
        dist = (lat - a_lat) ** 2 + (lon - a_lon) ** 2
        if dist < min_dist:
            min_dist = dist
            best_area = name
    return best_area


if df is not None:
    df_work = df.copy()
    if "location" not in df_work.columns:
        df_work["location"] = df_work.apply(
            lambda r: get_area_name(r["latitude"], r["longitude"]), axis=1
        )

    # Summarize dataset by location
    loc_summary = (
        df_work.groupby("location")
        .agg(
            lat=("latitude", "mean"),
            lon=("longitude", "mean"),
            pm25=("PM2_5", "mean"),
        )
        .reset_index()
    )

    areas_list = sorted(loc_summary["location"].unique().tolist())

    col1, col2 = st.columns(2)
    with col1:
        origin = st.selectbox(
            "Select Start Location", options=areas_list, index=0
        )
    with col2:
        destination = st.selectbox(
            "Select Destination",
            options=areas_list,
            index=min(1, len(areas_list) - 1),
        )

    st.markdown("---")

    # Store calculation trigger state
    if st.button("🚀 Find Cleanest Route") or "route_calculated" in st.session_state:
        st.session_state["route_calculated"] = True

        if origin == destination:
            st.warning("Please select two different locations.")
        else:
            origin_info = loc_summary[loc_summary["location"] == origin].iloc[0]
            dest_info = loc_summary[loc_summary["location"] == destination].iloc[0]

            # 1. Direct Route Calculations
            direct_dist = calculate_distance(
                origin_info["lat"], origin_info["lon"], dest_info["lat"], dest_info["lon"]
            )
            direct_pm25 = (origin_info["pm25"] + dest_info["pm25"]) / 2

            # 2. Cleanest Route Waypoint Search
            best_via = None
            lowest_pm25 = direct_pm25
            cleanest_dist = direct_dist
            best_via_info = None

            for _, way in loc_summary.iterrows():
                way_name = way["location"]
                if way_name in [origin, destination]:
                    continue

                d1 = calculate_distance(
                    origin_info["lat"], origin_info["lon"], way["lat"], way["lon"]
                )
                d2 = calculate_distance(
                    way["lat"], way["lon"], dest_info["lat"], dest_info["lon"]
                )
                total_d = d1 + d2

                avg_pm25 = (origin_info["pm25"] + way["pm25"] + dest_info["pm25"]) / 3

                if avg_pm25 < lowest_pm25 and total_d < (direct_dist * 2.5):
                    lowest_pm25 = avg_pm25
                    cleanest_dist = total_d
                    best_via = way_name
                    best_via_info = way

            # Results Section
            st.subheader("📊 Route Analysis Results")
            res_col1, res_col2 = st.columns(2)

            with res_col1:
                st.markdown("### 🛣️ Direct Route")
                st.write(f"**Path:** {origin} ➔ {destination}")
                st.metric("Total Distance", f"{direct_dist:.2f} km")
                st.metric("Average PM2.5", f"{direct_pm25:.1f} µg/m³")

            with res_col2:
                st.markdown("### 🌿 Cleanest Route")
                if best_via:
                    st.write(f"**Path:** {origin} ➔ **{best_via}** ➔ {destination}")
                else:
                    st.write(f"**Path:** {origin} ➔ {destination} *(Direct is already cleanest)*")

                st.metric("Total Distance", f"{cleanest_dist:.2f} km")
                st.metric(
                    "Average PM2.5",
                    f"{lowest_pm25:.1f} µg/m³",
                    delta=f"{(direct_pm25 - lowest_pm25):.1f} µg/m³ cleaner" if best_via else "Cleanest",
                )

            # 3. Folium Map Creation
            st.markdown("---")
            st.subheader("🗺️ Real-Time Interactive Route Map")

            center_lat = (origin_info["lat"] + dest_info["lat"]) / 2
            center_lon = (origin_info["lon"] + dest_info["lon"]) / 2

            m = folium.Map(
                location=[center_lat, center_lon],
                zoom_start=12,
                tiles="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png",
                attr="OpenStreetMap contributors",
            )

            # Start Marker
            folium.Marker(
                [origin_info["lat"], origin_info["lon"]],
                popup=f"<b>Start:</b> {origin}<br>PM2.5: {origin_info['pm25']:.1f}",
                tooltip=f"Start: {origin}",
                icon=folium.Icon(color="red", icon="play"),
            ).add_to(m)

            # Destination Marker
            folium.Marker(
                [dest_info["lat"], dest_info["lon"]],
                popup=f"<b>Destination:</b> {destination}<br>PM2.5: {dest_info['pm25']:.1f}",
                tooltip=f"Destination: {destination}",
                icon=folium.Icon(color="blue", icon="stop"),
            ).add_to(m)

            # Direct Line (Grey Dash)
            folium.PolyLine(
                [[origin_info["lat"], origin_info["lon"]], [dest_info["lat"], dest_info["lon"]]],
                color="gray",
                weight=3,
                opacity=0.6,
                dash_array="5, 10",
                tooltip="Direct Route",
            ).add_to(m)

            # Cleanest Route Path (Green)
            if best_via_info is not None:
                folium.Marker(
                    [best_via_info["lat"], best_via_info["lon"]],
                    popup=f"<b>Waypoint:</b> {best_via}<br>PM2.5: {best_via_info['pm25']:.1f}",
                    tooltip=f"Clean Waypoint: {best_via}",
                    icon=folium.Icon(color="green", icon="leaf"),
                ).add_to(m)

                clean_path = [
                    [origin_info["lat"], origin_info["lon"]],
                    [best_via_info["lat"], best_via_info["lon"]],
                    [dest_info["lat"], dest_info["lon"]],
                ]
            else:
                clean_path = [
                    [origin_info["lat"], origin_info["lon"]],
                    [dest_info["lat"], dest_info["lon"]],
                ]

            folium.PolyLine(
                clean_path,
                color="green",
                weight=5,
                opacity=0.8,
                tooltip="Cleanest Route",
            ).add_to(m)

            # Zoom to fit bounds automatically
            m.fit_bounds([[origin_info["lat"], origin_info["lon"]], [dest_info["lat"], dest_info["lon"]]])

            # Render folium with locked empty returned_objects to prevent Streamlit reset collapse
            st_folium(
                m,
                width="100%",
                height=500,
                returned_objects=[],
                key="route_map_component",
            )

else:
    st.error("Dataset not loaded in session state. Please restart from `app.py`.")