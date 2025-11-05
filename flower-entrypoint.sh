#!/bin/bash

# Wait for Redis
until nc -z redis 6379; do
    echo "Redis is unavailable - sleeping 1s"
    sleep 1
done

echo "Starting Flower..."
exec celery -A app.tasks.celery_app flower --port=5555 --basic_auth=admin:admin123