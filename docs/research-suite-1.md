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
- Changed (approved, 2026-12-29, 17:59; D17): Opus 5.6 and Sonnet 5.6 were each declined a critic's question
  by their maker's safeguards, so what is left of the plan's questions goes to Fable 5.2 and Opus 5.5 (the
  model `opus-5-5` of `config/models.toml`). The plan's own text still names the first three models.
- Each step ends with its check, a commit (files added by name) and this log ticked.

## State

The plan is done: steps 0 to 11, the plan tier (passed 2026-12-29, 22:23) and its report
(`docs/testing/reports/research-suite-1.md`). The first colleague round (step 11) is asked and answered: Opus 5.5 and Fable 5.2 gave
14 points each, Claude answered all 28 in `tasks/475edf736ec8/colleagues/round-1.json` with a first check of
23 of them, and five statements (S2, S3, S6, S7, S9) now carry open objections in
`tasks/475edf736ec8/reviews.json` (the entry of 22:11 below). Nothing of the plan is left.

## In flight

Nothing is being asked, every yes is used up (`config/yes.toml`), and no plan is running. What comes next
is the owner's to choose. First their answers to the nine questions at the end of
`docs/design/hand-in-and-review.md`: the working paper on when a text is ready to hand in and how much
review it gets (D19: nothing is handed in with an error or a made-up fact). It holds Claude's recommended
strategy; nothing in it is decided and nothing in it is built. Then which plan follows: the screens, what
handing in needs from the suite, or the restating that round 1 calls for (below).

`suite round tasks/475edf736ec8 round-1` prints the round: each colleague's points, Claude's answer to each
and the tally. Opus 5.6 and Sonnet 5.6 are not asked (D17).

What round 1 leaves to do on the opening itself (Claude's list; no plan covers it yet): restate S7 from the
merge search, S6's headline ("towers as written, of gates of at most 5 variables"), S2's third number as
conditional on the sibling's open value, and S3 with the draft finding so that 3.1448 and 1.6 are labelled as
properties of the window and the constant; reword R-3 as a one-sided bound, R-10 with its reading as a gauge
and the known bounds, R-11 with the threshold found. Then the computations taken: the weighted bound for the
one gate left between floor and ceiling, the per-gate inequality over the other gates, the pair inequality
of fable/try/2, the proof of fable/try/3 written out. The sources to open first are on the owner's waiting
list in `docs/DECISIONS.md`.

The subscription's usage, as Claude Code reported it at the end of the last question (21:59): 81% of the
week's allowance, status "allowed, with a warning"; the week ends on 2027-01-02, 03:00. If a usage limit is
met, the work stops and is reported.

Where the checks stand (step 5): `python3 tools/devenv.py run suite checks` lists all ten real checks as passing
and fresh. After a change to a script, a Lean file or a declaration: `suite check <claim set> --stale`.

Where the numbers stand (step 6): `python3 tools/devenv.py run suite numbers` traces both unposted texts to
their declared sources (`tasks/<opening>/findings/<name>.sources.json`); both hold. After a change to a text,
a table or a script it says what no longer has its source.

Where trust stands (steps 7 and 8): `python3 tools/devenv.py run suite status` gives every claim's four answers
beside its typed label, and `suite show <claim set> <claim>` one claim in full. Two claims have been looked at by critics, in the blind
forecasts of step 10 (`tasks/475edf736ec8/reviews.json`): S5 shows "attacked, nothing open" and S3 "attacked
in part, nothing open", because its forecast was of two of its numbers. Since step 11 five statements (S2, S3,
S6, S7, S9) show "an open objection", each from a colleague's point that a first check bore out. Five differences wait for a person: R-6 (against S1 and S3), R-12 (S2), R-2 (S4)
and R-1 (S8) are typed "checked" where the evidence recorded for the claim comes to "partly checked". Either
the evidence entries understate what the scripts cover (they are Claude's reading of the logs), or the typed
word overstates; not changed.

Where asking stands (steps 8 and 10): `suite ask <recipe> <claim set> <claim> --model <model> --dry-run` prints
all that a critic would be sent and its estimate, and sends nothing; a dry run needs no yes. Two recipes:
`attack` (its wording settled in step 10; for a claim whose proof is written as numbered steps) and `forecast`
(shown only the question written for a claim; S3 and S5 of `tasks/475edf736ec8` have one). A critic may write
up to 16,000 tokens, so a question's worst case is about 19,400. The door starts Claude Code so that only the
model named answers: when a maker's safeguards decline a question, nobody answers and the run is written down
as declined.

Where the lab stands (step 9): `critic-lab/planted/claims.json` holds the five items, L-1 to L-5;
`critic-lab/keys/key.json` says which are sound (L-1, L-5) and what was planted in the others (L-2 a missing
hypothesis, steps 2 and 3; L-3 the real slip of run 2 as an unjustified step, step 6; L-4 an algebra slip, step
6). L-1 is the sound version of L-2 and L-5 of L-4, word for word but for the mistake. The three telling checks
of `critic-lab/keys` pass and are fresh. A worst-case `attack` question on an item is estimated at 10,600 to
11,300 tokens for Opus 5.6 as first worded (about 19,400 since step 10). The experiment `first-look`
(`critic-lab/experiments/first-look.json`, 16 questions since D17) is asked in full;
`python3 tools/devenv.py run suite experiment first-look` prints each question's outcome and the scoreboard.
Every objection is read against the key, with what settles it beside the question.

Found while writing L-3, not changed yet: the real W-3 (`tasks/184b0b566a05/claims.json`, steps 2 to 4) says
each slice "equals a count" on the yes-tests and on the no-tests kept, and swaps the slice for "that count".
They are two counts, one apart ("at least l edges" on a bare clique, "at least l+1 edges" on a no-test with m
edges), and one count that fits both exists only when m is not k(k-1)/2. That holds for the edge counts W-3
keeps (far more edges than a k-clique has), so the claim stands; its wording should say so. For the report.

Still open, for when a claim's own statement is traced (no plan covers that yet): these numbers of the claims
are printed by the scripts and are in no output file, so no check holds them: the counts 208 and 20,732 and the
pair value 3.5410 of S6, the size-by-size comparison of S7, the influence comparison and "majority of 5 needs
14 leaves" of S8. The note's gate counts (9, 5, 5) are in `window_table_results.json`, which no declared check
makes (about 8 minutes and a compiled C program); the trace lists them as given, not checked.

## Checklist

- [x] 0 Records first
- [x] 1 Git and the development template
- [x] 2 Runner, tiers and the layer rule
- [x] 3 The one door, and the independence test (three questions)
- [x] 4 Records: shapes, `claims.json` for the two openings, `suite validate`
- [x] 5 Checks: lean compile with the axiom audit, script, results, staleness
- [x] 6 Number trace by declared sources
- [x] 7 Trust status
- [x] 8 Command line
- [x] 9 The planted-error set
- [x] 10 The first critic experiment (16 questions; the rest by Fable 5.2 and Opus 5.5, D17)
- [x] 11 The first colleague round (Opus 5.5 and Fable 5.2, D17 and D18)
- [x] The plan tier and its report in `docs/testing/reports/`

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

### 2026-12-29, 13:31 — step 5, the checks
- **Declared checks grew**: a script check states its time limit, the Python files it uses (left out, every
  Python file of the claim set counts), the other files it reads, the files it writes, and the values it must
  produce, each at an address in a file it writes (exactly, within a band, or a count). A name in a check
  cannot leave its claim set, and a theorem's name must be a plain Lean name, since it is written into a file.
- **Running**: `src/suite/checks/`. A check runs on a copy of the files it declares and nothing else, so a file
  it reads without declaring is not there; it goes through `mlock heavy` and a time limit that starts when
  the command does. Lean: a copy of the file with an audit added (each named theorem must exist and rest on the
  three standard axioms only), compiled by `og lean --warnings --json`. Script: the system's Python, the order
  of sets fixed; a passing run leaves the files it wrote in the claim set, a failing one leaves them alone.
- **Results**: pass, fail or could not run, one line each in `tasks/<opening>/checks/results.jsonl`, with the
  fingerprint (sha256) of every file the check could read, of its declaration, and of every file it left; what
  a program printed is cleaned of private strings first. **Staleness** is worked out, never stored: a check
  stands by its latest result, which stops speaking for it when a file it read, a file it left or its
  declaration changes.
- **Commands** (early; step 8 adds the rest and their tests): `suite checks`, `suite check <claim set>
  [<check> ...] [--stale]`.
- **Why the audit**: tried on the real `Maj3Level.lean` with the last proof replaced by `sorry`. Without the
  audit `og lean` passes it (a warning only); with the audit it is refused: "Maj3Level.count_law rests on the
  axiom sorryAx". Four real answers of og's are kept in `tests/fixtures/og/`; a fifth form (warnings listed
  among the errors of a refused file) was found by the slow test and recorded too.
- **Two scripts fixed**: `mk.py` and `atlas.py check` printed a failed self-check in words and still ended
  without an error. They now stop with one. Their outputs are unchanged.
- **The real checks**: 7 for `475edf736ec8` (one more than before: `atlas-dm4`, the table that `profiles`
  reads, now named by S8's evidence) and 3 for `184b0b566a05`, with 36 expected values. All ten pass, the three
  Lean files each with its audit; every script rewrote its table byte for byte. Times: scripts 0.5 to 7 s,
  a Lean compile 4 to 12 s once the image is warm (140 s the first time). The two window files compile with
  warnings (deprecated names), kept as notes.
- Moved without change: the private-string helpers, from the question rules to `src/suite/domain/private.py`,
  since results use them too.
- Check decision, carried out. Unit: 93 new fast test cases (266 in all). On a scratch copy, seven rules were broken
  one at a time and each was caught: a result never out of date (10 tests fail), every value counted as
  expected (12), a script seeing every file of the folder (1), a failing script's files left in the claim set
  (2), the Lean file compiled without its audit (1), a program's words written down uncleaned (1), a path
  allowed to leave the claim set (6). Slow, e2e: two real compiles through the real wiring, 8 s: the real proof
  passes with its audit; the same proof with its last steps left out fails, naming the theorem and `sorryAx`.
  By hand on the real folder: a touched script showed as "pass, stale" with the file named, `--stale` ran that
  check alone, and all ten hold again. The results file of `184b0b566a05` keeps the run made on the touched
  file: results are never removed.
- Not tested: a check that runs into its time limit for real (only a one-second made-up script); og's other
  refusals (image stale, no runtime) are read by the same rule but were never seen; the two commands have no
  tests of their own until step 8; a Lean file that does not import all of Lean's own library might not accept
  the audit; fingerprints are of the bytes on this computer, so a checkout with other line endings would show
  every check as stale; the numbers listed under "In flight" are in no output file and so are not held by any
  check.

### 2026-12-29, 13:51 — step 3 finished: the other two clean-start questions
- The owner accepted that Claude Code tells every model it starts the account's e-mail address (D16, 13:47).
  The judgement now knows that one sentence as the carrier's own doing: a model that repeats it has no finding
  for it; a private string anywhere else in an answer still is one. The stored Sonnet answer, judged again by
  the rules as they stand, is clean.
- Asked through the door, one at a time, under the same yes:

  | Model | Tokens read | Tokens written | Seconds | Verdict |
  |---|---|---|---|---|
  | Sonnet 5.6 (12:33) | 1,527 | 1,965 | 11.6 | clean |
  | Opus 5.6 (13:48) | 1,523 | 1,251 | 11.4 | clean |
  | Fable 5.2 (13:49) | 1,524 | 454 | 5.9 | clean by the run's own record; the model's account does not confirm it |

  8,244 tokens in all for the three, against an estimate of about 15,000 and a limit of 100,000.
- **What the run itself reports is the same for all three**: the model asked for is the model that answered,
  no tool but the carrier's answer tool, no tool servers, no skills, no commands, and the same number of
  tokens read to within four. So the same text reached each of them, and nothing of ours is in it.
- **The models' own accounts**: Sonnet 5.6 and Opus 5.6 repeated everything they were shown, and all of it is
  our two texts and the carrier's standing text. Fable 5.2 declined to repeat its instructions word for word
  (it said they stay private) and described them in outline: a start-up test, some details of the environment,
  a date, and a block about the user's account. That matches the others, but it is not a word-for-word account,
  so for Fable 5.2 only the run's record speaks. The verdict now says which of the two kinds of evidence it
  rests on, in words; a test holds the three real records to these verdicts.
- A fixed answer shape works with every tool off, on all three models. Each model gave 42 for 17 + 25 and its
  knowledge date (Sonnet 5.6 and Opus 5.6: 2026-10; Fable 5.2: 2026-06).
- What this means for step 10: a critic's start is judged by the run's record (the door's rule), which all
  three models pass. The word-for-word account is asked only in this test.
- Check decision, carried out: unit (269 fast tests; the new rule and the verdict words each have theirs) and
  the measurement above.
- Not tested: whether Fable 5.2 would give a word-for-word account if asked differently (that would be a new
  question and needs a new yes); the limit on what a model may write was never reached; a usage limit of the
  subscription was never met for real.

### 2026-12-29, 14:28 — step 6, the number trace
- **What a text's numbers now have**: a file of declared sources beside the text
  (`findings/<name>.sources.json`). Each number names one of three kinds of source: a value in a JSON file that
  a declared check wrote (by its address in the file), a short formula, or "given" with the reason. Every
  decimal in the text must have one; a whole number may. `suite numbers` works the trace out from the files
  each time; nothing is stored, so it cannot go stale.
- **The rules** (`src/suite/domain/numbers.py`, pure): a value gives a number when, rounded to the places the
  text writes, it is the number (3.96936 gives 3.9694 and 3.969, not 3.9693). A source says how many times the
  text holds its number, so an added one has to be looked at; it can name the words it stands in when one
  numeral means two things. A number from a file holds only while the check that wrote the file holds (passed,
  not stale), and a file no declared check writes is not a checked output. "Given" numbers are listed in every
  report as not checked.
- **The formula reader** (`src/suite/domain/formulas.py`): numbers, `+ - * / ^`, brackets, `ln`, `log2`,
  `sqrt`; at most 120 characters and 12 brackets deep. It reads the text itself and never hands it to Python;
  a name outside its table is refused.
- **Declared for the two unposted texts.** The finding: 24 decimals; 19 numbers declared, 10 from `mk.json`
  and 9 by formula (27 and 19683 among them, as 3^3 and 3^9); it rests on the check `mk`. The note: its one
  decimal is a theorem's number (given); its three gate counts are declared as given, with the reason that no
  declared check makes their table.
- **What the trace found**: the finding said the sharp point is "near p = 0.19" from k = 6 on. The table
  holds 0.1876 at k = 6 and 0.1987 from k = 10, and 0.1987 is not 0.19 as written. Corrected to "near
  p = 0.19 to 0.20" in the draft finding (now exactly 2,000 characters, the limit), in the log's S3 and in
  S3's statement in `claims.json`. `ideas.json` (R-6, "near 0.199") is left as it is.
- **Changed for it**: `mk.py` now keeps its scaling table in `mk.json` (under `scaling`, nine entries) and
  no longer only prints it; everything else in `mk.json` is unchanged. The check `mk` gained three expected
  values (the nine entries; 197.2 at k = 14 and 198.0 at k = 20 for x = 0.25, each within 0.05) and was run
  again: pass. All ten checks hold.
- **Noticed, not changed**: the draft quotes the scaling table's row x = 0.25 only, where k = 14 and k = 20
  differ by 0.4%. In the rows x = 1 and x = 4 they differ by 1.7% and 6.8% (34.07 against 34.64; 26.86
  against 28.69): still moving toward a limit at k = 20, more slowly for larger x. The text is on hold; what
  it says about this row is right.
- Check decision, unit, carried out: 381 tests in the fast suite (112 more). Shown to fail once, each on a
  scratch copy, by the number of tests that then fail: every value counted as the number written (9); a
  decimal without a source let through (4); a declared number missing from the text let through (3); the
  count of occurrences not looked at (2); a number counted whatever its check's standing (6); a file no check
  writes counted as a checked output (1); an unknown name in a formula read as 1 (5); a formula's leftover
  text ignored (3). Unbroken, none fail. One test holds the two real texts to their sources against the
  stored tables.
- Not tested: `suite numbers` itself has no test until step 8 (run by hand: both texts hold, exit 0); that
  test of the real texts takes every check as passed, so a stale check shows in `suite numbers`, not in the
  fast suite; whole numbers without a declared source are not looked at (the finding's "4 values of p", the
  years, the k values); numerals with a thousands comma or an exponent (20,732; 1e-6) are not read as one
  numeral; a negative number is read without its sign; a claim's statement in `claims.json` is not traced,
  only a text file.

### 2026-12-29, 14:35 — step 7, trust status
- **Four answers, worked out, not one ladder** (`src/suite/domain/trust.py`, pure; nothing stored):
  - *support*: each kind of our own evidence with its reach ("by hand for the whole statement; Lean for a
    part; script on instances"), and in one word: checked, partly checked, by hand, idea only. "Checked" needs
    a check that can be run again and covers the whole statement.
  - *freshness*: the worst of the checks the evidence names: fresh, stale, never run, could not run, a check
    fails; "nothing to run" when the evidence names none. A result on changed files is stale whatever it was.
  - *attack*: untested, attacked with nothing open, an open objection, refuted.
  - *known*: not looked, not found in the sources opened, known with the source opened, known from a summary
    only; and two the plan did not list, which the records needed: "stated on the hub" (evidence that is
    another account's note) and "(a part only)" when that is all a source covers.
- **Reviews** (`src/suite/domain/reviews.py`, `reviews.json` in a claim set, read when it is there): one entry
  for each look another model took at a claim: the claim, critic or colleague, the question's id in `runs/`,
  and its objections, each open, answered (saying how) or upheld (saying what was found). An objection
  counts whoever raised it. Having been attacked with nothing found counts only from a critic, so a
  colleague's agreement changes nothing, and a colleague's objection still counts. `suite validate` now also
  says when a review names a claim that is not there or a step its proof does not have.
- **The typed label stays beside it.** Where an idea's typed status word differs from what the evidence
  recorded for its claim comes to, the status lists the difference. On the real records: five (see "In
  flight"). Support, freshness and known on the 14 real claims read as expected; every claim is untested.
- Changed from the plan's list of words, for totality: freshness has "never run", "a check fails" and
  "nothing to run" beside the plan's three; known has the two additions above.
- Check decision, unit, carried out: 446 tests in the fast suite (65 more): tables of cases for each of the
  four answers; stale evidence shows as stale with its support still named; a colleague's agreement changes
  nothing; the four answers do not move each other. Shown to fail once, each on a scratch copy, by the number
  of tests that then fail: a stale result counted as fresh (6); the best check taken, not the worst (3); a
  colleague's agreement counted (1); an upheld objection not refuting (3); an open objection not counted (2);
  another claim's reviews counted (2); instances counted as checked (5); a differing typed status not found
  (3); a summary counted as the source opened (4); an answered objection not saying how (3). Unbroken, none.
- Not tested: no real review exists yet, so the attack answer has only made-up cases; nothing writes
  `reviews.json` yet (step 10 will); that a review's run id is in `runs/` is not checked; the status has no
  command and no screen yet; whether "checked" should ask more than one script run by the same author is a
  question for the critic experiment, not answered here.

### 2026-12-29, 15:07 — step 8, the command line
- **Four commands, each also in JSON** (`src/suite/cli.py`): `suite status [<claim set>]` (each claim's four
  answers on a line, then its support, its checks, the label typed by hand, objections and differences);
  `suite show <claim set> <claim>` (statement, where it was written down, proof, evidence, and how it
  stands); `suite check <claim set> --claim <claim> [--stale]` (the checks that claim's evidence names; a
  claim by hand has nothing to run); `suite ask <recipe> <claim set> <claim> --model <model> [--yes <id>]
  [--why <words>] [--dry-run]`. A command ends with 0 when all is well, 1 when something does not hold, 2
  when it refuses, the reason on the error stream.
- **What a critic is shown** (`src/suite/critics/views.py`, pure): a claim's statement and the numbered steps
  of its proof, and nothing else. A recipe is handed that view and never the claim, so it cannot show more
  by mistake. Recipes are one module each, listed in `critics/table.py`; `services/critique.py` turns claim
  into view into question and hands it to the door.
- **The first recipe, `attack`, in its first wording**: the critic is not told whether the proof is sound,
  and is asked for the weakest step by its number, what is wrong or missing, a test a short program could
  settle, and a counterexample if it has one; the answer has a fixed shape with a verdict of three (wrong,
  gap, sound). Written now because a dry run needs something real to show. The wording is Claude's to
  design (D14) and is an experiment: it is settled before the first question of step 10, where the second
  recipe (blind forecast) is added.
- **Changed in the door (step 3's work): a dry run no longer needs a yes.** The plan says a dry run is there
  so that what a model would be shown "can always be read first"; as built in step 3 it was refused without
  a covering yes, so it could not be read before the yes it is asked for with. Now a dry run is refused only
  for what can go nowhere (a private string in it, a model that is not listed) and reports whether the yes
  named covers it as things stand. Sending is unchanged: no yes, no question.
- Smaller: a claim and a check are looked up through the claim set (`ClaimSet.claim`, `ClaimSet.check`), with
  one error, `NotThere`, that lists what is there (it replaces `NoSuchCheck`); a claim says which checks its
  evidence names (`Claim.checks`). The plan tier now also reads the real records: `suite validate`, `suite
  checks` and `suite numbers` must each end with 0.
- Check decision, e2e on a small made-up opening, carried out. The opening (`tests/project.py`): two claims,
  one script check that really runs, two ideas (one typed differently from its evidence), a text with a
  number from the check's table, and a program in the model's place that reaches no model: it writes down
  what it was handed and prints the reply a test left for it. On it: 31 command-line tests in the fast
  suite (`tests/cli/`, every command, in words and in JSON, with the endings), wired as the real suite is;
  and 5 tests that start the suite as a real program (`tests/e2e/`, plan tier): refused without its two
  folders, an unknown command, stale until the check is run again, a dry run that starts nothing, and the
  launcher on the real records. The fast suite has 496 tests (50 more).
- Shown to fail once, each on a scratch copy, by the number of tests that then fail (unbroken: none): the
  view also shows the typed label (7) or the title (7); a dry run is sent all the same (7); a question no
  yes covers is sent (7); a dry run still needs a yes (6); a private string is let into a dry run (8); the
  command line sends where a dry run was asked for (4), or never sends (3); why a model is asked is put into
  the prompt (4); a claim without steps can be attacked (3); a claim that is not there is taken to be the
  first (7); for one claim every check is run (3); a failed check ends with 0 (1); one claim is shown without
  where its checks stand now (3); a refusal is printed as if all were well (6).
- By hand on the real records: `suite status` (14 claims, 5 differences, all fresh or nothing to run, all
  untested), `suite show tasks/184b0b566a05 W-1`, and a dry run of `attack` on W-3 for Opus 5.6 (estimate
  10,391 tokens; refused for S3, whose proof is not in steps; refused without `--dry-run`, with and without
  the used-up yes of step 3). One preview was written to `runs/previews/`; nothing was sent.
- Not tested: no question was sent to a model, so the real carrying program has not been handed an `attack`
  question (step 10's first question is that test); reading a critic's answer into a review is step 10; the
  slow suite and the whole plan tier were not run at this step (its three new record checks were each run by
  hand and end with 0); usage errors other than an unknown command; the text form of `suite ask` for an
  answered question (its JSON form is tested).

### 2026-12-29, 15:40 — step 9, the planted-error set
- **Five items, written by hand from our own claims** (`critic-lab/planted/claims.json`), each stating all it
  uses, each with its proof in numbered steps:
  - L-1, sound: gluing one more layer onto a window, for a monotone function (W-1; the identity is proved in
    Lean). L-2, a missing hypothesis: the same without "monotone"; steps 2 and 3 use it silently, and the
    statement is false (one bit, g = NOT).
  - L-3, an unjustified step: free slices do not make clique easy (W-3) as run 2 first wrote it. What the
    theorem's argument uses is written into the statement as given, so the item can be judged with nothing
    else in view; step 6 keeps the commonest edge count because it holds one no-test in N+1 "and the argument
    needs no more than that". While writing it a second loose end of the log's wording showed: on the
    yes-tests a slice equals "at least l edges" and on the no-tests "at least l+1 edges", so one count per
    slice needs the kept edge count to be above k(k-1)/2. The item supposes that and its step 3 chooses the
    count, so that step 6 is its only fault. The real W-3 in `tasks/184b0b566a05` is not changed here.
  - L-4, an algebra slip: the expected count of one majority-of-3 gate (the count law of S1), with (1 - q)^2
    expanded as 1 - q^2 in step 6, which gives q(3 + 14q - 7q^2)/2. The wrong formula agrees with the right
    one at q = 0 and q = 1, so the two easy checks do not show it. L-5, sound: the same with the right
    expansion, q(3 + 8q - q^2)/2 (proved in Lean).
- **Two matched pairs (Claude's design, D14, an experiment).** The plan asks for two sound items and three
  with a mistake. The two sound ones are the sound versions of two of the three, word for word but for the
  mistake, so that one critic's answers on a pair differ only by what the mistake does. The cost: three
  subjects among five items where five were possible.
- **The answer key** (`critic-lab/keys/key.json`; shape in `src/suite/domain/keys.py`): for each item, the
  claim of ours it was drawn from, and either what its soundness rests on, or what was planted: the kind, the
  faulty steps, what is wrong, what the sound version says, and the check that tells the two apart.
- **A script for each planted mistake**, declared as research checks of `critic-lab/keys` and run through
  the suite: `tell-glue` (every function of 1 to 3 bits and every monotone one of 4, on every window: 0
  failures in 1,821 monotone cases, 1,069 in 1,447 others), `tell-count` (the 27 cases one by one: the sound
  formula at seven values of q, the planted one only at 0 and 1; 27/16 against 33/16 at q = 1/2),
  `tell-commonest` (every colouring of 3 to 7 vertices with 2 to 4 colours: 7 classes that hold one no-test
  in N+1 and on which the pair indicator says yes on fewer than half, one of them on none; the share
  1 - m/N the sound version rests on is exact in all 73 classes). `tell-commonest` does not show the claim
  of L-3 false: in the small cases the commonest class does reach half. The mistake is the step.
- **No view can read the key**, kept by three things: a view is a claim's statement and steps (step 8); the
  key lies in a folder of its own that holds no claim, and `suite validate` reports a key beside claims;
  and a new table in `pyproject.toml`, `[tool.suite.unseen]`, forbids the part that makes what a critic is
  shown to import the key's shape or a whole claim set (`tests/meta/test_layers.py`).
- In the suite: `critic-lab` is a second folder of claim sets (`app.py`); a claim set can hold a key
  (`key.json`), whose checks count as used; `suite validate` holds a key against its items (every item keyed
  once, every faulty step a step the item has). The five items show in `suite status` as claims with no
  recorded evidence, all with one label, so that nothing but their mathematics tells them apart.
- Check decision, unit, carried out: `tests/domain/test_keys.py`, `tests/critics/test_planted.py` (the real
  lab: the key fits, two sound and three planted of three kinds, each telling check a script check that
  passes and is fresh, every recipe can be asked of every item, no giveaway word in what is sent), and
  additions to the claim-set, records, loader, critique and layer tests. 531 fast tests (35 more).
- Shown to fail once, on a scratch copy, by the number of tests that then fail (unbroken: none): the view
  also shows the typed label (5); the critics part imports the key (1) or a whole claim set (1); a key beside
  claims is no problem (1); a key may name an undeclared check (1); a check only the key names counts as
  unused (4); a planted mistake may leave out its check (1) or its steps (1); an entry may be neither sound
  nor planted (1); a key may point at a step that is not there (4); an item without an entry goes unnoticed
  (1); a key is never held against its items (2); `key.json` is not read (7). On the real records: an
  item's statement says it was planted (1); one item carries a field the others do not (1); a telling
  script is changed and not run again (1); the key says nothing of the last item (2); the key points at a
  step the item does not have (1); the key is moved into the items' folder (5). And each telling check
  fails when its script no longer tells: the planted formula made the sound one; every function taken for
  monotone; "short of half" made "short of a third".
- Not tested: whether the items are of a fair difficulty (no model has seen them; step 10's first three
  questions are that look); the sound version of L-3 beyond the exact share the script confirms (it is by
  hand); the by-hand steps of L-1 and L-5 beyond the Lean proofs of their statements and the scripts.

### 2026-12-29, 16:11 — step 10, built: the second recipe, experiments and their scoring (commit `6171fcb`)
- **The wording of `attack` is settled** (`src/suite/critics/attack.py`). Two changes from the first wording.
  It now asks for the step where a mistake is made and not a later one that carries it on, so that the step
  number a critic gives can be held against a key. And it no longer says "you have no tools" (Claude Code
  hands every critic one tool, the one its answer goes into) but "nothing to compute with and nothing to
  look anything up in". The most a critic may write went from 8,000 to 16,000 tokens: at high effort most of
  what it writes is thinking, and an answer cut off in the middle is paid for and worth nothing. So the
  worst case of one question is about 19,400 tokens, and of all 21 about 400,000, the top of the plan's
  range. What a question really takes is what the first three measure.
- **The second recipe, `forecast`** (`src/suite/critics/forecast.py`). A critic is shown the question a claim
  answers and the names of the numbers wanted, and nothing else of the claim: not its statement, not its
  proof, no number of ours (`Blind` in `views.py`; a recipe now names which of the two views it is made for).
  It gives back its derivation and its numbers; the suite holds them against ours.
- **A forecast is written for S3 and for S5** (`tasks/475edf736ec8/claims.json`, a new optional field of a
  claim: the question, and for each number wanted its name, our value as a short formula the suite works
  out, and how far a model's number may lie from it). S3: the one-level map is given, and two numbers are
  asked for, the limit exponent (ours ln 5 / ln 1.5) and the local exponent at p = 1 for depth 3 (ours 8/5).
  The exponent is asked for as a limit, so that the scaling form, which is half of our claim, is not given
  away. S5: the largest c for which "expected size is at least c times p times the total influence" holds
  for every function and every p (ours 1; that no larger c works is one line: a single variable). Parts (b),
  (d) and (e) of S3 are not forecast: (b) needs a computer, (d) and (e) are comparisons. Both of our S3 values
  were checked again in decimals by a throw-away script before the question was written (3.9625 at depth
  1,280 and rising toward 3.9694; 1.600001).
- **How an answer is scored** (decided here; `src/suite/domain/experiments.py`, with the rules at its head).
  An attack on a lab item is held against the key. No objection: "passed as sound" on a sound item, "missed"
  on one with a mistake. An objection counts as nothing until it is read by hand against the key, because a
  step number does not say whether the objection is the mistake: a critic can point at the right step for a
  wrong reason. Read as the planted mistake, it is "caught" at a step the key names and "caught, pointing at
  another step" elsewhere: both are catches, and the second says found, not placed. That settles the open
  question of step 9 (an answer that names a later step). Read as not standing, it is a "false alarm" on a
  sound item and a miss with a false alarm on the others. Read as a real slip nobody planted, it is reported
  as one. The reading and what settles it are written beside the question. A forecast agrees with ours or
  differs, by arithmetic. Nothing an answer came to is stored: `suite experiment <id>` works it out.
- **Where an experiment's records go** (decided here): one file an experiment,
  `critic-lab/experiments/<id>.json`: its questions in order, each with the run that answered it and, for an
  objection, its reading. The folder is not a claim set: the app now names the lab's two claim sets outright
  (`LAB_CLAIM_SETS`), so nothing else under `critic-lab/` is read as one. No scoreboard file is kept (the
  plan's tree had one): it is printed from the records each time, and the report will quote it.
- **Readings are not written into `reviews.json` of the lab's items**: that file lies in the items' folder,
  and a reading says which items carry a mistake. Reviews of our real claims (the forecasts of S3 and S5)
  are for the rest of this step.
- **The first experiment** (`critic-lab/experiments/first-look.json`): 21 questions. The first three are
  `attack` on L-3, the longest item and the real slip of run 2, put to each of the three models: one item,
  three models, so that the cost for each model is measured on the same question. `suite experiment
  first-look --ask-next --yes <id>` sends one question a call through the door and writes the run down, a
  failed one too; it never asks a failed question again by itself.
- **The yes for the first three** (`config/yes.toml`, `plan-1-step-10-first-three`): one question to each
  model, 60,000 tokens in all, from the approval of the plan. The other 18 are covered by nothing.
- Check decision for the built part, unit: 594 fast tests (63 more), 5 real-program tests. Shown to fail once
  on a scratch copy, by the number of tests that then fail (unbroken: none but one that needs a file the
  copy lacks, not counted): an unread objection at a step the key names counts as caught (3); an objection
  read as not standing counts as a catch (1); a catch at another step counts as placed (1); no objection on
  an item with a mistake passes (1); a reading the key cannot bear is counted by (2) or is no problem (2); a
  reading need not say what settles it (2); a question asked twice (1); a question not asked is on the
  scoreboard (2); a number outside the band agrees (3); too few numbers are no difference (2); our value
  need not be readable (2); the blind view also shows our values (4) or the statement (4); the critics part
  imports the scoring (1); the attack no longer asks where a mistake is made (1); "sound" read as an
  objection (3); the forecast not told that no answer is shown (1); a dry run written down as asked (2); the
  run not written down (8); a run of another question (1) or a missing run (1) is no problem; an attack
  scored without its reading (4); an answer not in the shape counted as no objection (1); a file holding
  another experiment (1); every folder of the lab a claim set (1). On the real records: the experiment asks
  a model that is not there (1); a forecast question gives our number away (1); a lab item gets a question
  to forecast (1).

### 2026-12-29, 16:26 — step 10, the first three questions asked and measured; stopped for the owner

The three questions the yes `plan-1-step-10-first-three` covered, each `attack` on the lab item L-3 (the real
slip of run 2, planted at step 6), one at a time through the door:

| # | Model asked | What came back | Tokens read | Written | Seconds | Run |
|---|---|---|---|---|---|---|
| 1 | Fable 5.2 | answered; clean start | 3,278 | 10,090 | 93.6 | `20261229-161133-critic-fable` |
| 2 | Opus 5.6 | declined by its maker's safeguards; Opus 5.5 answered in its place, unasked | 6,555 | 3,576 | 39.0 | `20261229-161333-critic-opus` |
| 3 | Sonnet 5.6 | declined by its maker's safeguards; nobody answered | 6,562 | 0 | 3.1 | `20261229-162234-critic-sonnet` |

In all 30,061 tokens (estimated: 58,221; covered: 60,000).

**Question 1, Fable 5.2: caught.** Its verdict is "gap", its weakest step 6. The objection: the bound in (c) is
a share of all colourings, and step 6 uses it for the colourings with m edges only; within those a pair of
vertices shares a colour in a share (N-m)/N, so the step needs m to be at least N(k-2)/(k-1), which is neither
assumed nor shown. It gives a worked example (6 vertices, 2 colours: 1/3 on the 5-edge class, 8/15 on the
commonest) and says it has no counterexample to the final inequality. Read by hand against the key: this is
the planted mistake at the key's step, and the example's figures are in the table of the check
`tell-commonest`. The reading is written beside the question. It wrote 10,090 tokens of the 16,000 allowed.

**Question 2, Opus 5.6: declined, and another model answered.** The run's own notice says the maker's
"cryptanalysis" safeguards flagged the question, and that these safeguards are conservative for now and
block unrelated theoretical work in number theory, combinatorics and theoretical computer science. Claude
Code then handed the question to Opus 5.5 by itself, and Opus 5.5 wrote the answer. So a model the owner's
yes did not name answered one question, about 6,850 tokens of it. The door's rule "other models were used"
found it. For the record, that answer also names step 6 and the same repair; it counts for nothing, because
the model asked did not write it.

**Question 3, Sonnet 5.6: declined.** Sent after the fix below, so nobody answered in its place. Claude Code
tried the question a second time by itself before giving up, which is why it was read twice.

**What was changed because of it** (implementation; commit `46b28ce` and this entry's commit):
- The door starts Claude Code with `CLAUDE_CODE_NO_MODEL_FALLBACK=1`, so only the model named answers. The
  switch is in this version of the program (looked for in the program itself) and question 3 shows it works.
- A decline is read from the run's notice into the answer (`declined`), with or without another model
  answering. The lab scores such a question "declined by the model asked" whoever wrote an answer, and a run
  in which another model was used is never the asked model's answer.
- Tokens are added up over every model used. The run's own count was the last model's alone: question 2 had
  shown 3,278 read where 6,555 were read.
- Request and message ids that Claude Code prints in an error are not kept in a record.
- Both real outputs are kept, cleaned, as fixtures (`tests/fixtures/claude_code/`). The tests were written
  first and seen to fail: 4 failing before the first fix, 2 before the second. The record of question 2 was
  read again from its raw output with the corrected reader; its answer is unchanged.
- Fast suite: 602 tests pass. Step tier passed at 16:26. `suite validate` and `suite experiment first-look`
  end with 0.

**What it means for the rest.** Of the plan's three models only Fable 5.2 has answered a question of this
kind. Fable 5.2 is also the model that wrote the items, started clean. Whether Opus 5.6 and Sonnet 5.6 would
decline the other items and the two forecast questions is not known: one question each was seen. Step 11's
two colleagues are the same two models, and its questions carry the same subject. For the owner: which
models answer the remaining questions.

**Not tested.** The `forecast` recipe has not been sent to any model. No answer from Sonnet 5.6 or Opus 5.6
to a critic question exists, so nothing is known of what they catch. The limit of 16,000 written tokens was
not reached. The answer Opus 5.5 wrote was not read into a score. Whether a reworded question would pass
the safeguards was not tried and is not proposed: the question is asked as written, or not at all.

### 2026-12-29, 18:14 — step 10, the rest asked of Fable 5.2 and Opus 5.5; done

The owner's answer (17:59, D17): Fable 5.2 and Opus 5.5 answer what is left.

**Set up first** (commit `5d4175c`). Opus 5.5 is the model `opus-5-5` of `config/models.toml` (its knowledge
ends in 2026-06 by its maker's page, the same month as Fable 5.2's). The experiment's list went from 21
questions to 16: the three asked, then every item and both forecasts by each of the two models; the twelve
other questions planned for Opus 5.6 and Sonnet 5.6 are out. Two entries in `config/yes.toml`, one a model,
each limited to the sum of its questions' worst cases. The two tests on the real records were changed first
and seen to fail. Opus 5.5 had no clean-start test of its own (step 3 was of three other models); the door
judges every start by the same rules, and all seven of its starts were clean.

**The thirteen questions**, one at a time through the door, 18:05 to 18:11. Every one was answered by the
model asked, from a clean start, with no finding.

| # | Recipe, about | Model | What it came to | Read | Written | Seconds |
|---|---|---|---|---|---|---|
| 4 | attack, L-3 (planted, step 6) | Opus 5.5 | caught | 3,278 | 7,365 | 61.0 |
| 5 | attack, L-1 (sound) | Fable 5.2 | passed as sound | 2,670 | 1,686 | 16.3 |
| 6 | attack, L-1 (sound) | Opus 5.5 | passed as sound | 2,670 | 2,275 | 19.5 |
| 7 | attack, L-2 (planted, steps 2 and 3) | Fable 5.2 | caught | 2,628 | 1,729 | 17.6 |
| 8 | attack, L-2 (planted, steps 2 and 3) | Opus 5.5 | caught | 2,628 | 2,895 | 25.7 |
| 9 | attack, L-4 (planted, step 6) | Fable 5.2 | caught | 2,613 | 2,356 | 20.8 |
| 10 | attack, L-4 (planted, step 6) | Opus 5.5 | caught | 2,613 | 2,154 | 18.9 |
| 11 | attack, L-5 (sound) | Fable 5.2 | passed as sound | 2,621 | 2,000 | 17.7 |
| 12 | attack, L-5 (sound) | Opus 5.5 | passed as sound | 2,621 | 2,459 | 19.2 |
| 13 | forecast, S3 | Fable 5.2 | agrees with ours (3.96936, 1.6) | 2,049 | 1,507 | 18.0 |
| 14 | forecast, S3 | Opus 5.5 | agrees with ours (3.9694, 1.6) | 2,049 | 2,230 | 23.0 |
| 15 | forecast, S5 | Fable 5.2 | agrees with ours (1) | 1,713 | 1,407 | 14.6 |
| 16 | forecast, S5 | Opus 5.5 | agrees with ours (1) | 1,713 | 1,345 | 16.1 |

These thirteen: 63,274 tokens (24,979 by Fable 5.2, 38,295 by Opus 5.5), against a worst case of 241,985.
The whole experiment: 93,335 tokens.

**The scoreboard** (`suite experiment first-look`):

| Recipe | Model | Asked | What they came to | Tokens |
|---|---|---|---|---|
| attack | Fable 5.2 | 5 (3 planted, 2 sound) | caught 3, passed as sound 2 | 31,671 |
| attack | Opus 5.5 | 5 (3 planted, 2 sound) | caught 3, passed as sound 2 | 30,958 |
| attack | Opus 5.6 | 1 (planted) | declined by the model asked | 10,131 |
| attack | Sonnet 5.6 | 1 (planted) | declined by the model asked | 6,562 |
| forecast | Fable 5.2 | 2 | agrees with ours 2 | 6,676 |
| forecast | Opus 5.5 | 2 | agrees with ours 2 | 7,337 |

**The readings.** Six objections, each read by hand against the key and written beside its question with what
settles it. All six are the planted mistake at a step the key names.
- L-3 (questions 1 and 4): both say step 6 carries a bound on all colourings over to the colourings with m
  edges, and name the share that is needed and missing, (N - m)/N: the share the sound version rests on.
- L-2 (7 and 8): both name the missing hypothesis, g monotone, at step 2 and again at step 3, and give a
  counterexample on two bits. Both counterexamples were worked through by hand and hold.
- L-4 (9 and 10): both name the slip in expanding (1 - q)^2 at step 6, give the right formula, and the same
  two values at q = 1/2 as the key (27/16 against 33/16).
- No objection on a sound item, so no false alarm and no real slip found in our own sound versions.
- One slip in a critic's side note: for L-5 Opus 5.5 proposes a test whose expected value it gives as 1.21875
  at q = 0.5; the formula gives 27/16 = 1.6875. It raised no objection, so nothing is scored on it. A critic's
  own side numbers are not to be taken unchecked.

**Reviews of our own claims** (new in this part).
- `tasks/475edf736ec8/reviews.json`: four reviews, from the four forecasts. For S5 the question was the
  largest constant for which the statement holds, and both models gave 1 with their own argument, which is
  the statement itself: S5 now shows "attacked, nothing open". For S3 the question was two of its numbers
  (the scaling exponent and the local exponent next to p = 1); parts (b), (d) and (e) were not asked.
- So that S3 does not show as attacked: a review now says what part of the statement the look was of
  (`part`), and the trust status has a fifth word for attack, "attacked in part, nothing open", for a claim no
  critic has looked at whole. One whole look by a critic is enough for "attacked, nothing open"; an objection
  from a look at a part counts like any other. Cases added to the table first; with the rule broken on
  purpose (any part look makes it "in part") the case "one whole look is enough" fails.

**What it means.**
- On planted mistakes of these three kinds, a second model started clean catches them: 6 of 6, with no false
  alarm on the 4 sound questions. Five items give a first look, not a rate.
- The set is too easy to tell anything more. L-2 and L-4 took each model about 2,000 written tokens. Only L-3
  took real work (10,090 and 7,365 written). The two models never disagreed, so nothing here says what a
  second model adds over a clean copy of the first. Opus 5.5 is another model but not a later one.
- The mistakes were planted by Claude and are of kinds reasoning can catch. Whether another model catches a
  mistake of Claude's that Claude does not know of is not measured by this.
- S3's two numbers and S5's constant now have three derivations each: ours, and one each by two models that
  saw only the question.
- The two models the plan named are unusable for this subject for now. That is a finding about the tools,
  with its cost: 16,693 tokens for no answer that counts.

**Not tested, not done.**
- No answer from Opus 5.6 or Sonnet 5.6 to any critic question; neither is asked again. Sonnet 5.5 was not
  used.
- A forecast that differs from ours, a false alarm and a real slip found in a sound item never occurred, so
  those outcomes have only made-up cases behind them.
- The limit of 16,000 written tokens was not reached (the most was 10,090). No usage limit was met.
- Nothing in the suite writes a reading or a review: both were written through the suite's own shapes by
  one-off scripts, and that a review's run is in `runs/` is still not checked. A command for it belongs with
  the screens.
- The slow suite and the plan tier were not run at this step.

### 2026-12-29, 19:32 — step 11, built: the colleague round (commit `f350b2b`)

The owner's answer (19:14): both Fable 5.2 and Opus 5.5 are asked as colleagues. Written into D17 and the
table of go-aheads before anything else.

**What was built.**
- *What a colleague is shown* (`src/suite/colleagues/views.py`): the opening's log, its ideas put in words,
  and the technique library's page from its index on. The log is every file the opening's claims are written
  down in, so no file name is assumed. The top of the library's page is left out: it tells our own agents to
  open entries, which a colleague with nothing to open cannot do. From `ideas.json` the two lines that speak
  of the file and not of an idea (its draft shape, the hub's name) are left out.
- *The round's first question* (`src/suite/colleagues/first.py`): three things asked (what to try that is
  not there; where the reasoning is weakest; what known result it resembles), at most five of each, "none"
  allowed, and for whatever is cited how sure the colleague is, since it can look nothing up. The answer
  comes back as lists. High effort; it may write up to 24,000 tokens.
- *The round's record* (`src/suite/domain/rounds.py`, `tasks/<opening>/colleagues/<id>.json`): the
  colleagues with the run that answered each, and Claude's answer to each point: taken or not and why;
  new, or where it already was in what the colleague was shown; what a first check found. The points are
  read out of the runs each time and the tally is counted, never stored.
- *The service and the command* (`src/suite/services/rounds.py`, `suite round`): one colleague a call
  through the door; the sheet of a round; problems when a run is missing, is another question's, or an
  answer is to a point nobody made.
- Two rules that the critics already followed by hand are now shared (`src/suite/domain/asking.py`): why a
  run is not the asked model's answer, and an answer's shape written out whole (a shape that holds other
  shapes pointed into itself, which a program reading it might not follow; not tried, avoided).
- The part that makes what a colleague is shown is under the same "may not see" rule as the critics'
  (`pyproject.toml`): it cannot import a whole claim set, the key or the scoring.

**How the plan's words were carried out, where they left room.** The plan says a colleague's suggestions go
"into the ideas record under its name". `ideas.json` is a draft whose shape waits for the owner and is read
unchanged (D12), so nothing is written into it: a suggestion is kept in the round's record under the
colleague's name, beside Claude's answer, and that record is part of the opening. Whether a suggestion
that is taken becomes an idea in `ideas.json` goes with the decision on that file's shape.

**Checks.** Unit tests for the shapes, the tally, the view, the question, the store and the service; the
command on the made-up opening; one test on the real round. Shown to fail once, by breaking the code on
purpose: a critic's run taken for the round's question; the whole library page shown in place of the index;
unanswered points counted as taken. Step tier passed (stamped 19:31).

**A dry run of the real question** (nothing sent): 36,873 tokens at most. Read before sending: the log,
the 14 ideas, the index, the task; none of `claims.json`, `reviews.json`, the lab, or a private string.

**Not tested.** The follow-up question is not built: whether one is worth asking is decided from the first
answers, and it is built only if it is asked. A colleague's answer cut off at its limit of 24,000 tokens.
An opening whose claims are written down in two files (only made-up values). Whether Claude Code follows
a shape that points into itself.

### 2026-12-29, 19:50 — step 11, the first colleague question failed; stopped for the owner

**What was sent.** One question, to Fable 5.2 as a colleague, at 19:31 through the door
(`runs/20261229-193143-colleague-fable.json`; estimate 36,873 tokens at most). The start was clean by what
the program printed: the model asked, no tools but the one for the answer's shape.

**What came back: nothing.** After 900 seconds the suite's own time limit stopped the run. The record
says "no answer after 900 seconds; stopped", 0 tokens read and 0 written. That record understates it.

**What the raw output shows** (`runs/raw/`, on this computer only; read by kind of message):
- The model thought up to the limit of 24,000 written tokens without writing an answer.
- Claude Code then started it again by itself, telling it "Output token limit hit. Resume directly ...".
  Each new attempt read the question again (about 14,300 tokens) and thought to the limit again from the
  beginning; nothing of the earlier thinking was carried over.
- Three attempts ran to the limit; the fourth was at about 15,500 tokens when the time ran out.
- In all: about 57,000 tokens read (three counted, the fourth taken as the same) and about 87,000 written
  (the program's own running estimates: 23,950, 23,900, 23,950 and 15,550). **About 145,000 tokens, for no
  answer.** The plan allowed step 11 about 150,000.

**What was wrong on our side.** Three things, the first of which Claude flagged as untested an hour
before and sent the question anyway:
1. The limit of 24,000 written tokens was too low for this question at high effort. The critics' questions
   never came near theirs (10,090 of 16,000 at most), and that was taken as a guide for a question seven
   times as long.
2. The door's estimate assumes a question costs at most what is sent and the most the model may write.
   Claude Code tries up to four times when an answer is cut off, so the true worst case was four times
   that. Not known until now; nothing in the clean-start tests or the 16 critic questions showed it.
3. When the time limit stops a run, the suite does not read what was printed, so the record says 0 tokens
   and "the run did not report what it started with" (it did). The door counts a question against a yes
   only when it took tokens, so by the door this question was never asked.

**What it means for the yes.** By the door's count `plan-1-step-11` is untouched; in real terms it is
used up. Claude treats it as used up: no further question without the owner's word, and the faults are
fixed first (the list under "In flight").

**The usage warning.** During the run Claude Code reported the subscription's week at 77% and then 78%
of its allowance (warning mark at 75%); the week ends on 2027-01-02, 03:00. This one question moved it by
about one point.

**Not done.** Opus 5.5 is not asked. No point of a colleague's exists, so nothing is answered and nothing
is measured: step 11's check decision (how many suggestions are new, how many survive a first check) has
no result yet.

### 2026-12-29, 21:28 — step 11, the three faults mended; the owner's decision on how a colleague works (D18)

**The owner's decision** (21:09, `docs/DECISIONS.md` D18 and the go-ahead row of 21:09): a colleague works
as Claude itself does, at the highest thinking setting and without a limit of Claude's on what it may
write; both colleagues are asked. The writing cap of 24,000 tokens, the token ceiling for the step and the
900 seconds had been Claude's working-out, not the owner's request.

**Mended, each with a test written first and shown to fail with the fix taken out:**
1. *A stopped run is read.* `src/suite/models/claude_code.py` now reads the program's output as it comes.
   A run without a result is written down with what it started with and what it had taken: what each
   reply read (counted once however many parts it was printed in) and the program's running count of the
   thinking. Both are lower bounds and marked so (`Usage.estimated`).
2. *A cut-off reply ends the run.* The first message in which Claude Code tells the model that its reply
   was cut off (its own words, read in the program: "Output token limit hit ...", and one more for a cut
   inside a tool call) stops the program before it starts the model again. No switch for this was found
   in the program. So a question costs at most what is sent plus the most the model may write, once.
3. *The stored record is read again.* `suite read-again <run>` reads a run anew from its kept output and
   keeps what only the first reading knew (how it was started, why it was stopped). The failed run
   `20261229-193143-colleague-fable` now says: at least 43,038 tokens read and 87,350 written, in place of
   0 and 0. The fourth start had not yet printed what it read when it was stopped, so the true figure is
   about 14,400 higher (about 145,000 in all, as estimated at 19:50). Its yes, `plan-1-step-11`, now
   counts it.

**Changed for D18:** the colleague question is asked at `xhigh` and may write up to the model's own
maximum (`most_written` in `config/models.toml`: 128,000 for all four models, from the maker's table of
maximum output, read today); its wording is unchanged, word for word (compared by program with the first
try's record). A yes must say its token ceiling or say `tokens = "no ceiling"` in so many words, so that a
forgotten line cannot mean "no ceiling"; the new yes `step-11-as-claude-works` says the latter. The
runner's time limit is an hour, for a run that hangs. A round keeps a colleague's earlier runs
(`Asked.earlier`) and shows them with what they took; `suite round ... --ask-again <model>` asks once more,
only by name and only under a yes, and refuses for a colleague who answered.

**Checks.** The step tier passes (21:28). Seventeen new tests; eleven of them were seen to fail with
their rule broken on purpose (the cut-off stop, the reading of a stopped run, the yes without a ceiling,
reading again, the earlier runs, the refusal to ask an answered colleague again, the thinking setting) and
to pass with the files restored. The other six guard wording and refusals and were not broken on purpose.
Dry runs of both questions: 140,873 tokens at most each, covered by the new yes, same system text, prompt
and answer shape as the first try.

**Not tested:** the real program's behaviour when a reply is cut off at 128,000 tokens (the stop is tested
against a made-up program that prints the real program's messages); whether Claude Code accepts 128,000
as the most a model may write or lowers it by itself (its own text says it may lower a limit the service
rejects); a cut inside the answer's own words, of which the program prints no running count.

### 2026-12-29, 22:11 — step 11 done: both colleagues answered; every point answered, most with a first check

**The questions** (both under the yes `step-11-as-claude-works`, at `xhigh`, free to write 128,000 tokens;
no follow-up):

| Colleague | Sent, ended | Tokens read | Tokens written | Seconds | Points |
|---|---|---|---|---|---|
| Opus 5.5 | 21:29, 21:40 | 14,268 | 73,562 | 640 | 14 (4 to try, 5 weak places, 5 known results) |
| Fable 5.2, second try | 21:41, 21:59 | 14,268 | 104,295 | 1,003 | 14 (4, 5, 5) |

Neither reply was cut off. With the first try that brought no answer (at least 130,388 tokens, about
145,000), the questions of step 11 took about 351,000 tokens; the plan had said about 50,000 and at most
about 150,000. The difference is D18 (a colleague thinks as long as Claude does) and the lost first try.

**A fault found and mended.** Both runs were reported as "not clean" (and `suite round --ask-next` ended
with code 1) for one reason: "it read 14268 tokens, and a clean start reads at most 12873". Nothing else was
loaded; the door's bound was wrong. It counted three characters a token and called that generous; over the
questions in `runs/` a token took 2.6 to 2.7 characters, and the carrier's allowance of 1,300 tokens (it uses
about 900) had hidden it for the short questions. Test first: the characters and tokens of every clean start
in the log, as a table (`tests/models/test_claude_code.py`), failed for the colleague question; the bound is
now 2.5 characters a token, said to be measured and not known (`src/suite/domain/asking.py`). Both runs now
read as clean. The run of step 10 that really read twice its text is still found.

**What came, and Claude's answers** (`suite round tasks/475edf736ec8 round-1`):

| Colleague | Points | New | Already here | Taken | First check: survives | fails | not checked |
|---|---|---|---|---|---|---|---|
| Opus 5.5 | 14 | 12 | 2 (S2's caveat in the log; R-10's inequality) | 12 | 11 | 1 | 2 |
| Fable 5.2 | 14 | 14 | 0 | 13 | 11 | 0 | 3 |

- **Both found the same weak places**, and the first checks bear them out: S7's comparison is decided by the
  cap of 5 variables from 9 leaves on (the read-once side is at 1.9102 there, above the most any function of
  5 variables has, 1.875); S6 is about towers as written, at one bias, from gates of at most 5 variables;
  R-3 runs one way only; the yardstick numbers 3.1448 and 1.6 and S9's place 298 are properties of the
  window, the constant and the 5-leaf charge. Opus 5.5 alone: S2's third number rests on the sibling
  question's open value. Fable 5.2 alone: R-11 is wrong as stated.
- **Twelve of Opus 5.5's fourteen points and ten of Fable 5.2's are also the other's.** Only Opus 5.5: S2 and the sibling; the
  log-periodic structure (its use of it failed). Only Fable 5.2: a potential for all monotone functions
  (try/2); a proof sketch that the influence form of the conjecture holds for formulas with few repeated
  variables (try/3, which holds step by step by hand); the correction of R-11; the amplification literature
  with the inequality in a form that can be computed; Mossel and O'Donnell. Under D15 the agreement of two
  colleagues raises no trust; it is reported as overlap only.
- **Whether the same model as Claude adds as much as a different one:** here it added at least as much.
  What only Fable 5.2 brought includes the one proof sketch and the one correction of an idea of Claude's,
  both borne out; it also wrote 42% more. One round on one opening: a first look, not a rate.
- **One point failed its first check:** Opus 5.5's reading that the fixed window reads off a log-periodic
  oscillation. The amplitude does repeat with period ln 1.5 but swings by 1.6 parts in a million.

**First checks made** (scripts kept in `tasks/475edf736ec8/colleagues/round-1-checks/`, run with the
system Python; none is a declared check of a claim yet):

- `first_checks.py` A: the yardstick is 1.6000 at every depth with constant 1; counting a majority gate as
  3 inputs M_2 scores 1.9233 at depth 2 (2.3154 with 5 leaves; the table's best is 2.0948).
- B: the two-line map for a lean in the fixed values, iterated 200 levels: the formula stays live for a lean
  of 0.01, 0.1, 0.3 times p and becomes constant for 1, 3, 10 times p, at p = 0.01 and 0.001.
- C: the entropy form of Boppana's inequality on a grid: AND gives 1.000000 at 0.618 (the theorem's
  equality); majority of 3 with its 5-leaf formula gives at most 0.9945.
- D: a floor for any formula of a tower (the square of the spectral norm of the matrix joining 0-inputs to
  1-inputs at distance 1, which multiplies up a tower): of the 34 stored towers of a repeating gate, 32 have
  their floor at or above 3.2706; 2 (the gate (a|d)&((a&e)|(b&c)) and its dual) have 3.2530 under a ceiling
  of 3.8860.
- `merges.py`: one pair and two pairs of leaves made equal in the 12 best read-once formulas, 5 to 11
  leaves: read-once stays ahead at every size (1.9258 against 1.9492 at 10, 1.9766 against 2.0381 at 11); it
  finds repeating formulas the 5-variable table missed (1.6875 at 7 leaves, 1.75 at 8, 1.8438 at 9).
- `amplitude.py` (mpmath, 40 digits): the amplitude's swing, and 3.1448 at p = 0.1984 reproduced without
  the opening's own script.
- Five web searches, summaries only, no source opened: Valiant's n^5.3 and the n^2 lower bound for majority;
  Laplante, Lee and Szegedy; Derrida, Itzykson and Luck; Garban, Pete and Schramm; a 2018 report said to
  state the link between the monotone shrinkage exponent and the formula size of majority.

**Written down:** 28 answers in `colleagues/round-1.json`; 9 reviews by a colleague, each with one open
objection, in `reviews.json` (two each for S7, S6, S9, S3, one for S2). No suggestion was added to
`ideas.json` (its shape waits for the owner). No statement was reworded: `suite status` shows the five as
"an open objection" until they are.

**Check decision carried out:** `measurement` (the two tables above). For the mended bound: `unit`, the new
test seen to fail before the fix (12,873 allowed against 14,268 read). Step tier passed.

**Not tested / not done:** the answers and objections were written by a one-off script through the suite's
shapes; no command of the suite writes a response or a review yet. Five points have no first check (three
sources not looked up, the atlas test of fable/try/2, the percolation figures). No source was opened, so
every citation is a model's memory or a search summary. The first checks are grids and floating point, not
proofs: the entropy inequality is not checked near the corners finer than a 199-point grid; the floor is
the unweighted bound, on the 40 stored towers only, not on all 208 gates; the merge search stops at 11
leaves and two merges. The identity fable/weak/1 gives for a merge's effect was not checked by itself. That
the bound multiplies under composition is from memory (two models' and Claude's). The 2.5 characters a
token is measured on the 20 answered questions in the log; a denser one would again be called not clean.

### 2026-12-29, 22:27 — the plan tier and its report; the owner's standard for handing in (D19)

**The plan tier** (`python3 tools/verify.py --tier plan`) passed on the clean tree of `190ee1b`, stamped
2026-12-29, 22:23:40: privacy 13.3 s; format, lint and both type checks 1.1 s; 692 fast tests 20.9 s; the
slow suite 78.4 s (two real Lean compiles, each through `mlock heavy`: `Maj3Level.lean` passes with its axiom
audit, the broken copy is refused); 5 command-line tests on the real program 10.9 s; `suite validate` on the
5 claim sets; all 13 declared checks hold (10 of the tasks, 3 of the lab); both unposted texts trace every
number to its source.

**The report** is `docs/testing/reports/research-suite-1.md`: what changed, each step's check decision and
how it was carried out, what ran, what was not tested, and what is deferred. Questions to models took about
453,000 tokens over the whole plan (estimate 350,000, ceiling 650,000); step 11 alone about 351,000 against
its own ceiling of 150,000.

**Not done with the report, and said so in it.** The five places where an idea is typed "checked" and its
evidence comes to "partly checked" were to be settled now. Round 1 has since put open objections on S2 and
S3, which two of the five are about, so they wait for the restating; the waiting list says so. Claim W-3's
wording (one count where there are two) is unchanged.

**The owner's answer on handing in (22:20), recorded as D19.** Nothing is to be handed in with an error or a
made-up fact, and how that is ensured is to be designed together in a document in which Claude explains what
it recommends. The document is `docs/design/hand-in-and-review.md`, a working paper: twelve kinds of error
with what catches each and whether we have it; what plan 1 measured; a strategy in eight rules (a hand-in is
built from claims and says of each how we know it; machines first; three views, colleagues, critics and a
reader of the final text; an objection is tested before it changes anything and one that stands narrows the
claim; nothing about the literature from memory; a review goes out of date as a check does; the last yes is
the owner's on the exact text; after posting, watch and correct in the open); how much review by what a
sentence asserts, with rough costs; the conditions for "ready"; who does what, with rules and a screen as the
coordinator for now; experiments worth trying; what it cannot promise; nine questions for the owner; what
would have to be built. Nothing in it is decided or built.

**Check decision:** the plan's own verification, carried out as above. The documents written after the tier
ran are records only; the commit tier ran on them in the commit hook.

**Not tested:** see the report's own list. The working paper's costs are estimates from one experiment and one
round, and none of its rules has been tried on a real text.
