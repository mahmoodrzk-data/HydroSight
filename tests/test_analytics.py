"""Checks analytics.py. It needs no other part of the program.

Run it from the project folder:  python tests/test_analytics.py
"""

import csv
import sys
import unittest
from pathlib import Path

PROJECT_FOLDER = Path(__file__).parent.parent
sys.path.insert(0, str(PROJECT_FOLDER))

import analytics


def read_data(file_name: str) -> list[dict]:
    """Read one of the real CSV files in the data folder."""
    with open(PROJECT_FOLDER / "data" / file_name, encoding="utf-8") as file:
        return list(csv.DictReader(file))


class TestAnalytics(unittest.TestCase):
    """Each test_ function checks one part of the calculations."""

    def setUp(self) -> None:
        """Before every test: make one practice reading."""
        self.reading = {
            "published_wqi": None, "temperature": 28, "ph": 7,
            "dissolved_oxygen": 5, "bod": 4, "cod": 22, "ammonia": 0.5,
            "suspended_solids": 60, "turbidity": 30,
            "bod_index": None, "ammonia_index": None, "solids_index": None}

    def test_sub_indexes_match_hand_calculation(self) -> None:
        self.assertAlmostEqual(analytics.oxygen_index(64), 70.06, places=2)
        self.assertAlmostEqual(analytics.bod_index(4), 83.48, places=2)
        self.assertAlmostEqual(analytics.cod_index(22), 72.04, places=2)
        self.assertAlmostEqual(analytics.ammonia_index(0.5), 63.08, places=2)
        self.assertAlmostEqual(analytics.solids_index(60), 67.99, places=2)
        self.assertAlmostEqual(analytics.ph_index(7), 99.35, places=2)

    def test_solids_equation_of_eqr_2023(self) -> None:
        # 71 * e^(-0.0016 * 200) - 0.015 * 200 = 48.56
        self.assertAlmostEqual(analytics.solids_index(200), 48.56, places=2)

    def test_wqi_and_groups(self) -> None:
        self.assertEqual(analytics.calculate_wqi(self.reading), 75.3)
        self.assertEqual(analytics.river_status(81), "Clean")
        self.assertEqual(analytics.river_status(80.9), "Slightly polluted")
        self.assertEqual(analytics.river_status(59.9), "Polluted")
        self.assertEqual(analytics.river_class(92.8), "I")
        self.assertEqual(analytics.river_class(30.9), "V")

    def test_published_wqi_is_used_first(self) -> None:
        self.reading["published_wqi"] = 40
        analytics.add_wqi([self.reading])
        self.assertEqual(self.reading["wqi"], 40)
        self.assertEqual(self.reading["wqi_from"], "Published")

    def test_our_formula_gives_the_wqi_published_by_doe(self) -> None:
        published = {}
        for row in read_data("doe_samplings.csv"):
            published[(row["code"], row["date"])] = float(row["wqi"])
        checked = 0
        for row in read_data("doe_sub_indexes.csv"):
            wqi = analytics.combine_indexes(
                float(row["oxygen_index"]), float(row["bod_index"]),
                float(row["cod_index"]), float(row["ammonia_index"]),
                float(row["solids_index"]), float(row["ph_index"]))
            # DOE shows whole numbers, so a difference below 1 is rounding.
            self.assertLess(abs(wqi - published[(row["code"], row["date"])]), 1)
            checked = checked + 1
        self.assertEqual(checked, 32)

    def test_statistics(self) -> None:
        summary = analytics.summarise([2, 4, 4, 4, 5, 5, 7, 9])
        self.assertEqual(summary["mean"], 5)
        self.assertEqual(summary["median"], 4.5)
        self.assertEqual(summary["std_dev"], 2.14)
        self.assertEqual(analytics.summarise([])["count"], 0)

    def test_trend(self) -> None:
        readings = [{"reading_date": "2026-01-01", "wqi": 50},
                    {"reading_date": "2026-01-31", "wqi": 53},
                    {"reading_date": "2026-03-02", "wqi": 56}]
        self.assertEqual(analytics.wqi_trend(readings), 3)
        self.assertEqual(analytics.wqi_trend(readings[:1]), 0)

    def test_alerts_start_after_the_limit(self) -> None:
        self.reading["wqi"] = 60
        self.reading["bod"] = 6
        self.assertEqual(analytics.find_alerts(self.reading), [])
        self.reading["bod"] = 6.1
        self.assertEqual(analytics.find_alerts(self.reading), ["High BOD"])
        self.reading["ammonia_index"] = 70
        self.assertEqual(analytics.find_alerts(self.reading),
                         ["Ammonia polluted", "High BOD"])

    def test_unusually_low_reading_is_found(self) -> None:
        readings = []
        for wqi in [60, 61, 62, 60, 61, 30]:
            readings.append({"station": "Test", "wqi": wqi})
        self.assertEqual(analytics.find_outliers(readings), [readings[5]])


if __name__ == "__main__":
    unittest.main()
