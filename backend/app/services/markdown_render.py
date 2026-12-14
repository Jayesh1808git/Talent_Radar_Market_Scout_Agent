
def render_market_brief(brief: dict) -> str:
    """
    Render the assessment-compliant MarketBrief as concise Markdown.
    Uses the same validated data as the JSON output.
    """

    lines = [
        f"# Talent Market Brief: {brief.get('role', 'Unknown Role')}",
        "",
        f"**Location:** {brief.get('location', 'Not specified')}",
        f"**Report date:** {brief.get('report_date', 'Not specified')}",
        "",
        "## 1. Summary",
        "",
        brief.get("summary", "Not available."),
        "",
        "## 2. Insights",
        "",
    ]

    insights = brief.get("insights", [])

    if insights:
        for item in insights:
            lines.extend([
                f"### {item.get('finding', 'Market finding')}",
                f"- **Evidence:** {item.get('evidence_count', 0)} postings",
                f"- **Confidence:** {item.get('confidence', 'low').title()}",
                f"- **Reason:** {item.get('confidence_reason', 'Not provided')}",
                "",
            ])
    else:
        lines.extend(["No market insights available.", ""])

    recommendation = brief.get("recommendations", {})

    lines.extend([
        "## 3. Recommendations",
        "",
        f"- **Suggested job title:** "
        f"{recommendation.get('suggested_job_title', 'Not available')}",
        f"- **Salary band:** "
        f"{recommendation.get('salary_band', 'Insufficient data')}",
        f"- **Top skills:** "
        f"{', '.join(recommendation.get('top_skills', [])) or 'Not available'}",
        "",
        "## 4. Hiring Outlook",
        "",
    ])

    outlook = brief.get("hiring_outlook", {})

    lines.extend([
        f"**{outlook.get('category', 'Not available')}**",
        "",
        outlook.get('reason', 'No explanation available.'),
        "",
        "## 5. Run Notes",
        "",
    ])

    run_notes = brief.get("run_notes", {})

    lines.append(
        f"- **Postings analysed:** "
        f"{run_notes.get('postings_analysed', 0)}"
    )

    questions = run_notes.get("questions_asked", [])
    answers = run_notes.get("answers_received", [])
    assumptions = run_notes.get("assumptions", [])

    lines.extend(["", "**Questions asked:**"])

    if questions:
        lines.extend([f"- {question}" for question in questions])
    else:
        lines.append("- No clarification questions required.")

    lines.extend(["", "**Answers received:**"])

    if answers:
        lines.extend([f"- {answer}" for answer in answers])
    else:
        lines.append("- No clarification answers recorded.")

    lines.extend(["", "**Assumptions:**"])

    if assumptions:
        lines.extend([f"- {assumption}" for assumption in assumptions])
    else:
        lines.append("- No additional assumptions recorded.")

    return "\n".join(lines)
