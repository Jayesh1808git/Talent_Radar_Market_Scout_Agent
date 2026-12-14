
from typing import Annotated, Any
from typing_extensions import TypedDict, NotRequired
from operator import add


class TalentScoutState(TypedDict):
    # Original hiring request
    request: dict[str, Any]

    # Clarification information
    clarification_questions: NotRequired[list[str]]
    clarification_answers: NotRequired[dict[str, Any]]
    clarification_required: NotRequired[bool]
    clarification_round: NotRequired[int]
    clarification_unresolved: NotRequired[bool]

    # Search planning and approval
    search_plan: NotRequired[dict[str, Any]]
    plan_approved: NotRequired[bool]
    approval_feedback: NotRequired[str]

    # Job retrieval
    postings: NotRequired[list[dict[str, Any]]]
    seen_job_ids: NotRequired[list[str]]
    retry_count: NotRequired[int]

    # Analysis
    analysis_batch: NotRequired[list[dict[str, Any]]]
    batch_index: NotRequired[int]
    analysis_results: Annotated[list[dict[str, Any]], add]

    # Aggregated results
    market_statistics: NotRequired[dict[str, Any]]

    # Final output
    final_brief: NotRequired[dict[str, Any]]
    markdown_report: NotRequired[str]

    # Execution metadata
    run_notes: Annotated[list[str], add]
    status: NotRequired[str]
    errors: Annotated[list[str], add]
