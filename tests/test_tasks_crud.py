"""CRUD integration tests for tasks (Phase 3)."""

import uuid

import pytest
from fastapi.testclient import TestClient

from app.main import app


@pytest.fixture()
def client():
    """TestClient for FastAPI app."""
    return TestClient(app)


@pytest.fixture()
def auth_headers(client):
    """Register + login + return Bearer headers (unique user per test)."""
    uname = f"owner_{uuid.uuid4().hex[:8]}"
    r = client.post(
        "/auth/register",
        json={"username": uname, "email": f"{uname}@example.com", "password": "password123"},
    )
    assert r.status_code == 201
    token = r.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture()
def other_user_headers(client):
    """Headers for a different user (should fail ownership)."""
    uname = f"other_{uuid.uuid4().hex[:8]}"
    r = client.post(
        "/auth/register",
        json={"username": uname, "email": f"{uname}@example.com", "password": "password123"},
    )
    assert r.status_code == 201
    token = r.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def test_create_task(auth_headers, client):
    """POST /tasks creates a task for the authenticated user."""
    r = client.post(
        "/tasks",
        json={"title": "My first task", "description": "A test task"},
        headers=auth_headers,
    )
    assert r.status_code == 201
    data = r.json()
    assert data["title"] == "My first task"
    assert data["description"] == "A test task"
    assert data["status"] == "pending"
    assert data["priority"] == "medium"
    assert data["user_id"] is not None  # owned by authenticated user


def test_create_task_no_title(auth_headers, client):
    """POST /tasks with empty title returns 400/422."""
    r = client.post(
        "/tasks",
        json={"title": "", "description": "No title"},
        headers=auth_headers,
    )
    assert r.status_code in (400, 422)


def test_list_tasks_empty(auth_headers, client):
    """GET /tasks returns empty list when no tasks exist."""
    r = client.get("/tasks", headers=auth_headers)
    assert r.status_code == 200
    data = r.json()
    assert data["items"] == []
    assert data["total"] == 0
    assert data["page"] == 1
    assert data["limit"] == 10


def test_list_tasks_with_tasks(auth_headers, client):
    """GET /tasks returns tasks owned by the authenticated user."""
    client.post("/tasks", json={"title": "Task A", "description": "Alpha"}, headers=auth_headers)
    client.post("/tasks", json={"title": "Task B", "description": "Bravo"}, headers=auth_headers)

    r = client.get("/tasks", headers=auth_headers)
    assert r.status_code == 200
    data = r.json()
    assert data["total"] == 2
    assert len(data["items"]) == 2
    titles = {t["title"] for t in data["items"]}
    assert "Task A" in titles
    assert "Task B" in titles


def test_get_task(auth_headers, client):
    """GET /tasks/{id} returns a task owned by the authenticated user."""
    r = client.post("/tasks", json={"title": "Solo Task"}, headers=auth_headers)
    task_id = r.json()["id"]

    r = client.get(f"/tasks/{task_id}", headers=auth_headers)
    assert r.status_code == 200
    assert r.json()["title"] == "Solo Task"


def test_get_task_forbidden(auth_headers, client, other_user_headers):
    """GET /tasks/{id} returns 404 when accessed by another user."""
    r = client.post("/tasks", json={"title": "Owner Task"}, headers=auth_headers)
    task_id = r.json()["id"]

    # Try to fetch the task with the other user's token → 404 (ownership)
    r = client.get(f"/tasks/{task_id}", headers=other_user_headers)
    assert r.status_code == 404


def test_update_task(auth_headers, client):
    """PUT /tasks/{id} updates fields of a task owned by the authenticated user."""
    r = client.post(
        "/tasks",
        json={"title": "Old Title", "description": "Old desc"},
        headers=auth_headers,
    )
    task_id = r.json()["id"]

    r = client.put(
        f"/tasks/{task_id}",
        json={"title": "New Title", "description": "New desc"},
        headers=auth_headers,
    )
    assert r.status_code == 200
    assert r.json()["title"] == "New Title"
    assert r.json()["description"] == "New desc"


def test_delete_task(auth_headers, client):
    """DELETE /tasks/{id} deletes a task owned by the authenticated user."""
    r = client.post("/tasks", json={"title": "To Be Deleted"}, headers=auth_headers)
    task_id = r.json()["id"]

    r = client.delete(f"/tasks/{task_id}", headers=auth_headers)
    assert r.status_code == 204

    # Verify it's gone
    r = client.get(f"/tasks/{task_id}", headers=auth_headers)
    assert r.status_code == 404


def test_list_tasks_other_user_forbidden(auth_headers, client, other_user_headers):
    """User only sees their own tasks, not other users'."""
    client.post("/tasks", json={"title": "Other's Task"}, headers=other_user_headers)

    r = client.get("/tasks", headers=auth_headers)
    assert r.status_code == 200
    data = r.json()
    titles = {t["title"] for t in data["items"]}
    assert "Other's Task" not in titles