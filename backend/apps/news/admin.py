
from django.contrib import admin
from .models import NewsArticle


@admin.register(NewsArticle)
class NewsArticleAdmin(admin.ModelAdmin):
    list_display = (
        "title",
        "topic",
        "relevance_score",
        "verification_status",
        "created_at",
    )

    list_filter = (
        "topic",
        "verification_status",
        "created_at",
    )

    search_fields = (
        "title",
        "topic",
        "url",
    )

    ordering = ("-created_at",)
