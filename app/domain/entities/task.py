"""Task domain entity."""

from dataclasses import dataclass
from datetime import datetime

from app.domain.enums import TaskPriority, TaskStatus


@dataclass(frozen=True, slots=True)
class Task:
    """Task entity."""

    title: str
    description: str | None
    status: TaskStatus
    priority: TaskPriority
    user_id: int
    created_at: datetime
    id: int | None = None
    updated_at: datetime | None = None