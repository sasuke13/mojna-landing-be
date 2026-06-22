# Mojna Landing Backend

Backend API for the Mojna landing page. It exposes a small public HTTP API for form submissions and Calendly click tracking, and provides a protected admin panel for content management and marketing analytics.

## Features

- **Portfolio cases** — title, description, and image URLs (managed in admin)
- **Public statistics** — hero and “why choose us” counters (managed in admin)
- **Form submissions** — contact form data from the landing page via `POST /api/submissions`
- **Referral tracking** — custom referral links with event logging; Calendly clicks via `POST /api/tracking/calendly-click`
- **Telegram notifications** — optional alerts for new submissions and Calendly clicks
- **Admin panel** — Django-style dashboard at `/admin` with session authentication

Public referral CRUD is **not** exposed over the API; referral links are managed in the admin panel only.

## Tech stack

- [FastAPI](https://fastapi.tiangolo.com/) — async API
- [SQLAlchemy 2](https://www.sqlalchemy.org/) + [asyncpg](https://github.com/MagicStack/asyncpg) — async PostgreSQL
- [Alembic](https://alembic.sqlalchemy.org/) — database migrations
- [Starlette Admin](https://jowilf.github.io/starlette-admin/) — admin UI
- [aiogram](https://docs.aiogram.dev/) — Telegram bot notifications
- [Poetry](https://python-poetry.org/) — dependency management
- [Ruff](https://docs.astral.sh/ruff/) — linting and formatting
- [mypy](https://mypy-lang.org/) — static type checking
- [pytest](https://docs.pytest.org/) — tests and coverage
- [Docker Compose](https://docs.docker.com/compose/) — local Postgres and API
- [Task](https://taskfile.dev/) — common dev commands (`Taskfile.yml`)
- GitHub Actions — CI on pull requests and `main`

## Architecture

The application is organized in layers:

```text
HTTP (FastAPI routes) → services → repositories → SQLAlchemy models
```

- **`src/api/`** — thin route handlers and dependency injection (`deps.py`)
- **`src/schemas/`** — Pydantic request/response models
- **`src/services/`** — business logic (submissions, tracking, notifications)
- **`src/repositories/`** — database access
- **`src/models/`** — SQLAlchemy ORM models
- **`src/admin/`** — Starlette Admin views, auth, and dashboard
- **`src/utils/`** — shared helpers (DB session, security, messages, datetime)

## Project structure

```text
mojna-landing-be/
├── .github/workflows/      # CI (Ruff, mypy, pytest)
├── docker/                 # Docker image and entrypoint
├── migrations/             # Alembic migrations
├── src/
│   ├── admin/              # Admin panel views and auth
│   ├── api/
│   │   ├── endpoints/      # Route handlers
│   │   ├── deps.py         # FastAPI dependencies
│   │   └── router.py       # API router (/api)
│   ├── models/             # SQLAlchemy models
│   ├── repositories/       # Data access layer
│   ├── schemas/            # Pydantic schemas
│   ├── scripts/            # CLI utilities (e.g. create admin)
│   ├── services/           # Business logic
│   ├── utils/              # Shared utilities
│   ├── config.py           # Settings from environment
│   ├── main.py             # App factory and entrypoint
│   └── patches.py          # Import-time compatibility patches
├── tests/                  # Mirrors src/ layout
├── docker-compose.yml
├── pyproject.toml
├── Taskfile.yml
└── .env_default            # Environment variable template
```

## Prerequisites

- Python **3.13** (supported range: `>=3.13,<3.15` per `pyproject.toml`)
- [Poetry](https://python-poetry.org/docs/#installation)
- [Task](https://taskfile.dev/installation/) (optional, recommended)
- Docker & Docker Compose (optional, recommended for Postgres)

## Local development

### 1. Clone and install dependencies

```bash
git clone <repository-url>
cd mojna-landing-be
poetry install
```

This installs runtime and dev dependencies (Ruff, mypy, pytest, etc.).

### 2. Configure environment

Copy the template and adjust values:

```bash
cp .env_default .env
```

Required variables:

| Variable | Description |
|----------|-------------|
| `DATABASE_URL` | PostgreSQL connection string (`postgresql+asyncpg://...`) |
| `ADMIN_SESSION_SECRET` | Secret key for admin session cookies (use a long random string) |

Optional variables:

| Variable | Description |
|----------|-------------|
| `TELEGRAM_BOT_TOKEN` | Bot token from [@BotFather](https://t.me/BotFather) |
| `TELEGRAM_CHAT_ID` | Target chat/channel ID for notifications |
| `UVICORN_HOST` | Bind host (default `0.0.0.0`) |
| `UVICORN_PORT` | Bind port (default `8000`) |
| `UVICORN_RELOAD` | Enable reload when using `python -m src.main` |
| `UVICORN_WORKERS` | Worker count for production-style runs |
| `UVICORN_TIMEOUT` | Keep-alive timeout in seconds |

If Telegram variables are unset, the API still succeeds; notifications are skipped.

### 3. Start PostgreSQL

**Option A — Docker (recommended)**

```bash
docker compose up -d postgres
```

**Option B — local PostgreSQL**

Use any Postgres instance and set `DATABASE_URL` in `.env` accordingly.

### 4. Run migrations

```bash
task db-migrate
# or: poetry run alembic upgrade head
```

### 5. Create an admin user

```bash
poetry run python -m src.scripts.create_admin --username admin
```

You will be prompted for a password (minimum 8 characters). Use `--no-superuser` to create a non-superuser account.

### 6. Start the development server

```bash
task run
# or: poetry run fastapi dev
```

The server runs at [http://127.0.0.1:8000](http://127.0.0.1:8000).

| URL | Description |
|-----|-------------|
| [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs) | Swagger API docs |
| [http://127.0.0.1:8000/admin](http://127.0.0.1:8000/admin) | Admin panel (login required) |

Alternative run commands:

```bash
# uvicorn directly
poetry run uvicorn src.main:app --reload --host 127.0.0.1 --port 8000

# via main() (uses UVICORN_* from .env)
poetry run python -m src.main
```

## Public API

All routes are under the `/api` prefix.

### `POST /api/submissions`

Creates a form submission and optionally sends a Telegram notification.

Request body:

| Field | Type | Description |
|-------|------|-------------|
| `email` | string | Valid email address |
| `short_name` | string | Contact name (1–255 chars) |
| `desired_meet_dates` | array of dates | At least one date (`YYYY-MM-DD`) |
| `description` | string | Message body |

Returns `201 Created` with the created submission.

### `POST /api/tracking/calendly-click`

Logs a Calendly button click. If `link_id` is provided, it must match an existing referral link in the admin panel; otherwise returns `404`.

Request body:

| Field | Type | Description |
|-------|------|-------------|
| `link_id` | string \| null | Referral link identifier |
| `context` | object | Optional extra metadata (additional fields are allowed) |

Returns `200 OK` with `event_id` and `notified` (whether Telegram delivery was attempted successfully).

## Run with Docker Compose

Starts both PostgreSQL and the API. Migrations run automatically on container start.

```bash
task docker-run
# or: docker compose up -d --build
```

Create the first admin user inside the container:

```bash
docker compose exec api python -m src.scripts.create_admin --username admin
```

View logs:

```bash
docker compose logs -f api
```

Stop services:

```bash
docker compose down
```

## Database migrations

Generate a new migration after model changes:

```bash
poetry run alembic revision --autogenerate -m "describe your change"
poetry run alembic upgrade head
```

## Development tools

### Task commands

With [Task](https://taskfile.dev/) installed:

| Task | Command |
|------|---------|
| `task ruff` | Run Ruff linter |
| `task ruff-fix` | Auto-fix lint issues and format code |
| `task mypy` | Run mypy on `src` and `migrations` |
| `task test` | Run pytest with coverage report |
| `task run` | Start FastAPI dev server |
| `task db-migrate` | Apply Alembic migrations |
| `task docker-run` | Start Postgres + API via Docker Compose |

### Poetry equivalents

```bash
# lint
poetry run ruff check .

# format
poetry run ruff format .

# lint with auto-fix, then format
poetry run ruff check --fix . && poetry run ruff format .

# type checking
poetry run mypy src migrations

# tests with coverage (minimum 80% on src/, admin omitted)
poetry run pytest --cov=src --cov-report=term-missing
```

Tests mirror the application layout (`tests/api/`, `tests/services/`, `tests/repositories/`, `tests/utils/`) and use class-based cases with shared factories in `tests/factories.py` and helpers in `tests/support/`. The test suite uses mocked DB sessions and does not require a running Postgres instance.

## CI/CD

GitHub Actions workflow [`.github/workflows/ci.yml`](.github/workflows/ci.yml) runs on:

- **Pull requests** targeting `main` — quality gate before merge
- **Pushes** to `main` — verification after merge

The job **Lint, type-check, and test** runs, in order:

1. `poetry run ruff check .`
2. `poetry run mypy src migrations`
3. `poetry run pytest --cov=src --cov-report=term-missing`

CI sets placeholder `DATABASE_URL` and `ADMIN_SESSION_SECRET` env vars so settings can load without a `.env` file.

To require CI before merging, enable branch protection on `main` in GitHub (**Settings → Branches**) and select the **Lint, type-check, and test** status check.

## Environment reference

See [.env_default](.env_default) for the full template.

**Local Postgres (Docker Compose postgres service on host port):**

```env
DATABASE_URL='postgresql+asyncpg://mojna:mojna@localhost:5432/mojna'
```

**Docker Compose API service** uses `postgres` as the database hostname:

```env
DATABASE_URL='postgresql+asyncpg://mojna:mojna@postgres:5432/mojna'
```
