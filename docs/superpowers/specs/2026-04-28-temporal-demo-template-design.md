# Temporal Demo Template — Design

**Date:** 2026-04-28
**Author:** Michael Jones (with Claude)
**Status:** Approved for implementation planning

## Goal

Extract the shared structure and patterns of `banking-app-temporal-demo` and `taco-app-temporal-demo` into a reusable starter template. An architect copies the template, opens Claude Code, runs `/scaffold`, and is walked through a wizard that produces a working domain-specific Temporal demo app — same FastAPI + Temporal + React-Vite shape, banking-grade feature set (cloud, codec, encryption, scenarios) by default, optional multi-language workers.

The template assumes the architect has the `temporal-coding` skill installed locally. The `design-review` skill is **embedded directly** so the wizard can run the review without that dependency.

## Non-goals

- Not a CLI tool (no cookiecutter/yeoman). The wizard is a Claude Code prompt.
- Not a published package. Lives as a repo the architect clones/copies.
- Not a test framework for generated apps. Smoke tests only.
- Not a replacement for the existing demo apps. They stay; the template extracts what's reusable.

## Reference inputs

Banking is the reference for feature completeness (cloud, codec, encryption, advanced visibility, scenarios). Taco contributes the multi-language worker pattern as an opt-in.

## Section 1 — Repo layout

Template lives at `/Users/mjones/Source/temporal-demo-template/`. Architects clone or `cp -r` it for each new app, then run `/scaffold` inside the copy. The wizard transforms the copy in-place.

```
temporal-demo-template/
├── .claude/
│   ├── commands/
│   │   └── scaffold.md              # /scaffold slash command — runs the wizard
│   ├── scaffold/
│   │   ├── design-review-instructions.md   # embedded SKILL.md content
│   │   ├── design-guide.md                 # embedded best-practices doc (verbatim)
│   │   ├── cost-optimization.md            # embedded cost-opt doc (verbatim)
│   │   ├── state.json                      # wizard state (created at runtime, gitignored)
│   │   └── wizard-phases/
│   │       ├── 0-preflight.md
│   │       ├── 1-intent.md
│   │       ├── 2-features.md
│   │       ├── 3-design.md
│   │       ├── 4-generation.md
│   │       ├── 5-review.md
│   │       ├── 6-smoke-test.md
│   │       └── 7-wrap-up.md
│   └── settings.local.json          # pre-allowed permissions: temporal CLI, npm, uv, docker, git
├── CLAUDE.md                        # greets architect: "run /scaffold to start"
├── README.md                        # README of the TEMPLATE (architect-facing); deleted in Phase 7
├── README.template.md               # becomes the new app's README at Phase 4 generation
├── .gitignore
├── pyproject.toml                   # uv workspace root with {{placeholders}}
├── uv.lock                          # ships pre-resolved; wizard refreshes after package renames
├── cloud.env.example                # Temporal Cloud template (banking-style)
├── docker-compose.yml               # backend + worker-python + frontend + (profile) codec-server
├── docker/
│   ├── backend.Dockerfile
│   ├── frontend.Dockerfile
│   ├── worker-python.Dockerfile
│   ├── nginx.conf
│   └── _multilang/                  # extra worker Dockerfiles, dormant until Phase 4 promotes them
│       ├── worker-go.Dockerfile
│       ├── worker-typescript.Dockerfile
│       ├── worker-java.Dockerfile
│       └── worker-dotnet.Dockerfile
├── scripts/
│   ├── start.sh                     # banking-style launcher: --encrypt, --cloud-env
│   └── build-workflow-code.py       # codegen for frontend/src/data/workflowCode.ts
├── backend/
│   ├── pyproject.toml               # name = "{{slug}}-backend", scripts = { server = "{{app_pkg}}.main:run" }
│   └── src/{{app_pkg}}/
│       ├── __init__.py
│       ├── main.py                  # uvicorn runner
│       ├── config.py                # state + settings
│       ├── models.py                # pydantic models
│       └── api/
│           ├── __init__.py
│           ├── routes.py            # FastAPI app
│           └── events.py            # SSE event emission
├── workflows/
│   └── python/
│       ├── pyproject.toml           # name = "{{slug}}-workflows", scripts = { worker = "{{workflows_pkg}}.worker:main" }
│       └── src/{{workflows_pkg}}/
│           ├── __init__.py
│           ├── workflow.py          # happy path workflow
│           ├── workflow_scenarios.py    # @workflow.defn(dynamic=True) scenario router (optional, per Phase 2)
│           ├── activities.py
│           ├── shared_objects.py    # pydantic models
│           ├── worker.py            # worker setup + client config
│           ├── codec.py             # AES-GCM (banking-style); pruned if encryption declined
│           └── codec_server.py      # HTTP codec server; pruned if encryption declined
├── frontend/
│   ├── package.json
│   ├── vite.config.ts
│   ├── tsconfig.json
│   ├── eslint.config.js
│   ├── index.html
│   ├── UI-TEMPLATE.md               # documents reusable shell + customization points
│   └── src/
│       ├── App.tsx                  # 3-column shell (Phone | Backstage | CodeView)
│       ├── main.tsx
│       ├── index.css                # accent-color CSS variable, global styles
│       ├── components/
│       │   ├── PhoneFrame.tsx
│       │   ├── BackstagePanel.tsx
│       │   ├── WorkflowDiagram.tsx
│       │   ├── TemporalCodeView.tsx
│       │   ├── SettingsModal.tsx
│       │   └── screens/
│       │       ├── StartScreen.tsx        # placeholder; replaced by wizard
│       │       ├── ReviewScreen.tsx       # placeholder; replaced by wizard
│       │       └── TrackerScreen.tsx      # placeholder; replaced by wizard
│       ├── hooks/useSSE.ts
│       ├── types/index.ts
│       └── data/
│           ├── workflowCode.ts            # GENERATED by build-workflow-code.py from workflow.py
│           └── workflowSteps.ts           # rewritten by Phase 4
└── docs/
    └── superpowers/specs/                 # design docs (this convention)
```

### Placeholder convention

Token form is `{{placeholder_name}}`. Substituted by the wizard during Phase 4 across the entire tree.

| Placeholder | Example value | Notes |
|---|---|---|
| `{{display_name}}` | "Claims Processing Demo" | Title-case, used in headers |
| `{{tagline}}` | "Durable insurance claim workflows" | One-line pitch |
| `{{slug}}` | `claims-demo` | kebab-case, used in package names |
| `{{app_pkg}}` | `claims_demo` | snake_case Python package |
| `{{workflows_pkg}}` | `claims_workflows` | snake_case Python package |
| `{{task_queue}}` | `Claims` | Pascal-case task queue name |
| `{{APP_PREFIX}}` | `CLAIMS` | UPPER_SNAKE env-var prefix |
| `{{accent_color}}` | `#3b82f6` | Tailwind-compatible hex |

## Section 2 — `/scaffold` wizard flow

Slash command runs phases in order. Each phase has a clear exit and a checkpoint where the architect approves before any file is written. Phase outputs (architect's answers) persist to `.claude/scaffold/state.json` so re-runs resume from the last completed phase. Architect can pass `/scaffold --restart` to wipe state.

### Phase 0 — Preflight (silent)
- Verify the working directory has `.claude/scaffold/` (i.e., this is the template, not an arbitrary dir).
- Check for `temporal-coding` skill availability. If missing, warn and ask whether to proceed (degraded — Claude won't have the Temporal best-practices skill loaded for Phase 4 generation).
- Detect git status:
  - If no git repo: skip git checks (architect probably used `cp -r`; will `git init` later).
  - If git repo with template's original remote: ask whether to remove it (default yes).
  - If git repo with uncommitted changes: warn and ask whether to proceed.

### Phase 1 — Intent capture (one question at a time)
1. App name and one-line pitch → derives `display_name`, `slug`, `app_pkg`, `workflows_pkg`, `task_queue`, `APP_PREFIX`.
2. Domain entity and verbs (the "thing" being processed and what happens to it).
3. User flow / phone screens — wizard proposes a 3–5 screen flow based on the domain, architect adjusts.
4. Failure scenarios — wizard offers defaults (happy path, transient downstream failure with retry, business-rule rejection with compensation, human-in-the-loop approval); architect picks subset.

### Phase 2 — Optional features (multiple-choice)
- Multi-language workers? Default no. If yes, which from {go, typescript, java, dotnet}.
- Payload encryption (AES-GCM + codec server)? Default yes.
- Temporal Cloud support? Default yes.
- Advanced Visibility search attribute scenario? Default no.
- Bank-Operations-style human-in-the-loop tab? Default no, unless a scenario in Phase 1 needs it.

### Phase 3 — Design proposal
Wizard composes and presents:
- Workflow class skeleton (signatures, signals, queries) — using `temporal-coding` skill.
- Activities list with retry policies and timeouts.
- Saga compensation map.
- API routes (start, status, signal, SSE stream).
- Phone screen flow with state transitions.
- Settings modal options.

Architect approves, edits, or sends back. **No code is written until approval.**

### Phase 4 — Generation (LLM-driven, not deterministic substitution)
- Substitute `{{placeholders}}` across the tree using the Edit tool. LLM-driven so it can also rename idiomatic spots (comments, README sections, code-string literals) that a regex pass would miss.
- Rename Python package directories.
- Replace placeholder screens with domain screens, wired to `useSSE`.
- Rewrite `data/workflowSteps.ts` for the new activity list.
- Run `scripts/build-workflow-code.py` to generate `data/workflowCode.ts` from `workflow.py`.
- Prune optional features per Phase 2 (codec, scenarios, multi-lang Dockerfiles, search-attribute registration in start.sh).
- Promote `docker/_multilang/worker-{lang}.Dockerfile` files to `docker/` if multi-lang opted in; delete `_multilang/` either way.
- Populate `README.template.md` with substituted content; `mv README.template.md README.md` (overwrites template's own README).
- Run `uv lock` and `npm install` to refresh lockfiles.

### Phase 5 — Embedded design review
- Read `.claude/scaffold/design-review-instructions.md` and `.claude/scaffold/design-guide.md`.
- Review generated workflow files in `workflows/python/src/{{workflows_pkg}}/` against the guide.
- Output structured review: Overview → Best Practices Followed → Best Practices Not Followed → Clarifying Questions → Alternative Design Recommendation.
- Substitute the Excalidraw diagram step with text/mermaid (no `/diagram` skill assumed).
- Architect can accept findings, request fixes (loops back to a partial Phase 4), or skip.

### Phase 6 — Smoke test
- Run `./scripts/start.sh` in a subshell.
- Probe `GET /api/health` returns 200.
- Probe worker connection via `temporal operator task-queue describe --task-queue {{task_queue}}`.
- Probe frontend `GET /` returns index.html.
- Tear down. Report success or failure with diagnostics.
- Failure here is **not fatal** — wizard offers debug help; the new app exists.

### Phase 7 — Wrap up
- Print URLs and starter commands.
- Suggest `git init && git add . && git commit -m "Initial scaffold"`.
- Offer to delete `/scaffold` infrastructure (`.claude/commands/scaffold.md`, `.claude/scaffold/`, the template's own `README.md`, `README.template.md` artifact). Default yes.
- Architect can re-clone the template for the next demo.

## Section 3 — Embedded design review

Architect's machine is assumed to have `temporal-coding` (used in Phase 4 for code generation). `design-review` is **not assumed** — its content is embedded.

### What gets embedded

Verbatim copies into `.claude/scaffold/`:
- `design-review-instructions.md` — the SKILL.md instructions (review structure, output sections), with the `/diagram` step removed.
- `design-guide.md` — full ~691 lines of best-practices content.
- `cost-optimization.md` — full ~274 lines of cost-optimization strategies.

Cost optimization is included in the embedded set but **not auto-run**. Wizard offers it post-Phase-5 as an opt-in: "Want a cost optimization pass too?" Default no.

### Phase 5 mechanics

1. Read `.claude/scaffold/design-review-instructions.md` and `.claude/scaffold/design-guide.md`.
2. Review generated workflow files against the guide.
3. Produce structured output in the order the SKILL.md prescribes.
4. Substitute the original Excalidraw diagram step with mermaid or ASCII (no `/diagram` skill assumed installed).

### Maintenance

Embedded copies will drift from upstream skills over time. Template `README.md` documents the refresh command:

```bash
cp ~/.claude/skills/design-review/{design-guide.md,cost-optimization.md} .claude/scaffold/
cp ~/.claude/skills/design-review/SKILL.md .claude/scaffold/design-review-instructions.md
# then hand-edit design-review-instructions.md to remove the /diagram step
```

### `temporal-coding` skill usage

- Phase 4 (generation) explicitly invokes `temporal-coding` for workflow/activity code generation.
- Phase 0 preflight checks for the skill and warns if missing.
- Template `README.md` documents the skill as a prerequisite (with install link).

## Section 4 — UI template

### What ships in `frontend/`

A working, type-checked, generic version of the banking frontend with placeholder screens. Shell components are domain-agnostic from day one.

| Component | Status | Phase 4 action |
|---|---|---|
| `App.tsx` (3-column shell) | Generic | Wizard fills in tab names, routes screens to phone |
| `PhoneFrame.tsx` | Generic, untouched | — |
| `BackstagePanel.tsx` | Generic, untouched | — |
| `WorkflowDiagram.tsx` | Generic; reads `data/workflowSteps.ts` | Wizard rewrites the steps array |
| `TemporalCodeView.tsx` | Generic, untouched | — |
| `SettingsModal.tsx` | Generic shell with extension slot | Wizard injects scenario/mode options |
| `hooks/useSSE.ts` | Generic, untouched | — |
| `types/index.ts` | Has core types (`StepStatus`, `WorkflowEvent`); domain types added by wizard | Wizard appends |
| `data/workflowSteps.ts` | Drives the diagram | Wizard rewrites |
| `data/workflowCode.ts` | **Generated** from `workflow.py` by `scripts/build-workflow-code.py` | Wizard runs the generator |
| `components/screens/` | Three placeholders: `StartScreen`, `ReviewScreen`, `TrackerScreen` | Wizard replaces with domain screens |

The placeholder screens cover the canonical demo arc: start → review → track. Apps that need more screens add them; apps that need fewer drop one.

### `frontend/UI-TEMPLATE.md` content

Reference doc the wizard reads during Phase 4 and that survives in the new app. Sections:

1. The 3-column layout — diagram + which component owns each column.
2. Phone screen contract — props (`{ onNext, onBack, state }`), code-level example.
3. SSE event contract — `WorkflowEvent` shape, `useSSE(id)` consumer, FastAPI emission side.
4. WorkflowDiagram contract — `Step[]` shape in `data/workflowSteps.ts`, status-color mapping (pending gray → running blue pulse → done green → retrying yellow pulse → failed red).
5. TemporalCodeView contract — `data/workflowCode.ts` generated shape, highlight-range keying by step id.
6. SettingsModal extension points — adding scenario/mode options without forking the modal.
7. Theming — single source for accent color (CSS variable in `index.css`); wizard sets it once based on domain.
8. Adding a new screen — three-step recipe with code snippet.
9. Replacing the placeholder screens — what Phase 4 does, so a human can repeat it.

### Workflow code drift elimination

`data/workflowCode.ts` is a build artifact, not hand-maintained source.

- `scripts/build-workflow-code.py` reads `workflows/python/src/{{workflows_pkg}}/workflow.py` and writes `frontend/src/data/workflowCode.ts` as a TypeScript string export plus a highlight-range map.
- Wired into `frontend/package.json` as a `prebuild` and `predev` script. Frontend won't run if codegen fails.
- `data/workflowCode.ts` is committed (so the frontend works without running the generator first), but is regenerated on every `npm run build` / `npm run dev`.
- A header comment in the generated file marks it as generated and points at the source.

## Section 5 — README template + cloud / codec

### Two READMEs

| File | Audience | Lifecycle |
|---|---|---|
| `README.md` | Architect using the template | Stays in template repo only; deleted by Phase 7 cleanup |
| `README.template.md` | End users of the new demo app | Renamed to `README.md` by Phase 4, replacing template's own README |

### `README.md` (template-repo) — outline

Architect-facing, ~80 lines:
- What the template is, when to use it.
- Prerequisites: `temporal-coding` skill installed (link), Temporal CLI, Docker, uv, npm.
- Quick start: `cp -r temporal-demo-template my-new-demo && cd my-new-demo && claude` → `/scaffold`.
- What you get: banking-style FastAPI + Temporal + React-Vite demo with 3-column UI; cloud, encryption, optional multi-language, embedded design review.
- Refreshing the embedded design guide (one-liner from Section 3).
- Troubleshooting: `/scaffold --restart`, recovering from mid-run failures, common errors.

### `README.template.md` (becomes new app's README) — outline

Modeled on banking's README, ~250 lines, populated with placeholders. Sections:

1. Title + one-line pitch (`{{display_name}}`, `{{tagline}}`).
2. Hero image / GIF — `.images/{{slug}}-demo.gif` placeholder.
3. Quick start — `./scripts/start.sh` + `--encrypt` + `--cloud-env cloud.env` variants.
4. Scenarios — table of scenario name → what it demonstrates.
5. Architecture — text/mermaid diagram, activity list, saga compensation map.
6. Workflow flow — happy-path step-by-step + compensation rules.
7. Settings — settings-modal options.
8. Operations tab (if human-in-the-loop opted in).
9. Payload encryption (if encryption opted in).
10. Temporal Cloud (if cloud opted in).
11. Development — running services individually.
12. Project structure — annotated tree.
13. Adding a worker language (if multi-language opted in).

### What ships out of the box (banking parity)

All banking-equivalent features ship by default; wizard prunes only if architect declines:

- `cloud.env.example` — banking's verbatim with placeholders for namespace/address.
- `scripts/start.sh` — banking's launcher with package-name placeholders. Supports `--encrypt`, `--cloud-env`, prerequisite checks, Docker vs local detection, cleanup trap.
- AES-GCM codec — `codec.py` and `codec_server.py` from banking, parameterized.
- `docker-compose.yml` — `codec-server` service under `profiles: [encrypt]`.
- `{{APP_PREFIX}}_ENCRYPT` env var (replaces banking's `BANKING_ENCRYPT`).
- Search-attribute registration in `start.sh` ships by default; pruned if Advanced Visibility scenario not chosen.

### Aggressive pruning

When architect declines an optional feature in Phase 2, Phase 4 **deletes** the relevant files rather than leaving inert code behind a flag. New apps reflect what the architect actually asked for.

## Section 6 — Testing & verification

### What gets verified

**At new-app level (Phase 6 wizard guarantees before declaring success):**

1. Generation completeness — grep tree for any remaining `{{` placeholders; abort if found.
2. `uv sync` succeeds — workspace resolves cleanly with new package names.
3. `npm install` + `npm run build` succeeds — frontend type-checks and builds. Codegen for `workflowCode.ts` runs as part of build; codegen failure fails build.
4. `./scripts/start.sh` smoke test — `/api/health` 200, worker connects to task queue, frontend serves index.html. Wizard tears down before exiting.
5. Embedded design review (Phase 5) — surfaces findings, not a pass/fail gate.

### What is not tested

- No unit tests for generated workflow code. Architect adds those if wanted.
- No frontend component tests.
- No e2e tests of new app's UI. Smoke test ends at "dev server responds."

### Template-level testing — deferred to v2

A full scaffold smoke test (run wizard against canned answers, verify runnable app comes out) is deferred. Architects testing this template will catch issues fast since it's their primary tool.

### Failure handling in the wizard

- **Idempotent phases via state file.** State at `.claude/scaffold/state.json` (gitignored). Re-running `/scaffold` resumes from the last completed phase. `/scaffold --restart` wipes state.
- **No silent rollback.** If Phase 4 fails halfway, wizard reports partial state and stops. Destructive cleanup is the architect's call.
- **Smoke-test failure (Phase 6) is not fatal.** Wizard reports and offers debug help; the new app exists.

## Open questions

None outstanding. All sections approved.

## Out of scope

- Publishing the template as a `cookiecutter` or `npx create-…` package.
- Test suite for generated app's domain logic.
- A scaffold smoke test (deferred to v2).
- Generating Excalidraw diagrams in the embedded design review (the `/diagram` skill is not assumed installed).
- Auto-running cost optimization analysis (embedded but opt-in only).
