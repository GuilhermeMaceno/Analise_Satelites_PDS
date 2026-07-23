import fastapi
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from .rotas.routes import router
import jinja2
from .map import mapa, base_dados