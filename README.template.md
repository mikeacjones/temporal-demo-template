# {{display_name}}

{{tagline}}

![demo](.images/{{slug}}-demo.gif)

## Quick start

```bash
./scripts/start.sh
```

Variants:

```bash
./scripts/start.sh --encrypt                       # AES-GCM payload encryption
./scripts/start.sh --cloud-env cloud.env           # Connect to Temporal Cloud
./scripts/start.sh --encrypt --cloud-env cloud.env # Both
```

The launcher:
- Detects Docker vs local mode automatically.
- Starts a local Temporal dev server (or skips it for Cloud).
- Boots the backend, worker, and frontend.
- Cleans up on Ctrl+C.

URLs (default):
- App:      http://localhost:5173
- API:      http://localhost:8000
- Temporal: http://localhost:8233

## Scenarios

<!-- WIZARD: populate this table with the chosen scenarios from Phase 1 -->

| Scenario | What it shows |
|---|---|
| Happy path | Workflow runs end-to-end without failures. |
| Transient failure | Activity retries demonstrate Temporal's automatic recovery. |
| Business rejection | Saga compensation reverses partial work. |

## Architecture

```
Frontend (5173) ──HTTP──▶ Backend (8000) ──gRPC──▶ Temporal ◀──Poll── Worker
                                │
                                └──SSE──▶ Frontend (event stream)
```

The workflow runs in the worker process. The backend starts workflows,
queries them, and streams events back to the frontend via SSE.

## Workflow

<!-- WIZARD: list the activities here -->

The workflow runs these activities in order:
1. ...
2. ...
3. ...

If anything fails after step N, the saga reverses prior steps.

## Settings

Click the ⚙️ in the top-right to access:
- **Scenario** — pick which failure mode to inject (or none).
- **Presentation mode** — slows transitions for live demos.

## Payload encryption

When started with `--encrypt`, the worker encrypts all workflow payloads
with AES-GCM. The codec server runs on http://localhost:8081 — point the
Temporal UI at it (Settings → Codec endpoint) to decode payloads in the UI.

## Temporal Cloud

Edit `cloud.env` (copy from `cloud.env.example`) with your namespace,
address, and either an API key or mTLS cert paths. Then:

```bash
./scripts/start.sh --cloud-env cloud.env
```

The launcher skips the local dev server and connects to Cloud.

## Development

Run services individually:

```bash
# Backend:
uv run --package {{slug}}-backend server

# Worker:
{{APP_PREFIX}}_BACKEND_URL=http://localhost:8000 uv run --package {{slug}}-workflows worker

# Codec server (when encryption is enabled):
uv run python -m {{workflows_pkg}}.codec_server

# Frontend:
cd frontend && npm run dev
```

## Project structure

```
backend/                          # FastAPI server
  src/{{app_pkg}}/
    main.py                       # uvicorn entry
    api/{routes.py, events.py}    # HTTP + SSE
workflows/python/
  src/{{workflows_pkg}}/
    workflow.py                   # Temporal workflow
    activities.py                 # Activity implementations
    worker.py                     # Worker entry
    codec.py / codec_server.py    # AES-GCM codec
frontend/
  src/
    components/                   # React components (PhoneFrame, BackstagePanel, ...)
    hooks/useSSE.ts               # SSE consumer
    data/                         # Workflow visual data (generated + hand-edited)
docker/                           # Dockerfiles + nginx config
scripts/start.sh                  # Launcher
```

## License

(Add your license.)
