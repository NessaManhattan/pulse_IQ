import sqlite3
from pathlib import Path
from flask import current_app

def get_db_connection():
    database = current_app.config["CLARITY_DATABASE"]
    connection = sqlite3.connect(database)
    connection.row_factory = sqlite3.Row
    return connection

def init_db(app):
    Path(app.config["CLARITY_DATABASE"]).parent.mkdir(parents=True, exist_ok=True)
    with app.app_context():
        with get_db_connection() as connection:
            connection.execute("""
                CREATE TABLE IF NOT EXISTS checklist (
                    id INTEGER PRIMARY KEY,
                    title TEXT NOT NULL,
                    description TEXT NOT NULL,
                    category TEXT NOT NULL,
                    completed INTEGER NOT NULL DEFAULT 0
                )
            """)
            count = connection.execute("SELECT COUNT(*) FROM checklist").fetchone()[0]
            if count == 0:
                connection.executemany("""
                    INSERT INTO checklist (title, description, category)
                    VALUES (?, ?, ?)
                """, [
                    ("Review employee access rights", "Check who can access systems and sensitive information.", "Access control"),
                    ("Review backup and recovery procedures", "Check that backups exist and recovery procedures are documented.", "Business continuity"),
                    ("Document security awareness training", "Keep a record of relevant staff security training.", "Staff awareness"),
                ])
            connection.execute("""
                CREATE TABLE IF NOT EXISTS evidence_records (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    filename TEXT NOT NULL,
                    sha256 TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    blockchain_status TEXT NOT NULL DEFAULT 'Not recorded',
                    tx_signature TEXT,
                    memo TEXT NOT NULL DEFAULT ''
                )
            """)
            columns = {row["name"] for row in connection.execute("PRAGMA table_info(evidence_records)").fetchall()}
            if "memo" not in columns:
                connection.execute("ALTER TABLE evidence_records ADD COLUMN memo TEXT NOT NULL DEFAULT ''")

