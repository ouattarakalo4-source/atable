from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
import json
from database import get_db, redis_client
from models.menu_item import MenuItem

router = APIRouter(prefix='/api/v1', tags=['Menu'])

MENU_CACHE_KEY = 'menu:active'
MENU_CACHE_TTL = 300  # 5 minutes


@router.get('/menu')
async def get_menu(db: AsyncSession = Depends(get_db)):
    # Étape 1 : Chercher dans le cache Redis
    cached = await redis_client.get(MENU_CACHE_KEY)
    if cached:
        return json.loads(cached)

    # Étape 2 : Lire depuis PostgreSQL
    result = await db.execute(
        select(MenuItem)
        .where(MenuItem.is_available == True)
        .order_by(MenuItem.category, MenuItem.name)
    )
    items = result.scalars().all()

    # Étape 3 : Sérialiser
    menu_data = [
        {
            'id': str(item.id),
            'name': item.name,
            'description': item.description,
            'price': str(item.price),
            'category': item.category.value,
            'station': item.station.value,
            'allergens': item.allergens,
            'preparation_time': item.preparation_time,
        }
        for item in items
    ]

    # Étape 4 : Stocker dans Redis
    await redis_client.setex(MENU_CACHE_KEY, MENU_CACHE_TTL, json.dumps(menu_data))

    return menu_data

@router.get('/tables')
async def get_tables(db: AsyncSession = Depends(get_db)):
    """Endpoint temporaire pour voir toutes les tables"""
    from models.table import Table
    from sqlalchemy import select

    result = await db.execute(select(Table))
    tables = result.scalars().all()

    return [
        {
            'id': str(table.id),
            'number': table.number,
            'uuid_qr': table.uuid_qr,
            'capacity': table.capacity
        }
        for table in tables
    ]


#```

#** Sauvegardez, puis
#allez
#sur: **
#```
#http: // localhost: 8000 / api / v1 / tables