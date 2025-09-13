from pydantic import BaseModel, Field, ConfigDict
from typing import List
from .building import Building
from .activity import Activity
from .phone import Phone


class OrganizationBase(BaseModel):
    name: str = Field(..., description="Organization name")
    building_id: int = Field(..., description="Building ID where organization is located")


class OrganizationCreate(OrganizationBase):
    phone_numbers: List[str] = Field(default=[], description="List of phone numbers")
    activity_ids: List[int] = Field(default=[], description="List of activity IDs")


class OrganizationUpdate(OrganizationBase):
    name: str | None = None
    building_id: int | None = None
    phone_numbers: List[str] | None = None
    activity_ids: List[int] | None = None


class Organization(OrganizationBase):
    model_config = ConfigDict(from_attributes=True)
    
    id: int
    building: Building
    phones: List[Phone] = []
    activities: List[Activity] = []