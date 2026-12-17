import unittest
from unittest.mock import patch
from contextlib import redirect_stdout
from io import StringIO

import sastamp as sa


class TestTimer(unittest.TestCase):

    def test_now(self):
        self.assertIsNotNone(sa.now().tzinfo)

    def test_start(self):
        stamp = sa.start()
        self.assertIsInstance(stamp, sa.Stamp)

    def test_since(self):
        with patch(
            "sastamp.timer.perf_counter",
            side_effect=[10.0, 13.0]
        ):
            stamp = sa.start()
            self.assertEqual(sa.since(stamp), 3.0)

    def test_execute(self):
        with patch(
            "sastamp.timer.perf_counter",
            side_effect=[10.0, 12.0]
        ):
            stamp = sa.start()

            with redirect_stdout(StringIO()) as output:
                elapsed = sa.execute(stamp)

            self.assertEqual(elapsed, 2.0)
            self.assertIn("2.000s", output.getvalue())


if __name__ == "__main__":
    unittest.main()
