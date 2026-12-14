from collections import Counter
from datetime import datetime, timezone
from typing import Optional


def calculate_percentile(values: list[float], percentile: float) -> Optional[float]:
    """
    Calculate a percentile using linear interpolation.

    Example:
    percentile=25 gives Q1.
    percentile=50 gives the median.
    percentile=75 gives Q3.
    """

    if not values:
        return None

    values = sorted(values)

    if len(values) == 1:
        return values[0]

    position = (len(values) - 1) * percentile
    lower_index = int(position)
    upper_index = min(lower_index + 1, len(values) - 1)

    weight = position - lower_index

    return (
        values[lower_index] * (1 - weight)
        + values[upper_index] * weight
    )


def get_salary_midpoint(job: dict) -> Optional[float]:
    """
    Calculate the midpoint of a disclosed salary range.
    """

    minimum = job.get("salary_min")
    maximum = job.get("salary_max")

    if minimum is not None and maximum is not None:
        if minimum > maximum:
            return None

        return (minimum + maximum) / 2

    if minimum is not None:
        return float(minimum)

    if maximum is not None:
        return float(maximum)

    return None


def calculate_salary_statistics(jobs: list[dict]) -> dict:
    """
    Calculate salary statistics only for comparable salaries.

    Salaries must have the same currency and a known period.
    """

    disclosed_count = 0
    comparable_salaries = []

    for job in jobs:
        minimum = job.get("salary_min")
        maximum = job.get("salary_max")

        if minimum is not None or maximum is not None:
            disclosed_count += 1

        salary_period = job.get("salary_period")
        currency = job.get("currency")

        # Do not mix unknown salary periods or different currencies.
        if not salary_period or not currency:
            continue

        midpoint = get_salary_midpoint(job)

        if midpoint is not None:
            comparable_salaries.append({
                "value": midpoint,
                "currency": currency,
                "period": salary_period,
            })

    # Group salaries by currency and period.
    groups = {}

    for salary in comparable_salaries:
        key = (salary["currency"], salary["period"])
        groups.setdefault(key, []).append(salary["value"])

    salary_groups = []

    for (currency, period), values in groups.items():
        salary_groups.append({
            "currency": currency,
            "period": period,
            "sample_size": len(values),
            "median": calculate_percentile(values, 0.50),
            "q1": calculate_percentile(values, 0.25),
            "q3": calculate_percentile(values, 0.75),
        })

    total_jobs = len(jobs)

    return {
        "jobs_with_salary": disclosed_count,
        "pay_disclosure_percentage": (
            round(disclosed_count / total_jobs * 100, 2)
            if total_jobs else 0
        ),
        "comparable_salary_groups": salary_groups,
    }


def calculate_demand_statistics(jobs: list[dict]) -> dict:
    """
    Calculate job volume, employer demand and posting recency.
    """

    employers = Counter()
    recent_count = 0

    now = datetime.now(timezone.utc)

    for job in jobs:
        company = job.get("company", "Unknown")

        if company and company != "Unknown":
            employers[company] += 1

        posted_date = job.get("posted_date")

        if not posted_date:
            continue

        try:
            posted = datetime.fromisoformat(
                posted_date.replace("Z", "+00:00")
            )

            # Treat timezone-naive timestamps as UTC.
            if posted.tzinfo is None:
                posted = posted.replace(tzinfo=timezone.utc)

            age_days = (now - posted).days

            if 0 <= age_days <= 7:
                recent_count += 1

        except (ValueError, TypeError):
            continue

    return {
    "total_postings": len(jobs),
    "postings_in_last_7_days": recent_count,
    "unique_employers": len(employers),
    "top_employers": [
        {"company": name, "postings": count}
        for name, count in employers.most_common(10)
    ],
}


def calculate_market_statistics(jobs: list[dict]) -> dict:
    """
    Combine all deterministic market statistics.
    """

    return {
        "demand": calculate_demand_statistics(jobs),
        "compensation": calculate_salary_statistics(jobs),
    }