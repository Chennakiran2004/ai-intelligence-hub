from src.schemas.news_state import NewsState


def news_deduplicator(state: NewsState):

    articles = state["articles"]

    unique_articles = []
    seen_urls = set()
    seen_titles = set()

    for article in articles:

        url = article.get("url", "").strip()

        if not url:
            continue

        title = " ".join(article.get("title", "").lower().split())

        if url not in seen_urls and title not in seen_titles:

            seen_urls.add(url)
            if title:
                seen_titles.add(title)
            unique_articles.append(article)

    return {
        "unique_articles": unique_articles
    }
