#!/bin/bash

# Wait for Redis
until nc -z redis 6379; do
    echo "Redis is unavailable - sleeping 1s"
    sleep 1
done

echo "Starting Celery worker..."
celery -A app.tasks.celery_app worker --loglevel=info