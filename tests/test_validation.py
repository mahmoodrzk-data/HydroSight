"""Checks validation.py and the form tools in gui_helpers.py.

Run it from the project folder:  python tests/test_validation.py
"""

import sys
import tkinter as tk
import unittest
from datetime import date, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

import gui_helpers
import validation

GOOD_FORM = {
    "station": "1 - Test Station", "reading_date": "2026-01-15",
    "data_source": "Practice", "published_wqi": "", "temperature": "28", "ph": "7",
    "dissolved_oxygen": "5", "bod": "4", "cod": "22", "ammonia": "0.5",
    "suspended_solids": "60", "turbidity": "30",
}


class TestValidation(unittest.TestCase):
    """Each test_ function checks one kind of input."""

    def test_good_form_is_accepted(self) -> None:
        clean = validation.check_reading(GOOD_FORM)
        self.assertEqual(clean["station_id"], 1)
        self.assertEqual(clean["bod"], 4.0)

    def test_missing_measurements(self) -> None:
        form = dict(GOOD_FORM)
        form["bod"] = ""
        with self.assertRaises(ValueError):
            validation.check_reading(form)  # no WQI and no BOD: refused
        form["published_wqi"] = "69"
        clean = validation.check_reading(form)  # a published WQI is enough
        self.assertEqual(clean["published_wqi"], 69)
        self.assertIsNone(clean["bod"])

    def test_bad_numbers_are_refused(self) -> None:
        for bad in ["", "abc", "-0.1", "14.1", "nan", "inf"]:
            with self.assertRaises(ValueError):
                validation.check_number(bad, "pH", 0, 14)

    def test_limits_themselves_are_accepted(self) -> None:
        self.assertEqual(validation.check_number("0", "pH", 0, 14), 0)
        self.assertEqual(validation.check_number("14", "pH", 0, 14), 14)

    def test_bad_dates_are_refused(self) -> None:
        tomorrow = (date.today() + timedelta(days=1)).isoformat()
        for bad in ["", "15/01/2026", "2026-02-30", tomorrow]:
            with self.assertRaises(ValueError):
                validation.check_date(bad)

    def test_empty_text_and_unknown_choice_are_refused(self) -> None:
        with self.assertRaises(ValueError):
            validation.check_text("   ", "Name")
        with self.assertRaises(ValueError):
            validation.check_choice("Huge", "Severity", validation.SEVERITIES)
        with self.assertRaises(ValueError):
            validation.check_id("", "Station")

    def test_form_gives_back_what_was_written(self) -> None:
        window = tk.Tk()
        window.withdraw()  # keep the test window hidden
        boxes = gui_helpers.make_form(window, [
            ("name", "Name", None), ("severity", "Severity", validation.SEVERITIES)])
        gui_helpers.write_box(boxes["name"], "Sungai Test")
        gui_helpers.write_box(boxes["severity"], "High")
        form = gui_helpers.read_form(boxes)
        window.destroy()
        self.assertEqual(form, {"name": "Sungai Test", "severity": "High"})


if __name__ == "__main__":
    unittest.main()
