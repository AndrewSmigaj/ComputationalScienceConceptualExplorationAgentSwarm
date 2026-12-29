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

Steps 0 to 8 done. Step 9 (the planted-error set) is next and needs no model. Step 10 sends its first three
questions and then stops for the owner's yes to the rest.

## In flight

Nothing is running. The yes for step 3 (`plan-1-step-3`) is used up: one question to each of the three models.

Where the checks stand (step 5): `python3 tools/devenv.py run suite checks` lists all ten real checks as passing
and fresh. After a change to a script, a Lean file or a declaration: `suite check <claim set> --stale`.

Where the numbers stand (step 6): `python3 tools/devenv.py run suite numbers` traces both unposted texts to
their declared sources (`tasks/<opening>/findings/<name>.sources.json`); both hold. After a change to a text,
a table or a script it says what no longer has its source.

Where trust stands (steps 7 and 8): `python3 tools/devenv.py run suite status` gives every claim's four answers
beside its typed label, and `suite show <claim set> <claim>` one claim in full. No claim has been attacked:
`reviews.json` is in no folder until the first critic experiment. Five differences wait for a person: R-6 (against S1 and S3), R-12 (S2), R-2 (S4)
and R-1 (S8) are typed "checked" where the evidence recorded for the claim comes to "partly checked". Either
the evidence entries understate what the scripts cover (they are Claude's reading of the logs), or the typed
word overstates; not changed.

Where asking stands (step 8): `suite ask attack <claim set> <claim> --model <model> --dry-run` prints all that
a critic would be sent and its estimate, and sends nothing; a dry run needs no yes. The one recipe so far is
`attack`, in its first wording (`src/suite/critics/attack.py`); it can be asked only of a claim whose proof is
written as numbered steps (W-1 and W-3 today). Its worst-case estimate on W-3 for Opus 5.6 is about 10,400
tokens. No yes in `config/yes.toml` covers a critic, so nothing can be sent before step 10 adds one.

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
