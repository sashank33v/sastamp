import asyncio
import sastamp as sa


@sa.measure
async def gemini():
    await asyncio.sleep(1)
    return "Gemini response"


@sa.measure
async def groq():
    await asyncio.sleep(0.5)
    return "Groq response"


async def database():
    async with sa.track("Database query"):
        await asyncio.sleep(0.2)


async def main():
    for _ in range(3):
        await asyncio.gather(
            gemini(),
            groq(),
            database()
        )

    sa.report()

    path = sa.export_json(
        "performance.json",
        include_records=True
    )

    print(f"Report saved: {path.resolve()}")


asyncio.run(main())
