from pydantic import BaseModel, Field


class SearchByRadius(BaseModel):
    latitude: float = Field(..., ge=-90, le=90, description="Center latitude")
    longitude: float = Field(..., ge=-180, le=180, description="Center longitude")
    radius_km: float = Field(..., gt=0, description="Search radius in kilometers")


class SearchByRectangle(BaseModel):
    lat_min: float = Field(..., ge=-90, le=90, description="Minimum latitude")
    lat_max: float = Field(..., ge=-90, le=90, description="Maximum latitude")
    lon_min: float = Field(..., ge=-180, le=180, description="Minimum longitude")
    lon_max: float = Field(..., ge=-180, le=180, description="Maximum longitude")


class OrganizationSearch(BaseModel):
    name: str | None = Field(None, description="Search by organization name")
    activity_name: str | None = Field(None, description="Search by activity name")
    building_id: int | None = Field(None, description="Filter by building ID")