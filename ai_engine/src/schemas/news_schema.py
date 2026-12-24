from pydantic import BaseModel, Field


class ArticleRelevance(BaseModel):
    id: int = Field(description="The id of the article")
    relevance_score: int = Field(
        ge=1,
        le=10,
        description="Relevance score from 1 to 10"
    )
    reason: str = Field(
        description="Why this article is relevant to the user's selected topics"
    )


class ArticleRankingResult(BaseModel):
    rankings: list[ArticleRelevance]
