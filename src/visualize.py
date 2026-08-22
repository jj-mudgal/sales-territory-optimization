import folium
import pandas as pd


def create_territory_map(
    accounts: pd.DataFrame,
    output_file: str = "territory_map.html"
):
    """
    Create an interactive Folium map showing
    accounts grouped by territory.
    """

    required_columns = [
        "latitude",
        "longitude",
        "territory_id"
    ]

    missing_columns = [
        column
        for column in required_columns
        if column not in accounts.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Missing required columns: {missing_columns}"
        )

    valid_accounts = accounts.dropna(
        subset=["latitude", "longitude", "territory_id"]
    )

    # Center map around average account location
    center_lat = valid_accounts["latitude"].mean()
    center_lon = valid_accounts["longitude"].mean()

    territory_map = folium.Map(
        location=[center_lat, center_lon],
        zoom_start=5
    )

    colors = [
        "red",
        "blue",
        "green",
        "purple",
        "orange",
        "darkred",
        "lightred",
        "beige",
        "darkblue",
        "darkgreen",
        "cadetblue",
        "darkpurple",
        "pink",
        "lightblue",
        "lightgreen",
        "gray"
    ]

    for _, row in valid_accounts.iterrows():

        territory_id = int(row["territory_id"])

        color = colors[
            (territory_id - 1) % len(colors)
        ]

        popup_text = (
            f"<b>{row['account_name']}</b><br>"
            f"Industry: {row['industry']}<br>"
            f"City: {row['city']}<br>"
            f"Territory: {territory_id}"
        )

        folium.CircleMarker(
            location=[
                row["latitude"],
                row["longitude"]
            ],
            radius=5,
            color=color,
            fill=True,
            fill_color=color,
            fill_opacity=0.7,
            popup=folium.Popup(
                popup_text,
                max_width=300
            )
        ).add_to(territory_map)

    territory_map.save(output_file)

    return territory_map