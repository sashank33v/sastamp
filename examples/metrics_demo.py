import time
import sastamp as sa


@sa.measure
def database():
    time.sleep(0.2)


@sa.measure
def gemini():
    time.sleep(1)


@sa.measure
def groq():
    time.sleep(0.5)


for _ in range(3):
    database()
    gemini()
    groq()


print("\n--- Gemini Statistics ---")

for key, value in sa.stats("gemini").items():
    print(f"{key}: {value:.3f}")


print("\n--- Bottlenecks ---")

for item in sa.bottlenecks():
    print(
        f"{item['name']} | "
        f"Average: {item['avg_seconds']:.3f}s"
    )
