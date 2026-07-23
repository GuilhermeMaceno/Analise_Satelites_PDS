import folium
import json
from folium import FeatureGroup, JsCode, LayerControl
from folium.plugins import MarkerCluster, Search, Draw
from shapely.geometry import shape
try:
    from .funcoes import shapely_to_folium, dict_to_html_table
except ImportError:
    from funcoes import shapely_to_folium, dict_to_html_table

with open("App/modelo/terrenos.json", "r", encoding="utf-8") as f:
    base_dados = json.load(f)

for feature in base_dados:
    if feature.get("geometry"):
        feature["geometry"] = shape(feature["geometry"])

filtro_area_faixas = {
    'Abaixo de 1.000m²': [0, 999],
    '1.000 a 5.000m²':   [1000, 5000],
    '5.000 a 10.000m²':  [5000, 10000],
    '10.000 a 15.000m²': [10000, 15000],
    '15.000m²>':         [15000, 1000000000]
}

m = folium.Map(
    location=(-23.558924130530528, -46.64535346434014),
    zoom_start=11,
    tiles="https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}",
    attr="Esri"
)

grupos = {
    nome: {
        "feature_group": FeatureGroup(name=nome),
        "cluster": MarkerCluster(),
        "range": rng
    }
    for nome, rng in filtro_area_faixas.items()
}

grupo_sem_area = FeatureGroup(name="Sem área")
cluster_sem_area = MarkerCluster()
cluster_sem_area.add_to(grupo_sem_area)

for grupo in grupos.values():
    grupo["cluster"].add_to(grupo["feature_group"])
    grupo["feature_group"].add_to(m)

grupo_sem_area.add_to(m)


def get_grupo_por_area(area):
    for nome, grupo in grupos.items():
        if grupo["range"][0] <= area <= grupo["range"][1]:
            return grupo
    return None

#Features group para barra de search no mapa
search_layer = FeatureGroup(name="Pesquisar por nome", control=False)
search_layer.add_to(m)

for terreno in base_dados:
    if not terreno["geometry"]:
        continue

    coords = shapely_to_folium(terreno["geometry"])
    if not coords:
        continue

    geom_type = terreno["geometry"].geom_type
    html = dict_to_html_table(terreno)
    popup = folium.Popup(html, max_width=700)

    try:
        area_raw = terreno.get('Area_Total')
        grupo = get_grupo_por_area(float(area_raw)) if area_raw is not None else None
    except (ValueError, TypeError):
        grupo = None

    destino = grupo["cluster"] if grupo else cluster_sem_area

    titulo_busca = terreno.get("Corretor") or terreno["name"]

    if geom_type == "Point":
        marker = folium.Marker(
            location=coords[0],
            tooltip=terreno["name"],
            popup=popup,
            title=titulo_busca,
        )
        ghost_point = folium.CircleMarker(
            location=coords[0],
            radius=0,
            opacity=0,
            fill_opacity=0,
            popup=folium.Popup(html, max_width=700),
        )
        ghost_point.options["title"] = titulo_busca
        ghost_point.add_to(search_layer)

    elif geom_type in ("Polygon", "MultiPolygon"):
        marker = folium.Polygon(
            locations=coords,
            tooltip=terreno["name"],
            color="#4e8d91",
            fill=True,
            fill_color="#4e8d91",
            fill_opacity=0.3,
            opacity=1.0,
            popup=popup,
            title=titulo_busca,
        )
        ghost_poly = folium.Polygon(
            locations=coords,
            opacity=0,
            fill_opacity=0,
            popup=folium.Popup(html, max_width=700),
        )
        ghost_poly.options["title"] = titulo_busca
        ghost_poly.add_to(search_layer)
    elif geom_type == "LineString":
        marker = folium.PolyLine(
            locations=coords,
            tooltip=terreno["name"],
            color="#4e8d91",
            popup=popup,
            title=titulo_busca,
        )

    marker.add_to(destino)


Search(
    layer=search_layer,
    geom_type="Point",
    placeholder=f"Pesquisar por terreno",
    collapsed=True
    ).add_to(m)

LayerControl(collapsed=True).add_to(m)
m.get_root().header.add_child(folium.Element('<script src="/templates/map.js"></script>'))
Draw(export=False,
     on={
        "add": JsCode(
            """
        function(event) {
           capturarUltimoDesenho(this.toGeoJSON());
        }
        """
        )
     }
     ).add_to(m)
m.get_root().width = "100%"
m.get_root().height = "100%"
mapa = m.get_root()._repr_html_()


