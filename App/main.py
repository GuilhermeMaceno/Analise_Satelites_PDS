import fastapi
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from .rotas.routes import router
import jinja2
from .map import mapa, base_dados

app = fastapi.FastAPI(
    title = 'Dash_PDS',
    description = 'Interface de visualização de terrenos PDS',
    version = '1.0.0'
)

app.mount("/templates", StaticFiles(directory="App/templates", html = True), name="static")
app.include_router(router)

@app.get("/terrenos", response_class=HTMLResponse)
async def terrenos(terreno: str):
    for terrenos in base_dados:
        if terrenos['name'] == terreno:
            return jinja2.Template(open(f"App/templates/terrenos.html").read()).render(Terrenos = terreno, abl = terrenos.get("Area_Total"), corretor = terrenos.get("corretor"), uf = terrenos.get("UF"))
    return {"error": "Terreno não encontrado"}

@app.get("/template", response_class=HTMLResponse)
async def template():
    return jinja2.Template(open("App/templates/entry.html", "r", encoding="utf-8").read()).render(mapa=mapa)

@app.get("/")
async def root():
    return {'status': 'ok'}

@app.get("/frontend", response_class = HTMLResponse)
async def frontend():
    return '''
        <html>
            <head>
                <title>Dash_PDS</title>
            </head>
            <body> 
                <h1>Dash_PDS</h1>
                <p>Interface de visualização de terrenos PDS</p>
            </body>
        </html>
    '''