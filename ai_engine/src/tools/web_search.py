from datetime import timezone
from email.utils import parsedate_to_datetime
from functools import lru_cache
from pathlib import Path

from dotenv import load_dotenv
from langchain_tavily import TavilySearch

load_dotenv(Path(__file__).resolve().parents[2] / ".env")


@lru_cache(maxsize=8)
def search_tool(max_results, topic, time_range, images):
    options = {"max_results": max_results, "topic": topic}
    if time_range:
        options["time_range"] = time_range
    if images:
        options.update(include_images=True, include_image_descriptions=True)
    return TavilySearch(**options)


def normalize_date(value):
    if not value:
        return None
    try:
        parsed = parsedate_to_datetime(value)
    except (TypeError, ValueError):
        return value if str(value)[:4].isdigit() else None
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=timezone.utc)
    return parsed.isoformat()


def _search(query, max_results, topic, time_range, images):
    results = search_tool(max_results, topic, time_range, images).invoke({"query": query})

    if isinstance(results, str) and "No search results found" in results:
        return {"results": []}
    if isinstance(results, dict) and results.get("error"):
        error = results["error"]
        if "No search results found" in str(error):
            return {"results": []}
        if isinstance(error, BaseException):
            raise error
        raise RuntimeError(f"Tavily search failed: {error}")
    if not isinstance(results, dict):
        raise RuntimeError("Tavily search returned an invalid response.")
    return results


def _structure(results):
    return [
        {
            "title": item.get("title") or "",
            "url": item.get("url") or "",
            "content": item.get("content") or "",
            "raw_content": None,
            "score": item.get("score") or 0,
            "published_date": normalize_date(item.get("published_date")),
        }
        for item in results.get("results", [])
        if str(item.get("url", "")).startswith(("http://", "https://"))
    ]


def web_search(query: str, max_results: int = 5, topic: str = "general", time_range: str | None = None) -> list[dict]:
    return _structure(_search(query, max_results, topic, time_range, False))


def web_search_with_images(query: str, max_results: int = 6) -> tuple[list[dict], list[dict]]:
    results = _search(query, max_results, "general", None, True)
    images = []
    for image in results.get("images") or []:
        image = {"url": image} if isinstance(image, str) else image
        url = str(image.get("url", ""))
        if url.startswith("https://") and len(url) <= 1000:
            images.append({"url": url, "description": (image.get("description") or "")[:200]})
    return _structure(results), images[:4]
