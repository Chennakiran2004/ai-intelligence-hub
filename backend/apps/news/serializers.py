from rest_framework import serializers

from .models import DailyDigest, NewsArticle


class NewsArticleSerializer(serializers.ModelSerializer):
    saved = serializers.SerializerMethodField()

    class Meta:
        model = NewsArticle
        fields = [
            "id", "title", "url", "topic", "image_url", "summary", "key_takeaway",
            "verification_status", "fact_check", "source_credibility",
            "published_at", "created_at", "saved",
        ]

    def get_saved(self, obj):
        return bool(getattr(obj, "is_saved", False))


class DailyDigestSerializer(serializers.ModelSerializer):
    class Meta:
        model = DailyDigest
        fields = ["id", "digest_date", "topics", "content", "created_at"]
        read_only_fields = fields
