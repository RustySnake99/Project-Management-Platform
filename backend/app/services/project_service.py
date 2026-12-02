import math

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.auth import Action, authorize, visible_project_condition
from app.core.exceptions import ConflictError, NotFoundError, AppError
from app.models import Project, ProjectMember, ProjectStatus, User
from app.schemas.project import CreateProject, UpdateProject

def _get_project_or_404(db: Session, project_id: int) -> Project:
    project = db.get(Project, project_id)
    if project is None:
        raise NotFoundError("No such project was found....")
    return project
def create_project(db: Session, user: User, data: CreateProject) -> Project:
    authorize(user, Action.CREATE_PROJECT)
    project = Project(name=data.name, description=data.description, owner_id=user.id)
    project.members.append(ProjectMember(user_id=user.id))

    db.add(project)
    db.commit()
    db.refresh(project)
    return project

def show_projects(db: Session, user: User, page: int, page_size: int, search: str | None = None, status: ProjectStatus | None = None) -> dict:
    statement = select(Project).where(visible_project_condition(user))
    if search:
        statement = statement.where(Project.name.ilike(f"%{search}%"))
    if status:
        statement = statement.where(Project.status == status)
    n_items = db.scalar(select(func.count()).select_from(statement.subquery())) or 0
    items = db.scalars(statement.order_by(Project.created_at.desc(), Project.id.desc()).offset((page - 1) * page_size).limit(page_size)).all()

    return {
        "items": items,
        "total": n_items,
        "page": page,
        "page_size": page_size,
        "total_pages": math.ceil(n_items / page_size) if n_items else 0
    }

def get_project(db: Session, user: User, project_id: int) -> Project:
    project = _get_project_or_404(db, project_id)
    authorize(user, Action.VIEW_PROJECT, project)
    return project
def update_project(db: Session, user: User, project_id: int, data: UpdateProject) -> Project:
    project = _get_project_or_404(db, project_id)
    authorize(user, Action.UPDATE_PROJECT, project)

    for field, value in data.model_dump(exclude_unset=True).items():
        if field == "name" and value is None:
            continue
        if field == "status" and value is None:
            continue
        setattr(project, field, value)
    db.commit()
    db.refresh(project)
    return project
def delete_project(db: Session, user: User, project_id: int) -> None:
    project = _get_project_or_404(db, project_id)
    authorize(user, Action.DELETE_PROJECT, project)
    db.delete(project)
    db.commit()

def add_member(db: Session, user: User, project_id: int, email: str) -> Project:
    project = _get_project_or_404(db, project_id)
    authorize(user, Action.MANAGE_PROJECT_MEMBERS, project)

    new_member = db.scalar(select(User).where(User.email == email.lower()))
    if new_member is None:
        raise NotFoundError("No registered user found with this email address!")
    if any(m.user_id == new_member.id for m in project.members):
        raise ConflictError("This email address is already registered with an existing member of this project!")
    project.members.append(ProjectMember(user_id=new_member.id))

    db.commit()
    db.refresh(project)
    return project

def remove_member(db: Session, user: User, project_id: int, member_id: int) -> None:
    project = _get_project_or_404(db, project_id)
    authorize(user, Action.MANAGE_PROJECT_MEMBERS, project)

    if member_id == project.owner_id:
        raise AppError("Project Owner cannot be removed!")
    membership = next((m for m in project.members if m.user_id == member_id), None)
    if membership is None:
        raise NotFoundError("This user is not a member of this project!")
    project.members.remove(membership)
    db.commit()