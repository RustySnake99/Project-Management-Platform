from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_user
from app.db.session import get_database
from app.models import Project, ProjectStatus, User
from app.schemas.common import Page
from app.schemas.project import AddMemberRequest, MemberOutput, CreateProject, ProjectDetails, ProjectOutput, UpdateProject
from app.services import project_service

router = APIRouter(prefix="/projects", tags=["projects"])

def _to_detail(project: Project) -> ProjectDetails:
    return ProjectDetails(**ProjectOutput.model_validate(project).model_dump(), members=[MemberOutput(user_id=m.user_id, name=m.user.name, email=m.user.email, join_date=m.joined_at) for m in project.members])

@router.post("", response_model=ProjectOutput, status_code=status.HTTP_201_CREATED)
def create_project(data: CreateProject, db: Session=Depends(get_database), user: User=Depends(get_current_user)):
    return project_service.create_project(db, user, data)
@router.get("", response_model=Page[ProjectOutput])
def list_projects(page: int=Query(1, ge=1), page_size: int=Query(10, ge=1, le=100), search: str | None = Query(None, max_length=100), status_filter: ProjectStatus | None = Query(None, alias="status"), db: Session = Depends(get_database), user: User = Depends(get_current_user)):
    return project_service.show_projects(db, user, page, page_size, search, status_filter)
@router.get("/{project_id}", response_model=ProjectDetails)
def get_project(project_id: int, db: Session = Depends(get_database), user: User = Depends(get_current_user)):
    return _to_detail(project_service.get_project(db, user, project_id))
@router.put("/{project_id}", response_model=ProjectOutput)
def update_project(project_id: int, data: UpdateProject, db: Session = Depends(get_database), user: User = Depends(get_current_user)):
    return project_service.update_project(db, user, project_id, data)
@router.delete("/{project_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_project(project_id: int, db: Session = Depends(get_database), user: User = Depends(get_current_user)):
    project_service.delete_project(db, user, project_id)

@router.post("/{project_id}/members", response_model=ProjectDetails, status_code=status.HTTP_201_CREATED)
def add_member(project_id: int, data: AddMemberRequest, db: Session = Depends(get_database), user: User = Depends(get_current_user)):
    return _to_detail(project_service.add_member(db, user, project_id, data.email))
@router.delete("/{project_id}/members/{member_id}", status_code=status.HTTP_204_NO_CONTENT)
def remove_member(project_id: int, member_id: int, db: Session = Depends(get_database), user: User = Depends(get_current_user)):
    project_service.remove_member(db, user, project_id, member_id)