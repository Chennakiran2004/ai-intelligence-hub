from django.urls import path

from .views import (
    NewsListView,
    DailyDigestView,
    GenerateDailyNewsView,
    NewsArticleDetailView,
)


urlpatterns = [
    path("", NewsListView.as_view(), name="news-list"),
    path("digest/", DailyDigestView.as_view(), name="daily-digest"),
    path("generate/", GenerateDailyNewsView.as_view(), name="generate-daily-news"),
    path("<int:pk>/", NewsArticleDetailView.as_view(), name="news-detail"),
]
