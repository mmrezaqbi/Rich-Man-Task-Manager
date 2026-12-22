from utils.i18n import is_rtl, num, tr
import sys
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QApplication, QMessageBox

from config import logger
from database.db_manager import init_db
from ui.main_window import MainWindow
from services.task_service import TaskService
from utils.i18n import set_language


def handle_exception(exc_type, exc_value, exc_traceback) -> None:
    logger.critical("Unhandled exception", exc_info=(exc_type, exc_value, exc_traceback))
    QMessageBox.critical(None, tr("خطای سیستمی"), f"خطایی رخ داد و در فایل لاگ ثبت شد:\n{exc_value}")


def main() -> None:
    sys.excepthook = handle_exception
    init_db()
    set_language(TaskService.get_setting("language", "fa"))

    app = QApplication(sys.argv)

    window = MainWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
