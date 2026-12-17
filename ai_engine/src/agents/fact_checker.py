
import json

from src.services.llm import llm
from src.tools.web_search import web_search
from src.schemas.research_state import ResearchState
from src.schemas.fact_check_schema import (
    FactCheckResult,
    ResearchClaims
)


def fact_checker(state: ResearchState):

    topic = state["topic"]

    technical_research = state["technical_research"]
    industry_research = state["industry_research"]
    additional_research = state["additional_research"]

    technical_sources = state["technical_sources"]
    industry_sources = state["industry_sources"]
    additional_sources = state["additional_sources"]

    research_claims = state["research_claims"]

    if not research_claims:

        claims_prompt = f"""
        You are an expert fact-checking researcher.

        Topic: {topic}

        Technical Research:
        {technical_research}

        Industry Research:
        {industry_research}

        Identify 3 important factual claims that
        should be independently verified.

        Prefer specific claims about:
        - Technologies
        - Companies
        - Real-world applications
        - Industry trends
        """

        structured_claims_llm = llm.with_structured_output(
            ResearchClaims
        )

        claims_response = structured_claims_llm.invoke(
            claims_prompt
        )

        research_claims = claims_response.claims

    query_prompt = f"""
    You are an expert research assistant.

    Generate one specific web search query
    for each of these factual claims.

    Claims:
    {json.dumps(research_claims, indent=2)}

    Return only one search query per line.
    """

    query_response = llm.invoke(query_prompt)

    queries = [
        query.strip()
        for query in query_response.content.split("\n")
        if query.strip()
    ]

    verification_results = []

    for query in queries:
        results = web_search(query)
        verification_results.extend(results)

    original_sources = (
        technical_sources
        + industry_sources
        + additional_sources
    )

    formatted_original_sources = json.dumps(
        original_sources,
        indent=2
    )

    formatted_verification_results = json.dumps(
        verification_results,
        indent=2
    )

    verification_prompt = f"""
    You are an evidence-based fact checker.

    Topic: {topic}

    Claims to Verify:
    {json.dumps(research_claims, indent=2)}

    Technical Research:
    {technical_research}

    Industry Research:
    {industry_research}

    Additional Research:
    {additional_research}

    Original Research Sources:
    {formatted_original_sources}

    Independent Verification Results:
    {formatted_verification_results}

    Evaluate ONLY the claims listed under Claims to Verify.

    For each claim, provide:

    1. Claim
    2. Status: Supported, Contradicted, or Unverified
    3. Explanation based on available evidence
    4. Relevant source URLs

    Important rules:

    - Use evidence from the provided search results.
    - Do not treat absence of evidence as proof
      that a claim is false.
    - Do not invent sources or facts.
    - Clearly explain conflicting evidence.
    - Only include URLs present in the provided sources.
    """

    structured_llm = llm.with_structured_output(
        FactCheckResult
    )

    response = structured_llm.invoke(
        verification_prompt
    )

    return {
        "research_claims": research_claims,
        "fact_check": response.model_dump_json(indent=2)
    }
