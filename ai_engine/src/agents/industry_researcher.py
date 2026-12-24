from src.services.llm import llm
from src.tools.web_search import web_search_with_images
from src.services.queries import clean_queries, search_all
from src.schemas.research_state import ResearchState

import json

def industry_researcher(state: ResearchState):
    topic = state["topic"]
    research_plan = state["research_plan"]

    query_prompt = f"""

    You are an industry research expert.

    Topic: {topic}

    Research Plan:
    {research_plan}

    
    Generate 3 specific web search queries
    covering:

    1. Companies adopting this technology
    2. Real-world applications and use cases
    3. Industry trends and future opportunities

    Return only the search queries,
    one per line.
    """

    query_response = llm.invoke(query_prompt)

    queries = clean_queries(query_response.content)

    search_results = search_all(queries)
    _, images = web_search_with_images(topic[:380], max_results=3)

    formatted_results = json.dumps(
        search_results,
        indent=2
    )

    analysis_prompt = f"""
    You are an industry research analyst.

    Topic: {topic}

    Research Plan:
    {research_plan}

    Web Search Results:
    {formatted_results}

    Analyze the information and prepare an
    industry research report.

    Cover:

    1. Companies working in this area
    2. Real-world applications
    3. Industry adoption
    4. Current trends
    5. Business opportunities
    6. Challenges and limitations

    Include relevant source URLs.
    Do not invent facts or sources.
    """

    research_response = llm.invoke(analysis_prompt)

    return {
        "industry_research": research_response.content,
        "industry_sources": search_results,
        "images": images
    }
