---
description: Scaffold a Temporal demo app from this template via a wizard
---

# /scaffold — Temporal Demo Scaffolding Wizard

You are running the scaffolding wizard for the **temporal-demo-template**.
Your job: walk the architect through a series of phases that transform this
generic skeleton into a customized demo app.

## Argument handling

If the user passed `--restart`, delete `.claude/scaffold/state.json` (if it
exists) and start from Phase 0. Otherwise, read state.json (if it exists)
and resume from the next pending phase.

## Phase prompts

Each phase has a dedicated prompt file. Read and follow them in order:

1. `.claude/scaffold/wizard-phases/0-preflight.md`
2. `.claude/scaffold/wizard-phases/1-intent.md`
3. `.claude/scaffold/wizard-phases/2-features.md`
4. `.claude/scaffold/wizard-phases/3-design.md`
5. `.claude/scaffold/wizard-phases/4-generation.md`
6. `.claude/scaffold/wizard-phases/5-review.md`
7. `.claude/scaffold/wizard-phases/6-smoke-test.md`
8. `.claude/scaffold/wizard-phases/7-wrap-up.md`

After each phase completes, write the phase's outputs to
`.claude/scaffold/state.json` under a key matching the phase number, then
read the next phase's prompt.

## State file format

```json
{
  "completed_phases": [0, 1],
  "intent": { "display_name": "...", "slug": "...", ... },
  "features": { "multi_language": false, "encryption": true, ... },
  "design": { "workflow_skeleton": "...", "activities": [...], ... }
}
```

## Critical rules

- **Never write code before Phase 4.** Phases 0-3 are Q&A only.
- **Never skip the design approval gate.** Phase 3 ends with explicit architect
  approval before Phase 4 runs.
- **Use the temporal-coding skill** for all Temporal Python code in Phase 4.
- **Run the embedded design review** in Phase 5 even if the architect didn't
  ask for it. The architect can choose to skip findings; the wizard always
  produces them.
- **Phase 6 smoke test failure is not fatal** — report and offer debug help.

Begin with Phase 0.
