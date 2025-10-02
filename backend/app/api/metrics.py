# app/api/metrics.py
from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.services import metrics
from typing import List, Optional

router = APIRouter(prefix="/metrics", tags=["metrics"])

@router.get("/basic")
def read_basic_metrics(
    region_id: List[int] = Query(None, description="ID региона для фильтрации"),
    date_from: Optional[str] = Query(None, description="Начальная дата в формате YYYY-MM-DDTHH:MM:SS"),
    date_to: Optional[str] = Query(None, description="Конечная дата в формате YYYY-MM-DDTHH:MM:SS"),
    db: Session = Depends(get_db)
):
    """
    Получить базовые метрики (количество полетов, средняя/макс/мин длительность).
    """
    try:
        return metrics.get_basic_metrics(db, region_id=region_id, date_from=date_from, date_to=date_to)
    except Exception as e:
        print(f"Ошибка при получении базовых метрик: {e}")
        raise HTTPException(status_code=500, detail=f"Ошибка при получении базовых метрик: {str(e)}")

@router.get("/flights_per_region")
def read_flights_per_region(
    date_from: Optional[str] = Query(None, description="..."),
    date_to: Optional[str] = Query(None, description="..."),
    region_id: List[int] = Query(None, description="Список ID регионов для фильтрации"),
    db: Session = Depends(get_db)
):
    try:
        return metrics.get_flights_per_region(db, date_from=date_from, date_to=date_to, region_id=region_id)
    except Exception as e:
        print(f"Ошибка при получении количества полетов по регионам: {e}")
        raise HTTPException(status_code=500, detail=f"Ошибка при получении количества полетов по регионам: {str(e)}")


@router.get("/flight_density")
def read_flight_density(
    date_from: Optional[str] = Query(None, description="Начальная дата в формате YYYY-MM-DDTHH:MM:SS"),
    date_to: Optional[str] = Query(None, description="Конечная дата в формате YYYY-MM-DDTHH:MM:SS"),
    db: Session = Depends(get_db)
):
    """
    Получить плотность полетов (полетов на 1000 км²) по регионам.
    """
    try:
        return metrics.get_flight_density(db, date_from=date_from, date_to=date_to)
    except Exception as e:
        print(f"Ошибка при получении плотности полетов: {e}")
        raise HTTPException(status_code=500, detail=f"Ошибка при получении плотности полетов: {str(e)}")

@router.get("/flights_over_time")
def read_flights_over_time(
    date_from: Optional[str] = Query(None, description="Начальная дата в формате YYYY-MM-DDTHH:MM:SS"),
    date_to: Optional[str] = Query(None, description="Конечная дата в формате YYYY-MM-DDTHH:MM:SS"),
    group_by: str = Query("day", regex="^(day|month)$", description="Группировка по дням или месяцам"),
    db: Session = Depends(get_db)
):
    """
    Получить динамику полетов во времени (по дням или месяцам).
    """
    try:
        return metrics.get_flights_over_time(db, date_from=date_from, date_to=date_to, group_by=group_by)
    except Exception as e:
        print(f"Ошибка при получении динамики полетов: {e}")
        raise HTTPException(status_code=500, detail=f"Ошибка при получении динамики полетов: {str(e)}")

# Добавьте другие эндпоинты для метрик по мере необходимости
