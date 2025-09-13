from pydantic import BaseModel, Field, ConfigDict


class PhoneBase(BaseModel):
    number: str = Field(..., description="Phone number")


class PhoneCreate(PhoneBase):
    pass


class PhoneUpdate(PhoneBase):
    number: str | None = None


class Phone(PhoneBase):
    model_config = ConfigDict(from_attributes=True)
    
    id: int