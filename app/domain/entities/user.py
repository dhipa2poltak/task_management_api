"""User domain entity."""

from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True, slots=True)
class User:
    """User entity."""

    username: str
    email: str
    password_hash: str
    created_at: datetime
    id: int | None = None