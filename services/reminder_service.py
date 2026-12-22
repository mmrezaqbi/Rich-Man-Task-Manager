from utils.i18n import is_rtl, num, tr
from datetime import datetime, timedelta
from PySide6.QtCore import QObject, QTimer, Signal
from sqlalchemy.orm import joinedload

from database.db_manager import get_session
from database.models import Reminder


class ReminderService(QObject):
    reminder_triggered = Signal(str, str)  # title, message

    def __init__(self, parent=None):
        super().__init__(parent)
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.check_reminders)
        self.timer.start(30_000)  # بررسی هر 30 ثانیه

    def check_reminders(self) -> None:
        now = datetime.now()
        with get_session() as db:
            reminders = (
                db.query(Reminder)
                .options(joinedload(Reminder.task))
                .filter(Reminder.is_active.is_(True), Reminder.remind_at <= now)
                .all()
            )
            for rem in reminders:
                task = rem.task
                if not task or task.is_deleted or task.status == "انجام شده":
                    rem.is_active = False
                    continue

                # توقف در ساعات خواب
                if rem.quiet_start_hour <= now.hour or now.hour < rem.quiet_end_hour:
                    continue

                msg = (f"موعد انجام تسک «{task.title}» فرا رسیده است. (اولویت: {task.priority})" if is_rtl()
                       else f"Task “{task.title}” is due. (Priority: {tr(task.priority)})")
                self.reminder_triggered.emit(tr("یادآور تسک"), msg)

                if rem.repeat_interval_minutes > 0 and rem.repeat_count < rem.max_repeats:
                    rem.repeat_count += 1
                    rem.remind_at = now + timedelta(minutes=rem.repeat_interval_minutes)
                else:
                    rem.is_active = False
            db.commit()
