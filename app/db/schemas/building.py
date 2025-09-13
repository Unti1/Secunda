from pydantic import BaseModel, Field, ConfigDict


class BuildingBase(BaseModel):
    address: str = Field(..., description="Building address")
    latitude: float = Field(..., ge=-90, le=90, description="Latitude coordinate")
    longitude: float = Field(..., ge=-180, le=180, description="Longitude coordinate")


class BuildingCreate(BuildingBase):
    pass


class BuildingUpdate(BuildingBase):
    address: str | None = None
    latitude: float | None = None
    longitude: float | None = None


class Building(BuildingBase):
    model_config = ConfigDict(from_attributes=True)
    
    id: int