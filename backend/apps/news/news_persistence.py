
from datetime import datetime, time

from django.db import transaction
from django.utils import timezone
from django.utils.dateparse import parse_datetime, parse_date

from .models import NewsArticle, DailyDigest
from .validation import validate_news_article
import logging

logger = logging.getLogger(__name__)


def parse_published_date(value):
    """
    Convert an ISO date or datetime into a timezone-aware datetime.
    Return None if the value is missing or invalid.
    """

    if not value:
        return None

    if isinstance(value, datetime):
        published_at = value

    else:
        published_at = parse_datetime(str(value))

        if published_at is None:
            parsed_date = parse_date(str(value))

            if parsed_date is None:
                return None

            published_at = datetime.combine(
                parsed_date,
                time.min
            )

    if timezone.is_naive(published_at):
        published_at = timezone.make_aware(published_at)

    return published_at


def save_news_results(user, topics: list[str], result: dict):
    if not isinstance(result, dict):
        raise ValueError("Invalid news workflow result; expected an object.")
    articles = result.get("credibility_checked_articles")
    final_digest = result.get("final_digest")
    if not isinstance(articles, list) or not articles:
        raise ValueError("Invalid articles data returned by AI workflow.")
    if not isinstance(final_digest, str) or not final_digest.strip():
        raise ValueError("Invalid or empty digest returned by AI workflow.")

    saved_articles = 0
    indexed_article_ids = []

    with transaction.atomic():

        for index, article in enumerate(articles):
            validate_news_article(article, index, topics)
            article_url = article["url"].strip()

            published_at = parse_published_date(
                article.get("published_date")
            )

            saved_article, _ = NewsArticle.objects.update_or_create(
                url=article_url,
                defaults={
                    "title": article.get("title", ""),
                    "topic": article.get("topic", ""),
                    "content": article.get("content", ""),
                    "summary": article.get("summary", ""),
                    "key_takeaway": article.get(
                        "key_takeaway", ""
                    ),
                    "relevance_score": article.get(
                        "relevance_score", 0
                    ),
                    "relevance_reason": article.get(
                        "relevance_reason", ""
                    ),
                    "verification_status": article.get(
                        "verification_status", "pending"
                    ),
                    "fact_check": article.get(
                        "fact_check", []
                    ),
                    "source_credibility": article.get(
                        "source_credibility", {}
                    ),
                    "published_at": published_at,
                }
            )

            indexed_article_ids.append(saved_article.pk)
            saved_articles += 1

        digest, created = DailyDigest.objects.update_or_create(
            user=user,
            digest_date=timezone.localdate(),
            defaults={
                "topics": topics,
                "content": final_digest or "",
            }
        )

    # Vector indexing is deliberately outside the PostgreSQL transaction.
    for article_id in indexed_article_ids:
        try:
            article = NewsArticle.objects.get(pk=article_id)
            from apps.search.semantic import upsert_document
            upsert_document(
                f"news-{article.pk}",
                "\n".join(filter(None, [article.title, article.summary, article.key_takeaway, article.content])),
                {"user_id": "", "visibility": "global", "kind": "news", "record_id": str(article.pk), "topic": article.topic, "url": article.url},
            )
        except Exception:
            logger.exception("Could not index news article %s", article_id)

    return {
        "saved_articles": saved_articles,
        "digest_id": digest.id,
        "digest_created": created,
    }
