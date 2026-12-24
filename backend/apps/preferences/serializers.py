from rest_framework import serializers

from .models import UserPreference
from .constants import AVAILABLE_TOPICS, MAX_TOPICS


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

        known = {topic.lower(): topic for topic in AVAILABLE_TOPICS}
        topics = {}
        for topic in value:
            name = " ".join(topic.split())
            if len(name) > 40:
                raise serializers.ValidationError("A topic can be at most 40 characters.")
            topics.setdefault(name.lower(), known.get(name.lower(), name))

        if len(topics) > MAX_TOPICS:
            raise serializers.ValidationError(f"Choose at most {MAX_TOPICS} topics.")

        return list(topics.values())


class AvailableTopicsSerializer(serializers.Serializer):

    topics = serializers.ListField(
        child=serializers.CharField(),
        default=AVAILABLE_TOPICS
    )
