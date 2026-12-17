
from src.tools.web_search import web_search
from src.schemas.news_state import NewsState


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
            print(f"Failed to fetch news for {topic}: {error}")
            failed_topics.append(topic)

    print(f"Successfully fetched {len(all_articles)} articles.")
    
    if failed_topics:
        print(f"Failed topics: {failed_topics}")

    return {
        "articles": all_articles,
        "failed_topics": failed_topics
    }
