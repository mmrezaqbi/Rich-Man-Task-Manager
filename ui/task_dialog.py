from datetime import datetime
from typing import Dict, Optional
from PySide6.QtCore import QDateTime
from PySide6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QDateTimeEdit,
    QDialog,
    QFormLayout,
    QHBoxLayout,
    QLineEdit,
    QPushButton,
    QSpinBox,
    QTextEdit,
    QVBoxLayout,
)

from database.models import Task
from services.task_service import TaskService


class TaskDialog(QDialog):
    def __init__(self, task: Optional[Task] = None, parent=None):
        super().__init__(parent)
        self.setWindowTitle("ویرایش تسک" if task else "ایجاد تسک جدید")
        self.setMinimumWidth(480)

        layout = QVBoxLayout(self)
        form = QFormLayout()

        self.title_in = QLineEdit(task.title if task else "")
        self.desc_in = QTextEdit(task.description if task else "")
        self.desc_in.setMaximumHeight(80)

        self.cat_combo = QComboBox()
        self.cat_combo.addItem("بدون دسته‌بندی", None)
        for c in TaskService.get_categories():
            self.cat_combo.addItem(c.name, c.id)

        self.proj_combo = QComboBox()
        self.proj_combo.addItem("بدون پروژه", None)
        for p in TaskService.get_projects():
            self.proj_combo.addItem(p.name, p.id)

        self.priority_combo = QComboBox()
        self.priority_combo.addItems(["کم", "متوسط", "زیاد", "بحرانی"])

        self.status_combo = QComboBox()
        self.status_combo.addItems(["انجام نشده", "در حال انجام", "انجام شده", "به تعویق افتاده", "لغو شده"])

        self.progress_spin = QSpinBox()
        self.progress_spin.setRange(0, 100)
        self.progress_spin.setSuffix(" %")

        self.due_dt = QDateTimeEdit(QDateTime.currentDateTime().addSecs(3600))
        self.due_dt.setCalendarPopup(True)

        self.tags_in = QLineEdit(task.tags if task else "")
        self.tags_in.setPlaceholderText("مثال: فوری، کار، گزارش")

        self.rem_check = QCheckBox("فعال‌سازی یادآور هوشمند")
        self.rem_interval = QComboBox()
        self.rem_interval.addItem("بدون تکرار", 0)
        self.rem_interval.addItem("هر ۱۵ دقیقه", 15)
        self.rem_interval.addItem("هر ۳۰ دقیقه", 30)
        self.rem_interval.addItem("هر ۱ ساعت", 60)
        self.rem_interval.addItem("هر ۲ ساعت", 120)

        self.rem_max = QSpinBox()
        self.rem_max.setRange(1, 20)
        self.rem_max.setValue(3)

        if task:
            self.priority_combo.setCurrentText(task.priority)
            self.status_combo.setCurrentText(task.status)
            self.progress_spin.setValue(task.progress)
            if task.due_date:
                self.due_dt.setDateTime(QDateTime(task.due_date))

        form.addRow("عنوان تسک:", self.title_in)
        form.addRow("توضیحات:", self.desc_in)
        form.addRow("دسته‌بندی:", self.cat_combo)
        form.addRow("پروژه:", self.proj_combo)
        form.addRow("اولویت:", self.priority_combo)
        form.addRow("وضعیت:", self.status_combo)
        form.addRow("درصد پیشرفت:", self.progress_spin)
        form.addRow("تاریخ و ساعت سررسید:", self.due_dt)
        form.addRow("تگ‌ها:", self.tags_in)
        form.addRow("", self.rem_check)
        form.addRow("تکرار یادآوری:", self.rem_interval)
        form.addRow("حداکثر دفعات تکرار:", self.rem_max)

        layout.addLayout(form)

        btns = QHBoxLayout()
        save_btn = QPushButton("ذخیره تسک")
        save_btn.setObjectName("PrimaryBtn")
        save_btn.clicked.connect(self.accept)
        cancel_btn = QPushButton("انصراف")
        cancel_btn.setObjectName("SecondaryBtn")
        cancel_btn.clicked.connect(self.reject)
        btns.addStretch()
        btns.addWidget(save_btn)
        btns.addWidget(cancel_btn)
        layout.addLayout(btns)

    def get_data(self) -> Dict:
        return {
            "title": self.title_in.text().strip() or "تسک بدون عنوان",
            "description": self.desc_in.toPlainText().strip(),
            "category_id": self.cat_combo.currentData(),
            "project_id": self.proj_combo.currentData(),
            "priority": self.priority_combo.currentText(),
            "status": self.status_combo.currentText(),
            "progress": self.progress_spin.value(),
            "due_date": self.due_dt.dateTime().toPython(),
            "tags": self.tags_in.text().strip(),
            "reminder_enabled": self.rem_check.isChecked(),
            "repeat_interval_minutes": self.rem_interval.currentData(),
            "max_repeats": self.rem_max.value(),
        }
