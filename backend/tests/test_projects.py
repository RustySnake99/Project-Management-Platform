def test_owner_is_member(client, create_user, create_project):
    owner = create_user("owner")
    project = create_project(owner)
    r = client.get(f"/api/v1/projects/{project['id']}", headers=owner["headers"])
    assert r.status_code == 200
    assert [m["user_id"] for m in r.json()["members"]] == [owner["id"]]


def test_external_cannot_see_projects(client, create_user, create_project):
    owner, outsider = create_user("owner"), create_user("outsider")
    project = create_project(owner)

    listing = client.get("/api/v1/projects", headers=outsider["headers"])
    assert listing.status_code == 200
    assert listing.json()["items"] == []
    assert listing.json()["total"] == 0

    r = client.get(f"/api/v1/projects/{project['id']}", headers=outsider["headers"])
    assert r.status_code == 403
    assert r.json()["error"]["code"] == "forbidden"


def test_members_are_read_only_project(client, create_user, create_project):
    owner, member = create_user("owner"), create_user("member")
    project = create_project(owner, members=[member])
    url = f"/api/v1/projects/{project['id']}"

    assert client.get(url, headers=member["headers"]).status_code == 200
    assert client.put(url, json={"name": "Hacker"}, headers=member["headers"]).status_code == 403
    assert client.delete(url, headers=member["headers"]).status_code == 403


def test_owner_can_update_and_delete(client, create_user, create_project):
    owner = create_user("owner")
    project = create_project(owner)
    url = f"/api/v1/projects/{project['id']}"

    r = client.put(url, json={"name": "Renamed"}, headers=owner["headers"])
    assert r.status_code == 200
    assert r.json()["name"] == "Renamed"

    assert client.delete(url, headers=owner["headers"]).status_code == 204
    assert client.get(url, headers=owner["headers"]).status_code == 404


def test_unknown_project_returns_404(client, create_user):
    owner = create_user("owner")
    assert client.get("/api/v1/projects/9999", headers=owner["headers"]).status_code == 404


def test_add_member_errors(client, create_user, create_project):
    owner, member = create_user("owner"), create_user("member")
    project = create_project(owner, members=[member])
    url = f"/api/v1/projects/{project['id']}/members"

    dup = client.post(url, json={"email": member["email"]}, headers=owner["headers"])
    assert dup.status_code == 409

    unknown = client.post(url, json={"email": "nobody@example.com"}, headers=owner["headers"])
    assert unknown.status_code == 404


def test_only_owner_can_manage_members(client, create_user, create_project):
    owner, member, other = create_user("owner"), create_user("member"), create_user("other")
    project = create_project(owner, members=[member])
    r = client.post(f"/api/v1/projects/{project['id']}/members", json={"email": other["email"]}, headers=member["headers"])
    assert r.status_code == 403


def test_owner_is_permanent_and_removed_member_loses_access(client, create_user, create_project):
    owner, member = create_user("owner"), create_user("member")
    project = create_project(owner, members=[member])
    base = f"/api/v1/projects/{project['id']}"

    assert client.delete(f"{base}/members/{owner['id']}", headers=owner["headers"]).status_code == 400
    assert client.delete(f"{base}/members/{member['id']}", headers=owner["headers"]).status_code == 204
    assert client.get(base, headers=member["headers"]).status_code == 403


def test_project_list_pagination_and_search(client, create_user, create_project):
    owner = create_user("owner")
    for name in ("Alpha", "Beta", "Gamma"):
        create_project(owner, name=name)

    page1 = client.get("/api/v1/projects?page=1&page_size=2", headers=owner["headers"]).json()
    assert len(page1["items"]) == 2
    assert page1["total"] == 3
    assert page1["total_pages"] == 2

    page2 = client.get("/api/v1/projects?page=2&page_size=2", headers=owner["headers"]).json()
    assert len(page2["items"]) == 1

    found = client.get("/api/v1/projects?search=alp", headers=owner["headers"]).json()
    assert [p["name"] for p in found["items"]] == ["Alpha"]


def test_project_status_filter(client, create_user, create_project):
    owner = create_user("owner")
    active = create_project(owner, name="Live")
    archived = create_project(owner, name="Old")
    client.put(f"/api/v1/projects/{archived['id']}", json={"status": "archived"}, headers=owner["headers"])

    r = client.get("/api/v1/projects?status=archived", headers=owner["headers"]).json()
    assert [p["id"] for p in r["items"]] == [archived["id"]]
    assert active["id"] not in [p["id"] for p in r["items"]]

def test_project_detail_includes_id_and_owner(client, create_user, create_project):
    owner = create_user("owner")
    project = create_project(owner)
    r = client.get(f"/api/v1/projects/{project['id']}", headers=owner["headers"])
    body = r.json()
    assert body["id"] == project["id"]
    assert body["owner_id"] == owner["id"]
    assert body["status"] == "active"
    assert len(body["members"]) == 1