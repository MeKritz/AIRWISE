import folium


def create_sample_map():
    # Bangalore coordinates
    m = folium.Map(
        location=[12.9716, 77.5946],
        zoom_start=12
    )

    # Source
    folium.Marker(
        [12.9716, 77.5946],
        popup="Source",
        tooltip="Source",
        icon=folium.Icon(color="green")
    ).add_to(m)

    # Destination
    folium.Marker(
        [12.9352, 77.6245],
        popup="Destination",
        tooltip="Destination",
        icon=folium.Icon(color="red")
    ).add_to(m)

    # Route 1 (Best)
    folium.PolyLine(
        [
            [12.9716,77.5946],
            [12.965,77.602],
            [12.955,77.612],
            [12.9352,77.6245]
        ],
        color="green",
        weight=6,
        tooltip="Route 1 (Lowest AQI)"
    ).add_to(m)

    # Route 2
    folium.PolyLine(
        [
            [12.9716,77.5946],
            [12.968,77.606],
            [12.950,77.618],
            [12.9352,77.6245]
        ],
        color="orange",
        weight=6,
        tooltip="Route 2"
    ).add_to(m)

    # Route 3
    folium.PolyLine(
        [
            [12.9716,77.5946],
            [12.975,77.610],
            [12.955,77.620],
            [12.9352,77.6245]
        ],
        color="red",
        weight=6,
        tooltip="Route 3"
    ).add_to(m)

    return m