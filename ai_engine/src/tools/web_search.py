from langchain_tavily import TavilySearch
from dotenv import load_dotenv
load_dotenv()

search_tool = TavilySearch(
    max_results=5
)


def web_search(query: str) -> list[dict]:
    results = search_tool.invoke({
        "query": query
    })

    structured_results = []

    for result in results.get("results", []):
        structured_results.append({
            "title": result.get("title", ""),
            "url": result.get("url", ""),
            "content": result.get("content", ""),
            "raw_content": result.get("raw_content"),
            "score": result.get("score", 0),
            "published_date": result.get("published_date")
        })

    return structured_results