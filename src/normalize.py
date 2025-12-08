import pandas as pd
import numpy as np
import os
import sys

def normalize_preserve_format(df):
    """
    Нормализует датасет в длинный формат, сохраняя оригинальные значения
    и формат данных (нули остаются нулями, не заменяются на NaN)
    """
    # Находим годовые колонки
    year_cols = []
    for col in df.columns:
        col_str = str(col).strip()
        if col_str.isdigit() and len(col_str) == 4:
            try:
                year = int(col_str)
                if 1900 <= year <= 2100:
                    year_cols.append(col)
            except:
                continue
    
    if not year_cols:
        # Второй вариант поиска - если годы не как строки
        for col in df.columns:
            try:
                year = int(float(col)) if '.' in str(col) else int(col)
                if 1900 <= year <= 2100:
                    year_cols.append(col)
            except:
                continue
    
    if not year_cols:
        raise ValueError("Не найдены колонки с годами!")
    
    # Мета-колонки
    meta_cols = [col for col in df.columns if col not in year_cols]
    
    # Сохраняем оригинальные типы данных для годовых колонок
    original_dtypes = {}
    for col in year_cols:
        original_dtypes[col] = df[col].dtype
    
    # Расплавляем датасет
    df_long = pd.melt(
        df,
        id_vars=meta_cols,
        value_vars=year_cols,
        var_name='Год',
        value_name='Значение'
    )
    
    # Конвертируем год в число, но сохраняем как строку для точного соответствия
    df_long['Год'] = df_long['Год'].astype(str).str.strip()
    
    # ВОССТАНАВЛИВАЕМ исходный формат - не заменяем нули на NaN!
    # Оставляем все значения как есть, включая нули и пустые строки
    
    # Сортируем аналогично исходному порядку
    df_long = df_long.sort_values(by=meta_cols + ['Год']).reset_index(drop=True)
    
    return df_long, meta_cols

def process_csv_preserve_zeros(input_file, output_file=None):
    """
    Обрабатывает CSV файл, сохраняя исходный формат данных
    """
    # Определяем выходной файл
    if output_file is None:
        name, ext = os.path.splitext(input_file)
        output_file = f"{name}_нормализованный{ext}"
    
    # Автоматическое определение параметров CSV
    print(f"Чтение файла: {input_file}")
    
    # Пробуем разные кодировки
    encodings = ['utf-8-sig', 'utf-8', 'cp1251', 'windows-1251', 'iso-8859-1']
    delimiter = None
    
    for encoding in encodings:
        try:
            # Пытаемся определить разделитель
            with open(input_file, 'r', encoding=encoding, newline='') as f:
                first_line = f.readline()
            
            # Пробуем разные разделители
            delimiters = ['\t', ';', ',']
            delimiter_counts = {}
            
            for delim in delimiters:
                delimiter_counts[delim] = first_line.count(delim)
            
            # Выбираем разделитель с максимальным количеством
            detected_delimiter = max(delimiter_counts, key=delimiter_counts.get)
            
            if delimiter_counts[detected_delimiter] > 0:
                delimiter = detected_delimiter
                print(f"Определены параметры: кодировка={encoding}, разделитель='{delimiter}'")
                
                # Читаем файл
                df = pd.read_csv(
                    input_file, 
                    encoding=encoding, 
                    delimiter=delimiter,
                    dtype=str  # Читаем все как строки для сохранения точного формата
                )
                
                # Преобразуем числовые колонки (кроме годов) обратно
                # Но годовые колонки оставляем как строки для точного соответствия
                break
                
        except UnicodeDecodeError:
            continue
        except Exception as e:
            print(f"Ошибка с кодировкой {encoding}: {e}")
            continue
    else:
        # Если не определили, пробуем стандартные параметры
        try:
            df = pd.read_csv(input_file, dtype=str)
            delimiter = ','
            print("Используются параметры по умолчанию")
        except Exception as e:
            print(f"Не удалось прочитать файл: {e}")
            return False
    
    print(f"Успешно прочитано. Размер: {df.shape}")
    print(f"Колонки: {list(df.columns)}")
    
    # Нормализуем с сохранением формата
    try:
        df_normalized, meta_cols = normalize_preserve_format(df)
    except ValueError as e:
        print(f"Ошибка нормализации: {e}")
        return False
    
    print(f"Нормализовано. Новый размер: {df_normalized.shape}")
    
    # Восстанавливаем точный порядок колонок
    column_order = meta_cols + ['Год', 'Значение']
    df_normalized = df_normalized[column_order]
    
    # Сохраняем в CSV с теми же параметрами
    try:
        # Определяем разделитель для записи (такой же как при чтении)
        output_delimiter = delimiter if delimiter else '\t'
        
        # Сохраняем с сохранением оригинального формата
        df_normalized.to_csv(
            output_file, 
            index=False, 
            encoding='utf-8-sig',
            sep=output_delimiter
        )
        
        print(f"\nФайл успешно сохранен: {output_file}")
        print(f"Разделитель: '{output_delimiter}'")
        
    except Exception as e:
        print(f"Ошибка при сохранении: {e}")
        # Пробуем сохранить с разделителем табуляции
        try:
            df_normalized.to_csv(
                output_file, 
                index=False, 
                encoding='utf-8-sig',
                sep='\t'
            )
            print(f"Файл сохранен с разделителем табуляции: {output_file}")
        except Exception as e2:
            print(f"Критическая ошибка: {e2}")
            return False
    
    # Показываем статистику
    print("\n" + "="*60)
    print("СТАТИСТИКА ОБРАБОТКИ:")
    print("="*60)
    print(f"Всего строк в исходном файле: {len(df)}")
    print(f"Всего строк в нормализованном файле: {len(df_normalized)}")
    print(f"Коэффициент нормализации: {len(df_normalized)/len(df):.1f}x")
    
    # Анализ значений
    print("\nАнализ значений в колонке 'Значение':")
    
    # Считаем разные типы значений
    value_counts = {
        'Всего значений': len(df_normalized),
        'Пустые строки': (df_normalized['Значение'] == '').sum(),
        'Только пробелы': df_normalized['Значение'].apply(lambda x: isinstance(x, str) and x.strip() == '').sum(),
        'Значения "0"': (df_normalized['Значение'] == '0').sum(),
        'Значения "0.0"': (df_normalized['Значение'] == '0.0').sum(),
    }
    
    for key, value in value_counts.items():
        print(f"  {key}: {value} ({value/len(df_normalized)*100:.1f}%)")
    
    # Показываем пример данных
    print("\nПример данных (первые 5 строк):")
    print(df_normalized.head().to_string(index=False))
    
    # Показываем распределение по годам
    print("\nРаспределение данных по годам:")
    year_counts = df_normalized['Год'].value_counts().sort_index()
    for year, count in year_counts.items():
        print(f"  {year}: {count} строк")
    
    return True

def main():
    """
    Основная функция
    """
    print("="*70)
    print("НОРМАЛИЗАЦИЯ CSV С СОХРАНЕНИЕМ ИСХОДНОГО ФОРМАТА ДАННЫХ")
    print("="*70)
    
    # Получаем пути к файлам
    if len(sys.argv) >= 2:
        input_file = sys.argv[1]
        output_file = sys.argv[2] if len(sys.argv) >= 3 else None
    else:
        input_file = input("Введите путь к исходному CSV файлу: ").strip(' "\'')
        
        if not input_file:
            print("Ошибка: не указан входной файл!")
            sys.exit(1)
        
        default_output = os.path.splitext(input_file)[0] + "_нормализованный" + os.path.splitext(input_file)[1]
        output_prompt = f"Введите путь для выходного файла [по умолчанию: {default_output}]: "
        output_file = input(output_prompt).strip(' "\'')
        
        if not output_file:
            output_file = default_output
    
    # Проверяем существование входного файла
    if not os.path.exists(input_file):
        print(f"Ошибка: файл '{input_file}' не найден!")
        sys.exit(1)
    
    # Обрабатываем файл
    success = process_csv_preserve_zeros(input_file, output_file)
    
    if success:
        print("\n" + "="*70)
        print("ОБРАБОТКА УСПЕШНО ЗАВЕРШЕНА!")
        print(f"Результат сохранен в: {os.path.abspath(output_file)}")
        print("="*70)
    else:
        print("\n" + "="*70)
        print("ОБРАБОТКА ЗАВЕРШИЛАСЬ С ОШИБКОЙ!")
        print("="*70)
        sys.exit(1)

# Альтернативный простой вариант
def quick_normalize(input_file, output_file=None):
    """
    Быстрая нормализация без лишних проверок
    """
    if output_file is None:
        name, ext = os.path.splitext(input_file)
        output_file = f"{name}_нормализованный{ext}"
    
    # Читаем как есть (все строки)
    df = pd.read_csv(input_file, dtype=str, sep=None, engine='python')
    
    # Находим годовые колонки
    year_cols = [col for col in df.columns if str(col).strip().isdigit() and 1900 <= int(str(col).strip()) <= 2100]
    
    if not year_cols:
        # Пробуем другой вариант
        year_cols = []
        for col in df.columns:
            try:
                # Пробуем преобразовать в число, убирая возможные точки
                col_clean = str(col).replace('.', '').strip()
                if col_clean.isdigit() and 1900 <= int(col_clean) <= 2100:
                    year_cols.append(col)
            except:
                continue
    
    if not year_cols:
        raise ValueError(f"Не найдены годовые колонки в файле {input_file}")
    
    # Мета-колонки
    meta_cols = [col for col in df.columns if col not in year_cols]
    
    # Нормализуем
    df_long = pd.melt(
        df,
        id_vars=meta_cols,
        value_vars=year_cols,
        var_name='Год',
        value_name='Значение'
    )
    
    # Сохраняем оригинальные значения (не преобразуем типы)
    # Год оставляем как строку
    df_long['Год'] = df_long['Год'].astype(str)
    
    # Значение оставляем как есть
    df_long['Значение'] = df_long['Значение'].astype(str)
    
    # Сохраняем
    df_long.to_csv(output_file, index=False, sep='\t', encoding='utf-8-sig')
    
    return df_long

if __name__ == "__main__":
    #main()
    
    # Для быстрого использования:
    quick_normalize('materials/values.csv', 'materials/values_normalized.csv')