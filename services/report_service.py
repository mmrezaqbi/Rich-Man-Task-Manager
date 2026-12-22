import csv
from pathlib import Path
from typing import List

from openpyxl import Workbook
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas

from database.models import Task
from utils.date_utils import format_jalali, today_jalali_full

try:
    import arabic_reshaper
    from bidi.algorithm import get_display
except ImportError:
    arabic_reshaper = None
    get_display = None


def _fa(text: str) -> str:
    if arabic_reshaper and get_display:
        return get_display(arabic_reshaper.reshape(str(text)))
    return str(text)


class ReportService:
    @staticmethod
    def export_csv(tasks: List[Task], file_path: str) -> None:
        with open(file_path, "w", newline="", encoding="utf-8-sig") as f:
            writer = csv.writer(f)
            writer.writerow(["عنوان", "دسته‌بندی", "اولویت", "وضعیت", "پیشرفت (%)", "سررسید"])
            for t in tasks:
                writer.writerow([
                    t.title,
                    t.category.name if t.category else "—",
                    t.priority,
                    t.status,
                    t.progress,
                    format_jalali(t.due_date, with_time=True),
                ])

    @staticmethod
    def export_excel(tasks: List[Task], file_path: str) -> None:
        wb = Workbook()
        ws = wb.active
        ws.title = "گزارش تسک‌ها"
        ws.sheet_view.rightToLeft = True
        ws.append(["عنوان", "دسته‌بندی", "اولویت", "وضعیت", "پیشرفت (%)", "سررسید"])
        for t in tasks:
            ws.append([
                t.title,
                t.category.name if t.category else "—",
                t.priority,
                t.status,
                t.progress,
                format_jalali(t.due_date, with_time=True),
            ])
        wb.save(file_path)

    @staticmethod
    def export_pdf(tasks: List[Task], file_path: str) -> None:
        c = canvas.Canvas(file_path, pagesize=A4)
        width, height = A4

        # تلاش برای یافتن فونت فارسی در ویندوز (Tahoma یا Arial)
        font_name = "Helvetica"
        for candidate in [
            Path("C:/Windows/Fonts/tahoma.ttf"),
            Path("C:/Windows/Fonts/arial.ttf"),
        ]:
            if candidate.exists():
                pdfmetrics.registerFont(TTFont("FaFont", str(candidate)))
                font_name = "FaFont"
                break

        c.setFont(font_name, 16)
        c.drawRightString(width - 40, height - 50, _fa("گزارش جامع مدیریت تسک‌ها"))
        c.setFont(font_name, 10)
        c.drawRightString(width - 40, height - 72, _fa(f"تاریخ تولید گزارش: {today_jalali_full()}"))

        total = len(tasks)
        done = sum(1 for t in tasks if t.status == "انجام شده")
        c.drawRightString(width - 40, height - 92, _fa(f"کل تسک‌ها: {total}  |  انجام شده: {done}"))

        y = height - 130
        c.setFont(font_name, 10)
        for idx, t in enumerate(tasks, start=1):
            if y < 60:
                c.showPage()
                c.setFont(font_name, 10)
                y = height - 50
            line = f"{idx}. {t.title} | اولویت: {t.priority} | وضعیت: {t.status} | سررسید: {format_jalali(t.due_date)}"
            c.drawRightString(width - 40, y, _fa(line))
            y -= 22

        c.save()
