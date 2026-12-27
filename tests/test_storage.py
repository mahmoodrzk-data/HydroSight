"""Checks database.py, operations.py and seed_data.py.

Run it from the project folder:  python tests/test_storage.py
It uses a temporary database, so your real data is never touched.
"""

import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

import database
import operations
import seed_data


class TestStorage(unittest.TestCase):
    """Each test_ function checks one part of the storage code."""

    def setUp(self) -> None:
        """Before every test: make an empty database with one river and station."""
        self.folder = tempfile.TemporaryDirectory()
        database.DATABASE_FILE = Path(self.folder.name) / "test.db"
        database.create_tables()
        self.river_id = operations.add_river({"name": "Test River", "state": "Selangor"})
        self.station_id = operations.add_station(
            {"river_id": self.river_id, "name": "Test Station", "location": "Here"})
        self.reading = {
            "station_id": self.station_id, "reading_date": "2026-01-15",
            "published_wqi": None, "temperature": 28, "ph": 7,
            "dissolved_oxygen": 5, "bod": 4, "cod": 22, "ammonia": 0.5,
            "suspended_solids": 60, "turbidity": 30, "data_source": "Practice"}

    def tearDown(self) -> None:
        """After every test: delete the temporary folder."""
        self.folder.cleanup()

    def test_reading_crud(self) -> None:
        reading_id = operations.add_reading(self.reading)
        self.assertEqual(len(operations.get_readings()), 1)
        self.reading["bod"] = 9.5
        operations.update_reading(reading_id, self.reading)
        self.assertEqual(operations.get_readings()[0]["bod"], 9.5)
        operations.delete_reading(reading_id)
        self.assertEqual(operations.get_readings(), [])

    def test_incident_crud(self) -> None:
        incident = {
            "station_id": self.station_id, "incident_date": "2026-03-01",
            "incident_type": "Chemical runoff", "severity": "High",
            "status": "Open", "description": "Test", "source": "Test"}
        incident_id = operations.add_incident(incident)
        incident["status"] = "Resolved"
        operations.update_incident(incident_id, incident)
        self.assertEqual(operations.get_incidents()[0]["status"], "Resolved")
        operations.delete_incident(incident_id)
        self.assertEqual(operations.get_incidents(), [])

    def test_river_and_station_crud(self) -> None:
        operations.update_river(self.river_id, {"name": "New Name", "state": "Perak"})
        operations.update_station(self.station_id, {
            "river_id": self.river_id, "name": "New Station", "location": "There"})
        station = operations.get_stations()[0]
        self.assertEqual(station["river"], "New Name")
        self.assertEqual(station["name"], "New Station")
        operations.delete_station(self.station_id)
        operations.delete_river(self.river_id)
        self.assertEqual(operations.get_rivers(), [])

    def test_foreign_keys_protect_the_data(self) -> None:
        with self.assertRaises(ValueError):
            operations.delete_river(self.river_id)
        self.reading["station_id"] = 999
        with self.assertRaises(ValueError):
            operations.add_reading(self.reading)

    def test_duplicate_name_and_missing_row_are_refused(self) -> None:
        with self.assertRaises(ValueError):
            operations.add_river({"name": "Test River", "state": "Selangor"})
        with self.assertRaises(ValueError):
            operations.delete_reading(999)

    def test_real_data_is_loaded_once(self) -> None:
        operations.delete_station(self.station_id)
        operations.delete_river(self.river_id)
        self.assertEqual(seed_data.add_sample_data(), 192)
        self.assertEqual(seed_data.add_sample_data(), 0)  # never added twice
        self.assertEqual(len(operations.get_rivers()), 12)
        self.assertEqual(len(operations.get_stations()), 32)
        self.assertEqual(len(operations.get_yearly_wqi()), 160)
        self.assertEqual(len(operations.get_incidents()), 11)


if __name__ == "__main__":
    unittest.main()
