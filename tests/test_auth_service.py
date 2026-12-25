"""Unit tests for AuthService (Phase 2)."""

import pytest

from app.application.services.auth_service import AuthService
from app.domain.entities.user import User
from app.domain.exceptions import AuthenticationError, ConflictError, NotFoundError
from app.domain.repositories.user_repository import UserRepository


class FakeUserRepository(UserRepository):
    """In-memory fake user repository for unit testing."""

    def __init__(self):
        self._users = {}
        self._next_id = 1

    def get_by_id(self, user_id: int) -> User | None:
        return self._users.get(user_id)

    def get_by_username(self, username: str) -> User | None:
        for u in self._users.values():
            if u.username == username:
                return u
        return None

    def get_by_email(self, email: str) -> User | None:
        for u in self._users.values():
            if u.email == email:
                return u
        return None

    def create(self, user: User) -> User:
        user = User(
            id=self._next_id,
            username=user.username,
            email=user.email,
            password_hash=user.password_hash,
            created_at=user.created_at,
        )
        self._next_id += 1
        self._users[user.id] = user
        return user


def test_register_new_user():
    """register() creates a user and returns it."""
    repo = FakeUserRepository()
    service = AuthService(repo)
    user = service.register("alice", "alice@example.com", "password123")
    assert user.id == 1
    assert user.username == "alice"
    assert user.email == "alice@example.com"
    assert user.password_hash != "password123"  # hashed


def test_register_duplicate_username():
    """register() raises ConflictError for duplicate username."""
    repo = FakeUserRepository()
    service = AuthService(repo)
    service.register("alice", "alice@example.com", "password123")
    with pytest.raises(ConflictError):
        service.register("alice", "bob@example.com", "password123")


def test_register_duplicate_email():
    """register() raises ConflictError for duplicate email."""
    repo = FakeUserRepository()
    service = AuthService(repo)
    service.register("alice", "alice@example.com", "password123")
    with pytest.raises(ConflictError):
        service.register("bob", "alice@example.com", "password123")


def test_login_success():
    """login() returns token and user for valid credentials."""
    repo = FakeUserRepository()
    service = AuthService(repo)
    service.register("alice", "alice@example.com", "password123")
    token, user = service.login("alice", "password123")
    assert token
    assert user.username == "alice"


def test_login_by_email():
    """login() works with email instead of username."""
    repo = FakeUserRepository()
    service = AuthService(repo)
    service.register("alice", "alice@example.com", "password123")
    token, user = service.login("alice@example.com", "password123")
    assert token


def test_login_wrong_password():
    """login() raises AuthenticationError for wrong password."""
    repo = FakeUserRepository()
    service = AuthService(repo)
    service.register("alice", "alice@example.com", "password123")
    with pytest.raises(AuthenticationError):
        service.login("alice", "wrongpassword")


def test_login_nonexistent_user():
    """login() raises AuthenticationError for unknown user."""
    repo = FakeUserRepository()
    service = AuthService(repo)
    with pytest.raises(AuthenticationError):
        service.login("ghost", "password123")


def test_get_user_success():
    """get_user() returns user by ID."""
    repo = FakeUserRepository()
    service = AuthService(repo)
    user = service.register("alice", "alice@example.com", "password123")
    fetched = service.get_user(user.id)
    assert fetched.username == "alice"


def test_get_user_not_found():
    """get_user() raises NotFoundError for unknown ID."""
    repo = FakeUserRepository()
    service = AuthService(repo)
    with pytest.raises(NotFoundError):
        service.get_user(999)