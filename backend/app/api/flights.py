# app/api/flights.py
from fastapi import APIRouter, Depends, HTTPException
# from sqlalchemy.orm import Session - уже импортирован в database
from typing import List
# Импортируем напрямую из файлов схем
from app.schemas.flight import FlightBase, FlightCreate, FlightResponse
from app.schemas.region import RegionResponse # Если нужно в каких-то эндпоинтах
from app.models.flight import Flight # Импортируем модель
from app.database import get_db # Импортируем зависимость

router = APIRouter(prefix="/flights", tags=["flights"])

@router.get("/", response_model=List[FlightResponse])
def read_flights(
    skip: int = 0,
    limit: int = 100,
    region_id: int = None,
    db = Depends(get_db) # Указываем тип Session, если нужно
):
    query = db.query(Flight)
    if region_id:
        query = query.filter(Flight.region_id == region_id)
    flights = query.offset(skip).limit(limit).all()
    return flights

@router.get("/{flight_id}", response_model=FlightResponse)
def read_flight(flight_id: int, db = Depends(get_db)):
    db_flight = db.query(Flight).filter(Flight.id == flight_id).first()
    if db_flight is None:
        raise HTTPException(status_code=404, detail="Flight not found")
    return db_flight