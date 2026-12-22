from django.urls import path

from .views import GenerationJobDetailView, GenerationJobListView

urlpatterns = [
    path("", GenerationJobListView.as_view(), name="job-list"),
    path("<uuid:id>/", GenerationJobDetailView.as_view(), name="job-detail"),
]
