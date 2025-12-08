import requests
import struct
import magic  # pip install python-magic or pip install python-magic-bin on Windows

def analyze_binary_response(id):
    cookies = {
        'JSESSIONID': '"187f46535e793d3fc572e40504983c47afb0918c13fed5c42f4148e7539d590c7ac1383b3ec5d5ec40e560f52d3cc2c8"',
    }
    
    url = "https://fedstat.ru/indicator/data.do?format=sdmx"
    
    # Your minimal parameters
    data = {
        #'title': 'Электровооруженность+труда+работников+промышленных+организаций+(2017,+киловатт-час,+значение+показателя+за+год)',
        'id': id
    }
    
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
        'Content-Type': 'application/x-www-form-urlencoded',
    }
    
    print("Downloading...")
    response = requests.post(url, data=data, headers=headers, cookies=cookies)
    if 'У вас нет учетной записи?' in response:
        with open(f'materials/fucckkk.txt', 'a') as f:
            f.write(id + '\n')
        return response.content
    if response.status_code == 200:
        # Save raw response
        with open(f'materials/data/{id}.html', 'wb') as f:
            f.write(response.content)
        return response.content
    else:
        print(f"❌ HTTP Error: {response.status_code}, {id}")
        return None


# session-cookie:"187ef5c343bf7342aaac6a5904983c4718860f6c96b6f94df66bf331258c0456c21da2c52e42cbaee94719117dec04bd"