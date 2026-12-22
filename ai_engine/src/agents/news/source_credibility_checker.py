
import logging
from urllib.parse import urlparse

from src.services.llm import llm
from src.schemas.news_state import NewsState
from src.schemas.source_credibility_schema import SourceCredibilityResult
from src.services.provider_errors import is_transient_provider_error

logger = logging.getLogger(__name__)


def source_credibility_checker(state: NewsState):
    articles = state["verified_articles"]

    if not articles:
        return {"credibility_checked_articles": []}

    credibility_llm = llm.with_structured_output(
        SourceCredibilityResult
    )

    sources = []

    for article in articles:
        url = article.get("url", "")
        domain = urlparse(url).netloc.lower()

        if domain.startswith("www."):
            domain = domain[4:]

        sources.append({
            "url": url,
            "domain": domain,
            "title": article.get("title", ""),
            "content": article.get("content", "")
        })

    prompt = f"""
    You are a source credibility assessment assistant.

    Evaluate the publishing sources of these news articles.

    Sources:
    {sources}

    For each source, assess its credibility using available
    information about the publisher, editorial standards,
    transparency, and reputation.

    Categories:

    Established:
    Recognized publisher with an identifiable editorial process.

    Needs Review:
    Insufficient information to confidently assess the source.

    Low Confidence:
    There are identifiable concerns about the publisher's
    reliability or transparency.

    Rules:
    - Do not assume a source is reliable based only on its domain.
    - Do not invent publisher information.
    - Do not treat source credibility as proof of article accuracy.
    - Prefer Needs Review when evidence is insufficient.
    - Return one assessment for every supplied URL.
    """

    try:
        result = credibility_llm.invoke(prompt)

        credibility_map = {
            source.url: source
            for source in result.sources
        }

        credibility_checked_articles = []

        for article in articles:
            assessment = credibility_map.get(article["url"])

            if assessment:
                credibility_checked_articles.append({
                    **article,
                    "source_credibility": assessment.model_dump()
                })
            else:
                credibility_checked_articles.append({
                    **article,
                    "source_credibility": {
                        "url": article["url"],
                        "domain": urlparse(article["url"]).netloc,
                        "category": "Needs Review",
                        "explanation": "No assessment was returned."
                    }
                })

        return {
            "credibility_checked_articles": credibility_checked_articles
        }

    except Exception as error:
        if is_transient_provider_error(error):
            raise RuntimeError("Transient source credibility assessment failure.") from error
        # Safe fallback: failure to assess is reported conservatively as Needs Review.
        logger.exception("Source credibility assessment failed; using conservative Needs Review values")

        return {
            "credibility_checked_articles": [
                {
                    **article,
                    "source_credibility": {
                        "url": article["url"],
                        "domain": urlparse(article["url"]).netloc,
                        "category": "Needs Review",
                        "explanation": "Assessment could not be completed."
                    }
                }
                for article in articles
            ]
        }
