"""Task repository interface."""

from abc import ABC, abstractmethod
from datetime import datetime

from app.domain.entities.task import Task
from app.domain.enums import TaskPriority, TaskStatus


class TaskRepository(ABC):
    """Abstract task repository."""

    @abstractmethod
    def create(self, task: Task) -> Task:
        """Create and persist a new task."""

    @abstractmethod
    def get_by_id_and_user(self, task_id: int, user_id: int) -> Task | None:
        """Get a task by ID, restricted to a specific owner (user_id)."""

    @abstractmethod
    def list_by_user(
        self,
        user_id: int,
        page: int = 1,
        limit: int = 10,
        status: TaskStatus | None = None,
        priority: TaskPriority | None = None,
        search: str | None = None,
        sort_by: str = "created_at",
        order: str = "desc",
    ) -> tuple[list[Task], int]:
        """List tasks for a user with pagination, filtering, sorting.

        Returns (tasks, total_count).
        """

    @abstractmethod
    def update(self, task: Task) -> Task:
        """Update an existing task."""

    @abstractmethod
    def delete(self, task: Task) -> None:
        """Delete a task."""

    @abstractmethod
    def count_by_user(self, user_id: int) -> int:
        """Count tasks for a user."""