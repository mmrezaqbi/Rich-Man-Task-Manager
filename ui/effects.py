from PySide6.QtCore import Qt, QPointF, QRectF, QVariantAnimation
from PySide6.QtGui import QColor, QFont, QFontMetricsF, QLinearGradient, QPainter, QPainterPath, QPolygonF, QRadialGradient
from PySide6.QtWidgets import QGraphicsDropShadowEffect, QWidget

_dark = True

def set_dark(value: bool) -> None:
    global _dark
    _dark = value

class AuroraBackground(QWidget):
    """Soft colour blobs that the translucent panels sit on."""
    def paintEvent(self, event) -> None:
        p = QPainter(self)
        w, h = self.width(), self.height()
        p.fillRect(self.rect(), QColor("#070B1F" if _dark else "#DCE7F7"))
        for x, y, r, color in ((0.1, 0.1, .55, "#6D5DFB"), (0.9, 0.2, .45, "#06B6D4"),
                               (0.6, 1.0, .6, "#DB2777"), (0.25, 0.85, .35, "#2563EB")):
            g = QRadialGradient(QPointF(w * x, h * y), w * r)
            c = QColor(color)
            c.setAlpha(125 if _dark else 100)
            g.setColorAt(0, c)
            c.setAlpha(0)
            g.setColorAt(1, c)
            p.fillRect(self.rect(), g)

class _Lift(QGraphicsDropShadowEffect):
    """Drop shadow that deepens while the pointer is over the card."""
    def __init__(self, widget):
        super().__init__(widget)
        self.setColor(QColor(5, 8, 30, 110))
        self.anim = QVariantAnimation(self)
        self.anim.setDuration(180)
        self.anim.valueChanged.connect(self._apply)
        self._apply(0.0)
        widget.installEventFilter(self)

    def _apply(self, t) -> None:
        self.setBlurRadius(26 + 22 * t)
        self.setOffset(0, 8 + 8 * t)

    def eventFilter(self, obj, event) -> bool:
        if event.type() in (event.Type.Enter, event.Type.Leave):
            self.anim.stop()
            self.anim.setStartValue((self.blurRadius() - 26) / 22)
            self.anim.setEndValue(1.0 if event.type() == event.Type.Enter else 0.0)
            self.anim.start()
        return False

def add_depth(widget: QWidget) -> None:
    widget.setGraphicsEffect(_Lift(widget))

class GlowTitle(QWidget):
    """Extruded 3D text with a gradient face; follows the layout direction."""
    def __init__(self, text: str, size: int, accent: str = "#8B5CF6", parent=None):
        super().__init__(parent)
        self._text, self._accent = text, QColor(accent)
        self._font = QFont()
        self._font.setFamilies(["Vazirmatn", "Segoe UI", "Tahoma"])
        self._font.setPixelSize(size)
        self._font.setWeight(QFont.ExtraBold)
        m = QFontMetricsF(self._font)
        self.setMinimumSize(int(m.horizontalAdvance(text)) + 16, int(m.height()) + 10)

    def setText(self, text: str) -> None:
        self._text = text
        self.update()

    def paintEvent(self, event) -> None:
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        m = QFontMetricsF(self._font)
        x = self.width() - m.horizontalAdvance(self._text) - 6 if self.layoutDirection() == Qt.RightToLeft else 6
        path = QPainterPath()
        path.addText(x, m.ascent() + 3, self._font, self._text)
        side = self._accent.darker(230)
        for d in range(4, 0, -1):
            p.fillPath(path.translated(d * .6, d), side)
        g = QLinearGradient(0, 0, 0, self.height())
        g.setColorAt(0.1, QColor("#FFFFFF") if _dark else self._accent)
        g.setColorAt(0.9, self._accent.lighter(125) if _dark else self._accent.darker(150))
        p.fillPath(path, g)

class Bars3D(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._data = []
        self.setMinimumSize(260, 220)

    def set_data(self, data) -> None:
        self._data = data
        self.update()

    def paintEvent(self, event) -> None:
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        if not self._data:
            return
        slot = self.width() / len(self._data)
        top = max(1, max(v for _, v, _ in self._data))
        base, depth = self.height() - 30, 12
        for i, (label, value, color) in enumerate(self._data):
            c, w = QColor(color), slot * .45
            x = i * slot + (slot - w - depth) / 2
            y = base - max(4, (base - 40) * value / top)
            g = QLinearGradient(x, y, x, base)
            g.setColorAt(0, c.lighter(125))
            g.setColorAt(1, c.darker(140))
            p.setPen(Qt.NoPen)
            p.setBrush(g)
            p.drawRect(QRectF(x, y, w, base - y))
            for shade, pts in ((c.lighter(155), [(x, y), (x + depth, y - depth), (x + w + depth, y - depth), (x + w, y)]),
                               (c.darker(175), [(x + w, y), (x + w + depth, y - depth), (x + w + depth, base - depth), (x + w, base)])):
                p.setBrush(shade)
                p.drawPolygon(QPolygonF([QPointF(*q) for q in pts]))
            p.setPen(QColor("#CBD5E1" if _dark else "#334155"))
            p.drawText(QRectF(i * slot, base + 6, slot, 22), Qt.AlignCenter, label)
            p.drawText(QRectF(x, y - depth - 22, w + depth, 20), Qt.AlignCenter, str(value))
