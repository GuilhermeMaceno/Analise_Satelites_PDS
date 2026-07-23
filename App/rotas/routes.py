import json
from fastapi import APIRouter, HTTPException
from fastapi.responses import HTMLResponse
import jinja2
from ..map_terrenos import get_map_terreno
from ..funcoes import find_terreno

router = APIRouter(
    prefix = "/terrenos"
)

with open("App/modelo/terrenos.json", "r", encoding="utf-8") as f:
    base_dados = json.load(f)

@router.get("/")
async def get_terrenos():
    return {"message": "Lista de terrenos"}

@router.post("/desenho")
async def post_desenho(geojson: dict):
    print("Polígono desenhado recebido:", geojson)
    return {"status": "recebido", "geometry": geojson}

@router.get("/{nome}", response_class=HTMLResponse)
async def get_terreno(nome: str):
    terreno = find_terreno(base_dados, nome)
    if terreno is None:
        raise HTTPException(status_code=404, detail="Terreno não encontrado")

    mapa = get_map_terreno(nome)
    mapa_terreno = mapa.get_root()._repr_html_() if mapa else ""
    return jinja2.Template(open("App/templates/terrenos.html", "r", encoding="utf-8").read())\
        .render(
            Terrenos = nome,
            ABL = terreno.get("Area_Total"),
            Corretor = terreno.get("Corretor"),
            UF = terreno.get("UF"),
            url = f'http://127.0.0.1:8000/terrenos/info/{nome}',
            mapa_terreno = mapa_terreno,
            )

@router.get("/info/{nome}", response_class=HTMLResponse)
async def get_terreno_info(nome: str):
    terreno = find_terreno(base_dados, nome)
    if terreno is None:
        raise HTTPException(status_code=404, detail="Terreno não encontrado")
    return jinja2.Template(open("App/templates/form.html", "r", encoding="utf-8").read())\
        .render(
            Terrenos = nome,
            ABL = terreno.get("Area_Total"),
            Corretor = terreno.get("Corretor"),
            UF = terreno.get("UF")      
        )