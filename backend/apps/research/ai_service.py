import sys
from pathlib import Path
from datetime import date, datetime
from numbers import Real
from urllib.parse import urlsplit

from django.conf import settings
from dotenv import load_dotenv


AI_ENGINE_PATH = (
    Path(settings.BASE_DIR).parent / "ai_engine"
)

if str(AI_ENGINE_PATH) not in sys.path:
    sys.path.insert(0, str(AI_ENGINE_PATH))


load_dotenv(AI_ENGINE_PATH / ".env")


def validate_research_result(result):
    if not isinstance(result, dict):
        raise ValueError("Research workflow returned an invalid result object.")
    report = result.get("final_report")
    if not isinstance(report, str) or not report.strip():
        raise ValueError("Research workflow returned an empty or invalid final_report.")

    source_fields = ("technical_sources", "industry_sources", "additional_sources")
    for field in source_fields:
        sources = result.get(field)
        if not isinstance(sources, list):
            raise ValueError(f"Research workflow returned invalid {field}; expected a list.")
        for index, source in enumerate(sources):
            if not isinstance(source, dict):
                raise ValueError(f"Research source {field}[{index}] is not an object.")
            for required_field in ("title", "content", "raw_content", "score", "published_date"):
                if required_field not in source:
                    raise ValueError(f"Research source {field}[{index}] is missing '{required_field}'.")
            url = source.get("url")
            parsed_url = urlsplit(url.strip()) if isinstance(url, str) else None
            if not parsed_url or parsed_url.scheme not in {"http", "https"} or not parsed_url.netloc:
                raise ValueError(f"Research source {field}[{index}] has an invalid URL.")
            source["url"] = url.strip()
            if not isinstance(source["title"], str):
                raise ValueError(f"Research source {field}[{index}] has an invalid title.")
            if not isinstance(source["content"], str):
                raise ValueError(f"Research source {field}[{index}] has invalid content.")
            if source["raw_content"] is not None and not isinstance(source["raw_content"], str):
                raise ValueError(f"Research source {field}[{index}] has invalid raw_content.")
            if isinstance(source["score"], bool) or not isinstance(source["score"], Real):
                raise ValueError(f"Research source {field}[{index}] has an invalid score.")
            published = source.get("published_date")
            if published is not None and not isinstance(published, (str, date, datetime)):
                raise ValueError(f"Research source {field}[{index}] has an invalid published_date.")
            if isinstance(published, str):
                try:
                    datetime.fromisoformat(published.replace("Z", "+00:00"))
                except ValueError:
                    try:
                        date.fromisoformat(published)
                    except ValueError as exc:
                        raise ValueError(f"Research source {field}[{index}] has an invalid published_date.") from exc

    findings = result.get("research_claims")
    if not isinstance(findings, list) or any(not isinstance(finding, str) or not finding.strip() for finding in findings):
        raise ValueError("Research workflow returned invalid findings; expected non-empty strings.")
    return result


def generate_research_report(topic):
    from src.workflows.research_workflow import (
        build_research_workflow
    )

    workflow = build_research_workflow()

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
        "final_report": "",
        "research_claims": [],
        "summary": "",
        "key_points": [],
        "claim_checks": [],
        "images": [],
    }

    result = workflow.invoke(initial_state)
    return validate_research_result(result)


def generate_quick_answer(question):
    from src.services.quick_answer import quick_answer

    return quick_answer(question)
