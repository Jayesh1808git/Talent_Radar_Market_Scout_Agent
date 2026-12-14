from collections import Counter

from app.graph.state import TalentScoutState
from app.services.batching import split_into_batches
from app.services.llm_analyzer import analyze_job_batch
from app.services.market_statistics import calculate_market_statistics
from app.services.skill_normalizer import normalize_skill


def prepare_analysis_node(state: TalentScoutState) -> dict:
    """
    Prepare job postings for parallel analysis.
    """

    jobs = state.get("postings", [])

    # We use batches of 50 to keep LLM requests manageable.
    batches = split_into_batches(jobs, batch_size=10)

    return {
        "status": "analysis_prepared",
        "run_notes": [
            f"Prepared {len(jobs)} postings into {len(batches)} batches."
        ],
    }


def dispatch_analysis_batches(state: TalentScoutState):
    """
    Send each batch to an independent analysis task.

    LangGraph runs the tasks in parallel.
    """

    from langgraph.types import Send

    jobs = state.get("postings", [])
    batches = split_into_batches(jobs, batch_size=10)

    if not batches:
        return [Send(
            "analyze_batch",
            {
                "analysis_batch": [],
                "batch_index": 0,
            },
        )]

    return [
        Send(
            "analyze_batch",
            {
                "analysis_batch": batch,
                "batch_index": index,
            },
        )
        for index, batch in enumerate(batches)
    ]


def analyze_batch_node(state: TalentScoutState) -> dict:
    """
    Analyze one batch and return its skill extraction results.
    """

    batch = state.get("analysis_batch", [])
    batch_index = state.get("batch_index", 0)

    if not batch:
        return {
            "analysis_results": [{
                "batch_index": batch_index,
                "job_skills": [],
            }]
        }

    try:
        result = analyze_job_batch(batch)

        # Accept only job IDs that actually belong to this batch.
        valid_ids = {
            str(job.get("job_id"))
            for job in batch
        }

        valid_job_skills = [
            item
            for item in result.get("job_skills", [])
            if str(item.get("job_id")) in valid_ids
        ]

        return {
            "analysis_results": [{
                "batch_index": batch_index,
                "job_skills": valid_job_skills,
                "error": None,
            }],
            "run_notes": [
                f"Completed skill analysis for batch {batch_index + 1}."
            ],
        }

    except Exception as exc:
        # Keep the overall market analysis alive if one batch fails.
        return {
            "analysis_results": [{
                "batch_index": batch_index,
                "job_skills": [],
                "error": str(exc),
            }],
            "errors": [
                f"Batch {batch_index + 1} skill analysis failed: {str(exc)}"
            ],
            "run_notes": [
                f"Batch {batch_index + 1} returned no skill analysis."
            ],
        }


def merge_analysis_node(state: TalentScoutState) -> dict:
    """
    Merge all batch results and calculate skill frequencies.

    A skill is counted once per job posting.
    """

    jobs = state.get("postings", [])
    batch_results = state.get("analysis_results", [])

    # job_id -> set of normalized skills
    skills_by_job = {}

    for batch in batch_results:
        for item in batch.get("job_skills", []):
            job_id = str(item.get("job_id"))

            if not job_id:
                continue

            job_skills = skills_by_job.setdefault(job_id, set())

            for skill in item.get("skills", []):
                normalized = normalize_skill(skill)

                if normalized:
                    job_skills.add(normalized)

    # Count how many unique postings mention each skill.
    skill_counts = Counter()

    for skills in skills_by_job.values():
        for skill in skills:
            skill_counts[skill] += 1

    total_jobs = len(jobs)

    skill_summary = [
        {
            "skill": skill,
            "count": count,
            "percentage": round(
                count / total_jobs * 100, 2
            ) if total_jobs else 0,
        }
        for skill, count in skill_counts.most_common(20)
    ]

    # Calculate deterministic demand and compensation statistics.
    statistics = calculate_market_statistics(jobs)
    statistics["demand"]["unique_employers"] = len(
    statistics["demand"]["top_employers"]
    )

    statistics["skills"] = skill_summary
    statistics["batch_count"] = len(batch_results)
    statistics["successfully_analyzed_jobs"] = len(skills_by_job)
    statistics["failed_batches"] = sum(
        1 for batch in batch_results if batch.get("error")
    )

    return {
        "market_statistics": statistics,
        "status": "analysis_completed",
        "run_notes": [
            f"Combined {len(batch_results)} batch results.",
            f"Identified {len(skill_summary)} distinct normalized skills.",
        ],
    }