from dataclasses import dataclass
from typing import Any, Callable

from app.auth import policies
from app.auth.actions import Action
from app.core.exceptions import ForbiddenError

@dataclass(frozen=True)
class Policy:
    check: Callable[[Any, Any, dict | None], bool]
    denial_message: str

POLICY_REGISTRY: dict[Action, Policy] = {
    Action.CREATE_PROJECT: Policy(policies.project_create_permission, "Member not allowed to create projects!"),
    Action.VIEW_PROJECT: Policy(policies.project_view_permission, "Member not allowed to view projects!"),
    Action.UPDATE_PROJECT: Policy(policies.project_update_permission, "Member not allowed to update projects!"),
    Action.DELETE_PROJECT: Policy(policies.project_delete_permsission, "Member not allowed to delete projects!"),
    Action.MANAGE_PROJECT_MEMBERS: Policy(policies.is_member_manager, "Member not allowed to manage other members!"),

    Action.CREATE_TASK: Policy(policies.task_create_permission, "Only project members are allowed to create tasks!"),
    Action.VIEW_TASK: Policy(policies.task_view_permission, "Sorry, you are not a member of this project!"),
    Action.UPDATE_TASK: Policy(policies.task_update_permission, "Only task-creator and assignee allowed to update tasks!"),
    Action.DELETE_TASK: Policy(policies.task_delete_permission, "Only project owner allowed to delete tasks, while status is Todo!"),
    Action.COMPLETE_TASK: Policy(policies.can_complete_task, "Task can be marked as complete only if it has an assignee, description and a due-date!"),
}

def is_allowed(user, action: Action, resource=None, context: dict | None = None) -> bool:
    return POLICY_REGISTRY[action].check(user, resource, context)
def authorize(user, action: Action, resource=None, context: dict | None = None) -> None:
    """Raises 'ForbiddenError [403]' when the policy denies the action"""
    policy = POLICY_REGISTRY[action]
    if not policy.check(user, resource, context):
        raise ForbiddenError(policy.denial_message)