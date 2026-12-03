from os import environ
import pytest

from fastapi.testclient import TestClient
from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

import app.models
from app.db.session import Base, get_database
from app.main import app

@pytest.fixture()
def client():
    """A `TestClient` to an in-memory database for each test"""
    engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)

    @event.listens_for(engine, "connect")
    def enable_foreign_keys(connection, _):
        cursor = connection.cursor()
        try:
            cursor.execute("PRAGMA foreign_keys=ON")
        finally:
            cursor.close()
    Base.metadata.create_all(engine)

    testing_session = sessionmaker(bind=engine, autoflush=False, autocommit=False)
    def override_get_databse():
        db = testing_session()
        try:
            yield db
        finally:
            db.close()
    app.dependency_overrides[get_database] = override_get_databse
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()
    Base.metadata.drop_all(engine)
    engine.dispose()

@pytest.fixture()
def create_user(client):
    """`create_user('Rudy') -> {'id', 'email', 'headers'}`: for a registered, logged-in user."""
    def _create(name: str) -> dict:
        email = f"{name}@gmail.com"
        r = client.post("/api/v1/auth/register", json={"email": email, "name": name, "password": "test_pass1234"})
        assert r.status_code == 201, r.text

        user_id = r.json()["id"]
        r = client.post("/api/v1/auth/login", json={"email": email, "password": "test_pass1234"})
        assert r.status_code == 200, r.text
        token = r.json()["access_token"]

        return {"id": user_id, "email": email, "headers": {"Authorization": f"Bearer {token}"}}
    return _create

@pytest.fixture()
def create_project(client):
    """`create_project(owner, name="Project", members=[user, ...])`: returns project JSON"""
    def _create(owner: dict, name: str = "Project", members=()) -> dict:
        r = client.post("api/v1/projects", json={"name": name}, headers=owner["headers"])
        assert r.status_code == 201, r.text
        project = r.json()

        for i in members:
            r = client.post(f"api/v1/projects/{project['id']}/members", json={"email": i["email"]}, headers=owner["headers"])
            assert r.status_code == 201, r.text
        return project
    return _create

@pytest.fixture()
def create_task(client):
    """`create_task(user, project, title="Task", priority="high", ...)`: returns task JSON"""
    def _create(user: dict, project: dict, **fields) -> dict:
        body = {"title": "Task", **fields}
        r = client.post(f"api/v1/projects/{project['id']}/tasks", json=body, headers=user['headers'])
        assert r.status_code == 201, r.text
        return r.json()
    return _create