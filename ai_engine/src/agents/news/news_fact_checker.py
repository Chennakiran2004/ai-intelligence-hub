import logging

from src.services.llm import llm
from src.tools.web_search import web_search
from src.schemas.news_state import NewsState
from src.schemas.fact_check_schema import FactCheckResult, ResearchClaims
from src.services.provider_errors import is_transient_provider_error

logger = logging.getLogger(__name__)


def news_fact_checker(state: NewsState):
    articles = state["summarized_articles"]

    if not articles:
        return {
            "verified_articles": []
        }

    claim_extractor = llm.with_structured_output(ResearchClaims)
    fact_checker = llm.with_structured_output(FactCheckResult)

    verified_articles = []

    for article in articles:
        try:
            claims_prompt = f"""
            Extract important factual claims from this news article summary.

            Title: {article['title']}
            Summary: {article['summary']}
            Key takeaway: {article['key_takeaway']}

            Extract only claims that can be verified using external sources.
            """

            claims_result = claim_extractor.invoke(claims_prompt)

            claims = claims_result.claims

            if not claims:
                verified_articles.append({
                    **article,
                    "fact_check": [],
                    "verification_status": "No verifiable claims found"
                })
                continue

            evidence = []

            for claim in claims:
                search_results = web_search(claim)

                evidence.append({
                    "claim": claim,
                    "search_results": search_results
                })

            verification_prompt = f"""
            You are an independent fact-checking researcher.

            Verify each claim using the supplied search evidence.

            Claims and evidence:
            {evidence}

            Rules:
            - Supported: Reliable evidence supports the claim.
            - Contradicted: Reliable evidence conflicts with the claim.
            - Unverified: Evidence is insufficient or inconclusive.
            - Never invent sources.
            - Include source URLs that support your assessment.
            """

            fact_check_result = fact_checker.invoke(verification_prompt)

            verified_articles.append({
                **article,
                "fact_check": [
                    claim.model_dump()
                    for claim in fact_check_result.claims
                ],
                "verification_status": "completed"
            })

        except Exception as error:
            if is_transient_provider_error(error):
                raise RuntimeError(f"Transient fact-check failure for article '{article.get('title', 'Unknown article')}'.") from error
            # Safe per-article fallback: explicitly mark verification as failed.
            logger.exception("Fact checking failed for article %s", article.get("title", "Unknown article"))

            verified_articles.append({
                **article,
                "fact_check": [],
                "verification_status": "failed"
            })

    return {
        "verified_articles": verified_articles
    }
