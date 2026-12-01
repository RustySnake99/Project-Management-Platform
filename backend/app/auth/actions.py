from enum import Enum

class Action(str, Enum):
    CREATE_PROJECT = "project:create"
    VIEW_PROJECT = "project:view"
    UPDATE_PROJECT = "project:update"
    DELETE_PROJECT = "project:delete"
    MANAGE_PROJECT_MEMBERS = "project:manage_members"

    CREATE_TASK = "task:create"
    VIEW_TASK = "task:view"
    UPDATE_TASK = "task:update"
    DELETE_TASK = "task:delete"
    COMPLETE_TASK = "task:complete"