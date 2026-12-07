from pathlib import Path

from psycopg.rows import dict_row
from psycopg_pool import ConnectionPool

from ..config import Config, pg_schema
from .base import Store

COLS = "id, created_at, name, email, body"


class PostgresStore(Store):
    backend = "postgres"

    def __init__(self) -> None:
        schema = pg_schema()
        sslmode = "disable" if Config.DATABASE_SSL == "disable" else "require"
        # search_path pinned per connection; needs the Supabase Session pooler (:5432).
        self._pool = ConnectionPool(
            Config.DATABASE_URL,
            kwargs={"sslmode": sslmode, "options": f"-c search_path={schema}"},
            min_size=1,
            max_size=Config.PGPOOL_MAX,
            open=True,
        )
        ddl = (Path(__file__).resolve().parent.parent / "schema.sql").read_text()
        with self._pool.connection() as conn:
            conn.execute(f"CREATE SCHEMA IF NOT EXISTS {schema};")
            conn.execute(ddl)

    def add_message(self, id, created_at, name, email, body):
        with self._pool.connection() as conn:
            conn.execute(
                f"INSERT INTO messages({COLS}) VALUES(%s,%s,%s,%s,%s)",
                (id, created_at, name, email, body),
            )

    def all_messages(self):
        with self._pool.connection() as conn, conn.cursor(row_factory=dict_row) as cur:
            return cur.execute(f"SELECT {COLS} FROM messages ORDER BY created_at").fetchall()
