# Mojna Landing Backend

Backend API for the Mojna landing page. It serves public content (portfolio cases, statistics, form submissions) and provides a protected admin panel for content management and marketing analytics.

## Features

- **Portfolio cases** — title, description, and image URLs
- **Public statistics** — hero and “why choose us” counters
- **Form submissions** — contact form data from the landing page
- **Referral tracking** — custom referral links with event logging
- **Admin panel** — Django-style dashboard at `/admin` with authentication

## Tech stack

- [FastAPI](https://fastapi.tiangolo.com/) — async API
- [SQLAlchemy 2](https://www.sqlalchemy.org/) + [asyncpg](https://github.com/MagicStack/asyncpg) — async PostgreSQL
- [Alembic](https://alembic.sqlalchemy.org/) — database migrations
- [Starlette Admin](https://jowilf.github.io/starlette-admin/) — admin UI
- [Poetry](https://python-poetry.org/) — dependency management
- [Docker Compose](https://docs.docker.com/compose/) — local Postgres and API

## Project structure

```text
mojna-landing-be/
├── docker/                 # Docker image and entrypoint
├── migrations/             # Alembic migrations
├── src/
│   ├── admin/              # Admin panel views and auth
│   ├── api/                # Public API routes
│   ├── models/             # SQLAlchemy models
│   ├── scripts/            # CLI utilities (e.g. create admin)
│   ├── config.py           # Settings from environment
│   └── main.py             # App factory and entrypoint
├── docker-compose.yml
├── pyproject.toml
└── .env_default            # Environment variable template
```

## Prerequisites

- Python 3.13+
- [Poetry](https://python-poetry.org/docs/#installation)
- Docker & Docker Compose (optional, recommended for Postgres)

## Local development

### 1. Clone and install dependencies

```bash
git clone <repository-url>
cd mojna-landing-be
poetry install --with dev
```

### 2. Configure environment

Copy the example env file and adjust values if needed:

```bash
cp .env_default .env
```

Required variables:

| Variable | Description |
|----------|-------------|
| `DATABASE_URL` | PostgreSQL connection string (`postgresql+asyncpg://...`) |
| `ADMIN_SESSION_SECRET` | Secret key for admin session cookies |

### 3. Start PostgreSQL

**Option A — Docker (recommended)**

```bash
docker compose up -d postgres
```

**Option B — local PostgreSQL**

Use any Postgres instance and set `DATABASE_URL` in `.env` accordingly.

### 4. Run migrations

```bash
poetry run alembic upgrade head
```

### 5. Create an admin user

```bash
poetry run python -m src.scripts.create_admin --username admin
```

### 6. Start the development server

```bash
poetry run fastapi dev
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

# via main()
poetry run python -m src.main
```

## Run with Docker Compose

Starts both PostgreSQL and the API. Migrations run automatically on container start.

```bash
docker compose up -d --build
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

This project uses [Ruff](https://docs.astral.sh/ruff/) for linting, formatting, and import sorting, and [mypy](https://mypy-lang.org/) for static type checking.

```bash
# lint
poetry run ruff check .

# format
poetry run ruff format .

# lint with auto-fix, then format
poetry run ruff check --fix . && poetry run ruff format .

# type checking
poetry run mypy src migrations
```

## Environment reference

See [.env_default](.env_default) for all supported variables.

**Local Postgres (Docker):**

```env
DATABASE_URL='postgresql+asyncpg://mojna:mojna@localhost:5432/mojna'
```

**Docker Compose API service** uses `postgres` as the database host automatically.
