import asyncio
import time

# Measured results: 
# Healthy about 1.00 second
# Stalled about 2.00 seconds

# Rule: a blocking call in the event-loop thread prevents other coroutines
# from resuming until that call returns.

async def first():
    print("first: start")
    #Adding a time.sleep(1) here stalled the event loop by 1s 
    await asyncio.sleep(1)
    print("first: end")


async def second():
    print("second: start")
    await asyncio.sleep(1)
    print("second: end")


async def main():
    async def run_first():
        await first()

    async def run_second():
        await second()

    first_task = asyncio.create_task(run_first())
    second_task = asyncio.create_task(run_second())

    await first_task
    await second_task


start = time.perf_counter()
asyncio.run(main())
end = time.perf_counter()

print(f"elapsed: {end - start:.2f} seconds")
