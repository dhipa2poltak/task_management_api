"""Tests for the refresh token mechanism (unit + integration)."""

import uuid

import jwt
import pytest
from fastapi.testclient import TestClient

from app.infrastructure.auth.jwt import (
    create_access_token,
    create_refresh_token,
    decode_refresh_token,
)
from app.main import app


# ---------------------------------------------------------------------------
# Unit tests (JWT utils)
# ---------------------------------------------------------------------------


def test_create_and_decode_refresh_token():
    """create_refresh_token produces a token decodable by decode_refresh_token."""
    token = create_refresh_token(subject=42)
    payload = decode_refresh_token(token)
    assert payload["sub"] == "42"
    assert payload["type"] == "refresh"
    assert "exp" in payload
    assert "iat" in payload


def test_decode_refresh_token_rejects_access_token():
    """An access token cannot be used as a refresh token."""
    access_token = create_access_token(subject=42)
    with pytest.raises(jwt.InvalidTokenError):
        decode_refresh_token(access_token)


def test_expired_refresh_token_rejected():
    """An expired refresh token is rejected."""
    token = create_refresh_token(subject=42, expires_days=-1)
    with pytest.raises(jwt.InvalidTokenError):
        decode_refresh_token(token)


def test_tampered_refresh_token_rejected():
    """A refresh token signed with a wrong key is rejected."""
    token = jwt.encode(
        {"sub": "42", "type": "refresh"},
        "wrong-secret-key-that-is-at-least-32-bytes-long",
        algorithm="HS256",
    )
    with pytest.raises(jwt.InvalidTokenError):
        decode_refresh_token(token)


# ---------------------------------------------------------------------------
# Integration tests (POST /auth/refresh)
# ---------------------------------------------------------------------------


@pytest.fixture()
def client():
    """TestClient for FastAPI app."""
    return TestClient(app)


def _register(client):
    """Register a unique user and return the response JSON."""
    uname = f"refresher_{uuid.uuid4().hex[:8]}"
    r = client.post(
        "/auth/register",
        json={"username": uname, "email": f"{uname}@example.com", "password": "password123"},
    )
    assert r.status_code == 201
    return r.json()


def test_register_returns_refresh_token(client):
    """Register response includes a refresh_token."""
    data = _register(client)
    assert "access_token" in data
    assert "refresh_token" in data
    assert data["token_type"] == "bearer"


def test_login_returns_refresh_token(client):
    """Login response includes a refresh_token."""
    data = _register(client)
    uname = data["user"]["username"]

    r = client.post(
        "/auth/login",
        json={"username_or_email": uname, "password": "password123"},
    )
    assert r.status_code == 200
    assert "refresh_token" in r.json()


def test_refresh_returns_new_access_token(client):
    """POST /auth/refresh exchanges a refresh token for a new access token."""
    data = _register(client)

    r = client.post("/auth/refresh", json={"refresh_token": data["refresh_token"]})
    assert r.status_code == 200
    refreshed = r.json()

    # New access token works on /auth/me
    assert refreshed["access_token"]
    assert refreshed["refresh_token"] == data["refresh_token"]
    assert refreshed["user"]["username"] == data["user"]["username"]

    r = client.get(
        "/auth/me", headers={"Authorization": f"Bearer {refreshed['access_token']}"}
    )
    assert r.status_code == 200
    assert r.json()["username"] == data["user"]["username"]


def test_refresh_with_invalid_token_rejected(client):
    """POST /auth/refresh with a garbage token returns 401."""
    r = client.post("/auth/refresh", json={"refresh_token": "not-a-jwt"})
    assert r.status_code == 401


def test_refresh_with_access_token_rejected(client):
    """An access token cannot be exchanged via /auth/refresh."""
    data = _register(client)

    r = client.post("/auth/refresh", json={"refresh_token": data["access_token"]})
    assert r.status_code == 401
