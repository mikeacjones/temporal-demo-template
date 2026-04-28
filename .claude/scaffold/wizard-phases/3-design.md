# Phase 3 — Design proposal

This is the most important phase. You compose a complete design document
based on the architect's answers and **get explicit approval** before any
code is written.

## Compose the design

Use the **temporal-coding** skill (if available) to produce idiomatic
Temporal Python suggestions. Output the design in this structure:

### 1. Workflow class

- Class name: `{{task_queue}}Workflow`
- Run signature with input/output Pydantic types
- Signal handlers (e.g., approval signal if HITL chosen)
- Query handlers (status query)
- For each scenario chosen in Phase 1, decide: separate workflow class
  via `@workflow.defn(dynamic=True)` (banking pattern), or settings-driven
  branching inside one workflow (taco pattern). Recommend dynamic=True
  if more than 2 scenarios.

### 2. Activities

For each verb from Phase 1, list:
- Activity name
- Inputs / outputs
- Recommended retry policy (default: 3 max attempts, 1s initial interval,
  exponential backoff)
- Recommended start_to_close_timeout (default: 10s)
- Whether it's idempotent
- Whether it has a compensating activity (for saga)

### 3. Saga compensation map

For each verb that needs compensation, name the compensating activity and
when it runs.

### 4. API routes

- `POST /api/{{entity_plural}}` — start workflow
- `GET /api/{{entity_plural}}/{id}` — status query
- `POST /api/{{entity_plural}}/{id}/signal/{name}` — send signal (e.g., approval)
- `GET /api/{{entity_plural}}/{id}/events` — SSE stream

### 5. Phone screen flow

Translate the screens from Phase 1 into concrete React screen specs:
- Component name
- State held
- Form fields (if any)
- onNext / onBack handlers

### 6. Settings options

The settings modal will offer:
- `scenario` — radio over the scenarios from Phase 1 (e.g., "Happy path",
  "Transient failure", "Business rejection")
- `presentation_mode` — "simple" | "detailed"
- Any feature-specific toggles (e.g., from Phase 2 choices)

## Get approval

Render the full design as a single markdown document and ask:
> "Here's the proposed design. Approve [a], request changes [c], or
> abandon [x]?"

If `c`, ask what to change and revise. Loop until `a` or `x`.

## Output to state.json

```json
{
  "completed_phases": [0, 1, 2, 3],
  "design": {
    "workflow_class_name": "...",
    "activities": [...],
    "compensation_map": {...},
    "api_routes": [...],
    "screens": [...],
    "settings_options": [...]
  }
}
```

Proceed to Phase 4 only after approval.
