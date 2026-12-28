"""FastAPI dependencies for DI."""

from __future__ import annotations

from typing import Generator

import jwt
from fastapi import Depends, Header, HTTPException, status
from sqlalchemy.orm import Session

from app.application.services.auth_service import AuthService
from app.config import settings
from app.domain.repositories.task_repository import TaskRepository
from app.domain.repositories.user_repository import UserRepository
from app.infrastructure.auth.jwt import decode_access_token
from app.infrastructure.database.session import SessionLocal
from app.infrastructure.repositories.sql_task_repo import SqlTaskRepository
from app.infrastructure.repositories.sql_user_repo import SqlUserRepository


def get_db() -> Generator[Session, None, None]:
    """Get DB session."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def get_user_repo(db: Session = Depends(get_db)) -> UserRepository:
    """Get user repository."""
    return SqlUserRepository(db)


def get_task_repo(db: Session = Depends(get_db)) -> TaskRepository:
    """Get task repository."""
    return SqlTaskRepository(db)


def get_auth_service(user_repo: UserRepository = Depends(get_user_repo)) -> AuthService:
    """Get auth service."""
    return AuthService(user_repo)


def get_current_user_id(
    authorization: str | None = Header(None),
) -> int:
    """Extract user ID from JWT in Authorization header."""
    if authorization is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Not authenticated")
    if not authorization.startswith("Bearer "):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token format")
    token = authorization[7:]
    try:
        payload = decode_access_token(token)
        return int(payload["sub"])
    except (jwt.InvalidTokenError, KeyError, ValueError):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid or expired token")


def get_current_user(
    user_id: int = Depends(get_current_user_id),
    user_repo: UserRepository = Depends(get_user_repo),
):
    """Get current user entity from JWT."""
    user = user_repo.get_by_id(user_id)
    if user is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="User not found")
    return user