from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, func
from sqlalchemy.orm import selectinload
from typing import List
import math

from app.db.models.organization import Organization
from app.db.models.building import Building
from app.db.models.activity import Activity
from app.db.models.phone import Phone
from app.db.schemas.organization import OrganizationCreate, OrganizationUpdate
from app.db.crud.phone import crud_phone


class CRUDOrganization:
    async def get(self, db: AsyncSession, id: int) -> Organization | None:
        result = await db.execute(
            select(Organization)
            .options(
                selectinload(Organization.building),
                selectinload(Organization.phones),
                selectinload(Organization.activities)
            )
            .where(Organization.id == id)
        )
        return result.scalar_one_or_none()
    
    async def get_multi(self, db: AsyncSession, skip: int = 0, limit: int = 100) -> List[Organization]:
        result = await db.execute(
            select(Organization)
            .options(
                selectinload(Organization.building),
                selectinload(Organization.phones),
                selectinload(Organization.activities)
            )
            .offset(skip)
            .limit(limit)
        )
        return result.scalars().all()
    
    async def get_by_building(self, db: AsyncSession, building_id: int) -> List[Organization]:
        result = await db.execute(
            select(Organization)
            .options(
                selectinload(Organization.building),
                selectinload(Organization.phones),
                selectinload(Organization.activities)
            )
            .where(Organization.building_id == building_id)
        )
        return result.scalars().all()
    
    async def get_by_activity(self, db: AsyncSession, activity_id: int) -> List[Organization]:
        """Get all organizations with a specific activity or its sub-activities"""
        # Get the activity and all its children recursively
        activity_ids = await self._get_activity_tree_ids(db, activity_id)
        
        result = await db.execute(
            select(Organization)
            .options(
                selectinload(Organization.building),
                selectinload(Organization.phones),
                selectinload(Organization.activities)
            )
            .join(Organization.activities)
            .where(Activity.id.in_(activity_ids))
            .distinct()
        )
        return result.scalars().all()
    
    async def _get_activity_tree_ids(self, db: AsyncSession, activity_id: int) -> List[int]:
        """Recursively get all activity IDs in the tree starting from given activity"""
        ids = [activity_id]
        result = await db.execute(select(Activity).where(Activity.parent_id == activity_id))
        children = result.scalars().all()
        for child in children:
            child_ids = await self._get_activity_tree_ids(db, child.id)
            ids.extend(child_ids)
        return ids
    
    async def search_by_name(self, db: AsyncSession, name: str) -> List[Organization]:
        result = await db.execute(
            select(Organization)
            .options(
                selectinload(Organization.building),
                selectinload(Organization.phones),
                selectinload(Organization.activities)
            )
            .where(Organization.name.ilike(f"%{name}%"))
        )
        return result.scalars().all()
    
    async def search_by_radius(self, db: AsyncSession, latitude: float, longitude: float, radius_km: float) -> List[Organization]:
        """Search organizations within a radius from a point"""
        # Calculate approximate degrees for the radius
        lat_degree = radius_km / 111.0  # Approximate km per degree latitude
        lon_degree = radius_km / (111.0 * math.cos(math.radians(latitude)))
        
        result = await db.execute(
            select(Organization)
            .options(
                selectinload(Organization.building),
                selectinload(Organization.phones),
                selectinload(Organization.activities)
            )
            .join(Building)
            .where(
                and_(
                    Building.latitude >= latitude - lat_degree,
                    Building.latitude <= latitude + lat_degree,
                    Building.longitude >= longitude - lon_degree,
                    Building.longitude <= longitude + lon_degree
                )
            )
        )
        return result.scalars().all()
    
    async def search_by_rectangle(self, db: AsyncSession, lat_min: float, lat_max: float, 
                                lon_min: float, lon_max: float) -> List[Organization]:
        """Search organizations within a rectangular area"""
        result = await db.execute(
            select(Organization)
            .options(
                selectinload(Organization.building),
                selectinload(Organization.phones),
                selectinload(Organization.activities)
            )
            .join(Building)
            .where(
                and_(
                    Building.latitude >= lat_min,
                    Building.latitude <= lat_max,
                    Building.longitude >= lon_min,
                    Building.longitude <= lon_max
                )
            )
        )
        return result.scalars().all()
    
    async def create(self, db: AsyncSession, obj_in: OrganizationCreate) -> Organization:
        # Create organization
        db_obj = Organization(
            name=obj_in.name,
            building_id=obj_in.building_id
        )
        
        # Handle phone numbers
        phones = []
        for phone_number in obj_in.phone_numbers:
            # Check if phone already exists
            phone = await crud_phone.get_by_number(db, phone_number)
            if not phone:
                from app.db.schemas.phone import PhoneCreate
                phone = await crud_phone.create(db, PhoneCreate(number=phone_number))
            phones.append(phone)
        
        db_obj.phones = phones
        
        # Handle activities
        if obj_in.activity_ids:
            result = await db.execute(select(Activity).where(Activity.id.in_(obj_in.activity_ids)))
            activities = result.scalars().all()
            db_obj.activities = activities
        
        db.add(db_obj)
        await db.commit()
        await db.refresh(db_obj)
        return db_obj
    
    async def update(self, db: AsyncSession, db_obj: Organization, obj_in: OrganizationUpdate) -> Organization:
        obj_data = obj_in.model_dump(exclude_unset=True)
        
        # Handle phone numbers if provided
        if "phone_numbers" in obj_data:
            phone_numbers = obj_data.pop("phone_numbers")
            phones = []
            for phone_number in phone_numbers:
                phone = await crud_phone.get_by_number(db, phone_number)
                if not phone:
                    from app.db.schemas.phone import PhoneCreate
                    phone = await crud_phone.create(db, PhoneCreate(number=phone_number))
                phones.append(phone)
            db_obj.phones = phones
        
        # Handle activities if provided
        if "activity_ids" in obj_data:
            activity_ids = obj_data.pop("activity_ids")
            result = await db.execute(select(Activity).where(Activity.id.in_(activity_ids)))
            activities = result.scalars().all()
            db_obj.activities = activities
        
        # Update other fields
        for field, value in obj_data.items():
            setattr(db_obj, field, value)
        
        await db.commit()
        await db.refresh(db_obj)
        return db_obj
    
    async def delete(self, db: AsyncSession, id: int) -> Organization | None:
        db_obj = await self.get(db, id)
        if db_obj:
            await db.delete(db_obj)
            await db.commit()
        return db_obj


crud_organization = CRUDOrganization()