from bs4 import BeautifulSoup
import lxml
from main_download import read_from_file
import os

def read_file(file):
    with open(file, "r", encoding="utf-8") as f:
        content = f.read()
    return content

def simple_extract(file):
    # Read the file
    content = read_file(file)
    
    # Parse as XML
    soup = BeautifulSoup(content, 'xml')

    obs_elements = soup.find_all('generic:Obs')
    result = []
    
    # Значение и время
    for obs in obs_elements:
        value = obs.find('generic:ObsValue').get('value', 'N/A')
        time = obs.find('generic:Time').text
        result.append([value.replace(',', '.'), time])
    
    # Измерение
    obs_elements = soup.find_all('generic:Attributes')
    measure = set()
    for obs in obs_elements:
        value = obs.find('generic:Value').get('value', 'N/A')
        measure.add(value)

    # Индикатор
    obs_list = soup.find_all('Description')
    for obs in obs_list:
        indicator = obs.find('Indicator')
        if indicator:
            id = indicator.get('id', 'N/A')
            name = indicator.get('name', 'N/A')
            break

    # Ведомство
    vedomstv = read_from_file("materials/filtered_ids.json")
    ved = 'N/A'
    for i in vedomstv:
        if ved == 'N/A':
            for vd in vedomstv[i]:
                if vd == f'/indicator/{id}':
                    ved = i
                    break

    # Save results
    print(f"{id}: Extracted {len(result)} values")
    year_data = {'Ведомство': ved, 'Показатель': name, 'id': id, 'Единицы измерения': measure.pop()}
    for key in result:
        if key[1] not in year_data:
            year_data[key[1]] = round(float(key[0]), 2)
        else:
            year_data[key[1]] += round(float(key[0]), 2)
    if year_data['Единицы измерения'] == "процент":
        for i in year_data:
            if i.isdigit():
                year_data[i] /= len(result)
    return year_data

def collect():
    pass

def save(result):
    with open('materials/values.tsv', 'a', encoding='utf-8') as f:
        for row in result:
            f.write(f"{row}\n")

def main():
    data = {}
    files = os.listdir('materials/data')
    save_data = ['Ведомство', 'Показатель', 'id', 'Единицы измерения'] + [str(i) for i in range(2000, 2030)]
    completed = read_file('materials/completed.txt').split('\n')
    if completed == '':
        save([('\t').join(save_data)])
    for file in files:
        if file not in completed:
            try:
                tempor = simple_extract(f'materials/data/{file}')
                keys = file.split('.')[0]
                data[keys] = []
                
                # Add static fields
                data[keys] += [
                    tempor['Ведомство'], 
                    tempor['Показатель'], 
                    tempor['id'], 
                    tempor['Единицы измерения']
                ]
                
                # Add year data - check for string keys
                for year in range(2000, 2030):
                    year_str = str(year)
                    # Check if year exists as string key in tempor
                    data[keys].append(str(tempor[year_str]) if year_str in tempor else '0')
                
                save(['\t'.join(data[keys])])
                with open(f'materials/completed.txt', 'a') as f:
                    f.write(f'{file}\n')
            except Exception as e:
                print(file, e)
                with open(f'materials/fucckkk.txt', 'a') as f:
                    f.write(file + '\n')
                continue
        
    return data

if __name__ == "__main__":
    #print(simple_extract('34559.html'))
    #main()
    #print(simple_extract('34559.html'))
    save_data = ['Ведомство', 'Показатель', 'id', 'Единицы измерения'] + [str(i) for i in range(2000, 2030)]
    save([('\t').join(save_data)])