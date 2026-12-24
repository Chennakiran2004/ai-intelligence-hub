import logging

from src.schemas.news_state import NewsState
from src.services.parallel import parallel_map
from src.services.provider_errors import is_transient_provider_error
from src.tools.web_search import web_search

logger = logging.getLogger(__name__)


def fetch_topic(topic):
    query = f"Latest {topic} news"
    results = web_search(query, max_results=6, topic="news", time_range="day")
    if len(results) < 3:
        results = web_search(query, max_results=6, topic="news", time_range="week")
    return results


def news_fetcher(state: NewsState):
    def attempt(topic):
        try:
            return topic, fetch_topic(topic), None
        except Exception as error:
            logger.exception("News fetch failed for topic %s", topic)
            return topic, [], error

    outcomes = parallel_map(attempt, state["topics"])
    articles = [{"topic": topic, **result} for topic, results, _ in outcomes for result in results]
    errors = [error for _, _, error in outcomes if error]
    if not articles and any(is_transient_provider_error(error) for error in errors):
        raise RuntimeError("Transient news fetch failure.") from errors[0]

    failed_topics = [topic for topic, _, error in outcomes if error]
    logger.info("Fetched %d news articles; %d topics failed", len(articles), len(failed_topics))
    return {"articles": articles, "failed_topics": failed_topics}
