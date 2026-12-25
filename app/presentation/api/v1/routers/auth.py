"""Auth routes: register, login, me."""

from fastapi import APIRouter, Depends, HTTPException, status

from app.application.services.auth_service import AuthService
from app.infrastructure.auth.jwt import create_access_token
from app.presentation.api.v1.deps import (
    get_auth_service,
    get_current_user,
)
from app.presentation.schemas.user import UserAuthResponse, UserCreate, UserLogin, UserResponse

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", response_model=UserAuthResponse, status_code=status.HTTP_201_CREATED)
def register(
    user_in: UserCreate,
    auth_service: AuthService = Depends(get_auth_service),
) -> UserAuthResponse:
    """Register a new user."""
    user = auth_service.register(user_in.username, user_in.email, user_in.password)
    access_token = create_access_token(subject=user.id)
    return UserAuthResponse(access_token=access_token, user=user)


@router.post("/login", response_model=UserAuthResponse)
def login(
    credentials: UserLogin,
    auth_service: AuthService = Depends(get_auth_service),
) -> UserAuthResponse:
    """Login with username/email + password."""
    access_token, user = auth_service.login(credentials.username_or_email, credentials.password)
    return UserAuthResponse(access_token=access_token, user=user)


@router.get("/me", response_model=UserResponse)
def me(
    current_user: UserResponse = Depends(get_current_user),
) -> UserResponse:
    """Get current authenticated user."""
    return current_user