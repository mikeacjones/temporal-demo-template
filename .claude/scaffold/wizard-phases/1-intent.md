# Phase 1 — Intent capture

Ask the architect four questions, **one at a time**. Wait for each answer
before asking the next. Do not propose, design, or write code in this phase.

## Question 1 — App name and pitch

> "What are we building? Give me a one-line pitch — the kind of thing you'd
> say at a customer demo. (Example: 'Insurance claims processing demo —
> shows durable claim workflows surviving downstream insurer outages.')"

From the pitch, derive these fields and confirm them with the architect
before locking in:
- `display_name` — Title Case (e.g., "Claims Processing Demo")
- `slug` — kebab-case (e.g., "claims-demo")
- `app_pkg` — snake_case Python package (e.g., "claims_demo")
- `workflows_pkg` — snake_case (e.g., "claims_workflows")
- `task_queue` — Pascal-case (e.g., "Claims")
- `APP_PREFIX` — UPPER_SNAKE env-var prefix (e.g., "CLAIMS")
- `tagline` — the one-line pitch itself

Show the derived values:
> "I'll use these names — change any of them?
>   - display_name: Claims Processing Demo
>   - slug: claims-demo
>   - app_pkg: claims_demo
>   - workflows_pkg: claims_workflows
>   - task_queue: Claims
>   - APP_PREFIX: CLAIMS
>   - tagline: 'Durable claim workflows surviving downstream insurer outages'"

## Question 2 — Domain entity and verbs

> "What's the core thing being processed, and what happens to it? List the
> main steps in order. (Example for banking: 'A Transfer is validated,
> withdrawn from the source, deposited to the destination, then notified.
> If anything fails after withdrawal, the withdrawal is reversed.')"

Capture: `entity` (singular noun), `verbs` (ordered list of activity-name
candidates), `compensation_rules` (informal description of saga rollback).

## Question 3 — User flow / phone screens

Propose a 3-screen flow based on the entity and verbs:
> "Here's a default 3-screen flow:
>   1. Start Screen — architect enters {{entity}} details
>   2. Review Screen — confirm before submitting
>   3. Tracker Screen — watch the workflow execute
>
> Does that match what you want, or do you need more/different screens?"

Capture: `screens` (array of `{name, purpose, fields[]}`).

## Question 4 — Failure scenarios

Offer the canonical four:
> "Pick which failure scenarios this demo should show:
>   [✓] Happy path (always)
>   [ ] Transient downstream failure with retries (recommended)
>   [ ] Business-rule rejection with saga compensation (recommended)
>   [ ] Human-in-the-loop approval (banking-style Operations tab)
>   [ ] Advanced Visibility / search-attribute scenario
>
> Type the numbers to enable. Default: 1, 2, 3."

Capture: `scenarios` (array of scenario IDs).

## Output to state.json

```json
{
  "completed_phases": [0, 1],
  "intent": {
    "display_name": "...",
    "slug": "...",
    "app_pkg": "...",
    "workflows_pkg": "...",
    "task_queue": "...",
    "APP_PREFIX": "...",
    "tagline": "...",
    "entity": "...",
    "verbs": [...],
    "compensation_rules": "...",
    "screens": [...],
    "scenarios": [...]
  }
}
```

Proceed to Phase 2.
