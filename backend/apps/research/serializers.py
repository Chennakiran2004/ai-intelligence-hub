
from rest_framework import serializers

from .models import ResearchReport


class ResearchReportSerializer(serializers.ModelSerializer):
    class Meta:
        model = ResearchReport
        fields = "__all__"
        read_only_fields = (
            "id",
            "user",
            "title",
            "summary",
            "key_findings",
            "sources",
            "full_report",
            "status",
            "created_at",
            "updated_at",
        )


class ResearchRequestSerializer(serializers.Serializer):
    topic = serializers.CharField(
        max_length=500,
        required=True,
        trim_whitespace=True
    )

    def validate_topic(self, value):
        if not value.strip():
            raise serializers.ValidationError(
                "Research topic cannot be empty."
            )
        return value
