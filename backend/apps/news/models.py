from django.conf import settings
from django.db import models
from django.utils import timezone


class NewsArticle(models.Model):
    title = models.CharField(max_length=500)
    url = models.URLField(max_length=1000, unique=True)
    topic = models.CharField(max_length=255)

    image_url = models.URLField(max_length=1000, blank=True)
    content = models.TextField(blank=True)
    summary = models.TextField(blank=True)
    key_takeaway = models.TextField(blank=True)

    relevance_score = models.FloatField(default=0)
    relevance_reason = models.TextField(blank=True)

    verification_status = models.CharField(
        max_length=50,
        default="pending"
    )

    fact_check = models.JSONField(
        default=list,
        blank=True
    )

    source_credibility = models.JSONField(
        default=dict,
        blank=True
    )

    published_at = models.DateTimeField(
        null=True,
        blank=True
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.title


class ArticleTopic(models.Model):

    article = models.ForeignKey(NewsArticle, on_delete=models.CASCADE, related_name="topic_links")
    topic = models.CharField(max_length=255, db_index=True)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["article", "topic"], name="unique_article_topic")]


class SavedArticle(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="saved_articles")
    article = models.ForeignKey(NewsArticle, on_delete=models.CASCADE, related_name="saves")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        constraints = [models.UniqueConstraint(fields=["user", "article"], name="unique_saved_article")]


class DailyDigest(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="daily_digests"
    )

    digest_date = models.DateField(
        default=timezone.localdate
    )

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


class NewsGenerationJob(models.Model):
    STATUS_CHOICES = [(value, value.title()) for value in ("queued", "running", "completed", "failed")]

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="news_jobs")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="queued")
    error = models.TextField(blank=True)
    digest = models.ForeignKey(DailyDigest, null=True, blank=True, on_delete=models.SET_NULL, related_name="generation_jobs")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
