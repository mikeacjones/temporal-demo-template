"""
Placeholder activities for {{display_name}}.

The wizard replaces this file in Phase 4 with domain activities.
Banking reference: workflows/python/src/banking_workflows/activities.py
"""
import os
from datetime import datetime, timezone

import aiohttp
from temporalio import activity

# Use a relative import — {{app_pkg}} is not a valid Python identifier.
# This module is imported by the worker, which must be run from the
# uv workspace where the backend package is also resolvable. We import
# WorkflowEvent dynamically to avoid an import-time dependency on the
# placeholder-named backend package.
# (After Phase 4, the wizard renames {{app_pkg}} → claims_demo etc.,
#  and a normal `from <app_pkg>.models import WorkflowEvent` works.)


BACKEND_URL = os.environ.get("{{APP_PREFIX}}_BACKEND_URL", "http://localhost:8000")


async def emit_event(
    workflow_id: str,
    step: str,
    status: str,
    attempt: int = 1,
    max_attempts: int = 1,
    error: str | None = None,
    detail: str | None = None,
) -> None:
    """POST a workflow event to the backend's /api/internal/emit endpoint.

    Fire-and-forget: failures are logged via temporalio.activity.logger and
    swallowed so a flaky backend never causes the *domain* activity to retry
    just because progress reporting failed. The wizard's Phase 4 rewrite
    should preserve this behavior.
    """
    body = {
        "workflow_id": workflow_id,
        "event": {
            "step": step,
            "status": status,
            "attempt": attempt,
            "max_attempts": max_attempts,
            "error": error,
            "detail": detail,
            "timestamp": datetime.now(tz=timezone.utc).isoformat(),
        },
    }
    try:
        async with aiohttp.ClientSession() as session:
            async with session.post(f"{BACKEND_URL}/api/internal/emit", json=body) as resp:
                resp.raise_for_status()
    except Exception as exc:  # pragma: no cover — fire-and-forget
        activity.logger.warning("emit_event failed: %s", exc)


class GenericActivities:
    """Placeholder activity bag — replaced by wizard."""

    @activity.defn
    async def do_step(self, payload: dict) -> dict:
        return {"received": payload}
