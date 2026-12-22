from datetime import datetime, timedelta
from typing import Dict, List, Optional
from sqlalchemy.orm import joinedload

from database.db_manager import get_session
from database.models import Category, Goal, Project, Reminder, Setting, Task, TaskHistory


class TaskService:
    @staticmethod
    def get_categories() -> List[Category]:
        with get_session() as db:
            return db.query(Category).order_by(Category.name).all()

    @staticmethod
    def get_projects() -> List[Project]:
        with get_session() as db:
            return db.query(Project).order_by(Project.id.desc()).all()

    @staticmethod
    def add_project(name: str, description: str, priority: str) -> Project:
        with get_session() as db:
            proj = Project(name=name, description=description, priority=priority)
            db.add(proj)
            db.commit()
            db.refresh(proj)
            return proj

    @staticmethod
    def get_goals() -> List[Goal]:
        with get_session() as db:
            return db.query(Goal).order_by(Goal.id.desc()).all()

    @staticmethod
    def add_goal(title: str, timeframe: str, progress: int = 0) -> Goal:
        with get_session() as db:
            goal = Goal(title=title, timeframe=timeframe, progress=progress)
            db.add(goal)
            db.commit()
            db.refresh(goal)
            return goal

    @staticmethod
    def list_tasks(
        include_deleted: bool = False,
        only_deleted: bool = False,
        search: str = "",
        quick_filter: str = "همه",
    ) -> List[Task]:
        with get_session() as db:
            q = db.query(Task).options(
                joinedload(Task.category),
                joinedload(Task.project),
                joinedload(Task.reminders),
            )
            if only_deleted:
                q = q.filter(Task.is_deleted.is_(True))
            elif not include_deleted:
                q = q.filter(Task.is_deleted.is_(False))

            now = datetime.now()
            today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
            today_end = today_start + timedelta(days=1)

            if quick_filter == "امروز":
                q = q.filter(Task.due_date >= today_start, Task.due_date < today_end)
            elif quick_filter == "انجام نشده":
                q = q.filter(Task.status != "انجام شده")
            elif quick_filter == "انجام شده":
                q = q.filter(Task.status == "انجام شده")
            elif quick_filter == "عقب افتاده":
                q = q.filter(Task.due_date < now, Task.status != "انجام شده")
            elif quick_filter == "اولویت بالا":
                q = q.filter(Task.priority.in_(["زیاد", "بحرانی"]))

            tasks = q.order_by(Task.due_date.asc().nullslast(), Task.id.desc()).all()

            if search.strip():
                s = search.strip().lower()
                tasks = [
                    t for t in tasks
                    if s in t.title.lower()
                    or s in (t.description or "").lower()
                    or s in (t.tags or "").lower()
                ]
            return tasks

    @staticmethod
    def save_task(data: Dict, task_id: Optional[int] = None) -> Task:
        with get_session() as db:
            if task_id:
                task = db.get(Task, task_id)
                action = "ویرایش تسک"
            else:
                task = Task()
                db.add(task)
                action = "ایجاد تسک"

            task.title = data["title"]
            task.description = data.get("description", "")
            task.category_id = data.get("category_id")
            task.project_id = data.get("project_id")
            task.priority = data.get("priority", "متوسط")
            task.status = data.get("status", "انجام نشده")
            task.progress = data.get("progress", 0)
            task.estimated_minutes = data.get("estimated_minutes", 30)
            task.tags = data.get("tags", "")
            task.due_date = data.get("due_date")

            if task.status == "انجام شده" and not task.completed_at:
                task.completed_at = datetime.now()
                task.progress = 100

            db.flush()

            # تنظیم یادآور هوشمند
            if data.get("reminder_enabled") and data.get("due_date"):
                db.query(Reminder).filter(Reminder.task_id == task.id).delete()
                rem = Reminder(
                    task_id=task.id,
                    remind_at=data["due_date"],
                    repeat_interval_minutes=data.get("repeat_interval_minutes", 0),
                    max_repeats=data.get("max_repeats", 3),
                    is_active=True,
                )
                db.add(rem)

            db.add(TaskHistory(task_id=task.id, action=action))
            db.commit()
            db.refresh(task)
            return task

    @staticmethod
    def toggle_complete(task_id: int) -> None:
        with get_session() as db:
            task = db.get(Task, task_id)
            if not task:
                return
            if task.status == "انجام شده":
                task.status = "انجام نشده"
                task.completed_at = None
                task.progress = 0
                action = "بازگردانی به انجام نشده"
            else:
                task.status = "انجام شده"
                task.completed_at = datetime.now()
                task.progress = 100
                for r in task.reminders:
                    r.is_active = False
                action = "تکمیل تسک"
            db.add(TaskHistory(task_id=task.id, action=action))
            db.commit()

    @staticmethod
    def soft_delete(task_id: int) -> None:
        with get_session() as db:
            task = db.get(Task, task_id)
            if task:
                task.is_deleted = True
                task.deleted_at = datetime.now()
                db.add(TaskHistory(task_id=task.id, action="انتقال به سطل زباله"))
                db.commit()

    @staticmethod
    def restore_task(task_id: int) -> None:
        with get_session() as db:
            task = db.get(Task, task_id)
            if task:
                task.is_deleted = False
                task.deleted_at = None
                db.add(TaskHistory(task_id=task.id, action="بازیابی از سطل زباله"))
                db.commit()

    @staticmethod
    def get_dashboard_stats() -> Dict:
        tasks = TaskService.list_tasks()
        now = datetime.now()
        today = now.date()

        total = len(tasks)
        completed = sum(1 for t in tasks if t.status == "انجام شده")
        in_progress = sum(1 for t in tasks if t.status == "در حال انجام")
        pending = total - completed
        overdue = sum(
            1 for t in tasks if t.due_date and t.due_date < now and t.status != "انجام شده"
        )
        today_tasks = [t for t in tasks if t.due_date and t.due_date.date() == today]
        high_priority = sum(
            1 for t in tasks if t.priority in ("زیاد", "بحرانی") and t.status != "انجام شده"
        )
        completion_rate = int((completed / total) * 100) if total else 0

        by_category: Dict[str, int] = {}
        for t in tasks:
            cname = t.category.name if t.category else "بدون دسته"
            by_category[cname] = by_category.get(cname, 0) + 1

        return {
            "total": total,
            "completed": completed,
            "pending": pending,
            "in_progress": in_progress,
            "overdue": overdue,
            "today_count": len(today_tasks),
            "today_tasks": today_tasks,
            "high_priority": high_priority,
            "completion_rate": completion_rate,
            "by_category": by_category,
        }

    @staticmethod
    def get_theme() -> str:
        with get_session() as db:
            s = db.get(Setting, "theme")
            return s.value if s else "dark"

    @staticmethod
    def set_theme(theme_name: str) -> None:
        with get_session() as db:
            s = db.get(Setting, "theme")
            if s:
                s.value = theme_name
            else:
                db.add(Setting(key="theme", value=theme_name))
            db.commit()

    @staticmethod
    def get_setting(key: str, default: str) -> str:
        with get_session() as db:
            s = db.get(Setting, key)
            return s.value if s else default

    @staticmethod
    def set_setting(key: str, value: str) -> None:
        with get_session() as db:
            db.merge(Setting(key=key, value=value))
            db.commit()
