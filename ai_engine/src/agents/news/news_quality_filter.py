from src.schemas.news_state import NewsState


def news_quality_filter(state: NewsState):
    articles = state["ranked_articles"]

    quality_articles = []

    for article in articles:
        relevance_score = article.get("relevance_score", 0)
        title = article.get("title", "").strip()
        content = article.get("content", "").strip()

        if relevance_score < 5:
            continue

        if not title or not content:
            continue

        quality_articles.append(article)

    print(
        f"Quality filter: {len(articles)} articles received, "
        f"{len(quality_articles)} articles passed."
    )

    return {
        "quality_articles": quality_articles
    }