"""
Shared Pydantic models for the {{display_name}} workflow.

The wizard replaces this file in Phase 4 with domain-specific models.
The placeholders below match the placeholder workflow.py and let the
worker compile during template development.
"""
from pydantic import BaseModel


class WorkflowInput(BaseModel):
    """Input to the placeholder workflow."""
    payload: dict


class WorkflowOutput(BaseModel):
    """Output from the placeholder workflow."""
    result: dict


class WorkflowStatus(BaseModel):
    """Queryable workflow status."""
    step: str
    progress: float = 0.0
