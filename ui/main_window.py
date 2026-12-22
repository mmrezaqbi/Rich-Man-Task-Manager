from PySide6.QtCore import Qt, QTimer, QLocale
from PySide6.QtWidgets import (
    QApplication,
    QCalendarWidget,
    QCheckBox,
    QComboBox,
    QFileDialog,
    QFrame,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QLineEdit,
    QListWidget,
    QMainWindow,
    QMenu,
    QMessageBox,
    QPushButton,
    QStackedWidget,
    QSystemTrayIcon,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
    QStyle,
)

from config import APP_TITLE
from database.db_manager import create_backup, restore_backup
from services.reminder_service import ReminderService
from services.report_service import ReportService
from services.task_service import TaskService
from ui.dashboard import DashboardView
from ui.styles.theme import get_stylesheet
from ui.effects import AuroraBackground, GlowTitle, add_depth, set_dark
from utils.i18n import is_rtl, num, set_language, tr
from ui.task_dialog import TaskDialog
from utils.date_utils import format_jalali


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle(tr(APP_TITLE))
        self.resize(1280, 780)
        self._apply_direction()

        self.current_theme = TaskService.get_theme()
        self.apply_theme(self.current_theme)

        # تایمر پومودورو
        self.pomo_seconds = 25 * 60
        self.pomo_timer = QTimer(self)
        self.pomo_timer.timeout.connect(self._tick_pomo)

        self._setup_tray()
        self._setup_ui()

        self.reminder_service = ReminderService(self)
        self.reminder_service.reminder_triggered.connect(self._show_notification)

    def _setup_tray(self) -> None:
        self.tray = QSystemTrayIcon(self)
        icon = self.style().standardIcon(QStyle.SP_ComputerIcon)
        self.tray.setIcon(icon)
        menu = QMenu()
        menu.addAction(tr("نمایش برنامه"), self.showNormal)
        menu.addAction(tr("خروج کامل"), QApplication.instance().quit)
        self.tray.setContextMenu(menu)
        self.tray.show()

    def _show_notification(self, title: str, message: str) -> None:
        self.tray.showMessage(title, message, QSystemTrayIcon.Information, 8000)

    def _apply_direction(self) -> None:
        direction = Qt.RightToLeft if is_rtl() else Qt.LeftToRight
        QApplication.instance().setLayoutDirection(direction)
        self.setLayoutDirection(direction)
        self.setLocale(QLocale(QLocale.Persian if is_rtl() else QLocale.English))

    def apply_language(self, lang: str) -> None:
        set_language(lang)
        TaskService.set_setting("language", lang)
        self._apply_direction()
        self.setWindowTitle(tr(APP_TITLE))
        self.tray.hide()
        self.tray.deleteLater()
        self._setup_tray()
        self._setup_ui()  # setCentralWidget disposes the old widgets
        self._switch_page(7)
        if self.pomo_seconds != 25 * 60:
            self.pomo_lbl.setText(num("{:02d}:{:02d}".format(*divmod(self.pomo_seconds, 60))))

    def apply_theme(self, theme: str) -> None:
        self.current_theme = theme
        TaskService.set_theme(theme)
        QApplication.instance().setStyleSheet(get_stylesheet(theme))
        set_dark(theme != "light")
        self.update()

    def _setup_ui(self) -> None:
        central = AuroraBackground()
        self.setCentralWidget(central)
        main_layout = QHBoxLayout(central)
        main_layout.setContentsMargins(14, 14, 14, 14)
        main_layout.setSpacing(0)

        # Sidebar
        sidebar = QFrame()
        sidebar.setObjectName("Sidebar")
        sidebar.setFixedWidth(240)
        add_depth(sidebar)
        sb_layout = QVBoxLayout(sidebar)
        sb_layout.setContentsMargins(14, 24, 14, 20)
        sb_layout.setSpacing(8)

        logo = GlowTitle(tr("تسک‌منیجر پرو"), 19)
        sb_layout.addWidget(logo)

        self.nav_buttons = []
        pages = [
            (tr("داشبورد"), 0),
            (tr("مدیریت تسک‌ها"), 1),
            (tr("تقویم و زمان‌بندی"), 2),
            (tr("پروژه‌ها و اهداف"), 3),
            (tr("تایمر پومودورو"), 4),
            (tr("گزارش‌گیری"), 5),
            (tr("سطل زباله"), 6),
            (tr("تنظیمات"), 7),
        ]
        for label, idx in pages:
            btn = QPushButton(label)
            btn.setObjectName("NavBtn")
            btn.clicked.connect(lambda checked=False, i=idx: self._switch_page(i))
            sb_layout.addWidget(btn)
            self.nav_buttons.append(btn)

        sb_layout.addStretch()
        new_task_btn = QPushButton(tr("+ تسک جدید"))
        new_task_btn.setObjectName("PrimaryBtn")
        new_task_btn.clicked.connect(self._open_new_task)
        sb_layout.addWidget(new_task_btn)

        main_layout.addWidget(sidebar)

        # صفحات اصلی
        self.stack = QStackedWidget()
        self.stack.setContentsMargins(24, 20, 24, 20)

        self.dashboard_view = DashboardView()
        self.stack.addWidget(self.dashboard_view)
        self.stack.addWidget(self._build_tasks_page())
        self.stack.addWidget(self._build_calendar_page())
        self.stack.addWidget(self._build_projects_page())
        self.stack.addWidget(self._build_pomodoro_page())
        self.stack.addWidget(self._build_reports_page())
        self.stack.addWidget(self._build_trash_page())
        self.stack.addWidget(self._build_settings_page())

        main_layout.addWidget(self.stack, 1)
        self._switch_page(0)

    def _switch_page(self, index: int) -> None:
        self.stack.setCurrentIndex(index)
        for i, btn in enumerate(self.nav_buttons):
            btn.setProperty("active", i == index)
            btn.style().unpolish(btn)
            btn.style().polish(btn)
        if index == 0:
            self.dashboard_view.refresh()
        elif index == 1:
            self._load_tasks_table()
        elif index == 3:
            self._load_projects_and_goals()
        elif index == 6:
            self._load_trash_table()

    # --- صفحه تسک‌ها ---
    def _build_tasks_page(self) -> QWidget:
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setSpacing(14)

        top = QHBoxLayout()
        self.search_in = QLineEdit()
        self.search_in.setPlaceholderText(tr("جستجو در عنوان، توضیحات یا تگ‌ها..."))
        self.search_in.textChanged.connect(self._load_tasks_table)

        self.filter_combo = QComboBox()
        for v in ["همه", "امروز", "انجام نشده", "انجام شده", "عقب افتاده", "اولویت بالا"]:
            self.filter_combo.addItem(tr(v), v)
        self.filter_combo.currentIndexChanged.connect(self._load_tasks_table)

        add_btn = QPushButton(tr("+ افزودن تسک"))
        add_btn.setObjectName("PrimaryBtn")
        add_btn.clicked.connect(self._open_new_task)

        top.addWidget(self.search_in, 2)
        top.addWidget(self.filter_combo, 1)
        top.addWidget(add_btn)
        layout.addLayout(top)

        self.tasks_table = QTableWidget(0, 7)
        self.tasks_table.setHorizontalHeaderLabels([tr("انجام"), tr("عنوان"), tr("دسته"), tr("اولویت"), tr("وضعیت"), tr("سررسید"), tr("عملیات")])
        self.tasks_table.horizontalHeader().setSectionResizeMode(1, QHeaderView.Stretch)
        self.tasks_table.setAlternatingRowColors(True)
        layout.addWidget(self.tasks_table)
        return page

    def _load_tasks_table(self) -> None:
        tasks = TaskService.list_tasks(
            search=self.search_in.text(),
            quick_filter=self.filter_combo.currentData(),
        )
        self.tasks_table.setRowCount(len(tasks))
        for row, t in enumerate(tasks):
            chk = QCheckBox()
            chk.setChecked(t.status == "انجام شده")
            chk.stateChanged.connect(lambda _s, tid=t.id: self._toggle_task(tid))
            self.tasks_table.setCellWidget(row, 0, chk)

            self.tasks_table.setItem(row, 1, QTableWidgetItem(t.title))
            self.tasks_table.setItem(row, 2, QTableWidgetItem(tr(t.category.name) if t.category else "—"))
            self.tasks_table.setItem(row, 3, QTableWidgetItem(tr(t.priority)))
            self.tasks_table.setItem(row, 4, QTableWidgetItem(tr(t.status)))
            self.tasks_table.setItem(row, 5, QTableWidgetItem(format_jalali(t.due_date, with_time=True)))

            del_btn = QPushButton(tr("حذف"))
            del_btn.setObjectName("SecondaryBtn")
            del_btn.clicked.connect(lambda _c=False, tid=t.id: self._delete_task(tid))
            self.tasks_table.setCellWidget(row, 6, del_btn)

    def _open_new_task(self) -> None:
        dlg = TaskDialog(parent=self)
        if dlg.exec():
            TaskService.save_task(dlg.get_data())
            self._load_tasks_table()
            self.dashboard_view.refresh()

    def _toggle_task(self, task_id: int) -> None:
        TaskService.toggle_complete(task_id)
        self._load_tasks_table()
        self.dashboard_view.refresh()

    def _delete_task(self, task_id: int) -> None:
        TaskService.soft_delete(task_id)
        self._load_tasks_table()
        self.dashboard_view.refresh()

    # --- صفحه تقویم ---
    def _build_calendar_page(self) -> QWidget:
        page = QWidget()
        layout = QVBoxLayout(page)
        title = GlowTitle(tr("تقویم و برنامه‌ریزی"), 20)
        cal = QCalendarWidget()
        layout.addWidget(title)
        layout.addWidget(cal)
        return page

    # --- صفحه پروژه‌ها و اهداف ---
    def _build_projects_page(self) -> QWidget:
        page = QWidget()
        layout = QHBoxLayout(page)

        proj_box = QVBoxLayout()
        proj_box.addWidget(QLabel(tr("پروژه‌ها")))
        self.proj_in = QLineEdit()
        self.proj_in.setPlaceholderText(tr("نام پروژه جدید..."))
        proj_btn = QPushButton(tr("افزودن پروژه"))
        proj_btn.setObjectName("PrimaryBtn")
        proj_btn.clicked.connect(self._add_project)
        self.proj_list = QListWidget()
        proj_box.addWidget(self.proj_in)
        proj_box.addWidget(proj_btn)
        proj_box.addWidget(self.proj_list)

        goal_box = QVBoxLayout()
        goal_box.addWidget(QLabel(tr("اهداف شخصی")))
        self.goal_in = QLineEdit()
        self.goal_in.setPlaceholderText(tr("عنوان هدف جدید..."))
        goal_btn = QPushButton(tr("افزودن هدف"))
        goal_btn.setObjectName("PrimaryBtn")
        goal_btn.clicked.connect(self._add_goal)
        self.goal_list = QListWidget()
        goal_box.addWidget(self.goal_in)
        goal_box.addWidget(goal_btn)
        goal_box.addWidget(self.goal_list)

        layout.addLayout(proj_box)
        layout.addLayout(goal_box)
        return page

    def _add_project(self) -> None:
        if self.proj_in.text().strip():
            TaskService.add_project(self.proj_in.text().strip(), "", "متوسط")
            self.proj_in.clear()
            self._load_projects_and_goals()

    def _add_goal(self) -> None:
        if self.goal_in.text().strip():
            TaskService.add_goal(self.goal_in.text().strip(), "ماهانه")
            self.goal_in.clear()
            self._load_projects_and_goals()

    def _load_projects_and_goals(self) -> None:
        self.proj_list.clear()
        for p in TaskService.get_projects():
            self.proj_list.addItem(f"• {p.name} ({tr(p.status)})")
        self.goal_list.clear()
        for g in TaskService.get_goals():
            self.goal_list.addItem(f"• {g.title} ({tr(g.timeframe)})")

    # --- تایمر پومودورو ---
    def _build_pomodoro_page(self) -> QWidget:
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setAlignment(Qt.AlignCenter)
        self.pomo_lbl = GlowTitle(num("25:00"), 72)
        btns = QHBoxLayout()
        start_btn = QPushButton(tr("شروع تمرکز"))
        start_btn.setObjectName("PrimaryBtn")
        start_btn.clicked.connect(lambda: self.pomo_timer.start(1000))
        stop_btn = QPushButton(tr("توقف"))
        stop_btn.setObjectName("SecondaryBtn")
        stop_btn.clicked.connect(self.pomo_timer.stop)
        reset_btn = QPushButton(tr("ریست ۲۵ دقیقه"))
        reset_btn.setObjectName("SecondaryBtn")
        reset_btn.clicked.connect(self._reset_pomo)
        btns.addWidget(start_btn)
        btns.addWidget(stop_btn)
        btns.addWidget(reset_btn)
        layout.addWidget(self.pomo_lbl, alignment=Qt.AlignCenter)
        layout.addLayout(btns)
        return page

    def _tick_pomo(self) -> None:
        if self.pomo_seconds > 0:
            self.pomo_seconds -= 1
            m, s = divmod(self.pomo_seconds, 60)
            self.pomo_lbl.setText(num(f"{m:02d}:{s:02d}"))
        else:
            self.pomo_timer.stop()
            self._show_notification(tr("پومودورو"), tr("زمان تمرکز به پایان رسید! ۵ دقیقه استراحت کنید."))

    def _reset_pomo(self) -> None:
        self.pomo_timer.stop()
        self.pomo_seconds = 25 * 60
        self.pomo_lbl.setText(num("25:00"))

    # --- گزارش‌گیری ---
    def _build_reports_page(self) -> QWidget:
        page = QWidget()
        layout = QVBoxLayout(page)
        title = GlowTitle(tr("گزارش‌گیری و خروجی اطلاعات"), 20)
        layout.addWidget(title)

        row = QHBoxLayout()
        pdf_btn = QPushButton(tr("خروجی PDF فارسی"))
        pdf_btn.setObjectName("PrimaryBtn")
        pdf_btn.clicked.connect(lambda: self._export("pdf"))

        xlsx_btn = QPushButton(tr("خروجی Excel (XLSX)"))
        xlsx_btn.setObjectName("PrimaryBtn")
        xlsx_btn.clicked.connect(lambda: self._export("xlsx"))

        csv_btn = QPushButton(tr("خروجی CSV"))
        csv_btn.setObjectName("SecondaryBtn")
        csv_btn.clicked.connect(lambda: self._export("csv"))

        row.addWidget(pdf_btn)
        row.addWidget(xlsx_btn)
        row.addWidget(csv_btn)
        row.addStretch()
        layout.addLayout(row)
        layout.addStretch()
        return page

    def _export(self, fmt: str) -> None:
        path, _ = QFileDialog.getSaveFileName(self, tr("ذخیره گزارش"), f"tasks_report.{fmt}", f"*.{fmt}")
        if not path:
            return
        tasks = TaskService.list_tasks()
        if fmt == "pdf":
            ReportService.export_pdf(tasks, path)
        elif fmt == "xlsx":
            ReportService.export_excel(tasks, path)
        else:
            ReportService.export_csv(tasks, path)
        QMessageBox.information(self, tr("موفق"), tr("گزارش با موفقیت ذخیره شد."))

    # --- سطل زباله ---
    def _build_trash_page(self) -> QWidget:
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.addWidget(QLabel(tr("سطل زباله (امکان بازیابی تسک‌های حذف شده)")))
        self.trash_table = QTableWidget(0, 3)
        self.trash_table.setHorizontalHeaderLabels([tr("عنوان"), tr("اولویت"), tr("عملیات")])
        self.trash_table.horizontalHeader().setSectionResizeMode(0, QHeaderView.Stretch)
        layout.addWidget(self.trash_table)
        return page

    def _load_trash_table(self) -> None:
        tasks = TaskService.list_tasks(only_deleted=True)
        self.trash_table.setRowCount(len(tasks))
        for row, t in enumerate(tasks):
            self.trash_table.setItem(row, 0, QTableWidgetItem(t.title))
            self.trash_table.setItem(row, 1, QTableWidgetItem(tr(t.priority)))
            btn = QPushButton(tr("بازیابی"))
            btn.setObjectName("PrimaryBtn")
            btn.clicked.connect(lambda _c=False, tid=t.id: self._restore_task(tid))
            self.trash_table.setCellWidget(row, 2, btn)

    def _restore_task(self, task_id: int) -> None:
        TaskService.restore_task(task_id)
        self._load_trash_table()

    # --- تنظیمات ---
    def _build_settings_page(self) -> QWidget:
        page = QWidget()
        layout = QVBoxLayout(page)
        title = GlowTitle(tr("تنظیمات و پشتیبان‌گیری"), 20)
        layout.addWidget(title)

        theme_row = QHBoxLayout()
        dark_btn = QPushButton(tr("تم تاریک (Dark Premium)"))
        dark_btn.setObjectName("PrimaryBtn")
        dark_btn.clicked.connect(lambda: self.apply_theme("dark"))
        light_btn = QPushButton(tr("تم روشن (Light Premium)"))
        light_btn.setObjectName("SecondaryBtn")
        light_btn.clicked.connect(lambda: self.apply_theme("light"))
        theme_row.addWidget(dark_btn)
        theme_row.addWidget(light_btn)
        theme_row.addStretch()
        layout.addLayout(theme_row)

        lang_row = QHBoxLayout()
        for text, code in (("فارسی", "fa"), ("English", "en")):
            b = QPushButton(text)
            b.setObjectName("PrimaryBtn" if (code == "fa") == is_rtl() else "SecondaryBtn")
            b.clicked.connect(lambda _c=False, c=code: QTimer.singleShot(0, lambda: self.apply_language(c)))
            lang_row.addWidget(b)
        lang_row.addStretch()
        layout.addLayout(lang_row)

        backup_row = QHBoxLayout()
        bk_btn = QPushButton(tr("گرفتن بکاپ از دیتابیس"))
        bk_btn.setObjectName("PrimaryBtn")
        bk_btn.clicked.connect(self._do_backup)
        rs_btn = QPushButton(tr("بازیابی بکاپ"))
        rs_btn.setObjectName("SecondaryBtn")
        rs_btn.clicked.connect(self._do_restore)
        backup_row.addWidget(bk_btn)
        backup_row.addWidget(rs_btn)
        backup_row.addStretch()
        layout.addLayout(backup_row)
        layout.addStretch()
        return page

    def _do_backup(self) -> None:
        dest = create_backup()
        QMessageBox.information(self, tr("بکاپ موفق"), tr("فایل بکاپ در مسیر زیر ذخیره شد:") + f"\n{dest}")

    def _do_restore(self) -> None:
        path, _ = QFileDialog.getOpenFileName(self, tr("انتخاب فایل بکاپ"), "", "Database (*.db)")
        if path:
            restore_backup(path)
            QMessageBox.information(self, tr("بازیابی موفق"), tr("دیتابیس بازیابی شد. لطفاً برنامه را مجدداً باز کنید."))
