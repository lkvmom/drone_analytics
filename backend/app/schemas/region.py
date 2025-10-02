# app/schemas/region.py
from pydantic import BaseModel
from typing import Optional

class RegionBase(BaseModel):
    name: str
    iso_code: Optional[str] = None
    area_km2: Optional[float] = None

class RegionCreate(RegionBase):
    pass

class RegionResponse(RegionBase):
    id: int

    class Config:
        from_attributes = True
