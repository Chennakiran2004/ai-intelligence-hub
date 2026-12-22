import logging

from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from .semantic import semantic_search
from .serializers import SemanticSearchSerializer

logger = logging.getLogger(__name__)


class SemanticSearchView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        data = {"query": request.query_params.get("q", ""), "limit": request.query_params.get("limit", 10)}
        return self.search(request, data)

    def post(self, request):
        return self.search(request, request.data)

    def search(self, request, data):
        serializer = SemanticSearchSerializer(data=data)
        serializer.is_valid(raise_exception=True)
        try:
            results = semantic_search(serializer.validated_data["query"], request.user.pk, serializer.validated_data["limit"])
            return Response({"results": results})
        except Exception:
            logger.exception("Semantic search failed for user %s", request.user.pk)
            return Response({"error": "Semantic search is temporarily unavailable."}, status=status.HTTP_503_SERVICE_UNAVAILABLE)
