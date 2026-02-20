from sqlalchemy import Column, String, Text, Numeric, Boolean, Integer, Enum
from sqlalchemy.dialects.postgresql import UUID, ARRAY
import uuid, enum
from database import Base


class CategoryEnum(str, enum.Enum):
    starter = 'starter'
    main = 'main'
    dessert = 'dessert'
    drink = 'drink'


class StationEnum(str, enum.Enum):
    kitchen = 'kitchen'
    bar = 'bar'
    both = 'both'


class MenuItem(Base):
    __tablename__ = 'menu_items'

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(100), nullable=False)
    description = Column(Text, nullable=True)
    price = Column(Numeric(10, 2), nullable=False)
    category = Column(Enum(CategoryEnum), nullable=False)
    station = Column(Enum(StationEnum), nullable=False)
    is_available = Column(Boolean, default=True)
    allergens = Column(ARRAY(String), default=[])
    preparation_time = Column(Integer, default=15)

    def __repr__(self):
        return f'<MenuItem {self.name}>'
