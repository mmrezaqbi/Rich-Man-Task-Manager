import shutil
from datetime import datetime
from pathlib import Path
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session

from config import BACKUP_DIR, DB_PATH, logger
from database.models import Base, Category, Setting

engine = create_engine(f"sqlite:///{DB_PATH}", echo=False, future=True)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)


def init_db() -> None:
    Base.metadata.create_all(bind=engine)
    with SessionLocal() as db:
        if db.query(Category).count() == 0:
            defaults = [
                ("کار", "#6366F1"),
                ("تحصیل", "#0EA5E9"),
                ("زندگی شخصی", "#10B981"),
                ("ورزش", "#F59E0B"),
                ("مطالعه", "#8B5CF6"),
                ("اهداف بلندمدت", "#EC4899"),
            ]
            for name, color in defaults:
                db.add(Category(name=name, color=color))
        if not db.get(Setting, "theme"):
            db.add(Setting(key="theme", value="dark"))
        db.commit()
    logger.info("Database initialized at %s", DB_PATH)


def get_session() -> Session:
    return SessionLocal()


def create_backup() -> Path:
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    dest = BACKUP_DIR / f"backup_{stamp}.db"
    shutil.copy2(DB_PATH, dest)
    return dest


def restore_backup(source_path: str) -> None:
    engine.dispose()
    shutil.copy2(source_path, DB_PATH)
