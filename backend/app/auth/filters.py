from app.models import Project, ProjectMember, User

def visible_project_condition(user: User):
    """SQL condition for allowing users to view projects"""
    return Project.members.any(ProjectMember.user_id == user.id)