import logging
import uuid
from concurrent.futures import ThreadPoolExecutor
from datetime import timedelta

from django.conf import settings
from django.db import close_old_connections
from django.utils import timezone

logger = logging.getLogger(__name__)

_executor = ThreadPoolExecutor(max_workers=2, thread_name_prefix="generation")


def _run(task, args, task_id):
    close_old_connections()
    try:
        task.apply(args=args, task_id=task_id)
    except Exception:
        logger.exception("Background generation task %s crashed", task_id)
    finally:
        close_old_connections()


def dispatch_generation(task, args, tracking_job):
    runner = settings.JOB_RUNNER
    try:
        if runner == "celery":
            task_id = task.apply_async(args=args).id
        else:
            task_id = str(uuid.uuid4())
        tracking_job.celery_task_id = task_id
        tracking_job.save(update_fields=["celery_task_id", "updated_at"])
        if runner == "inline":
            _run(task, args, task_id)
        elif runner != "celery":
            _executor.submit(_run, task, args, task_id)
    except Exception:
        logger.exception("Could not enqueue generation job %s", tracking_job.pk)
        tracking_job.status = tracking_job.Status.FAILED
        tracking_job.error_message = "Could not queue generation. Please try again later."
        tracking_job.save(update_fields=["status", "error_message", "updated_at"])
        raise


def expire_stale_jobs(user=None):
    from apps.news.models import NewsGenerationJob
    from apps.research.models import ResearchJob

    from .models import GenerationJob

    cutoff = timezone.now() - timedelta(minutes=settings.JOB_STALE_MINUTES)
    message = "Generation was interrupted. Please try again."
    scope = {"user": user} if user else {}
    for model, error_field in ((GenerationJob, "error_message"), (NewsGenerationJob, "error"), (ResearchJob, "error")):
        model.objects.filter(status__in=["queued", "running"], updated_at__lt=cutoff, **scope).update(
            status="failed", updated_at=timezone.now(), **{error_field: message}
        )
