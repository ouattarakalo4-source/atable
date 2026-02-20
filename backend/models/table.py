from sqlalchemy import Column, Integer, String, Boolean, DateTime
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import uuid
from database import Base


class Table(Base):
    __tablename__ = 'tables'

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    number = Column(Integer, unique=True, nullable=False)
    uuid_qr = Column(String(36), unique=True, nullable=False,
                     default=lambda: str(uuid.uuid4()))
    capacity = Column(Integer, default=4)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    orders = relationship('Order', back_populates='table', lazy='selectin')

    def __repr__(self):
        return f'<Table #{self.number}>'
