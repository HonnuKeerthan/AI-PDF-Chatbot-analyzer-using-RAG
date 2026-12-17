import sqlite3
from config import DB

def query(sql, args=()):
    """Run one statement safely (parameterised) and return the rows."""
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    try:
        with con:
            return con.execute(sql, args).fetchall()
    finally:
        con.close()

for table in (
    "users(id INTEGER PRIMARY KEY, username TEXT UNIQUE, password BLOB)",
    "sessions(token TEXT PRIMARY KEY, user_id INTEGER, expires REAL)",
    "docs(id TEXT PRIMARY KEY, user_id INTEGER, name TEXT, size INTEGER)",
    "messages(id INTEGER PRIMARY KEY, user_id INTEGER, role TEXT, text TEXT, sources TEXT)",
):
    query(f"CREATE TABLE IF NOT EXISTS {table}")
