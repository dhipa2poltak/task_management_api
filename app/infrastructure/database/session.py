"""SQLAlchemy engine, session factory, and base model."""

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker
from sqlalchemy.pool import StaticPool

from app.config import settings


class Base(DeclarativeBase):
    """Declarative base for SQLAlchemy models."""


def _create_engine():
    """Create SQLAlchemy engine from settings.DATABASE_URL."""
    database_url = settings.DATABASE_URL
    connect_args = {}
    if database_url.startswith("sqlite"):
        # Allow SQLite connections from multiple threads (needed for TestClient)
        connect_args["check_same_thread"] = False
        if ":memory:" in database_url:
            # A single shared connection keeps the in-memory database alive
            # and visible across threads/sessions (used by tests).
            return create_engine(
                database_url, connect_args=connect_args, poolclass=StaticPool
            )
    return create_engine(database_url, connect_args=connect_args)


engine = _create_engine()
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def get_db():
    """FastAPI dependency that yields a database session."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()