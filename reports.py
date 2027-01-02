"""reports.py - writes a text summary and CSV files into the exports folder."""

import csv
from datetime import datetime
from pathlib import Path

import analytics
from database import PROJECT_FOLDER

EXPORT_FOLDER = PROJECT_FOLDER / "exports"


def make_file_name(name: str, ending: str) -> Path:
    """Return a path that includes the time, so old reports are not replaced."""
    EXPORT_FOLDER.mkdir(exist_ok=True)
    time_text = datetime.now().strftime("%Y%m%d_%H%M%S")
    return EXPORT_FOLDER / f"{name}_{time_text}.{ending}"


def export_csv(records: list[dict], name: str) -> Path:
    """Write a list of dictionaries to a CSV file and return its path."""
    if len(records) == 0:
        raise ValueError("There are no records to export.")
    path = make_file_name(name, "csv")
    # utf-8-sig helps Excel to show special characters correctly.
    with open(path, "w", newline="", encoding="utf-8-sig") as file:
        writer = csv.DictWriter(file, fieldnames=list(records[0].keys()))
        writer.writeheader()
        writer.writerows(records)
    return path


def build_summary(readings: list[dict], incidents: list[dict]) -> str:
    """Build the summary report as one long piece of text."""
    if len(readings) == 0:
        raise ValueError("There are no readings to report.")

    summary = analytics.summarise([reading["wqi"] for reading in readings])
    slope = analytics.wqi_trend(readings)
    sources = analytics.count_by(readings, "data_source")

    lines = []
    lines.append("HYDROSIGHT RIVER QUALITY SUMMARY")
    lines.append("=" * 50)
    lines.append(f"Created : {datetime.now():%Y-%m-%d %H:%M}")
    lines.append(f"Period : {readings[0]['reading_date']} to "
                 f"{readings[-1]['reading_date']}")
    lines.append(f"Data sources : {', '.join(sources)}")
    if "Practice" in sources:
        lines.append("WARNING : includes practice entries. These are not real")
        lines.append(" measurements of the rivers named below.")

    lines.append("")
    lines.append("1. WATER QUALITY INDEX (0-100, higher is better)")
    lines.append(f"Readings {summary['count']} | median {summary['median']} | "
                f"mean {summary['mean']} | std dev {summary['std_dev']}")
    lines.append(f"Lowest {summary['minimum']} | highest {summary['maximum']}")
    lines.append(f"Trend: {analytics.describe_trend(slope)} "
                 f"({slope:+} per 30 days)")

    lines.append("")
    lines.append("2. MEDIAN WQI, WORST FIRST")
    for column in ("river", "station"):
        lines.append(f"By {column}:")
        for name, median in analytics.median_by(readings, column):
            lines.append(f"{name:<28}{median:>6} {analytics.river_status(median)}")

    weakest = analytics.weakest_indexes(readings)
    if len(weakest) > 0:
        lines.append("")
        lines.append("3. WHAT LOWERS THE WQI (median DOE sub-index, 100 is best)")
        for name, median in weakest:
            lines.append(f"{name:<28}{median:>6}")

    lines.append("")
    lines.append("4. POLLUTION INCIDENTS")
    lines.append(f"Total: {len(incidents)}")
    for name, count in analytics.count_by(incidents, "incident_type").items():
        lines.append(f"{name:<28}{count:>6}")
    lines.append("By station:")
    for name, count in analytics.count_by(incidents, "station").items():
        lines.append(f"{name:<28}{count:>6}")

    lines.append("")
    lines.append("5. ALERTS (DOE 'Polluted' range, or worse than NWQS Class III)")
    alert_lines = []
    for reading in readings:
        alerts = analytics.find_alerts(reading)
        if len(alerts) > 0:
            alert_lines.append(f"{reading['reading_date']} {reading['station']}: "
                               f"{', '.join(alerts)}")
    lines.append(f"Readings with alerts: {len(alert_lines)}. The latest 10 are:")
    for line in alert_lines[-10:]:
        lines.append(line)
    return "\n".join(lines)


def export_summary(readings: list[dict], incidents: list[dict]) -> Path:
    """Save the summary report to a TXT file and return its path."""
    text = build_summary(readings, incidents)
    path = make_file_name("summary", "txt")
    with open(path, "w", encoding="utf-8") as file:
        file.write(text)
    return path

