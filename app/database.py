
"""Database configuration and initialization for NorthStar AI."""

import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "data" / "northstar.db"


def get_connection(db_path=DB_PATH):
    """Create a connection to the SQLite database."""
    db_path = Path(db_path)
    db_path.parent.mkdir(parents=True, exist_ok=True)

    connection = sqlite3.connect(db_path)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")

    return connection


def initialize_database(db_path=DB_PATH):
    """Create the healthcare resources table and indexes."""
    connection = get_connection(db_path)

    try:
        connection.executescript("""
            CREATE TABLE IF NOT EXISTS resources (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                organization TEXT NOT NULL,
                category TEXT NOT NULL,
                description TEXT NOT NULL,
                eligibility TEXT NOT NULL,
                location TEXT NOT NULL,
                phone TEXT,
                website TEXT NOT NULL,
                source_url TEXT NOT NULL,
                verified_at TEXT NOT NULL,
                is_active INTEGER NOT NULL DEFAULT 1
                    CHECK (is_active IN (0, 1)),
                UNIQUE(name, organization, location)
            );

            CREATE INDEX IF NOT EXISTS idx_resources_category
            ON resources(category);

            CREATE INDEX IF NOT EXISTS idx_resources_location
            ON resources(location);
        """)

        connection.commit()

    finally:
        connection.close()


if __name__ == "__main__":
    initialize_database()
    print(f"Database initialized successfully: {DB_PATH}")
