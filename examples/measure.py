import asyncio
import time
import sastamp as sa


@sa.measure
def database():
    time.sleep(1)
    return "Database response"


@sa.measure
async def gemini():
    await asyncio.sleep(3)
    return "Gemini response"


@sa.measure
async def groq():
    await asyncio.sleep(2)
    return "Groq response"


async def main():
    results = await asyncio.gather(
        gemini(),
        groq()
    )

    print(results)


print(database())

asyncio.run(main())
