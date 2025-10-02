# app/api/export.py
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.services.data_exporter import export_flights_to_json, export_regions_to_json
import io
from fastapi.responses import StreamingResponse

router = APIRouter(prefix="/export", tags=["export"])

@router.get("/flights/json")
def export_flights_json(db: Session = Depends(get_db)):
    """
    Экспортировать все полеты в формате JSON.
    """
    try:
        json_data = export_flights_to_json(db)
        # Создаем поток байтов из строки
        json_bytes = io.BytesIO(json_data.encode('utf-8'))
        json_bytes.seek(0)
        
        return StreamingResponse(
            json_bytes,
            media_type="application/json",
            headers={"Content-Disposition": "attachment; filename=flights_export.json"}
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Ошибка при экспорте полетов: {str(e)}")

@router.get("/regions/json")
def export_regions_json(db: Session = Depends(get_db)):
    """
    Экспортировать все регионы в формате JSON.
    """
    try:
        json_data = export_regions_to_json(db)
        # Создаем поток байтов из строки
        json_bytes = io.BytesIO(json_data.encode('utf-8'))
        json_bytes.seek(0)
        
        return StreamingResponse(
            json_bytes,
            media_type="application/json",
            headers={"Content-Disposition": "attachment; filename=regions_export.json"}
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Ошибка при экспорте регионов: {str(e)}")

# Добавь другие эндпоинты для экспорта метрик, отчетов и т.д. по мере необходимости