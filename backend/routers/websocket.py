from fastapi import APIRouter, WebSocket, WebSocketDisconnect
import asyncio
import json
from database import redis_client

router = APIRouter(tags=['WebSocket'])


# ═══════════════════════════════════════════════════════════════
# GESTIONNAIRE DE CONNEXIONS
# ═══════════════════════════════════════════════════════════════

class ConnectionManager:
    def __init__(self):
        # Connexions des tables clients : {uuid_table: [liste de websockets]}
        self.table_connections: dict[str, list[WebSocket]] = {}
        # Connexions des écrans cuisine
        self.kitchen_connections: list[WebSocket] = []

    # ─── Gestion des tables clients ───────────────────────────
    async def connect_table(self, websocket: WebSocket, table_uuid: str):
        await websocket.accept()
        if table_uuid not in self.table_connections:
            self.table_connections[table_uuid] = []
        self.table_connections[table_uuid].append(websocket)
        print(f'✅ Table {table_uuid[:8]}... connectée')

    async def disconnect_table(self, websocket: WebSocket, table_uuid: str):
        if table_uuid in self.table_connections:
            self.table_connections[table_uuid].remove(websocket)
            if not self.table_connections[table_uuid]:
                del self.table_connections[table_uuid]
        print(f'❌ Table {table_uuid[:8]}... déconnectée')

    async def send_to_table(self, table_uuid: str, message: dict):
        """Envoyer un message à tous les clients d'une table"""
        for ws in self.table_connections.get(table_uuid, []):
            try:
                await ws.send_json(message)
            except:
                pass  # Connexion morte, sera nettoyée automatiquement

    # ─── Gestion de la cuisine ────────────────────────────────
    async def connect_kitchen(self, websocket: WebSocket):
        await websocket.accept()
        self.kitchen_connections.append(websocket)
        print(f'✅ Cuisine connectée (total: {len(self.kitchen_connections)})')

    async def disconnect_kitchen(self, websocket: WebSocket):
        self.kitchen_connections.remove(websocket)
        print(f'❌ Cuisine déconnectée (restant: {len(self.kitchen_connections)})')

    async def broadcast_kitchen(self, message: dict):
        """Envoyer un message à tous les écrans cuisine"""
        for ws in self.kitchen_connections:
            try:
                await ws.send_json(message)
            except:
                pass


# Instance unique du gestionnaire
manager = ConnectionManager()


# ═══════════════════════════════════════════════════════════════
# WEBSOCKET CLIENT (TABLE)
# ═══════════════════════════════════════════════════════════════

@router.websocket('/ws/table/{table_uuid}')
async def table_websocket(websocket: WebSocket, table_uuid: str):
    await manager.connect_table(websocket, table_uuid)

    try:
        # Boucle d'écoute : recevoir les messages du client
        while True:
            data = await websocket.receive_text()
            # Pour l'instant, on ne traite pas les messages entrants
            # C'est juste pour garder la connexion ouverte
    except WebSocketDisconnect:
        await manager.disconnect_table(websocket, table_uuid)


# ═══════════════════════════════════════════════════════════════
# WEBSOCKET CUISINE
# ═══════════════════════════════════════════════════════════════

@router.websocket('/ws/kitchen')
async def kitchen_websocket(websocket: WebSocket):
    await manager.connect_kitchen(websocket)

    # S'abonner aux événements Redis
    pubsub = redis_client.pubsub()
    await pubsub.subscribe('orders:new', 'orders:updates')

    try:
        # Boucle : écouter Redis ET les messages du client
        listen_task = asyncio.create_task(listen_redis(pubsub, websocket))
        ping_task = asyncio.create_task(keep_alive(websocket))

        # Attendre que l'une des tâches se termine
        await asyncio.gather(listen_task, ping_task)

    except WebSocketDisconnect:
        await manager.disconnect_kitchen(websocket)
        await pubsub.unsubscribe()
        await pubsub.close()


# ─── Fonction auxiliaire : écouter Redis ──────────────────────
async def listen_redis(pubsub, websocket: WebSocket):
    """Écouter les messages Redis et les transmettre au WebSocket"""
    async for message in pubsub.listen():
        if message['type'] == 'message':
            data = json.loads(message['data'])
            await websocket.send_json(data)


# ─── Fonction auxiliaire : garder la connexion vivante ────────
async def keep_alive(websocket: WebSocket):
    """Envoyer un ping toutes les 30 secondes"""
    while True:
        try:
            await asyncio.sleep(30)
            await websocket.send_json({'type': 'ping'})
        except:
            break
