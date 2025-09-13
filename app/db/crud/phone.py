from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List

from app.db.models.phone import Phone
from app.db.schemas.phone import PhoneCreate, PhoneUpdate


class CRUDPhone:
    async def get(self, db: AsyncSession, id: int) -> Phone | None:
        result = await db.execute(select(Phone).where(Phone.id == id))
        return result.scalar_one_or_none()
    
    async def get_by_number(self, db: AsyncSession, number: str) -> Phone | None:
        result = await db.execute(select(Phone).where(Phone.number == number))
        return result.scalar_one_or_none()
    
    async def get_multi(self, db: AsyncSession, skip: int = 0, limit: int = 100) -> List[Phone]:
        result = await db.execute(select(Phone).offset(skip).limit(limit))
        return result.scalars().all()
    
    async def create(self, db: AsyncSession, obj_in: PhoneCreate) -> Phone:
        db_obj = Phone(**obj_in.model_dump())
        db.add(db_obj)
        await db.commit()
        await db.refresh(db_obj)
        return db_obj
    
    async def update(self, db: AsyncSession, db_obj: Phone, obj_in: PhoneUpdate) -> Phone:
        obj_data = obj_in.model_dump(exclude_unset=True)
        for field, value in obj_data.items():
            setattr(db_obj, field, value)
        await db.commit()
        await db.refresh(db_obj)
        return db_obj
    
    async def delete(self, db: AsyncSession, id: int) -> Phone | None:
        db_obj = await self.get(db, id)
        if db_obj:
            await db.delete(db_obj)
            await db.commit()
        return db_obj


crud_phone = CRUDPhone()