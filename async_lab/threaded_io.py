import time
import httpx

from concurrent.futures import ThreadPoolExecutor

def fetch_one(url):
    with httpx.Client() as client:
        response = client.get(url)
        response.raise_for_status()
        return response.status_code

urls = [
    "http://127.0.0.1:5001/nutrition/eggs",
    "http://127.0.0.1:5001/nutrition/rice",
    "http://127.0.0.1:5001/nutrition/apples",
    "http://127.0.0.1:5001/nutrition/beans",
    "http://127.0.0.1:5001/nutrition/oats",
]

with ThreadPoolExecutor(max_workers=len(urls)) as executor:
    start = time.perf_counter()
    
    futures = [
        executor.submit(fetch_one, url) for url in urls
    ]
    
    for future in futures:
        future.result()
        
    elapsed = time.perf_counter() - start

print(f"{len(urls)} threaded calls: {elapsed:.3f} seconds")