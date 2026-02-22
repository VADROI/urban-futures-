import geopandas as gpd
import folium
from shapely.geometry import Point
from IPython.display import display

# Load shapefile
shp_path = r"E:\NYU Main\2nd Semester\Urban futures\geo_export_4ba0558a-65f5-4bbb-bf9f-75348553fb90.shp"
gdf = gpd.read_file(shp_path)

print(gdf.head())
print(gdf.crs)

# ----------------------------------------------------
# 1️⃣ Project to NYC local CRS for geometry calculations
# NAD83 / New York Long Island (feet)
gdf_proj = gdf.to_crs(epsg=2263)

# Compute centroid safely
center_x = gdf_proj.geometry.centroid.x.mean()
center_y = gdf_proj.geometry.centroid.y.mean()

# Convert centroid back to lat/lon
center_point = gpd.GeoSeries(
    [Point(center_x, center_y)],
    crs="EPSG:2263"
).to_crs(epsg=4326)

lat = center_point.y.iloc[0]
lon = center_point.x.iloc[0]

# ----------------------------------------------------
# 2️⃣ Reproject data for web map
gdf_web = gdf.to_crs(epsg=4326)

# ----------------------------------------------------
# 3️⃣ Create Folium map
m = folium.Map(
    location=[lat, lon],
    zoom_start=12,
    tiles="cartodbpositron"
)

folium.GeoJson(
    gdf_web,
    name="Truck Routes"
).add_to(m)

display(m)
m.save("truck_routes_map.html")
print("Map saved as truck_routes_map.html")

