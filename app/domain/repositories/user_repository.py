"""User repository interface."""

from abc import ABC, abstractmethod

from app.domain.entities.user import User


class UserRepository(ABC):
    """Abstract user repository."""

    @abstractmethod
    def get_by_id(self, user_id: int) -> User | None:
        """Get user by ID, or None if not found."""

    @abstractmethod
    def get_by_username(self, username: str) -> User | None:
        """Get user by username, or None if not found."""

    @abstractmethod
    def get_by_email(self, email: str) -> User | None:
        """Get user by email, or None if not found."""

    @abstractmethod
    def create(self, user: User) -> User:
        """Create and persist a new user."""