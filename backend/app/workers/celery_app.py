from celery import Celery
from app.config import settings

celery_app = Celery(
    "dental",
    broker=settings.redis_url,
    backend=settings.redis_url,
    include=["app.workers.reminder_jobs"],
)
celery_app.conf.task_always_eager = True  # Run in process for local dev (no worker needed)
