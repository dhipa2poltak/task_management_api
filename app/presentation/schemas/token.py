"""Token schemas."""

from typing import Optional

from pydantic import BaseModel


class TokenPayload(BaseModel):
    """Decoded JWT payload."""

    sub: str
    exp: int
    iat: int