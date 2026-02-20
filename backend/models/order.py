from sqlalchemy import Column, Numeric, DateTime, Enum, ForeignKey
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import uuid, enum
from database import Base


class OrderStatus(str, enum.Enum):
    pending = 'pending'
    preparing = 'preparing'
    ready = 'ready'
    served = 'served'
    paid = 'paid'


class Order(Base):
    __tablename__ = 'orders'

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    table_id = Column(UUID(as_uuid=True), ForeignKey('tables.id'), nullable=False)
    status = Column(Enum(OrderStatus), default=OrderStatus.pending, nullable=False)
    total_amount = Column(Numeric(10, 2), nullable=False, default=0)
    items = Column(JSONB, nullable=False, default=[])
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    table = relationship('Table', back_populates='orders')

    def __repr__(self):
        return f'<Order {self.id}>'
