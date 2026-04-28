# Phase 7 — Wrap up

Final cleanup and handoff.

## Step 1 — Print the summary

> "**{{display_name}} is ready.**
>
> URLs:
>   - App:        http://localhost:5173
>   - API:        http://localhost:8000
>   - Temporal:   http://localhost:8233
>
> Start it next time with: `./scripts/start.sh`
>
> Variants: `--encrypt` (codec on), `--cloud-env cloud.env` (Cloud)."

## Step 2 — Offer to delete the wizard infrastructure

> "Want me to remove the scaffolding wizard from this app? It's done its
> job and won't be useful in the running demo. (Default: yes — you can
> always re-clone the template for the next demo.) [Y/n]"

If yes, delete:
- `.claude/commands/scaffold.md`
- `.claude/scaffold/`
- The line in `CLAUDE.md` that mentions the wizard (or delete CLAUDE.md
  entirely if it has nothing else useful)
- This phase's state file: `.claude/scaffold/state.json` (already gone if
  the directory was deleted)

If no, leave it in place.

## Step 3 — Offer initial commit

If the working tree has unstaged changes (highly likely — Phase 4 made
many) and the architect hasn't committed yet:

> "Want me to make an initial commit? I'll stage everything and commit
> with: 'Initial scaffold of {{display_name}}'. (Default: yes.) [Y/n]"

If yes:
```bash
git add -A
git commit -m "Initial scaffold of {{display_name}}"
```

## Step 4 — Suggest next steps

> "Suggested next steps:
>   1. Record a demo GIF and add it as `.images/{{slug}}-demo.gif`.
>   2. Customize the accent color in `frontend/src/index.css` if {{accent_color}}
>      doesn't match the brand.
>   3. Run a real workflow (`./scripts/start.sh`, then click through the
>      phone) to verify happy-path end-to-end.
>   4. Commit and push to your repo when you're ready."

## Done

The wizard exits.
