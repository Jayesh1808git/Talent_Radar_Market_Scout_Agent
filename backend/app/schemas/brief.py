
from typing import Literal

from pydantic import BaseModel, Field


ConfidenceLevel = Literal["high", "medium", "low"]

HiringOutlookType = Literal[
    "Favourable",
    "Competitive",
    "Hard to fill",
]


class MarketInsight(BaseModel):
    finding: str
    evidence_count: int = Field(ge=0)
    confidence: ConfidenceLevel
    confidence_reason: str


class MarketRecommendation(BaseModel):
    suggested_job_title: str
    salary_band: str
    top_skills: list[str] = Field(default_factory=list)


class HiringOutlook(BaseModel):
    category: HiringOutlookType
    reason: str


class RunNotes(BaseModel):
    questions_asked: list[str] = Field(default_factory=list)
    answers_received: list[str] = Field(default_factory=list)
    postings_analysed: int = Field(ge=0)
    assumptions: list[str] = Field(default_factory=list)


class MarketBrief(BaseModel):
    role: str
    location: str
    summary: str
    insights: list[MarketInsight]
    recommendations: MarketRecommendation
    hiring_outlook: HiringOutlook
    run_notes: RunNotes
    report_date: str
