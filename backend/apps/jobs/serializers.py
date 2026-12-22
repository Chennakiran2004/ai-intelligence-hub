from rest_framework import serializers

from .models import GenerationJob


class GenerationJobSerializer(serializers.ModelSerializer):
    result_url = serializers.SerializerMethodField()

    class Meta:
        model = GenerationJob
        fields = ["id", "job_type", "status", "created_at", "started_at", "completed_at", "error_message", "result_id", "result_url"]

    def get_result_url(self, obj):
        if obj.status != GenerationJob.Status.COMPLETED or not obj.result_id:
            return None
        return f"/api/research/{obj.result_id}/" if obj.job_type == GenerationJob.Type.RESEARCH else "/api/news/digest/"
