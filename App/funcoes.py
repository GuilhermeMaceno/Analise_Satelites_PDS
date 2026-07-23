import math
from shapely.geometry import box
from fastkml.overlays import GroundOverlay

def safe_str(val, default=""):
    if val is None or (isinstance(val, float) and math.isnan(val)):
        return default
    return str(int(val)) if isinstance(val, float) else str(val)


def shapely_to_folium(geometry):
    if geometry is None:
        return []
    try:
        geom_type = geometry.geom_type
        if geom_type == "Point":
            return [[geometry.y, geometry.x]]
        elif geom_type == "Polygon":
            return [[lat, lon] for lon, lat, *_ in geometry.exterior.coords]
        elif geom_type == "LineString":
            return [[lat, lon] for lon, lat, *_ in geometry.coords]
        elif geom_type == "MultiPolygon":
            maior = max(geometry.geoms, key=lambda g: g.area)
            return [[lat, lon] for lon, lat, *_ in maior.exterior.coords]
        elif geom_type == "MultiLineString":
            maior = max(geometry.geoms, key=lambda g: g.length)
            return [[lat, lon] for lon, lat, *_ in maior.coords]
        elif geom_type == "MultiPoint":
            return [[p.y, p.x] for p in geometry.geoms]
    except Exception as e:
        print(f"Erro ao converter geometria {geom_type}: {e}")
    return []

def dict_to_html_table(d, exclude=("geometry",)):
    def linha(k, v):
        if k == "url" and v:
            return f'<tr><th>{k}</th><td><a href="{v}" target="_blank">Ver terreno</a></td></tr>'
        return f"<tr><th>{k}</th><td>{safe_str(v)}</td></tr>"

    linhas = "".join(linha(k, v) for k, v in d.items() if k not in exclude)
    return (
        '<table class="table table-striped table-hover table-condensed table-responsive">'
        f"<tbody>{linhas}</tbody></table>"
    )


def find_terreno(base_dados, nome):
    """Busca um terreno pelo nome. Quando há mais de um registro com o
    mesmo nome (ex: um Point e um Polygon do mesmo terreno no KML),
    prioriza o que tem geometria de área (Polygon/MultiPolygon)."""
    def geom_type(t):
        geom = t.get("geometry")
        if geom is None:
            return None
        return geom.get("type") if isinstance(geom, dict) else geom.geom_type

    nome_busca = nome.lower().strip()
    candidatos = [
        t for t in base_dados
        if (t.get("name") or "").lower().strip() == nome_busca
    ]
    if not candidatos:
        return None

    poligono = next(
        (t for t in candidatos if geom_type(t) in ("Polygon", "MultiPolygon")),
        None
    )
    return poligono or candidatos[0]


def get_features(element, folder_path=""):
    features = []
    for feature in element.features:
        if hasattr(feature, 'features'):
            path = f"{folder_path}/{feature.name}" if feature.name else folder_path
            features.extend(get_features(feature, path))
        else:
            entry = {
                "name": feature.name,
                "folder": folder_path,
                "type": type(feature).__name__,
                "geometry": None,
                "icon": None,
                "Corretor": None,
                "UF": None,
                "Area_Total": None
            }
            if isinstance(feature, GroundOverlay):
                lb = feature.lat_lon_box
                entry["geometry"] = box(lb.west, lb.south, lb.east, lb.north)
                entry["icon"] = feature.icon.href if feature.icon else None
            else:
                entry["geometry"] = feature.geometry
            features.append(entry)
    return features