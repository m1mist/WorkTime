from datetime import datetime

from PyQt6.QtCore import QDate, QRegularExpression
from PyQt6.QtGui import QRegularExpressionValidator
from PyQt6.QtWidgets import (
    QDateEdit,
    QDialog,
    QDialogButtonBox,
    QFormLayout,
    QLineEdit,
    QMessageBox,
)


class RecordDialog(QDialog):
    def __init__(
        self,
        parent=None,
        title: str = "添加记录",
        initial_start: datetime | None = None,
        initial_end: datetime | None = None,
        initial_note: str = "",
    ) -> None:
        super().__init__(parent)
        self.setWindowTitle(title)

        now = datetime.now()
        start = initial_start or now
        end = initial_end or now

        self.date_edit = QDateEdit()
        self.date_edit.setCalendarPopup(True)
        self.date_edit.setDate(QDate(start.year, start.month, start.day))

        self.start_time_input = QLineEdit()
        self.start_time_input.setPlaceholderText("HH:MM")
        self.start_time_input.setText(start.strftime("%H:%M"))

        self.end_time_input = QLineEdit()
        self.end_time_input.setPlaceholderText("HH:MM")
        self.end_time_input.setText(end.strftime("%H:%M"))

        time_validator = QRegularExpressionValidator(
            QRegularExpression(r"^([01]\d|2[0-3]):[0-5]\d$")
        )
        self.start_time_input.setValidator(time_validator)
        self.end_time_input.setValidator(time_validator)

        self.note_input = QLineEdit()
        self.note_input.setText(initial_note)

        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel
        )
        buttons.accepted.connect(self._validate_and_accept)
        buttons.rejected.connect(self.reject)

        layout = QFormLayout(self)
        layout.addRow("日期", self.date_edit)
        layout.addRow("开始时间", self.start_time_input)
        layout.addRow("结束时间", self.end_time_input)
        layout.addRow("备注", self.note_input)
        layout.addWidget(buttons)
        self.start_time_input.setFocus()

    def _validate_and_accept(self) -> None:
        try:
            start, end = self.get_datetime_range()
        except ValueError:
            QMessageBox.warning(self, "时间格式错误", "请输入有效时间，格式为 HH:MM。")
            return
        if end <= start:
            QMessageBox.warning(self, "时间错误", "结束时间必须晚于开始时间。")
            return
        self.accept()

    def get_datetime_range(self) -> tuple[datetime, datetime]:
        d = self.date_edit.date()
        start_text = self.start_time_input.text().strip()
        end_text = self.end_time_input.text().strip()
        start_t = datetime.strptime(start_text, "%H:%M")
        end_t = datetime.strptime(end_text, "%H:%M")
        start = datetime(d.year(), d.month(), d.day(), start_t.hour, start_t.minute)
        end = datetime(d.year(), d.month(), d.day(), end_t.hour, end_t.minute)
        return start, end

    def get_note(self) -> str:
        return self.note_input.text().strip()
