"""gui_helpers.py - small Tkinter tools used by every tab."""

import tkinter as tk
from tkinter import ttk

BLUE = "#0B5C7A"
LIGHT = "#F4F8FA"
WHITE = "#FFFFFF"
GREY = "#5F6B73"
STATUS_COLOURS = {"Clean": "#2E7D32", "Slightly polluted": "#B26A00",
                  "Polluted": "#C62828"}


def set_style() -> None:
   """Choose the fonts and colours used by the whole app."""
   style = ttk.Style()
   style.theme_use("clam")
   style.configure(".", background=LIGHT, font=("Segoe UI", 10))
   style.configure("TNotebook.Tab", padding=(16, 8), background="#D9E2E7")
   style.map("TNotebook.Tab", background=[("selected", WHITE)],
             foreground=[("selected", BLUE)])
   style.configure("Treeview", background=WHITE, fieldbackground=WHITE, rowheight=26)
   style.configure("Treeview.Heading", background=BLUE, foreground=WHITE,
                   font=("Segoe UI", 10, "bold"))
   style.map("Treeview.Heading", background=[("active", BLUE)])
   style.configure("TButton", padding=6)


def make_form(parent: ttk.Frame, fields: list[tuple]) -> dict:
   """Draw one label and one box for each field.

   Each field is (name, label, choices). If choices is None the box is a
   typing box, otherwise it is a drop-down list.
   Returns a dictionary: field name -> box.
   """
   boxes = {}
   for row in range(len(fields)):
    name, label, choices = fields[row]
    ttk.Label(parent, text=label).grid(row=row, column=0, sticky="w", pady=4)
    if choices is None:
         box = ttk.Entry(parent, width=20)
    else:
        box = ttk.Combobox(parent, width=18, values=choices, state="readonly")
    box.grid(row=row, column=1, padx=8, pady=4)
    boxes[name] = box
   return boxes


def read_form(boxes: dict) -> dict:
   """Return what is typed in every box."""
   return {name: boxes[name].get() for name in boxes}


def write_box(box: ttk.Entry, text: str) -> None:
   """Replace the content of one box. A missing value gives an empty box."""
   if text is None:
      text = ""
   if isinstance(box, ttk.Combobox):
      box.set(text)
   else:
      box.delete(0, tk.END)
      box.insert(0, text)


def make_table(parent: ttk.Frame, columns: list[tuple], height: int = 10) -> ttk.Treeview:
   """Draw a table with scroll bars. Each column is (name, heading, width)."""
   frame = ttk.Frame(parent)
   frame.pack(fill="both", expand=True)
   names = [column[0] for column in columns]
   table = ttk.Treeview(frame, columns=names, show="headings", height=height)
   for name, heading, width in columns:
      table.heading(name, text=heading)
      table.column(name, width=width, anchor="w")
   scroll = ttk.Scrollbar(frame, orient="vertical", command=table.yview)
   wide_scroll = ttk.Scrollbar(frame, orient="horizontal", command=table.xview)
   table.configure(yscrollcommand=scroll.set, xscrollcommand=wide_scroll.set)
   scroll.pack(side="right", fill="y")
   wide_scroll.pack(side="bottom", fill="x")
   table.pack(side="left", fill="both", expand=True)
   return table


def fill_table(table: ttk.Treeview, records: list[dict], id_column: str) -> None:
   """Empty the table, then add one line for each record."""
   table.delete(*table.get_children())
   for record in records:
      values = []
      for name in table["columns"]:
         if record[name] is None:
            values.append("")
         else:
            values.append(record[name])
      table.insert("", "end", 
iid=str(record[id_column]), values=values)


def draw_line_chart(canvas: tk.Canvas, points: list[tuple[str, float]]) -> None:
   """Draw the WQI of each month or year as a line chart on a 0-100 scale."""
   canvas.delete("all")
   width = max(canvas.winfo_width(), 400)
   height = max(canvas.winfo_height(), 200)
   left = 40
   top = 20
   bottom = height - 30
   chart_height = bottom - top

   for level in [0, 20, 40, 60, 80, 100]:
      y = bottom - level / 100 * chart_height
      canvas.create_line(left, y, width - 20, y, fill="#D9E2E7")
      canvas.create_text(left - 8, y, text=str(level), anchor="e", fill=GREY)

   if len(points) == 0:
      canvas.create_text(width / 2, height / 2, text="No readings to show", fill=GREY)
      return

   gap = (width - left - 60) / max(len(points) - 1, 1)
   old_x = 0
   old_y = 0
   for i in range(len(points)):
      label, wqi = points[i]
      x = left + 20 + i * gap
      y = bottom - wqi / 100 * chart_height
      if i > 0:
         canvas.create_line(old_x, old_y, x, y, fill=BLUE, width=3)
      canvas.create_oval(x - 4, y - 4, x + 4, y + 4, fill=BLUE, outline=WHITE)
      canvas.create_text(x, y - 14, text=str(wqi), fill=GREY)
      # Skip some labels when there are too many to fit.
      if i % (len(points) // 13 + 1) == 0:
         canvas.create_text(x, bottom + 14, text=label, fill=GREY)
      old_x = x
      old_y = y

