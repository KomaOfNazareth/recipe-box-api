import httpx
import time
import asyncio
from app.config import Config

base_url = Config.SLOW_SERVICE_URL

paths = [
    "/nutrition/eggs",
    "/nutrition/rice",
    "/nutrition/apples",
    "/nutrition/beans",
    "/nutrition/oats",
]

urls = [base_url + path for path in paths]

async def fetch_with_timeout(client, url):
    try:
        response = await asyncio.wait_for(client.get(url),timeout=2.0)
        response.raise_for_status()
        
        return {
            "url": url,
            "status": response.status_code,
            }

    except httpx.RequestError as error:
        return {
            "url": url,
            "status": "service unavailable",
            "error": str(error),
        }

    except asyncio.TimeoutError:
        return {
            "url": url,
            "status": "timeout",
        }

async def main():
    async with httpx.AsyncClient() as client:
        start = time.perf_counter()
        
        requests = [fetch_with_timeout(client, url) for url in urls]
        responses = await asyncio.gather(*requests)
        for result in responses:
            print(result)
        
        elapsed = time.perf_counter() - start
        print(f"{len(urls)} concurrent calls: {elapsed:.3f} seconds")

if __name__ == "__main__":
    asyncio.run(main())