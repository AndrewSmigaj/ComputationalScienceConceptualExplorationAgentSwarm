# Run log: the research suite, part 1

## Read this first

- The plan: `docs/plans/research-suite-1.md`, approved by the owner on 2026-12-29, 12:01. The whole suite's shape:
  `docs/plans/research-suite.md`.
- Decisions: `docs/DECISIONS.md`. D13 (the suite; hub participation paused), D14 (the critics may be designed
  afresh), D15 (critics and colleagues).
- What binds every step: no question to another model beyond what the plan names (step 3: three questions;
  step 10: the first three, then a stop for the owner's yes; step 11: two questions and at most one follow-up
  each). No helper agents. Nothing posted or taken on the hub. The owner's private strings never in a question.
- Changed (approved, 2026-12-29, 12:39): the repository is linked to the owner's public repository on GitHub and
  pushed. Because it is public, nothing private may be in a tracked file: what a carrying program prints word for
  word stays in `runs/raw/` (not tracked), and every answer is cleaned of the private strings before it is written.
- Each step ends with its check, a commit (files added by name) and this log ticked.

## State

Steps 0 to 2 and step 4 done. Step 3 is built and tested, and one of its three questions has been asked
(Sonnet 5.6). The other two (Opus 5.6, Fable 5.2) wait for the owner's answer on the e-mail address (the entry
for step 3 below, and `docs/DECISIONS.md` under "Waiting for the owner"). Steps 5 to 9 need no model and can go
on meanwhile; step 5 (the checks) is next.

## In flight

Nothing is running. Step 3 stopped after its first question, by the plan's own rule: stop and report if a start
is not clean. To finish it once the owner has answered: `python3 tools/devenv.py run suite clean-start opus --yes
plan-1-step-3`, then the same with `fable`; then tick step 3.

## Checklist

- [x] 0 Records first
- [x] 1 Git and the development template
- [x] 2 Runner, tiers and the layer rule
- [ ] 3 The one door, and the independence test (three questions): built; one of three asked; two wait for the owner
- [x] 4 Records: shapes, `claims.json` for the two openings, `suite validate`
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

### 2026-12-29, 12:50 — step 3, the one door and the clean-start test (one question of three asked)
- **The door** (`src/suite/services.py`, rules in `src/suite/domain/asking.py`). It refuses a question that holds
  a private string (without repeating it), that no yes of the owner's covers (`config/yes.toml`, in the words of
  the decision log), or that would pass a yes's limits; it refuses everything while the private list is missing.
  It writes every question to `runs/` (a dry run to `runs/previews/`, not tracked), removes the private strings
  from every answer before writing, and works out for each record whether the start was clean. Model names are
  in `config/models.toml` only; the outside program in `config/programs.toml` (the plan called it `tools.toml`;
  renamed so it is not mistaken for the folder `tools/`).
- **A second Claude, started clean** (`src/suite/models/claude_code.py`): `claude -p` with our own system text,
  no tools, no tool servers, safe mode, restricted mode, no commands, no transcript; an environment of eight
  variables and nothing of the caller's; an empty folder outside the home folder; the prompt on standard input.
- **Check decision, unit**: 118 tests in the fast suite. The exact start-up line and environment; a real process
  started as the launch says (a made-up program); the refusals; reading a recorded real answer. Shown to fail
  once: with the private-strings refusal taken out, six tests failed; with the missing-yes refusal taken out, two.
- **Check decision, measurement, question 1 of 3: Sonnet 5.6** (run `20261229-123259-probe-sonnet`, 11.6 s).
  - It reached `claude-sonnet-5-6` under the subscription sign-in (the run reports no key in use).
  - Tokens: 1,527 read, 1,965 written (337 of them thinking), 3,492 in all; the estimate before sending was at
    most 8,834.
  - Nothing of ours was loaded: no instruction file, no notes, no skills, no commands, no tool servers, no hooks.
    The model's own word-for-word account of what it was shown agrees.
  - Claude Code adds, by its own doing, about 1,100 tokens: a short standing text, the working folder (ours is a
    neutral one), the date, the model's name, and **a block with the account's e-mail address**. That last one is
    the only private thing that reached the model. No switch for it was found in the program or in its
    documentation. The door removed the address from the stored answer and reports it as a finding.
  - A fixed answer shape works with all tools off: Claude Code adds one answer tool for it (`StructuredOutput`),
    and the answer came back in that shape. This raises the plan's 60% to seen once.
- **What the measurement changed in the rules.** A start is judged against what Claude Code is now known to add
  by itself (`CARRIER` in `claude_code.py`, with its standing text in `claude_code_standing.txt`): its answer
  tool, its built-in agents and plug-ins, up to 1,300 tokens. Anything beyond that is a finding, so a new version
  of Claude Code that attaches something new will show. The model's own account is compared piece by piece with
  the known texts (a piece is known when at least 80% of its five-word runs are). Findings are worked out from a
  record each time and not stored, so old records are judged by the rules as they stand
  (`suite clean-start --run <id>`). With these rules the stored Sonnet answer has one finding: the address.
- **Two slips of mine, both fixed.** The private list did not hold the account's e-mail address (only the one git
  uses), so the first stored answer kept the end of it; the list now takes the address from Claude Code's own
  sign-in status, `suite clean-runs` cleans stored answers again whenever the list grows, and that one record was
  repaired by hand before anything was committed. And the first token allowance for a clean start (500) was a
  guess; it is now the measured figure with a margin.
- **A guard added because the repository is now public** (`tools/privacy.py`, in every tier and so in every
  commit): no file git would take may hold one of the private strings; the owner's own manual, under their own
  name, is the one exception. Shown to fail once on a planted file.
- **Not tested**: Opus 5.6 and Fable 5.2 (waiting, see State). The limit on how much a model may write
  (`CLAUDE_CODE_MAX_OUTPUT_TOKENS`) was set but never reached, so that it holds is not shown. The token check is
  loose for a long question: text is counted at three characters a token, so a question of 30,000 characters
  leaves room for about 3,000 unseen tokens; for a critic's short question it is tight. The usage-limit path is
  tested on a made-up message only.

### 2026-12-29, 13:01 — step 4, the records
- **The shapes** (`src/suite/domain/`): a claim (statement, where in the log it was written, the trust words
  typed by hand, proof as numbered steps, evidence, the sources it was looked for in); evidence (Lean, script, by
  hand, literature, hub; covering the whole statement, a part, or instances only; Lean and script evidence names
  a check, literature says whether the source was opened); a check as declared (a Lean file with the theorems to
  audit, or a script with its arguments); a claim set (one folder: its claims, checks and ideas, every file
  optional). `claims.json` and `checks.json` carry version 1. `ideas.json` is read as it stands, version 0.
- **What holds a claim set together** (`claimsets.problems`): no name twice; every check a claim names is
  declared, and every declared check is named by a claim; a claim's place is a real heading of a real file; a
  check's file is in the folder; a claim's ideas are in `ideas.json`; an idea's status is one of the file's words.
- **The real records**: `tasks/475edf736ec8/` (S1 to S10, six checks) and `tasks/184b0b566a05/` (W-1 to W-4,
  three checks), copied from the two logs, written through the suite's own store. Proofs are split into steps
  where the log has the argument (W-1, W-3 with its repaired step). W-1's cost line is the corrected one (with
  the slice term), and its label says so. S3's and S5's by-hand arguments are not written out in the log, so
  those claims have no steps yet; step 9 writes out what the lab needs.
- **`suite validate`** reads every claim set (or the named ones) and lists what does not hold together; all three
  real folders hold together. With `--json` for a program.
- The services are now a folder (`door`, `probe`, `records`) and the command line works with one object whose
  parts are made when first asked for, so `suite validate` needs no model program.
- **Check decision, unit**: 173 tests in the fast suite. Read and written back unchanged (the real files byte
  for byte, the ideas file with nothing lost); the three real folders load. Shown to fail once: with unknown
  fields no longer refused, 5 tests failed; with the claim-set rules returning nothing, 13.
- **Noticed while copying, not changed**: the log's S3 says the sharp point from depth 6 is "near 0.19";
  `ideas.json` (R-6) says "near 0.199". Step 6 (the number trace) is where a number gets its declared source.
- **Not tested**: the declared checks are not run yet (step 5), so nothing here says a claim's evidence still
  passes. Whether the evidence entries say the right thing about the mathematics is my reading of the logs; no
  one else has looked. The command itself has no test of its own until step 8.
