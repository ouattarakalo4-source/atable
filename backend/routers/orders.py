from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
import json
from database import get_db, redis_client
from models.table import Table
from models.menu_item import MenuItem
from models.order import Order, OrderStatus  # ← Vérifiez que OrderStatus est là
from schemas.order import CreateOrderSchema
router = APIRouter(prefix='/api/v1', tags=['Orders'])


@router.post('/orders', status_code=status.HTTP_201_CREATED)
async def create_order(order_data: CreateOrderSchema,
                       db: AsyncSession = Depends(get_db)):
    # 1. Vérifier que la table existe
    table_result = await db.execute(
        select(Table).where(
            Table.uuid_qr == order_data.table_uuid,
            Table.is_active == True
        )
    )
    table = table_result.scalar_one_or_none()
    if not table:
        raise HTTPException(
            status_code=404,
            detail='Table introuvable ou inactive'
        )

    # 2. Charger les plats commandés
    menu_ids = [str(item.menu_item_id) for item in order_data.items]
    menu_result = await db.execute(
        select(MenuItem).where(
            MenuItem.id.in_(menu_ids),
            MenuItem.is_available == True
        )
    )
    menu_items_db = {str(m.id): m for m in menu_result.scalars().all()}

    # Vérifier que tous les plats existent
    for item in order_data.items:
        if str(item.menu_item_id) not in menu_items_db:
            raise HTTPException(
                status_code=400,
                detail=f'Plat {item.menu_item_id} introuvable'
            )

    # 3. Construire la commande
    total = 0
    order_items = []
    for item in order_data.items:
        menu_item = menu_items_db[str(item.menu_item_id)]
        item_price = float(menu_item.price) * item.quantity
        total += item_price
        order_items.append({
            'menu_item_id': str(item.menu_item_id),
            'name': menu_item.name,
            'price': str(menu_item.price),
            'quantity': item.quantity,
            'preferences': item.preferences,
            'station': menu_item.station.value,
        })

    # 4. Sauvegarder dans PostgreSQL
    new_order = Order(
        table_id=table.id,
        total_amount=total,
        items=order_items,
    )
    db.add(new_order)
    await db.flush()

    # 5. Publier sur Redis pour la cuisine
    kitchen_event = {
        'type': 'new_order',
        'order_id': str(new_order.id),
        'table_number': table.number,
        'items': order_items,
    }
    await redis_client.publish('orders:new', json.dumps(kitchen_event))

    return {
        'order_id': str(new_order.id),
        'status': new_order.status.value,
        'total': str(total),
        'message': 'Commande transmise. Merci !'
    }


@router.patch('/orders/{order_id}/status')
async def update_order_status(
        order_id: str,
        new_status: OrderStatus,
        db: AsyncSession = Depends(get_db)
):
    """
    Changer le statut d'une commande.
    Utilisé par la cuisine/bar pour mettre à jour l'avancement.
    """
    # 1. Récupérer la commande
    result = await db.execute(
        select(Order).where(Order.id == order_id)
    )
    order = result.scalar_one_or_none()

    if not order:
        raise HTTPException(status_code=404, detail='Commande introuvable')

    # 2. Mettre à jour le statut
    old_status = order.status
    order.status = new_status
    await db.commit()

    # 3. Publier l'événement sur Redis
    update_event = {
        'type': 'status_update',
        'order_id': str(order.id),
        'table_id': str(order.table_id),
        'old_status': old_status.value,
        'new_status': new_status.value,
    }
    await redis_client.publish('orders:updates', json.dumps(update_event))

    # 4. Notifier directement la table via WebSocket
    from routers.websocket import manager
    table = await db.execute(select(Table).where(Table.id == order.table_id))
    table_obj = table.scalar_one()

    await manager.send_to_table(table_obj.uuid_qr, {
        'type': 'order_status_changed',
        'order_id': str(order.id),
        'status': new_status.value,
    })

    return {
        'order_id': str(order.id),
        'old_status': old_status.value,
        'new_status': new_status.value,
        'message': 'Statut mis à jour'
    }


@router.patch('/orders/{order_id}/status')
async def update_order_status(
        order_id: str,
        new_status: OrderStatus,
        db: AsyncSession = Depends(get_db)
):
    """
    Changer le statut d'une commande.
    Utilisé par la cuisine/bar pour mettre à jour l'avancement.
    """
    # 1. Récupérer la commande
    result = await db.execute(
        select(Order).where(Order.id == order_id)
    )
    order = result.scalar_one_or_none()

    if not order:
        raise HTTPException(status_code=404, detail='Commande introuvable')

    # 2. Mettre à jour le statut
    old_status = order.status
    order.status = new_status
    await db.commit()

    # 3. Publier l'événement sur Redis
    update_event = {
        'type': 'status_update',
        'order_id': str(order.id),
        'table_id': str(order.table_id),
        'old_status': old_status.value,
        'new_status': new_status.value,
    }
    await redis_client.publish('orders:updates', json.dumps(update_event))

    # 4. Notifier directement la table via WebSocket
    from routers.websocket import manager
    table_result = await db.execute(select(Table).where(Table.id == order.table_id))
    table_obj = table_result.scalar_one()

    await manager.send_to_table(table_obj.uuid_qr, {
        'type': 'order_status_changed',
        'order_id': str(order.id),
        'status': new_status.value,
    })

    return {
        'order_id': str(order.id),
        'old_status': old_status.value,
        'new_status': new_status.value,
        'message': 'Statut mis à jour'
    }