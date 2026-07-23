import pandas as pd
from funcoes import safe_str, shapely_to_folium, get_features
from fastkml import kml
from shapely.geometry import box, shape
import zipfile
import json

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
    if chave in [k.lower().strip() for k in dados_dict.keys()]:
        linha = dados_dict[chave]
        terreno['Corretor'] = linha.get('Corretor \n[Nome]')
        terreno['UF'] = linha.get('Estado')
        terreno['Area_Total'] = linha.get('Área \n[m²]')
        terreno['Poligono'] = linha.get('Polígono')
        terreno['url'] = f'http://127.0.0.1:8000/terrenos/{chave}'

terrenos_df = pd.DataFrame(all_features)
terrenos_df.to_excel("terrenos.xlsx", index=False)
terrenos_df_json = terrenos_df.copy()
terrenos_df_json["geometry"] = terrenos_df_json["geometry"].apply(
    lambda g: g.__geo_interface__ if g is not None else None
)

for feature in terrenos_df_json:
    if feature.get("geometry"):
        feature["geometry"] = shape(feature["geometry"])

terrenos_df_json.to_json("modelo/terrenos.json", orient="records", force_ascii=True, indent=4)

with open("App/modelo/terrenos.json", "r", encoding="utf-8") as f:
    base_dados = json.load(f)


# ===================== MÉTRICAS =====================
areas = [float(f.get("Area_Total")) for f in base_dados
         if f.get("Area_Total") is not None and not pd.isna(f.get("Area_Total"))]
ufs = set(safe_str(f.get("UF")) for f in base_dados if f.get("UF") and not pd.isna(f.get("UF")))
corretores = set(safe_str(f.get("Corretor")) for f in base_dados if f.get("Corretor") and not pd.isna(f.get("Corretor")))

print(f"Total de terrenos: {len(base_dados)}")
print(f"Área média: {sum(areas)/len(areas):,.0f} m²" if areas else "Área média: N/A")
print(f"UFs: {len(ufs)}")
print(f"Corretores: {len(corretores)}")

