# app/services/metrics.py
from sqlalchemy.orm import Session
from sqlalchemy import func, and_, text, select
from app.models.flight import Flight
from app.models.region import Region
from typing import Dict, Any, List, Optional
from datetime import datetime
from geoalchemy2.functions import ST_Contains, ST_Point
from geoalchemy2.elements import WKBElement

def get_basic_metrics(db: Session, region_id: Optional[List[int]] = None, date_from: Optional[str] = None, date_to: Optional[str] = None) -> Dict[str, Any]:
    """
    Получить базовые метрики.
    """
    # 1. Парсим даты и создаем фильтры один раз
    filters = []
    start_date = None
    end_date = None

    if date_from:
        try:
            # Пробуем распарсить дату в формате ISO
            start_date = datetime.fromisoformat(date_from.replace('"', '')) # Убираем кавычки, если есть
            filters.append(Flight.dep_datetime >= start_date)
        except ValueError as e:
            print(f"Неверный формат date_from: {date_from}. Ошибка: {e}")
            start_date = None # На всякий случай

    if date_to:
        try:
            # Пробуем распарсить дату в формате ISO
            end_date = datetime.fromisoformat(date_to.replace('"', '')) # Убираем кавычки, если есть
            filters.append(Flight.dep_datetime <= end_date)
        except ValueError as e:
            print(f"Неверный формат date_to: {date_to}. Ошибка: {e}")
            end_date = None # На всякий случай

    if region_id:
        filters.append(Flight.region_id.in_(region_id))

    # 2. Формируем основной запрос с фильтрами
    query = db.query(Flight)

    if filters:
        query = query.filter(and_(*filters)) # Применяем все фильтры

    total_flights = query.count()

    # 3. Рассчитываем метрики
    if total_flights > 0:
        # Используем тот же запрос с фильтрами для агрегатов
        avg_duration = db.query(func.avg(Flight.duration_minutes)).filter(and_(*filters)).scalar()
        max_duration = db.query(func.max(Flight.duration_minutes)).filter(and_(*filters)).scalar()
        min_duration = db.query(func.min(Flight.duration_minutes)).filter(and_(*filters)).scalar()
    else:
        avg_duration = 0.0
        max_duration = 0.0
        min_duration = 0.0

    return {
        "total_flights": total_flights,
        "average_duration_minutes": float(avg_duration) if avg_duration else 0.0,
        "max_duration_minutes": float(max_duration) if max_duration else 0.0,
        "min_duration_minutes": float(min_duration) if min_duration else 0.0,
        "region_id": region_id,
        "date_from": date_from,
        "date_to": date_to,
    }


def get_flights_per_region(db: Session, date_from: Optional[str] = None, date_to: Optional[str] = None,  region_id: Optional[List[int]]  = None) -> List[Dict[str, Any]]:
    """
    Получить количество полетов по регионам.
    """
    # 1. Парсим даты и создаем фильтры один раз
    filters = []
    start_date = None
    end_date = None

    
    if date_from:
        try:
            start_date = datetime.fromisoformat(date_from.replace('"', ''))
            filters.append(Flight.dep_datetime >= start_date)
        except ValueError as e:
            print(f"Неверный формат date_from в get_flights_per_region: {date_from}. Ошибка: {e}")
            start_date = None

    if date_to:
        try:
            end_date = datetime.fromisoformat(date_to.replace('"', ''))
            filters.append(Flight.dep_datetime <= end_date)
        except ValueError as e:
            print(f"Неверный формат date_to в get_flights_per_region: {date_to}. Ошибка: {e}")
            end_date = None

    # 2. Формируем запрос с JOIN и GROUP BY
    query = db.query(
        Region.name,
        func.count(Flight.id).label('flight_count')
    ).outerjoin(Flight, Flight.region_id == Region.id) # outerjoin, чтобы включить регионы без полетов

    # 3. Применяем фильтры
    if filters:
        query = query.filter(and_(*filters))

    if region_id:
        query = query.filter(Region.id.in_(region_id)) 

    result = query.group_by(Region.id, Region.name).all()

    return [{"region_name": name, "flight_count": count} for name, count in result]


def get_flight_density(db: Session, date_from: Optional[str] = None, date_to: Optional[str] = None) -> List[Dict[str, Any]]:
    """
    Рассчитывает плотность полетов (количество полетов на 1000 км²) по регионам.
    """
    # 1. Парсим даты и создаем фильтры один раз
    filters = []
    start_date = None
    end_date = None

    if date_from:
        try:
            start_date = datetime.fromisoformat(date_from.replace('"', ''))
            filters.append(Flight.dep_datetime >= start_date)
        except ValueError as e:
            print(f"Неверный формат date_from в get_flight_density: {date_from}. Ошибка: {e}")
            start_date = None

    if date_to:
        try:
            end_date = datetime.fromisoformat(date_to.replace('"', ''))
            filters.append(Flight.dep_datetime <= end_date)
        except ValueError as e:
            print(f"Неверный формат date_to в get_flight_density: {date_to}. Ошибка: {e}")
            end_date = None

    # 2. Формируем запрос с JOIN, GROUP BY и расчетом плотности
    # Используем SQLAlchemy Core для более сложного запроса с PostGIS
    stmt = select(
        Region.name,
        func.count(Flight.id).label('flight_count'),
        Region.area_km2,
        (func.count(Flight.id) / (Region.area_km2 / 1000.0)).label('density_per_1000_km2')
    ).select_from(
        Region.__table__.join(Flight.__table__, Flight.region_id == Region.id, isouter=True)
    ).where(
        and_(*filters) if filters else text("1=1") # Если фильтров нет, выбираем все
    ).group_by(
        Region.id, Region.name, Region.area_km2
    )

    result = db.execute(stmt).all()

    # Формируем список словарей для ответа
    density_data = []
    for row in result:
        density_data.append({
            "region_name": row.name,
            "flight_count": row.flight_count,
            "area_km2": float(row.area_km2) if row.area_km2 else 0.0,
            "density_per_1000_km2": float(row.density_per_1000_km2) if row.density_per_1000_km2 else 0.0
        })

    return density_data


def get_flights_over_time(db: Session, date_from: Optional[str] = None, date_to: Optional[str] = None, group_by: str = "day") -> List[Dict[str, Any]]:
    """
    Показывает изменение количества полетов по дням/месяцам.
    """
    # 1. Парсим даты и создаем фильтры один раз
    filters = []
    start_date = None
    end_date = None

    if date_from:
        try:
            start_date = datetime.fromisoformat(date_from.replace('"', ''))
            filters.append(Flight.dep_datetime >= start_date)
        except ValueError as e:
            print(f"Неверный формат date_from в get_flights_over_time: {date_from}. Ошибка: {e}")
            start_date = None

    if date_to:
        try:
            end_date = datetime.fromisoformat(date_to.replace('"', ''))
            filters.append(Flight.dep_datetime <= end_date)
        except ValueError as e:
            print(f"Неверный формат date_to в get_flights_over_time: {date_to}. Ошибка: {e}")
            end_date = None

    # 2. Определяем, как группировать данные
    if group_by == "month":
        # Группировка по месяцам: YYYY-MM
        date_trunc_func = func.date_trunc('month', Flight.dep_datetime)
        date_format_func = func.to_char(date_trunc_func, 'YYYY-MM')
    else: # По умолчанию group_by == "day"
        # Группировка по дням: YYYY-MM-DD
        date_trunc_func = func.date_trunc('day', Flight.dep_datetime)
        date_format_func = func.to_char(date_trunc_func, 'YYYY-MM-DD')

    # 3. Формируем запрос с GROUP BY
    query = db.query(
        date_format_func.label('period'),
        func.count(Flight.id).label('flight_count')
    )

    # 4. Применяем фильтры
    if filters:
        query = query.filter(and_(*filters))

    result = query.group_by(date_trunc_func).order_by(date_trunc_func).all()

    return [{"period": period, "flight_count": count} for period, count in result]

# Добавьте другие функции для расчета метрик по мере необходимости
