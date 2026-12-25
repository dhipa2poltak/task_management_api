"""Integration tests for auth endpoints (Phase 2)."""

import pytest
from fastapi.testclient import TestClient

from app.main import app


@pytest.fixture()
def client():
    """TestClient for FastAPI app."""
    return TestClient(app)


def test_register_and_login(client):
    """Test register -> login flow via HTTP."""
    # Register
    r = client.post(
        "/auth/register",
        json={"username": "alice", "email": "alice@example.com", "password": "password123"},
    )
    assert r.status_code == 201
    data = r.json()
    assert "access_token" in data
    assert data["user"]["username"] == "alice"

    # Login
    r = client.post(
        "/auth/login",
        json={"username_or_email": "alice", "password": "password123"},
    )
    assert r.status_code == 200
    data = r.json()
    assert data["user"]["username"] == "alice"
    assert data["token_type"] == "bearer"

    # Verify token by accessing /auth/me
    token = data["access_token"]
    r = client.get(
        "/auth/me",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert r.status_code == 200
    assert r.json()["username"] == "alice"


def test_login_invalid_credentials(client):
    """Login with wrong password returns 401."""
    # Register first
    client.post(
        "/auth/register",
        json={"username": "bob", "email": "bob@example.com", "password": "secret123"},
    )

    r = client.post(
        "/auth/login",
        json={"username_or_email": "bob", "password": "wrong"},
    )
    assert r.status_code == 401


def test_login_nonexistent(client):
    """Login with nonexistent user returns 401."""
    r = client.post(
        "/auth/login",
        json={"username_or_email": "ghost", "password": "anything"},
    )
    assert r.status_code == 401


def test_me_without_token(client):
    """GET /auth/me without token returns 401."""
    r = client.get("/auth/me")
    assert r.status_code == 401


def test_me_with_bearer_token(client):
    """GET /auth/me with valid Bearer token returns user info."""
    # Register
    r = client.post(
        "/auth/register",
        json={"username": "carol", "email": "carol@example.com", "password": "pass1234"},
    )
    assert r.status_code == 201
    token = r.json()["access_token"]

    r = client.get(
        "/auth/me",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert r.status_code == 200
    assert r.json()["username"] == "carol"
    assert r.json()["email"] == "carol@example.com"