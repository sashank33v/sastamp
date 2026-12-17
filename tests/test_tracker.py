import asyncio
import unittest
from contextlib import redirect_stdout
from io import StringIO

import sastamp as sa


class TestTracker(unittest.TestCase):

    def test_sync_tracking(self):
        with redirect_stdout(StringIO()) as output:
            with sa.track("Database") as tracker:
                pass

        self.assertIn("Database", output.getvalue())
        self.assertIn("SYNC", output.getvalue())
        self.assertEqual(tracker.status, "SUCCESS")

    def test_elapsed_time(self):
        with redirect_stdout(StringIO()):
            with sa.track("Operation") as tracker:
                pass

        self.assertGreaterEqual(tracker.elapsed, 0)

    def test_sync_error(self):
        with redirect_stdout(StringIO()) as output:
            with self.assertRaises(ValueError):
                with sa.track("Database"):
                    raise ValueError("Failed")

        self.assertIn("FAILED", output.getvalue())


class TestAsyncTracker(unittest.IsolatedAsyncioTestCase):

    async def test_async_tracking(self):
        with redirect_stdout(StringIO()) as output:
            async with sa.track("Gemini") as tracker:
                await asyncio.sleep(0)

        self.assertIn("ASYNC", output.getvalue())
        self.assertEqual(tracker.status, "SUCCESS")

    async def test_async_error(self):
        with redirect_stdout(StringIO()) as output:
            with self.assertRaises(ValueError):
                async with sa.track("Groq"):
                    raise ValueError("Failed")

        self.assertIn("FAILED", output.getvalue())

    async def test_async_cancellation(self):
        with redirect_stdout(StringIO()) as output:
            with self.assertRaises(asyncio.CancelledError):
                async with sa.track("API"):
                    raise asyncio.CancelledError()

        self.assertIn("CANCELLED", output.getvalue())


if __name__ == "__main__":
    unittest.main()
