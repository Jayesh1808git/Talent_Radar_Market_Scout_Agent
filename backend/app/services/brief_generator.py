
import json
import logging
import re
from datetime import datetime, timezone
from typing import Literal

from pydantic import (
    BaseModel,
    Field,
    AliasChoices,
    field_validator,
)
from langchain_groq import ChatGroq

from app.config import get_settings
from app.schemas.brief import (
    MarketBrief,
    MarketInsight,
    MarketRecommendation,
    HiringOutlook,
    RunNotes,
)

logger = logging.getLogger(__name__)


# ---------------------------------------------------------
# 1. Intermediate LLM response schema
# ---------------------------------------------------------

class BriefInterpretation(BaseModel):
    summary: str

    demand_interpretation: str = "Demand interpretation unavailable."
    skills_interpretation: str = "Skills interpretation unavailable."

    suggested_job_title: str = Field(
        validation_alias=AliasChoices(
            "suggested_job_title",
            "job_title",
        )
    )

    hiring_outlook: Literal[
        "Favourable",
        "Competitive",
        "Hard to fill",
    ] = Field(
        validation_alias=AliasChoices(
            "hiring_outlook",
            "outlook",
        )
    )

    outlook_reason: str = Field(
        validation_alias=AliasChoices(
            "outlook_reason",
            "outlook_explanation",
        )
    )

    @field_validator("hiring_outlook", mode="before")
    @classmethod
    def normalize_outlook(cls, value):
        value = str(value).strip().lower()

        mapping = {
            "favourable": "Favourable",
            "favorable": "Favourable",
            "strong": "Favourable",
            "competitive": "Competitive",
            "moderate": "Competitive",
            "hard to fill": "Hard to fill",
            "difficult to fill": "Hard to fill",
            "limited": "Hard to fill",
        }

        return mapping.get(value, "Competitive")


# ---------------------------------------------------------
# 2. Parse ordinary LLM JSON responses
# ---------------------------------------------------------

def parse_interpretation(content) -> BriefInterpretation:

    if isinstance(content, list):
        content = "".join(
            item.get("text", "") if isinstance(item, dict)
            else str(item)
            for item in content
        )

    if not isinstance(content, str):
        raise ValueError("Unsupported LLM response format.")

    content = content.strip()

    content = re.sub(
        r"^```(?:json)?\s*",
        "",
        content,
        flags=re.IGNORECASE,
    )
    content = re.sub(r"\s*```$", "", content)

    start = content.find("{")

    if start == -1:
        raise ValueError("No JSON object found in LLM response.")

    parsed, _ = json.JSONDecoder().raw_decode(content[start:])

    return BriefInterpretation.model_validate(parsed)


# ---------------------------------------------------------
# 3. Extract available aggregated skills
# ---------------------------------------------------------

def get_top_skills(statistics: dict, limit: int = 10) -> list[str]:

    skills = statistics.get("skills", [])

    if not isinstance(skills, list):
        return []

    normalized = []

    for item in skills:
        if isinstance(item, dict):
            skill = item.get("skill")
            count = item.get("count", 0)

            if skill:
                normalized.append({
                    "skill": str(skill),
                    "count": int(count or 0),
                })

        elif isinstance(item, str):
            normalized.append({
                "skill": item,
                "count": 0,
            })

    normalized.sort(
        key=lambda item: item["count"],
        reverse=True,
    )

    return [
        item["skill"]
        for item in normalized[:limit]
    ]


# ---------------------------------------------------------
# 4. Build evidence-based market insights
# ---------------------------------------------------------

def build_evidence_insights(statistics: dict) -> list[MarketInsight]:

    demand = statistics.get("demand", {})
    compensation = statistics.get("compensation", {})

    skills = statistics.get("skills", [])

    total = demand.get("total_postings", 0)
    recent = demand.get("postings_in_last_7_days", 0)

    salary_count = compensation.get("jobs_with_salary", 0)

    insights = []

    # Demand insight
    insights.append(
        MarketInsight(
            finding=(
                f"{recent} of {total} postings were published "
                "within the last seven days."
            ),
            evidence_count=total,
            confidence="medium" if total >= 30 else "low",
            confidence_reason=(
                "Based on the observed job posting sample, "
                "not the entire labour market."
            ),
        )
    )

    # Skills insights
    top_skills = get_top_skills(statistics, limit=3)

    skill_items = [
        item for item in skills
        if isinstance(item, dict) and item.get("skill")
    ]

    if skill_items:

        for item in skill_items[:3]:

            skill = item["skill"]
            count = int(item.get("count", 0) or 0)

            insights.append(
                MarketInsight(
                    finding=f"{skill} appears in {count} job postings.",
                    evidence_count=count,
                    confidence=(
                        "high" if count >= 15
                        else "medium" if count >= 5
                        else "low"
                    ),
                    confidence_reason=(
                        "Confidence reflects the number of postings "
                        "supporting this skill observation."
                    ),
                )
            )

    else:
        insights.append(
            MarketInsight(
                finding="Skill frequency data was not available for this run.",
                evidence_count=0,
                confidence="low",
                confidence_reason=(
                    "Skill extraction or aggregation results were not "
                    "provided to the market statistics."
                ),
            )
        )

    # Salary insight
    insights.append(
        MarketInsight(
            finding=(
                f"{salary_count} of {total} postings disclose salary "
                f"({compensation.get('pay_disclosure_percentage', 0)}%)."
            ),
            evidence_count=total,
            confidence="medium" if total >= 30 else "low",
            confidence_reason=(
                "Disclosure is measured from collected postings; "
                "disclosed salaries may not represent the entire market."
            ),
        )
    )

    return insights


# ---------------------------------------------------------
# 5. Calculate salary band from comparable salary groups
# ---------------------------------------------------------

def get_salary_band(statistics: dict) -> str:

    groups = statistics.get(
        "compensation", {}
    ).get("comparable_salary_groups", [])

    if not groups:
        return "Insufficient comparable salary data"

    group = max(
        groups,
        key=lambda item: item.get("sample_size", 0),
    )

    q1 = group.get("q1")
    q3 = group.get("q3")

    if q1 is None or q3 is None:
        return "Insufficient comparable salary data"

    currency = group.get("currency", "")
    period = group.get("period", "")

    return (
        f"{currency} {q1:,.0f}–{q3:,.0f} "
        f"per {period}"
    )


# ---------------------------------------------------------
# 6. Deterministic fallback if Groq fails
# ---------------------------------------------------------

def generate_fallback_interpretation(
    request: dict,
    statistics: dict,
) -> BriefInterpretation:

    demand = statistics.get("demand", {})

    total = demand.get("total_postings", 0)
    recent = demand.get("postings_in_last_7_days", 0)

    top_skills = get_top_skills(statistics, limit=5)

    role = request.get("role", "Requested role")
    location = request.get("location", "Requested location")

    outlook = "Competitive"

    if total < 10:
        outlook = "Hard to fill"

    skills_text = (
        ", ".join(top_skills)
        if top_skills
        else "skill frequency data is unavailable"
    )

    return BriefInterpretation(
        summary=(
            f"The dataset contains {total} {role} postings in "
            f"{location}. {recent} were published in the last "
            "seven days. These findings describe observed "
            "advertisements, not total market supply."
        ),
        demand_interpretation=(
            f"{total} postings were collected, including "
            f"{recent} recent postings."
        ),
        skills_interpretation=(
            f"Frequently requested skills include {skills_text}."
        ),
        suggested_job_title=role,
        hiring_outlook=outlook,
        outlook_reason=(
            "This is a directional assessment based on observed "
            "job postings. Candidate supply was not independently measured."
        ),
    )


# ---------------------------------------------------------
# 7. Main report generator
# ---------------------------------------------------------

def generate_market_brief(
    request: dict,
    market_statistics: dict,
) -> dict:

    settings = get_settings()

    demand = market_statistics.get("demand", {})
    compensation = market_statistics.get("compensation", {})

    total = demand.get("total_postings", 0)
    recent = demand.get("postings_in_last_7_days", 0)

    top_skills = get_top_skills(market_statistics)

    # Compact input for the LLM.
    compact_data = {
        "total_postings": total,
        "recent_postings": recent,
        "unique_employers": demand.get("unique_employers", 0),
        "top_employers": demand.get("top_employers", [])[:5],
        "top_skills": market_statistics.get("skills", [])[:5],
        "salary_disclosure_percentage": (
            compensation.get("pay_disclosure_percentage", 0)
        ),
        "comparable_salary_groups": (
            compensation.get("comparable_salary_groups", [])
        ),
    }

    prompt = f"""
You are an expert talent market analyst.

Analyze this hiring request and its collected market statistics.

Hiring request:
{json.dumps(request, indent=2, default=str)}

Market statistics:
{json.dumps(compact_data, indent=2, default=str)}

Return ONLY one valid JSON object with exactly these fields:

{{
    "summary": "A concise market summary",
    "demand_interpretation": "Interpretation of hiring demand",
    "skills_interpretation": "Interpretation of in-demand skills",
    "suggested_job_title": "Recommended job title",
    "hiring_outlook": "Favourable, Competitive, or Hard to fill",
    "outlook_reason": "Evidence-based explanation"
}}

Rules:
- Do not use Markdown.
- Do not include text before or after the JSON.
- Do not invent salary figures or job statistics.
- Do not claim candidate shortages based only on job posting volume.
- If skill data is unavailable, explicitly say so.
- Keep the summary concise.
"""

    # Always prepare deterministic fallback first.
    interpretation = generate_fallback_interpretation(
        request,
        market_statistics,
    )

    # Attempt LLM interpretation.
    try:
        llm = ChatGroq(
            model=settings.groq_model,
            api_key=settings.groq_api_key,
            temperature=0,
            max_tokens=700,
        )

        response = llm.invoke(prompt)

        logger.info("Brief response: %s", repr(response.content))
        logger.info(
            "Brief finish reason: %s",
            response.response_metadata.get("finish_reason"),
        )

        interpretation = parse_interpretation(response.content)

    except Exception:
        logger.exception(
            "LLM interpretation failed. Using deterministic fallback."
        )

    # Build final report regardless of LLM success or failure.
    final_brief = MarketBrief(
        role=request.get("role", "Unknown Role"),
        location=request.get("location", "Unknown Location"),

        summary=interpretation.summary,

        insights=build_evidence_insights(market_statistics),

        recommendations=MarketRecommendation(
            suggested_job_title=interpretation.suggested_job_title,
            salary_band=get_salary_band(market_statistics),
            top_skills=top_skills,
        ),

        hiring_outlook=HiringOutlook(
            category=interpretation.hiring_outlook,
            reason=interpretation.outlook_reason,
        ),

        run_notes=RunNotes(
            questions_asked=request.get("questions_asked", []),
            answers_received=request.get("answers_received", []),
            postings_analysed=total,
            assumptions=request.get("assumptions", []),
        ),

        report_date=datetime.now(timezone.utc).strftime("%Y-%m-%d"),
    )

    return final_brief.model_dump()
