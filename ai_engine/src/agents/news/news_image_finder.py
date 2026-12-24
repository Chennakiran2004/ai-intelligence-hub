from src.schemas.news_state import NewsState
from src.services.page_image import find_page_image
from src.services.parallel import parallel_map


def news_image_finder(state: NewsState):
    articles = state["quality_articles"]
    images = parallel_map(lambda article: find_page_image(article["url"]), articles, workers=6)
    return {"quality_articles": [{**article, "image_url": image} for article, image in zip(articles, images)]}
