# Run log: the research suite, part 1

## Read this first

- The plan: `docs/plans/research-suite-1.md`, approved by the owner on 2026-12-29, 12:01. The whole suite's shape:
  `docs/plans/research-suite.md`.
- Decisions: `docs/DECISIONS.md`. D13 (the suite; hub participation paused), D14 (the critics may be designed
  afresh), D15 (critics and colleagues).
- What binds every step: no question to another model beyond what the plan names (step 3: three questions;
  step 10: the first three, then a stop for the owner's yes; step 11: two questions and at most one follow-up
  each). No helper agents. No remote, nothing pushed. Nothing posted or taken on the hub. The owner's private
  strings never in a question.
- Each step ends with its check, a commit (files added by name) and this log ticked.

## State

Steps 0 and 1 done. Step 2 (the runner, the tiers and the layer rule) is next.

## In flight

Nothing is running.

## Checklist

- [x] 0 Records first
- [x] 1 Git and the development template
- [ ] 2 Runner, tiers and the layer rule
- [ ] 3 The one door, and the independence test (three questions)
- [ ] 4 Records: shapes, `claims.json` for the two openings, `suite validate`
- [ ] 5 Checks: lean compile with the axiom audit, script, results, staleness
- [ ] 6 Number trace by declared sources
- [ ] 7 Trust status
- [ ] 8 Command line
- [ ] 9 The planted-error set
- [ ] 10 The first critic experiment (first three questions, then the owner's yes)
- [ ] 11 The first colleague round
- [ ] The plan tier and its report in `docs/testing/reports/`

## Entries

### 2026-12-29, 12:05 — step 0, records
- `docs/DECISIONS.md`: D15 (critics and colleagues); D2 marked changed (approved); the owner's two picks and the
  approval of this plan in the go-aheads table; the waiting list rewritten.
- The approved plan copied to `docs/plans/research-suite-1.md`; `docs/plans/research-suite.md` now points to it
  for part 1.
- Check decision: none (records only).

### 2026-12-29, 12:25 — step 1, git and the development template
- The folder is a git repository: branch `main`, no remote, line endings and file modes set for a Windows drive,
  hooks path `.githooks`.
- From the template: `.claude/settings.json` (the hooks; they begin working the next time Claude Code starts),
  `.claude/testing.json` (Python commands; this run log named as the active one), the rule page,
  `.githooks/pre-commit` (it calls `tools/verify.py` once that exists, step 2), `docs/testing.md`, the report
  folders. Kept as they were: `docs/DECISIONS.md`, `.claude/skills/`, and `.claude/decisions.json`, which gained
  the rule pages as a record, a topic for the suite, and new lines for what a compaction must keep.
- The environment: Python 3.12.14 through `uv` at `~/.local/state/suite/pnp/venv` (98 MB, outside the project),
  with pydantic 2.14.4, pytest 9.2.0, ruff and mypy. Types are checked by mypy, not pyright as the plan's
  implementation note said: mypy needs no second program downloaded and has a pydantic plug-in (Claude's choice).
  Every command sets `UV_PROJECT_ENVIRONMENT` to that folder; step 2's runner does it in one place.
- Check decision, measurement, through `mlock quiet` (the computer stayed quiet for the whole run): `git status`
  0.035 to 0.038 s; Python start with `pydantic` and `suite` imported 0.048 s; pytest start 0.68 s. With the
  environment on the Linux side the Windows drive is fast enough. Hooks: the protocol's `selftest.py`, 88 of 88.
- The decision sweep was started from 2026-12-28. Every decision in the owner's messages of both days is in the
  records (D1 to D15 and the go-aheads table); marked done.
- Not done here: `tools/verify.py` (step 2), so the commit tier does nothing yet.
