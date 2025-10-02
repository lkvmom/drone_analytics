# app/api/regions.py
from fastapi import APIRouter, Depends, HTTPException
from typing import List
# Импортируем напрямую из файлов схем
from app.schemas.region import RegionBase, RegionCreate, RegionResponse
from app.schemas.flight import FlightResponse # Для эндпоинта /regions/{id}/flights
from app.models.region import Region
from app.models.flight import Flight
from app.database import get_db

router = APIRouter(prefix="/regions", tags=["regions"])

@router.get("/", response_model=List[RegionResponse])
def read_regions(skip: int = 0, limit: int = 100, db = Depends(get_db)):
    regions = db.query(Region).offset(skip).limit(limit).all()
    return regions

@router.get("/{region_id}", response_model=RegionResponse)
def read_region(region_id: int, db = Depends(get_db)):
    db_region = db.query(Region).filter(Region.id == region_id).first()
    if db_region is None:
        raise HTTPException(status_code=404, detail="Region not found")
    return db_region

@router.get("/{region_id}/flights", response_model=List[FlightResponse])
def read_flights_for_region(region_id: int, skip: int = 0, limit: int = 100, db = Depends(get_db)):
    db_region = db.query(Region).filter(Region.id == region_id).first()
    if db_region is None:
        raise HTTPException(status_code=404, detail="Region not found")

    flights = db.query(Flight).filter(Flight.region_id == region_id).offset(skip).limit(limit).all()
    return flights