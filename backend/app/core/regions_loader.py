from app.database import SessionLocal
from app.models.region import Region

def load_regions_if_empty():
    db = SessionLocal()
    try:
        count = db.query(Region).count()
        if count == 0:
            print("Таблица регионов пуста. Загружаем регионы...")
            # Тут вызываем логику из load_regions.py
            from app.scripts.load_regions import load_regions
            load_regions(db)
        else:
            print(f"В таблице регионов уже есть {count} записей.")
    finally:
        db.close()