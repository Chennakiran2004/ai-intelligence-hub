from django.urls import path

from .views import GenerationJobDetailView, GenerationJobListView, RunDailyDigestsView

urlpatterns = [
    path("run-daily/", RunDailyDigestsView.as_view(), name="run-daily-digests"),
    path("", GenerationJobListView.as_view(), name="job-list"),
    path("<uuid:id>/", GenerationJobDetailView.as_view(), name="job-detail"),
]
