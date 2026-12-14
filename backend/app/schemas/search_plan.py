
from pydantic import BaseModel, Field


class SearchPlan(BaseModel):
    search_titles: list[str] = Field(
        min_length=1,
        description="Alternative job titles to search"
    )

    location: str

    country: str = "in"

    date_range_days: int = Field(
        default=30,
        ge=1,
        le=365
    )

    target_postings: int = Field(
        default=100,
        ge=1,
        le=1000
    )

    seniority: str | None = None

    work_mode: str = "any"

    employment_type: str = "any"

    currency: str = "INR"

    search_keywords: list[str] = Field(default_factory=list)

    assumptions: list[str] = Field(default_factory=list)
