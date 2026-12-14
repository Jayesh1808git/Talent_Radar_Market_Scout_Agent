from pydantic import BaseModel, Field
from typing import Optional


class JobPosting(BaseModel):
    # Unique ID provided by Adzuna
    job_id: str

    title: str
    company: str = "Unknown"
    location: str = "Unknown"

    description: str = ""

    # Keep salary values optional because many postings don't disclose pay.
    salary_min: Optional[float] = None
    salary_max: Optional[float] = None

    currency: str = "INR"

    employment_type: Optional[str] = None
    posted_date: Optional[str] = None

    job_url: Optional[str] = None

    # Useful when checking salary reliability.
    salary_is_predicted: bool = False
    salary_period: Optional[str] = None