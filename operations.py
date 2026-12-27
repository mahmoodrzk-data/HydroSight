"""operations.py - Create, Read, Update and Delete (CRUD) for the tables.

The ? marks in the SQL are placeholders. SQLite fills them in safely, so text
typed by a user can never be treated as an SQL command.
"""
import sqlite3

from database import add_many_rows, change_rows, read_rows



def save_change(sql: str, values: tuple) -> int:
    """Run an INSERT or UPDATE and return the new row's id."""
    try:
        new_id, changed = change_rows(sql, values)
    except sqlite3.IntegrityError as error:
        if "UNIQUE" in str(error):
            raise ValueError("That name is already used. Please choose another.")
        raise ValueError("The linked river or station does not exist.")
    if changed == 0:
        raise ValueError("That record no longer exists.")
    return new_id


def delete_row(sql: str, row_id: int) -> None:
    """Run a DELETE; refuse if other records still depend on the row."""
    try:
        new_id, changed = change_rows(sql, (row_id,))
    except sqlite3.IntegrityError:
        raise ValueError("Other records still use this one. Delete those first.")
    if changed == 0:
        raise ValueError("That record no longer exists.")


# ---------- Rivers ----------

def add_river(river: dict) -> int:
    """Create a river and return its id."""
    sql = "INSERT INTO rivers (name, state) VALUES (?, ?)"
    return save_change(sql, (river["name"], river["state"]))


def get_rivers() -> list[dict]:
    """Read all rivers in alphabetical order."""
    return read_rows("SELECT * FROM rivers ORDER BY name")


def update_river(river_id: int, river: dict) -> None:
    """Change one river."""
    sql = "UPDATE rivers SET name = ?, state = ? WHERE river_id = ?"
    save_change(sql, (river["name"], river["state"], river_id))


def delete_river(river_id: int) -> None:
    """Delete one river that has no stations."""
    delete_row("DELETE FROM rivers WHERE river_id = ?", river_id)


# ---------- Stations ----------

def add_station(station: dict) -> int:
    """Create a station and return its id."""
    sql = "INSERT INTO stations (river_id, name, location) VALUES (?, ?, ?)"
    return save_change(sql, (station["river_id"], station["name"],
                             station["location"]))


def get_stations() -> list[dict]:
    """Read all stations together with the name of their river."""
    return read_rows("""
        SELECT stations.*, rivers.name AS river
        FROM stations
        JOIN rivers ON stations.river_id = rivers.river_id
        ORDER BY rivers.name, stations.name
""")


def update_station(station_id: int, station: dict) -> None:
    """Change one station."""
    sql = """UPDATE stations SET river_id = ?, name = ?, location = ?
                WHERE station_id = ?"""
    save_change(sql, (station["river_id"], station["name"],
                  station["location"], station_id))


def delete_station(station_id: int) -> None:
    """Delete one station that has no readings or incidents."""
    delete_row("DELETE FROM stations WHERE station_id = ?", station_id)


# ---------- Readings ----------

def reading_values(reading: dict) -> tuple:
    """Return the values of a reading in the order used by the SQL below."""
    return (reading["station_id"], reading["reading_date"],
            reading["published_wqi"], reading["temperature"], reading["ph"],
            reading["dissolved_oxygen"], reading["bod"], reading["cod"],
            reading["ammonia"], reading["suspended_solids"],
            reading["turbidity"], reading["data_source"])


def add_reading(reading: dict) -> int:
    """Create a reading and return its id."""
    sql = """INSERT INTO readings (station_id, reading_date, published_wqi,
                temperature, ph, dissolved_oxygen, bod, cod, ammonia,
                suspended_solids, turbidity, data_source)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)"""
    return save_change(sql, reading_values(reading))


def get_readings() -> list[dict]:
    """Read all readings, oldest first, with station and river names.

    LEFT JOIN also keeps the readings that have no DOE sub-indexes.
    """
    return read_rows("""
        SELECT readings.*, stations.name AS station, rivers.name AS river,
                sub_indexes.oxygen_index, sub_indexes.bod_index,
                sub_indexes.cod_index, sub_indexes.ammonia_index,
                sub_indexes.solids_index, sub_indexes.ph_index
        FROM readings
        LEFT JOIN sub_indexes ON readings.reading_id = sub_indexes.reading_id
        JOIN stations ON readings.station_id = stations.station_id
        JOIN rivers ON stations.river_id = rivers.river_id
        ORDER BY readings.reading_date, readings.reading_id
    """)


def update_reading(reading_id: int, reading: dict) -> None:
    """Change one reading."""
    sql = """UPDATE readings SET station_id = ?, reading_date = ?,
                published_wqi = ?, temperature = ?, ph = ?,
                dissolved_oxygen = ?, bod = ?, cod = ?, ammonia = ?,
                suspended_solids = ?, turbidity = ?, data_source = ?
                WHERE reading_id = ?"""
    save_change(sql, reading_values(reading) + (reading_id,))


def delete_reading(reading_id: int) -> None:
    """Delete one reading."""
    delete_row("DELETE FROM readings WHERE reading_id = ?", reading_id)


# ---------- DOE sub-indexes and yearly results (loaded from CSV files) ----------

def add_all_sub_indexes(rows: list[tuple]) -> None:
    """Save DOE sub-indexes: reading id, oxygen, BOD, COD, ammonia, solids, pH."""
    add_many_rows("INSERT INTO sub_indexes VALUES (?, ?, ?, ?, ?, ?, ?)", rows)


def add_all_yearly_wqi(rows: list[tuple]) -> None:
    """Save the yearly WQI rows: (station id, year, WQI)."""
    add_many_rows("INSERT INTO yearly_wqi VALUES (?, ?, ?)", rows)


def get_yearly_wqi() -> list[dict]:
    """Read the yearly WQI of every station, oldest year first."""
    return read_rows("""
        SELECT yearly_wqi.*, stations.name AS station, rivers.name AS river
        FROM yearly_wqi
        JOIN stations ON yearly_wqi.station_id = stations.station_id
        JOIN rivers ON stations.river_id = rivers.river_id
        ORDER BY yearly_wqi.year, stations.name
    """)


# ---------- Incidents ----------

def incident_values(incident: dict) -> tuple:
    """Return the values of an incident in the order used by the SQL below."""
    return (incident["station_id"], incident["incident_date"],
            incident["incident_type"], incident["severity"],
            incident["status"], incident["description"], incident["source"])


def add_incident(incident: dict) -> int:
    """Create an incident and return its id."""
    sql = """INSERT INTO incidents (station_id, incident_date, incident_type,
                severity, status, description, source)
                VALUES (?, ?, ?, ?, ?, ?, ?)"""
    return save_change(sql, incident_values(incident))


def get_incidents() -> list[dict]:
    """Read all incidents, oldest first, with station and river names."""
    return read_rows("""
        SELECT incidents.*, stations.name AS station, rivers.name AS river
        FROM incidents
        JOIN stations ON incidents.station_id = stations.station_id
        JOIN rivers ON stations.river_id = rivers.river_id
        ORDER BY incidents.incident_date, incidents.incident_id
    """)


def update_incident(incident_id: int, incident: dict) -> None:
    """Change one incident."""
    sql = """UPDATE incidents SET station_id = ?, incident_date = ?,
             incident_type = ?, severity = ?, status = ?, description = ?, source = ?
             WHERE incident_id = ?"""
    save_change(sql, incident_values(incident) + (incident_id,))


def delete_incident(incident_id: int) -> None:
    """Delete one incident."""
    delete_row("DELETE FROM incidents WHERE incident_id = ?", incident_id)



                




        

                             







