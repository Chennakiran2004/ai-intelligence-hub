from django.urls import path

from .views import SemanticSearchView

urlpatterns = [
    path("", SemanticSearchView.as_view(), name="semantic-search-legacy"),
    path("semantic/", SemanticSearchView.as_view(), name="semantic-search"),
]
