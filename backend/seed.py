import asyncio
from sqlalchemy.ext.asyncio import AsyncSession
from database import AsyncSessionLocal
from models.table import Table
from models.menu_item import MenuItem, CategoryEnum, StationEnum
from models.order import Order

async def seed():
    async with AsyncSessionLocal() as session:
        # Créer 5 tables
        tables = [
            Table(number=1, capacity=2),
            Table(number=2, capacity=4),
            Table(number=3, capacity=4),
            Table(number=4, capacity=6),
            Table(number=5, capacity=8),
        ]
        session.add_all(tables)

        # Créer des plats du menu
        items = [
            # Entrées
            MenuItem(
                name='Salade César',
                description='Salade romaine, poulet grillé, parmesan, croûtons',
                price='9.50',
                category=CategoryEnum.starter,
                station=StationEnum.kitchen,
                allergens=['gluten', 'lactose'],
                preparation_time=10
            ),
            MenuItem(
                name='Soupe du jour',
                description='Demandez au serveur',
                price='7.00',
                category=CategoryEnum.starter,
                station=StationEnum.kitchen,
                allergens=[],
                preparation_time=5
            ),

            # Plats principaux
            MenuItem(
                name='Entrecôte frites',
                description='Entrecôte 300g, frites maison, salade',
                price='24.00',
                category=CategoryEnum.main,
                station=StationEnum.kitchen,
                allergens=[],
                preparation_time=20
            ),
            MenuItem(
                name='Pavé de saumon',
                description='Saumon grillé, légumes de saison, riz',
                price='22.00',
                category=CategoryEnum.main,
                station=StationEnum.kitchen,
                allergens=['poisson'],
                preparation_time=18
            ),
            MenuItem(
                name='Burger maison',
                description='Steak 180g, cheddar, bacon, frites',
                price='18.50',
                category=CategoryEnum.main,
                station=StationEnum.kitchen,
                allergens=['gluten', 'lactose'],
                preparation_time=15
            ),

            # Desserts
            MenuItem(
                name='Crème brûlée',
                description='Crème vanille caramélisée',
                price='7.00',
                category=CategoryEnum.dessert,
                station=StationEnum.kitchen,
                allergens=['lactose', 'oeufs'],
                preparation_time=5
            ),
            MenuItem(
                name='Mousse au chocolat',
                description='Mousse maison au chocolat noir 70%',
                price='6.50',
                category=CategoryEnum.dessert,
                station=StationEnum.kitchen,
                allergens=['lactose', 'oeufs'],
                preparation_time=5
            ),

            # Boissons
            MenuItem(
                name='Coca-Cola',
                description='33cl',
                price='3.50',
                category=CategoryEnum.drink,
                station=StationEnum.bar,
                allergens=[],
                preparation_time=2
            ),
            MenuItem(
                name='Eau minérale',
                description='50cl',
                price='2.50',
                category=CategoryEnum.drink,
                station=StationEnum.bar,
                allergens=[],
                preparation_time=1
            ),
            MenuItem(
                name='Café espresso',
                description='Pur arabica',
                price='2.00',
                category=CategoryEnum.drink,
                station=StationEnum.bar,
                allergens=[],
                preparation_time=3
            ),
        ]
        session.add_all(items)
        await session.commit()

        print('✅ Données de test créées !')
        print(f'   {len(tables)} tables créées')
        print(f'   {len(items)} plats ajoutés au menu')
        print('\nUUID des tables (pour les tests) :')
        for t in tables:
            print(f'   Table #{t.number} → UUID: {t.uuid_qr}')


if __name__ == '__main__':
    asyncio.run(seed())
