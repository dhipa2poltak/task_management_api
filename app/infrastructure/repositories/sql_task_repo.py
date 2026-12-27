"""SQLAlchemy implementation of TaskRepository."""

from sqlalchemy import or_
from sqlalchemy.orm import Session

from app.domain.entities.task import Task
from app.domain.enums import TaskPriority, TaskStatus
from app.domain.exceptions import NotFoundError
from app.domain.repositories.task_repository import TaskRepository
from app.infrastructure.database.models.task import TaskModel


_SORT_COLUMNS = {
    "created_at": TaskModel.created_at,
    "updated_at": TaskModel.updated_at,
    "title": TaskModel.title,
    "priority": TaskModel.priority,
}


class SqlTaskRepository(TaskRepository):
    """SQLAlchemy-backed task repository."""

    def __init__(self, session: Session):
        self._session = session

    def create(self, task: Task) -> Task:
        model = TaskModel(
            title=task.title,
            description=task.description,
            status=task.status.value if task.status else "pending",
            priority=task.priority.value if task.priority else "medium",
            user_id=task.user_id,
            created_at=task.created_at,
            updated_at=task.updated_at or task.created_at,
        )
        if task.id is not None:
            model.id = task.id
        self._session.add(model)
        self._session.flush()
        self._session.commit()
        self._session.refresh(model)
        return self._to_entity(model)

    def get_by_id_and_user(self, task_id: int, user_id: int) -> Task | None:
        model = self._session.query(TaskModel).filter(
            TaskModel.id == task_id, TaskModel.user_id == user_id
        ).first()
        return self._to_entity(model) if model else None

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
        query = self._session.query(TaskModel).filter(TaskModel.user_id == user_id)

        if status is not None:
            query = query.filter(TaskModel.status == status.value)
        if priority is not None:
            query = query.filter(TaskModel.priority == priority.value)
        if search:
            pattern = f"%{search}%"
            query = query.filter(
                or_(
                    TaskModel.title.ilike(pattern),
                    TaskModel.description.ilike(pattern),
                )
            )

        total = query.count()

        sort_col = _SORT_COLUMNS.get(sort_by, TaskModel.created_at)
        if order.lower() == "desc":
            query = query.order_by(sort_col.desc())
        else:
            query = query.order_by(sort_col.asc())

        tasks = query.offset((page - 1) * limit).limit(limit).all()
        return [self._to_entity(t) for t in tasks], total

    def update(self, task: Task) -> Task:
        model = self._session.get(TaskModel, task.id)
        if model is None:
            raise NotFoundError("Task", task.id)
        model.title = task.title
        model.description = task.description
        if task.status:
            model.status = task.status.value
        if task.priority:
            model.priority = task.priority.value
        self._session.commit()
        self._session.refresh(model)
        return self._to_entity(model)

    def delete(self, task: Task) -> None:
        model = self._session.get(TaskModel, task.id)
        if model is None:
            raise NotFoundError("Task", task.id)
        self._session.delete(model)
        self._session.commit()

    def count_by_user(self, user_id: int) -> int:
        return self._session.query(TaskModel).filter(TaskModel.user_id == user_id).count()

    def _to_entity(self, model: TaskModel) -> Task:
        return Task(
            id=model.id,
            title=model.title,
            description=model.description,
            status=TaskStatus(model.status),
            priority=TaskPriority(model.priority),
            user_id=model.user_id,
            created_at=model.created_at,
            updated_at=model.updated_at,
        )