from PyQt6.QtCore import QTime
from PyQt6.QtWidgets import (
    QDialog,
    QDialogButtonBox,
    QFormLayout,
    QMessageBox,
    QTimeEdit,
)


class SettingsDialog(QDialog):
    def __init__(self, lunch_start: str, lunch_end: str, parent=None) -> None:
        super().__init__(parent)
        self.setWindowTitle("设置")

        self.start_edit = QTimeEdit()
        self.start_edit.setDisplayFormat("HH:mm")
        self.start_edit.setTime(QTime.fromString(lunch_start, "HH:mm"))

        self.end_edit = QTimeEdit()
        self.end_edit.setDisplayFormat("HH:mm")
        self.end_edit.setTime(QTime.fromString(lunch_end, "HH:mm"))

        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel
        )
        buttons.accepted.connect(self._validate_and_accept)
        buttons.rejected.connect(self.reject)

        layout = QFormLayout(self)
        layout.addRow("午休开始", self.start_edit)
        layout.addRow("午休结束", self.end_edit)
        layout.addWidget(buttons)

    def _validate_and_accept(self) -> None:
        if self.end_edit.time() <= self.start_edit.time():
            QMessageBox.warning(self, "设置错误", "午休结束时间必须晚于开始时间。")
            return
        self.accept()

    def get_lunch_break(self) -> tuple[str, str]:
        return (
            self.start_edit.time().toString("HH:mm"),
            self.end_edit.time().toString("HH:mm"),
        )
