from pathlib import Path

from langchain_tavily import TavilySearch
from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parents[2] / ".env", override=True)

search_tool = TavilySearch(
    max_results=5
)


def web_search(query: str) -> list[dict]:
    results = search_tool.invoke({
        "query": query
    })

    # TavilySearch can return a structured error instead of raising. Do not turn
    # provider/network failures into a successful search with zero articles.
    if isinstance(results, dict) and results.get("error"):
        error = results["error"]
        if isinstance(error, BaseException):
            raise error
        raise RuntimeError(f"Tavily search failed: {error}")
    if not isinstance(results, dict):
        raise RuntimeError("Tavily search returned an invalid response.")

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
