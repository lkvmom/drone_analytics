# app/scripts/export_data_to_files.py
import sys
import os
# Добавляем корень проекта в sys.path
project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

from app.database import SessionLocal
from app.services.data_exporter import export_flights_to_json, export_regions_to_json

def main():
    db = SessionLocal()
    try:
        print("Экспорт данных о полетах...")
        export_flights_to_json(db, "data/exported/flights_export.json")
        
        print("Экспорт данных о регионах...")
        export_regions_to_json(db, "data/exported/regions_export.json")
        
        print("✅ Все данные успешно экспортированы!")
    except Exception as e:
        print(f"❌ Ошибка при экспорте данных: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    main()