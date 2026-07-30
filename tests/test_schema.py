import os
import sqlite3
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

import main


def test_init_db_adds_missing_date_column(tmp_path):
    db_path = tmp_path / 'expenses.db'
    conn = sqlite3.connect(db_path)
    conn.execute('CREATE TABLE expenses (id INTEGER PRIMARY KEY AUTOINCREMENT, amount REAL NOT NULL, category TEXT NOT NULL)')
    conn.commit()
    conn.close()

    main.DB_PATH = str(db_path)
    main.init_db()

    conn = sqlite3.connect(db_path)
    columns = [row[1] for row in conn.execute('PRAGMA table_info(expenses)')]
    conn.close()

    assert 'date' in columns
