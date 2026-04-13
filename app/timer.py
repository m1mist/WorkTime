import json
from datetime import datetime
from pathlib import Path
from typing import Any


DATETIME_FMT = "%Y-%m-%d %H:%M:%S"


class TimerService:
    def __init__(self, state_file: Path) -> None:
        self.state_file = state_file
        self._start_time: datetime | None = None
        self._note: str = ""

    def is_running(self) -> bool:
        return self._start_time is not None

    def start(self, note: str) -> datetime:
        if self.is_running():
            raise RuntimeError("Timer is already running.")
        self._start_time = datetime.now()
        self._note = note
        self._save_state()
        return self._start_time

    def stop(self, note: str) -> dict[str, Any]:
        if not self.is_running() or self._start_time is None:
            raise RuntimeError("Timer is not running.")

        end_time = datetime.now()
        start_time = self._start_time
        final_note = note.strip() if note.strip() else self._note.strip()
        self._start_time = None
        self._note = ""
        self._clear_state()
        return {
            "start_time": start_time,
            "end_time": end_time,
            "note": final_note,
            "source": "timer",
        }

    def get_elapsed_seconds(self) -> int:
        if self._start_time is None:
            return 0
        return int((datetime.now() - self._start_time).total_seconds())

    def _save_state(self) -> None:
        if self._start_time is None:
            return
        payload = {
            "start_time": self._start_time.strftime(DATETIME_FMT),
            "note": self._note,
        }
        self.state_file.write_text(json.dumps(payload, ensure_ascii=True), encoding="utf-8")

    def _clear_state(self) -> None:
        if self.state_file.exists():
            self.state_file.unlink()

    def load_recovery_state(self) -> dict[str, Any] | None:
        if not self.state_file.exists():
            return None
        try:
            payload = json.loads(self.state_file.read_text(encoding="utf-8"))
            return {
                "start_time": datetime.strptime(payload["start_time"], DATETIME_FMT),
                "note": payload.get("note", ""),
            }
        except (OSError, KeyError, ValueError, json.JSONDecodeError):
            return None

    def discard_recovery_state(self) -> None:
        self._clear_state()
