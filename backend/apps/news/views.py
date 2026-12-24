import logging

from django.db import transaction
from django.db.models import Exists, OuterRef, Q
from django.db.models.functions import Coalesce
from rest_framework import generics, status
from rest_framework.filters import SearchFilter
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.jobs.dispatch import dispatch_generation, expire_stale_jobs
from apps.jobs.models import GenerationJob
from apps.preferences.models import UserPreference

from .models import ArticleTopic, DailyDigest, NewsArticle, NewsGenerationJob, SavedArticle
from .pagination import NewsPagination
from .serializers import DailyDigestSerializer, NewsArticleSerializer
from .tasks import generate_news_task

logger = logging.getLogger(__name__)


def selected_topics(user):
    preference = UserPreference.objects.filter(user=user).first()
    return preference.topics if preference else []


def visible_articles(user):
    in_topics = ArticleTopic.objects.filter(article=OuterRef("pk"), topic__in=selected_topics(user))
    saved = SavedArticle.objects.filter(article=OuterRef("pk"), user=user)
    return NewsArticle.objects.annotate(is_saved=Exists(saved), in_topics=Exists(in_topics)).filter(
        Q(in_topics=True) | Q(is_saved=True)
    )


class NewsListView(generics.ListAPIView):
    serializer_class = NewsArticleSerializer
    permission_classes = [IsAuthenticated]
    pagination_class = NewsPagination
    filter_backends = [SearchFilter]
    search_fields = ["title", "content", "summary", "key_takeaway"]

    def get_queryset(self):
        queryset = visible_articles(self.request.user)
        if self.request.query_params.get("saved") == "true":
            queryset = queryset.filter(is_saved=True)
        else:
            queryset = queryset.filter(in_topics=True)
            topic = self.request.query_params.get("topic")
            if topic:
                if topic not in selected_topics(self.request.user):
                    return NewsArticle.objects.none()
                queryset = queryset.filter(Exists(ArticleTopic.objects.filter(article=OuterRef("pk"), topic=topic)))
        return queryset.order_by(Coalesce("published_at", "created_at").desc(), "-pk")


class NewsArticleDetailView(generics.RetrieveAPIView):
    serializer_class = NewsArticleSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return visible_articles(self.request.user)


class SaveArticleView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, pk):
        article = generics.get_object_or_404(visible_articles(request.user), pk=pk)
        SavedArticle.objects.get_or_create(user=request.user, article=article)
        return Response({"saved": True})

    def delete(self, request, pk):
        SavedArticle.objects.filter(user=request.user, article_id=pk).delete()
        return Response({"saved": False})


class DailyDigestView(generics.ListAPIView):
    serializer_class = DailyDigestSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return DailyDigest.objects.filter(user=self.request.user).order_by("-digest_date")[:7]


class GenerateDailyNewsView(APIView):
    permission_classes = [IsAuthenticated]
    throttle_scope = "generation"

    def post(self, request):
        topics = selected_topics(request.user)
        if not topics:
            return Response({"error": "Please select your news topics first."}, status=status.HTTP_400_BAD_REQUEST)

        expire_stale_jobs(request.user)
        running = GenerationJob.objects.filter(
            user=request.user, job_type=GenerationJob.Type.NEWS, status__in=["queued", "running"]
        ).first()
        if running:
            return Response(
                {"message": "Your news is already being prepared.", "job_id": running.pk, "status": running.status},
                status=status.HTTP_202_ACCEPTED,
            )

        job = tracking_job = None
        try:
            with transaction.atomic():
                job = NewsGenerationJob.objects.create(user=request.user)
                tracking_job = GenerationJob.objects.create(user=request.user, job_type=GenerationJob.Type.NEWS, input_data={"topics": topics})
                transaction.on_commit(lambda: dispatch_generation(generate_news_task, (job.pk, request.user.pk, topics, str(tracking_job.pk)), tracking_job))
        except Exception:
            logger.exception("Could not enqueue a news job")
            for item, field in ((job, "error"), (tracking_job, "error_message")):
                if item and item.pk:
                    type(item).objects.filter(pk=item.pk).update(status="failed", **{field: "Could not queue news generation."})
            return Response({"error": "Could not start news generation. Please try again later."}, status=status.HTTP_503_SERVICE_UNAVAILABLE)
        return Response({"message": "News generation queued.", "job_id": tracking_job.pk, "status": "queued"}, status=status.HTTP_202_ACCEPTED)
