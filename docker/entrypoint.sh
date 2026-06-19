#!/bin/sh
set -e

alembic upgrade head

exec uvicorn src.main:app \
  --host "${UVICORN_HOST:-0.0.0.0}" \
  --port "${UVICORN_PORT:-8000}" \
  --timeout-keep-alive "${UVICORN_TIMEOUT:-30}"
