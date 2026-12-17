import asyncio
import sastamp as sa


async def gemini():
    await asyncio.sleep(3)
    return "Gemini response"


async def groq():
    await asyncio.sleep(2)
    return "Groq response"


async def database():
    await asyncio.sleep(1)
    return "Database response"


async def main():
    results = await sa.gather(
        gemini(),
        groq(),
        database()
    )

    print(results)


asyncio.run(main())
