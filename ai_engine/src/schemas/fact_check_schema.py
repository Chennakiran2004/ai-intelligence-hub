from pydantic import BaseModel, Field
from typing import Literal

class ClaimVerification(BaseModel):

    claim: str = Field(
        description="The factual claim being verified"
    )

    status: Literal[
        "Supported",
        "Contradicted",
        "Unverified"
    ] = Field(
        description = "Verification status of the claim"
    )

    explanation: str = Field(
        description = "Source URLs supporting the verification"
    )

    sources: list[str] = Field(
        description = "Source URLs supporting the verification"
    )

class FactCheckResult(BaseModel):

    claims: list[ClaimVerification] = Field(
        description = "List of factual claims and their verification results"
    )


class ResearchClaims(BaseModel):

    claims: list[str] = Field(
        description = "Important factual claims identified from the research"
    )
