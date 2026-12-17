import asyncio
import time
import sastamp as sa


def database():
    with sa.track("Database query"):
        time.sleep(1)

    with sa.track("Cache lookup"):
        time.sleep(0.2)


async def gemini():
    async with sa.track("Gemini API"):
        await asyncio.sleep(3)


async def groq():
    async with sa.track("Groq API"):
        await asyncio.sleep(2)


async def main():
    await asyncio.gather(
        gemini(),
        groq()
    )


database()
asyncio.run(main())
