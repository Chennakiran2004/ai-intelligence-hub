
import logging

from src.services.llm import llm
from src.schemas.news_state import NewsState
from src.services.provider_errors import is_transient_provider_error
from pydantic import BaseModel, Field

logger = logging.getLogger(__name__)


class ArticleSummary(BaseModel):
    url: str
    summary: str = Field(
        description="A concise summary of the article"
    )
    key_takeaway: str = Field(
        description="The most important takeaway from the article"
    )


class ArticleSummaryResult(BaseModel):
    summaries: list[ArticleSummary]


def create_fallback_summary(article: dict):
    content = article.get("content", "")

    return {
        **article,
        "summary": content[:500] if content else "Summary unavailable.",
        "key_takeaway": "Please refer to the original article for details.",
        "summary_status": "fallback"
    }


def news_summarizer(state: NewsState):
    articles = state["quality_articles"][:8]

    if not articles:
        return {
            "summarized_articles": []
        }

    try:
        summarizer_llm = llm.with_structured_output(ArticleSummaryResult)

        prompt = f"""
        You are an expert news summarizer.

        Summarize the following news articles.

        For each article:
        - Write a concise summary in 2-3 sentences.
        - Identify its most important takeaway.
        - Preserve factual details.
        - Do not add information that is not present in the article content.
        - Use the original article URL to identify each summary.

        Articles:
        {articles}
        """

        result = summarizer_llm.invoke(prompt)

        summary_map = {
            item.url: item
            for item in result.summaries
        }

        summarized_articles = []

        for article in articles:
            summary = summary_map.get(article["url"])

            if summary:
                summarized_articles.append({
                    **article,
                    "summary": summary.summary,
                    "key_takeaway": summary.key_takeaway,
                    "summary_status": "generated"
                })
            else:
                summarized_articles.append(
                    create_fallback_summary(article)
                )

        return {
            "summarized_articles": summarized_articles
        }

    except Exception as error:
        if is_transient_provider_error(error):
            raise RuntimeError("Transient news summarization failure.") from error
        # Safe fallback: summarize only already-fetched source text and label it as fallback.
        logger.exception("News summarization failed; using the documented source-text fallback")

        return {
            "summarized_articles": [
                create_fallback_summary(article)
                for article in articles
            ]
        }
