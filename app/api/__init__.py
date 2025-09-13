from fastapi import APIRouter
from app.api.v1.organizations import router as organizations_router
from app.api.v1.buildings import router as buildings_router
from app.api.v1.activities import router as activities_router

v1_router = APIRouter(prefix="/api/v1")

v1_router.include_router(organizations_router)
v1_router.include_router(buildings_router)
v1_router.include_router(activities_router)
