import math
import folium
import pandas as pd
import plotly.express as px
import requests
import streamlit as st
from streamlit_folium import st_folium

st.title("📊 Route Comparison")
st.write(
    "Compare **Shortest Direct Road Routes** against **Cleanest Low-Pollution"
    " Road Routes** side-by-side on actual street networks."
)

data = st.session_state.get("comparison_data")
df = st.session_state.get("dataset")


# 1. Real Road Network Geometry Fetcher (OSRM API)
@st.cache_data(ttl=3600, show_spinner=False)
def get_road_path(waypoints):
    """Fetches actual street-by-street road geometry from OSRM API.

    waypoints: list of (lat, lon) tuples
    """
    try:
        # Format as lon,lat;lon,lat for OSRM
        loc_str = ";".join([f"{lon},{lat}" for lat, lon in waypoints])
        url = (
            f"http://router.project-osrm.org/route/v1/driving/{loc_str}?overview=full&geometries=geojson"
        )
        response = requests.get(url, timeout=4)
        if response.status_code == 200:
            res_data = response.json()
            if "routes" in res_data and len(res_data["routes"]) > 0:
                raw_coords = res_data["routes"][0]["geometry"]["coordinates"]
                # Convert [lon, lat] -> [lat, lon] for Folium mapping
                return [[c[1], c[0]] for c in raw_coords]
    except Exception:
        pass
    # Fallback to simple waypoints if network is unreachable
    return waypoints


# 2. Distance Helper
def calculate_distance(lat1, lon1, lat2, lon2):
    R = 6371.0
    dLat = math.radians(lat2 - lat1)
    dLon = math.radians(lon2 - lon1)
    a = math.sin(dLat / 2) ** 2 + math.cos(math.radians(lat1)) * math.cos(
        math.radians(lat2)
    ) * math.sin(dLon / 2) ** 2
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    return R * c


# 3. Known Area Mapper Helper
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


if data is None:
    st.info(
        "💡 Run a query in **Route Planner** or pick locations below to start"
        " comparison!"
    )

    if df is not None:
        st.markdown("---")
        st.subheader("⚡ Quick Comparison Launcher")

        df_work = df.copy()
        if "location" not in df_work.columns:
            df_work["location"] = df_work.apply(
                lambda r: get_area_name(r["latitude"], r["longitude"]), axis=1
            )

        loc_summary = (
            df_work.groupby("location")
            .agg(
                lat=("latitude", "mean"),
                lon=("longitude", "mean"),
                pm25=("PM2_5", "mean"),
            )
            .reset_index()
        )
        locations = sorted(loc_summary["location"].unique().tolist())

        col_a, col_b = st.columns(2)
        orig = col_a.selectbox("Start Point", locations, index=0)
        dest = col_b.selectbox(
            "Destination", locations, index=min(2, len(locations) - 1)
        )

        if st.button("🚀 Calculate & Compare Routes"):
            orig_info = loc_summary[loc_summary["location"] == orig].iloc[0]
            dest_info = loc_summary[loc_summary["location"] == dest].iloc[0]

            direct_dist = calculate_distance(
                orig_info["lat"],
                orig_info["lon"],
                dest_info["lat"],
                dest_info["lon"],
            )
            direct_pm25 = (orig_info["pm25"] + dest_info["pm25"]) / 2

            best_via = None
            lowest_pm25 = direct_pm25
            cleanest_dist = direct_dist
            best_via_info = None

            for _, way in loc_summary.iterrows():
                way_name = way["location"]
                if way_name in [orig, dest]:
                    continue

                d1 = calculate_distance(
                    orig_info["lat"], orig_info["lon"], way["lat"], way["lon"]
                )
                d2 = calculate_distance(
                    way["lat"], way["lon"], dest_info["lat"], dest_info["lon"]
                )
                total_d = d1 + d2
                avg_pm25 = (
                    orig_info["pm25"] + way["pm25"] + dest_info["pm25"]
                ) / 3

                if avg_pm25 < lowest_pm25 and total_d < (direct_dist * 2.2):
                    lowest_pm25 = avg_pm25
                    cleanest_dist = total_d
                    best_via = way_name
                    best_via_info = way

            data = {
                "origin": orig,
                "destination": dest,
                "best_via": best_via,
                "direct_dist": direct_dist,
                "direct_pm25": direct_pm25,
                "cleanest_dist": cleanest_dist,
                "cleanest_pm25": lowest_pm25,
                "origin_info": orig_info.to_dict(),
                "dest_info": dest_info.to_dict(),
                "best_via_info": (
                    best_via_info.to_dict()
                    if best_via_info is not None
                    else None
                ),
            }
            st.session_state["comparison_data"] = data
            st.rerun()

if data is not None:
    st.markdown("---")
    st.subheader(f"📍 Route: {data['origin']} ➔ {data['destination']}")

    # 1. Metric Display Cards
    c1, c2, c3 = st.columns(3)
    c1.metric(
        label="🛣️ Shortest Direct Route",
        value=f"{data['direct_pm25']:.1f} µg/m³ PM2.5",
        delta=f"{data['direct_dist']:.2f} km",
        delta_color="off",
    )

    pm_saved = data["direct_pm25"] - data["cleanest_pm25"]
    pct_cleaner = (
        (pm_saved / data["direct_pm25"] * 100) if data["direct_pm25"] > 0 else 0
    )

    c2.metric(
        label="🌿 Cleanest Air Route",
        value=f"{data['cleanest_pm25']:.1f} µg/m³ PM2.5",
        delta=f"-{pm_saved:.1f} µg/m³ pollution" if pm_saved > 0 else "Optimal",
        delta_color="normal",
    )

    c3.metric(
        label="🛡️ Air Quality Gain",
        value=f"{pct_cleaner:.1f}% Cleaner",
        delta=f"{data['cleanest_dist']:.2f} km total",
    )

    st.markdown("---")

    # 2. Interactive Map with Real Street/Road Network
    st.subheader("🗺️ Real Street Network Map Navigation")
    st.caption(
        "🔴 **Red Route:** Shortest Direct Road Path | 🟢 **Green Route:** Cleanest"
        " Waypoint Road Path"
    )

    orig_lat = data["origin_info"]["lat"]
    orig_lon = data["origin_info"]["lon"]
    dest_lat = data["dest_info"]["lat"]
    dest_lon = data["dest_info"]["lon"]

    center_lat = (orig_lat + dest_lat) / 2
    center_lon = (orig_lon + dest_lon) / 2

    m = folium.Map(
        location=[center_lat, center_lon],
        zoom_start=12,
        tiles="OpenStreetMap",
    )

    # Start & Destination Markers
    folium.Marker(
        [orig_lat, orig_lon],
        popup=f"<b>Start:</b> {data['origin']}<br>PM2.5: {data['origin_info']['pm25']:.1f}",
        tooltip=f"Start: {data['origin']}",
        icon=folium.Icon(color="red", icon="play"),
    ).add_to(m)

    folium.Marker(
        [dest_lat, dest_lon],
        popup=f"<b>Destination:</b> {data['destination']}<br>PM2.5: {data['dest_info']['pm25']:.1f}",
        tooltip=f"Destination: {data['destination']}",
        icon=folium.Icon(color="blue", icon="stop"),
    ).add_to(m)

    # Fetch Real Road Polyline for Direct Route (Red)
    direct_waypoints = [(orig_lat, orig_lon), (dest_lat, dest_lon)]
    direct_road_coords = get_road_path(direct_waypoints)

    folium.PolyLine(
        direct_road_coords,
        color="#e74c3c",
        weight=5,
        opacity=0.7,
        tooltip="Shortest Direct Road Path",
    ).add_to(m)

    # Fetch Real Road Polyline for Cleanest Waypoint Route (Green)
    if data["best_via_info"] is not None:
        via_lat = data["best_via_info"]["lat"]
        via_lon = data["best_via_info"]["lon"]
        via_name = data["best_via"]

        folium.Marker(
            [via_lat, via_lon],
            popup=f"<b>Clean Waypoint:</b> {via_name}<br>PM2.5: {data['best_via_info']['pm25']:.1f}",
            tooltip=f"Waypoint: {via_name}",
            icon=folium.Icon(color="green", icon="leaf"),
        ).add_to(m)

        clean_waypoints = [
            (orig_lat, orig_lon),
            (via_lat, via_lon),
            (dest_lat, dest_lon),
        ]
    else:
        clean_waypoints = [(orig_lat, orig_lon), (dest_lat, dest_lon)]

    clean_road_coords = get_road_path(clean_waypoints)

    folium.PolyLine(
        clean_road_coords,
        color="#2ecc71",
        weight=6,
        opacity=0.9,
        tooltip="Cleanest Air Quality Road Path",
    ).add_to(m)

    # Fit bounds nicely
    m.fit_bounds([[orig_lat, orig_lon], [dest_lat, dest_lon]])

    # Render natively in Streamlit
    st_folium(
        m,
        width="100%",
        height=500,
        returned_objects=[],
        key="road_comparison_map",
    )

    # 3. Bar Charts
    st.markdown("---")
    st.subheader("📈 Statistical Comparison")

    chart_df = pd.DataFrame(
        [
            {
                "Route": "Shortest Direct Route",
                "PM2.5 Pollution (µg/m³)": round(data["direct_pm25"], 1),
                "Distance (km)": round(data["direct_dist"], 2),
            },
            {
                "Route": "Cleanest Air Route",
                "PM2.5 Pollution (µg/m³)": round(data["cleanest_pm25"], 1),
                "Distance (km)": round(data["cleanest_dist"], 2),
            },
        ]
    )

    bc1, bc2 = st.columns(2)

    with bc1:
        fig_pm = px.bar(
            chart_df,
            x="Route",
            y="PM2.5 Pollution (µg/m³)",
            color="Route",
            color_discrete_map={
                "Shortest Direct Route": "#e74c3c",
                "Cleanest Air Route": "#2ecc71",
            },
            title="Pollution Exposure Level (Lower is Better)",
            text_auto=True,
        )
        fig_pm.update_layout(showlegend=False, height=340)
        st.plotly_chart(fig_pm, use_container_width=True)

    with bc2:
        fig_dist = px.bar(
            chart_df,
            x="Route",
            y="Distance (km)",
            color="Route",
            color_discrete_map={
                "Shortest Direct Route": "#95a5a6",
                "Cleanest Air Route": "#3498db",
            },
            title="Total Distance Required",
            text_auto=True,
        )
        fig_dist.update_layout(showlegend=False, height=340)
        st.plotly_chart(fig_dist, use_container_width=True)