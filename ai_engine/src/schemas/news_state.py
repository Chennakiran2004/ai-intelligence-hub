
from typing import TypedDict


class NewsState(TypedDict):
    topics: list[str]
    articles: list[dict]
    unique_articles: list[dict]
    ranked_articles: list[dict]
    quality_articles: list[dict]
    summarized_articles: list[dict]
    verified_articles: list[dict]
    credibility_checked_articles: list[dict]
    final_digest: str
    failed_topics: list[str]
