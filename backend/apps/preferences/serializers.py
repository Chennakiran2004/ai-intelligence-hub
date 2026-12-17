
from rest_framework import serializers
from .models import UserPreference
from .constants import AVAILABLE_TOPICS


class UserPreferenceSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserPreference
        fields = [
            "id",
            "topics",
            "daily_digest_enabled",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]

    def validate_topics(self, value):
        if not isinstance(value, list):
            raise serializers.ValidationError(
                "Topics must be a list."
            )

        if not all(
            isinstance(topic, str) and topic.strip()
            for topic in value
        ):
            raise serializers.ValidationError(
                "Every topic must be a non-empty string."
            )

        return list(dict.fromkeys(
            topic.strip() for topic in value
        ))

class AvailableTopicsSerializer(serializers.Serializer):

    topics = serializers.ListField(
        child = serializers.CharField(),
        default = AVAILABLE_TOPICS   
    )