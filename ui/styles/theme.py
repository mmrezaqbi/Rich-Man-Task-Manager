from utils.i18n import is_rtl

_QSS = """
QMainWindow, QDialog { color: $text; font-family: "Vazirmatn", "Segoe UI", "Tahoma"; font-size: 13px; }
QDialog, QMessageBox { background: $solid; }
QLabel { color: $text; background: transparent; }
QCheckBox { color: $text; }
#Sidebar, QFrame#Card {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 $glass_hi, stop:0.45 $glass, stop:1 $glass_lo);
    border: 1px solid $edge; border-top-color: $shine; border-radius: 22px; }
QPushButton#NavBtn { background: transparent; color: $text; border: 1px solid transparent;
    text-align: left; /* Qt mirrors this to the right in RTL */
    padding: 12px 18px; border-radius: 16px; font-size: 14px; font-weight: 600; }
QPushButton#NavBtn:hover { background: $glass; border-color: $edge; }
QPushButton#NavBtn[active="true"], QPushButton#PrimaryBtn {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #A5B4FC, stop:0.12 #7C74F7, stop:1 #5B45D6);
    color: white; border: 1px solid #8B83F5; border-bottom: 3px solid #372A91; border-radius: 16px; }
QPushButton#PrimaryBtn { padding: 9px 18px; font-weight: 700; }
QPushButton#PrimaryBtn:pressed { border-bottom-width: 1px; padding-top: 11px; }
QPushButton#SecondaryBtn { background: $glass; color: $text; border: 1px solid $edge;
    border-top-color: $shine; border-radius: 13px; padding: 7px 14px; }
QPushButton#SecondaryBtn:hover { background: $glass_hi; }
QLineEdit, QTextEdit, QComboBox, QSpinBox, QDateTimeEdit { background: $glass; color: $text;
    border: 1px solid $edge; border-radius: 12px; padding: 8px 12px; }
QLineEdit:focus, QTextEdit:focus, QComboBox:focus, QSpinBox:focus, QDateTimeEdit:focus { border: 1px solid #818CF8; }
QTableWidget, QListWidget { background: $glass; alternate-background-color: $glass_lo;
    border: 1px solid $edge; border-radius: 18px; gridline-color: $edge; color: $text; }
QHeaderView, QTableCornerButton::section { background: transparent; }
QHeaderView::section { background: $glass_hi; color: $text; padding: 10px; border: none; font-weight: 700; }
QComboBox QAbstractItemView, QMenu, QCalendarWidget QWidget { background-color: $solid; color: $text;
    selection-background-color: #6D5DFB; selection-color: white; }
"""

_DARK = dict(text="#F1F5FF", solid="#151B36", glass="rgba(255,255,255,22)", glass_hi="rgba(255,255,255,48)",
             glass_lo="rgba(255,255,255,10)", edge="rgba(255,255,255,38)", shine="rgba(255,255,255,120)")
_LIGHT = dict(text="#111A35", solid="#F4F7FE", glass="rgba(255,255,255,135)", glass_hi="rgba(255,255,255,200)",
              glass_lo="rgba(255,255,255,80)", edge="rgba(255,255,255,190)", shine="rgba(255,255,255,255)")


def get_stylesheet(theme: str) -> str:
    qss = _QSS
    colors = _LIGHT if theme == "light" else _DARK
    for key in sorted(colors, key=len, reverse=True):
        qss = qss.replace("$" + key, colors[key])
    return qss
