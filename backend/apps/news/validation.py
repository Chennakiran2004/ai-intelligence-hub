from datetime import date, datetime
from numbers import Real
from urllib.parse import urlsplit


def validate_news_article(article, index, selected_topics):
    if not isinstance(article, dict):
        raise ValueError(f"Article at index {index} is not an object.")
    for field in ("title", "url", "topic", "content"):
        if not isinstance(article.get(field), str) or not article[field].strip():
            raise ValueError(f"Article at index {index} has a missing or invalid '{field}'.")
    parsed_url = urlsplit(article["url"].strip())
    if parsed_url.scheme not in {"http", "https"} or not parsed_url.netloc:
        raise ValueError(f"Article at index {index} has an invalid HTTP(S) URL.")
    if article["topic"] not in selected_topics:
        raise ValueError(f"Article at index {index} has a topic outside the requested topics.")
    for field in ("summary", "key_takeaway", "relevance_reason"):
        if field in article and not isinstance(article[field], str):
            raise ValueError(f"Article at index {index} has an invalid '{field}'.")
    score = article.get("relevance_score", 0)
    if isinstance(score, bool) or not isinstance(score, Real):
        raise ValueError(f"Article at index {index} has an invalid relevance_score.")
    if not isinstance(article.get("fact_check", []), list):
        raise ValueError(f"Article at index {index} has an invalid fact_check list.")
    for claim_index, claim in enumerate(article.get("fact_check", [])):
        if not isinstance(claim, dict):
            raise ValueError(f"Article at index {index} fact_check[{claim_index}] is not an object.")
        if not isinstance(claim.get("claim"), str) or claim.get("status") not in {"Supported", "Contradicted", "Unverified"}:
            raise ValueError(f"Article at index {index} fact_check[{claim_index}] has invalid claim/status fields.")
        if not isinstance(claim.get("explanation"), str) or not isinstance(claim.get("sources"), list) or any(not isinstance(source, str) for source in claim["sources"]):
            raise ValueError(f"Article at index {index} fact_check[{claim_index}] has invalid explanation/source fields.")
    credibility = article.get("source_credibility", {})
    if not isinstance(credibility, dict):
        raise ValueError(f"Article at index {index} has invalid source credibility data.")
    if credibility:
        if any(not isinstance(credibility.get(field), str) or not credibility[field].strip() for field in ("url", "domain", "category", "explanation")):
            raise ValueError(f"Article at index {index} has incomplete source credibility data.")
        if credibility["category"] not in {"Established", "Needs Review", "Low Confidence"}:
            raise ValueError(f"Article at index {index} has an unknown source credibility category.")
    published_date = article.get("published_date")
    if published_date is not None:
        if not isinstance(published_date, (str, date, datetime)):
            raise ValueError(f"Article at index {index} has an invalid published_date.")
        if isinstance(published_date, str):
            try:
                datetime.fromisoformat(published_date.replace("Z", "+00:00"))
            except ValueError:
                try:
                    date.fromisoformat(published_date)
                except ValueError as exc:
                    raise ValueError(f"Article at index {index} has an invalid published_date.") from exc
    return article
