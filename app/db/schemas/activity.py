from pydantic import BaseModel, Field, ConfigDict
from typing import List


class ActivityBase(BaseModel):
    name: str = Field(..., description="Activity name")
    parent_id: int | None = Field(None, description="Parent activity ID")
    level: int = Field(1, ge=1, le=3, description="Activity level (1-3)")


class ActivityCreate(ActivityBase):
    pass


class ActivityUpdate(ActivityBase):
    name: str | None = None
    parent_id: int | None = None
    level: int | None = None


class Activity(ActivityBase):
    model_config = ConfigDict(from_attributes=True)
    
    id: int
    children: List["Activity"] = []


# Update forward references
Activity.model_rebuild()