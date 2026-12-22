import logging

from django.core.management.base import BaseCommand

from apps.news.models import NewsArticle
from apps.research.models import ResearchReport
from apps.search.semantic import upsert_document

logger = logging.getLogger(__name__)


class Command(BaseCommand):
    help = "Backfill existing news and research content into ChromaDB in batches."

    def add_arguments(self, parser):
        parser.add_argument("--batch-size", type=int, default=100)

    def handle(self, *args, **options):
        batch_size = max(1, options["batch_size"])
        indexed = 0
        failed = 0
        news = NewsArticle.objects.order_by("pk").values_list("pk", "title", "summary", "key_takeaway", "content", "topic", "url")
        for offset in range(0, news.count(), batch_size):
            for pk, title, summary, takeaway, content, topic, url in news[offset:offset + batch_size]:
                try:
                    upsert_document(f"news-{pk}", "\n".join(filter(None, [title, summary, takeaway, content])), {"user_id": "", "visibility": "global", "kind": "news", "record_id": str(pk), "topic": topic, "url": url})
                    indexed += 1
                except Exception:
                    failed += 1
                    logger.exception("Failed indexing news article %s", pk)
        reports = ResearchReport.objects.order_by("pk").values_list("pk", "user_id", "title", "topic", "full_report")
        for offset in range(0, reports.count(), batch_size):
            for pk, user_id, title, topic, body in reports[offset:offset + batch_size]:
                try:
                    upsert_document(f"research-{pk}", "\n".join(filter(None, [title, body])), {"user_id": str(user_id), "visibility": "private", "kind": "research", "record_id": str(pk), "topic": topic})
                    indexed += 1
                except Exception:
                    failed += 1
                    logger.exception("Failed indexing research report %s", pk)
        self.stdout.write(self.style.SUCCESS(f"Indexed {indexed} documents; {failed} failed."))
