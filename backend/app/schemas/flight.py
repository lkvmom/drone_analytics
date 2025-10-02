# app/schemas/flight.py
from datetime import datetime
from pydantic import BaseModel
from typing import Optional

# Базовая схема
class FlightBase(BaseModel):
    sid: str
    dep_datetime: datetime
    arr_datetime: datetime
    duration_minutes: float
    dep_lat: float
    dep_lon: float
    arr_lat: float
    arr_lon: float
    region_id: Optional[int] = None
    reg: Optional[str] = None
    type: str

# Схема для создания (если понадобится)
class FlightCreate(FlightBase):
    pass

# Схема для ответа API
class FlightResponse(FlightBase):
    id: int

    class Config:
        from_attributes = True # Для совместимости с ORM
