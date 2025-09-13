from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List

from app.db.database import get_db
from app.core.security import validate_api_key
from app.db.crud.building import crud_building
from app.db.schemas.building import Building, BuildingCreate, BuildingUpdate

router = APIRouter(prefix="/buildings", tags=["Buildings"])


@router.get(
    "/",
    response_model=List[Building],
    summary="Get all buildings",
    description="Retrieve a list of all buildings",
)
async def get_buildings(
    skip: int = 0,
    limit: int = 100,
    db: AsyncSession = Depends(get_db),
    api_key: str = Depends(validate_api_key),
):
    buildings = await crud_building.get_multi(db, skip=skip, limit=limit)
    return buildings


@router.get(
    "/{building_id}",
    response_model=Building,
    summary="Get building by ID",
    description="Retrieve detailed information about a specific building",
)
async def get_building(
    building_id: int,
    db: AsyncSession = Depends(get_db),
    api_key: str = Depends(validate_api_key),
):
    building = await crud_building.get(db, id=building_id)
    if building is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Building not found"
        )
    return building


@router.post(
    "/",
    response_model=Building,
    summary="Create new building",
    description="Create a new building with address and coordinates",
)
async def create_building(
    building: BuildingCreate,
    db: AsyncSession = Depends(get_db),
    api_key: str = Depends(validate_api_key),
):
    return await crud_building.create(db=db, obj_in=building)


@router.put(
    "/{building_id}",
    response_model=Building,
    summary="Update building",
    description="Update an existing building",
)
async def update_building(
    building_id: int,
    building: BuildingUpdate,
    db: AsyncSession = Depends(get_db),
    api_key: str = Depends(validate_api_key),
):
    db_building = await crud_building.get(db, id=building_id)
    if not db_building:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Building not found"
        )
    return await crud_building.update(db=db, db_obj=db_building, obj_in=building)


@router.delete(
    "/{building_id}",
    response_model=Building,
    summary="Delete building",
    description="Delete a building",
)
async def delete_building(
    building_id: int,
    db: AsyncSession = Depends(get_db),
    api_key: str = Depends(validate_api_key),
):
    building = await crud_building.delete(db, id=building_id)
    if not building:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Building not found"
        )
    return building
