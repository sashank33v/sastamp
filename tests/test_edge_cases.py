import asyncio
import unittest
from contextlib import redirect_stdout
from io import StringIO

import sastamp as sa


class TestEdgeCases(unittest.IsolatedAsyncioTestCase):

    async def test_invalid_awaitable(self):
        with self.assertRaises(TypeError):
            await sa.gather(123)

    async def test_no_partial_scheduling(self):
        executed = []

        async def job():
            executed.append(True)

        coroutine = job()

        try:
            with self.assertRaises(TypeError):
                await sa.gather(coroutine, 123)

            await asyncio.sleep(0)

            self.assertEqual(executed, [])
        finally:
            coroutine.close()

    async def test_existing_future(self):
        future = asyncio.get_running_loop().create_future()
        future.set_result("response")

        with redirect_stdout(StringIO()):
            result = await sa.gather(future, future)

        self.assertEqual(result, ["response", "response"])

    async def test_foreign_event_loop(self):
        loop = asyncio.new_event_loop()

        try:
            future = loop.create_future()

            with self.assertRaises(ValueError):
                await sa.gather(future)
        finally:
            loop.close()

    async def test_parent_cancellation(self):
        started = asyncio.Event()
        cancelled = asyncio.Event()

        async def job():
            started.set()

            try:
                await asyncio.sleep(100)
            finally:
                cancelled.set()

        with redirect_stdout(StringIO()):
            parent = asyncio.create_task(sa.gather(job()))

            await asyncio.wait_for(started.wait(), timeout=2)

            parent.cancel()

            with self.assertRaises(asyncio.CancelledError):
                await parent

        self.assertTrue(cancelled.is_set())


if __name__ == "__main__":
    unittest.main()
