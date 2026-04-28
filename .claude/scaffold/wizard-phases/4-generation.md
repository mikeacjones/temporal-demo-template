# Phase 4 — Generation

Now you write code. This phase has no architect interaction unless something
fails or the design is ambiguous (in which case, ask).

Use the **temporal-coding** skill for all Temporal-related code generation.

## Step 1 — Substitute placeholders across the tree

Walk the tree and replace `{{placeholder_name}}` tokens with the values
captured in Phase 1. Use the Edit tool. Files to scan:

- All `.py`, `.toml`, `.json`, `.ts`, `.tsx`, `.css`, `.html`, `.sh`,
  `.Dockerfile`, `.yml`, `.md`, `Dockerfile`, `nginx.conf` in the tree.
- Skip `.claude/scaffold/`, `node_modules/`, `.venv/`, `dist/`, `.git/`.

Tokens (case-sensitive) — every token below is captured in Phase 1's intent fields except `accent_color` (see note below):
- `{{display_name}}` → e.g., "Claims Processing Demo"
- `{{tagline}}` → the one-line pitch
- `{{slug}}` → e.g., "claims-demo"
- `{{app_pkg}}` → e.g., "claims_demo"
- `{{workflows_pkg}}` → e.g., "claims_workflows"
- `{{task_queue}}` → e.g., "Claims"
- `{{APP_PREFIX}}` → e.g., "CLAIMS"
- `{{accent_color}}` → e.g., "#3b82f6" — if state.json has no `accent_color`, ask the architect: "Brand accent color (hex)? Default `#3b82f6` (blue)." Default to `#3b82f6` if they press Enter, then save it to state.json before substituting.

After substitution, also rename the package directories:
- `mv backend/src/{{app_pkg}}` → `mv backend/src/<actual_app_pkg>`
- `mv workflows/python/src/{{workflows_pkg}}` → `mv workflows/python/src/<actual_workflows_pkg>`

### Step 1b — Rename static workspace package names

The template ships static uv-workspace member names (`temporal-demo-template-backend`, `temporal-demo-template-workflows`, `temporal-demo-template-workspace`). Rename them across the tree to slug-prefixed forms. Same scan rules as Step 1, same skip rules.

Renames (case-sensitive, longest-first to avoid partial matches):
- `temporal-demo-template-workspace` → `<slug>-workspace` (e.g., `claims-demo-workspace`)
- `temporal-demo-template-workflows` → `<slug>-workflows`
- `temporal-demo-template-backend` → `<slug>-backend`

Files affected: `pyproject.toml` (root), `backend/pyproject.toml`, `workflows/python/pyproject.toml`, all `Dockerfile`s, `docker-compose.yml`, `scripts/start.sh`, `uv.lock` (regenerate via `uv lock` instead of editing in place).

After renames, run `uv lock` to refresh the lockfile against the new names.

## Step 2 — Replace placeholder workflow with the designed workflow

Rewrite `workflows/python/src/<workflows_pkg>/workflow.py` based on the
Phase 3 design. Use the temporal-coding skill. Include `# step:<id>` /
`# /step:<id>` markers around each activity invocation so the codegen
script can produce highlight ranges.

If multiple scenarios were chosen with dynamic=True, write
`workflow_scenarios.py` (banking-style); otherwise delete it.

## Step 3 — Replace placeholder activities

Rewrite `workflows/python/src/<workflows_pkg>/activities.py` with the
activities from Phase 3, including retry policies and saga compensations.

## Step 4 — Update shared_objects.py

Replace generic `WorkflowInput`/`WorkflowOutput`/`WorkflowStatus` with the
domain-specific Pydantic models.

## Step 5 — Update backend/api/routes.py

Replace generic `/api/workflows` routes with domain-specific routes
(e.g., `/api/transfers`, `/api/orders`, `/api/claims`).

## Step 6 — Replace placeholder screens

Replace `frontend/src/components/screens/{StartScreen,ReviewScreen,TrackerScreen}.tsx`
with domain-specific screens from Phase 3 design. Wire to `useSSE`.

## Step 7 — Update App.tsx

Update screen routing, settings options, accent color, and tab structure
(add Operations tab if HITL chosen). Update import paths if screen
component names changed.

## Step 8 — Update workflowSteps.ts

Rewrite `frontend/src/data/workflowSteps.ts` to list the activities from
Phase 3.

## Step 9 — Update types/index.ts

Append domain-specific TypeScript types (e.g., `Transfer`, `Order`).

## Step 10 — Prune optional features per Phase 2

If `encryption` is false:
- Delete `workflows/python/src/<workflows_pkg>/codec.py`
- Delete `workflows/python/src/<workflows_pkg>/codec_server.py`
- Remove the `codec-server` service from `docker-compose.yml`
- Remove the `--encrypt` flag block from `scripts/start.sh`
- Remove `cryptography` from `workflows/python/pyproject.toml`
- Remove the codec import and conditional from `worker.py`

If `cloud` is false:
- Delete `cloud.env.example`
- Remove the `--cloud-env` flag block from `scripts/start.sh`
- Remove the cloud connection logic from `worker.py` and `backend/api/routes.py`
- Remove cloud sections from `README.template.md`

If `multi_language` includes any languages:
- For each chosen language, `mv docker/_multilang/worker-<lang>.Dockerfile docker/`
- Add corresponding service to `docker-compose.yml`
- Create `workflows/<lang>/` skeleton (taco-style) — see taco-app-temporal-demo
  for reference content.
- Update `scripts/start.sh` to accept a language argument (taco-style).
- If `dotnet` is one of the chosen languages: ask the architect for the .NET
  assembly name (e.g., `MyClaimsWorkflows`), then substitute `{{dotnet_assembly}}`
  in the promoted `docker/worker-dotnet.Dockerfile` with that value.

In all cases:
- `rmdir docker/_multilang/` (empty by now).

If `advanced_visibility` is false:
- Remove the search-attribute registration line from `scripts/start.sh`.

If `operations_tab` is false:
- Skip adding the Operations tab to App.tsx (already not added by default).
  If it was added in Step 7, remove it now.

## Step 11 — Run codegen for workflowCode.ts

```bash
python scripts/build-workflow-code.py
```

Expected: `wrote frontend/src/data/workflowCode.ts (... chars, N highlight ranges)`

## Step 12 — Populate README.template.md

Use the architect's answers from Phases 1-2 to fill in the template README.
Then:

```bash
mv README.template.md README.md
```

This overwrites the template's own README, which is intentional — the
template's README is replaced by the new app's README.

## Step 13 — Refresh lockfiles

```bash
uv lock
(cd frontend && npm install)
```

## Step 14 — Verify generation completeness

Grep for any remaining `{{` placeholders:

```bash
grep -r "{{" --include="*.py" --include="*.ts" --include="*.tsx" --include="*.toml" --include="*.json" --include="*.md" --include="*.sh" --include="*.yml" --include="*.html" --include="*.css" --include="*.Dockerfile" --include="Dockerfile" --include="nginx.conf" . | grep -v ".claude/scaffold/" | grep -v "node_modules/" | grep -v ".venv/" | grep -v "PhoneFrame.tsx" || echo "no placeholders remain"
```

Expected: `no placeholders remain`. If anything appears, fix and re-grep.

## Step 15 — Commit progress

Don't commit yet — wait until Phase 7. The architect may want to amend
based on Phase 5 review findings.

## Output to state.json

```json
{
  "completed_phases": [0, 1, 2, 3, 4],
  "generation": {
    "files_changed": [...],
    "files_deleted": [...],
    "lockfiles_refreshed": true
  }
}
```

Proceed to Phase 5.
