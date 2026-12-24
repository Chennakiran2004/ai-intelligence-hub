import re

from src.services.parallel import parallel_map
from src.tools.web_search import web_search


def clean_queries(text, limit=3):
    queries = []
    for line in str(text).splitlines():
        query = re.sub(r"^\s*(?:[-*\u2022]|\d+[.)])\s*", "", line).strip().strip('"\'`').strip()
        if len(query) > 3 and not query.endswith(":"):
            queries.append(query[:380])
    return list(dict.fromkeys(queries))[:limit]


def search_all(queries):
    results = {}
    for batch in parallel_map(web_search, queries):
        for item in batch:
            results.setdefault(item["url"], item)
    return list(results.values())
