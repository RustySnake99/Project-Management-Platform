from sqlalchemy import func, select
from sqlalchemy.orm import Session
from app.auth import visible_project_condition
from app.models import Project, ProjectStatus, Task, TaskStatus, User

def get_statistics(db: Session, user: User) -> dict:
    visible = visible_project_condition(user)
    total_projects = db.scalar(select(func.count()).select_from(Project).where(visible)) or 0
    active_projects = db.scalar(select(func.count()).select_from(Project).where(visible, Project.status == ProjectStatus.ACTIVE)) or 0

    rows = db.execute(select(Task.status, func.count()).where(Task.project.has(visible)).group_by(Task.status)).all()
    counts = {status: n for status, n in rows}
    total_tasks = sum(counts.values())
    completed_tasks = counts.get(TaskStatus.COMPLETED, 0)

    return {
        "total_projects": total_projects,
        "active_projects": active_projects,
        "total_tasks": total_tasks,
        "completed_tasks": completed_tasks,
        "pending_tasks": total_tasks - completed_tasks
    }