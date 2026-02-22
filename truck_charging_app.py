# hunts_point_charging_with_legend.py
import streamlit as st
import geopandas as gpd
import folium
from streamlit_folium import st_folium
from shapely.geometry import Point
import pandas as pd

st.set_page_config(layout="wide")
st.title("🚛 Hey driver! Welcome to Hunts Point Truck EV Charging Advisor")

# -------------------------------
# Load truck routes shapefile
shp_path = r"E:\NYU Main\2nd Semester\Urban futures\geo_export_4ba0558a-65f5-4bbb-bf9f-75348553fb90.shp"
gdf = gpd.read_file(shp_path)
gdf_truck = gdf[gdf["truckroute"] == "Y"]
gdf_web = gdf_truck.to_crs(epsg=4326)

# Clip to Hunts Point
min_lat, max_lat = 40.81, 40.83
min_lon, max_lon = -73.91, -73.87
gdf_hunts = gdf_web.cx[min_lon:max_lon, min_lat:max_lat]

# -------------------------------
# Sidebar: select preferred charging time
time_of_day = st.sidebar.selectbox(
    "Select preferred time to charge", 
    ["Morning (6-10am)", "Midday (10am-3pm)", "Evening (3-7pm)", "Night (7pm-6am)"]
)
st.sidebar.markdown(
    "💡 Stations change color based on availability:\n- Green = High\n- Orange = Medium\n- Red = Low"
)

# -------------------------------
# Dynamic mock charging stations with availability per time
stations = pd.DataFrame({
    "name": ["Station A", "Station B", "Station C", "Station D"],
    "lat": [40.815, 40.818, 40.812, 40.817],
    "lon": [-73.895, -73.885, -73.888, -73.892],
    "capacity": [4, 2, 3, 5],
    "morning": ["High", "Low", "Medium", "Low"],
    "midday": ["Medium", "High", "Medium", "Low"],
    "evening": ["Low", "Medium", "High", "Medium"],
    "night": ["Medium", "High", "Low", "High"]
})

# Map time_of_day selection to column
time_map = {
    "Morning (6-10am)": "morning",
    "Midday (10am-3pm)": "midday",
    "Evening (3-7pm)": "evening",
    "Night (7pm-6am)": "night"
}
availability_col = time_map[time_of_day]

# -------------------------------
# Map center: Hunts Point
center_lat = (min_lat + max_lat)/2
center_lon = (min_lon + max_lon)/2
m = folium.Map(location=[center_lat, center_lon], zoom_start=15, tiles="cartodbpositron")

# Add truck routes
folium.GeoJson(
    gdf_hunts,
    style_function=lambda x: {"color": "blue", "weight": 3},
    tooltip=folium.GeoJsonTooltip(fields=["street", "routetype"])
).add_to(m)

# Add dynamic stations
for idx, row in stations.iterrows():
    avail = row[availability_col]
    # Color by availability
    color = {"High": "green", "Medium": "orange", "Low": "red"}[avail]
    
    folium.CircleMarker(
        location=[row["lat"], row["lon"]],
        radius=8,
        color=color,
        fill=True,
        fill_color=color,
        fill_opacity=0.8,
        popup=f"{row['name']} | Capacity: {row['capacity']} | Availability: {avail}"
    ).add_to(m)

# -------------------------------
# Add a legend (custom HTML)
legend_html = '''
     <div style="position: fixed; 
                 bottom: 50px; left: 50px; width: 150px; height: 110px; 
                 background-color: white; z-index:9999; font-size:14px;
                 border:2px solid grey; padding: 10px;">
     <b>Availability Legend</b><br>
     &nbsp;<i class="fa fa-circle" style="color:green"></i>&nbsp; High<br>
     &nbsp;<i class="fa fa-circle" style="color:orange"></i>&nbsp; Medium<br>
     &nbsp;<i class="fa fa-circle" style="color:red"></i>&nbsp; Low
     </div>
     '''
m.get_root().html.add_child(folium.Element(legend_html))

# -------------------------------
# Display map in Streamlit
st_data = st_folium(m, width=1000, height=700)