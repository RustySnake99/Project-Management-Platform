import math

from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session, joinedload
from app.auth import Action, authorize
from app.core.exceptions import AppError, NotFoundError
from app.models import Project, Task, TaskPriority, TaskStatus, User
from app.schemas.task import CreateTask, UpdateTask

COMPLETION_FIELDS = {"status", "assigned_to_id", "title", "description", "due_date"}
NON_NULLABLE_FIELDS = {"title", "status", "priority"}

def _get_project(db: Session, project_id: int) -> Project:
    project = db.get(Project, project_id)
    if project is None:
        raise NotFoundError("No such project found....")
    return project
def _get_task(db: Session, task_id: int) -> Task:
    task = db.get(Task, task_id)
    if task is None:
        raise NotFoundError("No such task found....")
    return task
def _ensure_assigned_to_is_member(project: Project, assigned_to_id: int | None) -> None:
    if assigned_to_id is None:
        return
    if not any(m.user_id == assigned_to_id for m in project.members):
        raise AppError("Assignee must be a member of the project!")

def create_task(db: Session, user: User, project_id: int, data: CreateTask) -> Task:
    project = _get_project(db, project_id)
    authorize(user, Action.CREATE_TASK, project)
    _ensure_assigned_to_is_member(project, data.assigned_to_id)

    task = Task(project_id=project.id, title=data.title, description=data.description, priority=data.priority, assigned_to_id=data.assigned_to_id, due_date=data.due_date, created_by_id=user.id)
    db.add(task)
    db.commit()
    db.refresh(task)

    return task
def list_tasks(db: Session, user: User, project_id: int, page: int, page_size: int, search: str | None=None, status: TaskStatus | None=None, priority: TaskPriority | None=None, assigned_to_id: int | None=None) -> dict:
    project = _get_project(db, project_id)
    authorize(user, Action.VIEW_PROJECT, project)
    statement = select(Task).where(Task.project_id == project_id)

    if search:
        pattern = f"%{search}%"
        statement = statement.where(or_(Task.title.ilike(pattern), Task.description.ilike(pattern)))
    if status:
        statement = statement.where(Task.status == status)
    if priority:
        statement = statement.where(Task.priority == priority)
    if assigned_to_id is not None:
        statement = statement.where(Task.assigned_to_id == assigned_to_id)

    total = db.scalar(select(func.count()).select_from(statement.subquery())) or 0
    items = db.scalars(statement.options(joinedload(Task.assigned_to)).order_by(Task.created_at.desc(), Task.id.desc()).offset((page - 1) * page_size).limit(page_size)).all()

    return {"items": items, "total": total, "page": page, "page_size": page_size, "total_pages": math.ceil(total / page_size) if total else 0}
def get_task(db: Session, user: User, task_id: int) -> Task:
    task = _get_task(db, task_id)
    authorize(user, Action.VIEW_TASK, task)
    return task
def update_task(db: Session, user: User, task_id: int, data: UpdateTask) -> Task:
    task = _get_task(db, task_id)
    authorize(user, Action.UPDATE_TASK, task)

    changes = data.model_dump(exclude_unset=True)
    for i in NON_NULLABLE_FIELDS:
        if i in changes and changes[i] is None:
            raise AppError(f"Field '{i}' cannot be Null!")
    if "assigned_to_id" in changes:
        _ensure_assigned_to_is_member(task.project, changes["assigned_to_id"])

    new_status = changes.get("status", task.status)
    if new_status == TaskStatus.COMPLETED and COMPLETION_FIELDS & changes.keys():
        authorize(user, Action.COMPLETE_TASK, task, {"changes": changes})

    for i, j in changes.items():
        setattr(task, i, j)
    db.commit()
    db.refresh(task)
    return task

def delete_task(db: Session, user: User, task_id: int) -> None:
    task = _get_task(db, task_id)
    authorize(user, Action.DELETE_TASK, task)
    db.delete(task)
    db.commit()