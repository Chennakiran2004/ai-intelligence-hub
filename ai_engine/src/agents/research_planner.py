
from src.services.llm import llm
from src.schemas.research_state import ResearchState


def research_planner(state: ResearchState):
    topic = state["topic"]
    
    prompt = f"""
    You are an expert research planner.

    Your task is to create a detailed research plan
    based on the user's topic.

    Topic: {topic}

    Divide the research into these areas:
    1. Fundamentals and concepts
    2. Technical architecture
    3. Technologies and frameworks
    4. Real-world applications
    5. Industry trends and future scope

    Provide clear and actionable research tasks.
    """

    response = llm.invoke(prompt)

    return {
        "research_plan": response.content
    }
