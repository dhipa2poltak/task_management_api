"""Task service: CRUD use-cases scoped to the owning user."""

from datetime import datetime, timezone

from app.domain.entities.task import Task
from app.domain.enums import TaskPriority, TaskStatus
from app.domain.exceptions import NotFoundError, ValidationError
from app.domain.repositories.task_repository import TaskRepository


class TaskService:
    """Task use-cases: create, get, list, update, delete.

    All operations are scoped to a single owner (user_id) so a user
    can never read or modify another user's tasks.
    """

    def __init__(self, task_repo: TaskRepository):
        self._task_repo = task_repo

    def create_task(
        self,
        user_id: int,
        title: str,
        description: str | None = None,
        status: TaskStatus | None = None,
        priority: TaskPriority | None = None,
    ) -> Task:
        """Create a new task owned by user_id."""
        if not title or not title.strip():
            raise ValidationError("Title is required")

        now = datetime.now(timezone.utc)
        task = Task(
            title=title.strip(),
            description=description,
            status=status or TaskStatus.PENDING,
            priority=priority or TaskPriority.MEDIUM,
            user_id=user_id,
            created_at=now,
            updated_at=now,
        )
        return self._task_repo.create(task)

    def get_task(self, user_id: int, task_id: int) -> Task:
        """Get a task owned by user_id, or raise NotFoundError."""
        task = self._task_repo.get_by_id_and_user(task_id, user_id)
        if task is None:
            raise NotFoundError("Task", task_id)
        return task

    def list_tasks(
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
        """List tasks owned by user_id with pagination/filtering/sorting."""
        if page < 1:
            raise ValidationError("page must be >= 1")
        if limit < 1 or limit > 100:
            raise ValidationError("limit must be between 1 and 100")
        return self._task_repo.list_by_user(
            user_id=user_id,
            page=page,
            limit=limit,
            status=status,
            priority=priority,
            search=search,
            sort_by=sort_by,
            order=order,
        )

    def update_task(
        self,
        user_id: int,
        task_id: int,
        title: str | None = None,
        description: str | None = None,
        status: TaskStatus | None = None,
        priority: TaskPriority | None = None,
    ) -> Task:
        """Update a task owned by user_id; only provided fields change."""
        existing = self.get_task(user_id, task_id)

        new_title = title if title is not None else existing.title
        if not new_title or not new_title.strip():
            raise ValidationError("Title is required")

        updated = Task(
            id=existing.id,
            title=new_title.strip(),
            description=description if description is not None else existing.description,
            status=status or existing.status,
            priority=priority or existing.priority,
            user_id=user_id,
            created_at=existing.created_at,
            updated_at=datetime.now(timezone.utc),
        )
        return self._task_repo.update(updated)

    def delete_task(self, user_id: int, task_id: int) -> None:
        """Delete a task owned by user_id."""
        task = self.get_task(user_id, task_id)
        self._task_repo.delete(task)