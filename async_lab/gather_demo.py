import asyncio
import time


async def do_wait(label, seconds):
    await asyncio.sleep(seconds)
    return f"{label}: completed after {seconds} seconds"

async def main():
    start = time.perf_counter()
    
    task1 = asyncio.create_task(do_wait("one", 1))
    task2 = asyncio.create_task(do_wait("two", 2))
    task3 = asyncio.create_task(do_wait("three", 3))

    # Gather the tasks here:
    results = await asyncio.gather(task1, task2, task3)

    elapsed = time.perf_counter() - start

    print("Results:", results)
    print(f"Elapsed: {elapsed:.3f} seconds")


if __name__ == "__main__":
    asyncio.run(main())