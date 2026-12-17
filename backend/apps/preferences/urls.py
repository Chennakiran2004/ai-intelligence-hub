
from django.urls import path

from .views import UserPreferenceView, AvailableTopicsView


urlpatterns = [
    path("", UserPreferenceView.as_view(), name="user-preferences"),
    path("topics/", AvailableTopicsView.as_view(), name="available-topics"),
]
