
import json
import logging
import re

from langchain_groq import ChatGroq

from app.config import get_settings
from app.schemas.analysis import BatchSkillAnalysis

logger = logging.getLogger(__name__)
settings = get_settings()


def get_llm():
    return ChatGroq(
        model=settings.groq_model,
        api_key=settings.groq_api_key,
        temperature=0,
        max_tokens=2500,
    )


# Used when the LLM response is invalid or unavailable.
SKILL_PATTERNS = {
    "Python": r"\bpython\b",
    "Java": r"\bjava\b",
    "JavaScript": r"\bjavascript\b",
    "TypeScript": r"\btypescript\b",
    "C++": r"\bc\+\+\b",
    "SQL": r"\bsql\b",
    "PostgreSQL": r"\bpostgres(?:ql)?\b",
    "FastAPI": r"\bfastapi\b",
    "Django": r"\bdjango\b",
    "Flask": r"\bflask\b",
    "React": r"\breact(?:\.js)?\b",
    "Node.js": r"\bnode\.?js\b",
    "Machine Learning": r"\bmachine learning\b",
    "Deep Learning": r"\bdeep learning\b",
    "Generative AI": r"\bgenerative ai\b|\bgenai\b",
    "LLMs": r"\bllms?\b|large language models?",
    "RAG": r"\brag\b|retrieval augmented generation",
    "Agentic AI": r"\bagentic ai\b|ai agents?",
    "LangChain": r"\blangchain\b",
    "LangGraph": r"\blanggraph\b",
    "TensorFlow": r"\btensorflow\b",
    "PyTorch": r"\bpytorch\b",
    "AWS": r"\baws\b|amazon web services",
    "Azure": r"\bazure\b",
    "GCP": r"\bgcp\b|google cloud platform",
    "Docker": r"\bdocker\b",
    "Kubernetes": r"\bkubernetes\b",
    "Git": r"\bgit\b",
    "CI/CD": r"\bci/cd\b",
    "Data Engineering": r"\bdata engineering\b",
    "Apache Spark": r"\bapache spark\b|\bspark\b",
    "Hadoop": r"\bhadoop\b",
    "Airflow": r"\bairflow\b",
}


def extract_skills_fallback(jobs: list[dict]) -> dict:
    """Extract skills using keyword matching if LLM output is unusable."""

    job_skills = []

    for job in jobs:
        text = " ".join([
            str(job.get("title") or ""),
            str(job.get("description") or ""),
        ]).lower()

        skills = [
            skill
            for skill, pattern in SKILL_PATTERNS.items()
            if re.search(pattern, text, flags=re.IGNORECASE)
        ]

        job_skills.append({
            "job_id": str(job.get("job_id", "")),
            "skills": skills,
        })

    return {"job_skills": job_skills}


def parse_llm_response(content) -> dict:
    """Extract a JSON object from the model's text response."""

    if isinstance(content, list):
        content = "".join(
            item.get("text", "") if isinstance(item, dict) else str(item)
            for item in content
        )

    content = str(content).strip()

    # Remove Markdown code fences if present.
    content = re.sub(r"^```(?:json)?\s*", "", content)
    content = re.sub(r"\s*```$", "", content)

    # Find and parse the first JSON object.
    start = content.find("{")

    if start == -1:
        raise ValueError("LLM response did not contain a JSON object")

    parsed, _ = json.JSONDecoder().raw_decode(content[start:])

    if not isinstance(parsed, dict):
        raise ValueError("LLM response must be a JSON object")

    return parsed


def analyze_job_batch(jobs: list[dict]) -> dict:
    if not jobs:
        return {"job_skills": []}

    job_context = [
        {
            "job_id": str(job.get("job_id", "")),
            "title": job.get("title", ""),
            "description": (job.get("description") or "")[:800],
        }
        for job in jobs
    ]

    prompt = f"""
You are a technical recruitment market analyst.

Extract technical skills explicitly required or preferred in each job posting.

Return ONLY one valid JSON object. Do not use Markdown or explanations.

Required JSON structure:
{{
    "job_skills": [
        {{
            "job_id": "exact_job_id_from_input",
            "skills": ["Python", "FastAPI", "PostgreSQL"]
        }}
    ]
}}

Rules:
1. Include every input job exactly once.
2. Preserve each job_id exactly as provided.
3. Return an empty skills list if no relevant skills are found.
4. Do not invent skills that are not supported by the posting.
5. Merge obvious naming variants, such as PostgreSQL and Postgres.
6. Include technical tools, frameworks, languages, platforms and AI concepts.
7. Return valid JSON only.

Job postings:
{json.dumps(job_context, ensure_ascii=False)}
"""

    try:
        # Normal text generation: no Groq JSON mode or tool-call validation.
        response = get_llm().invoke(prompt)

        print(
            "Skill extraction raw response:",
            repr(response.content)[:1500],
        )

        if not response.content:
            raise ValueError("Groq returned an empty response.")

        parsed = parse_llm_response(response.content)

        # Validate the parsed JSON with our Pydantic schema.
        validated = BatchSkillAnalysis.model_validate(parsed)

        # Ensure the returned IDs correspond to the input jobs.
        expected_ids = {job["job_id"] for job in job_context}
        returned = {
            item.job_id: item
            for item in validated.job_skills
            if item.job_id in expected_ids
        }

        # Fill missing IDs with deterministic fallback results.
        fallback = extract_skills_fallback(jobs)
        fallback_by_id = {
            item["job_id"]: item["skills"]
            for item in fallback["job_skills"]
        }

        final_results = []

        for job in job_context:
            job_id = job["job_id"]

            if job_id in returned:
                skills = returned[job_id].skills
            else:
                skills = fallback_by_id.get(job_id, [])

            final_results.append({
                "job_id": job_id,
                "skills": skills,
            })

        return {
    "job_skills": final_results,
    "analysis_method": "llm",
    }

    except Exception as exc:
        logger.warning(
            "LLM skill extraction failed; using keyword fallback: %s",
            exc,
        )
        return {
        **extract_skills_fallback(jobs),
        "analysis_method": "keyword_fallback",
        "analysis_error": str(exc),
    }
