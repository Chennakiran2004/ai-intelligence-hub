
from django.conf import settings
from django.db import models
from django.utils import timezone


class NewsArticle(models.Model):
    title = models.CharField(max_length=500)
    url = models.URLField(unique=True)
    topic = models.CharField(max_length=255)

    content = models.TextField(blank=True)
    summary = models.TextField(blank=True)
    key_takeaway = models.TextField(blank=True)

    relevance_score = models.FloatField(default=0)
    relevance_reason = models.TextField(blank=True)

    verification_status = models.CharField(
        max_length=50,
        default="pending"
    )

    fact_check = models.JSONField(default=list, blank=True)

    published_at = models.DateTimeField(
        null=True,
        blank=True
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.title


class DailyDigest(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="daily_digests"
    )

    digest_date = models.DateField(default=timezone.localdate)
    topics = models.JSONField(default=list)
    content = models.TextField()

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["user", "digest_date"],
                name="unique_user_daily_digest"
            )
        ]
        ordering = ["-digest_date"]

    def __str__(self):
        return f"{self.user.username} - {self.digest_date}"
