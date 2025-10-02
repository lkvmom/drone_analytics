# app/models/region.py
from sqlalchemy import Column, Integer, String, Float
# Импортируем тип Geometry из geoalchemy2
from geoalchemy2 import Geometry
from app.database import Base

class Region(Base):
    __tablename__ = 'regions'

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, index=True, nullable=False) # Название субъекта РФ
    iso_code = Column(String, unique=True, index=True) # ISO 3166-2 код (например, RU-TUL)
    area_km2 = Column(Float) # Площадь для расчета плотности

    # Новое поле для хранения геометрии полигона региона
    geometry = Column(Geometry('GEOMETRY', srid=4326, spatial_index=True)) # GiST индекс создаётся автоматически, если указать spatial_index=True

    # Оставим bbox для совместимости, можно потом удалить
    bbox_min_lat = Column(Float) # Минимальная широта bounding box
    bbox_max_lat = Column(Float) # Максимальная широта bounding box
    bbox_min_lon = Column(Float) # Минимальная долгота bounding box
    bbox_max_lon = Column(Float) # Максимальная долгота bounding box

    def __repr__(self):
        return f"<Region(name='{self.name}', iso_code='{self.iso_code}')>"