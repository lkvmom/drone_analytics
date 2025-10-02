# main_2025.py (модифицированный для анализа)
from app.services.parser_2 import read_excel_raw, parse_flights, dms_to_dd
import pandas as pd

def main():
    print("🚀 Начинаем парсинг 2025.xlsx...")

    # 1. Читаем файл
    text = read_excel_raw("data/raw/2025.xlsx")
    print("✅ Файл прочитан")

    # 2. Парсим полеты
    raw_flights = parse_flights(text)
    print(f"✅ Найдено {len(raw_flights)} потенциальных записей (включая неполные)")

    if len(raw_flights) == 0:
        print("❗ Предупреждение: не найдено ни одной пары DEP/ARR. Проверь структуру Excel.")
        return

    # 3. Создаем DataFrame
    df = pd.DataFrame(raw_flights)

    # 4. Конвертируем координаты, НО не удаляем строки с ошибками сразу
    print("🔄 Конвертируем координаты...")

    # Применяем dms_to_dd и возвращаем кортеж (lat, lon) или None
    dep_coords_parsed = df["dep_coords"].apply(lambda x: dms_to_dd(x) if pd.notna(x) and x != "" else None)
    arr_coords_parsed = df["arr_coords"].apply(lambda x: dms_to_dd(x) if pd.notna(x) and x != "" else None)

    # Разделяем результаты на отдельные столбцы
    df["dep_lat"] = dep_coords_parsed.apply(lambda x: x[0] if x is not None else None)
    df["dep_lon"] = dep_coords_parsed.apply(lambda x: x[1] if x is not None else None)
    df["arr_lat"] = arr_coords_parsed.apply(lambda x: x[0] if x is not None else None)
    df["arr_lon"] = arr_coords_parsed.apply(lambda x: x[1] if x is not None else None)

    # Добавим столбцы для отладки - показывают, была ли ошибка парсинга
    df["dep_coords_error"] = df["dep_coords"].notna() & df["dep_coords"].ne("") & df["dep_lat"].isna()
    df["arr_coords_error"] = df["arr_coords"].notna() & df["arr_coords"].ne("") & df["arr_lat"].isna()

    # Подсчитаем количество ошибок
    dep_errors = df["dep_coords_error"].sum()
    arr_errors = df["arr_coords_error"].sum()
    total_with_coords = df[["dep_coords", "arr_coords"]].notna().any(axis=1).sum()
    total_parsed_successfully = df[["dep_lat", "dep_lon", "arr_lat", "arr_lon"]].notna().any(axis=1).sum()

    print(f"⚠️  Ошибок парсинга dep_coords: {dep_errors}")
    print(f"⚠️  Ошибок парсинга arr_coords: {arr_errors}")
    print(f"📊 Всего записей с какими-либо координатами (до парсинга): {total_with_coords}")
    print(f"📊 Всего записей с хотя бы одной успешно распарсенной координатой (после парсинга): {total_parsed_successfully}")

    # Показать примеры "битых" координат (опционально, может быть много)
    if dep_errors > 0:
        print("\n--- Примеры 'битых' dep_coords ---")
        broken_dep_coords = df[df["dep_coords_error"]]["dep_coords"].dropna().unique()[:10] # Показать первые 10 уникальных
        for coord in broken_dep_coords:
            print(f"  '{coord}'")
    if arr_errors > 0:
        print("\n--- Примеры 'битых' arr_coords ---")
        broken_arr_coords = df[df["arr_coords_error"]]["arr_coords"].dropna().unique()[:10] # Показать первые 10 уникальных
        for coord in broken_arr_coords:
            print(f"  '{coord}'")

    # --- Теперь можно удалить строки по необходимости или оставить для дальнейшего анализа ---
    # df = df.dropna(subset=["dep_lat", "dep_lon", "arr_lat", "arr_lon"], how='all') # Удалить, если не нужны "битые"
    # print(f"✅ Удалены строки с некорректными координатами, осталось {len(df)} полетов (изначально {df_initial_count})")

    # --- Сохраняем ВСЕ данные ---
    df.to_csv("data/processed/flights_2025_with_errors.csv", index=False, encoding="utf-8")
    print("✅ DataFrame (все записи) сохранен в data/processed/flights_2025_with_errors.csv")

    # --- Показываем примеры, включая "битые" ---
    print("\n📊 Пример данных (включая строки с ошибками парсинга):")
    print(df[["sid", "dep_datetime", "arr_datetime", "duration_minutes", "dep_lat", "dep_lon", "dep_coords", "dep_coords_error", "reg"]].head(10))

if __name__ == "__main__":
    main()
