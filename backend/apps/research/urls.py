
from django.urls import path

from .views import (
    ResearchListView,
    ResearchDetailView,
    GenerateResearchView,
)


urlpatterns = [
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
