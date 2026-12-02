from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_user
from app.db.session import get_database
from app.models import TaskPriority, TaskStatus, User
from app.schemas.common import Page
from app.schemas.task import CreateTask, TaskOutput, UpdateTask
from app.services import task_service

router = APIRouter(tags=["tasks"])

@router.post("/projects/{project_id}/tasks", response_model=TaskOutput, status_code=status.HTTP_201_CREATED)
def create_task(project_id: int, data: CreateTask, db: Session = Depends(get_database), user: User = Depends(get_current_user)):
    return task_service.create_task(db, user, project_id, data)
@router.get("/projects/{project_id}/tasks", response_model=Page[TaskOutput])
def list_tasks(project_id: int, page: int = Query(1, ge=1), page_size: int=Query(10, ge=1, le=100), search: str | None = Query(None, max_length=100), status_filter: TaskStatus | None = Query(None, alias="status"), priority: TaskPriority | None = None, assigned_to_id: int | None = None, db: Session = Depends(get_database), user: User = Depends(get_current_user)):
    return task_service.list_tasks(db, user, project_id, page, page_size, search, status_filter, priority, assigned_to_id)
@router.get("/tasks/{task_id}", response_model=TaskOutput)
def get_task(task_id: int, db: Session = Depends(get_database), user: User = Depends(get_current_user)):
    return task_service.get_task(db, user, task_id)
@router.put("/tasks/{task_id}", response_model=TaskOutput)
def update_task(task_id: int, data: UpdateTask, db: Session = Depends(get_database), user: User = Depends(get_current_user)):
    return task_service.update_task(db, user, task_id, data)
@router.delete("/tasks/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_task(task_id: int, db: Session = Depends(get_database), user: User = Depends(get_current_user)):
    task_service.delete_task(db, user, task_id)