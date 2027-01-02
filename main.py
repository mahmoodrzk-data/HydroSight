"""main.py - start HydroSight here: python main.py"""

import sqlite3

from seed_data import add_sample_data
from tkinter_app import run_app


def main() -> None:
    """Prepare the database, then open the desktop app."""
    try:
        add_sample_data()
    except (sqlite3.Error, OSError) as error:
        print(f"HydroSight could not open its database: {error}")
        return
    run_app()


if __name__ == "__main__":
    main()