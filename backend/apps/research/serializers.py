from rest_framework import serializers

from .models import ResearchReport


class ResearchReportSerializer(serializers.ModelSerializer):
    class Meta:
        model = ResearchReport
        fields = [
            "id", "topic", "title", "summary", "key_findings", "sources", "full_report",
            "images", "fact_check", "mode", "status", "created_at",
        ]
        read_only_fields = fields


class ResearchListSerializer(serializers.ModelSerializer):

    class Meta:
        model = ResearchReport
        fields = ["id", "topic", "title", "summary", "images", "mode", "created_at"]
        read_only_fields = fields


class ResearchRequestSerializer(serializers.Serializer):
    topic = serializers.CharField(max_length=500, required=True, trim_whitespace=True)
