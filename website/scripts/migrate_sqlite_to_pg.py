"""One-shot copy of contact messages from the SQLite file into Postgres (DB_SCHEMA)."""
import os
import sqlite3
import sys
from pathlib import Path

import psycopg

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from app.config import Config, pg_schema  # noqa: E402

COLS = "id, created_at, name, email, body"


def main() -> None:
    src_path = sys.argv[1] if len(sys.argv) > 1 else Config.SQLITE_PATH
    schema = pg_schema()
    src = sqlite3.connect(src_path)
    with psycopg.connect(os.environ["DATABASE_URL"], options=f"-c search_path={schema}") as dst:
        dst.execute(f"CREATE SCHEMA IF NOT EXISTS {schema};")
        dst.execute((ROOT / "app" / "schema.sql").read_text())
        (n,) = dst.execute("SELECT count(*) FROM messages").fetchone()
        if n:
            sys.exit(f"refusing to run: messages already has {n} rows in Postgres")
        rows = src.execute(f"SELECT {COLS} FROM messages").fetchall()
        with dst.cursor() as cur:
            cur.executemany(f"INSERT INTO messages({COLS}) VALUES(%s,%s,%s,%s,%s)", rows)
        print(f"copied {len(rows)} rows into schema {schema}")


if __name__ == "__main__":
    main()
