from typing import TypedDict

class ResearchState(TypedDict):

    topic: str
    research_plan: str

    technical_research: str
    technical_sources: list[dict]

    industry_research: str
    industry_sources: list[dict]

    fact_check: str

    additional_research: str
    additional_sources: list[dict]
    retry_count: int

    final_report: str

    research_claims: list[str]

    summary: str
    key_points: list[str]
    claim_checks: list[dict]
    images: list[dict]
