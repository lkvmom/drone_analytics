# count_missing_dep_arr_v2.py

import pandas as pd
import re

def count_missing_dep_arr(file_path: str):
    """
    Считает количество SID, у которых отсутствует блок DEP или блок ARR.
    Учитывает структуру файла 2025.xlsx, где в одной ячейке могут быть
    несколько блоков, разделенные '|'.
    """
    # Читаем все листы Excel
    sheets = pd.read_excel(file_path, sheet_name=None, header=None)
    
    # Словари для хранения SID с блоками DEP/ARR
    sid_with_dep = set()
    sid_with_arr = set()
    
    for sheet_name, df in sheets.items():
        print(f"Обработка листа: {sheet_name}")
        
        # Заменяем NaN на пустые строки
        df = df.fillna("")
        
        lines = []
        for _, row in df.iterrows():
            # Объединяем ячейки строки, используя двойной пробел как разделитель
            # Это поможет отличить содержимое разных ячеек одной строки
            row_text = "  ".join(str(cell).strip() for cell in row if str(cell).strip())
            if row_text:
                lines.append(row_text)
        
        i = 0
        while i < len(lines):
            line = lines[i].strip()
            
            # Разделяем строку на логические блоки по символу '|'
            # Это важно для строк, где DEP и ARR находятся в одной ячейке
            logical_blocks = line.split('|')
            
            for block in logical_blocks:
                block = block.strip()
                if not block:
                    continue

                # Проверяем, является ли блок началом DEP
                if "-TITLE IDEP" in block:
                    # Найден начало блока DEP
                    block_lines = [block]
                    j = i + 1
                    # Собираем строки блока до следующего TITLE или до конца
                    while j < len(lines):
                        # Разделяем следующую строку на логические блоки
                        next_logical_blocks = lines[j].strip().split('|')
                        # Проверяем каждый под-блок
                        found_next_title = False
                        for next_block in next_logical_blocks:
                            next_block = next_block.strip()
                            if "-TITLE IDEP" in next_block or "-TITLE IARR" in next_block:
                                found_next_title = True
                                break
                        
                        if found_next_title:
                            break
                        
                        # Если следующая строка не содержит TITLE, добавляем все её под-блоки
                        block_lines.extend(next_logical_blocks)
                        j += 1
                    
                    # Извлекаем SID из блока DEP
                    dep_sid = None
                    for block_line in block_lines:
                        if block_line.startswith("-SID"):
                            # Разделяем по первому пробелу
                            parts = block_line[1:].split(None, 1)
                            if len(parts) >= 2:
                                dep_sid = parts[1].strip()
                                break
                    
                    if dep_sid:
                        sid_with_dep.add(dep_sid)
                    
                    # i будет увеличен на 1 в конце внешнего цикла
                    # Если мы собрали несколько строк, нужно перейти к j
                    # Но логика усложняется. Проще продолжить построчно.
                    # Пока оставим i += 1 в конце.
                    # i = j # Не будем менять i здесь, чтобы не пропустить другие блоки в той же строке
                    # Продолжаем обработку других logical_blocks в текущей строке

                # Проверяем, является ли блок началом ARR
                elif "-TITLE IARR" in block:
                    # Найден начало блока ARR
                    block_lines = [block]
                    j = i + 1
                    # Собираем строки блока до следующего TITLE или до конца
                    while j < len(lines):
                        # Разделяем следующую строку на логические блоки
                        next_logical_blocks = lines[j].strip().split('|')
                        # Проверяем каждый под-блок
                        found_next_title = False
                        for next_block in next_logical_blocks:
                            next_block = next_block.strip()
                            if "-TITLE IDEP" in next_block or "-TITLE IARR" in next_block:
                                found_next_title = True
                                break
                        
                        if found_next_title:
                            break
                        
                        # Если следующая строка не содержит TITLE, добавляем все её под-блоки
                        block_lines.extend(next_logical_blocks)
                        j += 1
                    
                    # Извлекаем SID из блока ARR
                    arr_sid = None
                    for block_line in block_lines:
                        if block_line.startswith("-SID"):
                            # Разделяем по первому пробелу
                            parts = block_line[1:].split(None, 1)
                            if len(parts) >= 2:
                                arr_sid = parts[1].strip()
                                break
                    
                    if arr_sid:
                        sid_with_arr.add(arr_sid)
                    
                    # i = j # То же, что и выше

            i += 1
    
    # --- Новый подход: Используем регулярные выражения для поиска всех SID ---
    # Это более надежный способ найти все SID, независимо от структуры.
    print("\n--- Альтернативный подход: поиск всех SID и блоков ---")
    all_text = "\n".join(lines)
    
    # Найдем все уникальные SID
    all_sids_set = set(re.findall(r'-SID\s+(\d+)', all_text))
    print(f"Всего уникальных SID (поиск по всему тексту): {len(all_sids_set)}")

    # Найдем SID, у которых есть блок DEP (-TITLE IDEP)
    dep_sids_set = set(re.findall(r'-TITLE\s+IDEP.*?-SID\s+(\d+)', all_text, re.DOTALL))
    print(f"SID с блоком DEP (-TITLE IDEP): {len(dep_sids_set)}")

    # Найдем SID, у которых есть блок ARR (-TITLE IARR)
    arr_sids_set = set(re.findall(r'-TITLE\s+IARR.*?-SID\s+(\d+)', all_text, re.DOTALL))
    print(f"SID с блоком ARR (-TITLE IARR): {len(arr_sids_set)}")

    # Рассчитываем различия
    sids_without_dep_v2 = all_sids_set - dep_sids_set
    sids_without_arr_v2 = all_sids_set - arr_sids_set
    sids_without_both_v2 = all_sids_set - (dep_sids_set | arr_sids_set)

    print("\n=== Результаты (альтернативный подход) ===")
    print(f"Всего уникальных SID: {len(all_sids_set)}")
    print(f"SID без блока DEP: {len(sids_without_dep_v2)}")
    print(f"SID без блока ARR: {len(sids_without_arr_v2)}")
    print(f"SID без блока DEP и без блока ARR: {len(sids_without_both_v2)}")


    # --- Старый подход (для сравнения, если бы он работал) ---
    # Подсчитываем общее количество уникальных SID
    # all_sids = sid_with_dep | sid_with_arr
    # total_sids = len(all_sids)
    
    # # Подсчитываем SID без DEP и без ARR
    # sids_without_dep = all_sids - sid_with_dep
    # sids_without_arr = all_sids - sid_with_arr
    # sids_without_both = all_sids - (sid_with_dep | sid_with_arr)
    
    # print("\n=== Результаты (оригинальный подход) ===")
    # print(f"Всего уникальных SID: {total_sids}")
    # print(f"SID без блока DEP: {len(sids_without_dep)}")
    # print(f"SID без блока ARR: {len(sids_without_arr)}")
    # print(f"SID без блока DEP и без блока ARR: {len(sids_without_both)}")

if __name__ == "__main__":
    file_path = "data/raw/2025.xlsx" # Убедись, что путь правильный
    count_missing_dep_arr(file_path)
