
from src.schemas.news_state import NewsState


def news_deduplicator(state: NewsState):

    articles = state["articles"]

    unique_articles = []
    seen_urls = set()

    for article in articles:

        url = article.get("url", "").strip()

        if not url:
            continue

        if url not in seen_urls:

            seen_urls.add(url)
            unique_articles.append(article)

    return {
        "unique_articles": unique_articles
    }
