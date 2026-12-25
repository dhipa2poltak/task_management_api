"""Domain exceptions."""

class DomainError(Exception):
    """Base domain exception."""


class NotFoundError(DomainError):
    """Resource not found."""

    def __init__(self, resource: str, identifier: int | str):
        self.resource = resource
        self.identifier = identifier
        super().__init__(f"{resource} with id '{identifier}' not found")


class ValidationError(DomainError):
    """Validation error."""

    def __init__(self, message: str):
        self.message = message
        super().__init__(message)


class ConflictError(DomainError):
    """Conflict error (e.g., duplicate username/email)."""


class AuthenticationError(DomainError):
    """Authentication failure (invalid credentials)."""


class ValidationError(DomainError):
    """Validation error (bad input, etc.)."""