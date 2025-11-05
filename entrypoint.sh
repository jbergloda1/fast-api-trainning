#!/usr/bin/env bash
set -e

# Run database migrations
echo "Running alembic migrations..."
# Wait for database to be ready before running migrations
DB_HOST=${POSTGRES_HOST:-db}
DB_PORT=${POSTGRES_PORT:-5432}
echo "Waiting for database at $DB_HOST:$DB_PORT to be ready..."
until pg_isready -h "$DB_HOST" -p "$DB_PORT" >/dev/null 2>&1; do
	echo "Postgres is unavailable - sleeping 1s"
	sleep 1
done

echo "Database is ready, running alembic migrations..."
alembic upgrade head

# Create the first superuser (idempotent)
echo "Creating superuser if not exists..."
python -u /app/app/core/create_superuser.py || true

echo "Starting uvicorn..."
exec uvicorn app.main:app --host 0.0.0.0 --port 8000
