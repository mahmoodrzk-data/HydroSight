"""Checks reports.py. It needs the storage and analytics parts too.

Run it from the project folder:  python tests/test_reports.py
"""

import csv
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

import analytics
import database
import operations
import reports
import seed_data


class TestReports(unittest.TestCase):
    """Each test_ function checks one kind of export."""

    def setUp(self) -> None:
        """Before every test: load the real data into a temporary folder."""
        self.folder = tempfile.TemporaryDirectory()
        database.DATABASE_FILE = Path(self.folder.name) / "test.db"
        reports.EXPORT_FOLDER = Path(self.folder.name) / "exports"
        seed_data.add_sample_data()
        self.readings = analytics.add_wqi(operations.get_readings())

    def tearDown(self) -> None:
        """After every test: delete the temporary folder."""
        self.folder.cleanup()

    def test_csv_has_every_reading(self) -> None:
        path = reports.export_csv(self.readings, "readings")
        with open(path, encoding="utf-8-sig") as file:
            self.assertEqual(len(list(csv.DictReader(file))), 192)

    def test_summary_names_the_source(self) -> None:
        path = reports.export_summary(self.readings, operations.get_incidents())
        text = path.read_text(encoding="utf-8")
        self.assertIn("DOE MyEQMS", text)
        self.assertNotIn("WARNING", text)

    def test_empty_report_is_refused(self) -> None:
        with self.assertRaises(ValueError):
            reports.export_csv([], "nothing")


if __name__ == "__main__":
    unittest.main()
