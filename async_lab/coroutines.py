import asyncio

async def get_message():
    return "hello"

async def get_number():
    return 777

async def main():
    message = await get_message()
    print(f"from get_message: {message}")
    number = await get_number()
    print(f"from new get_number helper: {number}")
    return number


result = asyncio.run(main())
print(result)