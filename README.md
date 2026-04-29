# Temporal Demo Template

A reusable starter for building Temporal demo apps with a
Claude Code-driven scaffolding wizard. Uses a phone UI and code-walkthrough-highlight.

## What this is

This template ships:

- **FastAPI backend** with SSE event streaming
- **Temporal Python workflow** with activities, codec, cloud support
- **React + Vite + Tailwind frontend** with the 3-column phone+backstage+code shell
- **Docker Compose** with optional codec-server profile
- **Banking-style `start.sh`** launcher with `--encrypt` and `--cloud-env`
- **`/scaffold` wizard** that turns this skeleton into your demo app
- **Embedded Temporal design review** (no install needed)

The reference apps are
[`banking-app-temporal-demo`](../banking-app-temporal-demo) and
[`taco-app-temporal-demo`](../taco-app-temporal-demo).

## Prerequisites

- Python 3.13 + [uv](https://docs.astral.sh/uv/)
- Node 22 + npm
- Docker (optional but recommended)
- [Temporal CLI](https://docs.temporal.io/cli) — `brew install temporal`
- [Claude Code](https://claude.com/claude-code) — `npm install -g @anthropic-ai/claude-code`
- [`temporal-coding` skill](https://github.com/temporalio/agent-skills) installed at
  `~/.claude/skills/temporal-coding/`

## Quick start

```bash
# 1. Copy this template to your new demo's directory:
cp -r temporal-demo-template my-claims-demo
cd my-claims-demo

# 2. Open Claude Code:
claude

# 3. Run the wizard:
/scaffold
```

The wizard walks you through:
- App name, domain entity, scenarios, screens
- Optional features (multi-language, encryption, Cloud, HITL)
- Design proposal (you approve before any code is written)
- Code generation
- Embedded design review
- Smoke test

When it finishes, your app is runnable: `./scripts/start.sh`.

## Wizard controls

- `/scaffold` — start or resume the wizard.
- `/scaffold --restart` — wipe state and start fresh.

## Refreshing the embedded design guide

The wizard ships verbatim copies of the `design-review` skill content in
`.claude/scaffold/`. They drift over time. To refresh:

```bash
cp ~/.claude/skills/design-review/design-guide.md .claude/scaffold/design-guide.md
cp ~/.claude/skills/design-review/cost-optimization.md .claude/scaffold/cost-optimization.md
cp ~/.claude/skills/design-review/SKILL.md .claude/scaffold/design-review-instructions.md
# Then hand-edit design-review-instructions.md to remove the /diagram step
# (see git history for the exact edits applied previously).
```

## Troubleshooting

**Wizard fails mid-run.** Re-run `/scaffold`; it resumes from the last
completed phase via `.claude/scaffold/state.json`. If a phase is corrupt,
run `/scaffold --restart`.

**Smoke test fails.** Phase 6 isn't fatal. Logs are at
`/tmp/scaffold-smoke.log`. Common causes: port 5173/8000/7233 in use, missing
prerequisite, Temporal CLI not on PATH.

**Frontend won't build.** The `prebuild` hook runs codegen; if the workflow
file has bad syntax, codegen fails. Check
`workflows/python/src/<workflows_pkg>/workflow.py`.

## Project layout

```
.claude/                    # wizard infrastructure
backend/                    # FastAPI + uvicorn
workflows/python/           # Temporal Python workflow + worker
frontend/                   # React + Vite + Tailwind
docker/                     # Dockerfiles + nginx config
docker/_multilang/          # dormant multi-language worker Dockerfiles
scripts/                    # start.sh launcher + codegen
docs/superpowers/           # design specs and plans (this convention)
```

## License

(Architect: choose one before publishing.)
