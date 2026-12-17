
from django.db import transaction
from django.utils import timezone
from django.utils.dateparse import parse_datetime

from .models import NewsArticle, DailyDigest


def save_news_results(user, topics: list[str], result: dict):

    articles = result.get("credibility_checked_articles", [])
    final_digest = result.get("final_digest", "")

    with transaction.atomic():

        for article in articles:

            published_date = article.get("published_date")
            published_at = None

            if published_date:
                published_at = parse_datetime(published_date)

            NewsArticle.objects.update_or_create(
                url=article["url"],
                defaults={
                    "title": article.get("title", ""),
                    "topic": article.get("topic", ""),
                    "content": article.get("content", ""),
                    "summary": article.get("summary", ""),
                    "key_takeaway": article.get("key_takeaway", ""),
                    "relevance_score": article.get("relevance_score", 0),
                    "relevance_reason": article.get("relevance_reason", ""),
                    "verification_status": article.get(
                        "verification_status", "pending"
                    ),
                    "fact_check": article.get("fact_check", []),
                    "source_credibility": article.get(
                        "source_credibility", {}
                    ),
                    "published_at": published_at,
                }
            )

        digest, created = DailyDigest.objects.update_or_create(
            user=user,
            digest_date=timezone.localdate(),
            defaults={
                "topics": topics,
                "content": final_digest,
            }
        )

    return {
        "saved_articles": len(articles),
        "digest_id": digest.id,
        "digest_created": created,
    }
