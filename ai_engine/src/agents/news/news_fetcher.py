
import logging

from src.tools.web_search import web_search
from src.schemas.news_state import NewsState
from src.services.provider_errors import is_transient_provider_error

logger = logging.getLogger(__name__)


def news_fetcher(state: NewsState):
    topics = state["topics"]
    all_articles = []
    failed_topics = []

    for topic in topics:
        try:
            query = f"Latest news about {topic} today"
            results = web_search(query)

            for result in results:
                article = {
                    "topic": topic,
                    "title": result.get("title", ""),
                    "url": result.get("url", ""),
                    "content": result.get("content", ""),
                    "raw_content": result.get("raw_content"),
                    "score": result.get("score", 0),
                    "published_date": result.get("published_date")
                }

                all_articles.append(article)

        except Exception as error:
            if is_transient_provider_error(error):
                raise RuntimeError(f"Transient news fetch failure for topic '{topic}'.") from error
            logger.exception("News fetch failed for topic %s; retaining other topic results", topic)
            failed_topics.append(topic)

    logger.info("Fetched %d news articles; %d topics failed", len(all_articles), len(failed_topics))

    return {
        "articles": all_articles,
        "failed_topics": failed_topics
    }
