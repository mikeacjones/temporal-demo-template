"""
Pydantic models for {{display_name}}.

The wizard replaces this file in Phase 4 with domain-specific models.
The placeholders below are valid Python and let the backend run during
template development.
"""
from typing import Literal
from pydantic import BaseModel


StepStatus = Literal["pending", "running", "completed", "retrying", "failed"]


class WorkflowEvent(BaseModel):
    """Frontend-facing SSE event payload."""
    step: str
    status: StepStatus
    attempt: int = 1
    max_attempts: int = 1
    error: str | None = None
    detail: str | None = None
    timestamp: str  # ISO 8601


class StartRequest(BaseModel):
    """Generic start request — wizard replaces with domain shape."""
    payload: dict


class StartResponse(BaseModel):
    workflow_id: str


class StatusResponse(BaseModel):
    workflow_id: str
    status: str
    detail: dict | None = None


class InternalEmitRequest(BaseModel):
    """Body accepted by POST /api/internal/emit."""
    workflow_id: str
    event: WorkflowEvent
