import logging

logger = logging.getLogger(__name__)


def dispatch_generation(task, args, tracking_job):
    try:
        result = task.apply_async(args=args)
    except Exception:
        logger.exception("Could not enqueue generation job %s", tracking_job.pk)
        tracking_job.status = tracking_job.Status.FAILED
        tracking_job.error_message = "Could not queue generation. Please try again later."
        tracking_job.save(update_fields=["status", "error_message", "updated_at"])
        raise
    tracking_job.celery_task_id = result.id
    tracking_job.save(update_fields=["celery_task_id", "updated_at"])
