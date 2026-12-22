from utils.i18n import is_rtl, num, tr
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
        self.setWindowTitle(tr("ویرایش تسک") if task else tr("ایجاد تسک جدید"))
        self.setMinimumWidth(480)

        layout = QVBoxLayout(self)
        form = QFormLayout()

        self.title_in = QLineEdit(task.title if task else "")
        self.desc_in = QTextEdit(task.description if task else "")
        self.desc_in.setMaximumHeight(80)

        self.cat_combo = QComboBox()
        self.cat_combo.addItem(tr("بدون دسته‌بندی"), None)
        for c in TaskService.get_categories():
            self.cat_combo.addItem(tr(c.name), c.id)

        self.proj_combo = QComboBox()
        self.proj_combo.addItem(tr("بدون پروژه"), None)
        for p in TaskService.get_projects():
            self.proj_combo.addItem(p.name, p.id)

        self.priority_combo = QComboBox()
        for v in ["کم", "متوسط", "زیاد", "بحرانی"]:
            self.priority_combo.addItem(tr(v), v)

        self.status_combo = QComboBox()
        for v in ["انجام نشده", "در حال انجام", "انجام شده", "به تعویق افتاده", "لغو شده"]:
            self.status_combo.addItem(tr(v), v)

        self.progress_spin = QSpinBox()
        self.progress_spin.setRange(0, 100)
        self.progress_spin.setSuffix(" %")

        self.due_dt = QDateTimeEdit(QDateTime.currentDateTime().addSecs(3600))
        self.due_dt.setCalendarPopup(True)

        self.tags_in = QLineEdit(task.tags if task else "")
        self.tags_in.setPlaceholderText(tr("مثال: فوری، کار، گزارش"))

        self.rem_check = QCheckBox(tr("فعال‌سازی یادآور هوشمند"))
        self.rem_interval = QComboBox()
        self.rem_interval.addItem(tr("بدون تکرار"), 0)
        self.rem_interval.addItem(tr("هر ۱۵ دقیقه"), 15)
        self.rem_interval.addItem(tr("هر ۳۰ دقیقه"), 30)
        self.rem_interval.addItem(tr("هر ۱ ساعت"), 60)
        self.rem_interval.addItem(tr("هر ۲ ساعت"), 120)

        self.rem_max = QSpinBox()
        self.rem_max.setRange(1, 20)
        self.rem_max.setValue(3)

        if task:
            self.priority_combo.setCurrentIndex(self.priority_combo.findData(task.priority))
            self.status_combo.setCurrentIndex(self.status_combo.findData(task.status))
            self.progress_spin.setValue(task.progress)
            if task.due_date:
                self.due_dt.setDateTime(QDateTime(task.due_date))

        form.addRow(tr("عنوان تسک:"), self.title_in)
        form.addRow(tr("توضیحات:"), self.desc_in)
        form.addRow(tr("دسته‌بندی:"), self.cat_combo)
        form.addRow(tr("پروژه:"), self.proj_combo)
        form.addRow(tr("اولویت:"), self.priority_combo)
        form.addRow(tr("وضعیت:"), self.status_combo)
        form.addRow(tr("درصد پیشرفت:"), self.progress_spin)
        form.addRow(tr("تاریخ و ساعت سررسید:"), self.due_dt)
        form.addRow(tr("تگ‌ها:"), self.tags_in)
        form.addRow("", self.rem_check)
        form.addRow(tr("تکرار یادآوری:"), self.rem_interval)
        form.addRow(tr("حداکثر دفعات تکرار:"), self.rem_max)

        layout.addLayout(form)

        btns = QHBoxLayout()
        save_btn = QPushButton(tr("ذخیره تسک"))
        save_btn.setObjectName("PrimaryBtn")
        save_btn.clicked.connect(self.accept)
        cancel_btn = QPushButton(tr("انصراف"))
        cancel_btn.setObjectName("SecondaryBtn")
        cancel_btn.clicked.connect(self.reject)
        btns.addStretch()
        btns.addWidget(save_btn)
        btns.addWidget(cancel_btn)
        layout.addLayout(btns)

    def get_data(self) -> Dict:
        return {
            "title": self.title_in.text().strip() or tr("تسک بدون عنوان"),
            "description": self.desc_in.toPlainText().strip(),
            "category_id": self.cat_combo.currentData(),
            "project_id": self.proj_combo.currentData(),
            "priority": self.priority_combo.currentData(),
            "status": self.status_combo.currentData(),
            "progress": self.progress_spin.value(),
            "due_date": self.due_dt.dateTime().toPython(),
            "tags": self.tags_in.text().strip(),
            "reminder_enabled": self.rem_check.isChecked(),
            "repeat_interval_minutes": self.rem_interval.currentData(),
            "max_repeats": self.rem_max.value(),
        }
