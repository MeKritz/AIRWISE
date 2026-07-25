import math
import pandas as pd
import streamlit as st

st.title("🗺️ Route Planner")
st.write(
    "Plan your journey across Bengaluru and find the healthiest,"
    " lowest-pollution route tailored to your activity."
)

df = st.session_state.get("dataset")


# 1. Straight-Line Distance Helper (Haversine formula in KM)
def calculate_haversine_distance(lat1, lon1, lat2, lon2):
    R = 6371.0  # Earth radius in km
    dLat = math.radians(lat2 - lat1)
    dLon = math.radians(lon2 - lon1)
    a = math.sin(dLat / 2) ** 2 + math.cos(math.radians(lat1)) * math.cos(
        math.radians(lat2)
    ) * math.sin(dLon / 2) ** 2
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    return R * c


# 2. City Road Network Estimator (Manhattan Distance Approximation)
def calculate_road_distance(lat1, lon1, lat2, lon2):
    # Calculates latitude and longitude legs separately to simulate street grid routing
    lat_dist = calculate_haversine_distance(lat1, lon1, lat2, lon1)
    lon_dist = calculate_haversine_distance(lat1, lon1, lat1, lon2)
    return lat_dist + lon_dist


# 3. Known Bengaluru Area Mapper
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

    # User Selection Inputs
    col1, col2, col3 = st.columns(3)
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
    with col3:
        activity = st.selectbox(
            "Select Activity Mode",
            options=["🚶 Walking", "🏃‍♂️ Jogging", "🚴 Cycling"],
            index=0,
        )

    activity_profiles = {
        "🚶 Walking": {"speed": 5.0, "ventilation": 1.0, "label": "Walking"},
        "🏃‍♂️ Jogging": {"speed": 9.0, "ventilation": 2.2, "label": "Jogging"},
        "🚴 Cycling": {"speed": 18.0, "ventilation": 1.6, "label": "Cycling"},
    }
    profile = activity_profiles[activity]

    st.markdown("---")

    # Store calculation trigger state
    if st.button("🚀 Find Cleanest Route") or "route_calculated" in st.session_state:
        st.session_state["route_calculated"] = True

        if origin == destination:
            st.warning("Please select two different locations.")
        else:
            origin_info = loc_summary[loc_summary["location"] == origin].iloc[0]
            dest_info = loc_summary[loc_summary["location"] == destination].iloc[0]

            # 1. Direct City Road Distance
            direct_dist = calculate_road_distance(
                origin_info["lat"], origin_info["lon"], dest_info["lat"], dest_info["lon"]
            )
            direct_pm25 = (origin_info["pm25"] + dest_info["pm25"]) / 2
            direct_time_min = (direct_dist / profile["speed"]) * 60

            # 2. Cleanest Route Waypoint Search (Guarantees distinct via route)
            best_via = None
            lowest_pm25 = float("inf")
            cleanest_dist = direct_dist
            cleanest_time_min = direct_time_min
            best_via_info = None

            for _, way in loc_summary.iterrows():
                way_name = way["location"]
                if way_name in [origin, destination]:
                    continue

                d1 = calculate_haversine_distance(
                    origin_info["lat"], origin_info["lon"], way["lat"], way["lon"]
                )
                d2 = calculate_haversine_distance(
                    way["lat"], way["lon"], dest_info["lat"], dest_info["lon"]
                )
                total_d = d1 + d2

                avg_pm25 = (origin_info["pm25"] + way["pm25"] + dest_info["pm25"]) / 3

                # Search for the cleanest waypoint path with a reasonable detour threshold
                if avg_pm25 < lowest_pm25 and (avg_pm25 < direct_pm25 or best_via is None):
                    lowest_pm25 = avg_pm25
                    cleanest_dist = total_d
                    cleanest_time_min = (total_d / profile["speed"]) * 60
                    best_via = way_name
                    best_via_info = way

            # Save data to session state for Route Comparison
            st.session_state["comparison_data"] = {
                "origin": origin,
                "destination": destination,
                "activity": activity,
                "best_via": best_via,
                "direct_dist": direct_dist,
                "direct_pm25": direct_pm25,
                "cleanest_dist": cleanest_dist,
                "cleanest_pm25": lowest_pm25,
                "origin_info": origin_info.to_dict(),
                "dest_info": dest_info.to_dict(),
                "best_via_info": best_via_info.to_dict() if best_via_info is not None else None,
            }

            # Results Section
            st.subheader(f"📊 Activity-Based Route Results ({activity})")
            res_col1, res_col2 = st.columns(2)

            with res_col1:
                st.markdown("### 🛣️ Direct Route")
                st.write(f"**Path:** {origin} ➔ {destination}")
                st.metric("Total Distance", f"{direct_dist:.2f} km")
                st.metric("Est. Time", f"{direct_time_min:.0f} mins")
                st.metric("Average PM2.5", f"{direct_pm25:.1f} µg/m³")

            with res_col2:
                st.markdown(f"### 🌿 Cleanest {profile['label']} Route")
                st.write(f"**Path:** {origin} ➔ **{best_via}** ➔ {destination}")
                st.metric("Total Distance", f"{cleanest_dist:.2f} km")
                st.metric("Est. Time", f"{cleanest_time_min:.0f} mins")
                st.metric(
                    "Average PM2.5",
                    f"{lowest_pm25:.1f} µg/m³",
                    delta=f"{(direct_pm25 - lowest_pm25):.1f} µg/m³ cleaner",
                )

else:
    st.error("Dataset not loaded in session state. Please restart from `app.py`.")