from langgraph.graph import StateGraph, START, END

from src.schemas.news_state import NewsState

from src.agents.news.news_fetcher import news_fetcher
from src.agents.news.news_deduplicator import news_deduplicator
from src.agents.news.news_ranker import news_ranker
from src.agents.news.news_quality_filter import news_quality_filter
from src.agents.news.news_summarizer import news_summarizer
from src.agents.news.news_image_finder import news_image_finder
from src.agents.news.news_fact_checker import news_fact_checker
from src.agents.news.source_credibility_checker import source_credibility_checker
from src.agents.news.daily_digest_writer import daily_digest_writer


def build_news_workflow():
    builder = StateGraph(NewsState)

    builder.add_node("news_fetcher", news_fetcher)
    builder.add_node("news_deduplicator", news_deduplicator)
    builder.add_node("news_ranker", news_ranker)
    builder.add_node("news_quality_filter", news_quality_filter)
    builder.add_node("news_image_finder", news_image_finder)
    builder.add_node("news_summarizer", news_summarizer)
    builder.add_node("news_fact_checker", news_fact_checker)
    builder.add_node("source_credibility_checker", source_credibility_checker)
    builder.add_node("daily_digest_writer", daily_digest_writer)

    builder.add_edge(START, "news_fetcher")
    builder.add_edge("news_fetcher", "news_deduplicator")
    builder.add_edge("news_deduplicator", "news_ranker")
    builder.add_edge("news_ranker", "news_quality_filter")
    builder.add_edge("news_quality_filter", "news_image_finder")
    builder.add_edge("news_image_finder", "news_summarizer")
    builder.add_edge("news_summarizer", "news_fact_checker")
    builder.add_edge("news_fact_checker", "source_credibility_checker")
    builder.add_edge("source_credibility_checker", "daily_digest_writer")
    builder.add_edge("daily_digest_writer", END)

    return builder.compile()
