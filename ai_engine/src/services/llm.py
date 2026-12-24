import logging
import os
from pathlib import Path

from dotenv import load_dotenv
from langchain_openai import ChatOpenAI

logger = logging.getLogger(__name__)

load_dotenv(Path(__file__).resolve().parents[2] / ".env")

primary_llm = ChatOpenAI(model="gpt-4o-mini", temperature=0, timeout=90, max_retries=2)
fallback_llm = None

if os.getenv("ANTHROPIC_API_KEY"):
    try:
        from langchain_anthropic import ChatAnthropic

        fallback_llm = ChatAnthropic(
            model=os.getenv("ANTHROPIC_MODEL", "claude-haiku-5-5"),
            max_tokens=8000,
            timeout=90,
        )
    except ImportError:
        logger.warning("ANTHROPIC_API_KEY is set but langchain-anthropic is not installed.")


class FallbackChatModel:

    def _with_fallback(self, primary, fallback):
        if fallback is None:
            return primary
        return primary.with_fallbacks([fallback], exceptions_to_handle=(Exception,))

    def invoke(self, *args, **kwargs):
        return self._with_fallback(primary_llm, fallback_llm).invoke(*args, **kwargs)

    def with_structured_output(self, schema, **kwargs):
        primary = primary_llm.with_structured_output(schema, **kwargs)
        fallback = fallback_llm.with_structured_output(schema, **kwargs) if fallback_llm else None
        return self._with_fallback(primary, fallback)


llm = FallbackChatModel()
