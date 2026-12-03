def register(client, email="rudraksh@example.com", password="password123"):
    return client.post("api/v1/auth/register", json={"email": email, "name": "TestUser001", "password": password})

def test_register_hides_password(client):
    r = register(client)
    assert r.status_code == 201
    assert "password" not in r.json()
    assert "password_hash" not in r.json()
def test_reject_duplicate_email(client):
    register(client)
    assert register(client).status_code == 409
def test_reject_short_password(client):
    assert register(client, password="123").status_code == 422
def test_reject_wrong_password_or_email(client):
    register(client)
    wrong_password = client.post("/api/v1/auth/login", json={"email": "rudraksh@example.com", "password": "passwodr123"})
    wrong_email = client.post("/api/v1/auth/login", json={"email": "unknown@gmail123.com", "password": "password123"})

    assert wrong_password.status_code == 401
    assert wrong_email.status_code == 401
    assert wrong_password.json() == wrong_email.json()
def test_self_requires_token(client):
    r = client.get("api/v1/auth/self")
    assert r.status_code == 401
    assert r.json()["error"]["code"] == "unauthorized"
def test_self_returns_current_user(client, create_user):
    user = create_user("TestUser001")
    r = client.get("/api/v1/auth/self", headers=user["headers"])
    assert r.status_code == 200
    assert r.json()["email"] == "testuser001@gmail.com"
def test_reject_garbage_token(client):
    r = client.get("/api/v1/auth/self", headers={"Authorization": "Bearer XXX"})
    assert r.status_code == 401
def test_logout_revokes_token(client, create_user):
    user = create_user("TestUser001")
    assert client.post("api/v1/auth/logout", headers=user["headers"]).status_code == 204
    assert client.get("/api/v1/auth/self", headers=user["headers"]).status_code == 401