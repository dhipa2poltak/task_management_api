"""Task routes: CRUD task owned by the authenticated user."""

from typing import Literal

from fastapi import APIRouter, Depends, Query, status

from app.application.services.task_service import TaskService
from app.domain.enums import TaskPriority, TaskStatus
from app.domain.repositories.task_repository import TaskRepository
from app.presentation.api.v1.deps import get_current_user_id, get_task_repo
from app.presentation.schemas.task import TaskCreate, TaskResponse, TaskUpdate, TasksPage

SortBy = Literal["created_at", "updated_at", "title", "priority"]
SortOrder = Literal["asc", "desc"]

router = APIRouter(prefix="/tasks", tags=["tasks"])


def get_task_service(
    task_repo: TaskRepository = Depends(get_task_repo),
) -> TaskService:
    """Build TaskService backed by the request-scoped repository."""
    return TaskService(task_repo)


@router.post(
    "",
    response_model=TaskResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_task(
    task_in: TaskCreate,
    service: TaskService = Depends(get_task_service),
    current_user_id: int = Depends(get_current_user_id),
) -> TaskResponse:
    """Create a new task owned by the authenticated user."""
    task = service.create_task(
        user_id=current_user_id,
        title=task_in.title,
        description=task_in.description,
        status=task_in.status,
        priority=task_in.priority,
    )
    return TaskResponse.model_validate(task)


@router.get("", response_model=TasksPage)
def list_tasks(
    page: int = Query(1, ge=1),
    limit: int = Query(10, ge=1, le=100),
    status: TaskStatus | None = Query(None),
    priority: TaskPriority | None = Query(None),
    search: str | None = Query(None),
    sort_by: SortBy = Query("created_at"),
    order: SortOrder = Query("desc"),
    service: TaskService = Depends(get_task_service),
    current_user_id: int = Depends(get_current_user_id),
) -> TasksPage:
    """List tasks owned by the authenticated user with pagination/filtering/sorting."""
    items, total = service.list_tasks(
        user_id=current_user_id,
        page=page,
        limit=limit,
        status=status,
        priority=priority,
        search=search,
        sort_by=sort_by,
        order=order,
    )
    return TasksPage(
        items=[TaskResponse.model_validate(t) for t in items],
        total=total,
        page=page,
        limit=limit,
    )


@router.get("/{task_id}", response_model=TaskResponse)
def get_task(
    task_id: int,
    service: TaskService = Depends(get_task_service),
    current_user_id: int = Depends(get_current_user_id),
) -> TaskResponse:
    """Get a task owned by the authenticated user."""
    task = service.get_task(user_id=current_user_id, task_id=task_id)
    return TaskResponse.model_validate(task)


@router.put("/{task_id}", response_model=TaskResponse)
def update_task(
    task_id: int,
    task_in: TaskUpdate,
    service: TaskService = Depends(get_task_service),
    current_user_id: int = Depends(get_current_user_id),
) -> TaskResponse:
    """Update fields of a task owned by the authenticated user."""
    task = service.update_task(
        user_id=current_user_id,
        task_id=task_id,
        title=task_in.title,
        description=task_in.description,
        status=task_in.status,
        priority=task_in.priority,
    )
    return TaskResponse.model_validate(task)


@router.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_task(
    task_id: int,
    service: TaskService = Depends(get_task_service),
    current_user_id: int = Depends(get_current_user_id),
):
    """Delete a task owned by the authenticated user."""
    service.delete_task(user_id=current_user_id, task_id=task_id)
    return None