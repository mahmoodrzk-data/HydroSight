"""database.py - opens the SQLite database and creates the six tables."""

import sqlite3
from pathlib import Path

# Folder that contains this file, so the program works from any location.
PROJECT_FOLDER = Path(__file__).parent
DATABASE_FILE = PROJECT_FOLDER / "data" / "river_data.db"

CREATE_TABLES_SQL = """
CREATE TABLE IF NOT EXISTS rivers (
    river_id INTEGER PRIMARY KEY AUTOINCREMENT,
    name     TEXT NOT NULL UNIQUE,
    state    TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS stations (
    station_id INTEGER PRIMARY KEY AUTOINCREMENT,
    river_id   INTEGER NOT NULL,
    name       TEXT NOT NULL UNIQUE,
    location   TEXT NOT NULL,
    FOREIGN KEY (river_id) REFERENCES rivers (river_id)
);

CREATE TABLE IF NOT EXISTS readings (
    reading_id INTEGER PRIMARY KEY AUTOINCREMENT,
    station_id INTEGER NOT NULL,
    reading_date TEXT NOT NULL,
    published_wqi REAL,
    temperature REAL,
    ph          REAL,
    dissolved_oxygen REAL,
    bod          REAL,
    cod          REAL,
    ammonia      REAL,
    suspended_solids REAL,
    turbidity REAL,
    data_source TEXT NOT NULL,
    FOREIGN KEY (station_id) REFERENCES stations (station_id)
);

CREATE TABLE IF NOT EXISTS sub_indexes (
    reading_id    INTEGER PRIMARY KEY,
    oxygen_index  REAL NOT NULL,
    bod_index     REAL NOT NULL,
    cod_index     REAL NOT NULL,
    ammonia_index REAL NOT NULL,
    solids_index  REAL NOT NULL,
    ph_index      REAL NOT NULL,
    FOREIGN KEY (reading_id) REFERENCES readings (reading_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS yearly_wqi (
    station_id  INTEGER NOT NULL,
    year        TEXT NOT NULL,
    wqi         REAL NOT NULL,
    PRIMARY KEY (station_id, year),
    FOREIGN KEY (station_id) REFERENCES stations (station_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS incidents (
    incident_id   INTEGER PRIMARY KEY AUTOINCREMENT,
    station_id    INTEGER NOT NULL,
    incident_date TEXT NOT NULL,
    incident_type TEXT NOT NULL,
    severity      TEXT NOT NULL,
    status        TEXT NOT NULL,
    description   TEXT NOT NULL,
    source        TEXT NOT NULL,
    FOREIGN KEY (station_id) REFERENCES stations (station_id)
);
"""


def open_connection() -> sqlite3.Connection:
    """Open the database file and return the connection."""
    DATABASE_FILE.parent.mkdir(exist_ok=True)
    connection = sqlite3.connect(DATABASE_FILE)
    connection.row_factory = sqlite3.Row
    # SQLite ignores foreign keys unless we switch them on each time.
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def create_tables() -> None:
    """Create the six tables if they do not exist yet."""
    connection = open_connection()
    try:
        connection.executescript(CREATE_TABLES_SQL)
    finally:
        connection.close()


def read_rows(sql: str, values: tuple = ()) -> list[dict]:
    """Run a SELECT statement and return the rows as a list of dictionaries."""
    connection = open_connection()
    try:
        rows = connection.execute(sql, values).fetchall()
    finally:
        connection.close()
    return [dict(row) for row in rows]

def change_rows(sql: str, values: tuple = ()) -> tuple[int, int]:
    """Run INSERT, UPDATE or DELETE and save the change.

    Returns two numbers: the id of a new row, and how many rows changed.
    """
    connection = open_connection()
    try:
        cursor = connection.execute(sql, values)
        connection.commit()
        new_id = cursor.lastrowid
        changed = cursor.rowcount
    finally:
        connection.close()
    return new_id, changed



def add_many_rows(sql: str, rows: list[tuple]) -> None:
    """Run the same INSERT for many rows and save once, which is much faster."""
    connection = open_connection()
    try:
        connection.executemany(sql, rows)
        connection.commit()
    finally:
        connection.close()
        













    

