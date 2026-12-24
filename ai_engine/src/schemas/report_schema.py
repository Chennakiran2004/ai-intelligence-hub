from pydantic import BaseModel, Field


class ReportOutput(BaseModel):
    summary: str = Field(description="The direct answer in 2-3 plain sentences")
    key_points: list[str] = Field(description="3 to 5 short points, only well-supported facts")
    report_markdown: str = Field(description="The full report in Markdown")
