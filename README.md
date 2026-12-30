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
- bcrypt (password hashing)
- PyJWT (JWT authentication)
- python-dotenv (konfigurasi dari environment variables)
- pytest + httpx (testing)

## Struktur direktori (Clean Architecture sederhana)

```
task_management_api/
├── app/
│   ├── main.py              # FastAPI app factory + exception handlers
│   ├── config.py            # Konfigurasi dari env vars
│   ├── domain/              # ENTITAS, ENUM, EXCEPTIONS, REPOSITORY INTERFACES
│   │   ├── entities/        # User, Task
│   │   ├── enums.py         # TaskStatus, TaskPriority
│   │   ├── exceptions.py    # NotFoundError, ConflictError, AuthenticationError, ...
│   │   └── repositories/    # UserRepository, TaskRepository (interface)
│   ├── application/         # SERVICE LAYER
│   │   └── services/        # AuthService (register, login, get_user)
│   ├── infrastructure/      # IMPLEMENTASI
│   │   ├── auth/            # jwt.py (encode/decode), password.py (bcrypt)
│   │   ├── database/
│   │   │   ├── session.py   # engine, session factory, get_db
│   │   │   └── models/      # UserModel, TaskModel (SQLAlchemy)
│   │   └── repositories/    # SqlUserRepository, SqlTaskRepository
│   └── presentation/        # FASTAPI ROUTERS & SCHEMAS
│       ├── api/v1/
│       │   ├── deps.py      # Dependency injection (get_db, get_current_user, dll.)
│       │   └── routers/     # auth.py (/auth/register, /auth/login, /auth/me)
│       └── schemas/         # UserCreate, UserLogin, UserResponse, ...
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

## API Endpoints

### Health

| Method | Path | Deskripsi | Auth |
|--------|------|-----------|------|
| `GET` | `/` | Health check | ❌ |

### Auth

| Method | Path | Deskripsi | Auth |
|--------|------|-----------|------|
| `POST` | `/auth/register` | Registrasi user baru | ❌ |
| `POST` | `/auth/login` | Login, mendapatkan JWT access token + refresh token | ❌ |
| `POST` | `/auth/refresh` | Perbarui access token dengan refresh token | ❌ |
| `GET` | `/auth/me` | Info user yang sedang login | ✅ Bearer token |

Contoh request register:

```bash
curl -X POST http://localhost:8000/auth/register \
  -H "Content-Type: application/json" \
  -d '{"username": "alice", "email": "alice@example.com", "password": "password123"}'
```

Contoh request login:

```bash
curl -X POST http://localhost:8000/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username_or_email": "alice", "password": "password123"}'
```

Response login/register:

```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIs...",
  "token_type": "bearer",
  "user": {
    "id": 1,
    "username": "alice",
    "email": "alice@example.com",
    "created_at": "2026-12-24T00:00:00"
  }
}
```

### Task

| Method | Path | Deskripsi | Auth |
|--------|------|-----------|------|
| `POST` | `/tasks` | Buat task baru | ✅ Bearer token |
| `GET` | `/tasks` | Daftar task (pagination/filtering/sorting) | ✅ Bearer token |
| `GET` | `/tasks/{id}` | Detail task | ✅ Bearer token |
| `PUT` | `/tasks/{id}` | Perbarui task | ✅ Bearer token |
| `DELETE` | `/tasks/{id}` | Hapus task | ✅ Bearer token |

```bash
curl http://localhost:8000/auth/me \
  -H "Authorization: Bearer <access_token>"
```

## Testing

```bash
pytest
```

Terjadi 48 test passing:
- `tests/test_phase1.py` — 4 smoke tests foundation
- `tests/test_auth_service.py` — 9 unit tests AuthService
- `tests/test_auth_integration.py` — 5 integration tests endpoint `/auth/*`
- `tests/test_tasks_crud.py` — 9 integration tests CRUD task
- `tests/test_tasks_query_params.py` — 12 integration tests query params task (pagination, filter, search, sorting, validasi)
- `tests/test_refresh_token.py` — 9 unit + integration tests refresh token

### Catatan
- Password di-hash menggunakan **bcrypt**
- Token diauth menggunakan **PyJWT** (HS256)
- Kunci rahasia (`SECRET_KEY` dipakai dari environment variables, bukan hardcoded)

Variabel environment utama (lihat `.env.example`):
- `DATABASE_URL` — URL database SQLAlchemy (default SQLite)
- `SECRET_KEY` — kunci rahasia untuk signing JWT
- `ALGORITHM` — algoritma JWT (default HS256)
- `ACCESS_TOKEN_EXPIRE_MINUTES` — masa berlaku access token (30 menit)
- `APP_NAME`, `APP_VERSION`, `DEBUG`

## Fase pengembangan

1. Foundation & setup (selesai)
2. Domain & auth (user registration, login, JWT) — **sudah selesai**
   - Domain entities (User, Task), enums (TaskStatus, TaskPriority), exceptions
   - Repository interfaces (UserRepository, TaskRepository)
   - SQLAlchemy models (UserModel, TaskModel) dan migrasi (Alembic)
   - Password hashing (bcrypt) dan JWT utils (PyJWT)
   - AuthService (register, login, get_user)
   - Pydantic schemas (UserCreate, UserResponse, UserLogin, UserAuthResponse)
   - Auth router (`/auth/register`, `/auth/login`, `/auth/me`) + dependency injection
   - Exception handlers (401 Unauthorized, 404 Not Found, 409 Conflict, 400 Bad Request)
   - 14 unit + integration tests lulus

3. Task core (CRUD task) — **sudah selesai**
   - TaskService (create, get, list, update, delete — semua scoped ke user_id pemilik)
   - Pydantic schemas (TaskCreate, TaskUpdate, TaskResponse, TasksPage)
   - Task router: `POST /tasks`, `GET /tasks`, `GET /tasks/{id}`, `PUT /tasks/{id}`, `DELETE /tasks/{id}`
   - Authorization: user hanya bisa mengakses task miliknya sendiri (via JWT); task milik user lain → 404
   - Query params dasar tersedia: `page`, `limit`, `status`, `priority`, `search`, `sort_by`, `order`
   - 9 integration tests CRUD lulus

4. Pagination, filtering, sorting — **sudah selesai**
   - Validasi query params: `sort_by` (created_at/updated_at/title/priority) dan `order` (asc/desc) via `Literal`, nilai invalid → 422
   - Filter: `status`, `priority`, `search` (title & description, case-insensitive)
   - Sorting: `sort_by` + `order`
   - Pagination dengan `page`/`limit` dan total count
   - 12 tes query params baru lulus (`tests/test_tasks_query_params.py`)
5. Testing & review — **selesai**
   - Review seluruh kode: **48/48 test lulus** (39 asli + 9 refresh token), tanpa regresi
   - Perbaikan hasil review (Phase 5 + refresh token):
     - Hapus definisi `ValidationError` duplikat di `exceptions.py`
     - `SECRET_KEY` kini wajib di-set via env (tidak ada default hardcode); contoh generate: `python -c "import secrets; print(secrets.token_hex(32))"`
     - Standarkan `created_at`/`updated_at` ke `datetime.now(timezone.utc)` (menghilangkan campuran naive/aware datetime)
     - Tangkap `jwt.InvalidTokenError` secara spesifik (bukan `Exception` umum) di dependency autentikasi
     - Hapus metode `count_by_user` yang tidak terpakai dari interface & implementasi repository
     - Implementasi mekanisme **refresh token**:
       - Menambahkan claim `type: "refresh"` di JWT, berbeda dari access token
       - Endpoint `POST /auth/refresh` untuk memperbarui access token
       - Login/Register mengembalikan `access_token` dan `refresh_token`
       - Refresh token memiliki masa berlaku 7 hari (disesuaikan melalui `REFRESH_TOKEN_EXPIRE_DAYS`)
