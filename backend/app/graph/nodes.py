
from typing import Any

from app.graph.state import TalentScoutState
from app.schemas.search_plan import SearchPlan
from langgraph.types import interrupt
from app.services.brief_generator import generate_market_brief
from app.services.job_search_agent import search_jobs_with_agent
from app.graph.edges import get_clarification_gaps

def intake_node(state: TalentScoutState) -> dict[str, Any]:
    """Validate and prepare the incoming hiring request."""

    request = state["request"]

    return {
        "status": "request_received",
        "retry_count": 0,
        "seen_job_ids": [],
        "clarification_required": False,
        "run_notes": [
            f"Received hiring request for "
            f"{request['role']} in {request['location']}."
        ],
    }


def clarification_node(state: TalentScoutState) -> dict:
    request = dict(state.get("request", {}))

    gaps = get_clarification_gaps(request)
    round_number = state.get("clarification_round", 0) + 1

    questions = []

    if "role_specialization" in gaps:
        questions.append(
            "What type of role do you mean? "
            "For example: Software Engineer, Civil Engineer, "
            "Mechanical Engineer, or another specialization."
        )

    if "location_scope" in gaps:
        questions.append(
            f"Should the search cover all of {request.get('location', 'this location')} "
            "or a specific city/area?"
        )

    if request.get("seniority") is None:
        # Seniority is optional, so do not force an answer.
        pass

    # Never ask more than three questions.
    questions = questions[:3]

    answer = interrupt({
        "type": "clarification",
        "message": "Please clarify the following details before I search.",
        "current_request": request,
        "questions": questions,
        "required_fields": gaps,
        "round": round_number,
    })

    if not isinstance(answer, dict):
        return {
            "clarification_round": round_number,
            "clarification_required": True,
            "clarification_questions": questions,
            "status": "clarification_invalid",
            "run_notes": [
                "Clarification response was invalid; another response is required."
            ],
        }

    updated_request = {**request, **answer}
    # Support a specialization answer from the frontend.
    if answer.get("specialization") and not answer.get("role"):
        updated_request["role"] = (
            f"{answer['specialization']} {request.get('role', '')}"
        ).strip()

    # Support an explicit location scope.
    if answer.get("location_scope"):
        updated_request["location_scope"] = answer["location_scope"]

    # Record the exact questions and answers.
    previous_questions = state.get("clarification_questions", [])
    previous_answers = dict(state.get("clarification_answers", {}))

    for question in questions:
        # Match answers by the field that was requested.
        if "role_specialization" in gaps and (
            "What type of role" in question
        ):
            value = answer.get("role") or answer.get("specialization")
            if value:
                previous_answers[question] = value

        elif "location_scope" in gaps and (
            "Should the search cover" in question
        ):
            value = (
                answer.get("location")
                or answer.get("location_scope")
            )
            if value:
                previous_answers[question] = value

    updated_questions = previous_questions + questions

    return {
        "request": updated_request,
        "clarification_round": round_number,
        "clarification_required": True,
        "clarification_questions": updated_questions,
        "clarification_answers": previous_answers,
        "status": "clarification_received",
        "run_notes": [
            f"Received clarification response in round {round_number}."
        ],
    }

def clarification_unresolved_node(state: TalentScoutState) -> dict:
    gaps = get_clarification_gaps(state.get("request", {}))

    return {
        "clarification_unresolved": True,
        "clarification_required": True,
        "status": "clarification_unresolved",
        "errors": [
            f"Could not resolve these request ambiguities: {', '.join(gaps)}"
        ],
        "run_notes": [
            "Research stopped because the hiring request remained ambiguous "
            "after two clarification rounds."
        ],
    }
def search_planning_node(
    state: TalentScoutState,
) -> dict[str, Any]:
    """Generate an initial search plan."""

    request = state["request"]

    plan = SearchPlan(
        search_titles=[request["role"]],
        location=request["location"],
        country="in",
        target_postings=100,
        seniority=request.get("seniority"),
        work_mode=request.get("work_mode", "any"),
        employment_type=request.get("employment_type", "any"),
        currency=request.get("currency", "INR"),
    )

    return {
        "search_plan": plan.model_dump(),
        "status": "search_plan_created",
        "run_notes": [
            "Initial search plan generated using request details."
        ],
    }





def analyze_market_node(
    state: TalentScoutState,
) -> dict[str, Any]:
    """Placeholder for market analysis."""

    return {
        "market_statistics": {},
        "status": "analysis_pending",
    }





def generate_brief_node(state: TalentScoutState):
    request = dict(state.get("request", {}))
    market_statistics = state.get("market_statistics", {})

    search_plan = state.get("search_plan", {})

    # Pass actual human-in-the-loop information to the brief generator.
    request["questions_asked"] = state.get(
        "clarification_questions", []
    )

    answers = state.get("clarification_answers", {})

    request["answers_received"] = [
        f"{question}: {answer}"
        for question, answer in answers.items()
    ]

    request["assumptions"] = search_plan.get(
        "assumptions", []
    )

    try:
        final_brief = generate_market_brief(
            request=request,
            market_statistics=market_statistics,
        )

        return {
            "final_brief": final_brief,
            "status": "completed",
            "run_notes": [
                "Final market brief generated successfully."
            ],
        }

    except Exception as exc:
        return {
            "status": "brief_generation_failed",
            "errors": [str(exc)],
            "run_notes": [
                "Final market brief generation failed."
            ],
        }



def approve_search_plan_node(state: TalentScoutState) -> dict:
    search_plan = state["search_plan"]

    decision = interrupt({
        "type": "search_plan_approval",
        "message": "Review the search plan before job listings are fetched.",
        "search_plan": search_plan,
        "actions": ["approve", "reject"],
    })

    if not isinstance(decision, dict):
        return {
            "plan_approved": False,
            "status": "approval_invalid",
            "run_notes": ["Invalid search-plan approval response."],
        }

    approved = decision.get("approved") is True

    return {
        "plan_approved": approved,
        "approval_feedback": str(decision.get("feedback", "")),
        "status": "approved" if approved else "rejected",
        "run_notes": [
            "Search plan approved by user."
            if approved
            else "Search plan rejected by user."
        ],
    }

async def fetch_jobs_node(state: TalentScoutState) -> dict:
    """
    Fetch jobs through a model-directed Adzuna tool call.

    The model decides to invoke the jobs API.
    Python handles pagination and deduplication.
    """

    search_plan = state["search_plan"]

    jobs = list(state.get("postings", []))
    seen_job_ids = set(state.get("seen_job_ids", []))

    target = search_plan.get("target_postings", 100)
    location = search_plan["location"]
    country = search_plan.get("country", "in")

    titles = search_plan.get("search_titles", [])
    keywords = search_plan.get("search_keywords", [])

    queries = list(dict.fromkeys(titles + keywords))
    new_job_count = 0

    try:
        for query in queries:

            if len(jobs) >= target:
                break

            page = 1

            while len(jobs) < target:

                # IMPORTANT:
                # This calls the model-bound Adzuna agent,
                # not the Adzuna tool directly.
                result = await search_jobs_with_agent(
                    query=query,
                    location=location,
                    country=country,
                    employment_type=search_plan.get(
                        "employment_type", "any"
                    ),
                    page=page,
                    results_per_page=50,
                    max_days_old=search_plan.get(
                        "date_range_days", 30
                    ),
                )

                if result.get("error"):
                    raise RuntimeError(result["error"])

                page_jobs = result.get("results", [])

                if not page_jobs:
                    break

                for job in page_jobs:

                    job_id = str(job.get("job_id", ""))

                    if not job_id or job_id in seen_job_ids:
                        continue

                    seen_job_ids.add(job_id)
                    jobs.append(job)
                    new_job_count += 1

                    if len(jobs) >= target:
                        break

                if len(page_jobs) < 50:
                    break

                page += 1

        return {
            "postings": jobs,
            "seen_job_ids": list(seen_job_ids),
            "status": "jobs_fetched",
            "run_notes": [
                f"Fetched {new_job_count} new jobs through "
                f"model-directed Adzuna tool calls. "
                f"Total unique postings: {len(jobs)}."
            ],
        }

    except Exception as exc:

        return {
            "postings": jobs,
            "seen_job_ids": list(seen_job_ids),
            "errors": [
                f"Job fetching failed: {str(exc)}"
            ],
            "status": "fetch_failed",
            "run_notes": [
                f"Model-directed Adzuna search failed: {str(exc)}"
            ],
        }


def broaden_search_node(state: TalentScoutState) -> dict:
    """
    Broaden the search when the number of unique postings is too low.

    Each retry adds alternative search terms or relaxes the date range.
    """

    search_plan = dict(state["search_plan"])
    retry_count = state.get("retry_count", 0) + 1

    original_titles = search_plan.get("search_titles", [])
    original_keywords = search_plan.get("search_keywords", [])

    # Simple, transparent broadening strategy.
    if retry_count == 1:
        new_titles = original_titles + [
            f"{title} Developer" for title in original_titles
        ]
        new_keywords = original_keywords + ["machine learning", "generative AI"]

    else:
        new_titles = original_titles + [
            f"{title} Specialist" for title in original_titles
        ]
        new_keywords = original_keywords + ["artificial intelligence", "LLM"]

    # Remove duplicate search terms while preserving order.
    search_plan["search_titles"] = list(dict.fromkeys(new_titles))
    search_plan["search_keywords"] = list(dict.fromkeys(new_keywords))

    # A wider date range can uncover older but still relevant postings.
    search_plan["date_range_days"] = min(
        search_plan.get("date_range_days", 30) * 2,
        90,
    )

    return {
        "search_plan": search_plan,
        "retry_count": retry_count,
        "status": "search_broadened",
        "run_notes": [
            f"Search broadened. Retry {retry_count} of 2."
        ],
    }