
import json

def filter(data):
    """Фильтрация данных по году"""
    data_res = {}
    all_m = {}
    mistakes = []
    for row in data:
        if row[1] in all_m:
            all_m[row[1]] += 1
        else:
            all_m[row[1]] = 1
        if len(row) == 7 or len(row) == 6:  # Проверяем, что строка содержит достаточно колонок
            try:
                # Преобразуем год начала и год окончания в числа
                # Учитываем, что год может быть пустым или некорректным
                start_year_str = row[3].strip() if row[3] else ''
                end_year_str = row[4].strip() if row[4] else ''
                
                if start_year_str.isdigit() and end_year_str.isdigit():
                    start_year = int(start_year_str)
                    end_year = int(end_year_str)
                    
                    # Фильтруем по условиям: начало <= 2021 и конец >= 2024
                    if start_year <= 2021 and end_year >= 2024 and row[-1] != '#':
                        if row[1] in data_res:
                            data_res[row[1]].append(row[-1])
                        else:
                            data_res[row[1]] = [row[-1]]
            except (ValueError, IndexError):
                print(row)
                continue
        else:
            mistakes.append(row)
    data_res_f = data_res.copy()
    save_to_file(all_m, 'materials/ministry.json')
    print('All ministries', len([i for i in all_m if all_m[i] >= 10]))
    print('Data res len', len(data_res))
    save_to_file(mistakes, 'materials/mistakes.json')
    
    for i in data_res:
        if len(data_res[i]) < 10:
            data_res_f.pop(i)
        elif len(data_res[i]) > 30:
            data_res_f[i] = data_res[i][:30]
    print('Min left', len(data_res_f))
    print(len(set(all_m)))
    return data_res_f
    

def read_from_file(file):
    try:
        with open(file, "r", encoding='utf-8') as f:
            content = f.read()
            return content     
    except FileNotFoundError:
        raise Exception(f"Ошибка: Файл '{file}' не найден.")
    except Exception as e:
        raise Exception(f"Произошла ошибка при чтении файла: {e}")

def save_to_file(data, file):
    try:
        # Сохранение в файл
        with open(file, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=4)
    except Exception as e:
        print(f"Failed to save to file: {e}")

def main():
    data = [i.split('\t') for i in read_from_file("materials/ids.txt").split('\n')]
    data_f = filter(data)
    save_to_file(data_f, "materials/filtered_ids.json")
    return data

if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"Error: {e}")