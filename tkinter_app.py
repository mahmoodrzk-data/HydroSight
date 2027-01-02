"""tkinter_app.py - the main window, the Dashboard tab and the Report tab."""

import tkinter as tk
from tkinter import messagebox, ttk
from typing import Callable

import analytics
import operations
import reports
import validation
from gui_helpers import (BLUE, GREY, STATUS_COLOURS, WHITE, draw_line_chart,
                         fill_table, make_table, set_style, write_box)
from gui_records import (ERRORS, build_incidents_tab, build_readings_tab,
                         build_rivers_tab, build_stations_tab,
                         get_readings_with_wqi)


def make_card(parent: ttk.Frame, title: str) -> tk.Label:
    """Draw a white card and return the label that shows its value."""
    card = tk.Frame(parent, bg=WHITE, padx=16, pady=10)
    card.pack(side="left", fill="x", expand=True, padx=4)
    tk.Label(card, text=title, bg=WHITE, fg=GREY, font=("Segoe UI", 10)).pack(anchor="w")
    value = tk.Label(card, text="-", bg=WHITE, fg=BLUE, font=("Segoe UI", 16, "bold"))
    value.pack(anchor="w")
    return value


def build_dashboard_tab(notebook: ttk.Notebook) -> Callable:
    """Build the Dashboard tab and return the function that reloads it."""
    tab = ttk.Frame(notebook, padding=12)
    notebook.add(tab, text="Dashboard")

    # ----- Filters -----
    filters = ttk.Frame(tab)
    filters.pack(fill="x", pady=(0, 10))
    ttk.Label(filters, text="River").pack(side="left")
    river_box = ttk.Combobox(filters, width=22, state="readonly")
    river_box.set("All")
    river_box.pack(side="left", padx=8)
    ttk.Label(filters, text="From").pack(side="left")
    start_box = ttk.Entry(filters, width=12)
    start_box.pack(side="left", padx=8)
    ttk.Label(filters, text="To").pack(side="left")
    end_box = ttk.Entry(filters, width=12)
    end_box.pack(side="left", padx=8)
    ttk.Label(filters, text="Chart").pack(side="left")
    chart_box = ttk.Combobox(filters, width=16, state="readonly",
                             values=["By month", "By year"])
    chart_box.set("By month")
    chart_box.pack(side="left", padx=8)
    note = ttk.Label(filters, text="", foreground="#B26A00")
    note.pack(side="right")

    # ----- Cards, chart and tables -----
    cards = ttk.Frame(tab)
    cards.pack(fill="x", pady=(0, 10))
    median_card = make_card(cards, "Median WQI")
    status_card = make_card(cards, "Status")
    trend_card = make_card(cards, "Trend per 30 days")
    spread_card = make_card(cards, "Mean / std dev")
    alert_card = make_card(cards, "Readings with alerts")
    incident_card = make_card(cards, "Incidents")

    chart_title = ttk.Label(tab, text="")
    chart_title.pack(anchor="w")
    canvas = tk.Canvas(tab, bg=WHITE, height=210, highlightthickness=0)
    canvas.pack(fill="x", pady=(4, 4))
    weakest_label = ttk.Label(tab, text="")
    weakest_label.pack(anchor="w", pady=(0, 10))

    lower = ttk.Frame(tab)
    lower.pack(fill="both", expand=True)
    left = ttk.Frame(lower)
    left.pack(side="left", fill="both", expand=True, padx=(0, 10))
    ttk.Label(left, text="Stations, worst first").pack(anchor="w")
    rank_table = make_table(left, [("station", "Station", 200), ("wqi", "Median", 60),
                                   ("status", "Status", 120),
                                   ("incidents", "Incidents", 70)], 6)
    right = ttk.Frame(lower)
    right.pack(side="left", fill="both", expand=True)
    ttk.Label(right, text="Latest alerts and unusual readings").pack(anchor="w")
    alert_table = make_table(right, [("reading_date", "Date", 90),
                                     ("station", "Station", 190),
                                     ("problem", "Problem", 300)], 6)

    def refresh(event=None) -> None:
        """Read the filters, do the calculations and show the results."""
        try:
            start = start_box.get().strip()
            end = end_box.get().strip()
            if start != "":
                start = validation.check_date(start)
            if end != "":
                end = validation.check_date(end)
            river = river_box.get()
            river_box.configure(
                values=["All"] + [r["name"] for r in operations.get_rivers()])
            readings = analytics.filter_records(get_readings_with_wqi(), river,
                                                "reading_date", start, end)
            incidents = analytics.filter_records(operations.get_incidents(), river,
                                                 "incident_date", start, end)
            yearly = operations.get_yearly_wqi()
        except ERRORS as error:
            messagebox.showerror("Please check", str(error))
            return
        show_cards(readings, incidents)
        show_chart(readings, yearly, river)
        show_stations(readings, incidents)
        show_alerts(readings)

    def show_chart(readings: list[dict], yearly: list[dict], river: str) -> None:
        """Draw the chosen chart and name the sub-indexes that lower the WQI."""
        scale = "(81-100 clean, 60-80 slightly polluted, 0-59 polluted)"
        if chart_box.get() == "By year":
            chart_title.configure(text=f"Median WQI by year, from DOE's Environmental "
                                       f"Quality Report 2023 {scale}. Dates not used.")
            draw_line_chart(canvas, analytics.yearly_median(yearly, river))
        else:
            chart_title.configure(text=f"Median WQI by month {scale}")
            draw_line_chart(canvas, analytics.monthly_median(readings))
        parts = [f"{name} {median}" for name, median in analytics.weakest_indexes(readings)]
        if len(parts) > 0:
            weakest_label.configure(text="What lowers the WQI (DOE sub-indexes, weakest "
                                         f"first, 100 is best): {', '.join(parts)}")
        else:
            weakest_label.configure(text="")

    def show_cards(readings: list[dict], incidents: list[dict]) -> None:
        """Put the main numbers on the cards."""
        summary = analytics.summarise([reading["wqi"] for reading in readings])
        slope = analytics.wqi_trend(readings)
        status = analytics.river_status(summary["median"])
        alerts = [r for r in readings if len(analytics.find_alerts(r)) > 0]
        incident_card.configure(text=len(incidents))
        note.configure(text="")
        if len(readings) == 0:
            for card in (median_card, status_card, trend_card, spread_card, alert_card):
                card.configure(text="-", fg=BLUE)
            return
        median_card.configure(text=summary["median"])
        status_card.configure(text=status, fg=STATUS_COLOURS[status])
        trend_card.configure(text=f"{slope:+} {analytics.describe_trend(slope)}")
        spread_card.configure(text=f"{summary['mean']} / {summary['std_dev']}")
        alert_card.configure(text=f"{len(alerts)} of {len(readings)}")
        if "Practice" in analytics.count_by(readings, "data_source"):
            note.configure(text="Includes PRACTICE entries, not real measurements")

    def show_stations(readings: list[dict], incidents: list[dict]) -> None:
        """Rank the stations from the lowest median WQI to the highest."""
        incident_counts = analytics.count_by(incidents, "station")
        rows = []
        for station, median in analytics.median_by(readings, "station"):
            rows.append({"station": station, "wqi": median,
                         "status": analytics.river_status(median),
                         "incidents": incident_counts.get(station, 0)})
        fill_table(rank_table, rows, "station")

    def show_alerts(readings: list[dict]) -> None:
        """List the newest readings that need attention first."""
        outlier_ids = [r["reading_id"] for r in analytics.find_outliers(readings)]
        rows = []
        for reading in reversed(readings):
            problems = analytics.find_alerts(reading)
            if reading["reading_id"] in outlier_ids:
                problems.append("Unusually low here")
            if len(problems) > 0:
                rows.append({"reading_id": reading["reading_id"],
                             "reading_date": reading["reading_date"],
                             "station": reading["station"],
                             "problem": ", ".join(problems)})
        fill_table(alert_table, rows, "reading_id")

    def reset() -> None:
        """Remove all filters."""
        river_box.set("All")
        write_box(start_box, "")
        write_box(end_box, "")
        refresh()

    ttk.Button(filters, text="Apply", command=refresh).pack(side="left", padx=4)
    ttk.Button(filters, text="Reset", command=reset).pack(side="left")
    river_box.bind("<<ComboboxSelected>>", refresh)
    chart_box.bind("<<ComboboxSelected>>", refresh)
    return refresh


def build_report_tab(notebook: ttk.Notebook) -> Callable:
    """Build the Report tab and return the function that reloads it."""
    tab = ttk.Frame(notebook, padding=12)
    notebook.add(tab, text="Report")
    top = ttk.Frame(tab)
    top.pack(fill="x", pady=(0, 8))
    message = ttk.Label(top, text="")
    message.pack(side="right")
    preview = tk.Text(tab, font=("Consolas", 10), bg=WHITE, relief="flat",
                      padx=12, pady=12)
    preview.pack(fill="both", expand=True)

    def refresh(event=None) -> None:
        """Show the summary report on the screen."""
        try:
            text = reports.build_summary(get_readings_with_wqi(),
                                         operations.get_incidents())
        except ERRORS as error:
            text = str(error)
        preview.configure(state="normal")
        preview.delete("1.0", tk.END)
        preview.insert("1.0", text)
        preview.configure(state="disabled")

    def save() -> None:
        """Save the summary report as a TXT file."""
        try:
            path = reports.export_summary(get_readings_with_wqi(),
                                          operations.get_incidents())
        except ERRORS as error:
            messagebox.showerror("HydroSight", str(error))
            return
        message.configure(text=f"Saved exports/{path.name}")

    ttk.Button(top, text="Save as TXT", command=save).pack(side="left")
    return refresh


def run_app() -> None:
    """Open the main window and wait for the user."""
    window = tk.Tk()
    window.title("HydroSight - River Quality Monitor")
    window.geometry("1340x760")
    set_style()
    tk.Label(window, text="HydroSight   River Quality and Pollution Monitor", bg=BLUE,
             fg=WHITE, font=("Segoe UI", 15, "bold"), anchor="w",
             padx=16, pady=10).pack(fill="x")
    notebook = ttk.Notebook(window)
    notebook.pack(fill="both", expand=True, padx=10, pady=10)

    # Each build function returns that tab's own refresh function.
    refresh_functions = [
        build_dashboard_tab(notebook), build_readings_tab(notebook),
        build_incidents_tab(notebook), build_stations_tab(notebook),
        build_rivers_tab(notebook), build_report_tab(notebook)]

    def tab_changed(event) -> None:
        """Reload a tab each time the user opens it."""
        window.update_idletasks()
        refresh_functions[notebook.index("current")]()

    notebook.bind("<<NotebookTabChanged>>", tab_changed)
    window.mainloop()
