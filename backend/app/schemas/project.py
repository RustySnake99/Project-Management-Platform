from datetime import datetime
from pydantic import BaseModel, ConfigDict, EmailStr, Field
from app.models import ProjectStatus

class CreateProject(BaseModel):
    name: str = Field(min_length=1, max_length=150)
    description: str | None = Field(default=None, max_length=2000)
class UpdateProject(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=150)
    description: str | None = Field(default=None, max_length=2000)
    status: ProjectStatus | None = None
class ProjectOutput(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    description: str | None
    status: ProjectStatus
    owner_id: int
    created_at: datetime
    updated_at: datetime
class MemberOutput(BaseModel):
    user_id: int
    name: str
    email: EmailStr
    join_date: datetime
class ProjectDetails(ProjectOutput):
    members: list[MemberOutput]
class AddMemberRequest(BaseModel):
    email: EmailStr
