# app/services/reports.py
import io
import os
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import seaborn as sns
from sqlalchemy.orm import Session
from app.models import flight, region
from app.services import metrics
from fastapi.responses import StreamingResponse
from datetime import datetime

# Установим стиль matplotlib
plt.style.use('seaborn-v0_8')

def generate_flights_per_region_chart(db: Session, date_from: str = None, date_to: str = None, chart_format: str = "png"):
    """
    Генерирует график количества полетов по регионам.
    """
    # Получаем данные из сервиса метрик
    region_data = metrics.get_flights_per_region(db, date_from=date_from, date_to=date_to)

    if not region_data:
        raise ValueError("Нет данных для построения графика.")

    df = pd.DataFrame(region_data)

    # Создаем график
    plt.figure(figsize=(12, 8))
    sns.barplot(data=df, x='region_name', y='flight_count', palette='viridis')
    plt.title(f'Количество полетов по регионам (от {date_from or "начала"} до {date_to or "конца"})')
    plt.xlabel('Регион')
    plt.ylabel('Количество полетов')
    plt.xticks(rotation=45, ha="right") # Поворот подписей оси X
    plt.tight_layout() # Улучшает расположение элементов

    # Сохраняем график в байтовый буфер
    img_buffer = io.BytesIO()
    plt.savefig(img_buffer, format=chart_format, dpi=150, bbox_inches='tight')
    img_buffer.seek(0)
    plt.close() # ВАЖНО: закрываем фигуру, чтобы освободить память

    return img_buffer

def generate_average_duration_chart(db: Session, region_id: int = None, chart_format: str = "png"):
    """
    Генерирует график средней длительности полета (по региону или в целом).
    """
    # Пример: получим базовые метрики для разных регионов или в целом
    # Для простоты, возьмем данные по регионам и средней длительности
    # (предположим, что metrics.get_basic_metrics можно модифицировать или использовать get_flights_per_region + агрегацию)
    # Или используем напрямую SQLAlchemy для агрегации по регионам
    from sqlalchemy import func
    query = db.query(
        region.Region.name.label('region_name'),
        func.avg(flight.Flight.duration_minutes).label('avg_duration')
    ).join(flight.Flight, flight.Flight.region_id == region.Region.id, isouter=True)

    if region_id:
        query = query.filter(region.Region.id == region_id)

    result = query.group_by(region.Region.id, region.Region.name).all()

    if not result:
        raise ValueError("Нет данных для построения графика средней длительности.")

    df = pd.DataFrame([{"region_name": r[0], "avg_duration": float(r[1]) if r[1] else 0.0} for r in result])

    plt.figure(figsize=(10, 6))
    sns.barplot(data=df, x='region_name', y='avg_duration', palette='plasma')
    plt.title(f'Средняя длительность полета по регионам (регион: {region_id or "все"})')
    plt.xlabel('Регион')
    plt.ylabel('Средняя длительность (мин)')
    plt.xticks(rotation=45, ha="right")
    plt.tight_layout()

    img_buffer = io.BytesIO()
    plt.savefig(img_buffer, format=chart_format, dpi=150, bbox_inches='tight')
    img_buffer.seek(0)
    plt.close()

    return img_buffer

def generate_report_csv(db: Session, region_id: int = None, date_from: str = None, date_to: str = None) -> str:
    """
    Генерирует CSV-отчет с данными о полетах за указанный период/регион.
    """
    query = db.query(flight.Flight.sid, flight.Flight.dep_datetime, flight.Flight.arr_datetime, flight.Flight.duration_minutes, flight.Flight.dep_lat, flight.Flight.dep_lon, flight.Flight.region_id, flight.Flight.reg, flight.Flight.type)

    if region_id:
        query = query.filter(flight.Flight.region_id == region_id)
    if date_from:
        from datetime import datetime
        start_date = datetime.fromisoformat(date_from)
        query = query.filter(flight.Flight.dep_datetime >= start_date)
    if date_to:
        from datetime import datetime
        end_date = datetime.fromisoformat(date_to)
        query = query.filter(flight.Flight.dep_datetime <= end_date)

    flights = query.all()

    if not flights:
        raise ValueError("Нет данных для формирования отчета.")

    df = pd.DataFrame([{
        "sid": f.sid,
        "dep_datetime": f.dep_datetime,
        "arr_datetime": f.arr_datetime,
        "duration_minutes": f.duration_minutes,
        "dep_lat": f.dep_lat,
        "dep_lon": f.dep_lon,
        "region_id": f.region_id,
        "reg": f.reg,
        "type": f.type
    } for f in flights])

    csv_buffer = io.StringIO()
    df.to_csv(csv_buffer, index=False)
    csv_buffer.seek(0)
    return csv_buffer.getvalue()

# Добавьте другие функции для генерации отчетов и графиков по мере необходимости
