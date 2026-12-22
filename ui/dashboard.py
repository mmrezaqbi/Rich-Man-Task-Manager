from PySide6.QtCore import Qt, QRectF
from PySide6.QtGui import QBrush, QConicalGradient, QColor, QFont, QPainter, QPen
from PySide6.QtWidgets import (
    QFrame,
    QGraphicsDropShadowEffect,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QListWidget,
    QVBoxLayout,
    QWidget,
)

from ui.effects import Bars3D, GlowTitle, add_depth as _apply_depth
from utils.i18n import num, tr
from services.task_service import TaskService
from utils.date_utils import format_jalali, today_jalali_full


class ProgressRing(QWidget):
    def __init__(self, value: int = 0, parent=None):
        super().__init__(parent)
        self._value = value
        self.setMinimumSize(130, 130)

    def set_value(self, value: int) -> None:
        self._value = max(0, min(100, value))
        self.update()

    def paintEvent(self, event) -> None:
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        rect = QRectF(14, 14, self.width() - 28, self.height() - 28)

        bg_pen = QPen(QColor("#334155"), 12, Qt.SolidLine, Qt.RoundCap)
        painter.setPen(bg_pen)
        painter.drawArc(rect, 0, 360 * 16)

        fg_pen = QPen(QColor("#6366F1"), 12, Qt.SolidLine, Qt.RoundCap)
        span = int(-360 * 16 * (self._value / 100))
        for dy in range(6, 0, -1):
            painter.setPen(QPen(QColor("#1E3A8A"), 12, Qt.SolidLine, Qt.RoundCap))
            painter.drawArc(rect.translated(0, dy), 90 * 16, span)
        grad = QConicalGradient(rect.center(), 90)
        grad.setColorAt(0, QColor("#22D3EE"))
        grad.setColorAt(0.5, QColor("#A78BFA"))
        grad.setColorAt(1, QColor("#22D3EE"))
        painter.setPen(QPen(QBrush(grad), 12, Qt.SolidLine, Qt.RoundCap))
        painter.drawArc(rect, 90 * 16, span)

        painter.setPen(QColor("#94A3B8"))
        painter.setFont(QFont("Tahoma", 16, QFont.Bold))
        painter.drawText(rect, Qt.AlignCenter, f"{num(self._value)}%")


class StatCard(QFrame):
    def __init__(self, title: str, accent: str, parent=None):
        super().__init__(parent)
        self.setObjectName("Card")
        _apply_depth(self)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(18, 16, 18, 16)

        self.title_lbl = QLabel(title)
        self.title_lbl.setStyleSheet("color: #94A3B8; font-size: 13px;")
        self.value_lbl = GlowTitle(num(0), 34, accent)

        layout.addWidget(self.title_lbl)
        layout.addWidget(self.value_lbl)

    def set_value(self, value: int) -> None:
        self.value_lbl.setText(num(value))


class DashboardView(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        root = QVBoxLayout(self)
        root.setSpacing(18)

        header = QHBoxLayout()
        title = GlowTitle(tr("داشبورد بهره‌وری"), 24)
        self.date_lbl = QLabel(today_jalali_full())
        self.date_lbl.setStyleSheet("color: #94A3B8; font-size: 14px;")
        header.addWidget(title)
        header.addStretch()
        header.addWidget(self.date_lbl)
        root.addLayout(header)

        # کارت‌های آماری
        cards_grid = QGridLayout()
        cards_grid.setSpacing(14)
        self.card_total = StatCard(tr("کل تسک‌ها"), "#6366F1")
        self.card_done = StatCard(tr("انجام شده"), "#10B981")
        self.card_pending = StatCard(tr("در انتظار"), "#F59E0B")
        self.card_overdue = StatCard(tr("عقب افتاده"), "#EF4444")

        cards_grid.addWidget(self.card_total, 0, 0)
        cards_grid.addWidget(self.card_done, 0, 1)
        cards_grid.addWidget(self.card_pending, 0, 2)
        cards_grid.addWidget(self.card_overdue, 0, 3)
        root.addLayout(cards_grid)

        # بخش میانی: حلقه پیشرفت + نمودار + برنامه امروز
        mid = QHBoxLayout()
        mid.setSpacing(16)

        ring_card = QFrame()
        ring_card.setObjectName("Card")
        _apply_depth(ring_card)
        ring_layout = QVBoxLayout(ring_card)
        ring_title = QLabel(tr("درصد تکمیل کل"))
        ring_title.setAlignment(Qt.AlignCenter)
        ring_title.setStyleSheet("font-weight: 700; font-size: 14px;")
        self.ring = ProgressRing(0)
        ring_layout.addWidget(ring_title)
        ring_layout.addWidget(self.ring, alignment=Qt.AlignCenter)
        mid.addWidget(ring_card, 1)

        chart_card = QFrame()
        chart_card.setObjectName("Card")
        _apply_depth(chart_card)
        chart_layout = QVBoxLayout(chart_card)
        self.bars = Bars3D()
        chart_layout.addWidget(self.bars)
        mid.addWidget(chart_card, 2)

        today_card = QFrame()
        today_card.setObjectName("Card")
        _apply_depth(today_card)
        today_layout = QVBoxLayout(today_card)
        today_title = QLabel(tr("برنامه امروز من"))
        today_title.setStyleSheet("font-weight: 700; font-size: 15px;")
        self.today_list = QListWidget()
        self.today_list.setStyleSheet("border: none; background: transparent;")
        today_layout.addWidget(today_title)
        today_layout.addWidget(self.today_list)
        mid.addWidget(today_card, 2)

        root.addLayout(mid)
        self.refresh()

    def refresh(self) -> None:
        stats = TaskService.get_dashboard_stats()
        self.card_total.set_value(stats["total"])
        self.card_done.set_value(stats["completed"])
        self.card_pending.set_value(stats["pending"])
        self.card_overdue.set_value(stats["overdue"])
        self.ring.set_value(stats["completion_rate"])

        self.today_list.clear()
        if not stats["today_tasks"]:
            self.today_list.addItem(tr("امروز تسک زمان‌بندی‌شده‌ای ثبت نشده است."))
        else:
            for t in stats["today_tasks"]:
                self.today_list.addItem(
                    f"• {t.title}  ({format_jalali(t.due_date, with_time=True)}) - [{tr(t.status)}]"
                )

        self.bars.set_data([
            (tr("انجام شده"), stats["completed"], "#2DD4BF"),
            (tr("در انتظار"), stats["pending"], "#FBBF24"),
            (tr("عقب افتاده"), stats["overdue"], "#FB7185"),
        ])
