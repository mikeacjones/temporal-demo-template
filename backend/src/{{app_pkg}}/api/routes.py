"""
{{display_name}} API routes.

This template ships generic /api/workflows endpoints. The wizard replaces
these with domain-specific routes (e.g., /api/transfers, /api/orders) in
Phase 4 of scaffolding.
"""
from __future__ import annotations

import asyncio
import os
from uuid import uuid4

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sse_starlette.sse import EventSourceResponse

from .. import config
from ..api.events import emit_step, event_queues, event_stream
from ..config import Settings
from ..models import StartRequest, StartResponse, StatusResponse

app = FastAPI(title="{{display_name}} API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# ---------------------------------------------------------------------------
# Temporal client (lazy singleton)
# ---------------------------------------------------------------------------

_temporal_client = None


async def get_temporal_client():
    global _temporal_client
    if _temporal_client is None:
        from temporalio.client import Client, TLSConfig

        addr = os.environ.get("TEMPORAL_ADDRESS", "localhost:7233")
        namespace = os.environ.get("TEMPORAL_NAMESPACE", "default")
        api_key = os.environ.get("TEMPORAL_API_KEY", "")
        tls_cert_path = os.environ.get("TEMPORAL_CERT_PATH", "")
        tls_key_path = os.environ.get("TEMPORAL_KEY_PATH", "")

        kwargs: dict = {"target_host": addr, "namespace": namespace}

        if api_key:
            kwargs["api_key"] = api_key
            kwargs["tls"] = True
        elif tls_cert_path and tls_key_path:
            with open(tls_cert_path, "rb") as f:
                cert = f.read()
            with open(tls_key_path, "rb") as f:
                key = f.read()
            kwargs["tls"] = TLSConfig(client_cert=cert, client_private_key=key)

        # Encryption codec (optional — set {{APP_PREFIX}}_ENCRYPT=1 to enable)
        if os.environ.get("{{APP_PREFIX}}_ENCRYPT", "") == "1":
            from temporalio.converter import DataConverter
            from ..codec import EncryptionCodec

            kwargs["data_converter"] = DataConverter(
                payload_codec=EncryptionCodec()
            )

        _temporal_client = await Client.connect(**kwargs)
    return _temporal_client


# ---------------------------------------------------------------------------
# Health
# ---------------------------------------------------------------------------


@app.get("/api/health")
async def health():
    return {"status": "ok"}


# ---------------------------------------------------------------------------
# Settings
# ---------------------------------------------------------------------------


@app.get("/api/settings")
async def get_settings():
    return config.settings.model_dump()


@app.put("/api/settings")
async def update_settings(new_settings: Settings):
    config.settings.scenario = new_settings.scenario
    config.settings.presentation_mode = new_settings.presentation_mode
    config.state.clear()
    return config.settings.model_dump()


# ---------------------------------------------------------------------------
# Generic workflow routes
# The wizard replaces these with domain-specific routes in Phase 4.
# ---------------------------------------------------------------------------


@app.post("/api/workflows", response_model=StartResponse)
async def start_workflow(request: StartRequest):
    """Start a generic workflow with the provided payload."""
    workflow_id = uuid4().hex[:12]
    event_queues[workflow_id] = asyncio.Queue()

    client = await get_temporal_client()
    task_queue = os.environ.get("TEMPORAL_TASK_QUEUE", "{{task_queue}}")

    await client.start_workflow(
        "GenericWorkflow",
        request.payload,
        id=f"workflow-{workflow_id}",
        task_queue=task_queue,
    )

    return StartResponse(workflow_id=workflow_id)


@app.get("/api/workflows/{workflow_id}", response_model=StatusResponse)
async def get_workflow(workflow_id: str):
    """Query the status of a running or completed workflow."""
    client = await get_temporal_client()
    handle = client.get_workflow_handle(f"workflow-{workflow_id}")
    try:
        desc = await handle.describe()
    except Exception as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    return StatusResponse(
        workflow_id=workflow_id,
        status=str(desc.status),
        detail={"run_id": desc.run_id},
    )


@app.post("/api/workflows/{workflow_id}/signal")
async def signal_workflow(workflow_id: str, payload: dict):
    """Send a signal to a running workflow."""
    client = await get_temporal_client()
    handle = client.get_workflow_handle(f"workflow-{workflow_id}")
    signal_name: str = payload.get("signal", "signal")
    signal_payload = payload.get("payload")
    try:
        await handle.signal(signal_name, signal_payload)
    except Exception as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    return {"status": "signaled", "workflow_id": workflow_id}


@app.get("/api/workflows/{workflow_id}/events")
async def workflow_events(workflow_id: str):
    """SSE stream of workflow progress events."""
    if workflow_id not in event_queues:
        raise HTTPException(status_code=404, detail="Workflow not found")
    return EventSourceResponse(event_stream(workflow_id))


# ---------------------------------------------------------------------------
# Internal: used by external worker process to push SSE events
# ---------------------------------------------------------------------------


@app.post("/api/internal/events")
async def push_event(workflow_id: str, step: str, status: str, detail: str | None = None):
    """Accept workflow step events from an external worker process."""
    if workflow_id not in event_queues:
        event_queues[workflow_id] = asyncio.Queue()
    await emit_step(workflow_id, step, status, detail=detail)  # type: ignore[arg-type]
    return {"status": "accepted"}


# ---------------------------------------------------------------------------
# Reset
# ---------------------------------------------------------------------------


@app.post("/api/reset")
async def reset():
    config.state.clear()
    for q in event_queues.values():
        while not q.empty():
            try:
                q.get_nowait()
            except asyncio.QueueEmpty:
                break
    event_queues.clear()
    return {"status": "reset"}
