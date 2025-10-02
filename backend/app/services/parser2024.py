import pandas as pd
import re
from datetime import datetime
import os
import logging
import warnings

warnings.filterwarnings('ignore')

# Глобальные константы для улучшенного парсинга
DEBUG_PARSING = False  # Установи True для отладки

# Расширенные паттерны поиска
SID_PATTERNS = [
    r'SID[/\s]*(\d+)',
    r'"SID"[/\s]*(\d+)',
    r'SID[^\d]*(\d{6,})',
    r'(\d{8,})',  # Длинные числа как fallback для SID
    r'SID["\s]*[:]*[/\s]*(\d+)',
]

COORD_PATTERNS = [
    r'DEP[/\s]*([0-9NSEWСВЮЗ\s]{5,})',
    r'ADEP[/\s]*([0-9NSEWСВЮЗ\s]{5,})',
    r'COORD[/\s]*([0-9NSEWСВЮЗ\s]{5,})',
    r'DEST[/\s]*([0-9NSEWСВЮЗ\s]{5,})',
    r'ARR[/\s]*([0-9NSEWСВЮЗ\s]{5,})',
    r'([0-9]{4,}[NS][0-9]{4,}[EW])',  # Формат DDMMMH/DDMMMH
    r'([0-9]{4,}[СЮ][0-9]{4,}[ВЗ])',  # Русские буквы
]

DATE_PATTERNS = [
    r'DOF[/\s]*(\d{6})',
    r'ADD[/\s]*(\d{6})',
    r'ADA[/\s]*(\d{6})',
    r'DATE[/\s]*(\d{6})',
    r'(\d{6})',  # fallback
]

TIME_PATTERNS = [
    r'ATD[/\s]*(\d{4})',
    r'ATA[/\s]*(\d{4})',
    r'TIME[/\s]*(\d{4})',
    r'ZZZZ(\d{4})',
    r'(\d{4})',  # fallback
]

# --- Настройка логгирования ---
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


# --- Улучшенная и централизованная функция парсинга даты/времени ---
def parse_datetime(date_str, time_str):
    """
    Преобразует дату (YYMMDD) и время (HHMM) в строку формата YYYY-MM-DD HH:MM:SS.
    Логика определения века: YY >= 24 -> 20YY, YY < 24 -> 20YY.
    """
    if not date_str or not time_str:
        logger.debug(f"Пропущен парсинг даты/времени: date='{date_str}', time='{time_str}'")
        return None
 
    # Очищаем строки от лишних символов
    date_str = re.sub(r"[^\d]", "", date_str)[:6]
    time_str = re.sub(r"[^\d]", "", time_str)[:4]

    if len(date_str) != 6 or len(time_str) != 4:
        logger.debug(f"Некорректный формат даты или времени после очистки: date='{date_str}', time='{time_str}'")
        return None

    try:
        year = int(date_str[:2])
        month = int(date_str[2:4])
        day = int(date_str[4:6])
        hour = int(time_str[:2])
        minute = int(time_str[2:4])

        # Предполагаем YY >= 24 -> 20YY, YY < 24 -> 20YY (для ближайшего прошлого).
        full_year = 2000 + year if year >= 24 else 2000 + year

        return f"{full_year:04d}-{month:02d}-{day:02d} {hour:02d}:{minute:02d}:00"
    except (ValueError, IndexError) as e:
        logger.error(f"Ошибка при парсинге даты/времени: date='{date_str}', time='{time_str}' -> {e}")
        return None


def calculate_duration_enhanced(dep_datetime, arr_datetime, dep_coords=None, arr_coords=None):
    """Улучшенный расчет длительности с обработкой особых случаев"""
    if not dep_datetime or not arr_datetime:
        return None, None

    try:
        dep_dt = datetime.strptime(dep_datetime, '%Y-%m-%d %H:%M:%S')
        arr_dt = datetime.strptime(arr_datetime, '%Y-%m-%d %H:%M:%S')

        # Если координаты одинаковые - это наземные операции
        if dep_coords and arr_coords and dep_coords == arr_coords:
            if dep_coords in ['ZZZZZ_COORDINATES', 'SHRZZZ_PLACEHOLDER', 'GENERIC_PLACEHOLDER']:
                return None, None  # Placeholder - пропускаем
            # Для реальных наземных операций - короткая длительность
            duration = abs((arr_dt - dep_dt).total_seconds())
            if 60 <= duration <= 7200:  # 1 минута - 2 часа
                return duration, str(timedelta(seconds=duration))
            else:
                return None, None

        # Для нормальных полетов
        duration = abs((arr_dt - dep_dt).total_seconds())
        # Если разница больше 12 часов - скорее всего ошибка
        if duration > 43200:  # больше 12 часов
            return None, None

        # Разумные полеты: 1 минута - 12 часов
        if 60 <= duration <= 43200:
            return duration, str(timedelta(seconds=duration))
        else:
            return None, None

    except Exception as e:
        return None, None

# --- Универсальная функция для извлечения полей из сообщения ---
def extract_message_fields(message_text):
    """Извлекает поля из текста одного сообщения (IDEP, IARR, DEP, ARR и т.д.)."""
    fields = {}
    if not isinstance(message_text, str):
        return fields

    # Разделение строк по символам новой строки
    lines = re.split(r'[\n\r]+', message_text)
    current_field = None
    current_value = ""

    for line in lines:
        line = line.strip()
        if not line:
            continue
        # Проверяем, начинается ли строка с дефиса и трехбуквенного кода
        match = re.match(r'^-([A-Z]{3,})\s*(.*)', line)
        if match:
            # Сохраняем предыдущее поле
            if current_field:
                fields[current_field] = current_value.strip()
            # Начинаем новое поле
            current_field = match.group(1)
            current_value = match.group(2)
        else:
            # Продолжение значения предыдущего поля
            if current_field:
                current_value += " " + line
    # Сохраняем последнее поле
    if current_field:
        fields[current_field] = current_value.strip()

    return fields


def debug_log(message):
    """Функция для отладочного логгирования"""
    if DEBUG_PARSING:
        logger.debug(f"DEBUG: {message}")


def extract_flight_id_enhanced(text):
    """Улучшенное извлечение Flight ID"""
    if not isinstance(text, str):
        return None

    debug_log(f"Извлечение Flight ID из: {text[:100]}...")

    for pattern in SID_PATTERNS:
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            sid = match.group(1)
            debug_log(f"Найден SID: {sid} по паттерну: {pattern}")
            return sid

    debug_log("Flight ID не найден")
    return None


def extract_coordinates_enhanced(text):
    """Улучшенное извлечение координат"""
    if not isinstance(text, str):
        return None

    debug_log(f"Извлечение координат из: {text[:100]}...")

    for pattern in COORD_PATTERNS:
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            coords = match.group(1).strip()
            # Проверяем, что это похоже на координаты
            if len(coords) >= 5 and any(c.isdigit() for c in coords):
                debug_log(f"Найдены координаты: {coords} по паттерну: {pattern}")
                return coords

    debug_log("Координаты не найдены")
    return None


def handle_generic_shr_flights(row, sheet_name, source_info):
    """Обработка оставшихся SHR-записей общего формата"""
    main_info_text = None

    # Ищем любые SHR-сообщения
    for cell in row:
        if isinstance(cell, str) and ('SHR-' in cell or '-SHR' in cell or 'SHR-ZZZZ' in cell):
            main_info_text = cell
            break

    # Даже если нет SHR, пробуем обработать если есть данные
    if not main_info_text:
        # Собираем все текстовые данные из строки
        all_text = " ".join([str(cell) for cell in row if isinstance(cell, str)])
        if all_text and len(all_text) > 50:  # Минимальная длина для обработки
            main_info_text = all_text
        else:
            return None, True

    # Создаем запись
    flight_record = {}

    # Flight ID - ищем различные варианты
    sid_patterns = [
        r'SID[/\s]*(\d+)',
        r'REG[/\s]*([A-Z0-9]+)',
        r'([A-Z0-9]{5,})',  # Длинные коды как fallback
    ]

    for pattern in sid_patterns:
        sid_match = re.search(pattern, main_info_text)
        if sid_match:
            flight_record['flight_id'] = sid_match.group(1)
            break

    # Если не нашли ID, создаем из хэша
    if not flight_record.get('flight_id'):
        import hashlib
        text_hash = hashlib.md5(main_info_text.encode()).hexdigest()[:8]
        flight_record['flight_id'] = f"TEMP_{text_hash}"

    # UAV Type
    typ_match = re.search(r'TYP[/\s]*([A-Z0-9\s]+)', main_info_text)
    flight_record['uav_type'] = typ_match.group(1).strip() if typ_match else 'BLA'

    # Operator
    opr_match = re.search(r'OPR[/\s]*([^|\n\r]+)', main_info_text)
    if not opr_match:
        # Альтернативный поиск оператора
        opr_patterns = [
            r'OPR/([^|\n\r]+)',
            r'([А-ЯЁ][А-ЯЁ\s]+[А-ЯЁ])\s+[A-ZА-ЯЁ]',  # Русские ФИО
        ]
        for pattern in opr_patterns:
            opr_match = re.search(pattern, main_info_text)
            if opr_match:
                flight_record['operator'] = opr_match.group(1).strip()
                break
    else:
        flight_record['operator'] = opr_match.group(1).strip()

    # Purpose/RMK
    rmk_patterns = [
        r'RMK[/\s]*([^|\n\r]+)',
        r'ZONA\s+([A-Z0-9]+)',
        r'([A-Z]{2,4}\d+)',  # Коды типа MR123
    ]

    for pattern in rmk_patterns:
        rmk_match = re.search(pattern, main_info_text)
        if rmk_match:
            flight_record['purpose'] = rmk_match.group(1).strip()
            break

    # Координаты
    coord_match = re.search(r'DEP[/\s]*([0-9NSEWСВЮЗ\s]+)', main_info_text)
    dest_match = re.search(r'DEST[/\s]*([0-9NSEWСВЮЗ\s]+)', main_info_text)

    flight_record['departure_coords'] = coord_match.group(1).strip() if coord_match else 'GENERIC_PLACEHOLDER'
    flight_record['arrival_coords'] = dest_match.group(1).strip() if dest_match else flight_record['departure_coords']

    # Даты
    dof_match = re.search(r'DOF[/\s]*(\d{6})', main_info_text)
    if dof_match:
        date_str = dof_match.group(1)
        # Ищем время или ставим по умолчанию
        time_patterns = [r'ZZZZ(\d{4})', r'(\d{4})']
        for pattern in time_patterns:
            time_match = re.search(pattern, main_info_text)
            if time_match:
                time_str = time_match.group(1)
                flight_record['departure_datetime'] = parse_datetime(date_str, time_str)
                flight_record['arrival_datetime'] = parse_datetime(date_str, time_str)
                break

    # Region
    flight_record['region_name'] = sheet_name.strip() if sheet_name else 'GENERIC_REGION'
    flight_record['region_name_source'] = 'sheet_name_2024_generic'
    flight_record['source_info'] = source_info + '_generic_processed'
    flight_record['is_generic_placeholder'] = True

    # ГАРАНТИРОВАННО возвращаем запись, даже если данные неполные
    return [flight_record], False


# --- Парсинг 2024.xlsx ---
def parse_flight_data_from_row_2024(row, sheet_name, source_info=""):
    flights = []
    main_info_text = None
    dep_text = None
    arr_text = None

    # Ищем основную информацию о полете
    for i, cell in enumerate(row):
        if isinstance(cell, str) and '(SHR-' in cell:
            main_info_text = cell
            # Проверяем соседние ячейки на наличие DEP и ARR
            for offset in [1, -1, 2, -2, 3, -3]:
                neighbor_index = i + offset
                if 0 <= neighbor_index < len(row):
                    neighbor_cell = row[neighbor_index]
                    if isinstance(neighbor_cell, str):
                        if ('DEP' in neighbor_cell or 'ADEP' in neighbor_cell) and not dep_text:
                            dep_text = neighbor_cell
                            debug_log(f"Найдено DEP: {neighbor_cell[:100]}...")
                        elif ('ARR' in neighbor_cell or 'AARR' in neighbor_cell) and not arr_text:
                            arr_text = neighbor_cell
                            debug_log(f"Найдено ARR: {neighbor_cell[:100]}...")
            break

    if main_info_text:
        # --- Извлечение данных ---
        main_data = extract_message_fields(main_info_text)
        dep_data = extract_message_fields(dep_text) if dep_text else {}
        arr_data = extract_message_fields(arr_text) if arr_text else {}

        flight_record = {}

        # 1. Flight ID (SID) - Улучшенное извлечение
        flight_record['flight_id'] = extract_flight_id_enhanced(main_info_text)
        if not flight_record['flight_id']:
            # fallback к старому методу
            sid_match = re.search(r'SID[/\s]*(\d+)', main_info_text)
            if sid_match:
                flight_record['flight_id'] = sid_match.group(1)
            else:
                flight_record['flight_id'] = main_data.get('SID')

        if not flight_record['flight_id']:
            logger.warning(f"Пропущен полет в 2024.xlsx: отсутствует SID. Источник: {source_info}")
            return flights, True

        # 2. UAV Type (TYP)
        flight_record['uav_type'] = main_data.get('TYP', 'BLA')
        if flight_record['uav_type'] == 'BLA':
            typ_match = re.search(r'TYP[/\s]*(\w+)', main_info_text)
            if typ_match:
                flight_record['uav_type'] = typ_match.group(1)

        # 3. Operator (OPR)
        flight_record['operator'] = main_data.get('OPR')
        if not flight_record['operator']:
            opr_match = re.search(r'OPR[/\s]*([^|\n\r]+)', main_info_text)
            if opr_match:
                flight_record['operator'] = opr_match.group(1).strip()

        # 4. Purpose (RMK)
        flight_record['purpose'] = main_data.get('RMK')
        if not flight_record['purpose']:
            rmk_match = re.search(r'RMK[/\s]*([^|\n\r]+)', main_info_text)
            if rmk_match:
                flight_record['purpose'] = rmk_match.group(1).strip()

        # --- Координаты и время из DEP/ARR ---
        # DEP - Улучшенное извлечение
        flight_record['departure_coords'] = extract_coordinates_enhanced(dep_text) or \
                                            extract_coordinates_enhanced(main_info_text)

        # Ищем дату полета (DOF) в dep_data или в dep_text
        dep_dof = dep_data.get('DOF')
        if not dep_dof and dep_text:
            dof_match = re.search(r'DOF[/\s]*(\d{6})', dep_text)
            if dof_match:
                dep_dof = dof_match.group(1)

        # Ищем время взлета в dep_text
        dep_time_match = re.search(r'DEP-[^-]+-ZZZZ(\d{4})-', dep_text or '')
        dep_time = dep_time_match.group(1) if dep_time_match else None

        flight_record['departure_datetime'] = parse_datetime(dep_dof, dep_time) if dep_dof and dep_time else None

        # ARR - Улучшенное извлечение
        flight_record['arrival_coords'] = extract_coordinates_enhanced(arr_text) or \
                                          flight_record['departure_coords']

        # Ищем дату посадки (DOF) в arr_data или в arr_text
        arr_dof = arr_data.get('DOF')
        if not arr_dof and arr_text:
            dof_match = re.search(r'DOF[/\s]*(\d{6})', arr_text)
            if dof_match:
                arr_dof = dof_match.group(1)

        # Ищем время посадки в arr_text
        arr_time_match = re.search(r'ARR-[^-]+-ZZZZ(\d{4})-', arr_text or '')
        arr_time = arr_time_match.group(1) if arr_time_match else None

        flight_record['arrival_datetime'] = parse_datetime(arr_dof, arr_time) if arr_dof and arr_time else None

        # Duration - улучшенная версия с координатами
        if flight_record['departure_datetime'] and flight_record['arrival_datetime']:
            duration_seconds, duration_str = calculate_duration_enhanced(
                flight_record['departure_datetime'],
                flight_record['arrival_datetime'],
                flight_record.get('departure_coords'),
                flight_record.get('arrival_coords')
            )
            flight_record['duration_seconds'] = duration_seconds
            flight_record['duration'] = duration_str
        else:
            flight_record['duration_seconds'] = None
            flight_record['duration'] = None

        # --- Используем название листа как region_name ---
        flight_record['region_name'] = sheet_name.strip() if sheet_name else None
        flight_record['region_name_source'] = 'sheet_name_2024'
        flight_record['source_info'] = source_info

        flights.append(flight_record)

    # Fallback: обработка оставшихся SHR-записей
    if not flights:
        generic_flights, is_failed = handle_generic_shr_flights(row, sheet_name, source_info)
        if not is_failed:
            return generic_flights, False

    return flights, False


def process_excel_file_2024_only(filepath):
    logger.info(f"Начинаем обработку файла 2024.xlsx: {filepath}")
    successful_flights = []
    failed_flights_data = []
    filename = os.path.basename(filepath)

    try:
        excel_file = pd.ExcelFile(filepath, engine='openpyxl')
        sheet_names = excel_file.sheet_names
        logger.info(f"Найдено листов в 2024.xlsx: {len(sheet_names)}")

        for sheet_name in sheet_names:
            logger.debug(f"Обрабатываем лист: '{sheet_name}'")
            df_sheet = pd.read_excel(filepath, sheet_name=sheet_name, header=None, engine='openpyxl')

            for index, row in df_sheet.iterrows():
                source_info = f"{filename}:sheet_{sheet_name}:row_{index}"
                flights_in_row, is_failed = parse_flight_data_from_row_2024(row, sheet_name, source_info)

                if is_failed:
                    failed_info = {
                        'source_info': source_info,
                        'row_data': str([cell for cell in row if isinstance(cell, str)])[:500],
                        'error_type': 'missing_sid',
                        'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                    }
                    failed_flights_data.append(failed_info)
                elif flights_in_row:
                    successful_flights.extend(flights_in_row)

        logger.info(
            f"Файл 2024.xlsx обработан. Успешно: {len(successful_flights)}, Не обработано: {len(failed_flights_data)}")

        # Принудительная обработка оставшихся записей
        if failed_flights_data:
            logger.info(f"Принудительная обработка {len(failed_flights_data)} оставшихся записей...")
            additional_flights = []
            still_failed = []

            for failed_record in failed_flights_data:
                try:
                    row_data_str = failed_record.get('row_data', '')
                    if row_data_str and ('SHR' in row_data_str):
                        mock_row = [row_data_str]
                        source_info = failed_record.get('source_info', 'additional_processing')
                        flights, is_failed = handle_generic_shr_flights(mock_row, "Unknown", source_info)
                        if not is_failed and flights:
                            additional_flights.extend(flights)
                        else:
                            still_failed.append(failed_record)
                    else:
                        still_failed.append(failed_record)
                except Exception as e:
                    still_failed.append(failed_record)
                    continue

            if additional_flights:
                successful_flights.extend(additional_flights)
                logger.info(f"Дополнительно обработано: {len(additional_flights)} записей")

            failed_flights_data = still_failed

        logger.info(f"Итог: Успешно: {len(successful_flights)}, Не обработано: {len(failed_flights_data)}")
        return successful_flights, failed_flights_data

    except Exception as e:
        logger.error(f"Критическая ошибка при чтении или обработке файла 2024.xlsx {filepath}: {e}", exc_info=True)
        return [], []


# --- Подсчет общего количества SID ---
def count_total_sids_in_file(filepath):
    """Подсчитывает общее количество уникальных SID в 2024.xlsx."""
    total_sids = 0
    try:
        excel_file = pd.ExcelFile(filepath, engine='openpyxl')
        all_text = ""
        for sheet_name in excel_file.sheet_names:
            df_sheet = pd.read_excel(filepath, sheet_name=sheet_name, header=None, engine='openpyxl')
            all_text += ' '.join(df_sheet.astype(str).apply(lambda x: ' '.join(x), axis=1))

        sids_found = re.findall(r'SID[/\s]*(\d+)', all_text)
        total_sids = len(set(sids_found))
    except Exception as e:
        logger.error(f"Ошибка при подсчете SID в {filepath}: {e}")
    return total_sids