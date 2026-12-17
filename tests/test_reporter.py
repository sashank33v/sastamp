import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from contextlib import redirect_stdout
from io import StringIO

import sastamp as sa
from sastamp.metrics import _record


class TestReporter(unittest.TestCase):

    def setUp(self):
        sa.reset()

    def tearDown(self):
        sa.reset()

    def test_empty_report(self):
        with redirect_stdout(StringIO()):
            result = sa.report()

        self.assertEqual(result["summary"]["total"], 0)
        self.assertEqual(result["operations"], {})
        self.assertEqual(result["bottlenecks"], [])

    def test_report_summary(self):
        _record("API", "ASYNC", 2, "SUCCESS")
        _record("API", "ASYNC", 3, "FAILED")
        _record("DB", "SYNC", 1, "SUCCESS")

        with redirect_stdout(StringIO()) as output:
            result = sa.report()

        self.assertEqual(result["summary"]["total"], 3)
        self.assertEqual(result["summary"]["success"], 2)
        self.assertEqual(result["summary"]["failed"], 1)

        self.assertEqual(
            result["bottlenecks"][0]["name"], "API"
        )

        self.assertIn("Total executions : 3", output.getvalue())

    def test_json_export(self):
        _record("API", "ASYNC", 2, "SUCCESS")

        with TemporaryDirectory() as directory:
            path = Path(directory) / "report.json"

            result = sa.export_json(path)

            self.assertTrue(path.exists())
            self.assertEqual(result, path)

            data = json.loads(path.read_text())

            self.assertEqual(data["summary"]["total"], 1)
            self.assertIn("API", data["operations"])
            self.assertNotIn("records", data)

    def test_raw_records_export(self):
        _record("DB", "SYNC", 1, "SUCCESS")

        with TemporaryDirectory() as directory:
            path = Path(directory) / "report.json"

            sa.export_json(path, include_records=True)

            data = json.loads(path.read_text())

            self.assertEqual(len(data["records"]), 1)
            self.assertEqual(data["records"][0]["name"], "DB")

    def test_integration(self):

        @sa.measure
        def task():
            return 10

        with redirect_stdout(StringIO()):
            self.assertEqual(task(), 10)

            with sa.track("Database"):
                pass

            result = sa.report()

        self.assertEqual(result["summary"]["total"], 2)
        self.assertIn("task", result["operations"])
        self.assertIn("Database", result["operations"])

    def test_invalid_path(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / "missing" / "report.json"

            with self.assertRaises(FileNotFoundError):
                sa.export_json(path)


if __name__ == "__main__":
    unittest.main()
