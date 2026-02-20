from pydantic import BaseModel, validator
from typing import List, Optional
import uuid


class OrderItemSchema(BaseModel):
    menu_item_id: uuid.UUID
    quantity: int
    preferences: Optional[str] = None

    @validator('quantity')
    def quantity_must_be_positive(cls, v):
        if v <= 0:
            raise ValueError('La quantité doit être > 0')
        return v


class CreateOrderSchema(BaseModel):
    table_uuid: str
    items: List[OrderItemSchema]

    @validator('items')
    def items_not_empty(cls, v):
        if not v:
            raise ValueError('La commande doit contenir au moins 1 article')
        return v
