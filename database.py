import sqlite3
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

DB_PATH = os.path.join(BASE_DIR, "evidence.db")


def create_database():

    conn = sqlite3.connect(DB_PATH)

    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS evidence (

            id INTEGER PRIMARY KEY AUTOINCREMENT,

            evidence_id TEXT UNIQUE,

            filename TEXT,

            stored_filename TEXT,

            file_hash TEXT,

            extracted_text TEXT,

            upload_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP

        )
    """)

    # Check existing database columns

    columns = [
        row[1] for row in cursor.execute(
            "PRAGMA table_info(evidence)"
        ).fetchall()
    ]

    # Add extracted_text if it does not exist

    if "extracted_text" not in columns:

        cursor.execute("""
            ALTER TABLE evidence
            ADD COLUMN extracted_text TEXT
        """)

    conn.commit()

    conn.close()