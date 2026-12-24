import logging

from django.db.models import Q
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.news.models import NewsArticle
from apps.research.models import ResearchReport

from .semantic import semantic_search
from .serializers import SemanticSearchSerializer

logger = logging.getLogger(__name__)


def keyword_matches(model, fields, words):
    condition = Q()
    for word in words:
        condition &= Q(*[(f"{field}__icontains", word) for field in fields], _connector=Q.OR)
    return model.objects.filter(condition)


def present(kind, item):
    if kind == "news":
        title, text, image, url, topic = item.title, item.summary or item.content, item.image_url, item.url, item.topic
    else:
        title, text, url, topic = item.title or item.topic, item.summary or item.full_report, "", item.topic
        image = item.images[0].get("url", "") if item.images else ""
    text = " ".join(text.split())
    if len(text) > 220:
        text = text[:220].rsplit(" ", 1)[0] + "\u2026"
    return {"id": f"{kind}-{item.pk}", "kind": kind, "record_id": item.pk, "title": title, "snippet": text, "image_url": image, "url": url, "topic": topic}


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
        query, limit = serializer.validated_data["query"], serializer.validated_data["limit"]

        words = [word for word in query.split() if len(word) > 2][:6] or [query]
        found = {}
        for item in keyword_matches(NewsArticle, ["title", "summary", "content"], words).order_by("-created_at")[:limit]:
            found[f"news-{item.pk}"] = present("news", item)
        reports = ResearchReport.objects.filter(user=request.user)
        for item in (keyword_matches(ResearchReport, ["title", "full_report"], words) & reports)[:limit]:
            found[f"research-{item.pk}"] = present("research", item)

        try:
            matches = semantic_search(query, request.user.pk, limit)
        except Exception:
            logger.exception("Semantic search failed for user %s", request.user.pk)
            matches = []
        ids = {"news": [], "research": []}
        for match in matches:
            kind, record = match["metadata"].get("kind"), str(match["metadata"].get("record_id", ""))
            if kind in ids and record.isdigit():
                ids[kind].append(int(record))
        news = NewsArticle.objects.in_bulk(ids["news"])
        research = reports.in_bulk(ids["research"])
        for match in matches:
            kind, record = match["metadata"].get("kind"), str(match["metadata"].get("record_id", ""))
            item = (news if kind == "news" else research).get(int(record)) if record.isdigit() else None
            if item:
                found.setdefault(f"{kind}-{item.pk}", present(kind, item))

        return Response({"results": list(found.values())[:limit]})
