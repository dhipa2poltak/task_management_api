# Task Management API

Backend REST API untuk manajemen tugas (tasks) yang siap digunakan oleh klien
Android, iOS, Flutter, atau Web. Dibangun dengan **FastAPI**, **SQLAlchemy 2**,
dan **SQLite** (development awal).

## Teknologi

- Python 3.10+
- FastAPI
- SQLAlchemy 2.0
- SQLite (dev) — mudah diganti PostgreSQL/MySQL via `DATABASE_URL`
- Pydantic v2
- Alembic (migrasi database)
- python-dotenv (konfigurasi dari environment variables)
- pytest + httpx (testing)

## Struktur direktori (Clean Architecture sederhana)

```
task_management_api/
├── app/
│   ├── main.py              # FastAPI app factory
│   ├── config.py            # Konfigurasi dari env vars
│   ├── domain/              # Entitas, enum, antarmuka repository
│   ├── application/         # Service layer & use-case
│   ├── infrastructure/      # DB models, implementasi repo, JWT, password
│   └── presentation/        # Routers (FastAPI) & Pydantic schemas
├── alembic/                 # Migrasi database (Alembic)
├── tests/                   # Unit & integration tests
├── .env.example             # Contoh variabel environment
├── pyproject.toml           # Metadata & dependensi
└── README.md
```

## Menjalankan

Prerequisites: Python 3.10+ dan virtual environment.

```bash
# Buat dan aktifkan virtual environment
python3 -m venv .venv
source .venv/bin/activate   # Linux/macOS
# atau .venv\Scripts\activate  # Windows

# Install dependensi
pip install -e ".[test]"

# Siapkan environment
cp .env.example .env
# Edit .env sesuai kebutuhan (DATABASE_URL, SECRET_KEY, dll.)

# Jalankan migrasi database (Alembic)
alembic upgrade head

# Jalankan server development (uvicorn)
uvicorn app.main:app --reload

# Atau via entry point
task-management-api
```

API documentation (OpenAPI) tersedia otomatis:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`
- OpenAPI JSON: `http://localhost:8000/openapi.json`

## Testing

```bash
pytest
```

Variabel environment utama (lihat `.env.example`):
- `DATABASE_URL` — URL database SQLAlchemy (default SQLite)
- `SECRET_KEY` — kunci rahasia untuk signing JWT
- `ALGORITHM` — algoritma JWT (default HS256)
- `ACCESS_TOKEN_EXPIRE_MINUTES` — masa berlaku access token
- `APP_NAME`, `APP_VERSION`, `DEBUG`

## Fase pengembangan

1. Foundation & setup (selesai)
2. Domain & auth (user registration, login, JWT)
3. Task core (CRUD task)
4. Pagination, filtering, sorting
5. Testing & review
