from datetime import datetime
from sqlalchemy import (
    Boolean,
    Column,
    DateTime,
    ForeignKey,
    Integer,
    String,
    Text,
)
from sqlalchemy.orm import DeclarativeBase, relationship


class Base(DeclarativeBase):
    pass


class Category(Base):
    __tablename__ = "categories"

    id = Column(Integer, primary_key=True)
    name = Column(String(100), unique=True, nullable=False)
    color = Column(String(20), default="#6366F1")
    tasks = relationship("Task", back_populates="category")


class Project(Base):
    __tablename__ = "projects"

    id = Column(Integer, primary_key=True)
    name = Column(String(150), nullable=False)
    description = Column(Text, default="")
    priority = Column(String(20), default="متوسط")
    status = Column(String(30), default="در حال انجام")
    start_date = Column(DateTime, default=datetime.now)
    end_date = Column(DateTime, nullable=True)
    tasks = relationship("Task", back_populates="project")


class Goal(Base):
    __tablename__ = "goals"

    id = Column(Integer, primary_key=True)
    title = Column(String(150), nullable=False)
    timeframe = Column(String(30), default="ماهانه")  # روزانه، هفتگی، ماهانه، بلندمدت
    progress = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.now)


class Task(Base):
    __tablename__ = "tasks"

    id = Column(Integer, primary_key=True)
    title = Column(String(200), nullable=False)
    description = Column(Text, default="")
    category_id = Column(Integer, ForeignKey("categories.id"), nullable=True)
    project_id = Column(Integer, ForeignKey("projects.id"), nullable=True)
    priority = Column(String(20), default="متوسط")  # کم، متوسط، زیاد، بحرانی
    status = Column(String(30), default="انجام نشده")  # انجام نشده، در حال انجام، انجام شده، به تعویق افتاده، لغو شده
    progress = Column(Integer, default=0)
    estimated_minutes = Column(Integer, default=30)
    actual_minutes = Column(Integer, default=0)
    tags = Column(String(250), default="")
    notes = Column(Text, default="")
    attachment_link = Column(String(300), default="")
    recurrence = Column(String(30), default="بدون تکرار")
    created_at = Column(DateTime, default=datetime.now)
    start_date = Column(DateTime, nullable=True)
    due_date = Column(DateTime, nullable=True)
    completed_at = Column(DateTime, nullable=True)
    is_deleted = Column(Boolean, default=False)
    deleted_at = Column(DateTime, nullable=True)

    category = relationship("Category", back_populates="tasks")
    project = relationship("Project", back_populates="tasks")
    reminders = relationship("Reminder", back_populates="task", cascade="all, delete-orphan")


class Reminder(Base):
    __tablename__ = "reminders"

    id = Column(Integer, primary_key=True)
    task_id = Column(Integer, ForeignKey("tasks.id"), nullable=False)
    remind_at = Column(DateTime, nullable=False)
    repeat_interval_minutes = Column(Integer, default=0)  # 0 = بدون تکرار، 15، 30، 60...
    max_repeats = Column(Integer, default=3)
    repeat_count = Column(Integer, default=0)
    is_active = Column(Boolean, default=True)
    quiet_start_hour = Column(Integer, default=23)
    quiet_end_hour = Column(Integer, default=7)

    task = relationship("Task", back_populates="reminders")


class TaskHistory(Base):
    __tablename__ = "task_history"

    id = Column(Integer, primary_key=True)
    task_id = Column(Integer, nullable=False)
    action = Column(String(100), nullable=False)
    timestamp = Column(DateTime, default=datetime.now)


class Setting(Base):
    __tablename__ = "settings"

    key = Column(String(100), primary_key=True)
    value = Column(String(300), nullable=False)
