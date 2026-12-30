"""Auth routes: register, login, me, refresh."""

import jwt
from fastapi import APIRouter, Depends, HTTPException, status

from app.application.services.auth_service import AuthService
from app.domain.exceptions import NotFoundError
from app.domain.repositories.user_repository import UserRepository
from app.infrastructure.auth.jwt import (
    create_access_token,
    create_refresh_token,
    decode_refresh_token,
)
from app.presentation.api.v1.deps import (
    get_auth_service,
    get_current_user,
    get_user_repo,
)
from app.presentation.schemas.user import (
    RefreshRequest,
    UserAuthResponse,
    UserCreate,
    UserLogin,
    UserResponse,
)

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", response_model=UserAuthResponse, status_code=status.HTTP_201_CREATED)
def register(
    user_in: UserCreate,
    auth_service: AuthService = Depends(get_auth_service),
) -> UserAuthResponse:
    """Register a new user."""
    user = auth_service.register(user_in.username, user_in.email, user_in.password)
    access_token = create_access_token(subject=user.id)
    refresh_token = create_refresh_token(subject=user.id)
    return UserAuthResponse(access_token=access_token, refresh_token=refresh_token, user=user)


@router.post("/login", response_model=UserAuthResponse)
def login(
    credentials: UserLogin,
    auth_service: AuthService = Depends(get_auth_service),
) -> UserAuthResponse:
    """Login with username/email + password."""
    access_token, user = auth_service.login(credentials.username_or_email, credentials.password)
    refresh_token = create_refresh_token(subject=user.id)
    return UserAuthResponse(access_token=access_token, refresh_token=refresh_token, user=user)


@router.post("/refresh", response_model=UserAuthResponse)
def refresh(
    body: RefreshRequest,
    user_repo: UserRepository = Depends(get_user_repo),
) -> UserAuthResponse:
    """Exchange a valid refresh token for a new access token."""
    try:
        payload = decode_refresh_token(body.refresh_token)
    except jwt.InvalidTokenError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired refresh token",
        )

    user_id = int(payload["sub"])
    user = user_repo.get_by_id(user_id)
    if user is None:
        raise NotFoundError("User", user_id)

    access_token = create_access_token(subject=user_id)
    return UserAuthResponse(
        access_token=access_token,
        refresh_token=body.refresh_token,
        user=user,
    )


@router.get("/me", response_model=UserResponse)
def me(
    current_user: UserResponse = Depends(get_current_user),
) -> UserResponse:
    """Get current authenticated user."""
    return current_user
