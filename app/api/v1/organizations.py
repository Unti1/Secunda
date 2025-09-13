from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List

from app.db.database import get_db
from app.core.security import validate_api_key
from app.db.crud.organization import crud_organization
from app.db.schemas.organization import (
    Organization,
    OrganizationCreate,
    OrganizationUpdate,
)
from app.db.schemas.search import SearchByRadius, SearchByRectangle

router = APIRouter(prefix="/organizations", tags=["Organizations"])


@router.get(
    "/",
    response_model=List[Organization],
    summary="Get all organizations",
    description="Retrieve a list of all organizations with their buildings, phones, and activities",
)
async def get_organizations(
    skip: int = 0,
    limit: int = 100,
    db: AsyncSession = Depends(get_db),
    api_key: str = Depends(validate_api_key),
):
    organizations = await crud_organization.get_multi(db, skip=skip, limit=limit)
    return organizations


@router.get(
    "/{organization_id}",
    response_model=Organization,
    summary="Get organization by ID",
    description="Retrieve detailed information about a specific organization",
)
async def get_organization(
    organization_id: int,
    db: AsyncSession = Depends(get_db),
    api_key: str = Depends(validate_api_key),
):
    organization = await crud_organization.get(db, id=organization_id)
    if organization is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Organization not found"
        )
    return organization


@router.get(
    "/building/{building_id}",
    response_model=List[Organization],
    summary="Get organizations by building",
    description="Retrieve all organizations located in a specific building",
)
async def get_organizations_by_building(
    building_id: int,
    db: AsyncSession = Depends(get_db),
    api_key: str = Depends(validate_api_key),
):
    organizations = await crud_organization.get_by_building(db, building_id=building_id)
    return organizations


@router.get(
    "/activity/{activity_id}",
    response_model=List[Organization],
    summary="Get organizations by activity",
    description="Retrieve all organizations that engage in a specific activity or its sub-activities",
)
async def get_organizations_by_activity(
    activity_id: int,
    db: AsyncSession = Depends(get_db),
    api_key: str = Depends(validate_api_key),
):
    organizations = await crud_organization.get_by_activity(db, activity_id=activity_id)
    return organizations


@router.post(
    "/search/name",
    response_model=List[Organization],
    summary="Search organizations by name",
    description="Search for organizations by name (case-insensitive partial match)",
)
async def search_organizations_by_name(
    name: str,
    db: AsyncSession = Depends(get_db),
    api_key: str = Depends(validate_api_key),
):
    organizations = await crud_organization.search_by_name(db, name=name)
    return organizations


@router.post(
    "/search/radius",
    response_model=List[Organization],
    summary="Search organizations by radius",
    description="Find organizations within a specified radius from a geographic point",
)
async def search_organizations_by_radius(
    search_params: SearchByRadius,
    db: AsyncSession = Depends(get_db),
    api_key: str = Depends(validate_api_key),
):
    organizations = await crud_organization.search_by_radius(
        db,
        latitude=search_params.latitude,
        longitude=search_params.longitude,
        radius_km=search_params.radius_km,
    )
    return organizations


@router.post(
    "/search/rectangle",
    response_model=List[Organization],
    summary="Search organizations by rectangular area",
    description="Find organizations within a specified rectangular geographic area",
)
async def search_organizations_by_rectangle(
    search_params: SearchByRectangle,
    db: AsyncSession = Depends(get_db),
    api_key: str = Depends(validate_api_key),
):
    organizations = await crud_organization.search_by_rectangle(
        db,
        lat_min=search_params.lat_min,
        lat_max=search_params.lat_max,
        lon_min=search_params.lon_min,
        lon_max=search_params.lon_max,
    )
    return organizations


@router.post(
    "/",
    response_model=Organization,
    summary="Create new organization",
    description="Create a new organization with phones and activities",
)
async def create_organization(
    organization: OrganizationCreate,
    db: AsyncSession = Depends(get_db),
    api_key: str = Depends(validate_api_key),
):
    return await crud_organization.create(db=db, obj_in=organization)


@router.put(
    "/{organization_id}",
    response_model=Organization,
    summary="Update organization",
    description="Update an existing organization",
)
async def update_organization(
    organization_id: int,
    organization: OrganizationUpdate,
    db: AsyncSession = Depends(get_db),
    api_key: str = Depends(validate_api_key),
):
    db_organization = await crud_organization.get(db, id=organization_id)
    if not db_organization:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Organization not found"
        )
    return await crud_organization.update(
        db=db, db_obj=db_organization, obj_in=organization
    )


@router.delete(
    "/{organization_id}",
    response_model=Organization,
    summary="Delete organization",
    description="Delete an organization",
)
async def delete_organization(
    organization_id: int,
    db: AsyncSession = Depends(get_db),
    api_key: str = Depends(validate_api_key),
):
    organization = await crud_organization.delete(db, id=organization_id)
    if not organization:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Organization not found"
        )
    return organization
