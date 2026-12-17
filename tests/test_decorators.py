import asyncio
import unittest
from contextlib import redirect_stdout
from io import StringIO

import sastamp as sa


class TestDecorators(unittest.TestCase):

    def test_sync_function(self):

        @sa.measure
        def add(a, b):
            return a + b

        with redirect_stdout(StringIO()) as output:
            result = add(10, 20)

        self.assertEqual(result, 30)
        self.assertIn("SYNC", output.getvalue())
        self.assertIn("SUCCESS", output.getvalue())

    def test_async_function(self):

        @sa.measure
        async def fetch():
            await asyncio.sleep(0)
            return "response"

        with redirect_stdout(StringIO()) as output:
            result = asyncio.run(fetch())

        self.assertEqual(result, "response")
        self.assertIn("ASYNC", output.getvalue())
        self.assertIn("SUCCESS", output.getvalue())

    def test_error_tracking(self):

        @sa.measure
        def fail():
            return 10 / 0

        with redirect_stdout(StringIO()) as output:
            with self.assertRaises(ZeroDivisionError):
                fail()

        self.assertIn("FAILED", output.getvalue())

    def test_function_metadata(self):

        @sa.measure
        def sample():
            pass

        self.assertEqual(sample.__name__, "sample")

    def test_async_error_tracking(self):

        @sa.measure
        async def fail():
            raise ValueError("Invalid input")

        with redirect_stdout(StringIO()) as output:
            with self.assertRaises(ValueError):
                asyncio.run(fail())

        self.assertIn("FAILED", output.getvalue())

    def test_async_cancellation(self):

        @sa.measure
        async def cancelled():
            raise asyncio.CancelledError()

        with redirect_stdout(StringIO()) as output:
            with self.assertRaises(asyncio.CancelledError):
                asyncio.run(cancelled())

        self.assertIn("CANCELLED", output.getvalue())


if __name__ == "__main__":
    unittest.main()
