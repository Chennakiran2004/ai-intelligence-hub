
from src.workflows.news_workflow import build_news_workflow


app = build_news_workflow()

topics_input = input(
    "Enter your interests separated by commas: "
)

topics = [
    topic.strip()
    for topic in topics_input.split(",")
    if topic.strip()
]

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
    "failed_topics": []
}

result = app.invoke(initial_state)

print("\n" + "=" * 60)
print("YOUR PERSONALIZED DAILY NEWS DIGEST")
print("=" * 60)

print(result["final_digest"])
