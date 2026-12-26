"""Read-only SQL access, enforced by SQLite itself rather than by string matching."""
import sqlite3
import time
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent.parent / "database" / "sample.db"
ALLOWED_TABLES = {"complaints"}
ALLOWED_FUNCTIONS = {"count", "sum", "avg", "min", "max", "lower", "upper",
                     "length", "round", "coalesce", "like", "date", "strftime"}
MAX_ROWS = 100
TIMEOUT_SECONDS = 2


def _authorize(action, arg1, arg2, db_name, source):
    if action == sqlite3.SQLITE_SELECT:
        return sqlite3.SQLITE_OK
    if action == sqlite3.SQLITE_READ and arg1 in ALLOWED_TABLES:
        return sqlite3.SQLITE_OK
    if action == sqlite3.SQLITE_FUNCTION and arg2.lower() in ALLOWED_FUNCTIONS:
        return sqlite3.SQLITE_OK
    return sqlite3.SQLITE_DENY


def run_query(query: str) -> dict:
    query = query.strip()
    if not query.lower().startswith("select"):
        raise ValueError("Only SELECT queries are allowed.")
    if not DB_PATH.exists():
        raise ValueError("Database missing. Run: python database/init_db.py")

    con = sqlite3.connect(f"{DB_PATH.as_uri()}?mode=ro", uri=True)
    try:
        con.set_authorizer(_authorize)
        deadline = time.monotonic() + TIMEOUT_SECONDS
        con.set_progress_handler(lambda: time.monotonic() > deadline, 1000)
        cur = con.execute(query)  # execute() rejects multiple statements
        rows = cur.fetchmany(MAX_ROWS + 1)
        columns = [c[0] for c in cur.description]
    except (sqlite3.Error, sqlite3.Warning) as exc:
        raise ValueError(f"Query rejected: {exc}") from exc
    finally:
        con.close()

    records = [dict(zip(columns, r)) for r in rows[:MAX_ROWS]]
    return {"row_count": len(records), "truncated": len(rows) > MAX_ROWS, "rows": records}
