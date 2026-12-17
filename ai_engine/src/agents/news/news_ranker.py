from src.services.llm import llm
from src.schemas.news_state import NewsState
from src.schemas.news_schema import ArticleRankingResult


def news_ranker(state: NewsState):
    topics = state["topics"]
    articles = state["unique_articles"][:15]

    if not articles:
        return {
            "ranked_articles": []
        }

    ranking_llm = llm.with_structured_output(ArticleRankingResult)

    prompt = f"""
    You are a news relevance ranking expert.

    User interests:
    {topics}

    Evaluate the relevance of each article to the user's interests.

    Give each article:
    - A relevance score from 1 to 10.
    - A short explanation for the score.

    Score meaning:
    1-3: Not relevant
    4-6: Somewhat relevant
    7-8: Highly relevant
    9-10: Directly relevant

    Return a ranking for every article.

    Articles:
    {articles}
    """

    result = ranking_llm.invoke(prompt)

    ranking_map = {
        item.url: item
        for item in result.rankings
    }

    ranked_articles = []

    for article in articles:
        ranking = ranking_map.get(article["url"])

        if ranking:
            ranked_articles.append({
                **article,
                "relevance_score": ranking.relevance_score,
                "relevance_reason": ranking.reason
            })

    ranked_articles.sort(
        key=lambda article: article["relevance_score"],
        reverse=True
    )

    return {
        "ranked_articles": ranked_articles
    }