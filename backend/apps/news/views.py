
from rest_framework import generics, status
from rest_framework.permissions import IsAuthenticated
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.filters import SearchFilter

from apps.preferences.models import UserPreference

from .models import NewsArticle, DailyDigest
from .serializers import NewsArticleSerializer, DailyDigestSerializer
from .models import NewsGenerationJob
from .tasks import generate_news_task
from .pagination import NewsPagination
from apps.jobs.models import GenerationJob
from django.db import transaction
from apps.jobs.dispatch import dispatch_generation


class NewsListView(generics.ListAPIView):
    serializer_class = NewsArticleSerializer
    permission_classes = [IsAuthenticated]
    pagination_class = NewsPagination

    # Enable keyword search
    filter_backends = [SearchFilter]
    search_fields = [
        "title",
        "content",
        "summary",
        "key_takeaway",
    ]

    def get_queryset(self):
        user = self.request.user

        try:
            selected_topics = user.preferences.topics
        except UserPreference.DoesNotExist:
            selected_topics = []

        if not selected_topics:
            return NewsArticle.objects.none()

        queryset = NewsArticle.objects.filter(
            topic__in=selected_topics
        )

        # Optional topic filtering
        topic = self.request.query_params.get("topic")

        if topic:
            if topic not in selected_topics:
                return NewsArticle.objects.none()

            queryset = queryset.filter(topic=topic)

        return queryset.order_by("-created_at")


class DailyDigestView(generics.ListAPIView):
    serializer_class = DailyDigestSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return DailyDigest.objects.filter(
            user=self.request.user
        ).order_by("-digest_date")


class GenerateDailyNewsView(APIView):
    permission_classes = [IsAuthenticated]
    throttle_scope = "generation"

    def post(self, request):
        preference, created = UserPreference.objects.get_or_create(
            user=request.user
        )

        if not preference.daily_digest_enabled:
            return Response(
                {"error": "Daily digest is disabled."},
                status=status.HTTP_400_BAD_REQUEST
            )

        topics = preference.topics

        if not topics:
            return Response(
                {"error": "Please select your news topics first."},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            with transaction.atomic():
                job = NewsGenerationJob.objects.create(user=request.user)
                tracking_job = GenerationJob.objects.create(user=request.user, job_type=GenerationJob.Type.NEWS, input_data={"topics": topics})
                transaction.on_commit(lambda: dispatch_generation(generate_news_task, (job.pk, request.user.pk, topics, str(tracking_job.pk)), tracking_job))
        except Exception:
            import logging
            logging.getLogger(__name__).exception("Could not enqueue news job %s", job.pk)
            job.status = "failed"
            job.error = "Could not queue news generation. Please try again later."
            job.save(update_fields=["status", "error", "updated_at"])
            tracking_job.status = GenerationJob.Status.FAILED
            tracking_job.error_message = job.error
            tracking_job.save(update_fields=["status", "error_message", "updated_at"])
            return Response({"error": job.error}, status=status.HTTP_503_SERVICE_UNAVAILABLE)
        return Response({"message": "News generation queued.", "job_id": tracking_job.pk, "status": tracking_job.status}, status=status.HTTP_202_ACCEPTED)


class NewsArticleDetailView(generics.RetrieveAPIView):
    serializer_class = NewsArticleSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        user = self.request.user

        try:
            selected_topics = user.preferences.topics
        except UserPreference.DoesNotExist:
            selected_topics = []

        return NewsArticle.objects.filter(
            topic__in=selected_topics
        )
