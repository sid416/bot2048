# bot2048

Local-only test of an autonomous improvement loop. No GitHub needed.

- `game/` — 2048 engine. Read-only during the loop.
- `eval/` — fixed-seed evaluation, prints one score. Read-only during the loop.
- `bot/policy.py` — the only file iterations may change.
- `scores.csv`, `LOG.md` — one entry per iteration, kept or rejected.

Loop rule: edit `bot/policy.py`, run `python3 eval/run_eval.py`.
Score improved vs the last kept commit → commit. Otherwise → `git reset --hard`.
`main` is always the best bot so far.
