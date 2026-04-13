from datetime import date, datetime, timedelta

from PyQt6.QtCore import QDate, QTimer
from PyQt6.QtWidgets import (
    QDateEdit,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QMessageBox,
    QVBoxLayout,
    QWidget,
)

from app.calculator import parse_hhmm, total_effective_minutes_for_records
from app.config import ConfigManager
from app.database import DatabaseManager
from app.timer import TimerService
from app.ui.record_dialog import RecordDialog
from app.ui.record_table import RecordTable
from app.ui.settings_dialog import SettingsDialog
from app.ui.summary_widget import SummaryWidget
from app.ui.timer_widget import TimerWidget


class MainWindow(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("个人工作时间记录工具")
        self.resize(1000, 700)

        self.config_manager = ConfigManager()
        self.db = DatabaseManager(self.config_manager.data_path)
        self.timer_service = TimerService(self.config_manager.timer_state_path)

        self.timer_widget = TimerWidget()
        self.record_table = RecordTable()
        self.summary_widget = SummaryWidget()

        self.date_filter = QDateEdit()
        self.date_filter.setCalendarPopup(True)
        self.date_filter.setDate(QDate.currentDate())
        self.date_filter.dateChanged.connect(self.refresh_records)

        self._timer = QTimer(self)
        self._timer.setInterval(1000)
        self._timer.timeout.connect(self._tick_timer)
        self._timer.start()

        self._wire_events()
        self._build_layout()
        self._restore_last_range()
        self._handle_recovery_if_needed()
        self.refresh_records()
        self.refresh_summaries()

    def _wire_events(self) -> None:
        self.timer_widget.start_clicked.connect(self.start_timer)
        self.timer_widget.stop_clicked.connect(self.stop_timer)
        self.timer_widget.add_manual_clicked.connect(self.add_manual_record)
        self.timer_widget.edit_clicked.connect(self.edit_selected_record)
        self.timer_widget.delete_clicked.connect(self.delete_selected_record)
        self.timer_widget.settings_clicked.connect(self.open_settings)
        self.summary_widget.range_query_clicked.connect(self.query_range_summary)
        self.summary_widget.range_start.dateChanged.connect(self._persist_range_selection)
        self.summary_widget.range_end.dateChanged.connect(self._persist_range_selection)

    def _build_layout(self) -> None:
        root = QWidget()
        self.setCentralWidget(root)

        filter_row = QHBoxLayout()
        filter_row.addWidget(QLabel("查看日期："))
        filter_row.addWidget(self.date_filter)
        filter_row.addStretch()

        layout = QVBoxLayout(root)
        layout.addWidget(self.timer_widget)
        layout.addLayout(filter_row)
        layout.addWidget(self.record_table)
        layout.addWidget(self.summary_widget)

    def _restore_last_range(self) -> None:
        start_str, end_str = self.config_manager.get_last_range()
        if not start_str or not end_str:
            return
        try:
            start_date = datetime.strptime(start_str, "%Y-%m-%d").date()
            end_date = datetime.strptime(end_str, "%Y-%m-%d").date()
        except ValueError:
            return
        self.summary_widget.range_start.setDate(
            QDate(start_date.year, start_date.month, start_date.day)
        )
        self.summary_widget.range_end.setDate(
            QDate(end_date.year, end_date.month, end_date.day)
        )

    def _persist_range_selection(self, *_args) -> None:
        start_date, end_date = self.summary_widget.get_range_dates()
        self.config_manager.set_last_range(
            start_date.strftime("%Y-%m-%d"),
            end_date.strftime("%Y-%m-%d"),
        )

    def _tick_timer(self) -> None:
        if self.timer_service.is_running():
            self.timer_widget.set_elapsed_seconds(self.timer_service.get_elapsed_seconds())

    def _handle_recovery_if_needed(self) -> None:
        state = self.timer_service.load_recovery_state()
        if not state:
            return

        start_time = state["start_time"]
        note = state["note"]
        answer = QMessageBox.question(
            self,
            "恢复未结束计时",
            f"检测到未结束的计时，开始时间：{start_time.strftime('%Y-%m-%d %H:%M:%S')}。\n是否补录为一条记录？",
        )
        if answer == QMessageBox.StandardButton.Yes:
            dialog = RecordDialog(
                parent=self,
                title="补录未结束计时",
                initial_start=start_time,
                initial_end=datetime.now(),
                initial_note=note,
            )
            if dialog.exec():
                start, end = dialog.get_datetime_range()
                self.db.add_record(start, end, dialog.get_note(), "manual")
                self.refresh_records()
                self.refresh_summaries()
        self.timer_service.discard_recovery_state()

    def selected_date(self) -> date:
        d = self.date_filter.date()
        return date(d.year(), d.month(), d.day())

    def refresh_records(self) -> None:
        records = self.db.get_records_for_date(self.selected_date())
        self.record_table.load_records(records)

    def refresh_summaries(self) -> None:
        lunch_start_str, lunch_end_str = self.config_manager.get_lunch_break()
        lunch_start = parse_hhmm(lunch_start_str)
        lunch_end = parse_hhmm(lunch_end_str)

        today = date.today()
        today_records = self.db.get_records_for_date(today)
        today_minutes = total_effective_minutes_for_records(
            today_records, today, lunch_start, lunch_end
        )
        self.summary_widget.set_today_minutes(today_minutes)

        week_start = today - timedelta(days=today.weekday())
        week_records = self.db.get_records_between(week_start, today)
        week_minutes = 0
        current = week_start
        while current <= today:
            day_records = [
                r
                for r in week_records
                if r["start_time"].date() <= current <= r["end_time"].date()
            ]
            week_minutes += total_effective_minutes_for_records(
                day_records, current, lunch_start, lunch_end
            )
            current += timedelta(days=1)
        self.summary_widget.set_week_minutes(week_minutes)

        self.query_range_summary()

    def query_range_summary(self) -> None:
        start_date, end_date = self.summary_widget.get_range_dates()
        if end_date < start_date:
            QMessageBox.warning(self, "日期错误", "结束日期不能早于起始日期。")
            return
        self._persist_range_selection()

        lunch_start_str, lunch_end_str = self.config_manager.get_lunch_break()
        lunch_start = parse_hhmm(lunch_start_str)
        lunch_end = parse_hhmm(lunch_end_str)

        records = self.db.get_records_between(start_date, end_date)
        total_minutes = 0
        overview_rows: list[dict] = []
        current = start_date
        while current <= end_date:
            day_records = [
                r for r in records if r["start_time"].date() <= current <= r["end_time"].date()
            ]
            day_minutes = total_effective_minutes_for_records(
                day_records, current, lunch_start, lunch_end
            )
            total_minutes += day_minutes
            if day_minutes > 0 and day_records:
                first_start = min(
                    max(r["start_time"], datetime.combine(current, datetime.min.time()))
                    for r in day_records
                )
                last_end = max(
                    min(r["end_time"], datetime.combine(current, datetime.max.time()))
                    for r in day_records
                )
                overview_rows.append(
                    {
                        "date": current.strftime("%Y-%m-%d"),
                        "first_start": first_start.strftime("%H:%M"),
                        "last_end": last_end.strftime("%H:%M"),
                        "effective_minutes": day_minutes,
                    }
                )
            current += timedelta(days=1)
        self.summary_widget.set_range_minutes(total_minutes)
        total_days = len(overview_rows)
        avg_minutes = total_minutes / total_days if total_days > 0 else 0
        self.summary_widget.set_range_days(total_days)
        self.summary_widget.set_range_avg_minutes(avg_minutes)
        self.summary_widget.set_overview_rows(overview_rows)

    def start_timer(self) -> None:
        try:
            self.timer_service.start(self.timer_widget.note())
        except RuntimeError as exc:
            QMessageBox.warning(self, "无法开始", str(exc))
            return
        self.timer_widget.set_running(True)
        self.timer_widget.set_elapsed_seconds(0)

    def stop_timer(self) -> None:
        try:
            record = self.timer_service.stop(self.timer_widget.note())
        except RuntimeError as exc:
            QMessageBox.warning(self, "无法停止", str(exc))
            return
        self.db.add_record(record["start_time"], record["end_time"], record["note"], record["source"])
        self.timer_widget.set_running(False)
        self.timer_widget.set_elapsed_seconds(0)
        self.refresh_records()
        self.refresh_summaries()

    def add_manual_record(self) -> None:
        try:
            start, end = self.timer_widget.get_manual_datetime_range()
        except ValueError:
            QMessageBox.warning(self, "时间格式错误", "请按 HH:MM 输入开始和结束时间。")
            return
        if end <= start:
            QMessageBox.warning(self, "时间错误", "结束时间必须晚于开始时间。")
            return
        self.db.add_record(start, end, self.timer_widget.note(), "manual")
        self.refresh_records()
        self.refresh_summaries()

    def edit_selected_record(self) -> None:
        record_id = self.record_table.selected_record_id()
        if record_id is None:
            QMessageBox.information(self, "提示", "请先在表格中选择一条记录。")
            return

        record = self.db.get_record(record_id)
        if record is None:
            QMessageBox.warning(self, "错误", "记录不存在，可能已被删除。")
            self.refresh_records()
            return

        dialog = RecordDialog(
            self,
            title="编辑记录",
            initial_start=record["start_time"],
            initial_end=record["end_time"],
            initial_note=record["note"],
        )
        if not dialog.exec():
            return
        start, end = dialog.get_datetime_range()
        self.db.update_record(record_id, start, end, dialog.get_note())
        self.refresh_records()
        self.refresh_summaries()

    def delete_selected_record(self) -> None:
        record_id = self.record_table.selected_record_id()
        if record_id is None:
            QMessageBox.information(self, "提示", "请先在表格中选择一条记录。")
            return

        answer = QMessageBox.question(self, "确认删除", "确定删除选中的记录吗？")
        if answer != QMessageBox.StandardButton.Yes:
            return

        self.db.delete_record(record_id)
        self.refresh_records()
        self.refresh_summaries()

    def open_settings(self) -> None:
        lunch_start, lunch_end = self.config_manager.get_lunch_break()
        dialog = SettingsDialog(lunch_start, lunch_end, self)
        if not dialog.exec():
            return

        start, end = dialog.get_lunch_break()
        self.config_manager.set_lunch_break(start, end)
        self.refresh_summaries()

    def closeEvent(self, event) -> None:  # type: ignore[override]
        self.db.close()
        super().closeEvent(event)
