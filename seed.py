import asyncio
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from sqlalchemy import text
from models.models import Building, Activity, Organization, Phone

DATABASE_URL = "postgresql+asyncpg://user:password@db:5432/directory_db"

engine = create_async_engine(DATABASE_URL)
AsyncSessionLocal = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

async def seed_data():
    async with AsyncSessionLocal() as db:
        try:
            await db.execute(text("TRUNCATE organization_activity, phones, organizations, activities, buildings RESTART IDENTITY CASCADE"))
            await db.commit()

            b1 = Building(address="г. Москва, ул. Арбат, 1", latitude=55.7522, longitude=37.6156)
            db.add(b1)
            await db.flush()

            food = Activity(name="Еда")
            db.add(food)
            await db.flush()

            meat = Activity(name="Мясная продукция", parent_id=food.id)
            milk = Activity(name="Молочная продукция", parent_id=food.id)
            db.add_all([meat, milk])
            await db.flush()

            org = Organization(name="Мясной Король", building_id=b1.id)
            org.activities.append(meat)
            db.add(org)
            await db.flush()

            db.add(Phone(number="8-800-555-35-35", organization_id=org.id))
            await db.commit()
            print("--- SUCCESS ---")
        except Exception as e:
            await db.rollback()
            print(f"--- ERROR: {e} ---")

if __name__ == "__main__":
    asyncio.run(seed_data())