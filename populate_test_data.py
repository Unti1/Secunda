#!/usr/bin/env python3
"""
Script to populate the database with test data
"""
import sys
import os
import asyncio

# Add the project root to the Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from sqlalchemy.ext.asyncio import AsyncSession
from app.db.database import AsyncSessionLocal, engine
from app.db.models import Building, Activity, Organization, Phone
from app.db.schemas.organization import OrganizationCreate
from app.db.crud.organization import crud_organization
from app.db.database import Base


async def create_test_data():
    # Create all tables
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    
    async with AsyncSessionLocal() as db:
        try:
            # Create buildings
            buildings_data = [
                {"address": "г. Москва, ул. Ленина 1, офис 3", "latitude": 55.7558, "longitude": 37.6173},
                {"address": "г. Москва, ул. Блюхера, 32/1", "latitude": 55.7308, "longitude": 37.6068},
                {"address": "г. Санкт-Петербург, Невский проспект, 28", "latitude": 59.9311, "longitude": 30.3609},
                {"address": "г. Новосибирск, ул. Красный проспект, 15", "latitude": 55.0084, "longitude": 82.9357},
                {"address": "г. Екатеринбург, ул. Малышева, 46", "latitude": 56.8431, "longitude": 60.6454},
            ]
            
            buildings = []
            for building_data in buildings_data:
                building = Building(**building_data)
                db.add(building)
                buildings.append(building)
            
            await db.flush()  # Get IDs
            
            # Create activity tree
            # Level 1 activities
            food_activity = Activity(name="Еда", level=1)
            cars_activity = Activity(name="Автомобили", level=1)
            services_activity = Activity(name="Услуги", level=1)
            
            db.add_all([food_activity, cars_activity, services_activity])
            await db.flush()
            
            # Level 2 activities
            meat_activity = Activity(name="Мясная продукция", parent_id=food_activity.id, level=2)
            dairy_activity = Activity(name="Молочная продукция", parent_id=food_activity.id, level=2)
            trucks_activity = Activity(name="Грузовые", parent_id=cars_activity.id, level=2)
            passenger_activity = Activity(name="Легковые", parent_id=cars_activity.id, level=2)
            consulting_activity = Activity(name="Консультации", parent_id=services_activity.id, level=2)
            
            db.add_all([meat_activity, dairy_activity, trucks_activity, passenger_activity, consulting_activity])
            await db.flush()
            
            # Level 3 activities
            parts_activity = Activity(name="Запчасти", parent_id=passenger_activity.id, level=3)
            accessories_activity = Activity(name="Аксессуары", parent_id=passenger_activity.id, level=3)
            
            db.add_all([parts_activity, accessories_activity])
            await db.flush()
            
            # Create phones
            phones_data = [
                "2-222-222", "3-333-333", "8-923-666-13-13", "8-495-123-45-67",
                "8-812-987-65-43", "8-383-555-77-99", "8-343-444-88-66"
            ]
            
            phones = []
            for phone_number in phones_data:
                phone = Phone(number=phone_number)
                db.add(phone)
                phones.append(phone)
            
            await db.flush()
            
            # Create organizations
            organizations_data = [
                {
                    "name": "ООО \"Рога и Копыта\"",
                    "building_id": buildings[0].id,
                    "phone_numbers": ["2-222-222", "3-333-333"],
                    "activity_ids": [meat_activity.id, dairy_activity.id]
                },
                {
                    "name": "ИП Молочников",
                    "building_id": buildings[1].id,
                    "phone_numbers": ["8-923-666-13-13"],
                    "activity_ids": [dairy_activity.id]
                },
                {
                    "name": "АвтоТрейд",
                    "building_id": buildings[2].id,
                    "phone_numbers": ["8-495-123-45-67"],
                    "activity_ids": [trucks_activity.id, parts_activity.id]
                },
                {
                    "name": "МегаМоторс",
                    "building_id": buildings[3].id,
                    "phone_numbers": ["8-812-987-65-43", "8-383-555-77-99"],
                    "activity_ids": [passenger_activity.id, accessories_activity.id]
                },
                {
                    "name": "КонсультПлюс",
                    "building_id": buildings[4].id,
                    "phone_numbers": ["8-343-444-88-66"],
                    "activity_ids": [consulting_activity.id]
                },
                {
                    "name": "Продукты24",
                    "building_id": buildings[0].id,
                    "phone_numbers": ["8-495-123-45-67"],
                    "activity_ids": [food_activity.id]  # Top-level activity
                }
            ]
            
            for org_data in organizations_data:
                org_create = OrganizationCreate(**org_data)
                await crud_organization.create(db=db, obj_in=org_create)
            
            await db.commit()
            print("✅ Test data created successfully!")
            
            # Print summary
            print(f"\nCreated:")
            print(f"- {len(buildings)} buildings")
            print(f"- {await db.scalar('SELECT COUNT(*) FROM activities')} activities")
            print(f"- {await db.scalar('SELECT COUNT(*) FROM phones')} phones")
            print(f"- {await db.scalar('SELECT COUNT(*) FROM organizations')} organizations")
            
        except Exception as e:
            print(f"❌ Error creating test data: {e}")
            await db.rollback()
            raise


if __name__ == "__main__":
    asyncio.run(create_test_data())