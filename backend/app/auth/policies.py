from app.models import Project, Task, TaskStatus, User

def is_owner(user: User, project: Project) -> bool:
    return project.owner_id == user.id
def is_member(user: User, project: Project) -> bool:
    return any(m.user_id == user.id for m in project.members)
def project_create_permission(user, resource, ctx) -> bool:
    return True
def project_view_permission(user, project: Project, ctx) -> bool:
    return is_member(user, project)
def project_update_permission(user, project: Project, ctx) -> bool:
    return is_owner(user, project)
def project_delete_permsission(user, project: Project, ctx) -> bool:
    return is_owner(user, project)
def is_member_manager(user, project: Project, ctx) -> bool:
    return is_owner(user, project)

def task_create_permission(user, project: Project, ctx) -> bool:
    return is_member(user, project)
def task_view_permission(user, task: Task, ctx) -> bool:
    return is_member(user, task.project)
def task_update_permission(user, task: Task, ctx) -> bool:
    return task.created_by_id == user.id or task.assigned_to_id == user.id
def task_delete_permission(user, task: Task, ctx) -> bool:
    return task.status == TaskStatus.TODO and is_owner(user, task.project)

COMPLETION_REQUIREMENTS = ("title", "description", "due_date")

def can_complete_task(user, task: Task, ctx) -> bool:
    ch = (ctx or {}).get("changes", {})
    def value(field):
        return ch.get(field, getattr(task, field))

    if value("assigned_to_id") is None:
        return False
    for i in COMPLETION_REQUIREMENTS:
        v = value(i)
        if v is None or (isinstance(v, str) and not v.strip()):
            return False
    return True