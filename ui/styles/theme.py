DARK_PREMIUM_QSS = """
QMainWindow, QDialog {
    background-color: #0B1020;
    color: #E2E8F0;
    font-family: "Vazirmatn", "Segoe UI", "Tahoma";
    font-size: 13px;
}
#Sidebar {
    background-color: #111827;
    border-left: 1px solid #1F2937;
}
QPushButton#NavBtn {
    background-color: transparent;
    color: #94A3B8;
    text-align: right;
    padding: 12px 18px;
    border-radius: 12px;
    font-size: 14px;
    font-weight: 600;
}
QPushButton#NavBtn:hover {
    background-color: #1E293B;
    color: #F8FAFC;
}
QPushButton#NavBtn[active="true"] {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #6366F1, stop:1 #8B5CF6);
    color: #FFFFFF;
}
QFrame#Card {
    background-color: #141C2F;
    border: 1px solid #243049;
    border-radius: 18px;
}
QPushButton#PrimaryBtn {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #6366F1, stop:1 #4F46E5);
    color: #FFFFFF;
    border: none;
    border-radius: 12px;
    padding: 10px 18px;
    font-weight: 700;
}
QPushButton#PrimaryBtn:hover {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #818CF8, stop:1 #6366F1);
}
QPushButton#SecondaryBtn {
    background-color: #1E293B;
    color: #E2E8F0;
    border: 1px solid #334155;
    border-radius: 10px;
    padding: 8px 14px;
}
QPushButton#SecondaryBtn:hover {
    background-color: #334155;
}
QLineEdit, QTextEdit, QComboBox, QSpinBox, QDateTimeEdit {
    background-color: #0F172A;
    color: #F8FAFC;
    border: 1px solid #334155;
    border-radius: 10px;
    padding: 8px 12px;
}
QLineEdit:focus, QTextEdit:focus, QComboBox:focus {
    border: 1px solid #6366F1;
}
QTableWidget {
    background-color: #141C2F;
    alternate-background-color: #182238;
    border: 1px solid #243049;
    border-radius: 14px;
    gridline-color: #1E293B;
    color: #E2E8F0;
}
QHeaderView::section {
    background-color: #1E293B;
    color: #CBD5E1;
    padding: 10px;
    border: none;
    font-weight: 700;
}
"""

LIGHT_PREMIUM_QSS = """
QMainWindow, QDialog {
    background-color: #F1F5F9;
    color: #0F172A;
    font-family: "Vazirmatn", "Segoe UI", "Tahoma";
    font-size: 13px;
}
#Sidebar {
    background-color: #FFFFFF;
    border-left: 1px solid #E2E8F0;
}
QPushButton#NavBtn {
    background-color: transparent;
    color: #475569;
    text-align: right;
    padding: 12px 18px;
    border-radius: 12px;
    font-size: 14px;
    font-weight: 600;
}
QPushButton#NavBtn:hover {
    background-color: #F1F5F9;
    color: #0F172A;
}
QPushButton#NavBtn[active="true"] {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #4F46E5, stop:1 #7C3AED);
    color: #FFFFFF;
}
QFrame#Card {
    background-color: #FFFFFF;
    border: 1px solid #E2E8F0;
    border-radius: 18px;
}
QPushButton#PrimaryBtn {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #4F46E5, stop:1 #6366F1);
    color: #FFFFFF;
    border: none;
    border-radius: 12px;
    padding: 10px 18px;
    font-weight: 700;
}
QPushButton#SecondaryBtn {
    background-color: #FFFFFF;
    color: #1E293B;
    border: 1px solid #CBD5E1;
    border-radius: 10px;
    padding: 8px 14px;
}
QLineEdit, QTextEdit, QComboBox, QSpinBox, QDateTimeEdit {
    background-color: #FFFFFF;
    color: #0F172A;
    border: 1px solid #CBD5E1;
    border-radius: 10px;
    padding: 8px 12px;
}
QTableWidget {
    background-color: #FFFFFF;
    alternate-background-color: #F8FAFC;
    border: 1px solid #E2E8F0;
    border-radius: 14px;
    gridline-color: #E2E8F0;
    color: #0F172A;
}
QHeaderView::section {
    background-color: #F8FAFC;
    color: #334155;
    padding: 10px;
    border: none;
    font-weight: 700;
}
"""


def get_stylesheet(theme: str) -> str:
    return LIGHT_PREMIUM_QSS if theme == "light" else DARK_PREMIUM_QSS
