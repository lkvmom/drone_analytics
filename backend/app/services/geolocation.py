# app/services/geolocation.py
from app.models.region import Region
from sqlalchemy.orm import Session
from typing import Optional
# --- Импортируем функцию ST_Contains из sqlalchemy и func ---
from sqlalchemy import func
# -----------------------------------------------------------

def get_region_id_by_coordinates(db: Session, lat: float, lon: float) -> Optional[int]:
    """
    Определяет region_id по координатам, используя PostGIS ST_Contains.
    Это точный метод: проверяет, находится ли точка внутри полигона региона.
    """
    # Создаем объект точки (POINT) из долготы и широты
    # PostGIS ожидает (lon, lat)
    point_wkt = f"POINT({lon} {lat})"
    point_element = func.ST_GeomFromText(point_wkt, 4326) # Создаем геометрию точки

    # Выполняем запрос: найди регион, в который входит точка
    # ST_Contains(geom, point) возвращает true, если точка внутри полигона geom
    region = db.query(Region.id).filter(
        func.ST_Contains(Region.geometry, point_element) # Проверяем, содержит ли geometry точку
    ).first()

    # Если найден регион, возвращаем его id
    if region:
         return region.id # region - это кортеж (id,), поэтому берем [0] или используем .id если query(Region).filter(...).first()
    return None

# Альтернативный способ, если нужно вернуть сам объект Region, а не только id:
# def get_region_by_coordinates(db: Session, lat: float, lon: float) -> Optional[Region]:
#     point_wkt = f"POINT({lon} {lat})"
#     point_element = func.ST_GeomFromText(point_wkt, 4326)
#     region = db.query(Region).filter(
#         func.ST_Contains(Region.geometry, point_element)
#     ).first()
#     return region