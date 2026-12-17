
from pydantic import BaseModel, Field
from typing import Literal


class SourceCredibility(BaseModel):
    url: str = Field(
        description="Original article URL"
    )

    domain: str = Field(
        description="Domain of the publishing website"
    )

    category: Literal[
        "Established",
        "Needs Review",
        "Low Confidence"
    ] = Field(
        description="Source credibility category"
    )

    explanation: str = Field(
        description="Evidence-based explanation of the assessment"
    )


class SourceCredibilityResult(BaseModel):
    sources: list[SourceCredibility]
