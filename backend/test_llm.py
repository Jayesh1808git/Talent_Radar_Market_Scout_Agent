import asyncio

from app.services.job_search_agent import search_jobs_with_agent


async def main():
    result = await search_jobs_with_agent(
        query="AI Engineer",
        location="Mumbai",
        country="in",
        employment_type="full_time",
        page=1,
        results_per_page=5,
        max_days_old=30,
    )

    print("Total matches:", result.get("total_matches"))
    print("Results returned:", result.get("results_count"))

    for job in result.get("results", []):
        print(job["title"], "-", job["company"])


asyncio.run(main())