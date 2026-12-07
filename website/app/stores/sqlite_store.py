import sqlite3
import threading
from pathlib import Path

from ..config import Config
from .base import Store

COLS = "id, created_at, name, email, body"


class SqliteStore(Store):
    backend = "sqlite"

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._db = sqlite3.connect(Config.SQLITE_PATH, check_same_thread=False)
        self._db.row_factory = sqlite3.Row
        self._db.execute("PRAGMA journal_mode=WAL;")
        self._db.executescript((Path(__file__).resolve().parent.parent / "schema.sql").read_text())

    def add_message(self, id, created_at, name, email, body):
        with self._lock:
            self._db.execute(
                f"INSERT INTO messages({COLS}) VALUES(?,?,?,?,?)",
                (id, created_at, name, email, body),
            )
            self._db.commit()

    def all_messages(self):
        with self._lock:
            rows = self._db.execute(f"SELECT {COLS} FROM messages ORDER BY created_at").fetchall()
        return [dict(r) for r in rows]
