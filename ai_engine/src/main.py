from src.workflows.research_workflow import build_research_workflow


app = build_research_workflow()

topic = input("Enter your research topic: ")

initial_state = {
    "topic": topic,
    "research_plan": "",
    "technical_research": "",
    "technical_sources": [],
    "industry_research": "",
    "industry_sources": [],
    "fact_check": "",
    "additional_research": "",
    "additional_sources": [],
    "retry_count": 0,
    "research_claims": [],
    "final_report": ""
}


result = app.invoke(initial_state)

print("\nResearch Claims:")
print(result["research_claims"])

print("\nFact Check Results:")
print(result["fact_check"])

print("\nRetry Count:")
print(result["retry_count"])

print("\nFinal Report:")
print(result["final_report"])

print("\n========== FINAL RESEARCH REPORT ==========\n")

print(result["final_report"])
