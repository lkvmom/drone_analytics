# app/services/parser.py
import pandas as pd
import re

def read_excel_raw(file_path: str) -> str:
    """
    Читает все листы Excel и объединяет весь текст в одну строку.
    Используем символ новой строки как разделитель строк,
    и двойной пробел как разделитель ячеек внутри одной логической строки.
    """
    sheets = pd.read_excel(file_path, sheet_name=None, header=None)
    full_text_parts = []
    for sheet_name, df in sheets.items():
        # Заменяем NaN на пустые строки
        df = df.fillna("")
        for _, row in df.iterrows():
            # Объединяем ячейки строки, используя двойной пробел как разделитель
            # Это поможет отличить содержимое разных ячеек одной строки
            row_text = "  ".join(str(cell).strip() for cell in row if str(cell).strip())
            if row_text:
                full_text_parts.append(row_text)
    # Объединяем логические строки с помощью символа новой строки
    return "\n".join(full_text_parts)


def parse_block(block_lines: list[str]) -> dict:
    """
    Парсит список строк, представляющих один блок (DEP или ARR),
    и возвращает словарь с извлеченными данными.
    """
    data = {}
    for line in block_lines:
        line = line.strip()
        if line.startswith("-"):
            # Убираем начальный "-"
            line_content = line[1:]
            
            # Попробуем более гибкий подход к разделению ключа и значения
            # Ищем: ключ (буквы/цифры/слэши), затем пробел (или его отсутствие), затем значение
            # Примеры: "-SID 123", "-ADEPZ5957N02905E", "-ADEPZ 5957N02905E", "-ADARRZ ВЕЛИКОЛУКСКАЯ МБ 5621N03029E"
            # Попробуем разбить по первому пробелу, если он есть
            parts = line_content.split(None, 1) # Разбиваем по первому пробелу на 2 части
            if len(parts) == 2:
                key = parts[0]
                value = parts[1]
            elif len(parts) == 1:
                # Нет пробела, значит, это ключ и значение слитно или ключ без значения
                # Попробуем извлечь ключ (до первого числа или N/S/E/W)
                # Это хрупкий способ, но для начала подойдёт
                # Более надёжный: искать ключ как [A-Z]+, а затем всё остальное как значение
                key_match = re.match(r'^([A-Z0-9_/]+?)([0-9NSEW].*)', parts[0])
                if key_match:
                    key = key_match.group(1)
                    value = key_match.group(2)
                else:
                    # Если не найдено, считаем всю строку ключом (редкий случай)
                    key = parts[0]
                    value = ""
            else:
                # Пустая строка
                continue

            # Убираем лишние пробелы в начале и конце значения
            value = value.strip()
            
            # Добавляем в словарь
            if key:
                data[key] = value
    return data


def parse_flights(text: str) -> list[dict]:
    """
    Парсит весь текст и извлекает *все* блоки DEP/ARR, сопоставляя их по SID.
    Включает неполные записи (только DEP или только ARR).
    """
    # Словари для хранения блоков по SID
    # Ключ - SID, Значение - список блоков (на случай дубликатов)
    dep_blocks = {}
    arr_blocks = {}

    # Разделяем весь текст на логические строки
    lines = text.splitlines()

    i = 0
    while i < len(lines):
        line = lines[i].strip()

        if "-TITLE IDEP" in line:
            # Найден начало блока DEP
            block_lines = []
            j = i
            # Собираем строки блока до следующего TITLE или до конца
            while j < len(lines):
                inner_line = lines[j].strip()
                if j > i and ("-TITLE IDEP" in inner_line or "-TITLE IARR" in inner_line):
                    break
                block_lines.append(inner_line)
                j += 1
            
            dep_data = parse_block(block_lines)
            sid = dep_data.get("SID")
            if sid:
                if sid not in dep_blocks:
                    dep_blocks[sid] = []
                dep_blocks[sid].append(dep_data) # Добавляем в список, чтобы обработать дубликаты
            i = j # Переходим к следующей строке после блока
            continue # Продолжаем внешний цикл

        elif "-TITLE IARR" in line:
            # Найден начало блока ARR
            block_lines = []
            j = i
            # Собираем строки блока до следующего TITLE или до конца
            while j < len(lines):
                inner_line = lines[j].strip()
                if j > i and ("-TITLE IDEP" in inner_line or "-TITLE IARR" in inner_line):
                    break
                block_lines.append(inner_line)
                j += 1
            
            arr_data = parse_block(block_lines)
            sid = arr_data.get("SID")
            if sid:
                if sid not in arr_blocks:
                    arr_blocks[sid] = []
                arr_blocks[sid].append(arr_data) # Добавляем в список, чтобы обработать дубликаты
            i = j # Переходим к следующей строке после блока
            continue # Продолжаем внешний цикл

        i += 1

    # Теперь объединяем данные по SID
    all_sids = set(dep_blocks.keys()) | set(arr_blocks.keys())
    flights = []

    for sid in all_sids:
        # Берем первый DEP и первый ARR для простоты (можно модифицировать для обработки всех дубликатов)
        dep_data_list = dep_blocks.get(sid, [])
        arr_data_list = arr_blocks.get(sid, [])

        # Выбираем первый доступный блок каждого типа
        dep_data = dep_data_list[0] if dep_data_list else {}
        arr_data = arr_data_list[0] if arr_data_list else {}

        # Создаем запись полета
        flight = {
            "sid": sid,
            "dep_date": dep_data.get("ADD"),
            "dep_time": dep_data.get("ATD"),
            "dep_coords": dep_data.get("ADEPZ"),
            "arr_date": arr_data.get("ADA"),
            "arr_time": arr_data.get("ATA"),
            "arr_coords": arr_data.get("ADARRZ"),
            # REG может быть в любом блоке, приоритет у DEP, если оба
            "reg": dep_data.get("REG") or arr_data.get("REG", ""),
            "type": "BLA" # Значение по умолчанию
        }

        # Добавляем запись, если есть SID и хотя бы одна координата (или хотя бы SID, если нужно логировать всё)
        # Для 99.9% лучше добавлять всё, что имеет SID
        if sid: 
             flights.append(flight)

    return flights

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

# app/services/parser.py
# ... (остальные импорты и функции остаются без изменений)

def dms_to_dd(dms_str: str) -> tuple[float, float] | None:
    """
    Конвертирует строку координат из форматов:
    - '5759N06014E' (градусы + минуты)
    - '581014N0550106E' (градусы + минуты + секунды)
    - '5643С06116В' (с русскими буквами С/В вместо N/E)
    - '5606С09255В RN.SOLNE4NOGO' (координаты + название места)
    - 'КГБУЗ ГОРОДСКАЯ БОЛЬНИЦА ИМ. М.И. ШЕВ4УК 5036' (только название, не координаты)
    - '552806N0372614' (DDMMSSNDDDMMSS без буквы долготы)
    в (широта, долгота) в десятичных градусах.
    """
    if not dms_str:
        return None

    # Заменяем русские буквы на латинские
    dms_str_clean = dms_str.replace('С', 'N').replace('В', 'E').replace('Ю', 'S').replace('З', 'W')

    # Попробуем найти все группы \d+[NSEW] или \d+ (для случая без буквы долготы)
    # Используем регулярное выражение для поиска последовательностей цифр и направлений
    # Более гибкий паттерн: ищем группы, которые могут быть координатами
    # Паттерн: 2-3 цифры (градусы), 2 цифры (минуты), (опционально 2 цифры (секунды)), [NSEW]
    # Или просто 4-6-8 цифр подряд (DDMM, DDMMSS, DDMMSSDDMMSS), затем анализируем
    # Примеры: 5759N06014E, 581014N0550106E, 552806N0372614 (без E)
    # Попробуем сначала найти все возможные координатные группы (цифры + направление)

    # Паттерн: последовательность цифр, за которой может следовать направление [NSEW]
    # или последовательность цифр без направления (для случая, где буква потеряна)
    # Это сложный случай, когда буква долготы отсутствует.
    # Попробуем: ищем 4-6-8-10-12 цифр подряд и пытаемся разобрать.
    # Или: ищем 2-3 цифры, 2 цифры, (опционально 2 цифры), [NSEW] - это стандартный случай.
    # Или: ищем 2-3 цифры, 2 цифры, (опционально 2 цифры) - это случай без буквы долготы, предполагаем E или W по контексту (обычно E для РФ).

    # Начнём с поиска стандартных пар (ширина + долгота) с направлениями
    # (\d{2,3}\d{2}(\d{2})?[NSEW])\D*(\d{2,3}\d{2}(\d{2})?[NSEW])
    # Это может не сработать, если между координатами есть текст.
    # (\d{2,3}\d{2}(\d{2})?)\s*([NSEW])\D*(\d{2,3}\d{2}(\d{2})?)\s*([NSEW])
    # (\d{2,3})\s*(\d{2})\s*(\d{2})?\s*([NSEW])\D*(\d{2,3})\s*(\d{2})\s*(\d{2})?\s*([NSEW])

    # Попробуем найти все подряд идущие группы цифр и направлений
    all_parts = re.findall(r'(\d+|[NSEW])', dms_str_clean)

    # Ищем последовательности: [цифры, направление, цифры, направление]
    # или [цифры, цифры, направление, цифры, цифры, направление]
    # или [цифры, цифры, цифры, цифры] (без направления, нужно угадать)
    # или [цифры, цифры, цифры, цифры, цифры, цифры] (без направления, нужно угадать)

    # Попробуем более простой подход: найдем все группы \d+[NSEW] и \d+ отдельно
    coord_groups_with_dir = re.findall(r'(\d+)([NSEW])', dms_str_clean)
    coord_groups_no_dir = re.findall(r'(\d{4,12})(?![NSEW])', dms_str_clean) # Цифры без следующей буквы направления

    if len(coord_groups_with_dir) >= 2:
        # Найдено две группы с направлениями
        lat_digits, lat_dir = coord_groups_with_dir[-2] # Берем последние две
        lon_digits, lon_dir = coord_groups_with_dir[-1]
    elif len(coord_groups_with_dir) == 1 and coord_groups_no_dir:
        # Одна группа с направлением и одна без, например, '552806N0372614'
        # Это сложный случай, нужно разобрать строку вручную
        # Ищем паттерн DDMMSSNDDDMMSS (без последней буквы)
        # match = re.search(r'(\d{2,3})(\d{2})(\d{2})([NSEW])(\d{2,3})(\d{2})(\d{2})', dms_str_clean)
        # Это может быть хрупко, если форматы разные.
        # Лучше: найди первую группу с направлением (широту), а остальное - долгота без направления
        lat_digits, lat_dir = coord_groups_with_dir[0]
        # Остальная строка после широты
        remaining_str = dms_str_clean.split(lat_digits + lat_dir, 1)[1] if lat_digits + lat_dir in dms_str_clean else ""
        # Попробуем извлечь из остатка 5-7 цифр (DDDMM или DDDMMSS)
        lon_match = re.search(r'^(\d{5,7})', remaining_str)
        if lon_match:
            lon_digits = lon_match.group(1)
            lon_dir = None # Нужно будет определить
        else:
            # Не найдена долгота без направления
            # print(f"Не найдена долгота без направления в строке после широты: {dms_str}") # Для отладки
            return None
    elif len(coord_groups_no_dir) >= 1:
        # Нет групп с направлениями, но есть группы цифр
        # Попробуем разобрать первую группу цифр, предполагая, что это DDMMSSDDMMSS или DDMMDDMM
        # Это самый хрупкий случай
        full_coord_str = coord_groups_no_dir[0]
        if len(full_coord_str) == 8: # DDMMDDMM
            lat_deg = full_coord_str[:2]
            lat_min = full_coord_str[2:4]
            lon_deg = full_coord_str[4:6]
            lon_min = full_coord_str[6:8]
            lat_digits = lat_deg + lat_min
            lon_digits = lon_deg + lon_min
            lat_dir = None # Нужно будет определить
            lon_dir = None # Нужно будет определить
        elif len(full_coord_str) == 12: # DDMMSSDDMMSS
            lat_deg = full_coord_str[:2]
            lat_min = full_coord_str[2:4]
            lat_sec = full_coord_str[4:6]
            lon_deg = full_coord_str[6:8]
            lon_min = full_coord_str[8:10]
            lon_sec = full_coord_str[10:12]
            lat_digits = lat_deg + lat_min + lat_sec
            lon_digits = lon_deg + lon_min + lon_sec
            lat_dir = None # Нужно будет определить
            lon_dir = None # Нужно будет определить
        else:
            # print(f"Неподдерживаемый формат координат без направления: {full_coord_str}") # Для отладки
            return None
    else:
        # print(f"Не найдены координаты в строке: {dms_str}") # Для отладки
        return None

    # Теперь обрабатываем lat_digits, lat_dir, lon_digits, lon_dir
    try:
        # --- Парсинг широты ---
        if lat_dir is None:
            # print(f"Предупреждение: Направление широты отсутствует в '{dms_str}'. Предполагаем N.") # Для отладки
            lat_dir = 'N' # Для РФ широта всегда положительная (северная)

        if len(lat_digits) == 4:  # DDMM
            deg = int(lat_digits[:2])
            min_ = int(lat_digits[2:4])
            sec = 0
        elif len(lat_digits) == 6:  # DDMMSS
            deg = int(lat_digits[:2])
            min_ = int(lat_digits[2:4])
            sec = int(lat_digits[4:6])
        else:
            # print(f"Неподдерживаемый формат широты (не 4 или 6 цифр): {lat_digits}") # Для отладки
            return None

        lat_dd = deg + min_ / 60.0 + sec / 3600.0
        if lat_dir in "Ss":
            lat_dd = -lat_dd

        # --- Парсинг долготы ---
        if lon_dir is None:
            # print(f"Предупреждение: Направление долготы отсутствует в '{dms_str}'. Предполагаем E.") # Для отладки
            lon_dir = 'E' # Для РФ долгота в подавляющем большинстве случаев положительная (восточная)

        if len(lon_digits) == 5:  # DDDMM
            deg = int(lon_digits[:3])
            min_ = int(lon_digits[3:5])
            sec = 0
        elif len(lon_digits) == 7:  # DDDMMSS
            deg = int(lon_digits[:3])
            min_ = int(lon_digits[3:5])
            sec = int(lon_digits[5:7])
        else:
            # print(f"Неподдерживаемый формат долготы (не 5 или 7 цифр): {lon_digits}") # Для отладки
            return None

        lon_dd = deg + min_ / 60.0 + sec / 3600.0
        if lon_dir in "Ww":
            lon_dd = -lon_dd

        return lat_dd, lon_dd

    except (ValueError, IndexError, KeyError) as e:
        # print(f"Ошибка при парсинге координат '{dms_str}': {e}") # Для отладки
        return None


def parse_flights_from_file(file_path: str) -> list[dict]:
    """
    Парсит файл Excel и возвращает список словарей с данными о полетах.
    """
    # Используем функции, разработанные ранее (Day 1)
    # read_excel_raw, parse_flights, dms_to_dd
    text = read_excel_raw(file_path)
    flights = parse_flights(text)
    return flights
