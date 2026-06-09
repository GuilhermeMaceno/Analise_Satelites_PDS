import pandas as pd
from shapely.geometry import box
from fastkml.overlays import GroundOverlay

def safe_str(val, default=""):
    if val is None or (isinstance(val, float) and pd.isna(val)):
        return default
    return str(val)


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
                "Área_Total": None,
            }
            if isinstance(feature, GroundOverlay):
                lb = feature.lat_lon_box
                entry["geometry"] = box(lb.west, lb.south, lb.east, lb.north)
                entry["icon"] = feature.icon.href if feature.icon else None
            else:
                entry["geometry"] = feature.geometry
            features.append(entry)
    return features