import convert
import os
from bs4 import BeautifulSoup
import lxml
from main_download import read_from_file

def main():
    data = {}
    files = os.listdir('materials/data')
    
    for file in files:
        try:
            tempor = convert.simple_extract(f'materials/data/{file}')
            # print(tempor)
            keys = tempor[file]
            data[keys] = []
            print('First')
            
            # Add static fields
            data[keys] += [
                tempor['Ведомство'], 
                tempor['Показатель'], 
                tempor['id'], 
                tempor['Единицы измерения']
            ]
            print('Second')
            
            # Add year data - check for string keys
            for year in range(2000, 2030):
                year_str = str(year)
                # Check if year exists as string key in tempor
                data[keys].append(tempor.get(year_str))
            print('third')
        except Exception as e:
            print(file, e)
            with open(f'materials/fucckkk.txt', 'a') as f:
                f.write(file + '\n')
            continue
        # print(data[file])
    return data

if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"Error: {e}")