from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from typing import List

from app.db.models.activity import Activity
from app.db.schemas.activity import ActivityCreate, ActivityUpdate


class CRUDActivity:
    async def get(self, db: AsyncSession, id: int) -> Activity | None:
        result = await db.execute(
            select(Activity)
            .options(selectinload(Activity.children))
            .where(Activity.id == id)
        )
        return result.scalar_one_or_none()
    
    async def get_multi(self, db: AsyncSession, skip: int = 0, limit: int = 100) -> List[Activity]:
        result = await db.execute(
            select(Activity)
            .options(selectinload(Activity.children))
            .offset(skip)
            .limit(limit)
        )
        return result.scalars().all()
    
    async def get_tree(self, db: AsyncSession) -> List[Activity]:
        """Get all activities as a tree structure"""
        result = await db.execute(
            select(Activity)
            .options(selectinload(Activity.children))
            .where(Activity.parent_id == None)
        )
        return result.scalars().all()
    
    async def create(self, db: AsyncSession, obj_in: ActivityCreate) -> Activity:
        # Validate level constraint
        if obj_in.parent_id:
            parent = await self.get(db, obj_in.parent_id)
            if parent and parent.level >= 3:
                raise ValueError("Maximum nesting level is 3")
            obj_in.level = parent.level + 1 if parent else 1
        
        db_obj = Activity(**obj_in.model_dump())
        db.add(db_obj)
        await db.commit()
        await db.refresh(db_obj)
        return db_obj
    
    async def update(self, db: AsyncSession, db_obj: Activity, obj_in: ActivityUpdate) -> Activity:
        obj_data = obj_in.model_dump(exclude_unset=True)
        for field, value in obj_data.items():
            setattr(db_obj, field, value)
        await db.commit()
        await db.refresh(db_obj)
        return db_obj
    
    async def delete(self, db: AsyncSession, id: int) -> Activity | None:
        db_obj = await self.get(db, id)
        if db_obj:
            await db.delete(db_obj)
            await db.commit()
        return db_obj


crud_activity = CRUDActivity()