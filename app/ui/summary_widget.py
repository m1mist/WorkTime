from datetime import date

from PyQt6.QtCore import QDate, pyqtSignal
from PyQt6.QtWidgets import (
    QDateEdit,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)


class SummaryWidget(QWidget):
    range_query_clicked = pyqtSignal()

    def __init__(self) -> None:
        super().__init__()
        self.today_label = QLabel("今日工作时长：0.00 小时")
        self.week_label = QLabel("本周工作时长：0.00 小时")
        self.range_label = QLabel("区间工作时长：0.00 小时")
        self.range_days_label = QLabel("区间工作天数：0 天")
        self.range_avg_label = QLabel("平均时长：0.00 小时/天")

        self.range_start = QDateEdit()
        self.range_start.setCalendarPopup(True)
        self.range_start.setDate(QDate.currentDate())

        self.range_end = QDateEdit()
        self.range_end.setCalendarPopup(True)
        self.range_end.setDate(QDate.currentDate())

        self.query_button = QPushButton("查询区间汇总")
        self.query_button.clicked.connect(self.range_query_clicked.emit)
        self.overview_table = QTableWidget(0, 4)
        self.overview_table.setHorizontalHeaderLabels(["日期", "上班时间", "下班时间", "有效工时(小时)"])
        self.overview_table.verticalHeader().setVisible(False)
        self.overview_table.horizontalHeader().setStretchLastSection(True)

        range_row = QHBoxLayout()
        range_row.addWidget(QLabel("起始日期"))
        range_row.addWidget(self.range_start)
        range_row.addWidget(QLabel("结束日期"))
        range_row.addWidget(self.range_end)
        range_row.addWidget(self.query_button)
        range_row.addStretch()

        layout = QVBoxLayout(self)
        layout.addWidget(self.today_label)
        layout.addWidget(self.week_label)
        layout.addLayout(range_row)
        layout.addWidget(self.range_label)
        layout.addWidget(self.range_days_label)
        layout.addWidget(self.range_avg_label)
        layout.addWidget(self.overview_table)

    def set_today_minutes(self, minutes: int) -> None:
        self.today_label.setText(f"今日工作时长：{minutes / 60:.2f} 小时")

    def set_week_minutes(self, minutes: int) -> None:
        self.week_label.setText(f"本周工作时长：{minutes / 60:.2f} 小时")

    def set_range_minutes(self, minutes: int) -> None:
        self.range_label.setText(f"区间工作时长：{minutes / 60:.2f} 小时")

    def set_range_days(self, days: int) -> None:
        self.range_days_label.setText(f"区间工作天数：{days} 天")

    def set_range_avg_minutes(self, minutes: float) -> None:
        self.range_avg_label.setText(f"平均时长：{minutes / 60:.2f} 小时/天")

    def get_range_dates(self) -> tuple[date, date]:
        start = self.range_start.date()
        end = self.range_end.date()
        return (
            date(start.year(), start.month(), start.day()),
            date(end.year(), end.month(), end.day()),
        )

    def set_overview_rows(self, rows: list[dict]) -> None:
        self.overview_table.setRowCount(len(rows))
        for row_idx, row in enumerate(rows):
            self.overview_table.setItem(row_idx, 0, QTableWidgetItem(row["date"]))
            self.overview_table.setItem(row_idx, 1, QTableWidgetItem(row["first_start"]))
            self.overview_table.setItem(row_idx, 2, QTableWidgetItem(row["last_end"]))
            self.overview_table.setItem(
                row_idx,
                3,
                QTableWidgetItem(f"{row['effective_minutes'] / 60:.2f}"),
            )
