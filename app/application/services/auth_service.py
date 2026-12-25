"""Authentication service."""

from datetime import datetime, timezone

from app.domain.entities.user import User
from app.domain.exceptions import AuthenticationError, ConflictError, NotFoundError
from app.domain.repositories.user_repository import UserRepository
from app.infrastructure.auth.jwt import create_access_token
from app.infrastructure.auth.password import hash_password, verify_password


class AuthService:
    """Auth use-cases: register, login, get current user."""

    def __init__(self, user_repo: UserRepository):
        self._user_repo = user_repo

    def register(self, username: str, email: str, password: str) -> User:
        """Register a new user."""
        if self._user_repo.get_by_username(username):
            raise ConflictError(f"Username '{username}' already exists")
        if self._user_repo.get_by_email(email):
            raise ConflictError(f"Email '{email}' already exists")

        password_hash = hash_password(password)
        user = User(
            username=username,
            email=email,
            password_hash=password_hash,
            created_at=datetime.now(timezone.utc),
        )
        return self._user_repo.create(user)

    def login(self, username_or_email: str, password: str) -> tuple[str, User]:
        """Authenticate user and return (access_token, user)."""
        user = self._user_repo.get_by_username(username_or_email)
        if user is None:
            user = self._user_repo.get_by_email(username_or_email)
        if user is None:
            raise AuthenticationError("Invalid credentials")

        if not verify_password(password, user.password_hash):
            raise AuthenticationError("Invalid credentials")

        access_token = create_access_token(subject=user.id)
        return access_token, user

    def get_user(self, user_id: int) -> User:
        """Get user by ID (for /auth/me)."""
        user = self._user_repo.get_by_id(user_id)
        if user is None:
            raise NotFoundError("User", user_id)
        return user