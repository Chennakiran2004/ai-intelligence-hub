import uuid

from django.conf import settings
from django.db import models


class GenerationJob(models.Model):
    class Type(models.TextChoices):
        NEWS = "news", "News"
        RESEARCH = "research", "Research"

    class Status(models.TextChoices):
        QUEUED = "queued", "Queued"
        RUNNING = "running", "Running"
        COMPLETED = "completed", "Completed"
        FAILED = "failed", "Failed"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="generation_jobs")
    job_type = models.CharField(max_length=20, choices=Type.choices)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.QUEUED)
    input_data = models.JSONField(default=dict)
    result_id = models.CharField(max_length=100, blank=True)
    celery_task_id = models.CharField(max_length=100, blank=True)
    error_message = models.CharField(max_length=300, blank=True)
    started_at = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        indexes = [
            models.Index(fields=["user", "status", "created_at"], name="jobs_user_status_created_idx"),
            models.Index(fields=["job_type", "status"], name="jobs_type_status_idx"),
        ]
