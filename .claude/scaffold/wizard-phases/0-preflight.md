# Phase 0 — Preflight

Run silent checks. Do not chat with the architect unless something fails.

## Checks

1. **Verify this is the template directory:**
   - `.claude/scaffold/` exists.
   - `.claude/commands/scaffold.md` exists.
   - If either is missing, abort with: "This doesn't look like the
     temporal-demo-template directory. Are you in the right place?"

2. **Verify the temporal-coding skill is available** by checking
   `~/.claude/skills/temporal-coding/SKILL.md` (or running a tool-search if
   in another harness). If missing, prompt the architect:
   > "Heads up — the **temporal-coding** skill isn't installed on this
   > machine. The wizard generates Temporal code in Phase 4 and falls back
   > to general Python knowledge without it. Continue anyway? [y/N]"
   > Default no.

3. **Detect git status:**
   - Run `git status --porcelain` in the working directory.
   - If `git rev-parse` fails (no repo): skip git checks; note that the
     architect probably used `cp -r` and will `git init` later.
   - If a remote named `origin` exists, ask:
     > "I see a git remote `origin` pointing at the template. Remove it?
     > (You'll add your own later.) [Y/n]"
     > Default yes. If yes, run `git remote remove origin`.
   - If the working tree has uncommitted changes, warn:
     > "Working tree has uncommitted changes. Continuing will mix your
     > changes with the wizard's output. Proceed anyway? [y/N]"
     > Default no.

## Output to state.json

```json
{
  "completed_phases": [0],
  "preflight": {
    "temporal_coding_available": true,
    "git_repo": true,
    "git_was_clean": true
  }
}
```

Proceed to Phase 1.
