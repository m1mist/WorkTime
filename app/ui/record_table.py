from datetime import datetime

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import QAbstractItemView, QTableWidget, QTableWidgetItem


class RecordTable(QTableWidget):
    def __init__(self) -> None:
        super().__init__(0, 5)
        self.setHorizontalHeaderLabels(["开始时间", "结束时间", "时长(小时)", "备注", "来源"])
        self.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.verticalHeader().setVisible(False)
        self.horizontalHeader().setStretchLastSection(True)
        self._records: list[dict] = []

    def load_records(self, records: list[dict]) -> None:
        self._records = records
        self.setRowCount(len(records))
        for row_index, record in enumerate(records):
            self._set_item(row_index, 0, self._format_dt(record["start_time"]))
            self._set_item(row_index, 1, self._format_dt(record["end_time"]))
            duration_hours = record["duration_minutes"] / 60
            self._set_item(row_index, 2, f"{duration_hours:.2f}")
            self._set_item(row_index, 3, record["note"])
            self._set_item(row_index, 4, "计时" if record["source"] == "timer" else "补录")

    def selected_record_id(self) -> int | None:
        selected = self.selectionModel().selectedRows()
        if not selected:
            return None
        row = selected[0].row()
        if row < 0 or row >= len(self._records):
            return None
        return int(self._records[row]["id"])

    @staticmethod
    def _format_dt(value: datetime) -> str:
        return value.strftime("%Y-%m-%d %H:%M")

    def _set_item(self, row: int, col: int, value: str) -> None:
        item = QTableWidgetItem(value)
        item.setFlags(item.flags() & ~Qt.ItemFlag.ItemIsEditable)
        self.setItem(row, col, item)
