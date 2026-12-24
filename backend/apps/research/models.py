from django.conf import settings
from django.db import models


class ResearchReport(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="research_reports"
    )

    topic = models.CharField(max_length=500)

    title = models.CharField(max_length=500, blank=True)
    summary = models.TextField(blank=True)

    key_findings = models.JSONField(
        default=list,
        blank=True
    )

    sources = models.JSONField(
        default=list,
        blank=True
    )

    full_report = models.TextField(blank=True)

    images = models.JSONField(default=list, blank=True)
    fact_check = models.JSONField(default=list, blank=True)
    mode = models.CharField(max_length=10, default="deep")

    status = models.CharField(
        max_length=30,
        default="completed"
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.topic} - {self.user.username}"


class ResearchJob(models.Model):
    STATUS_CHOICES = [(value, value.title()) for value in ("queued", "running", "completed", "failed")]

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="research_jobs")
    topic = models.CharField(max_length=500)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="queued")
    error = models.TextField(blank=True)
    report = models.ForeignKey(ResearchReport, null=True, blank=True, on_delete=models.SET_NULL, related_name="generation_jobs")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
