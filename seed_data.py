"""seed_data.py - fills an empty database with REAL published river data.

The CSV files in the data folder were collected from the Department of
Environment Malaysia (DOE) and from news articles. See data/SOURCES.md.
"""

import csv

import operations
from database import PROJECT_FOLDER, create_tables

DATA_FOLDER = PROJECT_FOLDER / "data"


def read_csv(file_name: str) -> list[dict]:
    """Read one CSV file from the data folder as a list of dictionaries."""
    with open(DATA_FOLDER / file_name, newline="", encoding="utf-8") as file:
        return list(csv.DictReader(file))
    

def add_stations() -> dict:
    """Add the rivers and stations. Return a dictionary: DOE code -> station id."""
    river_ids = {}
    station_ids = {}
    for row in read_csv("stations.csv"):
        river = row["river"]
        if river not in river_ids:
            river_ids[river] = operations.add_river(
                {"name": river, "state": row["river_state"]})
        station_ids[row["code"]] = operations.add_station({
            "river_id": river_ids[river],
            "name": row["name"],
            "location": f"{row['state']} ({row['latitude']}, {row['longitude']})",
        })
    return station_ids


def add_readings(station_ids: dict) -> int:
    """Add the DOE samplings and their sub-indexes. Return how many readings."""
    reading_ids = {}
    for row in read_csv("doe_samplings.csv"):
        reading = {"station_id": station_ids[row["code"]],
                   "reading_date": row["date"],
                   "published_wqi": float(row["wqi"]),
                   "data_source": "DOE MyEQMS"}
        # DOE does not publish these measurements, so they stay empty.
        for column in ["temperature", "ph", "dissolved_oxygen", "bod", "cod",
                       "ammonia", "suspended_solids", "turbidity"]:
            reading[column] = None
        reading_ids[(row["code"], row["date"])] = operations.add_reading(reading)

    sub_index_rows = []
    for row in read_csv("doe_sub_indexes.csv"):
        sub_index_rows.append((
            reading_ids[(row["code"], row["date"])], row["oxygen_index"],
            row["bod_index"], row["cod_index"], row["ammonia_index"],
            row["solids_index"], row["ph_index"]))
    operations.add_all_sub_indexes(sub_index_rows)
    return len(reading_ids)


def add_sample_data() -> int:
    """Fill the database if it is empty. Return the number of readings added."""
    create_tables()
    if len(operations.get_rivers()) > 0:
        return 0

    station_ids = add_stations()
    readings_added = add_readings(station_ids)

    yearly_rows = []
    for row in read_csv("eqr_yearly_wqi.csv"):
        yearly_rows.append((station_ids[row["code"]], row["year"], row["wqi"]))
    operations.add_all_yearly_wqi(yearly_rows)

    for row in read_csv("incidents.csv"):
        operations.add_incident({
            "station_id": station_ids[row["code"]],
            "incident_date": row["date"],
            "incident_type": row["type"],
            "severity": row["severity"],
            "status": row["status"],
            "description": row["description"],
            "source": row["source"],
        })
    return readings_added






