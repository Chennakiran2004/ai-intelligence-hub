
from langgraph.graph import StateGraph, START, END

from src.schemas.research_state import ResearchState
from src.schemas.fact_check_schema import FactCheckResult

from src.agents.research_planner import research_planner
from src.agents.technical_researcher import technical_researcher
from src.agents.industry_researcher import industry_researcher
from src.agents.fact_checker import fact_checker
from src.agents.additional_researcher import additional_researcher
from src.agents.report_writer import report_writer


def route_after_fact_check(state: ResearchState):

    fact_check = FactCheckResult.model_validate_json(
        state["fact_check"]
    )

    retry_count = state["retry_count"]

    has_unverified_claims = any(
        claim.status == "Unverified"
        for claim in fact_check.claims
    )

    if has_unverified_claims and retry_count < 2:
        return "additional_research"

    return "report_writer"


def build_research_workflow():

    workflow = StateGraph(ResearchState)

    workflow.add_node("planner", research_planner)
    workflow.add_node("technical_researcher", technical_researcher)
    workflow.add_node("industry_researcher", industry_researcher)
    workflow.add_node("fact_checker", fact_checker)
    workflow.add_node("additional_research", additional_researcher)
    workflow.add_node("report_writer", report_writer)

    workflow.add_edge(START, "planner")

    workflow.add_edge("planner", "technical_researcher")
    workflow.add_edge("planner", "industry_researcher")

    workflow.add_edge("technical_researcher", "fact_checker")
    workflow.add_edge("industry_researcher", "fact_checker")

    workflow.add_conditional_edges(
        "fact_checker",
        route_after_fact_check,
        {
            "additional_research": "additional_research",
            "report_writer": "report_writer"
        }
    )

    workflow.add_edge("additional_research", "fact_checker")

    workflow.add_edge("report_writer", END)

    app = workflow.compile()

    return app
