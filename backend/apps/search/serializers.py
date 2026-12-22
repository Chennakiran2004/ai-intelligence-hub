from rest_framework import serializers


class SemanticSearchSerializer(serializers.Serializer):
    query = serializers.CharField(max_length=2000, trim_whitespace=True)
    limit = serializers.IntegerField(min_value=1, max_value=50, default=10)

    def validate_query(self, value):
        if not value.strip():
            raise serializers.ValidationError("Query cannot be empty.")
        return value
