import asyncio
import unittest
from contextlib import redirect_stdout
from io import StringIO

import sastamp as sa


class TestConcurrency(unittest.IsolatedAsyncioTestCase):

    async def test_concurrent_results(self):
        async def task(value):
            await asyncio.sleep(0)
            return value

        with redirect_stdout(StringIO()) as output:
            results = await sa.gather(
                task("A"),
                task("B"),
                task("C")
            )

        self.assertEqual(results, ["A", "B", "C"])
        self.assertIn("Successful tasks : 3", output.getvalue())

    async def test_empty_tasks(self):
        with redirect_stdout(StringIO()):
            results = await sa.gather()

        self.assertEqual(results, [])

    async def test_failed_task(self):
        async def fail():
            raise ValueError("Failed")

        with redirect_stdout(StringIO()) as output:
            with self.assertRaises(ValueError):
                await sa.gather(fail())

        self.assertIn("Failed tasks     : 1", output.getvalue())

    async def test_return_exceptions(self):
        async def fail():
            raise ValueError("Failed")

        with redirect_stdout(StringIO()):
            results = await sa.gather(
                fail(),
                return_exceptions=True
            )

        self.assertIsInstance(results[0], ValueError)

    async def test_duplicate_coroutine(self):
        async def task():
            return 10

        coroutine = task()

        with redirect_stdout(StringIO()):
            results = await sa.gather(coroutine, coroutine)

        self.assertEqual(results, [10, 10])

    async def test_cancellation(self):
        async def task():
            raise asyncio.CancelledError()

        with redirect_stdout(StringIO()) as output:
            with self.assertRaises(asyncio.CancelledError):
                await sa.gather(task())

        self.assertIn("Cancelled tasks  : 1", output.getvalue())


if __name__ == "__main__":
    unittest.main()
