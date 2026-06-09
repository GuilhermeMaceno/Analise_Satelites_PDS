import pandas as pd
from funcoes import safe_str, shapely_to_folium, get_features
import folium
from fastkml import kml
from folium import FeatureGroup, LayerControl
from folium.plugins import MarkerCluster
from fastkml.overlays import GroundOverlay
from shapely.geometry import box
import zipfile

kml_path = r"C:\Users\Guilherme.Sales\Downloads\Cadastro de Terrenos_03.11.25.kmz"
excel_path = r"C:\Users\Guilherme.Sales\Downloads\Banco_Dados_PDS.xlsx"

if kml_path.endswith(".kmz"):
    with zipfile.ZipFile(kml_path, "r") as kmz:
        kml_content = kmz.read("doc.kml")
else:
    with open(kml_path, "rb") as f:
        kml_content = f.read()

k = kml.KML()
doc = k.from_string(kml_content)
all_features = get_features(doc)
print(f"Total de features do KML: {len(all_features)}")
dados = pd.read_excel(excel_path, sheet_name='Base de Dados (Dim)', header=1)
dados_dict = dados.set_index(
    dados['Nome do Projeto'].str.lower().str.strip()
).to_dict(orient='index')

for terreno in all_features:
    chave = terreno['name'].lower().strip() if terreno['name'] else ""
    if chave in dados_dict:
        linha = dados_dict[chave]
        terreno['Corretor'] = linha.get('Corretor \n[Nome]')
        terreno['UF'] = linha.get('Estado')
        terreno['Área_Total'] = linha.get('Área \n[m²]')

# ===================== MÉTRICAS =====================
areas = [float(f.get("Área_Total")) for f in all_features
         if f.get("Área_Total") is not None and not pd.isna(f.get("Área_Total"))]
ufs = set(safe_str(f.get("UF")) for f in all_features if f.get("UF") and not pd.isna(f.get("UF")))
corretores = set(safe_str(f.get("Corretor")) for f in all_features if f.get("Corretor") and not pd.isna(f.get("Corretor")))

print(f"Total de terrenos: {len(all_features)}")
print(f"Área média: {sum(areas)/len(areas):,.0f} m²" if areas else "Área média: N/A")
print(f"UFs: {len(ufs)}")
print(f"Corretores: {len(corretores)}")

print(f"Total de terrenos: {len(all_features)}")
print(f"Área média: {sum(areas)/len(areas):,.0f} m²" if areas else "Área média: N/A")
print(f"UFs: {len(ufs)}")
print(f"Corretores: {len(corretores)}")

# ===================== MAPA =====================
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

for g in grupos.values():
    g["cluster"].add_to(g["feature_group"])
    g["feature_group"].add_to(m)

grupo_sem_area.add_to(m)


def get_grupo_por_area(area):
    for nome, g in grupos.items():
        if g["range"][0] <= area <= g["range"][1]:
            return g
    return None


for f in all_features:
    if not f["geometry"]:
        continue

    coords = shapely_to_folium(f["geometry"])
    if not coords:
        continue

    geom_type = f["geometry"].geom_type
    df = pd.DataFrame([f]).drop(columns=["geometry"])
    html = df.to_html(classes="table table-striped table-hover table-condensed table-responsive")
    popup = folium.Popup(html, max_width=400)

    try:
        area_raw = f.get('Área_Total')
        grupo = get_grupo_por_area(float(area_raw)) if area_raw is not None and not pd.isna(area_raw) else None
    except (ValueError, TypeError):
        grupo = None

    destino = grupo["cluster"] if grupo else cluster_sem_area

    if geom_type == "Point":
        folium.Marker(
            location=coords[0],
            tooltip=f["name"],
            popup=popup
        ).add_to(destino)

    elif geom_type in ("Polygon", "MultiPolygon"):
        folium.Polygon(
            locations=coords,
            tooltip=f["name"],
            color="#4e8d91",
            fill=True,
            fill_color="#4e8d91",
            fill_opacity=0.3,
            opacity=1.0,
            popup=popup,
        ).add_to(destino)

    elif geom_type == "LineString":
        folium.PolyLine(
            locations=coords,
            tooltip=f["name"],
            color="#4e8d91",
            popup=popup
        ).add_to(destino)

LayerControl(collapsed=True).add_to(m)
m.save("index.html")