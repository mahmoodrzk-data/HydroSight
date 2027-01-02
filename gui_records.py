"""gui_records.py - the four tabs for adding, viewing, editing and deleting.

 The four tabs look and behave the same, so one function builds them all.
 Each tab only gives its own fields, columns and database functions.
 """

import sqlite3
from datetime import date
from tkinter import messagebox, ttk
from typing import Callable

import analytics
import operations
import reports
import validation
from gui_helpers import fill_table, make_form, make_table, read_form, write_box

ERRORS = (ValueError, sqlite3.Error, OSError)


def get_choices(name: str) -> list[str]:
    """Return drop-down items such as '3 - Penchala 2BKLG019'."""
    if name == "river":
        return [f"{r['river_id']} - {r['name']}" for r in operations.get_rivers()]
    else:
        return [f"{s['station_id']} - {s['name']}" for s in operations.get_stations()]

    
def build_record_tab(notebook: ttk.Notebook, title: str, id_column: str,
                         fields: list[tuple], columns: list[tuple],
                         actions: dict) -> Callable:
    """Build one tab and return the function that reloads its table.

    actions holds the five functions of this tab:
    "check", "add", "get", "update" and "delete".
    """
    tab = ttk.Frame(notebook, padding=12)
    notebook.add(tab, text=title)
    left = ttk.Frame(tab)
    left.pack(side="left", fill="y", padx=(0, 16))
    right = ttk.Frame(tab)
    right.pack(side="left", fill="both", expand=True)

    # ----- What the user sees -----
    form = ttk.Frame(left)
    form.pack()
    boxes = make_form(form, fields)
    buttons = ttk.Frame(left)
    buttons.pack(fill="x", pady=12)
    message = ttk.Label(left, text="", foreground="#2E7D32", wraplength=300)
    message.pack(anchor="w")

    top = ttk.Frame(right)
    top.pack(fill="x", pady=(0, 8))
    ttk.Label(top, text="Search").pack(side="left")
    search_box = ttk.Entry(top, width=30)
    search_box.pack(side="left", padx=8)
    counter = ttk.Label(top, text="")
    counter.pack(side="right")
    table = make_table(right, columns)

    # ----- What happens when the user does something -----
    def refresh(event=None) -> None:
        """Load the records again and show the ones that match the search."""
        try:
            records = actions["get"]()
            for name in ("river", "station"):
                if name in boxes:
                    boxes[name].configure(values=get_choices(name))
        except ERRORS as error:
            messagebox.showerror("HydroSight", str(error))
            return
        found = analytics.search_records(records, search_box.get())
        fill_table(table, found, id_column)
        counter.configure(text=f"{len(found)} of {len(records)} records")

    def clear() -> None:
        """Empty the form."""
        table.selection_set([])
        for name in boxes:
            write_box(boxes[name], "")
            if name.endswith("_date"):
                write_box(boxes[name], date.today().isoformat())

    def selected_id() -> int:
        """Return the id of the selected line."""
        if len(table.selection()) == 0:
            raise ValueError("Please select a record in the table first.")
        return int(table.selection()[0])

    def show_selected(event=None) -> None:
        """Copy the selected record into the form."""
        if len(table.selection()) == 0:
            return
        try:
            records = actions["get"]()
        except ERRORS as error:
            messagebox.showerror("HydroSight", str(error))
            return
        for record in records:
            if record[id_column] == selected_id():
                for name in boxes:
                    text = record[name]
                    if name in ("river", "station"):
                        text = f"{record[name + '_id']} - {record[name]}"
                    write_box(boxes[name], text)

    def add() -> None:
        """Check the form, then save a new record."""
        try:             
            actions["add"](actions["check"](read_form(boxes)))
        except ERRORS as error:
            messagebox.showerror("Please check", str(error))
            return
        clear()
        refresh()
        message.configure(text="New record saved.")

    def update() -> None:   
        """Check the form, then change the selected record."""
        try:
            row_id = selected_id()
            actions["update"](row_id, actions["check"](read_form(boxes)))
        except ERRORS as error:
            messagebox.showerror("Please check", str(error))
            return
        clear()
        refresh()
        message.configure(text=f"Record {row_id} updated.")

    def delete() -> None:
        """Ask first, then delete the selected record."""
        try:
            row_id = selected_id()
            if not messagebox.askyesno("Delete", f"Delete record {row_id}?"):
                return
            actions["delete"](row_id)
        except ERRORS as error:
            messagebox.showerror("Please check", str(error))
            return
        clear()
        refresh()
        message.configure(text=f"Record {row_id} deleted.")

    def export() -> None:
        """Save the records that match the search to a CSV file."""
        try:
            found = analytics.search_records(actions["get"](), search_box.get())  
            path = reports.export_csv(found, title.lower())
        except ERRORS as error:
            messagebox.showerror("HydroSight", str(error))
            return
        message.configure(text=f"Saved exports/{path.name}")

    # ----- Connect the buttons to the functions above -----
    ttk.Button(buttons, text="Add", command=add).grid(row=0, column=0, padx=2)
    ttk.Button(buttons, text="Update", command=update).grid(row=0, column=1, padx=2)
    ttk.Button(buttons, text="Delete", command=delete).grid(row=0, column=2, padx=2)
    ttk.Button(buttons, text="Clear", command=clear).grid(row=1, column=0, padx=2, pady=4)
    ttk.Button(buttons, text="Export CSV", command=export).grid(row=1, column=1, padx=2)
    search_box.bind("<KeyRelease>", refresh)
    table.bind("<<TreeviewSelect>>", show_selected)
    clear()
    return refresh


def build_rivers_tab(notebook: ttk.Notebook) -> Callable:
    """Build the Rivers tab."""
    fields = [("name", "River name", None), ("state", "State", None)]
    columns = [("river_id", "ID", 60), ("name", "River", 260), ("state", "State", 200)]
    actions = {"check": validation.check_river, "add": operations.add_river,
               "get": operations.get_rivers, "update": operations.update_river,
               "delete": operations.delete_river}
    return build_record_tab(notebook, "Rivers", "river_id", fields, columns, actions)


def build_stations_tab(notebook: ttk.Notebook) -> Callable:
    """Build the Stations tab."""
    fields = [("river", "River", []), ("name", "Station name", None),
              ("location", "Location", None)]
    columns = [("station_id", "ID", 60), ("river", "River", 180),
               ("name", "Station", 240), ("location", "Location", 240)]
    actions = {"check": validation.check_station, "add": operations.add_station,
                "get": operations.get_stations, "update": operations.update_station,
                "delete": operations.delete_station}
    return build_record_tab(notebook, "Stations", "station_id", fields, columns, actions)


def get_readings_with_wqi() -> list[dict]:
    """Read all readings and add the WQI, status and class."""
    return analytics.add_wqi(operations.get_readings())


def build_readings_tab(notebook: ttk.Notebook) -> Callable:
    """Build the Readings tab."""
    fields = [("station", "Station", []), ("reading_date", "Date (YYYY-MM-DD)", None),
              ("published_wqi", "Published WQI (or leave empty)", None)]
    for column in validation.READING_LIMITS:
        label = validation.READING_LIMITS[column][0]
        fields.append((column, label, None))
    fields.append(("data_source", "Data source", validation.DATA_SOURCES))
    columns = [("reading_id", "ID", 45), ("reading_date", "Date", 90),
               ("station", "Station", 160), ("wqi", "WQI", 50),
               ("status", "Status", 115), ("class", "Class", 55),
               ("wqi_from", "WQI from", 80),
               ("data_source", "Source", 110), ("dissolved_oxygen", "DO", 45),
               ("bod", "BOD", 45), ("cod", "COD", 45), ("ammonia", "AN", 45),
               ("suspended_solids", "TSS", 50), ("ph", "pH", 40),
               ("turbidity", "NTU", 50)]
    actions = {"check": validation.check_reading, "add": operations.add_reading,
               "get": get_readings_with_wqi, "update": operations.update_reading,
               "delete": operations.delete_reading}
    return build_record_tab(notebook, "Readings", "reading_id", fields, columns, actions)


def build_incidents_tab(notebook: ttk.Notebook) -> Callable:
    """Build the Incidents tab."""
    fields = [("station", "Station", []), ("incident_date", "Date (YYYY-MM-DD)", None),
              ("incident_type", "Type", validation.INCIDENT_TYPES),
              ("severity", "Severity", validation.SEVERITIES),
              ("status", "Status", validation.STATUSES),
              ("description", "Description", None), ("source", "Source (link)", None)]
    columns = [("incident_id", "ID", 45), ("incident_date", "Date", 90),
               ("station", "Station", 160), ("incident_type", "Type", 110),
               ("severity", "Severity", 75), ("status", "Status", 100),
               ("description", "Description", 700), ("source", "Source", 700)]
    actions = {"check": validation.check_incident, "add": operations.add_incident,
               "get": operations.get_incidents, "update": operations.update_incident,
               "delete": operations.delete_incident}  
    return build_record_tab(notebook, "Incidents", "incident_id", fields, columns, actions)