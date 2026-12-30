"""User schemas."""

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class UserCreate(BaseModel):
    """Schema for user registration."""

    username: str = Field(min_length=1, max_length=50)
    email: str = Field(min_length=1, max_length=255)
    password: str = Field(min_length=8, max_length=128)


class UserResponse(BaseModel):
    """Schema for user response (never exposes password hash)."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    username: str
    email: str
    created_at: datetime


class UserLogin(BaseModel):
    """Schema for login (username or email)."""

    username_or_email: str
    password: str


class RefreshRequest(BaseModel):
    """Request body for POST /auth/refresh."""

    refresh_token: str


class UserAuthResponse(BaseModel):
    """Response for login and registration."""

    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    user: UserResponse