from django.urls import path

from .views import (
    ResearchListView,
    ResearchDetailView,
    GenerateResearchView,
    QuickAnswerView,
)


urlpatterns = [
    path("quick/", QuickAnswerView.as_view(), name="quick-answer"),
    path(
        "",
        ResearchListView.as_view(),
        name="research-list"
    ),

    path(
        "generate/",
        GenerateResearchView.as_view(),
        name="generate-research"
    ),

    path(
        "<int:pk>/",
        ResearchDetailView.as_view(),
        name="research-detail"
    ),
]
