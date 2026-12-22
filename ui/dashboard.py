from PySide6.QtCore import Qt, QRectF
from PySide6.QtGui import QColor, QFont, QPainter, QPen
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
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure

from services.task_service import TaskService
from utils.date_utils import format_jalali, to_persian_digits, today_jalali_full


def _apply_depth(widget: QWidget) -> None:
    shadow = QGraphicsDropShadowEffect(widget)
    shadow.setBlurRadius(24)
    shadow.setOffset(0, 8)
    shadow.setColor(QColor(0, 0, 0, 75))
    widget.setGraphicsEffect(shadow)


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
        painter.setPen(fg_pen)
        span = int(-360 * 16 * (self._value / 100))
        painter.drawArc(rect, 90 * 16, span)

        painter.setPen(QColor("#94A3B8"))
        painter.setFont(QFont("Tahoma", 16, QFont.Bold))
        painter.drawText(rect, Qt.AlignCenter, f"{to_persian_digits(str(self._value))}%")


class StatCard(QFrame):
    def __init__(self, title: str, accent: str, parent=None):
        super().__init__(parent)
        self.setObjectName("Card")
        _apply_depth(self)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(18, 16, 18, 16)

        self.title_lbl = QLabel(title)
        self.title_lbl.setStyleSheet("color: #94A3B8; font-size: 13px;")
        self.value_lbl = QLabel("۰")
        self.value_lbl.setStyleSheet(f"color: {accent}; font-size: 28px; font-weight: 800;")

        layout.addWidget(self.title_lbl)
        layout.addWidget(self.value_lbl)

    def set_value(self, value: int) -> None:
        self.value_lbl.setText(to_persian_digits(str(value)))


class DashboardView(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        root = QVBoxLayout(self)
        root.setSpacing(18)

        header = QHBoxLayout()
        title = QLabel("داشبورد بهره‌وری")
        title.setStyleSheet("font-size: 22px; font-weight: 800;")
        self.date_lbl = QLabel(today_jalali_full())
        self.date_lbl.setStyleSheet("color: #94A3B8; font-size: 14px;")
        header.addWidget(title)
        header.addStretch()
        header.addWidget(self.date_lbl)
        root.addLayout(header)

        # کارت‌های آماری
        cards_grid = QGridLayout()
        cards_grid.setSpacing(14)
        self.card_total = StatCard("کل تسک‌ها", "#6366F1")
        self.card_done = StatCard("انجام شده", "#10B981")
        self.card_pending = StatCard("در انتظار", "#F59E0B")
        self.card_overdue = StatCard("عقب افتاده", "#EF4444")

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
        ring_title = QLabel("درصد تکمیل کل")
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
        self.fig = Figure(figsize=(4, 2.6), dpi=90)
        self.fig.patch.set_alpha(0.0)
        self.canvas = FigureCanvas(self.fig)
        self.canvas.setStyleSheet("background: transparent;")
        chart_layout.addWidget(self.canvas)
        mid.addWidget(chart_card, 2)

        today_card = QFrame()
        today_card.setObjectName("Card")
        _apply_depth(today_card)
        today_layout = QVBoxLayout(today_card)
        today_title = QLabel("برنامه امروز من")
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
            self.today_list.addItem("امروز تسک زمان‌بندی‌شده‌ای ثبت نشده است.")
        else:
            for t in stats["today_tasks"]:
                self.today_list.addItem(
                    f"• {t.title}  ({format_jalali(t.due_date, with_time=True)}) - [{t.status}]"
                )

        # رسم نمودار وضعیت تسک‌ها
        self.fig.clear()
        ax = self.fig.add_subplot(111)
        ax.set_facecolor("none")
        labels = ["Done", "Pending", "Overdue"]
        values = [stats["completed"], stats["pending"], stats["overdue"]]
        colors = ["#10B981", "#F59E0B", "#EF4444"]
        ax.bar(labels, values, color=colors, width=0.5)
        ax.tick_params(colors="#94A3B8")
        for spine in ax.spines.values():
            spine.set_visible(False)
        self.canvas.draw()
