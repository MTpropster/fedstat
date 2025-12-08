#!/usr/bin/env python3
"""
librarian.py - Library management script
Checks environment, installs specified libraries, lists installed packages,
and saves them to requirements.txt
"""

from bs4 import BeautifulSoup
import requests
import sys
import time
import cProfile, pstats, io


def beatify(html):
    # 2. Parse the HTML content with Beautiful Soup
    soup = BeautifulSoup(html, 'html.parser')
    # Get the page title
    title = soup.title.string
    quotes = [i.text for i in soup.find_all('label') if "That page can't be found." in i.text]
    if quotes:
        raise Exception("No such page")

    # Find all quotes and their authors
    quotes = soup.select('div[id*="indicator"][class*="publ_item"]')

    if not quotes:
        raise Exception("No such field")
    result = []

    for quote in quotes:
        res = []
        info = quote.find_all('a')
        dates = quote.find_all('span')
        if quote.text.strip():
            for i in info:
                res.append(i.text.strip())
            for i in dates:
                res.append(i.text.strip())
        # Или пытаемся найти ссылку внутри quote
        link = quote.find('a', href=True)
        if link:
            res.append(link['href'].strip())
        result.append(res)
    return result

def get_web_request(url):
    headers = {
        # Crucial: A legitimate User-Agent is mandatory
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        
        # Accept headers that browsers send
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7',
        'Accept-Language': 'en-US,en;q=0.9',
        'Accept-Encoding': 'gzip, deflate, br',
        
        # Security headers
        'Sec-Ch-Ua': '"Not_A Brand";v="8", "Chromium";v="120", "Google Chrome";v="120"',
        'Sec-Ch-Ua-Mobile': '?0',
        'Sec-Ch-Ua-Platform': '"Windows"',
        'Sec-Fetch-Dest': 'document',
        'Sec-Fetch-Mode': 'navigate',
        'Sec-Fetch-Site': 'none',
        'Sec-Fetch-User': '?1',
        
        # Connection headers
        'Connection': 'keep-alive',
        'Upgrade-Insecure-Requests': '1',
        'Cache-Control': 'max-age=0',
        
        # Referrer (optional but helpful)
        'Referer': 'https://www.google.com/',
        
        # DNT (Do Not Track)
        'DNT': '1',
    }
    r = requests.get(url, headers=headers)
    r.raise_for_status()
    return r.text

def save_to_file(data, file):
    try:
        with open(file, "w", encoding="utf-8") as f:
            f.write('\n'.join(['\t'.join(i) for i in data]))
        print(f"Data saved to {file}")
    except Exception as e:
        print(f"Failed to save to file: {e}")

def read_from_file(file):
    try:
        with open(file, "r") as file:
            content = file.read()
    except FileNotFoundError:
         raise Exception("Error: The file 'your_file.txt' was not found.")
    except Exception as e:
         raise Exception(f"An error occurred: {e}")
    return content

def sleeping_beauty():
    time.sleep(5)

def stats_to_string(stats_obj):
    """Convert stats object to string"""
    # Create a StringIO object to capture output
    stream = io.StringIO()
    
    # Redirect stats output to the string stream
    stats_obj.stream = stream
    stats_obj.print_stats(5)
    
    # Get the string value
    return stream.getvalue()

def main():
    html_data = get_web_request(f'https://fedstat.ru/indicators/')
    save_to_file(html_data, "materials/web.html")
    # sleeping_beauty()
    # html_data = read_from_file("materials/web.html")
    save_to_file(beatify(html_data), "materials/ids.txt")
    

if __name__ == "__main__":
    try:
        # Profile the main function
        profiler = cProfile.Profile()
        profiler.enable()

        main()
        profiler.disable()
        
        # Print stats to console
        stats = pstats.Stats(profiler)
        save_to_file(stats_to_string(stats.strip_dirs().sort_stats('cumulative')), "pstats-cumulative.txt")
    except Exception as e:
        print(f"Error: {e}")