from __future__ import annotations

import asyncio
import json
from datetime import datetime, timezone

from ..models import StepStatus, WorkflowEvent


# ---------------------------------------------------------------------------
# In-memory SSE event queues: workflow_id -> asyncio.Queue
# ---------------------------------------------------------------------------

event_queues: dict[str, asyncio.Queue] = {}


async def emit(
    workflow_id: str,
    event: WorkflowEvent,
) -> None:
    """Push a workflow event into the SSE queue for the given workflow."""
    queue = event_queues.get(workflow_id)
    if queue is None:
        return
    await queue.put(event.model_dump(mode="json"))


async def emit_step(
    workflow_id: str,
    step: str,
    status: StepStatus,
    *,
    attempt: int = 1,
    max_attempts: int = 1,
    error: str | None = None,
    detail: str | None = None,
) -> None:
    """Convenience wrapper: build a WorkflowEvent and emit it."""
    queue = event_queues.get(workflow_id)
    if queue is None:
        return

    event = WorkflowEvent(
        step=step,
        status=status,
        attempt=attempt,
        max_attempts=max_attempts,
        error=error,
        detail=detail,
        timestamp=datetime.now(tz=timezone.utc).isoformat(),
    )
    await queue.put(event.model_dump(mode="json"))


async def event_stream(workflow_id: str):
    """Async generator yielding SSE-formatted strings for the given workflow.

    The generator runs until the workflow reaches a terminal state or times
    out after 300 seconds of inactivity.
    """
    queue = event_queues.get(workflow_id)
    if queue is None:
        return

    while True:
        try:
            event = await asyncio.wait_for(queue.get(), timeout=300)
            yield {"event": "workflow_update", "data": json.dumps(event)}

            status = event.get("status")

            # Terminal states: end the stream
            if status == "completed":
                yield {
                    "event": "workflow_complete",
                    "data": json.dumps({"final_status": "completed"}),
                }
                event_queues.pop(workflow_id, None)
                return

            if status == "failed":
                yield {
                    "event": "workflow_complete",
                    "data": json.dumps({"final_status": "failed"}),
                }
                event_queues.pop(workflow_id, None)
                return

        except asyncio.TimeoutError:
            yield {"event": "timeout", "data": json.dumps({"timeout": True})}
            event_queues.pop(workflow_id, None)
            return
