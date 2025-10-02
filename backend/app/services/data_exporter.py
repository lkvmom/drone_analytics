# app/services/data_exporter.py
import json
import os
from sqlalchemy.orm import Session
from app.models.flight import Flight
from app.models.region import Region
from typing import List, Dict, Any

def export_flights_to_json(db: Session, output_file_path: str = None) -> str:
    """
    Экспортирует все полеты из БД в формате JSON.

    Args:
        db (Session): Сессия SQLAlchemy.
        output_file_path (str, optional): Путь к файлу для сохранения. 
                                          Если None, возвращает только JSON-строку.

    Returns:
        str: JSON-строка с данными о полетах.
    """
    try:
        # Получаем все полеты
        flights = db.query(Flight).all()
        
        # Преобразуем в список словарей
        flights_data = []
        for flight in flights:
            flights_data.append({
                "id": flight.id,
                "sid": flight.sid,
                "dep_datetime": flight.dep_datetime.isoformat() if flight.dep_datetime else None,
                "arr_datetime": flight.arr_datetime.isoformat() if flight.arr_datetime else None,
                "duration_minutes": float(flight.duration_minutes) if flight.duration_minutes is not None else None,
                "dep_lat": float(flight.dep_lat) if flight.dep_lat is not None else None,
                "dep_lon": float(flight.dep_lon) if flight.dep_lon is not None else None,
                "arr_lat": float(flight.arr_lat) if flight.arr_lat is not None else None,
                "arr_lon": float(flight.arr_lon) if flight.arr_lon is not None else None,
                "region_id": flight.region_id,
                "reg": flight.reg,
                "type": flight.type,
            })
        
        # Преобразуем в JSON-строку
        json_string = json.dumps(flights_data, ensure_ascii=False, indent=4, default=str)
        
        # Если указан путь к файлу, сохраняем его
        if output_file_path:
            # Создаем директорию, если её нет
            os.makedirs(os.path.dirname(output_file_path), exist_ok=True)
            with open(output_file_path, 'w', encoding='utf-8') as f:
                f.write(json_string)
            print(f"✅ Данные о полетах успешно экспортированы в {output_file_path}")
        
        return json_string

    except Exception as e:
        print(f"❌ Ошибка при экспорте данных о полетах в JSON: {e}")
        raise e

def export_regions_to_json(db: Session, output_file_path: str = None) -> str:
    """
    Экспортирует все регионы из БД в формате JSON.

    Args:
        db (Session): Сессия SQLAlchemy.
        output_file_path (str, optional): Путь к файлу для сохранения. 
                                          Если None, возвращает только JSON-строку.

    Returns:
        str: JSON-строка с данными о регионах.
    """
    try:
        # Получаем все регионы
        regions = db.query(Region).all()
        
        # Преобразуем в список словарей
        regions_data = []
        for region in regions:
            regions_data.append({
                "id": region.id,
                "name": region.name,
                "iso_code": region.iso_code,
                "area_km2": float(region.area_km2) if region.area_km2 is not None else None,
                # bbox можно тоже добавить, если нужно
                "bbox_min_lat": float(region.bbox_min_lat) if region.bbox_min_lat is not None else None,
                "bbox_max_lat": float(region.bbox_max_lat) if region.bbox_max_lat is not None else None,
                "bbox_min_lon": float(region.bbox_min_lon) if region.bbox_min_lon is not None else None,
                "bbox_max_lon": float(region.bbox_max_lon) if region.bbox_max_lon is not None else None,
            })
        
        # Преобразуем в JSON-строку
        json_string = json.dumps(regions_data, ensure_ascii=False, indent=4, default=str)
        
        # Если указан путь к файлу, сохраняем его
        if output_file_path:
            # Создаем директорию, если её нет
            os.makedirs(os.path.dirname(output_file_path), exist_ok=True)
            with open(output_file_path, 'w', encoding='utf-8') as f:
                f.write(json_string)
            print(f"✅ Данные о регионах успешно экспортированы в {output_file_path}")
        
        return json_string

    except Exception as e:
        print(f"❌ Ошибка при экспорте данных о регионах в JSON: {e}")
        raise e

# Добавь другие функции для экспорта метрик, отчетов и т.д. по мере необходимости