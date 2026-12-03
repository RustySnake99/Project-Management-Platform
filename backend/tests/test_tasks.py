def task_url(task):
    return f"/api/v1/tasks/{task['id']}"

def test_task_defaults(client, create_user, create_project, create_task):
    owner = create_user("owner")
    task = create_task(owner, create_project(owner))
    assert task["status"] == "todo"
    assert task["priority"] == "medium"
    assert task["assigned_to_id"] is None
    assert task["created_by_id"] == owner["id"]

def test_only_members_create_tasks(client, create_user, create_project):
    owner, outsider = create_user("owner"), create_user("outsider")
    project = create_project(owner)
    r = client.post(f"/api/v1/projects/{project['id']}/tasks", json={"title": "x"}, headers=outsider["headers"])
    assert r.status_code == 403


def test_assigned_to_is_project_member(client, create_user, create_project):
    owner, outsider = create_user("owner"), create_user("outsider")
    project = create_project(owner)
    r = client.post(f"/api/v1/projects/{project['id']}/tasks", json={"title": "x", "assigned_to_id": outsider["id"]}, headers=owner["headers"])
    assert r.status_code == 400

def test_owner_cannot_update_member_task(client, create_user, create_project, create_task):
    owner, member = create_user("owner"), create_user("member")
    project = create_project(owner, members=[member])
    task = create_task(member, project)

    assert client.put(task_url(task), json={"title": "Owner edit"}, headers=owner["headers"]).status_code == 403
    assert client.put(task_url(task), json={"title": "Creator edit"}, headers=member["headers"]).status_code == 200


def test_assigned_to_can_update_task(client, create_user, create_project, create_task):
    owner, member = create_user("owner"), create_user("member")
    project = create_project(owner, members=[member])
    task = create_task(owner, project, assigned_to_id=member["id"])

    r = client.put(task_url(task), json={"title": "Assignee edit"}, headers=member["headers"])
    assert r.status_code == 200
    assert r.json()["title"] == "Assignee edit"


def test_priority_update_is_saved(client, create_user, create_project, create_task):
    owner = create_user("owner")
    task = create_task(owner, create_project(owner))
    r = client.put(task_url(task), json={"priority": "high"}, headers=owner["headers"])
    print(r.json())
    saved = client.get(task_url(task), headers=owner["headers"]).json()
    assert saved["priority"] == "high"


def test_external_cannot_view_task(client, create_user, create_project, create_task):
    owner, outsider = create_user("owner"), create_user("outsider")
    task = create_task(owner, create_project(owner))
    assert client.get(task_url(task), headers=outsider["headers"]).status_code == 403

def test_assigned_to_required_for_completion(client, create_user, create_project, create_task):
    owner = create_user("owner")
    task = create_task(owner, create_project(owner), description="d", due_date="2026-12-31")
    r = client.put(task_url(task), json={"status": "completed"}, headers=owner["headers"])
    assert r.status_code == 403


def test_description_required_for_completion(client, create_user, create_project, create_task):
    owner = create_user("owner")
    task = create_task(owner, create_project(owner), assigned_to_id=owner["id"], due_date="2026-12-31")
    r = client.put(task_url(task), json={"status": "completed"}, headers=owner["headers"])
    assert r.status_code == 403


def test_allow_complete_requirements_arrive_in_the_same_update(client, create_user, create_project, create_task):
    owner, member = create_user("owner"), create_user("member")
    project = create_project(owner, members=[member])
    task = create_task(owner, project)

    r = client.put(task_url(task), json={"status": "completed", "assigned_to_id": member["id"], "description": "Done", "due_date": "2026-12-31"}, headers=owner["headers"])
    assert r.status_code == 200
    assert r.json()["status"] == "completed"


def test_cannot_unassign_completed_task(client, create_user, create_project, create_task):
    owner = create_user("owner")
    task = create_task(owner, create_project(owner), assigned_to_id=owner["id"], description="d", due_date="2026-12-31")
    assert client.put(task_url(task), json={"status": "completed"}, headers=owner["headers"]).status_code == 200
    r = client.put(task_url(task), json={"assigned_to_id": None}, headers=owner["headers"])
    assert r.status_code == 403

def test_only_owner_can_delete_todo_tasks(client, create_user, create_project, create_task):
    owner, member = create_user("owner"), create_user("member")
    project = create_project(owner, members=[member])

    todo_task = create_task(member, project)
    assert client.delete(task_url(todo_task), headers=member["headers"]).status_code == 403
    assert client.delete(task_url(todo_task), headers=owner["headers"]).status_code == 204

    busy_task = create_task(owner, project)
    client.put(task_url(busy_task), json={"status": "in_progress"}, headers=owner["headers"])
    assert client.delete(task_url(busy_task), headers=owner["headers"]).status_code == 403

def test_task_filters_search_and_pagination(client, create_user, create_project, create_task):
    owner = create_user("owner")
    project = create_project(owner)
    create_task(owner, project, title="Fix login bug", priority="high")
    create_task(owner, project, title="Write docs", priority="low")
    deploy = create_task(owner, project, title="Deploy", priority="high")
    client.put(task_url(deploy), json={"status": "in_progress"}, headers=owner["headers"])

    base = f"/api/v1/projects/{project['id']}/tasks"
    h = owner["headers"]

    assert client.get(f"{base}?priority=high", headers=h).json()["total"] == 2
    assert client.get(f"{base}?status=in_progress", headers=h).json()["total"] == 1
    assert client.get(f"{base}?search=docs", headers=h).json()["total"] == 1

    page2 = client.get(f"{base}?page=2&page_size=2", headers=h).json()
    assert len(page2["items"]) == 1
    assert page2["total"] == 3
    assert page2["total_pages"] == 2


def test_external_cannot_list_tasks(client, create_user, create_project):
    owner, outsider = create_user("owner"), create_user("outsider")
    project = create_project(owner)
    r = client.get(f"/api/v1/projects/{project['id']}/tasks", headers=outsider["headers"])
    assert r.status_code == 403

def test_dashboard_stats(client, create_user, create_project, create_task):
    owner, outsider = create_user("owner"), create_user("outsider")
    project = create_project(owner)
    create_task(owner, project)
    create_task(owner, project)
    done = create_task(owner, project, assigned_to_id=owner["id"], description="d", due_date="2026-12-31")
    client.put(task_url(done), json={"status": "completed"}, headers=owner["headers"])

    stats = client.get("/api/v1/dashboard/stats", headers=owner["headers"]).json()
    assert stats == {"total_projects": 1, "active_projects": 1, "total_tasks": 3, "completed_tasks": 1, "pending_tasks": 2}

    empty = client.get("/api/v1/dashboard/stats", headers=outsider["headers"]).json()
    assert empty["total_projects"] == 0
    assert empty["total_tasks"] == 0