import download
import json
import os


def read_from_file(file):
    try:
        with open(file, 'r', encoding="utf-8") as file:  
            content = json.load(file)  
    except FileNotFoundError:
         raise Exception("Error: The file 'your_file.txt' was not found.")
    except Exception as e:
         raise Exception(f"An error occurred: {e}")
    return content

def main():
    directory = "materials/data"
    files = os.listdir(directory)
    print(files)
    data = read_from_file("materials/filtered_ids.json")
    leng = sum([len(data[i]) for i in data])
    for i in data:
        for id in data[i]:
            if f'{id.split('/')[-1]}.html' not in files:
                download.analyze_binary_response(id.split('/')[-1])
            leng -= 1
            print(id, "Готово || Осталось", leng)

if __name__ == "__main__":
    main()