from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List

from app.db.database import get_db
from app.core.security import validate_api_key
from app.db.crud.activity import crud_activity
from app.db.schemas.activity import Activity, ActivityCreate, ActivityUpdate

router = APIRouter(prefix="/activities", tags=["Activities"])


@router.get(
    "/", 
    response_model=List[Activity],
    summary="Get all activities",
    description="Retrieve a list of all activities with their hierarchical structure"
)
async def get_activities(
    skip: int = 0,
    limit: int = 100,
    db: AsyncSession = Depends(get_db),
    api_key: str = Depends(validate_api_key)
):
    activities = await crud_activity.get_multi(db, skip=skip, limit=limit)
    return activities


@router.get(
    "/tree", 
    response_model=List[Activity],
    summary="Get activity tree",
    description="Retrieve activities organized in a tree structure"
)
async def get_activity_tree(
    db: AsyncSession = Depends(get_db),
    api_key: str = Depends(validate_api_key)
):
    activities = await crud_activity.get_tree(db)
    return activities


@router.get(
    "/{activity_id}", 
    response_model=Activity,
    summary="Get activity by ID",
    description="Retrieve detailed information about a specific activity"
)
async def get_activity(
    activity_id: int,
    db: AsyncSession = Depends(get_db),
    api_key: str = Depends(validate_api_key)
):
    activity = await crud_activity.get(db, id=activity_id)
    if activity is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Activity not found"
        )
    return activity


@router.post(
    "/", 
    response_model=Activity,
    summary="Create new activity",
    description="Create a new activity (maximum 3 levels of nesting)"
)
async def create_activity(
    activity: ActivityCreate,
    db: AsyncSession = Depends(get_db),
    api_key: str = Depends(validate_api_key)
):
    try:
        return await crud_activity.create(db=db, obj_in=activity)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.put(
    "/{activity_id}",
    response_model=Activity,
    summary="Update activity",
    description="Update an existing activity",
)
async def update_activity(
    activity_id: int,
    activity: ActivityUpdate,
    db: AsyncSession = Depends(get_db),
    api_key: str = Depends(validate_api_key),
):
    db_activity = await crud_activity.get(db, id=activity_id)
    if not db_activity:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Activity not found"
        )
    return await crud_activity.update(db=db, db_obj=db_activity, obj_in=activity)


@router.delete(
    "/{activity_id}",
    response_model=Activity,
    summary="Delete activity",
    description="Delete an activity",
)
async def delete_activity(
    activity_id: int,
    db: AsyncSession = Depends(get_db),
    api_key: str = Depends(validate_api_key),
):
    activity = await crud_activity.delete(db, id=activity_id)
    if not activity:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Activity not found"
        )
    return activity