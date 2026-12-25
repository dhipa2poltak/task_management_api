"""Fixtures for tests."""

from sqlalchemy import text

import pytest

from app.infrastructure.database.session import engine


@pytest.fixture(scope="session", autouse=True)
def cleanup_tables():
    """Clear users and tasks tables before tests."""
    with engine.connect() as conn:
        conn.execute(text("DELETE FROM tasks"))
        conn.execute(text("DELETE FROM users"))
        conn.commit()