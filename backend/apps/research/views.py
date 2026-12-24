import logging

from django.db import transaction
from rest_framework import generics, status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.jobs.dispatch import dispatch_generation, expire_stale_jobs
from apps.jobs.models import GenerationJob

from .ai_service import generate_quick_answer
from .models import ResearchJob, ResearchReport
from .serializers import ResearchListSerializer, ResearchReportSerializer, ResearchRequestSerializer
from .tasks import generate_research_task, index_report

logger = logging.getLogger(__name__)


class ResearchListView(generics.ListAPIView):
    serializer_class = ResearchListSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return ResearchReport.objects.filter(user=self.request.user).defer("full_report", "sources")[:20]


class ResearchDetailView(generics.RetrieveAPIView):
    serializer_class = ResearchReportSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return ResearchReport.objects.filter(user=self.request.user)


class QuickAnswerView(APIView):

    permission_classes = [IsAuthenticated]
    throttle_scope = "generation"

    def post(self, request):
        serializer = ResearchRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        topic = serializer.validated_data["topic"]
        try:
            answer = generate_quick_answer(topic)
        except Exception:
            logger.exception("Quick answer failed")
            return Response(
                {"error": "Could not get an answer right now. Please try again."},
                status=status.HTTP_503_SERVICE_UNAVAILABLE,
            )
        report = ResearchReport.objects.create(user=request.user, topic=topic, title=topic[:500], mode="quick", **answer)
        index_report(report)
        return Response(ResearchReportSerializer(report).data, status=status.HTTP_201_CREATED)


class GenerateResearchView(APIView):
    permission_classes = [IsAuthenticated]
    throttle_scope = "generation"

    def post(self, request):
        serializer = ResearchRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        topic = serializer.validated_data["topic"]
        expire_stale_jobs(request.user)

        job = tracking_job = None
        try:
            with transaction.atomic():
                job = ResearchJob.objects.create(user=request.user, topic=topic)
                tracking_job = GenerationJob.objects.create(user=request.user, job_type=GenerationJob.Type.RESEARCH, input_data={"topic": topic})
                transaction.on_commit(lambda: dispatch_generation(generate_research_task, (job.pk, request.user.pk, topic, str(tracking_job.pk)), tracking_job))
        except Exception:
            logger.exception("Could not enqueue a research job")
            for item, field in ((job, "error"), (tracking_job, "error_message")):
                if item and item.pk:
                    type(item).objects.filter(pk=item.pk).update(status="failed", **{field: "Could not queue research."})
            return Response({"error": "Could not start research. Please try again later."}, status=status.HTTP_503_SERVICE_UNAVAILABLE)
        return Response({"message": "Research generation queued.", "job_id": tracking_job.pk, "status": "queued"}, status=status.HTTP_202_ACCEPTED)
