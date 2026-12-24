import logging

from celery import shared_task
from django.db import transaction
from django.utils import timezone

from apps.notifications.models import Notification

from .ai_service import generate_research_report, validate_research_result
from .models import ResearchJob, ResearchReport
from apps.jobs.models import GenerationJob

logger = logging.getLogger(__name__)


def is_transient_generation_error(exc):
    current = exc
    while current:
        if isinstance(current, (ConnectionError, TimeoutError)):
            return True
        try:
            import httpx
            if isinstance(current, (httpx.NetworkError, httpx.TimeoutException)):
                return True
            if isinstance(current, httpx.HTTPStatusError) and (current.response.status_code == 429 or current.response.status_code >= 500):
                return True
        except ImportError:
            pass
        try:
            import requests
            if isinstance(current, (requests.ConnectionError, requests.Timeout)):
                return True
            if isinstance(current, requests.HTTPError) and current.response is not None and (current.response.status_code == 429 or current.response.status_code >= 500):
                return True
        except ImportError:
            pass
        try:
            from openai import APIConnectionError, APITimeoutError, RateLimitError
            if isinstance(current, (APIConnectionError, APITimeoutError, RateLimitError)):
                return True
        except ImportError:
            pass
        current = current.__cause__ or current.__context__
    return False


def index_report(report):
    try:
        from apps.search.semantic import upsert_document

        upsert_document(f"research-{report.pk}", "\n".join([report.title, report.summary, report.full_report]), {"user_id": str(report.user_id), "visibility": "private", "kind": "research", "record_id": str(report.pk), "topic": report.topic})
    except Exception:
        logger.exception("Could not index research report %s", report.pk)


@shared_task(bind=True, max_retries=3, default_retry_delay=5, soft_time_limit=900, time_limit=960)
def generate_research_task(self, job_id, user_id, topic, tracking_job_id=None):
    job = ResearchJob.objects.get(pk=job_id, user_id=user_id)
    tracking = GenerationJob.objects.filter(pk=tracking_job_id, user_id=user_id).first() if tracking_job_id else None
    if job.status == "completed":
        if tracking and job.report_id:
            tracking.status, tracking.result_id = GenerationJob.Status.COMPLETED, str(job.report_id)
            tracking.completed_at = tracking.completed_at or timezone.now()
            tracking.save(update_fields=["status", "result_id", "completed_at", "updated_at"])
        if job.report_id:
            Notification.objects.get_or_create(user=job.user, related_key=f"job:{tracking.pk if tracking else job.pk}:completed", defaults={"kind": "research_ready", "title": "Your research report is ready", "message": f"The report for ‘{topic}’ is ready.", "link": f"/app/answer/{job.report_id}"})
        return {"job_id": str(tracking.pk) if tracking else job.pk, "status": "completed", "report_id": job.report_id}
    if job.report_id:
        job.status = "completed"
        job.save(update_fields=["status", "updated_at"])
        if tracking:
            tracking.status, tracking.result_id = GenerationJob.Status.COMPLETED, str(job.report_id)
            tracking.completed_at = tracking.completed_at or timezone.now()
            tracking.save(update_fields=["status", "result_id", "completed_at", "updated_at"])
        Notification.objects.get_or_create(user=job.user, related_key=f"job:{tracking.pk if tracking else job.pk}:completed", defaults={"kind": "research_ready", "title": "Your research report is ready", "message": f"The report for ‘{topic}’ is ready.", "link": f"/app/answer/{job.report_id}"})
        return {"job_id": str(tracking.pk) if tracking else job.pk, "status": "completed", "report_id": job.report_id}
    job.status = "running"
    job.save(update_fields=["status", "updated_at"])
    if tracking:
        tracking.status, tracking.started_at = GenerationJob.Status.RUNNING, tracking.started_at or timezone.now()
        tracking.save(update_fields=["status", "started_at", "updated_at"])
    try:
        result = generate_research_report(topic)
        validate_research_result(result)
        final_report = result.get("final_report", "")
        if not isinstance(final_report, str) or not final_report.strip():
            raise ValueError("AI workflow returned an empty report")
        sources = result.get("technical_sources", []) + result.get("industry_sources", []) + result.get("additional_sources", [])
        unique_sources = {source["url"]: source for source in sources if isinstance(source, dict) and source.get("url")}
        with transaction.atomic():
            report = ResearchReport.objects.create(
                user=job.user, topic=topic, title=topic[:500],
                summary=result.get("summary", ""),
                key_findings=result.get("key_points") or result.get("research_claims", []),
                sources=[{k: s.get(k) for k in ("title", "url")} for s in unique_sources.values()],
                full_report=final_report,
                images=result.get("images", []),
                fact_check=result.get("claim_checks", []),
                status="completed",
            )
            job.status, job.report = "completed", report
            job.save(update_fields=["status", "report", "updated_at"])
        index_report(report)
        if tracking:
            tracking.status, tracking.result_id, tracking.completed_at = GenerationJob.Status.COMPLETED, str(report.pk), timezone.now()
            tracking.save(update_fields=["status", "result_id", "completed_at", "updated_at"])
        Notification.objects.get_or_create(user=job.user, related_key=f"job:{tracking.pk if tracking else job.pk}:completed", defaults={"kind": "research_ready", "title": "Your research report is ready", "message": f"The report for ‘{topic}’ is ready.", "link": f"/app/answer/{report.pk}"})
        return {"job_id": str(tracking.pk) if tracking else job.pk, "status": job.status, "report_id": report.pk}
    except Exception as exc:
        logger.exception("Research generation failed for job %s", job.pk)
        if is_transient_generation_error(exc) and self.request.retries < self.max_retries:
            job.status = "queued"
            job.save(update_fields=["status", "updated_at"])
            if tracking:
                tracking.status = GenerationJob.Status.QUEUED
                tracking.save(update_fields=["status", "updated_at"])
            raise self.retry(exc=exc, countdown=2 ** self.request.retries + 1)
        job.status, job.error = "failed", "Research generation failed. Please try again later."
        job.save(update_fields=["status", "error", "updated_at"])
        if tracking:
            tracking.status, tracking.error_message, tracking.completed_at = GenerationJob.Status.FAILED, job.error, timezone.now()
            tracking.save(update_fields=["status", "error_message", "completed_at", "updated_at"])
        Notification.objects.get_or_create(user=job.user, related_key=f"job:{tracking.pk if tracking else job.pk}:failed", defaults={"kind": "research_failed", "title": "Research generation failed", "message": f"We could not generate the report for ‘{topic}’. Please try again.", "link": "/app/ask"})
        raise
