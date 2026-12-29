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

Steps 0 to 2 done. Step 3 (the one door, and the independence test with its three questions) is next.

## In flight

Nothing is running.

## Checklist

- [x] 0 Records first
- [x] 1 Git and the development template
- [x] 2 Runner, tiers and the layer rule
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

### 2026-12-29, 12:07 — step 1, git and the development template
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
- Correction (12:20): this entry first carried the time 12:25, which was not read from the clock. The commit
  was made at 12:07.

### 2026-12-29, 12:20 — step 2, the runner, the tiers and the layer rule
- `tools/verify.py --tier commit|step|plan|release`: format and lint (ruff), types (mypy, strict), tests
  (pytest). Every check of a tier runs even after one fails; the result goes to `test-results/verify/`; a
  passing step, plan or release tier stamps the code for the protocol's stop gate. The step tier always runs the
  whole fast suite, which takes seconds, so the settings declare no areas. Checks that use real CPU go through
  `mlock heavy`, each on its own; the slow suite is not wrapped as a whole, because each Lean compile in it will
  take `mlock heavy` by itself.
- `tools/devenv.py` is the one place that knows the environment and the caches are at
  `~/.local/state/suite/pnp/`; it also creates the environment (`sync`) and runs its programs (`run`). It hands
  that folder to every program it starts as `SUITE_HOME`, which the suite will read for its own files on the
  Linux side (step 3), so the folder is written down once.
- The tools are started by the system's Python, 3.10 here, so they are formatted and type-checked as 3.10
  (`tools/ruff.toml`, a second mypy run); `src/` and `tests/` are 3.12.
- `tools/testmap.py` writes the catalogue of tests into `docs/testing.md` and the index of tools into
  `tools/README.md`, from each file's first line.
- The layer rule is a table in `pyproject.toml` (`[tool.suite.layers]`): each part of `src/suite/` and the parts
  it may import. The plan drew the layers as one stack; as built, the files-and-tools parts (store, checks,
  models) and the services both rest on the ports and the domain and never on each other, and `app.py` is the
  one place that joins them. The domain, the critics' recipes and the colleagues' part are marked pure: no
  disk, no process, no network (Claude's choice of implementation; the design is unchanged).
- Check decision, unit, both tests shown to fail once. On made-up trees, kept as tests: nine forbidden imports
  (absolute, relative, through the package), an unlisted part, a pure part that imports `pathlib` or
  `subprocess` or opens a file, a table with a circle, a test or a tool without its first line, a stale page.
  On the real tree, planted and removed: a file in `domain` importing `subprocess` and `cli`, an unlisted
  `rogue.py`, a test without its first line, a test file under `src/`. The commit tier failed on each (three
  meta tests, plus lint and types) with exit code 1; with the faults removed the step tier passes: format 0.1 s,
  lint 0.1 s, types 0.3 s and 0.2 s, 24 fast tests 0.6 s (not a quiet measurement).
- Not tested: `tools/verify.py` and `tools/devenv.py` have no tests of their own; they are small, and a fault in
  them shows on the next run. The plan tier has not run: there is no slow or command-line test yet, and the
  runner says "no tests yet" for those two, it does not count them as passed.
