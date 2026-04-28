# Phase 5 — Embedded design review

Run the embedded Temporal design review against the just-generated workflow code.

## Setup

1. Read `.claude/scaffold/design-review-instructions.md` — the embedded
   skill instructions.
2. Read `.claude/scaffold/design-guide.md` — the best-practices reference.

## Run the review

Follow the instructions in `design-review-instructions.md`. Analyze:
- `workflows/python/src/<workflows_pkg>/workflow.py`
- `workflows/python/src/<workflows_pkg>/workflow_scenarios.py` (if it exists)
- `workflows/python/src/<workflows_pkg>/activities.py`

Produce the structured output in this exact order:

1. **Overview** — brief summary + ASCII or Mermaid diagram of the design.
2. **Best Practices Followed**
3. **Best Practices Not Followed** — specific recommendations
4. **Clarifying Questions** (if any)
5. **Alternative Design Recommendation** (if applicable, with diagram)

**Do NOT include cost optimization in this phase.** Cost optimization is
offered as an opt-in after this review.

## Architect interaction

After producing the review:

> "Here's the design review. Three options:
>   [a] Accept findings as-is — I'll log them and continue.
>   [f] Apply fixes for issues marked actionable — I'll loop back to a
>       partial Phase 4 to update the code.
>   [s] Skip — continue to smoke test without changes."

If `f`, identify which findings have concrete fixes (not "consider X" but
"do X"), apply them via Edit, re-run codegen, and return to this prompt
to re-review.

If `a` or `s`, save the findings to `.claude/scaffold/state.json` and
proceed.

## Cost optimization opt-in

After the main review:

> "Want a cost-optimization analysis too? It's an extra pass that highlights
> opportunities to reduce Temporal billing — useful for production-bound
> demos but not always relevant. (Default: skip.) [y/N]"

If yes, read `.claude/scaffold/cost-optimization.md` and produce a separate
"Cost Optimization Analysis" section.

## Output to state.json

```json
{
  "completed_phases": [0, 1, 2, 3, 4, 5],
  "review": {
    "findings": [...],
    "fixes_applied": true,
    "cost_optimization_run": false
  }
}
```

Proceed to Phase 6.
