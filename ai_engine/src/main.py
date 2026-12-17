
# # # from src.services.llm import llm

# # # response = llm.invoke(
# # #     "What is Agentic AI? Explain in simple words."
# # # )

# # # print(response.content)



# # from src.agents.technical_researcher import technical_researcher

# # initial_state = {
# #     "topic": "Agentic AI",
# #     "research_plan": """
# #     1. Study Agentic AI architecture.
# #     2. Understand LLMs, tools and memory.
# #     3. Research LangGraph and AutoGen.
# #     """,
# #     "technical_research": "",
# #     "industry_research": "",
# #     "fact_check": "",
# #     "final_report": ""
# # }

# # result = technical_researcher(initial_state)

# # print("\nTECHNICAL RESEARCH:\n")
# # print(result["technical_research"])



# # from src.agents.industry_researcher import industry_researcher

# # initial_state = {
# #     "topic": "Agentic AI",
# #     "research_plan": """
# #     1. Study Agentic AI architecture.
# #     2. Understand its applications.
# #     3. Research companies adopting Agentic AI.
# #     4. Analyze industry trends.
# #     """,
# #     "technical_research": "",
# #     "industry_research": "",
# #     "fact_check": "",
# #     "final_report": ""
# # }

# # result = industry_researcher(initial_state)

# # print("\nINDUSTRY RESEARCH:\n")
# # print(result["industry_research"])


# from src.agents.research_planner import research_planner
# from src.agents.technical_researcher import technical_researcher
# from src.agents.industry_researcher import industry_researcher
# from src.agents.fact_checker import fact_checker
# from src.agents.report_writer import report_writer


# state = {
#     "topic": "Agentic AI",
#     "research_plan": "",
#     "technical_research": "",
#     "technical_sources": [],
#     "industry_research": "",
#     "industry_sources": [],
#     "fact_check": "",
#     "final_report": ""
# }


# # 1. Generate research plan
# state.update(research_planner(state))

# # 2. Perform technical research
# state.update(technical_researcher(state))

# # 3. Perform industry research
# state.update(industry_researcher(state))

# # 4. Verify research
# state.update(fact_checker(state))

# # 5. Generate final report
# state.update(report_writer(state))


# print("\nFINAL RESEARCH REPORT\n")
# print(state["final_report"])



from src.workflows.research_workflow import build_research_workflow


# Build the LangGraph application
app = build_research_workflow()

topic = input("Enter your research topic: ")

# Initial shared state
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


# Execute the complete workflow
result = app.invoke(initial_state)

print("\nResearch Claims:")
print(result["research_claims"])

print("\nFact Check Results:")
print(result["fact_check"])

print("\nRetry Count:")
print(result["retry_count"])

print("\nFinal Report:")
print(result["final_report"])

# Display the final report
print("\n========== FINAL RESEARCH REPORT ==========\n")

print(result["final_report"])
