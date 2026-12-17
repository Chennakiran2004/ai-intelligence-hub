
import json

from src.services.llm import llm
from src.tools.web_search import web_search
from src.schemas.research_state import ResearchState
from src.schemas.fact_check_schema import FactCheckResult


def additional_researcher(state: ResearchState):

    topic = state["topic"]

    fact_check = FactCheckResult.model_validate_json(
        state["fact_check"]
    )

    unverified_claims = [
        claim.claim
        for claim in fact_check.claims
        if claim.status == "Unverified"
    ]

    query_prompt = f"""
    You are an expert research assistant.

    Topic: {topic}

    Unverified Claims:
    {json.dumps(unverified_claims, indent=2)}

    Generate specific web search queries to
    find reliable evidence for these claims.

    Return only one query per line.
    """

    query_response = llm.invoke(query_prompt)

    queries = [
        query.strip()
        for query in query_response.content.split("\n")
        if query.strip()
    ]

    search_results = []

    for query in queries:
        results = web_search(query)
        search_results.extend(results)

    formatted_results = json.dumps(
        search_results,
        indent=2
    )

    analysis_prompt = f"""
    You are an expert research analyst.

    Topic: {topic}

    Unverified Claims:
    {json.dumps(unverified_claims, indent=2)}

    Additional Web Search Results:
    {formatted_results}

    Analyze the evidence collected.

    Explain whether the new evidence helps verify
    each unverified claim.

    Important instructions:
    - Use only the provided search results.
    - Do not invent facts or sources.
    - Include relevant source URLs.
    - Clearly identify insufficient evidence.
    """

    research_response = llm.invoke(analysis_prompt)

    previous_research = state["additional_research"]
    previous_sources = state["additional_sources"]

    combined_research = previous_research + "\n\n" + research_response.content

    combined_sources = previous_sources + search_results

    return {
        "additional_research": combined_research,
        "additional_sources": combined_sources,
        "retry_count": state["retry_count"] + 1
    }
