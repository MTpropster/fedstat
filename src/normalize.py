import pandas as pd
import numpy as np
import os
import sys

def normalize_by_indicator_id(df):
    """
    Нормализует каждый показатель (по id) в диапазон [0, 1]
    """
    # Находим годовые колонки
    year_cols = []
    for col in df.columns:
        col_str = str(col).strip()
        if col_str.isdigit() and 2000 <= int(col_str) <= 2030:
            year_cols.append(col)
    
    print(f"Годовые колонки: {year_cols}")
    
    # Создаем копию для результата
    df_norm = df.copy()
    
    # Для числовых операций конвертируем в float
    for col in year_cols:
        df_norm[col] = pd.to_numeric(df_norm[col], errors='coerce')
    
    # ГРУППИРУЕМ по id (каждый показатель отдельно)
    if 'id' in df.columns:
        # Для каждого уникального id
        for indicator_id in df['id'].unique():
            # Находим индексы строк с этим id
            mask = df['id'] == indicator_id
            idx = df[mask].index
            
            if len(idx) == 0:
                continue
            
            # Собираем ВСЕ значения этого показателя за все годы
            all_values = []
            for col in year_cols:
                values = df_norm.loc[idx, col].values
                all_values.extend(values)
            
            # Конвертируем в массив и убираем NaN
            all_values = np.array(all_values)
            valid_mask = ~np.isnan(all_values)
            valid_values = all_values[valid_mask]
            
            if len(valid_values) == 0:
                continue
            
            # Находим min и max
            min_val = valid_values.min()
            max_val = valid_values.max()
            
            print(f"\nПоказатель ID {indicator_id}:")
            print(f"  Min: {min_val}, Max: {max_val}")
            print(f"  Количество валидных значений: {len(valid_values)}")
            
            # Если разница очень маленькая или 0
            if abs(max_val - min_val) < 1e-10:
                # Все значения одинаковые
                if min_val == 0:
                    # Если все нули - оставляем нули
                    for col in year_cols:
                        df_norm.loc[idx, col] = 0.0
                else:
                    # Если все одинаковые не-нули - ставим 0.5
                    for col in year_cols:
                        df_norm.loc[idx, col] = 0.5
            else:
                # Нормализуем каждое значение
                for col in year_cols:
                    values = df_norm.loc[idx, col].values.copy()
                    
                    # Заменяем NaN на 0 перед нормализацией
                    nan_mask = np.isnan(values)
                    values[nan_mask] = min_val  # заменяем на min для нормализации в 0
                    
                    # Нормализуем
                    normalized = (values - min_val) / (max_val - min_val)
                    
                    # Восстанавливаем NaN
                    normalized[nan_mask] = 0.0
                    
                    # Записываем обратно
                    df_norm.loc[idx, col] = normalized
    
    return df_norm

def process_and_normalize(input_file, output_file=None):
    """
    Основная функция обработки
    """
    if output_file is None:
        output_file = input_file.replace('.csv', '_normalized_0_1.csv')
    
    # Читаем с табуляцией как разделителем
    df = pd.read_csv(input_file, sep='\t', encoding='utf-8-sig')
    
    print("Исходные данные:")
    print(df.head())
    
    # Нормализуем
    df_norm = normalize_by_indicator_id(df)
    
    # Сохраняем
    df_norm.to_csv(output_file, sep='\t', index=False, encoding='utf-8-sig')
    
    print(f"\nРезультат сохранен в: {output_file}")
    
    # Показываем пример для понимания
    print("\nПример нормализации:")
    for idx in range(min(5, len(df))):
        indicator = df.loc[idx, 'Показатель']
        indicator_id = df.loc[idx, 'id']
        
        # Берем несколько годов для демонстрации
        years_to_show = ['2000', '2010', '2015', '2020', '2024']
        
        print(f"\n{indicator} (id: {indicator_id}):")
        for year in years_to_show:
            if year in df.columns:
                orig = df.loc[idx, year]
                norm = df_norm.loc[idx, year]
                print(f"  {year}: {orig} -> {norm:.6f}")
    
    return df_norm

# ВАРИАНТ 2: Нормализация по всему показателю (все строки с одинаковым названием)
def normalize_by_indicator_name(df):
    """
    Нормализует по названию показателя (Показатель)
    """
    # Находим годовые колонки
    year_cols = [col for col in df.columns 
                if str(col).strip().isdigit() and 2000 <= int(col) <= 2030]
    
    df_norm = df.copy()
    
    # Для каждого уникального названия показателя
    for indicator_name in df['Показатель'].unique():
        # Все строки с этим названием показателя
        mask = df['Показатель'] == indicator_name
        idx = df[mask].index
        
        # Собираем все значения
        all_values = []
        for col in year_cols:
            values = pd.to_numeric(df.loc[idx, col], errors='coerce').values
            all_values.extend(values)
        
        # В массив numpy
        all_values = np.array(all_values)
        valid_values = all_values[~np.isnan(all_values)]
        
        if len(valid_values) == 0:
            continue
        
        min_val = valid_values.min()
        max_val = valid_values.max()
        
        print(f"\nПоказатель: {indicator_name}")
        print(f"  Min: {min_val:.2f}, Max: {max_val:.2f}")
        
        if abs(max_val - min_val) < 1e-10:
            # Все значения одинаковые
            if min_val == 0:
                norm_value = 0.0
            else:
                norm_value = 0.5
            for col in year_cols:
                df_norm.loc[idx, col] = norm_value
        else:
            # Нормализуем
            for col in year_cols:
                values = pd.to_numeric(df.loc[idx, col], errors='coerce').values
                nan_mask = np.isnan(values)
                
                # Заменяем NaN на min_val
                values[nan_mask] = min_val
                
                # Нормализуем
                normalized = (values - min_val) / (max_val - min_val)
                
                # Восстанавливаем NaN
                normalized[nan_mask] = 0.0
                
                # Записываем
                df_norm.loc[idx, col] = normalized
    
    return df_norm

# ВАРИАНТ 3: Самый простой - нормализация каждой строки отдельно
def normalize_each_row(df):
    """
    Нормализует каждую строку отдельно (каждый показатель в каждой строке)
    """
    # Находим годовые колонки
    year_cols = [col for col in df.columns 
                if str(col).strip().isdigit() and 2000 <= int(col) <= 2030]
    
    df_norm = df.copy()
    
    for idx, row in df.iterrows():
        # Значения в этой строке
        values = []
        for col in year_cols:
            try:
                val = float(row[col])
                values.append(val)
            except:
                values.append(np.nan)
        
        values = np.array(values)
        valid_mask = ~np.isnan(values)
        
        if np.any(valid_mask):
            valid_values = values[valid_mask]
            min_val = valid_values.min()
            max_val = valid_values.max()
            
            if abs(max_val - min_val) < 1e-10:
                # Все одинаковые
                if min_val == 0:
                    normalized = np.zeros_like(values)
                else:
                    normalized = np.full_like(values, 0.5)
            else:
                # Нормализуем
                normalized = (values - min_val) / (max_val - min_val)
                normalized[~valid_mask] = 0.0
            
            # Записываем
            for i, col in enumerate(year_cols):
                df_norm.at[idx, col] = normalized[i]
    
    return df_norm

if __name__ == "__main__":
    print("=" * 80)
    print("НОРМАЛИЗАЦИЯ ПОКАЗАТЕЛЕЙ В [0, 1]")
    print("=" * 80)
    
    if len(sys.argv) < 2:
        print("Использование: python script.py <input.csv> [method]")
        print("Методы: 1 - по id, 2 - по названию, 3 - по строкам")
        sys.exit(1)
    
    input_file = sys.argv[1]
    method = int(sys.argv[2]) if len(sys.argv) > 2 else 1
    
    if not os.path.exists(input_file):
        print(f"Файл не найден: {input_file}")
        sys.exit(1)
    
    # Читаем
    df = pd.read_csv(input_file, sep='\t', encoding='utf-8-sig')
    
    # Выбираем метод
    if method == 1:
        print("Метод: Нормализация по ID показателя")
        df_norm = normalize_by_indicator_id(df)
        output_file = input_file.replace('.csv', '_norm_by_id.csv')
    elif method == 2:
        print("Метод: Нормализация по названию показателя")
        df_norm = normalize_by_indicator_name(df)
        output_file = input_file.replace('.csv', '_norm_by_name.csv')
    else:
        print("Метод: Нормализация каждой строки отдельно")
        df_norm = normalize_each_row(df)
        output_file = input_file.replace('.csv', '_norm_by_row.csv')
    
    # Сохраняем
    df_norm.to_csv(output_file, sep='\t', index=False, encoding='utf-8-sig')
    
    print(f"\nРезультат сохранен в: {output_file}")
    
    # Показываем различия
    print("\nСравнение исходных и нормализованных значений:")
    print("-" * 80)
    
    for idx in range(min(3, len(df))):
        print(f"\nСтрока {idx + 1}: {df.loc[idx, 'Показатель']}")
        print(f"{'Год':<6} {'Исходное':<20} {'Нормализованное':<20}")
        print("-" * 50)
        
        for year in ['2000', '2005', '2010', '2015', '2020', '2024']:
            if year in df.columns:
                orig = df.loc[idx, year]
                norm = df_norm.loc[idx, year]
                print(f"{year:<6} {str(orig):<20} {norm:<20.6f}")