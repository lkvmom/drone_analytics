# app/api/upload.py
from fastapi import APIRouter, UploadFile, File, HTTPException, Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app.services import parser_2
from app.scripts import load_flights_to_db
import tempfile
import os

router = APIRouter(tags=["upload"])

@router.post("/")
async def upload_flight_data_file(file: UploadFile = File(...), db: Session = Depends(get_db)):
    """
    Загружает файл Excel с данными о полетах, парсит его, геопривязывает и сохраняет в БД.
    """
    # Проверяем тип файла (опционально, но рекомендуется)
    if not file.filename.endswith(('.xlsx', '.xls', '.csv')):
        raise HTTPException(status_code=400, detail="Файл должен быть в формате .xlsx или .xls")

    try:
        # Создаем временный файл для сохранения загруженного содержимого
        with tempfile.NamedTemporaryFile(delete=False, suffix=os.path.splitext(file.filename)[1]) as tmp_file:
            content = await file.read()
            tmp_file.write(content)
            temp_path = tmp_file.name

        # Парсим файл
        print(f"Парсинг файла: {file.filename}")
        text = parser_2.read_excel_raw(temp_path) # Вызов функции из parser.py

        raw_flights = parser_2.parse_flights(text)
        print(f"✅ Найдено {len(raw_flights)} потенциальных пар DEP/ARR")

        # Создаем DataFrame
        import pandas as pd
        df = pd.DataFrame(raw_flights)

        if len(df) == 0:
            raise HTTPException(status_code=400, detail="Файл не содержит корректных данных о полетах.")

        # Удаляем дубликаты
        df = df.drop_duplicates(subset=["sid"], keep="first")

        # Конвертируем координаты
        coords = df["dep_coords"].apply(parser_2.dms_to_dd)
        df["dep_lat"] = coords.apply(lambda x: x[0] if x else None)
        df["dep_lon"] = coords.apply(lambda x: x[1] if x else None)

        coords = df["arr_coords"].apply(parser_2.dms_to_dd)
        df["arr_lat"] = coords.apply(lambda x: x[0] if x else None)
        df["arr_lon"] = coords.apply(lambda x: x[1] if x else None)

        # Удаляем строки с битыми координатами
        df = df.dropna(subset=["dep_lat", "dep_lon", "arr_lat", "arr_lon"])

        # Преобразуем дату и время (реализуйте в parser.py или используйте функцию из load_flights_to_db.py)
        # df["dep_datetime"] = df.apply(lambda row: combine_datetime(row["dep_date"], row["dep_time"]), axis=1)
        # df["arr_datetime"] = df.apply(lambda row: combine_datetime(row["arr_date"], row["arr_time"]), axis=1)
        # df["duration_minutes"] = (df["arr_datetime"] - df["dep_datetime"]).dt.total_seconds() / 60
        # (Предположим, что combine_datetime и duration уже рассчитаны в parser.parse_flights_from_file)


        
        

        print("📅 Преобразуем даты и времена...")
        df["dep_datetime"] = df.apply(lambda row: parser_2.combine_datetime(row["dep_date"], row["dep_time"]), axis=1)
        df["arr_datetime"] = df.apply(lambda row: parser_2.combine_datetime(row["arr_date"], row["arr_time"]), axis=1)
        
        df_datetime_count = len(df)
        df = df.dropna(subset=["dep_datetime", "arr_datetime"])
        print(f"✅ Удалены строки с некорректными датами/временем, осталось {len(df)} полетов (изначально {df_datetime_count})")

        if len(df) == 0:
            print("❗ Не удалось распарсить даты/время для оставшихся записей.")
            return
        
        
        print("⏱️ Рассчитываем длительность полетов...")
        df["duration_minutes"] = (df["arr_datetime"] - df["dep_datetime"]).dt.total_seconds() / 60
        
        df_duration_count = len(df)
        df = df[df["duration_minutes"] > 0]
        print(f"✅ Удалены записи с некорректной длительностью, осталось {len(df)} полетов (изначально {df_duration_count})")
        
        # Сохраняем временный CSV (опционально, можно передать DataFrame напрямую)
        temp_csv_path = temp_path.replace(os.path.splitext(file.filename)[1], ".csv")
        df.to_csv(temp_csv_path, index=False)

        # Загружаем данные в БД
        print(f"Загрузка данных в БД из: {temp_csv_path}")
        load_flights_to_db.load_flights(db, temp_csv_path)

        # Удаляем временные файлы
        os.unlink(temp_path)
        os.unlink(temp_csv_path)

        return {"message": f"Файл {file.filename} успешно загружен и обработан.", "processed_flights": len(df)}

    except Exception as e:
        # Убедитесь, что временные файлы удаляются даже в случае ошибки
        if 'temp_path' in locals() and os.path.exists(temp_path):
            os.unlink(temp_path)
        if 'temp_csv_path' in locals() and os.path.exists(temp_csv_path):
            os.unlink(temp_csv_path)
        print(f"Ошибка при обработке файла: {e}")
        raise HTTPException(status_code=500, detail=f"Ошибка при обработке файла: {str(e)}")
