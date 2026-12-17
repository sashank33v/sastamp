import asyncio
import unittest
from concurrent.futures import ThreadPoolExecutor
from contextlib import redirect_stdout
from io import StringIO

import sastamp as sa
from sastamp.metrics import _record, MAX_RECORDS


class TestMetrics(unittest.TestCase):

    def setUp(self):
        sa.reset()

    def tearDown(self):
        sa.reset()

    def test_statistics(self):
        for duration in range(1, 21):
            _record("API", "SYNC", duration, "SUCCESS")

        result = sa.stats("API")

        self.assertEqual(result["count"], 20)
        self.assertEqual(result["avg_seconds"], 10.5)
        self.assertEqual(result["min_seconds"], 1)
        self.assertEqual(result["max_seconds"], 20)
        self.assertEqual(result["p95_seconds"], 19)

    def test_status_tracking(self):
        _record("API", "ASYNC", 1, "SUCCESS")
        _record("API", "ASYNC", 2, "FAILED")
        _record("API", "ASYNC", 3, "CANCELLED")

        result = sa.stats("API")

        self.assertEqual(result["success"], 1)
        self.assertEqual(result["failed"], 1)
        self.assertEqual(result["cancelled"], 1)
        self.assertAlmostEqual(result["success_rate"], 100 / 3)

    def test_bottlenecks(self):
        _record("fast", "SYNC", 1, "SUCCESS")
        _record("slow", "SYNC", 5, "SUCCESS")

        self.assertEqual(
            sa.bottlenecks()[0]["name"],
            "slow"
        )

    def test_reset(self):
        _record("API", "SYNC", 1, "SUCCESS")

        sa.reset()

        self.assertEqual(sa.stats(), {})
        self.assertIsNone(sa.stats("API"))

    def test_bounded_storage(self):
        for i in range(MAX_RECORDS + 1):
            _record("API", "SYNC", i, "SUCCESS")

        result = sa.stats("API")

        self.assertEqual(result["count"], MAX_RECORDS)
        self.assertEqual(result["min_seconds"], 1)

    def test_thread_safety(self):
        def worker(i):
            _record("API", "SYNC", i, "SUCCESS")

        with ThreadPoolExecutor(max_workers=8) as pool:
            list(pool.map(worker, range(100)))

        self.assertEqual(sa.stats("API")["count"], 100)

    def test_sync_integration(self):
        @sa.measure
        def database():
            return 10

        with redirect_stdout(StringIO()):
            self.assertEqual(database(), 10)

            with sa.track("DB query"):
                pass

        self.assertEqual(sa.stats("database")["count"], 1)
        self.assertEqual(sa.stats("DB query")["count"], 1)

    def test_async_integration(self):
        @sa.measure
        async def api():
            return "response"

        async def job():
            return 10

        async def main():
            await api()

            async with sa.track("Async API"):
                pass

            await sa.gather(job())

        with redirect_stdout(StringIO()):
            asyncio.run(main())

        self.assertEqual(sa.stats("api")["count"], 1)
        self.assertEqual(sa.stats("Async API")["count"], 1)
        self.assertEqual(
            sa.stats(job.__qualname__)["count"], 1
        )


if __name__ == "__main__":
    unittest.main()
