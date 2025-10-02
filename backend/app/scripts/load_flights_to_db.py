import pandas as pd
from app.models.flight import Flight
from app.models.region import Region 
from app.database import SessionLocal, engine, Base
from sqlalchemy.orm import Session
import sys
import numpy as np

def ensure_tables_exist():
    Base.metadata.create_all(bind=engine)

def load_flights(db: Session, csv_file_path: str):
    """
    Загружает полеты из CSV-файла в базу данных.
    """
    print(f"Загрузка полетов из {csv_file_path}...")

    dtype_dict = {
        'sid': str,
        'dep_lat': np.float64,
        'dep_lon': np.float64,
        'arr_lat': np.float64,
        'arr_lon': np.float64,
        'duration_minutes': np.float64,
        'region_id': 'Int64',
        'reg': str,
        'type': str
    }

    try:
        df = pd.read_csv(
            csv_file_path,
            parse_dates=['dep_datetime', 'arr_datetime'],
            dtype=dtype_dict
        )
    except Exception as e:
        print(f"Ошибка при чтении CSV-файла: {e}")
        raise e

    print(f"Найдено {len(df)} записей в CSV.")

    added_count = 0
    skipped_count = 0
    error_count = 0

    for index, row in df.iterrows():
        try:
            existing_flight = db.query(Flight).filter(Flight.sid == str(row['sid'])).first()
            if existing_flight:
                skipped_count += 1
                continue

            flight = Flight(
                sid=str(row['sid']),
                dep_datetime=row['dep_datetime'],
                arr_datetime=row['arr_datetime'],
                duration_minutes=row['duration_minutes'],
                dep_lat=row['dep_lat'],
                dep_lon=row['dep_lon'],
                arr_lat=row['arr_lat'],
                arr_lon=row['arr_lon'],
                region_id=row.get('region_id'),
                reg=str(row['reg']) if pd.notna(row['reg']) else None,
                type=str(row.get('type', 'BLA'))
            )
            db.add(flight)
            added_count += 1

            if (index + 1) % 1000 == 0:
                try:
                    db.commit()
                    print(f"Обработано {index + 1} записей...")
                except Exception as commit_e:
                    print(f"Ошибка при коммите на записи {index + 1}: {commit_e}")
                    db.rollback()
                    error_count += 1000

        except Exception as e:
            print(f"Ошибка при обработке строки {index + 1} (SID: {row.get('sid', 'N/A')}): {e}")
            db.rollback()
            error_count += 1

    try:
        db.commit()
        print(f"Успешно добавлено {added_count} полетов. Пропущено (дубликаты): {skipped_count}. Ошибок: {error_count}.")
    except Exception as final_e:
        print(f"Ошибка при финальном коммите: {final_e}")
        db.rollback()
        raise final_e

if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Использование: python -m app.scripts.load_flights_to_db <путь_к_csv>")
        sys.exit(1)

    csv_path = sys.argv[1]

    ensure_tables_exist()  # Создать таблицы, если их нет
    db = SessionLocal()
    try:
        load_flights(db, csv_path)
    except Exception as e:
        print(f"Ошибка при загрузке полетов: {e}")
        import traceback
        traceback.print_exc()
    finally:
        db.close()