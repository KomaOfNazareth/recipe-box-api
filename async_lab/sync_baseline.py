import time
import httpx

urls = [
    "http://127.0.0.1:5001/nutrition/eggs",
    "http://127.0.0.1:5001/nutrition/rice",
    "http://127.0.0.1:5001/nutrition/apples",
    "http://127.0.0.1:5001/nutrition/beans",
    "http://127.0.0.1:5001/nutrition/oats",
]

with httpx.Client() as client:
    start = time.perf_counter()

    for url in urls:
        response = client.get(url)
        response.raise_for_status()

    elapsed = time.perf_counter() - start

print(f"{len(urls)} sequential calls: {elapsed:.3f} seconds")