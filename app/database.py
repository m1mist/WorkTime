import sqlite3
from datetime import date, datetime, time
from pathlib import Path
from typing import Any


DATETIME_FMT = "%Y-%m-%d %H:%M:%S"


class DatabaseManager:
    def __init__(self, db_path: Path) -> None:
        self.db_path = db_path
        self.conn = sqlite3.connect(self.db_path)
        self.conn.row_factory = sqlite3.Row
        self._init_schema()

    def _init_schema(self) -> None:
        self.conn.execute(
            """
            CREATE TABLE IF NOT EXISTS time_records (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                start_time TEXT NOT NULL,
                end_time TEXT NOT NULL,
                duration_minutes INTEGER NOT NULL,
                note TEXT,
                created_at TEXT NOT NULL,
                source TEXT NOT NULL CHECK (source IN ('timer', 'manual'))
            )
            """
        )
        self.conn.commit()

    def add_record(
        self,
        start_time: datetime,
        end_time: datetime,
        note: str,
        source: str,
    ) -> int:
        duration_minutes = int((end_time - start_time).total_seconds() // 60)
        cursor = self.conn.execute(
            """
            INSERT INTO time_records (start_time, end_time, duration_minutes, note, created_at, source)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                start_time.strftime(DATETIME_FMT),
                end_time.strftime(DATETIME_FMT),
                duration_minutes,
                note.strip(),
                datetime.now().strftime(DATETIME_FMT),
                source,
            ),
        )
        self.conn.commit()
        return int(cursor.lastrowid)

    def update_record(
        self,
        record_id: int,
        start_time: datetime,
        end_time: datetime,
        note: str,
    ) -> None:
        duration_minutes = int((end_time - start_time).total_seconds() // 60)
        self.conn.execute(
            """
            UPDATE time_records
            SET start_time = ?, end_time = ?, duration_minutes = ?, note = ?
            WHERE id = ?
            """,
            (
                start_time.strftime(DATETIME_FMT),
                end_time.strftime(DATETIME_FMT),
                duration_minutes,
                note.strip(),
                record_id,
            ),
        )
        self.conn.commit()

    def delete_record(self, record_id: int) -> None:
        self.conn.execute("DELETE FROM time_records WHERE id = ?", (record_id,))
        self.conn.commit()

    def get_record(self, record_id: int) -> dict[str, Any] | None:
        row = self.conn.execute(
            "SELECT * FROM time_records WHERE id = ?",
            (record_id,),
        ).fetchone()
        if row is None:
            return None
        return self._to_record_dict(row)

    def get_records_for_date(self, target: date) -> list[dict[str, Any]]:
        start = datetime.combine(target, time.min)
        end = datetime.combine(target, time.max)
        rows = self.conn.execute(
            """
            SELECT * FROM time_records
            WHERE end_time >= ? AND start_time <= ?
            ORDER BY start_time DESC
            """,
            (start.strftime(DATETIME_FMT), end.strftime(DATETIME_FMT)),
        ).fetchall()
        return [self._to_record_dict(row) for row in rows]

    def get_records_between(self, start_date: date, end_date: date) -> list[dict[str, Any]]:
        start = datetime.combine(start_date, time.min)
        end = datetime.combine(end_date, time.max)
        rows = self.conn.execute(
            """
            SELECT * FROM time_records
            WHERE end_time >= ? AND start_time <= ?
            ORDER BY start_time DESC
            """,
            (start.strftime(DATETIME_FMT), end.strftime(DATETIME_FMT)),
        ).fetchall()
        return [self._to_record_dict(row) for row in rows]

    @staticmethod
    def _to_record_dict(row: sqlite3.Row) -> dict[str, Any]:
        return {
            "id": row["id"],
            "start_time": datetime.strptime(row["start_time"], DATETIME_FMT),
            "end_time": datetime.strptime(row["end_time"], DATETIME_FMT),
            "duration_minutes": row["duration_minutes"],
            "note": row["note"] or "",
            "created_at": datetime.strptime(row["created_at"], DATETIME_FMT),
            "source": row["source"],
        }

    def close(self) -> None:
        self.conn.close()
