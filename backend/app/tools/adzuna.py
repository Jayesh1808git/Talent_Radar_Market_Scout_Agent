import asyncio
import httpx

from langchain_core.tools import tool

from app.config import get_settings
from app.schemas.job import JobPosting


settings = get_settings()


def normalize_job(raw_job: dict) -> dict:
    """
    Convert one raw Adzuna job into our application's standard format.
    """

    company_data = raw_job.get("company") or {}
    location_data = raw_job.get("location") or {}

    job = JobPosting(
        job_id=str(raw_job.get("id", "")),
        title=raw_job.get("title") or "Unknown",
        company=company_data.get("display_name") or "Unknown",
        location=location_data.get("display_name") or "Unknown",
        description=raw_job.get("description") or "",
        salary_min=raw_job.get("salary_min"),
        salary_max=raw_job.get("salary_max"),
        salary_period=raw_job.get("salary_period"),
        currency="INR",
        employment_type=(
            raw_job.get("contract_time")
            or raw_job.get("contract_type")
        ),
        posted_date=raw_job.get("created"),
        job_url=raw_job.get("redirect_url"),
        salary_is_predicted=bool(
            raw_job.get("salary_is_predicted", 0)
        ),
    )

    return job.model_dump()


@tool
async def search_adzuna_jobs(
    query: str,
    location: str,
    country: str = "in",
    page: int = 1,
    results_per_page: int = 50,
    max_days_old: int = 30,
    employment_type: str = "any",
) -> dict:
    """
    Search real job advertisements using the Adzuna API.

    Use this tool when you need job postings for a particular role
    and location. Returns normalized job listings and the total
    number of matching advertisements.
    """

    if not settings.adzuna_app_id or not settings.adzuna_app_key:
        return {"error": "Adzuna API credentials are missing.", "results": []}

    if not query.strip() or not location.strip():
        return {"error": "Query and location are required.", "results": []}

    # Keep requests within reasonable limits.
    results_per_page = max(1, min(results_per_page, 50))
    page = max(1, page)

    url = (
        f"https://api.adzuna.com/v1/api/jobs/"
        f"{country}/search/{page}"
    )

    params = {
        "app_id": settings.adzuna_app_id,
        "app_key": settings.adzuna_app_key,
        "results_per_page": results_per_page,
        "what": query,
        "where": location,
        "max_days_old": max_days_old,
        "content-type": "application/json",
    }

    # Apply a filter only when the user requested a specific type.
    if employment_type == "full_time":
        params["full_time"] = 1
    elif employment_type == "part_time":
        params["part_time"] = 1
    elif employment_type == "contract":
        params["contract"] = 1

    # Retry transient errors such as timeouts and rate limits.
    for attempt in range(3):
        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.get(url, params=params)

            if response.status_code == 429 or response.status_code >= 500:
                if attempt < 2:
                    await asyncio.sleep(2 ** attempt)
                    continue

            response.raise_for_status()
            data = response.json()

            jobs = [
                normalize_job(item)
                for item in data.get("results", [])
                if item.get("id")
            ]

            return {
                "query": query,
                "location": location,
                "page": page,
                "total_matches": data.get("count", 0),
                "results_count": len(jobs),
                "results": jobs,
            }

        except httpx.TimeoutException:
            if attempt == 2:
                return {
                    "error": "Adzuna request timed out after 3 attempts.",
                    "results": [],
                }

            await asyncio.sleep(2 ** attempt)

        except httpx.HTTPStatusError as exc:
            return {
                "error": f"Adzuna returned HTTP {exc.response.status_code}.",
                "results": [],
            }

        except (httpx.RequestError, ValueError) as exc:
            return {
                "error": f"Could not retrieve or parse Adzuna response: {str(exc)}",
                "results": [],
            }

    return {"error": "Adzuna request failed.", "results": []}