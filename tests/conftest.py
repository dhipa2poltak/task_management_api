"""Fixtures for tests.

Semua tes berjalan pada database SQLite in-memory terisolasi sehingga tidak pernah
menyentuh file database development nyata (task_management.db).
"""

import os

# Paksa gunakan database in-memory sebelum modul aplikasi membaca settings.
# load_dotenv() tidak menimpa variabel environment yang sudah ada.
os.environ["DATABASE_URL"] = "sqlite:///:memory:"
os.environ["SECRET_KEY"] = "test-secret-key-do-not-use-in-production"

import pytest  # noqa: E402

from app.infrastructure.database.session import Base, engine

# Impor aplikasi agar semua model terdaftar di Base.metadata sebelum membuat skema.
from app.main import app  # noqa: F401


@pytest.fixture(scope="session", autouse=True)
def setup_database():
    """Buat skema sekali untuk database in-memory."""
    Base.metadata.create_all(bind=engine)
    yield


@pytest.fixture(autouse=True)
def reset_database():
    """Reset tabel sebelum setiap tes agar tes saling terisolasi."""
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    yield
