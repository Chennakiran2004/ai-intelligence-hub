
from rest_framework import serializers

from .models import NewsArticle, DailyDigest


class NewsArticleSerializer(serializers.ModelSerializer):
    class Meta:
        model = NewsArticle
        fields = "__all__"
        read_only_fields = (
            "id",
            "created_at",
            "updated_at",
        )


class DailyDigestSerializer(serializers.ModelSerializer):
    class Meta:
        model = DailyDigest
        fields = [
            "id",
            "digest_date",
            "topics",
            "content",
            "created_at",
        ]
        read_only_fields = [
            "id",
            "digest_date",
            "topics",
            "content",
            "created_at",
        ]
