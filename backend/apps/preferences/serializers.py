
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
        read_only_fields = [
            "id",
            "created_at",
            "updated_at",
        ]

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

        # Remove whitespace and duplicate topics
        topics = list(dict.fromkeys(
            topic.strip() for topic in value
        ))

        # Check whether topics are supported
        invalid_topics = [
            topic for topic in topics
            if topic not in AVAILABLE_TOPICS
        ]

        if invalid_topics:
            raise serializers.ValidationError({
                "invalid_topics": invalid_topics,
                "available_topics": AVAILABLE_TOPICS,
            })

        return topics


class AvailableTopicsSerializer(serializers.Serializer):

    topics = serializers.ListField(
        child=serializers.CharField(),
        default=AVAILABLE_TOPICS
    )
