
from uuid import uuid4
from typing import Any

from fastapi import APIRouter, HTTPException, Request
from langgraph.types import Command

from app.schemas.request import HiringRequest
from app.schemas.run import ResumeRequest
from app.services.markdown_render import render_market_brief


router = APIRouter(prefix="/api", tags=["Talent Market Scout"])


def serialize_interrupts(result: dict) -> list[dict[str, Any]]:
    interrupts = result.get("__interrupt__", [])

    serialized = []

    for item in interrupts:
        serialized.append({
            "id": getattr(item, "id", None),
            "value": getattr(item, "value", str(item))
        })

    return serialized


def format_result(thread_id: str, result: dict) -> dict:

    brief = result.get("final_brief")

    markdown = None

    if brief:
        markdown = render_market_brief(brief)

    
    return {
        "thread_id": thread_id,
        "status": result.get("status", "unknown"),
        "interrupted": bool(result.get("__interrupt__")),
        "interrupt_data": serialize_interrupts(result),
        "final_brief": brief,
        "markdown_report": markdown,
        "market_statistics": result.get("market_statistics", {}),
        "run_notes": result.get("run_notes", []),
        "errors": result.get("errors", []),
    }



@router.post("/runs")
async def create_run(
    hiring_request: HiringRequest,
    request: Request
):
    graph = request.app.state.graph

    thread_id = str(uuid4())

    config = {
        "configurable": {
            "thread_id": thread_id
        }
    }

    initial_state = {
        "request": hiring_request.model_dump(),
        "retry_count": 0,
        "postings": [],
        "seen_job_ids": [],
        "analysis_results": [],
        "run_notes": [],
        "errors": [],
        "status": "started"
    }

    try:
        result = await graph.ainvoke(
            initial_state,
            config=config
        )

        return format_result(thread_id, result)

    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to start research run: {str(exc)}"
        )


@router.post("/runs/{thread_id}/resume")
async def resume_run(
    thread_id: str,
    body: ResumeRequest,
    request: Request
):
    graph = request.app.state.graph

    config = {
        "configurable": {
            "thread_id": thread_id
        }
    }

    try:
        result = await graph.ainvoke(
            Command(resume=body.response),
            config=config
        )

        return format_result(thread_id, result)

    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to resume research run: {str(exc)}"
        )
