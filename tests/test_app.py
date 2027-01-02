"""Checks that the six tabs can be built and filled. It needs every part.

Run it from the project folder:  python tests/test_app.py
"""

import sys
import tempfile
import tkinter as tk
import unittest
from pathlib import Path
from tkinter import ttk

sys.path.insert(0, str(Path(__file__).parent.parent))

import database
import gui_records
import seed_data
import tkinter_app


class TestApp(unittest.TestCase):
    """Builds the tabs in a hidden window with a temporary database."""

    def test_six_tabs_open_with_real_data(self) -> None:
        folder = tempfile.TemporaryDirectory()
        database.DATABASE_FILE = Path(folder.name) / "test.db"
        seed_data.add_sample_data()
        window = tk.Tk()
        window.withdraw()  # keep the test window hidden
        notebook = ttk.Notebook(window)
        for build_tab in [tkinter_app.build_dashboard_tab,
                          gui_records.build_readings_tab,
                          gui_records.build_incidents_tab,
                          gui_records.build_stations_tab,
                          gui_records.build_rivers_tab,
                          tkinter_app.build_report_tab]:
            refresh = build_tab(notebook)
            refresh()
        self.assertEqual(len(notebook.tabs()), 6)
        window.destroy()
        folder.cleanup()


if __name__ == "__main__":
    unittest.main()
