import os
import sqlite3
import time
from pathlib import Path


def initialize_database(db_path):
    parent = Path(db_path).parent
    if str(parent) != ".":
        parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(db_path) as database:
        database.execute(
            "CREATE TABLE IF NOT EXISTS memories "
            "(id INTEGER PRIMARY KEY, content TEXT NOT NULL, "
            "created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP)"
        )


def main():
    db_path = os.environ.get("FRIDAY_DB", "friday.db")
    initialize_database(db_path)
    print(f"FRIDAY is starting in her box.")
    print(f"Database location: {db_path}")
    print(
        f"API Key configured: {'Yes' if os.environ.get('FRIDAY_API_KEY') else 'No'}")
    # In a real app, you'd start your web server or bot loop here.
    while True:
        time.sleep(60)


if __name__ == "__main__":
    main()
