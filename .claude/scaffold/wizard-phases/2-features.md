# Phase 2 — Optional features

Ask the architect four multiple-choice questions in sequence. State the
defaults clearly so they can press Enter.

## Question 1 — Multi-language workers

> "Need workers in languages other than Python? (Default: no — keeps the
> repo lean. You can always add languages later by hand.)
>   [ ] go
>   [ ] typescript
>   [ ] java
>   [ ] dotnet
>
> Type the languages you want, or press Enter to stay Python-only."

## Question 2 — Payload encryption

> "Include AES-GCM payload encryption with a codec server? (Default: yes
> — banking-grade demo.) [Y/n]"

## Question 3 — Temporal Cloud support

> "Include Temporal Cloud connection support (cloud.env, --cloud-env flag
> in start.sh)? (Default: yes.) [Y/n]"

## Question 4 — Bank-Operations-style human-in-the-loop tab

If "human-in-the-loop approval" was chosen in Phase 1, default this to yes.
Otherwise default no.

> "Include a banking-Operations-style tab where employees approve high-value
> requests? (Default: {{default}}.) [Y/n]"

## Output to state.json

```json
{
  "completed_phases": [0, 1, 2],
  "features": {
    "multi_language": ["go", "typescript"],
    "encryption": true,
    "cloud": true,
    "operations_tab": false,
    "advanced_visibility": false
  }
}
```

Note: `advanced_visibility` is computed from Phase 1's scenarios — true if
the "Advanced Visibility / search-attribute scenario" was chosen.

Proceed to Phase 3.
