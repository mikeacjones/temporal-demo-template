# Phase 6 — Smoke test

Boot the new app and verify the basic surfaces respond. **Failure here is
not fatal** — report and offer debug help, but the new app exists either way.

## Step 1 — Start the app in the background

```bash
./scripts/start.sh > /tmp/scaffold-smoke.log 2>&1 &
SMOKE_PID=$!
echo "started; pid=$SMOKE_PID"
```

Wait 30 seconds for services to come up.

## Step 2 — Probe backend health

```bash
curl -fsS http://localhost:8000/api/health
```

Expected: 200 with `{"status": "ok"}` (or whatever the health route
returns).

## Step 3 — Probe worker connection

```bash
temporal operator task-queue describe --task-queue <task_queue> --namespace default
```

Expected: lists at least one worker poller.

## Step 4 — Probe frontend

```bash
curl -fsS http://localhost:5173/ | head -20
```

Expected: HTML containing `<title>{{display_name}}</title>` (with the
substituted value).

## Step 5 — Tear down

```bash
kill $SMOKE_PID 2>/dev/null
docker compose down --remove-orphans 2>/dev/null
```

## Step 6 — Report

If all steps passed:
> "Smoke test passed. Backend, worker, and frontend all respond."

If any step failed:
> "Smoke test failed at step N. Logs at /tmp/scaffold-smoke.log. The new
> app exists; you can debug at your leisure. Want me to look at the logs
> with you?"

## Output to state.json

```json
{
  "completed_phases": [0, 1, 2, 3, 4, 5, 6],
  "smoke_test": {
    "passed": true,
    "log_path": "/tmp/scaffold-smoke.log"
  }
}
```

Proceed to Phase 7.
