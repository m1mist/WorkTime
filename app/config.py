import json
from pathlib import Path
from typing import Any


DEFAULT_CONFIG: dict[str, Any] = {
    "lunch_break": {
        "start": "12:00",
        "end": "13:00",
    },
    "last_range": {
        "start": "",
        "end": "",
    },
}


class ConfigManager:
    def __init__(self) -> None:
        self.base_dir = Path.home() / ".worktime"
        self.base_dir.mkdir(parents=True, exist_ok=True)
        self.config_path = self.base_dir / "config.json"
        self.data_path = self.base_dir / "data.db"
        self.timer_state_path = self.base_dir / ".timer_state"
        self._config = self._load()

    def _load(self) -> dict[str, Any]:
        if not self.config_path.exists():
            self.save(DEFAULT_CONFIG)
            return DEFAULT_CONFIG.copy()

        try:
            data = json.loads(self.config_path.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError):
            self.save(DEFAULT_CONFIG)
            return DEFAULT_CONFIG.copy()

        merged = DEFAULT_CONFIG.copy()
        lunch = data.get("lunch_break", {})
        merged["lunch_break"] = {
            "start": lunch.get("start", DEFAULT_CONFIG["lunch_break"]["start"]),
            "end": lunch.get("end", DEFAULT_CONFIG["lunch_break"]["end"]),
        }
        last_range = data.get("last_range", {})
        merged["last_range"] = {
            "start": last_range.get("start", ""),
            "end": last_range.get("end", ""),
        }
        return merged

    def save(self, config: dict[str, Any]) -> None:
        self.config_path.write_text(
            json.dumps(config, ensure_ascii=True, indent=2),
            encoding="utf-8",
        )
        self._config = config

    @property
    def config(self) -> dict[str, Any]:
        return self._config

    def get_lunch_break(self) -> tuple[str, str]:
        lunch = self._config.get("lunch_break", {})
        return lunch.get("start", "12:00"), lunch.get("end", "13:00")

    def set_lunch_break(self, start: str, end: str) -> None:
        config = self._config.copy()
        config["lunch_break"] = {"start": start, "end": end}
        self.save(config)

    def get_last_range(self) -> tuple[str, str]:
        last_range = self._config.get("last_range", {})
        return last_range.get("start", ""), last_range.get("end", "")

    def set_last_range(self, start: str, end: str) -> None:
        config = self._config.copy()
        config["last_range"] = {"start": start, "end": end}
        self.save(config)
