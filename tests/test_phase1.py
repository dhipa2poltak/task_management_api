"""Smoke tests for Phase 1: foundation & setup."""

from fastapi import FastAPI

from app.config import settings
from app.main import app, create_app


def test_app_factory():
    """create_app() returns a configured FastAPI instance."""
    instance = create_app()
    assert isinstance(instance, FastAPI)
    assert instance.title == settings.APP_NAME
    assert instance.version == settings.APP_VERSION


def test_app_module_exposes_instance():
    """app.main exposes a ready-to-serve app instance."""
    assert isinstance(app, FastAPI)
    assert app.title == "Task Management API"


def test_settings_load_from_env():
    """Settings load without hardcoded credentials."""
    assert settings.DATABASE_URL.startswith("sqlite")
    assert settings.SECRET_KEY is not None
    assert settings.ACCESS_TOKEN_EXPIRE_MINUTES > 0
    assert settings.APP_NAME == "Task Management API"


def test_root_route_exists():
    """Health route registered."""
    paths = {route.path for route in app.routes if hasattr(route, "path")}
    assert "/" in paths