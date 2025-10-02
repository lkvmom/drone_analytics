# main.py
from app.services.parser_2 import read_excel_raw, parse_flights, dms_to_dd # Импортируем dms_to_dd из parser.py
import pandas as pd

def main():
    print("🚀 Начинаем парсинг 2025.xlsx...")

    # 1. Читаем файл
    text = read_excel_raw("data/raw/2025.xlsx")
    print("✅ Файл прочитан")

    # 2. Парсим полеты
    raw_flights = parse_flights(text)
    print(f"✅ Найдено {len(raw_flights)} потенциальных пар DEP/ARR")

    if len(raw_flights) == 0:
        print("❗ Предупреждение: не найдено ни одной пары DEP/ARR. Проверь структуру Excel.")
        # Для отладки можно напечатать начало текста
        # print("Начало текста файла:")
        # print(text[:5000])
        return

    # 3. Создаем DataFrame
    df = pd.DataFrame(raw_flights)

    # 4. Конвертируем координаты
    print("🔄 Конвертируем координаты...")
    coords_dep = df["dep_coords"].apply(dms_to_dd)
    df["dep_lat"] = coords_dep.apply(lambda x: x[0] if x else None)
    df["dep_lon"] = coords_dep.apply(lambda x: x[1] if x else None)

    coords_arr = df["arr_coords"].apply(dms_to_dd)
    df["arr_lat"] = coords_arr.apply(lambda x: x[0] if x else None)
    df["arr_lon"] = coords_arr.apply(lambda x: x[1] if x else None)

    # 5. Удаляем строки с битыми координатами (где обе координаты не распарсились)
    # Можно оставить, если достаточно одной, например, только взлета
    df_initial_count = len(df)
    df = df.dropna(subset=["dep_lat", "dep_lon", "arr_lat", "arr_lon"], how='all') # Удаляем, если все 4 None
    # Более строгий вариант: df = df.dropna(subset=["dep_lat", "dep_lon", "arr_lat", "arr_lon"]) # Удаляем, если любая None
    print(f"✅ Удалены строки с некорректными координатами, осталось {len(df)} полетов (изначально {df_initial_count})")

    if len(df) == 0:
        print("❗ Все координаты оказались невалидными.")
        # Для отладки можно напечатать несколько сырых записей
        print("Примеры сырых данных (первые 3):")
        for flight in raw_flights[:3]:
            print(f"  SID: {flight.get('sid')}, DEP: '{flight.get('dep_coords')}', ARR: '{flight.get('arr_coords')}'")
        return

    # 6. Преобразуем дату и время
    # main.py (фрагмент, замените функцию combine_datetime)

    def combine_datetime(date_str, time_str):
        """
        Парсит строку даты и времени в объект datetime.
        Пытается обработать различные форматы.
        """
        if not date_str or not time_str:
            return None

        # Убедимся, что строка
        date_str = str(date_str).strip()
        time_str = str(time_str).strip()

        # Примеры возможных форматов:
        # date_str: "250201", "2025-02-01", "01/02/25"
        # time_str: "0705", "07:05:00", "07:05"

        # Список форматов для даты (pandas может быть более гибким)
        date_formats = [
            "%y%m%d",  # YYMMDD
            "%Y-%m-%d", # YYYY-MM-DD
            "%d/%m/%y", # DD/MM/YY
            "%m/%d/%y", # MM/DD/YY (если такой формат есть)
            # Добавьте другие форматы, если нужно
        ]

        # Список форматов для времени
        time_formats = [
            "%H%M",     # HHMM
            "%H:%M:%S", # HH:MM:SS
            "%H:%M",    # HH:MM
            # Добавьте другие форматы, если нужно
        ]

        # Попробуем каждый формат даты
        for date_fmt in date_formats:
            try:
                parsed_date = pd.to_datetime(date_str, format=date_fmt, errors='coerce')
                if not pd.isna(parsed_date):
                    # Если дата распарсена успешно, пробуем время
                    for time_fmt in time_formats:
                        try:
                            parsed_time = pd.to_datetime(time_str, format=time_fmt, errors='coerce')
                            if not pd.isna(parsed_time):
                                # Собираем дату и время
                                # Берем дату из parsed_date и время из parsed_time
                                combined_datetime = parsed_date.replace(hour=parsed_time.hour, minute=parsed_time.minute, second=parsed_time.second)
                                return combined_datetime
                        except:
                            continue # Пробуем следующий формат времени
                    break # Если дата распарсена, но время нет, пробуем следующий формат даты
            except:
                continue # Пробуем следующий формат даты

        # Если ни один формат не сработал
        # print(f"Не удалось распарсить дату/время: {date_str} {time_str}") # Для отладки
        return None


    print("📅 Преобразуем даты и времена...")
    df["dep_datetime"] = df.apply(lambda row: combine_datetime(row["dep_date"], row["dep_time"]), axis=1)
    df["arr_datetime"] = df.apply(lambda row: combine_datetime(row["arr_date"], row["arr_time"]), axis=1)

    # Удаляем строки с некорректными датами/временем
    df_datetime_count = len(df)
    df = df.dropna(subset=["dep_datetime", "arr_datetime"])
    print(f"✅ Удалены строки с некорректными датами/временем, осталось {len(df)} полетов (изначально {df_datetime_count})")

    if len(df) == 0:
        print("❗ Не удалось распарсить даты/время для оставшихся записей.")
        return

    # 7. Расчет длительности полета
    print("⏱️ Рассчитываем длительность полетов...")
    df["duration_minutes"] = (df["arr_datetime"] - df["dep_datetime"]).dt.total_seconds() / 60

    # 8. Удаляем записи с отрицательной или нулевой длительностью (если нужно)
    df_duration_count = len(df)
    df = df[df["duration_minutes"] > 0]
    print(f"✅ Удалены записи с некорректной длительностью, осталось {len(df)} полетов (изначально {df_duration_count})")


    # 9. Сохраняем
    df.to_csv("data/processed/flights_2025.csv", index=False, encoding="utf-8")
    print("✅ DataFrame сохранен в data/processed/flights_2025.csv")

    # 10. Показываем первые 5 строк
    print("\n📊 Пример данных:")
    print(df[["sid", "dep_datetime", "arr_datetime", "duration_minutes", "dep_lat", "dep_lon", "reg"]].head())

if __name__ == "__main__":
    main()