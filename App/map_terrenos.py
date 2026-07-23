import folium
import json
from shapely.geometry import shape
try:
    from .funcoes import shapely_to_folium, dict_to_html_table, find_terreno
except ImportError:
    from funcoes import shapely_to_folium, dict_to_html_table, find_terreno

with open("App/modelo/terrenos.json", "r", encoding="utf-8") as f:
    base_dados = json.load(f)

for feature in base_dados:
    if feature.get("geometry"):
        feature["geometry"] = shape(feature["geometry"])


def get_map_terreno(nome_terreno):
    terreno = find_terreno(base_dados, nome_terreno)
    if terreno is None or not terreno.get("geometry"):
        return None

    coords = shapely_to_folium(terreno["geometry"])
    if not coords:
        return None

    map_terrenos = folium.Map(
        tiles="https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}",
        attr="Esri"
    )

    minx, miny, maxx, maxy = terreno["geometry"].bounds
    map_terrenos.fit_bounds([[miny, minx], [maxy, maxx]])

    geom_type = terreno["geometry"].geom_type
    popup = folium.Popup(dict_to_html_table(terreno), max_width=700)

    if geom_type == "Point":
        folium.Marker(
            location=coords[0],
            tooltip=terreno["name"],
            popup=popup,
        ).add_to(map_terrenos)

    elif geom_type in ("Polygon", "MultiPolygon"):
        folium.Polygon(
            locations=coords,
            tooltip=terreno["name"],
            color="#4e8d91",
            fill=True,
            fill_color="#4e8d91",
            fill_opacity=0.3,
            opacity=1.0,
            popup=popup,
        ).add_to(map_terrenos)

    elif geom_type == "LineString":
        folium.PolyLine(
            locations=coords,
            tooltip=terreno["name"],
            color="#4e8d91",
            popup=popup,
        ).add_to(map_terrenos)

    map_terrenos.get_root().width = "100%"
    map_terrenos.get_root().height = "100%"
    return map_terrenos
