
import logging

from src.services.llm import llm
from src.schemas.news_state import NewsState
from src.services.provider_errors import is_transient_provider_error

logger = logging.getLogger(__name__)


def daily_digest_writer(state: NewsState):
    topics = state["topics"]
    articles = state["credibility_checked_articles"]

    if not articles:
        return {
            "final_digest": "No relevant news articles were found for your selected topics."
        }

    prompt = f"""
    You are an expert daily news editor.

    Create a personalized daily news digest.

    User interests:
    {topics}

    News articles:
    {articles}

    Instructions:

    1. Create a clear and engaging title.
    2. Organize articles into appropriate topic sections.
    3. Prioritize articles with higher relevance scores.
    4. Include each article's title, summary and key takeaway.
    5. Include its original article URL.
    6. Display factual verification results clearly.
    7. Display source credibility assessments clearly.

    Factual verification rules:

    - Supported: Display as Supported.
    - Contradicted: Display as Contradicted and explain the conflicting evidence.
    - Unverified: Clearly display as Unverified.
    - Failed: Display as Verification Failed.
    - If no verifiable claims were found, say so.
    - Never describe an article as verified merely because processing completed.
    - Never invent verification sources or factual details.

    Source credibility rules:

    - Established: Display as Established.
    - Needs Review: Display as Needs Review.
    - Low Confidence: Display as Low Confidence.
    - Include the credibility explanation.
    - Do not treat source credibility as proof that an article is accurate.
    - Never invent publisher information.

    Formatting:

    - Use Markdown headings.
    - Use numbered articles.
    - Keep summaries concise.
    - Include factual verification source URLs where available.
    - Include source domains.

    Return the complete digest in Markdown.
    """

    try:
        response = llm.invoke(prompt)

        return {
            "final_digest": response.content
        }

    except Exception as error:
        if is_transient_provider_error(error):
            raise RuntimeError("Transient daily digest writing failure.") from error
        # Safe fallback: render fields already produced by preceding pipeline agents.
        logger.exception("Digest writing failed; using the deterministic article rendering fallback")

        return {
            "final_digest": create_fallback_digest(topics, articles)
        }


def create_fallback_digest(topics: list[str], articles: list[dict]):
    digest = "# Your Daily News Digest\n\n"
    digest += f"**Your interests:** {', '.join(topics)}\n\n"

    for index, article in enumerate(articles, start=1):
        digest += f"## {index}. {article.get('title', 'Untitled')}\n\n"
        digest += f"{article.get('summary', 'Summary unavailable.')}\n\n"
        digest += f"**Key takeaway:** {article.get('key_takeaway', 'Not available.')}\n\n"

        digest += "**Factual Verification:**\n\n"
        digest += f"**Status:** {article.get('verification_status', 'Unknown')}\n\n"

        for claim in article.get("fact_check", []):
            digest += f"- **{claim.get('status', 'Unknown')}:** {claim.get('claim', '')}\n"
            digest += f"  - Explanation: {claim.get('explanation', 'Not available.')}\n"

            for source in claim.get("sources", []):
                digest += f"  - Evidence: {source}\n"

        credibility = article.get("source_credibility", {})

        digest += "\n**Source Credibility:**\n\n"
        digest += f"- Domain: {credibility.get('domain', 'Unknown')}\n"
        digest += f"- Category: {credibility.get('category', 'Needs Review')}\n"
        digest += f"- Explanation: {credibility.get('explanation', 'Not available.')}\n\n"

        digest += f"[Read original article]({article.get('url', '')})\n\n"

    return digest
