from utils.i18n import is_rtl, num, tr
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
            writer.writerow([tr("عنوان"), tr("دسته‌بندی"), tr("اولویت"), tr("وضعیت"), tr("پیشرفت (%)"), tr("سررسید")])
            for t in tasks:
                writer.writerow([
                    t.title,
                    tr(t.category.name) if t.category else "—",
                    tr(t.priority),
                    tr(t.status),
                    t.progress,
                    format_jalali(t.due_date, with_time=True),
                ])

    @staticmethod
    def export_excel(tasks: List[Task], file_path: str) -> None:
        wb = Workbook()
        ws = wb.active
        ws.title = tr("گزارش تسک‌ها")
        ws.sheet_view.rightToLeft = is_rtl()
        ws.append([tr("عنوان"), tr("دسته‌بندی"), tr("اولویت"), tr("وضعیت"), tr("پیشرفت (%)"), tr("سررسید")])
        for t in tasks:
            ws.append([
                t.title,
                tr(t.category.name) if t.category else "—",
                tr(t.priority),
                tr(t.status),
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

        def draw(y_pos, text):
            if is_rtl():
                c.drawRightString(width - 40, y_pos, text)
            else:
                c.drawString(40, y_pos, text)

        c.setFont(font_name, 16)
        draw(height - 50, _fa(tr("گزارش جامع مدیریت تسک‌ها")))
        c.setFont(font_name, 10)
        draw(height - 72, _fa(("تاریخ تولید گزارش: " if is_rtl() else "Generated: ") + today_jalali_full()))

        total = len(tasks)
        done = sum(1 for t in tasks if t.status == "انجام شده")
        draw(height - 92, _fa(f"{tr('کل تسک‌ها')}: {total}  |  {tr('انجام شده')}: {done}"))

        y = height - 130
        c.setFont(font_name, 10)
        for idx, t in enumerate(tasks, start=1):
            if y < 60:
                c.showPage()
                c.setFont(font_name, 10)
                y = height - 50
            line = f"{idx}. {t.title} | {tr('اولویت')}: {tr(t.priority)} | {tr('وضعیت')}: {tr(t.status)} | {tr('سررسید')}: {format_jalali(t.due_date)}"
            draw(y, _fa(line))
            y -= 22

        c.save()
