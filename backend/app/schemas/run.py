from typing import Any
from pydantic import BaseModel, Field
class RunResponse(BaseModel):
    thread_id: str
    status: str
    interrupted: bool = False
    interrupt_data: list[dict[str, Any]] = []
    final_brief: dict[str, Any] | None = None
    markdown_report: str | None = None
    run_notes: list[str] = []
    errors: list[str] = []

    
class ResumeRequest(BaseModel):
    response: dict[str, Any] = Field(
        ...,
        description="Human response to the pending graph interrupt."
    )