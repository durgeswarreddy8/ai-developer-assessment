"""Create the sample maintenance database. Re-running it resets the data."""
import sqlite3
from pathlib import Path

DB = Path(__file__).with_name("sample.db")
ROWS = [
    (1, "CNC-01", "Spindle overheating", "high", "open", "2026-12-01"),
    (2, "PRESS-02", "Hydraulic oil leak", "high", "in_progress", "2026-12-04"),
    (3, "CONV-03", "Belt misalignment", "medium", "open", "2026-12-08"),
    (4, "COMP-01", "Unusual vibration", "low", "closed", "2026-12-10"),
    (5, "CNC-02", "Coolant pump failure", "high", "closed", "2026-12-15"),
]

with sqlite3.connect(DB) as con:
    con.execute("DROP TABLE IF EXISTS complaints")
    con.execute(
        "CREATE TABLE complaints (id INTEGER PRIMARY KEY, machine TEXT, "
        "issue TEXT, priority TEXT, status TEXT, reported_on TEXT)"
    )
    con.executemany("INSERT INTO complaints VALUES (?,?,?,?,?,?)", ROWS)
con.close()
print(f"Created {DB}")
