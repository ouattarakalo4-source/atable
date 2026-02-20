from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from routers import menu, orders, websocket

app = FastAPI(
    title='À Table API',
    description='API pour la digitalisation de la prise de commande',
    version='1.0.0'
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=['http://localhost:3000', 'http://localhost:5173'],
    allow_credentials=True,
    allow_methods=['*'],
    allow_headers=['*'],
)

# Enregistrer les routers
app.include_router(menu.router)
app.include_router(orders.router)
app.include_router(websocket.router)

@app.get('/health')
async def health_check():
    return {'status': 'ok', 'service': 'À Table API'}

@app.get('/debug/routes')
async def list_routes():
    routes = []
    for route in app.routes:
        if hasattr(route, 'methods'):
            routes.append({
                'path': route.path,
                'methods': list(route.methods),
            })
    return routes