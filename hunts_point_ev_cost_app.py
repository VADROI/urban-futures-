# hunts_point_ev_cost_app.py
import streamlit as st
import pandas as pd
import geopandas as gpd
from shapely.geometry import Point

st.set_page_config(layout="wide")
st.title("🚛 Hunts Point EV Truck Charging Cost & Benefit Estimator")

# -------------------------------
st.header("1️⃣ Provider Perspective: Setup Cost & Incentives")

# Mock station cost assumptions (USD)
COST_PER_CHARGER = 25000    # cost per fast charger unit
INSTALLATION_COST = 10000   # per station installation
LAND_COST = 50000           # assuming a small leased lot in Hunts Point
MAINTENANCE_YEARLY = 5000   # yearly maintenance per station

# Incentives (mock, could be NYC / federal programs)
INCENTIVE_PERCENT = 0.3     # 30% of setup cost as incentive

# Sidebar inputs
st.sidebar.header("Provider Inputs")
num_chargers = st.sidebar.slider("Number of chargers at station", 1, 10, 4)
num_stations = st.sidebar.slider("Number of stations planned", 1, 3, 1)

# Calculate costs
base_cost = (COST_PER_CHARGER * num_chargers + INSTALLATION_COST + LAND_COST) * num_stations
incentive_amount = base_cost * INCENTIVE_PERCENT
net_cost = base_cost - incentive_amount

st.write(f"**Estimated total setup cost (without incentives):** ${base_cost:,.0f}")
st.write(f"**Potential incentive (30%):** ${incentive_amount:,.0f}")
st.write(f"**Net cost to provider after incentive:** ${net_cost:,.0f}")



# -------------------------------
st.header("2️⃣ Driver Perspective: Charging Cost & Benefits")

# Mock driver cost assumptions
CHARGER_RATE_KWH = 0.28          # USD per kWh (NYC average fast charger)
TRUCK_BATTERY_KWH = 200          # typical battery for electric delivery truck
EFFICIENCY_MILES_PER_KWH = 2     # miles per kWh for loaded trucks

# Sidebar inputs
st.sidebar.header("Driver Inputs")
num_trips_per_week = st.sidebar.slider("Number of truck trips per week", 1, 30, 10)
avg_miles_per_trip = st.sidebar.slider("Average miles per trip", 5, 50, 20)

# Compute weekly charging
weekly_kwh_needed = (num_trips_per_week * avg_miles_per_trip) / EFFICIENCY_MILES_PER_KWH
weekly_cost = weekly_kwh_needed * CHARGER_RATE_KWH
monthly_cost = weekly_cost * 4

st.write(f"**Estimated weekly charging cost:** ${weekly_cost:,.2f}")
st.write(f"**Estimated monthly charging cost:** ${monthly_cost:,.2f}")

# Compute benefits: e.g., compared to diesel (~$0.50 per mile)
DIESEL_COST_PER_MILE = 0.50
diesel_weekly = num_trips_per_week * avg_miles_per_trip * DIESEL_COST_PER_MILE
diesel_monthly = diesel_weekly * 4
monthly_savings = diesel_monthly - monthly_cost

st.write(f"**Estimated monthly savings vs diesel:** ${monthly_savings:,.2f}")

st.markdown("""
> 🚛 **Benefits to driver:**  
> - Reduced fuel costs  
> - Predictable energy expense  
> - Access to stations strategically located along truck routes in Hunts Point  
> - Supports sustainability goals and city regulations for low-emission zones
""")

# -------------------------------
st.header("3️⃣ Suggested Station Locations (Hunts Point)")

# Load truck route shapefile (your provided data)
shp_path = r"E:\NYU Main\2nd Semester\Urban futures\geo_export_4ba0558a-65f5-4bbb-bf9f-75348553fb90.shp"
gdf = gpd.read_file(shp_path)
gdf_truck = gdf[gdf["truckroute"] == "Y"]
gdf_web = gdf_truck.to_crs(epsg=4326)

# Clip to Hunts Point
# Move selection slightly south and tighten vertical range
min_lat, max_lat = 40.795, 40.815   # shifted south from 40.81–40.82
min_lon, max_lon = -73.91, -73.87

gdf_hunts = gdf_web.cx[min_lon:max_lon, min_lat:max_lat]
#make the 2 points in the north closer to the one point in south



# Suggest station points along truck routes (simplified)
# Pick roughly evenly spaced points along streets
num_suggested = num_stations
line_geoms = gdf_hunts.geometry.values
station_points = []
for i in range(num_suggested):
    line = line_geoms[i % len(line_geoms)]
    if line.geom_type == "LineString":
        point = line.interpolate(0.5, normalized=True)  # middle of line
        station_points.append(point)

stations_gdf = gpd.GeoDataFrame({
    "name": [f"Suggested Station {i+1}" for i in range(len(station_points))]
}, geometry=station_points, crs="EPSG:4326")
# Add lat/lon columns for Streamlit map
stations_gdf["lat"] = stations_gdf.geometry.y
stations_gdf["lon"] = stations_gdf.geometry.x

st.map(stations_gdf[["lat", "lon"]])

st.write("**Suggested EV station locations along truck routes in Hunts Point:**")
st.map(stations_gdf)