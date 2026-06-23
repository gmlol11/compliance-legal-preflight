#!/bin/sh
set -e

echo "[entrypoint] waiting for database..."
python -m app.core.wait_for_db

echo "[entrypoint] running migrations..."
alembic upgrade head

echo "[entrypoint] starting API server..."
exec uvicorn app.main:app --host 0.0.0.0 --port 8000
