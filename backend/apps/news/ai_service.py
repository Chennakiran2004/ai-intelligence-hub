
import sys
from pathlib import Path

from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parents[3]
AI_ENGINE_PATH = PROJECT_ROOT / "ai_engine"

AI_ENV_PATH = AI_ENGINE_PATH / ".env"
load_dotenv(AI_ENV_PATH)

if str(AI_ENGINE_PATH) not in sys.path:
    sys.path.insert(0, str(AI_ENGINE_PATH))


from src.workflows.news_workflow import build_news_workflow


def generate_daily_news(topics: list[str]):

    app = build_news_workflow()

    initial_state = {
        "topics": topics,
        "articles": [],
        "unique_articles": [],
        "ranked_articles": [],
        "quality_articles": [],
        "summarized_articles": [],
        "verified_articles": [],
        "credibility_checked_articles": [],
        "final_digest": "",
        "failed_topics": [],
    }

    result = app.invoke(initial_state)

    return result
