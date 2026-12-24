import logging

from src.schemas.news_state import NewsState

logger = logging.getLogger(__name__)

MAX_STORIES = 12


def news_quality_filter(state: NewsState):
    good = [
        article for article in state["ranked_articles"]
        if article.get("relevance_score", 0) >= 5 and article.get("title", "").strip() and article.get("content", "").strip()
    ]
    chosen, per_topic = [], {}
    for article in good:
        if per_topic.get(article["topic"], 0) < 2:
            per_topic[article["topic"]] = per_topic.get(article["topic"], 0) + 1
            chosen.append(article)
    chosen = chosen[:max(MAX_STORIES, len(per_topic))]
    picked = {article["url"] for article in chosen}
    chosen += [article for article in good if article["url"] not in picked][:max(0, MAX_STORIES - len(chosen))]

    logger.info("Quality filter kept %d of %d articles", len(chosen), len(state["ranked_articles"]))
    return {"quality_articles": chosen}
