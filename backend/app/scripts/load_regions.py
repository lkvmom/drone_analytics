# app/scripts/load_regions.py
import sys
import os

# Получаем абсолютный путь к корневой директории проекта (где находится этот скрипт)
project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
# Добавляем корневую директорию в sys.path
if project_root not in sys.path:
    sys.path.insert(0, project_root)

# Теперь можно безопасно импортировать модули из app
from app.database import SessionLocal, engine
from app.models.region import Region
from sqlalchemy.orm import Session
import sys

# --- Новые импорты для геометрии ---
import geopandas as gpd
from geoalchemy2 import WKTElement
# -----------------------------------

def load_regions(db: Session):
    # Путь к шейп-файлу (GeoJSON)
    shapefile_path = "data/regions/ru.json" # Или .shp, если переименовал

    print(f"Загрузка регионов из {shapefile_path}...")
    gdf = gpd.read_file(shapefile_path)
    print(f"Найдено {len(gdf)} регионов в шейп-файле.")

    # Преобразуем CRS к WGS84 (EPSG:4326), если он не соответствует
    if gdf.crs.to_string() != 'EPSG:4326':
        print(f"Преобразование CRS из {gdf.crs} в EPSG:4326...")
        gdf = gdf.to_crs(epsg=4326)

    added_count = 0
    skipped_count = 0
    for index, row in gdf.iterrows():
        # Предполагаем, что в шейп-файле есть колонки 'name' и 'iso3166' (или аналогичные)
        # Нужно адаптировать названия колонок под твой конкретный файл
        # Примеры: 'name', 'NAME', 'name_en', 'iso3166', 'ISO_A3', 'adm0_a3'
        # Проверь, какие колонки есть: print(gdf.columns) перед циклом
        name = row.get('name', f"Region_{index}")
        iso_code = row.get('iso3166', None) # Или другое поле, например, row.get('iso_a3', f"ISO_{index}")

        # Проверяем, существует ли регион
        existing_region = db.query(Region).filter(Region.iso_code == iso_code).first()
        if existing_region:
            print(f"Регион {iso_code} уже существует в БД. Пропущен.")
            skipped_count += 1
            continue # Переходим к следующей итерации

        # --- Обработка геометрии ---
        geom_wkt = row.geometry.wkt # Получаем геометрию в формате WKT
        # Преобразуем WKT в формат, понятный GeoAlchemy2
        # SRID=4326 указывает, что координаты в WGS84
        geom_element = WKTElement(geom_wkt, srid=4326)

        # Получаем bounding box (для совместимости)
        if hasattr(row.geometry, 'bounds'):
             minx, miny, maxx, maxy = row.geometry.bounds # minx=min_lon, miny=min_lat, maxx=max_lon, maxy=max_lat
        else:
             print(f"Предупреждение: Нет геометрии для региона {name}. Пропущен.")
             continue
        # ----------------------------

        region = Region(
            name=name,
            iso_code=iso_code,
            # area_km2=... # Можно рассчитать, если есть в данных, например: row.geometry.area / 1e6
            bbox_min_lat=miny,
            bbox_max_lat=maxy,
            bbox_min_lon=minx,
            bbox_max_lon=maxx,
            # --- Новое поле ---
            geometry=geom_element
            # ------------------
        )
        db.add(region)
        added_count += 1

    db.commit()
    print(f"Успешно добавлено {added_count} новых регионов. Пропущено (дубликаты): {skipped_count}.")

if __name__ == "__main__":
    db = SessionLocal()
    try:
        load_regions(db)
    except Exception as e:
        print(f"Ошибка при загрузке регионов: {e}")
        import traceback
        traceback.print_exc() # Показать полный трейс ошибки
        db.rollback()
    finally:
        db.close()