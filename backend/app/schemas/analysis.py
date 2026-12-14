from pydantic import BaseModel, Field


class JobSkillExtraction(BaseModel):
    """Skills found in one job posting."""

    job_id: str
    skills: list[str] = Field(default_factory=list)


class BatchSkillAnalysis(BaseModel):
    """Skill extraction results for one batch."""

    job_skills: list[JobSkillExtraction] = Field(default_factory=list)


class SkillFrequency(BaseModel):
    """How often a skill appears across unique postings."""

    skill: str
    count: int
    percentage: float


class MarketAnalysis(BaseModel):
    """Combined analysis of all job postings."""

    total_postings: int
    skills: list[SkillFrequency] = Field(default_factory=list)
    demand: dict = Field(default_factory=dict)
    compensation: dict = Field(default_factory=dict)
    batch_count: int = 0