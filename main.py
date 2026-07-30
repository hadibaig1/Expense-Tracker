# We are going to create a Sample MCP Server
import os
import sqlite3

from fastmcp import FastMCP

DB_PATH = os.path.join(os.path.dirname(__file__), "expenses.db")

mcp = FastMCP(name="Expense Tracker")


def _table_exists(conn, table_name):
    row = conn.execute(
        "SELECT name FROM sqlite_master WHERE type='table' AND name=?",
        (table_name,),
    ).fetchone()
    return row is not None


def _column_names(conn, table_name):
    rows = conn.execute(f"PRAGMA table_info({table_name})").fetchall()
    return {row[1] for row in rows}


def init_db():
    with sqlite3.connect(DB_PATH) as conn:
        if _table_exists(conn, "expense") and not _table_exists(conn, "expenses"):
            conn.execute(
                """
                CREATE TABLE expenses_new (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    date TEXT,
                    amount REAL,
                    category TEXT,
                    subcategory TEXT DEFAULT '',
                    note TEXT DEFAULT ''
                )
                """
            )
            conn.execute(
                """
                INSERT INTO expenses_new (id, date, amount, category, subcategory, note)
                SELECT id, data, amount, catgeory, subcategory, note
                FROM expense
                """
            )
            conn.execute("DROP TABLE expense")
            conn.execute("ALTER TABLE expenses_new RENAME TO expenses")

        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS expenses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                date TEXT NOT NULL,
                amount REAL NOT NULL,
                category TEXT NOT NULL,
                subcategory TEXT DEFAULT '',
                note TEXT DEFAULT ''
            )
            """
        )

        columns = _column_names(conn, "expenses")
        if "date" not in columns:
            conn.execute("ALTER TABLE expenses ADD COLUMN date TEXT")
        if "amount" not in columns:
            conn.execute("ALTER TABLE expenses ADD COLUMN amount REAL")
        if "category" not in columns:
            conn.execute("ALTER TABLE expenses ADD COLUMN category TEXT")
        if "subcategory" not in columns:
            conn.execute("ALTER TABLE expenses ADD COLUMN subcategory TEXT DEFAULT ''")
        if "note" not in columns:
            conn.execute("ALTER TABLE expenses ADD COLUMN note TEXT DEFAULT ''")

        conn.commit()


init_db()


@mcp.tool
def add_expense(date, amount, category, subcategory="", note=""):
    """Add a new expense entry to the database"""
    with sqlite3.connect(DB_PATH) as conn:
        cur = conn.execute(
            "INSERT INTO expenses(date, amount, category, subcategory, note) VALUES (?,?,?,?,?)",
            (date, amount, category, subcategory, note),
        )
        return {"status": "ok", "id": cur.lastrowid}


@mcp.tool
def list_expenses():
    """List all expense entries from the database"""
    with sqlite3.connect(DB_PATH) as conn:
        cur = conn.execute(
            "SELECT id, date, amount, category, subcategory, note FROM expenses ORDER BY id ASC"
        )
        cols = [d[0] for d in cur.description]
        return [dict(zip(cols, r)) for r in cur.fetchall()]


if __name__ == "__main__":
    mcp.run()
