"""analytics.py - Water Quality Index, statistics, trends and alerts.

These functions only receive values and return answers. They never print,
draw or open the database, so they are easy to test.
"""

import math
import statistics
from datetime import date


# ---------- Water Quality Index (Department of Environment, Malaysia) ---------

def oxygen_saturation(oxygen: float,temperature: float) -> float:
    """Change dissolved oxygen from mg/L to % saturation (fresh water, sea level)."""
    t = temperature 
    full = 14.652 - 0.41022 * t + 0.007991 * t ** 2 - 0.000077774 * t ** 3
    return oxygen / full * 100


def oxygen_index(x: float) -> float:
    """Sub-index for dissolved oxygen, where x is % saturation."""
    if x <= 8:
        return 0
    elif x < 92:
        return -0.395 + 0.030 * x ** 2 - 0.00020 * x ** 3
    else:
        return 100


def bod_index(x:float) -> float:
    """Sub-index for biochemical oxygen demand in mg/L."""
    if x <= 5:
        return 100.4 - 4.23 * x
    else:
        return 108 * math.exp(-0.055 * x) - 0.1 * x


def cod_index(x: float) -> float:
    """Sub-index for chemical oxygen demand in mg/L."""
    if x <= 20:
        return -1.33 * x + 99.1
    else:
        return 103 * math.exp(-0.0157 * x) - 0.04 * x
    

def ammonia_index(x: float) -> float:
    """Sub-index for ammoniacal nitrogen in mg/L."""
    if x <= 0.3:
        return 100.5 - 105 * x
    elif x < 4:
        return 94 * math.exp(-0.573 * x) - 5 * abs(x - 2)
    else:
        return 0


def solids_index(x: float) -> float:
    """Sub-index for suspended solids in mg/L."""
    if x <= 100:
        return 97.5 * math.exp (-0.00676 * x) + 0.05 * x
    elif x < 1000:
        return 71 * math.exp(-0.0016 * x) - 0.015 * x
    else:
        return 0
    

def ph_index(x: float) -> float:
    """Sub-index for pH."""
    if x < 5.5:
        return 17.2 - 17.2 * x + 5.02 * x ** 2
    elif x < 7: 
        return -242 + 95.5 * x - 6.67 * x ** 2
    elif x < 8.75:
        return -181 + 82.4 * x - 6.05 * x ** 2
    else:
        return 536 - 77.0 * x + 2.76 * x ** 2


def combine_indexes(oxygen: float, bod: float, cod: float, ammonia: float, solids: float, ph: float) -> float:
    """Join six sub-indexes into one WQI, using the DOE weights (they add to 1)."""
    return (0.22 * oxygen + 0.19 * bod + 0.16 * cod
            + 0.15 * ammonia + 0.16 * solids + 0.12 * ph)



def calculate_wqi(reading: dict) -> float:
    """ Return the Water Quality Index(0 to 100, higher is better)."""
    saturation = oxygen_saturation(reading["dissolved_oxygen"],
                                   reading["temperature"])
    wqi = combine_indexes(oxygen_index(saturation), bod_index(reading["bod"]),
                          cod_index(reading["cod"]), ammonia_index(reading["ammonia"]),
                          solids_index(reading["suspended_solids"]), 
                          ph_index(reading["ph"]))
    return round(max(0, min(100, wqi)), 1)


def river_status(wqi: float ) -> str:
    """Return the DOE status. The gaps 59-60 and 80-81 go to the worse group."""
    if wqi >= 81:
        return "Clean"
    elif wqi >= 60:
        return "Slightly polluted"
    else:
        return "Polluted"


def river_class(wqi: float) -> str:
    """Return the DOE water class, from I (best) to V (worst)."""
    if wqi > 92.7:
        return "I"
    elif wqi >= 76.5:
        return "II"
    elif wqi >= 51.9:
        return "III"
    elif wqi >= 31.0:
         return "IV"
    else:
        return "V"


def add_wqi(readings: list[dict]) -> list[dict]:
    """Add the WQI, where it came from, the status and the class to every reading.

    A WQI published by DOE is used as it is. Without one, we calculate it.
    """
    for reading in readings:
        if reading["published_wqi"] is not None:
            reading["wqi"] = reading["published_wqi"]
            reading["wqi_from"] = "Published"
        else:
            reading["wqi"] = calculate_wqi(reading)
            reading["wqi_from"] = "Calculated"
        reading["status"] = river_status(reading["wqi"])
        reading["class"] = river_class(reading["wqi"])
    return readings


# ---------- Alerts -----------

# Measurement: (highest value alloawed, alert). These are the NWQS Class III limits.
# Turbidity has no Class III limit, so its  Class II limit is used.
HIGH_LIMITS = {
    "bod": (6, "High BOD"),
    "cod": (50, "High COD"),
    "ammonia": (0.9, "High Ammonia"),
    "suspended_solids": (150, "High Solids"),
    "turbidity": (50, "High Turbidity"),
}

# Sub-index: (lowest value that is not "Polluted", alert), from EQR 2023, annex.
INDEX_LIMITS = {
    "bod_index": (80, "BOD polluted"),
    "ammonia_index": (71, "Ammonia polluted"),
    "solids_index": (70, "Solids polluted"),
}


def find_alerts(reading: dict) -> list[str]:
    """List every problem of one reading. Values that are missing are skipped."""
    alerts = []
    if reading["wqi"] < 60:
        alerts.append("WQI polluted")
    for column in INDEX_LIMITS:
        limit, message = INDEX_LIMITS[column]
        if reading[column] is not None and reading[column] < limit:
            alerts.append(message)
    for column in HIGH_LIMITS:
        limit, message = HIGH_LIMITS[column]
        if reading[column] is not None and reading[column] > limit:
            alerts.append(message)
    oxygen = reading["dissolved_oxygen"]
    if oxygen is not None and oxygen < 3:
        alerts.append("Low oxygen")
    ph = reading["ph"]
    if ph is not None and (ph < 5 or ph > 9):
        alerts.append("Unsafe pH")
    return alerts


# ---------- Searching and filtering ---------

def search_records(records: list[dict], word: str) -> list[dict]:
    """Return the records that contain the word in any column (linear search)."""
    word = word.strip().lower()
    found = []
    for record in records:
        all_text = " ".join(str(value) for value in record.values()
                            if value is not None)
        if word in all_text.lower():
            found.append(record)
    return found


def filter_records(records: list[dict], river: str, date_column: str,
                    start: str = "", end: str = "") -> list[dict]:
    """Keep the records of one river ('All' keeps every river) between two dates."""
    kept = []
    for record in records:
        if river != "All" and record["river"] != river:
            continue
        if start != "" and record[date_column] < start:
            continue
        if end and record[date_column] > end:
            continue
        kept.append(record)
    return kept


# ---------- Statistics ---------

def summarise(values: list[float]) -> dict:
    """Return the count, mean, median, standard deviation, minimum and maximum."""
    if len(values) == 0:
        return {"count": 0, "mean": 0, "median": 0, "std_dev": 0, 
                "minimum": 0, "maximum": 0}
    if len(values) == 1:
        std_dev = 0
    else:
        std_dev = statistics.stdev(values)
    return {
        "count": len(values),
        "mean": round(statistics.mean(values), 2),
        "median": round(statistics.median(values), 2),
        "std_dev": round(std_dev, 2),
        "minimum": min(values),
        "maximum": max(values),
    }


def count_by(records: list[dict], column: str) -> dict:
    """Count how often each value appears, with the most frequent first."""
    counts = {}
    for record in records:
        key = record[column]
        counts[key] = counts.get(key, 0) + 1
    ordered_keys = sorted(counts, key=counts.get, reverse=True)
    return {key: counts[key] for key in ordered_keys}


def median_by(readings: list[dict], column: str) -> list[tuple[str, float]]:
    """Return the median WQI of each group, with the worst group first.

    DOE also uses the median of the samplings (EQR 2023), because one very bad
    or very good day changes it less than it changes the mean.
    """
    groups = {}
    for reading in readings:
        key = reading[column]
        if key not in groups:
            groups[key] = []
        groups[key].append(reading["wqi"])

    medians = []
    for key in groups:
        medians.append((round(statistics.median(groups[key]), 1),key))
    medians.sort()
    return [(key, median) for median, key in medians]


def monthly_median(readings: list[dict]) -> list[tuple[str, float]]:
    """Return the median WQI of each month, in time order."""
    for reading in readings:
        reading["month"] = reading["reading_date"][:7]
    return sorted(median_by(readings, "month"))

def yearly_median(yearly: list[dict], river: str) -> list[tuple[str, float]]:
    """Return the median yearly WQI of one river ('All' keeps every river)."""
    kept = filter_records(yearly, river, "year")
    return sorted(median_by(kept, "year"))



def weakest_indexes(readings: list[dict]) -> list[tuple[str, float]]:
    """Return the median of each DOE sub-index, with the weakest first."""
    names = {"oxygen_index": "Oxygen", "bod_index": "BOD", "cod_index": "COD",
                "ammonia_index": "Ammonia", "solids_index": "Solids", "ph_index": "pH"}
    results = []
    for column in names:
        values = [r[column] for r in readings if r[column] is not None]
        if len(values) > 0:
            results.append((round(statistics.median(values), 1), names[column]))
    results.sort()
    return [(name, median) for median, name in results]


def wqi_trend(readings: list[dict]) -> float:
    """Return the WQI change per 30 days, using the least-squares slope."""
    if len(readings) < 2:
        return 0
    first_day = date.fromisoformat(readings[0]["reading_date"])
    x = []
    y = []
    for reading in readings:
        day = date.fromisoformat(reading["reading_date"])
        x.append((day - first_day).days/30)
        y.append(reading["wqi"])

    mean_x = statistics.mean(x)
    mean_y = statistics.mean(y)
    top = 0
    bottom = 0
    for i in range(len(x)):
        top = top + (x[i] - mean_x) * (y[i] - mean_y)
        bottom = bottom + (x[i] - mean_x) ** 2
    if bottom == 0:
        return 0
    return round(top / bottom, 2)


def describe_trend(slope: float) -> str:
    """Turn the trend number into words. The 0.5 cut-off is our own choice."""
    if slope >= 0.5:
        return "Improving"
    elif slope <= -0.5:
        return "Getting worse"
    else:
        return "Stable"


def find_outliers(readings: list[dict]) -> list[dict]:
    """Return readings far below the usual WQI of their own station.

    "Far" means more than 1.5 standard deviations under the mean. This is our own
    choice: with only six samplings, 2 standard deviations is almost never reached.
    """
    stations = {}
    for reading in readings:
        name = reading["station"]
        if name not in stations:
            stations[name] = []
        stations[name].append(reading)

    outliers = []
    for name in stations:
        summary = summarise([reading["wqi"] for reading in stations[name]])
        limit = summary["mean"] - 1.5 * summary["std_dev"]
        for reading in stations[name]:
            if reading["wqi"] < limit:
                outliers.append(reading)
    return outliers