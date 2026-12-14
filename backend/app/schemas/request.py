
from typing import Literal

from pydantic import BaseModel, Field, ConfigDict


class HiringRequest(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    role: str = Field(
        min_length=2,
        max_length=150,
        description="Hiring role, e.g. Data Analyst"
    )

    location: str = Field(
        min_length=2,
        max_length=150,
        description="Target hiring location"
    )

    seniority: str | None = None

    employment_type: Literal[
        "full_time",
        "part_time",
        "contract",
        "internship",
        "any"
    ] = "any"

    work_mode: Literal[
        "remote",
        "hybrid",
        "onsite",
        "any"
    ] = "any"

    currency: str = "INR"

    additional_details: str | None = None
