from pathlib import Path

import psycopg
from psycopg.rows import dict_row

SQL_DIR = Path(__file__).resolve().parents[1] / "db"


def connect():
    return psycopg.connect(row_factory=dict_row)


def setup():
    with connect() as db:
        initialize(db)


def initialize(db):
    db.execute("CREATE TABLE IF NOT EXISTS migrations (filename text PRIMARY KEY)")
    for path in sorted((SQL_DIR / "migrations").glob("*.sql")):
        applied = db.execute(
            "SELECT 1 FROM migrations WHERE filename = %s", (path.name,)
        ).fetchone()
        if not applied:
            db.execute(path.read_text(encoding="utf-8"))
            db.execute("INSERT INTO migrations VALUES (%s)", (path.name,))
    db.execute((SQL_DIR / "seed.sql").read_text(encoding="utf-8"))


if __name__ == "__main__":
    setup()
