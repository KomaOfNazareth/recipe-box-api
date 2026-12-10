import httpx
import time
import asyncio

urls = [
    "http://127.0.0.1:5001/nutrition/eggs",
    "http://127.0.0.1:5001/nutrition/rice",
    "http://127.0.0.1:5001/nutrition/apples",
    "http://127.0.0.1:5001/nutrition/beans",
    "http://127.0.0.1:5001/nutrition/oats",
]

async def main():
    async with httpx.AsyncClient() as client:
        start = time.perf_counter()
        
        requests = [client.get(url) for url in urls]
        responses = await asyncio.gather(*requests)
        for response in responses:
            response.raise_for_status()
        
        elapsed = time.perf_counter() - start
        print(f"{len(urls)} concurrent calls: {elapsed:.3f} seconds")

if __name__ == "__main__":
    asyncio.run(main())