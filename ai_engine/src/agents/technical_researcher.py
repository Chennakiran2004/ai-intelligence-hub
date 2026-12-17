from src.services.llm import llm
from src.tools.web_search import web_search
from src.schemas.research_state import ResearchState

import json

def technical_researcher(state: ResearchState):
    topic = state["topic"]
    research_plan = state["research_plan"]

    query_prompt = f"""
    You are a technical research expert.

    Topic: {topic}

    Research Plan:
    {research_plan}

    Identify 3 specific web search queries
    that will help us understand the technical
    architecture, technologies and frameworks.

    Return only the search queries,
    one per line.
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
    You are a technical research analyst.

    Topic: {topic}

    Research Plan:
    {research_plan}

    Web Search Results:
    {formatted_results}

    Analyze the information and prepare technical
    research findings.

    Cover:
    1. Core concepts
    2. Technical architecture
    3. Important technologies
    4. Frameworks
    5. Technical limitations

    Use the available evidence.
    Include relevant source URLs.
    Do not invent facts or sources.
    """

    research_response = llm.invoke(analysis_prompt)
    return{
        "technical_research": research_response.content,
        "technical_sources": search_results
    }