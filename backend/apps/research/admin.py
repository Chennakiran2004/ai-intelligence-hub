
from django.contrib import admin

from .models import ResearchReport


@admin.register(ResearchReport)
class ResearchReportAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "topic",
        "user",
        "status",
        "created_at",
    )

    list_filter = ("status", "created_at")
    search_fields = ("topic", "title", "user__username")
    readonly_fields = ("created_at", "updated_at")
