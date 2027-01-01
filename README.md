# HydroSight

A desktop app that records river water quality and pollution incidents, calculates
Malaysia's Water Quality Index (WQI) and exports reports. Built for the SIM2011
Structured Programming group assignment, Universiti Malaya.

> **The data is real and published.** 32 Department of Environment (DOE) river stations in
> Kuala Lumpur and Selangor: 192 samplings (Nov 2025 to Sep 2026), yearly results for 2019
> to 2023, and 11 reported pollution incidents. Every source is in
> [data/SOURCES.md](data/SOURCES.md).

## Run the app

You need Python 3.10 or newer. No other installation is needed on Windows.

```
python main.py
```

The database is created and filled from the CSV files in `data/` the first time.

## Run the tests

```
python -m unittest discover tests
```

## What it does

- Add, view, edit, delete and search rivers, stations, readings and incidents
- Check every number, date and choice before saving
- Calculate the WQI, status, class, median by month and year, and trend
- Flag readings in DOE's "Polluted" range or worse than National Water Quality Standards
  limits, and unusually low readings
- Show which sub-index lowers the WQI
- Export a TXT summary and CSV files to `exports/`

## Files

| File | Job |
|---|---|
| `main.py` | Starts the program |
| `database.py` | Opens SQLite and creates the tables |
| `validation.py` | Checks what the user typed |
| `operations.py` | Create, read, update and delete |
| `analytics.py` | WQI, statistics, trends and alerts |
| `reports.py` | Writes TXT and CSV files |
| `seed_data.py` | Loads the real data from the CSV files |
| `gui_helpers.py`, `gui_records.py`, `tkinter_app.py` | Desktop app |
| `data/` | Real data and its sources |
| `tests/` | Automatic checks, one or two files for each part |

![Database design](docs/er_diagram.png)

## Limits

- This is a student prototype. It is not used or checked by DOE.
- DOE publishes the finished WQI, not the laboratory results in mg/L, so those boxes are
  empty for DOE readings.
- Six samplings a year show the river only at those moments.
- The WQI does not include turbidity, metals or bacteria, so a good score does not mean
  that water is safe to drink or swim in.
- Dissolved oxygen saturation assumes fresh water at sea level.

## Sources and AI use

Data: see [data/SOURCES.md](data/SOURCES.md). WQI equations, status ranges and NWQS limits:
Department of Environment Malaysia, *Environmental Quality Report 2023*, annex.

An AI assistant helped direct our idea and explain this code. The team studied, created, ran
and tested it.
