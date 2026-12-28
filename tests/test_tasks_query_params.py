"""Integration tests for task list query params: pagination, filtering, sorting."""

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


def _create(client, headers, title, status="pending", priority="medium", description=""):
    return client.post(
        "/tasks",
        json={
            "title": title,
            "description": description,
            "status": status,
            "priority": priority,
        },
        headers=headers,
    )


def test_pagination_page_and_limit(auth_headers, client):
    """page/limit slice results and total stays correct; items ordered by created_at desc."""
    # Create 5 tasks; they will be sorted by created_at desc by default.
    for i in range(5):
        _create(client, auth_headers, f"Task {i}")

    # Page 1: first 2 items (newest per created_at desc)
    r = client.get("/tasks?page=1&limit=2", headers=auth_headers)
    assert r.status_code == 200
    data = r.json()
    assert data["total"] == 5
    assert data["page"] == 1
    assert data["limit"] == 2
    assert len(data["items"]) == 2
    # Descending created_at → newest first, so items[0] should be Task 4, items[1] = Task 3
    titles = [t["title"] for t in data["items"]]
    assert titles == ["Task 4", "Task 3"]

    # Page 2: next 2 items
    r = client.get("/tasks?page=2&limit=2", headers=auth_headers)
    assert r.status_code == 200
    data = r.json()
    titles = [t["title"] for t in data["items"]]
    assert titles == ["Task 2", "Task 1"]


def test_pagination_out_of_range_returns_empty(auth_headers, client):
    """Page beyond data returns empty items but correct total."""
    _create(client, auth_headers, "Solo Task")

    r = client.get("/tasks?page=5&limit=10", headers=auth_headers)
    assert r.status_code == 200
    data = r.json()
    assert data["total"] == 1
    assert data["items"] == []


def test_pagination_invalid_params_rejected(auth_headers, client):
    """page < 1 and limit > 100 return 422."""
    r = client.get("/tasks?page=0", headers=auth_headers)
    assert r.status_code == 422

    r = client.get("/tasks?limit=101", headers=auth_headers)
    assert r.status_code == 422


def test_filter_by_status(auth_headers, client):
    """status filter returns only matching tasks."""
    _create(client, auth_headers, "Task A", status="pending")
    _create(client, auth_headers, "Task B", status="in_progress")
    _create(client, auth_headers, "Task C", status="completed")
    _create(client, auth_headers, "Task D", status="pending")

    r = client.get("/tasks?status=pending", headers=auth_headers)
    assert r.status_code == 200
    data = r.json()
    assert data["total"] == 2
    assert {t["title"] for t in data["items"]} == {"Task A", "Task D"}


def test_filter_by_priority(auth_headers, client):
    """priority filter returns only matching tasks."""
    _create(client, auth_headers, "Low", priority="low")
    _create(client, auth_headers, "High", priority="high")
    _create(client, auth_headers, "Medium", priority="medium")

    r = client.get("/tasks?priority=high", headers=auth_headers)
    assert r.status_code == 200
    data = r.json()
    assert data["total"] == 1
    assert data["items"][0]["title"] == "High"


def test_search_title_and_description(auth_headers, client):
    """search matches title and description (case-insensitive)."""
    _create(client, auth_headers, "Buy milk", description="Dairy section")
    _create(client, auth_headers, "Walk dog", description="Evening walk")
    _create(client, auth_headers, "Read book", description="Dairy-free novel")

    r = client.get("/tasks?search=dairy", headers=auth_headers)
    assert r.status_code == 200
    data = r.json()
    assert data["total"] == 2
    titles = {t["title"] for t in data["items"]}
    assert titles == {"Buy milk", "Read book"}


def test_sort_by_created_at_desc(auth_headers, client):
    """Default sort is created_at descending."""
    _create(client, auth_headers, "Older")
    _create(client, auth_headers, "Newer")

    r = client.get("/tasks", headers=auth_headers)
    assert r.status_code == 200
    data = r.json()
    assert [t["title"] for t in data["items"]] == ["Newer", "Older"]


def test_sort_by_title_asc(auth_headers, client):
    """sort_by=title order=asc sorts alphabetically."""
    _create(client, auth_headers, "Banana")
    _create(client, auth_headers, "Apple")
    _create(client, auth_headers, "Cherry")

    r = client.get("/tasks?sort_by=title&order=asc", headers=auth_headers)
    assert r.status_code == 200
    data = r.json()
    assert [t["title"] for t in data["items"]] == ["Apple", "Banana", "Cherry"]


def test_sort_order_flips_default(auth_headers, client):
    """order=asc reverses the default desc order."""
    _create(client, auth_headers, "First")
    _create(client, auth_headers, "Second")

    # Default desc
    r = client.get("/tasks", headers=auth_headers)
    assert r.status_code == 200
    desc_titles = [t["title"] for t in r.json()["items"]]

    # Explicit asc
    r = client.get("/tasks?order=asc", headers=auth_headers)
    assert r.status_code == 200
    asc_titles = [t["title"] for t in r.json()["items"]]
    assert asc_titles != desc_titles  # should be different order
    # ascending should put "First" before "Second" if sorted by created_at desc default reverses
    assert asc_titles == ["First", "Second"]


def test_invalid_sort_by_rejected(auth_headers, client):
    """Unknown sort_by returns 422."""
    r = client.get("/tasks?sort_by=nonexistent", headers=auth_headers)
    assert r.status_code == 422


def test_invalid_order_rejected(auth_headers, client):
    """Unknown order returns 422."""
    r = client.get("/tasks?order=sideways", headers=auth_headers)
    assert r.status_code == 422


def test_combined_filter_sort_pagination(auth_headers, client):
    """status + search + sort + pagination work together."""
    _create(client, auth_headers, "Buy milk", status="pending", priority="high")
    _create(client, auth_headers, "Buy bread", status="completed", priority="low")
    _create(client, auth_headers, "Buy eggs", status="pending", priority="medium")
    _create(client, auth_headers, "Wash car", status="pending", priority="high")

    r = client.get(
        "/tasks?status=pending&search=buy&sort_by=created_at&order=asc&page=1&limit=10",
        headers=auth_headers,
    )
    assert r.status_code == 200
    data = r.json()
    assert data["total"] == 2
    assert [t["title"] for t in data["items"]] == ["Buy milk", "Buy eggs"]
