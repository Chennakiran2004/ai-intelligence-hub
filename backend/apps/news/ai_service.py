
import logging
import sys
from pathlib import Path

from django.conf import settings
from dotenv import load_dotenv
from .validation import validate_news_article

logger = logging.getLogger(__name__)


AI_ENGINE_PATH = Path(settings.BASE_DIR).parent / "ai_engine"

if str(AI_ENGINE_PATH) not in sys.path:
    sys.path.insert(0, str(AI_ENGINE_PATH))


load_dotenv(AI_ENGINE_PATH / ".env", override=True)


def generate_daily_news(topics: list[str]):
    from src.workflows.news_workflow import build_news_workflow

    workflow = build_news_workflow()

    initial_state = {
        "topics": topics,
        "articles": [],
        "unique_articles": [],
        "ranked_articles": [],
        "quality_articles": [],
        "summarized_articles": [],
        "verified_articles": [],
        "credibility_checked_articles": [],
        "final_digest": "",
        "failed_topics": [],
    }

    result = workflow.invoke(initial_state)
    if not isinstance(result, dict):
        raise ValueError("News workflow returned an invalid result.")
    articles = result.get("credibility_checked_articles")
    if not isinstance(articles, list):
        raise ValueError("News workflow returned invalid article data.")
    failed_topics = result.get("failed_topics", [])
    if not isinstance(failed_topics, list) or any(not isinstance(topic, str) for topic in failed_topics):
        raise ValueError("News workflow returned invalid failed-topic data.")
    valid_articles = []
    for index, article in enumerate(articles):
        try:
            valid_articles.append(validate_news_article(article, index, topics))
        except ValueError:
            logger.warning("Discarding invalid news workflow article at index %d", index, exc_info=True)
    if not valid_articles:
        raise ValueError("News workflow returned no valid articles.")
    if not isinstance(result.get("final_digest"), str) or not result["final_digest"].strip():
        raise ValueError("News workflow returned invalid digest data.")
    result["credibility_checked_articles"] = valid_articles
    return result
