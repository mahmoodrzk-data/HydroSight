"""validation.py - checks what the user typed before it is saved.

Every function returns a clean value, or raises ValueError with a message
that the interface can show to the user.
"""

from datetime import date, datetime

INCIDENT_TYPES = ["Chemical runoff", "Oil spill", "Fish deaths", "Foam or odour",
                   "Solid waste dumping", "Sewage discharge", "Soil erosion", "Other"]
SEVERITIES = ["Low", "Medium", "High"]
STATUSES = ["Open", "Investigating", "Resolved"]
# "Practice" is for entries typed only to try out the program.
DATA_SOURCES = ["DOE MyEQMS", "Published report", "Field", "Laboratory", "Practice"]

# column name: (label shown to the user, lowest allowed, highest allowed)
# These limits only catch typing mistakes. They are NOT pollution standards.
READING_LIMITS = {
    "temperature": ("Temperature (°C)", 0, 45),
    "ph": ("pH", 0, 14),
    "dissolved_oxygen": ("Dissolved oxygen (mg/L)", 0, 20),
    "bod": ("BOD (mg/L)", 0, 500),
    "cod": ("COD (mg/L)", 0, 2000),
    "ammonia": ("Ammoniacal nitrogen (mg/L)", 0, 100),
    "suspended_solids": ("Suspended solids (mg/L)", 0, 5000),
    "turbidity": ("Turbidity (NTU)", 0, 4000),
}

# The Water Quality Index can only be calculated when all of these are known.
NEEDED_FOR_WQI = ["temperature", "ph", "dissolved_oxygen", "bod", "cod",
                  "ammonia", "suspended_solids"]


def check_text(text: str, label: str, longest: int = 100) -> str:
    """Return the text without outer spaces; it must not be empty or too long."""
    text = text.strip()
    if text == "":
        raise ValueError(f"{label} cannot be empty.")
    if len(text) > longest:
        raise ValueError(f"{label} must be {longest} characters or fewer.")
    return text


def check_number(text: str, label: str, lowest: float, highest: float) -> float:
    """Return the text as a float; it must be between lowest and highest."""
    try:
        number = float(text)
    except ValueError:
        raise ValueError(f"{label} must be a number.")
    # Written this way so that the special value "nan" is refused too.
    if not (lowest <= number <= highest):
        raise ValueError(f"{label} must be between {lowest} and {highest}.")
    return number


def check_optional_number(text: str, label: str, lowest: float,
                          highest: float) -> float | None:
    """Return None for an empty box, otherwise check it like any number."""
    if text.strip() == "":
        return None
    return check_number(text, label, lowest, highest)


def check_date(text: str) -> str:
    """Return the date as YYYY-MM-DD; it must be real and not in the future."""
    try:
        day = datetime.strptime(text.strip(), "%Y-%m-%d").date()
    except ValueError:
        raise ValueError("Date must be a real date written as YYYY-MM-DD.")
    if day > date.today():
        raise ValueError("Date cannot be in the future.")
    return day.isoformat()


def check_choice(text: str, label: str, choices: list[str]) -> str:
    """Return the text if it is one of the allowed choices."""
    if text not in choices:
        raise ValueError(f"{label}: please choose one from the list.")
    return text


def check_id(text: str, label: str) -> int:
    """Return the id number from a list item such as '3 - Penchala 2BKLG019'."""
    first_part = str(text).split(" - ")[0]
    if not first_part.isdigit():
        raise ValueError(f"{label}: please choose one from the list.")
    return int(first_part)


def check_river(form: dict) -> dict:
    """Check every box of the river form."""
    return {
        "name": check_text(form["name"], "River name"),
        "state": check_text(form["state"], "State"),
    }


def check_station(form: dict) -> dict:
    """Check every box of the station form."""
    return {
        "river_id": check_id(form["river"], "River"),
        "name": check_text(form["name"], "Station name"),
        "location": check_text(form["location"], "Location"),
    }


def check_reading(form: dict) -> dict:
    """Check every box of the reading form.

    A reading needs a published WQI, or the measurements to calculate one.
    """
    clean = {
        "station_id": check_id(form["station"], "Station"),
        "reading_date": check_date(form["reading_date"]),
        "data_source": check_choice(form["data_source"], "Data source", DATA_SOURCES),
        "published_wqi": check_optional_number(form["published_wqi"],
                                               "Published WQI", 0, 100),
    }
    for column in READING_LIMITS:
        label, lowest, highest = READING_LIMITS[column]
        clean[column] = check_optional_number(form[column], label, lowest, highest)

    if clean["published_wqi"] is None:
        for column in NEEDED_FOR_WQI:
            if clean[column] is None:
                label = READING_LIMITS[column][0]
                raise ValueError(f"{label} is empty. Fill in every measurement "
                                 "(turbidity may stay empty), or type a published WQI.")
    return clean


def check_incident(form: dict) -> dict:
    """Check every box of the incident form."""
    return {
        "station_id": check_id(form["station"], "Station"),
        "incident_date": check_date(form["incident_date"]),
        "incident_type": check_choice(form["incident_type"], "Type", INCIDENT_TYPES),
        "severity": check_choice(form["severity"], "Severity", SEVERITIES),
        "status": check_choice(form["status"], "Status", STATUSES),
        "description": check_text(form["description"], "Description", 300),
        "source": check_text(form["source"], "Source", 300),
    }