
from app.graph.state import TalentScoutState

from app.graph.state import TalentScoutState


GENERIC_ROLES = {
    "engineer",
    "developer",
    "programmer",
    "analyst",
    "designer",
    "manager",
    "consultant",
    "scientist",
    "specialist",
}

BROAD_LOCATIONS = {
    "india",
    "united states",
    "usa",
    "uk",
    "united kingdom",
    "canada",
    "australia",
    "texas",
    "california",
    "new york state",
    "florida",
}
def get_clarification_gaps(request: dict) -> list[str]:
    """
    Return the ambiguities that prevent a useful job search.
    """

    role = str(request.get("role", "")).strip().lower()
    location = str(request.get("location", "")).strip().lower()

    gaps = []

    if not role or role in GENERIC_ROLES:
        gaps.append("role_specialization")

    location_scope = str(request.get("location_scope", "")).strip().lower()

    if not location or (
        location in BROAD_LOCATIONS
        and location_scope not in {"statewide", "countrywide", "nationwide", "entire region"}
    ):
        gaps.append("location_scope")

    return gaps
def route_after_intake(state: TalentScoutState) -> str:
    request = state.get("request", {})

    gaps = get_clarification_gaps(request)

    if gaps:
        return "clarify"

    return "plan_search"
def route_after_clarification(state: TalentScoutState) -> str:
    """
    Re-check the request after the user has answered.

    Maximum two clarification rounds. If still ambiguous,
    stop rather than silently search using an unclear request.
    """

    request = state.get("request", {})
    gaps = get_clarification_gaps(request)

    round_number = state.get("clarification_round", 0)

    if not gaps:
        return "plan_search"

    if round_number < 2:
        return "clarify"

    return "clarification_unresolved"  


def route_after_fetch(state: TalentScoutState) -> str:
    """
    Decide whether we have enough postings or need another search.
    """

    from app.config import get_settings

    settings = get_settings()

    postings = state.get("postings", [])
    retry_count = state.get("retry_count", 0)

    # If the API failed, continue with what we have and record the error.
    if state.get("status") == "fetch_failed":
        return "analyze"

    # Minimum threshold is used to decide whether to broaden.
    minimum_postings = settings.min_postings_threshold

    if len(postings) >= minimum_postings:
        return "analyze"

    # Never exceed the configured number of broadening retries.
    if retry_count < settings.max_search_retries:
        return "broaden_search"

    # Continue even if the market has very few postings.
    return "analyze"
def route_after_approval(state: TalentScoutState) -> str:
    if state.get("plan_approved") is True:
        return "fetch_jobs"

    return "end"