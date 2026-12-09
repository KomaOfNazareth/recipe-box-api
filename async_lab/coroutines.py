import asyncio, time

async def get_message():
    await asyncio.sleep(1)
    return "hello"

async def get_number():
    await asyncio.sleep(1)
    return 777

async def main():
    message = await get_message()
    print(f"from get_message: {message}")
    
    number = await get_number()
    print(f"from new get_number helper: {number}")
    
    return number


start = time.perf_counter()
result = asyncio.run(main())
end = time.perf_counter()
print(result)
print(f"Elapsed time: {end - start:.2f} seconds")