from datetime import date
from types import SimpleNamespace
import pytest

from app.auth import Action, authorize, is_allowed
from app.core.exceptions import ForbiddenError
from app.models import TaskStatus

OWNER, MEMBER, OUTSIDER = SimpleNamespace(id=1), SimpleNamespace(id=2), SimpleNamespace(id=3)
# 1 => Owner | 2 => Member | 3 => Outsider


def make_project(owner_id=1, member_ids=(1, 2)):
    return SimpleNamespace(
        owner_id=owner_id,
        members=[SimpleNamespace(user_id=u) for u in member_ids],
    )


def make_task(project=None, **overrides):
    defaults = dict(
        project=project or make_project(),
        status=TaskStatus.TODO,
        created_by_id=2,
        assigned_to_id=2,
        title="Writing Documents",
        description="Explain PBAC",
        due_date=date(2026, 12, 12),
    )
    defaults.update(overrides)
    return SimpleNamespace(**defaults)


def test_member_create_task():
    project = make_project()
    assert is_allowed(MEMBER, Action.CREATE_TASK, project)
    assert not is_allowed(OUTSIDER, Action.CREATE_TASK, project)


def test_creator_or_assignee_task_update():
    task = make_task(created_by_id=2, assigned_to_id=3)
    assert is_allowed(MEMBER, Action.UPDATE_TASK, task)       # creator
    assert is_allowed(OUTSIDER, Action.UPDATE_TASK, task)     # assignee
    assert not is_allowed(OWNER, Action.UPDATE_TASK, task)    # neither


def test_task_completion_requires_assignee():
    assert not is_allowed(MEMBER, Action.COMPLETE_TASK, make_task(assigned_to_id=None))
    assert is_allowed(MEMBER, Action.COMPLETE_TASK, make_task(assigned_to_id=2))


def test_completion_requires_description_and_due_date():
    assert not is_allowed(MEMBER, Action.COMPLETE_TASK, make_task(description=""))
    assert not is_allowed(MEMBER, Action.COMPLETE_TASK, make_task(due_date=None))


def test_completion_checks_pending_changes():
    task = make_task(assigned_to_id=None)
    ctx = {"changes": {"assigned_to_id": 2}}
    assert is_allowed(MEMBER, Action.COMPLETE_TASK, task, ctx)

def test_only_members_view_project():
    project = make_project()
    assert is_allowed(OWNER, Action.VIEW_PROJECT, project)
    assert is_allowed(MEMBER, Action.VIEW_PROJECT, project)
    assert not is_allowed(OUTSIDER, Action.VIEW_PROJECT, project)

def test_forbidden_error():
    with pytest.raises(ForbiddenError):
        authorize(OUTSIDER, Action.VIEW_PROJECT, make_project())