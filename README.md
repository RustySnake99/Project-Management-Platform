# Project Management Platform

A lightweight, Jira/Trello-inspired project management app. Users register, create projects, invite members, and track tasks. Every action is authorised by a centralised **Policy-Based Access Control (PBAC)** layer, not by roles.

Built as a Full Stack Engineer assignment with **FastAPI**, **React**, and **SQLite**.

---

## Table of contents

1. [Features](#features)
2. [Tech stack and why](#tech-stack-and-why)
3. [Architecture](#architecture)
4. [Authorization (PBAC)](#authorization-pbac)
5. [Database design](#database-design)
6. [Getting started](#getting-started)
7. [Environment variables](#environment-variables)
8. [Docker](#docker)
9. [API documentation](#api-documentation)
10. [Testing](#testing)
11. [Assumptions](#assumptions)
12. [Trade-offs and known limitations](#trade-offs-and-known-limitations)
13. [Possible next steps](#possible-next-steps)

---

## Features

- **Authentication**: register, login, logout, JWT-protected endpoints, bcrypt password hashing, server-side token revocation on logout.
- **Projects**: create, list, view, update, delete; add and remove members by email.
- **Tasks**: create, view, update, delete; fields for title, description, assignee, priority, status, due date and timestamps.
- **Search, filter and pagination**: tasks by text, status and priority; projects by name and status.
- **Dashboard**: total and active projects, total, completed and pending tasks.
- **Frontend**: login, registration, dashboard, project list, project details, task details, with form validation, loading indicators, empty states, error states and clear user feedback.
- **PBAC**: all access rules live in one dedicated module and are covered by unit tests.

---

## Tech stack and why

| Layer | Choice | Reason |
|---|---|---|
| API | FastAPI | Typed request and response models, automatic OpenAPI docs, dependency injection |
| ORM and migrations | SQLAlchemy 2.x and Alembic | Explicit schema, versioned migration files |
| Database | SQLite | Zero setup for reviewers; the assignment allows it for development (see [trade-offs](#trade-offs-and-known-limitations)) |
| Auth | PyJWT and bcrypt | Stateless access tokens, slow salted password hashes |
| Config | pydantic-settings | Environment-based configuration with validation |
| Client | React (Vite), React Router, Axios | Fast dev server, simple routing, one place for token handling |
| Tests | pytest and FastAPI TestClient | Unit tests for policies, API tests against an in-memory database |

---

## Architecture

```
backend/
├── app/
│   ├── api/          # HTTP layer: routers and dependencies. No business rules.
│   ├── auth/         # PBAC: actions, policies, engine, list filters
│   ├── core/         # config, security (JWT, hashing), exception handling
│   ├── db/           # engine, session, declarative base
│   ├── models/       # SQLAlchemy models
│   ├── schemas/      # Pydantic request and response models
│   ├── services/     # business logic (auth, projects, tasks, dashboard)
│   └── main.py
├── alembic/          # migration files
└── tests/            # policy unit tests and API tests

frontend/
└── src/
    ├── api/          # Axios client, token handling, error mapping
    ├── context/      # AuthContext (session restore, login, logout)
    ├── components/   # Layout, ProtectedRoute, forms, modal, pagination
    └── pages/        # Login, Register, Dashboard, Projects, ProjectDetail, TaskDetail
```

**Request flow:** router → dependency (`get_current_user`) → service → `authorize(user, action, resource)` → database.

- **Routers** only translate HTTP to function calls.
- **Services** hold business logic and call the authorization layer. They never contain ad-hoc `if user.id == project.owner_id` checks.
- **Errors** are raised as typed exceptions (`NotFoundError`, `ForbiddenError`, ...) and converted to one response shape by central handlers:
  ```json
  { "error": { "code": "forbidden", "message": "Only the project owner can update the project" } }
  ```
- **Lists** share one envelope: `{ "items": [...], "total": 0, "page": 1, "page_size": 10, "total_pages": 0 }`.

---

## Authorization (PBAC)

Role-based access control is deliberately **not** used. Authorization is a single call:

```python
authorize(user, Action.UPDATE_TASK, task, context=None)   # raises ForbiddenError (403) on denial
```

Each action maps to a small policy function through one registry, `POLICY_REGISTRY` in `app/auth/engine.py`. A policy receives the user, the resource and an optional context, and returns a boolean. The decision depends on **attributes** of the user and the resource, such as ownership, membership, task status and assignee.

| Policy | Rule |
|---|---|
| Project visibility | A user can only view projects they are a member of |
| Project update / delete | Only the project owner |
| Task creation | Only project members |
| Task update | The task's creator, **or** the task's assignee |
| Task delete | The requester is the project owner **and** the task status is Todo |
| Task completion | The task has an assignee and its required information (title, description, due date) is complete |

Design notes:

- **Completion is judged on the task as it would look after the update.** The policy receives the pending changes through `context`, so setting an assignee, description and due date in the same request that marks the task Completed is allowed, while removing the assignee from a completed task is not.
- **List endpoints use the same rule.** `visible_projects_clause(user)` is the SQL form of the visibility policy, so the project list and the dashboard statistics can never include projects the user can't open.
- **Data validity is not authorization.** "An assignee must be a member of the project" is validated in the task service, not in the policies.

---

## Database design

```
users (id, email UNIQUE, name, password_hash, created_at)
projects (id, name, description, status, owner_id → users, created_at, updated_at)
project_members (project_id → projects, user_id → users, joined_at)   PK (project_id, user_id)
tasks (id, project_id → projects, title, description, status, priority,
       assigned_to_id → users, created_by_id → users, due_date, created_at, updated_at)
revoked_tokens (jti PK, expires_at)
```

- The project owner also has a row in `project_members`, so "is a member" is one uniform check.
- Deleting a project cascades to its members and tasks. Deleting a user sets `assigned_to_id` to NULL.
- Composite indexes on `tasks(project_id, status)` and `tasks(project_id, priority)` support the filter queries; the `project_members` primary key serves the membership lookups.
- SQLite foreign keys are switched on explicitly (`PRAGMA foreign_keys=ON`); without it SQLite ignores constraints and cascades.
- All timestamps are stored in UTC. The frontend converts to IST for display.

---

## Getting started

### Prerequisites

- Python 3.11 or newer
- Node.js 20 or newer
- Git

### 1. Backend

```bash
cd backend
python -m venv .venv
# Windows PowerShell:  .venv\Scripts\Activate.ps1
# macOS / Linux:       source .venv/bin/activate
pip install -r requirements.txt

cp .env.example .env            # Windows: copy .env.example .env
python -c "import secrets; print(secrets.token_hex(32))"   # paste the output as SECRET_KEY in .env

alembic upgrade head            # creates the SQLite database from the migration files
python -m uvicorn app.main:app --reload
```

The API runs at `http://localhost:8000`. Interactive docs are at `http://localhost:8000/docs`.

### 2. Frontend

```bash
cd frontend
npm install
cp .env.example .env            # Windows: copy .env.example .env
npm run dev
```

The app runs at `http://localhost:5173`. Register an account to get started. To try the permission rules, register a second user in a private window and add them to a project by email.

---

## Environment variables

**Backend** (`backend/.env`, template in `backend/.env.example`)

| Variable | Default | Description |
|---|---|---|
| `SECRET_KEY` | none, required | Key used to sign JWTs. Generate a random 64-character hex string |
| `DATABASE_URL` | `sqlite:///./app.db` | SQLAlchemy connection URL |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | `60` | Access token lifetime |
| `CORS_ORIGINS` | `http://localhost:5173` | Comma-separated list of allowed browser origins |
| `ALGORITHM` | `HS256` | JWT signing algorithm |

**Frontend** (`frontend/.env`, template in `frontend/.env.example`)

| Variable | Default | Description |
|---|---|---|
| `VITE_API_URL` | `http://localhost:8000/api/v1` | Base URL of the API |

Real `.env` files are git-ignored; only the `.env.example` templates are committed.

---

## Docker

> **Status: not verified.** The assignment asks for Docker support. I could not get Docker Desktop running on my development machine (WSL could not be installed), so the container setup was **not built or run** by me. The application itself is fully developed and tested using the local setup above.
>
> If Dockerfiles and a `docker-compose.yml` are present in this repository, they are untested. The intended design is: the backend image runs `alembic upgrade head` and then Uvicorn, SQLite lives on a named volume, and the frontend is built with Vite and served by nginx. The command `docker compose up --build` would then start both services.

---

## API documentation

Swagger UI at `/docs` and OpenAPI JSON at `/openapi.json` are generated from the code. All routes are under `/api/v1`. Use **Authorize** in Swagger with the token returned by `/auth/login`.

| Method | Path | Description |
|---|---|---|
| POST | `/auth/register` | Create an account (201) |
| POST | `/auth/login` | Returns `{ access_token, token_type }` |
| POST | `/auth/logout` | Revokes the current token (204) |
| GET | `/auth/self` | Current user |
| POST | `/projects` | Create a project; the creator becomes owner and member |
| GET | `/projects` | List visible projects. Query: `page`, `page_size`, `search`, `status` |
| GET | `/projects/{id}` | Project with members |
| PUT | `/projects/{id}` | Update (owner only) |
| DELETE | `/projects/{id}` | Delete (owner only) |
| POST | `/projects/{id}/members` | Add a member by email (owner only) |
| DELETE | `/projects/{id}/members/{user_id}` | Remove a member (owner only; the owner can't be removed) |
| POST | `/projects/{id}/tasks` | Create a task (members) |
| GET | `/projects/{id}/tasks` | List tasks. Query: `page`, `page_size`, `search`, `status`, `priority`, `assigned_to_id` |
| GET | `/tasks/{id}` | Task details |
| PUT | `/tasks/{id}` | Partial update (creator or assignee) |
| DELETE | `/tasks/{id}` | Delete (owner, only while Todo) |
| GET | `/dashboard/stats` | Counts for the current user's visible projects |
| GET | `/health` | Liveness check (outside `/api/v1`) |

**Status codes used:** 200, 201, 204, 400 (business rule), 401 (missing, invalid, expired or revoked token), 403 (policy denial), 404, 409 (duplicate), 422 (validation), 500 (unexpected, logged server-side).

---

## Testing

```bash
cd backend
python -m pytest -v
```

- **Policy unit tests** exercise every PBAC rule with plain objects, with no database.
- **API tests** call the real endpoints through FastAPI's `TestClient` against a fresh in-memory SQLite database per test, so they never touch `app.db`. They cover authentication, project visibility and member management, task rules, search, filters, pagination and the dashboard.

---

## Assumptions

The brief leaves some rules open. These are the choices made:

- Adding and removing project members is **owner-only**.
- Any project member can view the project and its tasks.
- The project owner has **no automatic right** to update tasks; only the creator or the assignee can, as the brief states.
- "Required task information" for completion means title, description and due date, plus an assignee.
- New tasks always start as **Todo**; they can only reach Completed through an update that passes the completion policy.
- An assignee must be a member of the task's project.
- Removing a member does not unassign their existing tasks.
- A request for a project the user cannot see returns **403**. A project that doesn't exist returns **404**.
- Registered emails are stored in lowercase; login is case-insensitive.

---

## Trade-offs and known limitations

- **403 vs 404 for hidden projects.** 403 gives clearer errors but confirms that a project ID exists. Returning 404 for both would leak less.
- **SQLite.** Zero setup, but it allows a single writer at a time. For production I would switch to PostgreSQL by changing `DATABASE_URL`; the code uses no SQLite-specific features apart from the foreign-key pragma.
- **JWT logout needs state.** A stateless token can't be cancelled, so logout stores the token ID in `revoked_tokens` and every request checks it. Expired rows are not purged yet.
- **Token in `localStorage`.** Simple and survives refresh, but readable by injected scripts (XSS). An httpOnly cookie plus CSRF protection would be stronger.
- **Short-lived access token only.** There are no refresh tokens, so users log in again after the token expires.
- **Frontend checks are cosmetic.** Hiding buttons is for usability; the backend enforces every rule.
- **Secrets management.** A `.env` file is fine for local development; production should use a secrets manager.
- **No rate limiting** on login or registration.
- **Docker is untested** (see [Docker](#docker)).

---

## Possible next steps

- Verify and publish the Docker setup; add a GitHub Actions pipeline (install, test, build, lint).
- Load policies from YAML or JSON (the registry structure already separates rule from action).
- Refresh tokens, audit logging and an activity timeline.
- Purge expired rows from `revoked_tokens`.
- Move to PostgreSQL and add rate limiting.
