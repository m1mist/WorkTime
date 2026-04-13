from datetime import date, datetime

from PyQt6.QtCore import QDate, QRegularExpression, pyqtSignal
from PyQt6.QtGui import QRegularExpressionValidator
from PyQt6.QtWidgets import (
    QDateEdit,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QVBoxLayout,
    QWidget,
)


class TimerWidget(QWidget):
    start_clicked = pyqtSignal()
    stop_clicked = pyqtSignal()
    add_manual_clicked = pyqtSignal()
    edit_clicked = pyqtSignal()
    delete_clicked = pyqtSignal()
    settings_clicked = pyqtSignal()

    def __init__(self) -> None:
        super().__init__()
        self.elapsed_label = QLabel("00:00:00")
        self.elapsed_label.setStyleSheet("font-size: 24px; font-weight: bold;")

        self.note_input = QLineEdit()
        self.note_input.setPlaceholderText("备注（可选）")

        self.start_button = QPushButton("开始")
        self.stop_button = QPushButton("停止")
        self.stop_button.setEnabled(False)

        self.manual_date_edit = QDateEdit()
        self.manual_date_edit.setCalendarPopup(True)
        self.manual_date_edit.setDate(QDate.currentDate())

        self.manual_start_input = QLineEdit()
        self.manual_start_input.setPlaceholderText("开始 HH:MM")
        self.manual_start_input.setText("09:00")
        self.manual_end_input = QLineEdit()
        self.manual_end_input.setPlaceholderText("结束 HH:MM")
        self.manual_end_input.setText("18:00")

        time_validator = QRegularExpressionValidator(
            QRegularExpression(r"^([01]\d|2[0-3]):[0-5]\d$")
        )
        self.manual_start_input.setValidator(time_validator)
        self.manual_end_input.setValidator(time_validator)

        self.add_button = QPushButton("添加记录")
        self.edit_button = QPushButton("编辑记录")
        self.delete_button = QPushButton("删除记录")
        self.settings_button = QPushButton("设置")

        self.start_button.clicked.connect(self.start_clicked.emit)
        self.stop_button.clicked.connect(self.stop_clicked.emit)
        self.add_button.clicked.connect(self.add_manual_clicked.emit)
        self.edit_button.clicked.connect(self.edit_clicked.emit)
        self.delete_button.clicked.connect(self.delete_clicked.emit)
        self.settings_button.clicked.connect(self.settings_clicked.emit)

        top_row = QHBoxLayout()
        top_row.addWidget(QLabel("计时："))
        top_row.addWidget(self.elapsed_label)
        top_row.addStretch()

        middle_row = QHBoxLayout()
        middle_row.addWidget(QLabel("备注："))
        middle_row.addWidget(self.note_input)
        middle_row.addWidget(self.start_button)
        middle_row.addWidget(self.stop_button)

        action_row = QHBoxLayout()
        action_row.addWidget(QLabel("日期"))
        action_row.addWidget(self.manual_date_edit)
        action_row.addWidget(self.manual_start_input)
        action_row.addWidget(self.manual_end_input)
        action_row.addWidget(self.add_button)
        action_row.addWidget(self.edit_button)
        action_row.addWidget(self.delete_button)
        action_row.addStretch()
        action_row.addWidget(self.settings_button)

        layout = QVBoxLayout(self)
        layout.addLayout(top_row)
        layout.addLayout(middle_row)
        layout.addLayout(action_row)

    def set_running(self, running: bool) -> None:
        self.start_button.setEnabled(not running)
        self.stop_button.setEnabled(running)

    def set_elapsed_seconds(self, seconds: int) -> None:
        hours = seconds // 3600
        minutes = (seconds % 3600) // 60
        remain_seconds = seconds % 60
        self.elapsed_label.setText(f"{hours:02d}:{minutes:02d}:{remain_seconds:02d}")

    def note(self) -> str:
        return self.note_input.text().strip()

    def set_note(self, value: str) -> None:
        self.note_input.setText(value)

    def get_manual_datetime_range(self) -> tuple[datetime, datetime]:
        manual_date = self.manual_date_edit.date()
        start_text = self.manual_start_input.text().strip()
        end_text = self.manual_end_input.text().strip()
        start_t = datetime.strptime(start_text, "%H:%M")
        end_t = datetime.strptime(end_text, "%H:%M")
        day = date(manual_date.year(), manual_date.month(), manual_date.day())
        start = datetime(day.year, day.month, day.day, start_t.hour, start_t.minute)
        end = datetime(day.year, day.month, day.day, end_t.hour, end_t.minute)
        return start, end
