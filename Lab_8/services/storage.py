from contextlib import closing, contextmanager
import json
import sqlite3
from pathlib import Path
from typing import Iterator

from services.schedule import ScheduleSnapshot


class Storage:
    def __init__(self, database_path: Path) -> None:
        self.database_path = database_path

    @contextmanager
    def _connect(self) -> Iterator[sqlite3.Connection]:
        with closing(sqlite3.connect(self.database_path)) as connection:
            with connection:
                yield connection

    def initialize(self) -> None:
        with self._connect() as connection:
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS subscribers (
                    chat_id INTEGER PRIMARY KEY
                )
                """
            )
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS schedule_state (
                    id INTEGER PRIMARY KEY CHECK (id = 1),
                    snapshot TEXT NOT NULL
                )
                """
            )

    def add_subscriber(self, chat_id: int) -> None:
        with self._connect() as connection:
            connection.execute(
                "INSERT OR IGNORE INTO subscribers (chat_id) VALUES (?)",
                (chat_id,),
            )

    def remove_subscriber(self, chat_id: int) -> bool:
        with self._connect() as connection:
            cursor = connection.execute(
                "DELETE FROM subscribers WHERE chat_id = ?", (chat_id,)
            )
            return cursor.rowcount > 0

    def get_subscribers(self) -> list[int]:
        with self._connect() as connection:
            rows = connection.execute("SELECT chat_id FROM subscribers").fetchall()
        return [row[0] for row in rows]

    def get_snapshot(self) -> ScheduleSnapshot | None:
        with self._connect() as connection:
            row = connection.execute(
                "SELECT snapshot FROM schedule_state WHERE id = 1"
            ).fetchone()
        if row is None:
            return None
        return ScheduleSnapshot.from_dict(json.loads(row[0]))

    def save_snapshot(self, snapshot: ScheduleSnapshot) -> None:
        encoded = json.dumps(snapshot.to_dict(), ensure_ascii=False)
        with self._connect() as connection:
            connection.execute(
                """
                INSERT INTO schedule_state (id, snapshot)
                VALUES (1, ?)
                ON CONFLICT(id) DO UPDATE SET snapshot = excluded.snapshot
                """,
                (encoded,),
            )
