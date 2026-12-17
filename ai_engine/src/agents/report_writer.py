
import json

from src.services.llm import llm
from src.schemas.research_state import ResearchState
from src.schemas.fact_check_schema import FactCheckResult


def report_writer(state: ResearchState):

    topic = state["topic"]
    research_plan = state["research_plan"]
    technical_research = state["technical_research"]
    industry_research = state["industry_research"]
    additional_research = state["additional_research"]

    fact_check = FactCheckResult.model_validate_json(
        state["fact_check"]
    )

    fact_check_data = fact_check.model_dump_json(
        indent=2
    )

    technical_sources = state["technical_sources"]
    industry_sources = state["industry_sources"]
    additional_sources = state["additional_sources"]

    all_sources = (
        technical_sources
        + industry_sources
        + additional_sources
    )

    fact_check_sources = [
        source
        for claim in fact_check.claims
        for source in claim.sources
    ]

    for url in fact_check_sources:
        all_sources.append({
            "title": "Fact-checking source",
            "url": url
        })

    unique_sources = {}

    for source in all_sources:
        url = source.get("url")

        if url:
            unique_sources[url] = source

    references = list(unique_sources.values())

    formatted_references = json.dumps(
        references,
        indent=2
    )

    prompt = f"""
    You are a professional research report writer.

    Create a comprehensive research report
    based on the following information.

    Research Topic:
    {topic}

    Research Plan:
    {research_plan}

    Technical Research:
    {technical_research}

    Industry Research:
    {industry_research}

    Additional Research:
    {additional_research}

    Fact Checking Results:
    {fact_check_data}

    Available Source References:
    {formatted_references}

    Structure the report using these sections:

    1. Executive Summary
    2. Introduction
    3. Technical Architecture
    4. Technologies and Frameworks
    5. Industry Applications
    6. Industry Trends
    7. Fact Checking Results
    8. Limitations and Challenges
    9. Future Scope
    10. References

    Important instructions:

    - Use clear and professional language.
    - Combine related findings.
    - Avoid unnecessary repetition.
    - Do not invent facts.
    - Clearly identify unverified claims.
    - Do not present contradicted claims as facts.
    - Preserve relevant source URLs.
    - Include all relevant references.
    - Use only the provided research and evidence.

    Generate the complete report in Markdown.
    """

    response = llm.invoke(prompt)

    return {
        "final_report": response.content
    }
