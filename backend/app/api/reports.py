# app/api/reports.py
from app.services.data_exporter import export_flights_to_json
import json
from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.services import reports
from fastapi.responses import StreamingResponse
import os
import io
from fastapi.responses import JSONResponse

router = APIRouter(prefix="/reports", tags=["reports"])

@router.get("/chart/flights_per_region")
def get_flights_per_region_chart(
    date_from: str = Query(None, description="Начальная дата в формате YYYY-MM-DDTHH:MM:SS"),
    date_to: str = Query(None, description="Конечная дата в формате YYYY-MM-DDTHH:MM:SS"),
    chart_format: str = Query("png", regex="^(png|jpeg|jpg|svg)$", description="Формат изображения"),
    db: Session = Depends(get_db)
):
    """
    Возвращает график количества полетов по регионам в заданном формате.
    """
    try:
        img_buffer = reports.generate_flights_per_region_chart(db, date_from=date_from, date_to=date_to, chart_format=chart_format)
        content_type_map = {
            "png": "image/png",
            "jpeg": "image/jpeg",
            "jpg": "image/jpeg",
            "svg": "image/svg+xml"
        }
        return StreamingResponse(img_buffer, media_type=content_type_map.get(chart_format, "image/png"), headers={"Content-Disposition": f"attachment; filename=flights_per_region.{chart_format}"})
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        print(f"Ошибка при генерации графика: {e}")
        raise HTTPException(status_code=500, detail="Ошибка при генерации графика")

@router.get("/chart/average_duration")
def get_average_duration_chart(
    region_id: int = Query(None, description="ID региона для фильтрации"),
    chart_format: str = Query("png", regex="^(png|jpeg|jpg|svg)$", description="Формат изображения"),
    db: Session = Depends(get_db)
):
    """
    Возвращает график средней длительности полета по регионам.
    """
    try:
        img_buffer = reports.generate_average_duration_chart(db, region_id=region_id, chart_format=chart_format)
        content_type_map = {
            "png": "image/png",
            "jpeg": "image/jpeg",
            "jpg": "image/jpeg",
            "svg": "image/svg+xml"
        }
        return StreamingResponse(img_buffer, media_type=content_type_map.get(chart_format, "image/png"), headers={"Content-Disposition": f"attachment; filename=avg_duration.{chart_format}"})
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        print(f"Ошибка при генерации графика: {e}")
        raise HTTPException(status_code=500, detail="Ошибка при генерации графика")

@router.get("/csv/flights")
def get_flights_csv_report(
    region_id: int = Query(None, description="ID региона для фильтрации"),
    date_from: str = Query(None, description="Начальная дата в формате YYYY-MM-DDTHH:MM:SS"),
    date_to: str = Query(None, description="Конечная дата в формате YYYY-MM-DDTHH:MM:SS"),
    db: Session = Depends(get_db)
):
    """
    Возвращает CSV-отчет с данными о полетах.
    """
    try:
        csv_content = reports.generate_report_csv(db, region_id=region_id, date_from=date_from, date_to=date_to)
        return StreamingResponse(io.StringIO(csv_content), media_type="text/csv", headers={"Content-Disposition": "attachment; filename=flights_report.csv"})
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        print(f"Ошибка при генерации CSV: {e}")
        raise HTTPException(status_code=500, detail="Ошибка при генерации CSV-отчета")

# Добавьте другие эндпоинты для отчетов

@router.get("/export/flights/json")
def export_flights_json(db: Session = Depends(get_db)):
    """
    Экспортирует все полеты в формате JSON.
    """
    try:
        json_data = export_flights_to_json(db)
        return JSONResponse(content=json.loads(json_data)) # Возвращаем JSON напрямую
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Ошибка экспорта: {str(e)}")
