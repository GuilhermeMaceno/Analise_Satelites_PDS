import fastapi
from fastapi.responses import HTMLResponse
from .rotas.routes import router

app = fastapi.FastAPI(
    title = 'Dash_PDS',
    description = 'Interface de visualização de terrenos PDS',
    version = '1.0.0'
)

app.include_router(router)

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