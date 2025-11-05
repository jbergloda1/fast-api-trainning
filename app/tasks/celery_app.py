from celery import Celery
from app.core.config import settings

celery_app = Celery(
    "worker",
    broker=f"redis://{settings.REDIS_HOST}:{settings.REDIS_PORT}/0",
    backend=f"redis://{settings.REDIS_HOST}:{settings.REDIS_PORT}/0"
)

celery_app.conf.task_routes = {
    "app.tasks.product_tasks.*": "main-queue",
    "app.tasks.user_tasks.*": "main-queue"
}

# Import the tasks to ensure they are registered with Celery
import app.tasks.product_tasks  # noqa