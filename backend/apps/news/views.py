
from rest_framework import generics, status
from rest_framework.permissions import IsAuthenticated
from rest_framework.views import APIView
from rest_framework.response import Response

from apps.preferences.models import UserPreference

from .models import NewsArticle, DailyDigest
from .serializers import NewsArticleSerializer, DailyDigestSerializer
from .ai_service import generate_daily_news
from .news_persistence import save_news_results
from .pagination import NewsPagination


class NewsListView(generics.ListAPIView):
    serializer_class = NewsArticleSerializer
    permission_classes = [IsAuthenticated]
    pagination_class = NewsPagination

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
            result = generate_daily_news(topics)

            saved_data = save_news_results(
                user=request.user,
                topics=topics,
                result=result
            )

            return Response({
                "message": "Daily news generated successfully.",
                **saved_data,
                "failed_topics": result.get("failed_topics", [])
            })

        except Exception:
            return Response(
                {
                    "error": "News generation failed. Please try again later."
                },
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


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
