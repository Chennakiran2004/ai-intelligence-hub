
from rest_framework import generics, status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import ResearchReport
from .serializers import (
    ResearchReportSerializer,
    ResearchRequestSerializer,
)
from .models import ResearchJob
from .tasks import generate_research_task
from apps.jobs.models import GenerationJob
from django.db import transaction
from apps.jobs.dispatch import dispatch_generation


class ResearchListView(generics.ListAPIView):
    serializer_class = ResearchReportSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return ResearchReport.objects.filter(
            user=self.request.user
        )


class ResearchDetailView(generics.RetrieveAPIView):
    serializer_class = ResearchReportSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return ResearchReport.objects.filter(
            user=self.request.user
        )


class GenerateResearchView(APIView):
    permission_classes = [IsAuthenticated]
    throttle_scope = "generation"

    def post(self, request):

        serializer = ResearchRequestSerializer(
            data=request.data
        )

        serializer.is_valid(raise_exception=True)

        topic = serializer.validated_data["topic"]

        try:
            with transaction.atomic():
                job = ResearchJob.objects.create(user=request.user, topic=topic)
                tracking_job = GenerationJob.objects.create(user=request.user, job_type=GenerationJob.Type.RESEARCH, input_data={"topic": topic})
                transaction.on_commit(lambda: dispatch_generation(generate_research_task, (job.pk, request.user.pk, topic, str(tracking_job.pk)), tracking_job))
        except Exception:
            import logging
            logging.getLogger(__name__).exception("Could not enqueue research job %s", job.pk)
            job.status = "failed"
            job.error = "Could not queue research generation. Please try again later."
            job.save(update_fields=["status", "error", "updated_at"])
            tracking_job.status = GenerationJob.Status.FAILED
            tracking_job.error_message = job.error
            tracking_job.save(update_fields=["status", "error_message", "updated_at"])
            return Response({"error": job.error}, status=status.HTTP_503_SERVICE_UNAVAILABLE)
        return Response({"message": "Research generation queued.", "job_id": tracking_job.pk, "status": tracking_job.status}, status=status.HTTP_202_ACCEPTED)
