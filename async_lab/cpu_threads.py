import time
from concurrent.futures import ThreadPoolExecutor

def count_items(iterations):
    total = 0
    for i in range(iterations):
        total += 1
    
    return total

iterations = 5_000_000

start = time.perf_counter()
sequential_total = count_items(iterations)
sequential_elapsed = time.perf_counter() - start

print(f"Sequential total: {sequential_total}")
print(f"Sequential time: {sequential_elapsed:.3f} seconds")

workers = 4
chunk = iterations // workers

start = time.perf_counter()

with ThreadPoolExecutor(max_workers=workers) as executor:
    futures = [
        executor.submit(count_items, chunk)
        for _ in range(workers)
    ]

    threaded_totals = [
        future.result()
        for future in futures
    ]

threaded_elapsed = time.perf_counter() - start

print(f"Threaded total: {sum(threaded_totals)}")
print(f"Threaded time: {threaded_elapsed:.3f} seconds")