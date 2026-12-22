import logging
import os
from pathlib import Path

APP_NAME = "TaskManagerPro"
APP_TITLE = "مدیریت هوشمند تسک و برنامه‌ریزی"
APP_VERSION = "1.0.0"

# مسیر امن ذخیره دیتابیس و لاگ‌ها در AppData ویندوز
if os.name == "nt":
    BASE_DATA_DIR = Path(os.environ.get("APPDATA", Path.home())) / APP_NAME
else:
    BASE_DATA_DIR = Path.home() / f".{APP_NAME.lower()}"

BASE_DATA_DIR.mkdir(parents=True, exist_ok=True)
DB_PATH = BASE_DATA_DIR / "taskmanager.db"
BACKUP_DIR = BASE_DATA_DIR / "backups"
BACKUP_DIR.mkdir(parents=True, exist_ok=True)
LOG_PATH = BASE_DATA_DIR / "app.log"

logging.basicConfig(
    filename=str(LOG_PATH),
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    encoding="utf-8",
)
logger = logging.getLogger(APP_NAME)
