# Plan: the research suite, part 1 — groundwork, checks, the first critic experiment, the first colleague round

Status: **approved by the owner, 2026-12-29, 12:01.** The run log is `docs/research-suite-1.md`.

The whole suite's shape is in `docs/plans/research-suite.md`. This is the part being built now.

## Context

The owner decided (D13) that the work is, for now, not taking part on the hub but building their own suite: a
harness, a backend and a frontend that check Claude's logic and ideas with several models and with Lean, Python
and other means; maintainable, organised, extensible, above all effective; no hurry. They then said (D14) that the
critics may be designed afresh and that experiments are welcome.

Two proof-of-concept runs showed what is missing: every check was run by Claude alone; the trust label on a
statement is typed by hand and tied to nothing that can be run again; two slips were caught only by luck; nobody
else looked.

This part builds what needs no screen: the one door to other models, the records, the checks, the worked-out
trust status, the critic lab's first experiment and a first colleague round. The screens are the next plan, with
sketches shown before anything is built.

**Picked by the owner on 2026-12-29:** the critic experiment is built before the screens; the three-question
independence test is part of this plan; there are two kinds of help from other models, critics and colleagues.

## Two kinds of help from other models (the owner's idea)

- A **critic** sees only what its recipe gives it: a claim and its proof, or just the question. Its worth is that
  it has not seen Claude's reasoning. Only critics' results count toward a claim's trust status.
- A **colleague** sees more: the opening's log, the ideas so far, what failed, the technique library's index. Its
  worth is a different view (another model, and for Opus 5.6 and Sonnet 5.6 four more months of knowledge), not
  independence. What it suggests goes into the ideas record under its name. Anything it claims goes through the
  same checks and critics as Claude's claims. A colleague's agreement never raises a trust status.
- Neither sees the owner's instruction file, Claude's notes, or anything private. In this part both are single
  questions with no tools, asked one at a time.

## Architecture (reviewed 2026-12-29 against the real files and the documentation)

**Layers. A layer may use only the layers below it; a test fails the build if one reaches upward.**

```
faces        cli.py now (every command also answers in JSON); later the web address and the tool server
services     validate · run checks · work out status · ask a model · run a recipe · score
domain       the record shapes, the trust rules, staleness, number matching, scoring: pure, no disk, no tools
ports        three small interfaces: Store, CheckRunner, ModelRunner
adapters     files on disk · og lean · scripts · Claude Code for one question · stand-ins for tests
```

Why this shape: the rules that must never be silently wrong (trust, staleness, scoring) sit in the pure middle
and are tested by tables of cases with no tool running. Everything that touches the outside (disk, `og`, another
model) is behind one of three interfaces and has a stand-in, so the whole suite is tested without Lean or a model.
A new face reuses the services unchanged.

**The records.**
- A *claim set* is a folder with `claims.json`, `checks.json` and `checks/results.jsonl`. An opening is a claim
  set plus its ideas and log; the lab's planted items are a claim set too. So one loader serves both, and every
  file in a folder is optional: the three real task folders hold three different subsets and load with no special
  case.
- A *claim* has a statement, a proof as numbered steps (so that a critic can point at step 4), and evidence.
- *Evidence* has a kind (Lean, script, by hand, literature, hub) and says what it covers: the whole statement, a
  part of it, or instances only. The logs already speak this way ("by hand; checked on small cases").
- A *check* is declared once in `checks.json` and can support several claims (`mk.py` supports S1, S2 and S3).
  Its result is pass, fail, or could not run, appended with the fingerprints of every file it read. For a script
  check that is every Python file of its folder unless narrowed, so a forgotten dependency cannot hide a change.
- *Trust status* is worked out, and it is four separate things, not one ladder: how the claim is supported
  (idea only, by hand, script, Lean; for the whole statement or a part); whether that is fresh (fresh, stale,
  could not run); how it has been attacked (untested, attacked with nothing open, an open objection, refuted);
  and whether it is known (not looked, not found in the sources opened, known with the source opened, known from
  a summary only). The label typed by hand in `ideas.json` is kept and shown beside the worked-out one; a
  difference is itself a finding.
- Every file carries its shape's version. `ideas.json` has none and is read as version 0, unchanged.

**The one door to models.** Every question, critic or colleague, goes through it and is written to one log
(`runs/`): the full text sent, the model, why that model, the role, the estimated and the real tokens. Before
sending it refuses a question that contains any of the owner's private strings, cites the yes that covers it, and
keeps to that yes's token limit. `--dry-run` writes the question and its estimate and sends nothing, so what a
model would be shown can always be read first. A critic's view is built only from a claim's own fields, so a log
or a note cannot get into it by mistake; the planted set's answer key lives where no view builder reads.

**How a second Claude is started clean under the subscription** (from the documentation, to be confirmed in
step 3): the documented switch that stops every instruction file and all notes from loading
(`CLAUDE_CODE_DISABLE_CLAUDE_MDS=1`, with `CLAUDE_CODE_DISABLE_AUTO_MEMORY=1`); the mode made for evaluation
harnesses (`--restricted`: no user or project settings, so no hooks); `--system-prompt` (replaces the whole
standing text); `--tools ""` with `--strict-mcp-config` and `--disallowedTools "mcp__*"` (no tools at all);
`--disable-slash-commands`; `--no-session-persistence`; an empty folder; a cleaned environment; the full model
name, with the model the run reports read back. If these do not compose: a clean settings folder with a
long-lived subscription token, which the owner would create; separate billing is the last resort.

**Where things live.** The records stay in this folder on the Windows drive. The Python environment, caches, the
lock that keeps two writers apart and the private-strings list live on the Linux side
(`~/.local/state/suite/pnp/`): per file the Windows drive is about 17 times slower, and file locks are not
reliable across the two systems.

**How it grows.** One explicit table each for check kinds, models and recipes; adding one is a new module and one
line. Model names are in `config/models.toml` only.

## What the review changed

1. **Independence** went from 60% to 85%: the documentation names switches for each thing a second Claude would
   otherwise load, the owner's instruction file and Claude's notes included.
2. **The number trace was redesigned.** Tried on the real draft finding, searching all 2,315 checked numbers
   "found" three of twelve decimals by coincidence (0.25 and 3.27 matched unrelated values) and rightly missed
   four that were worked out by hand (3.9694, 3.969, 2.7095, 3.419). So each number in a finding now *declares*
   its source, a value in an output file or a short formula the suite evaluates, and the check verifies the
   declarations and that no decimal is left without one.
3. **Trust is four separate things**, because the real logs already mix "by hand" with "checked on small cases".
4. **What tool-less critics can catch.** A slip in a number is caught by checks, not by a critic with no tools.
   So the planted errors are of the kinds reasoning can catch (a missing hypothesis, an unjustified step, an
   algebra slip a model can redo), and the blind forecasts are asked on our two claims that rest on hand
   reasoning alone (S3, S5), where three independent derivations are real support.
5. **Costs came down.** The log, the ideas and the technique index together are about 9,000 tokens, so a
   colleague question is about 20,000 tokens, not 50,000.
6. **`og` answers in a machine-readable form** (`--json`, read today for a passing file), so the Lean check reads
   that, not printed text.

## Steps

Each step ends with its check, a commit (files added by name; no remote, nothing pushed) and the run log ticked.

| # | Step | Check decision |
|---|---|---|
| 0 | **Records first.** Write into `docs/DECISIONS.md` the owner's picks and the critics-and-colleagues idea (a new numbered entry). Bring `docs/plans/research-suite.md` into line with this order. | `none` (records only). |
| 1 | **Git and the development template.** `git init` in this folder (line endings and file modes set for a Windows drive); ignore list; copy `~/.claude/skills/dev-protocol/template/`. The existing `docs/DECISIONS.md`, `.claude/decisions.json` and `.claude/skills/` are kept, never overwritten. `sweep.py start`. The environment on the Linux side through `uv` (Python 3.12 is already installed). | `measurement` (git status, a test run, through `mlock quiet`); hooks by the protocol's `hooks/selftest.py`. The hooks begin working the next time Claude Code starts; this conversation can be resumed. |
| 2 | **Runner, tiers and the layer rule.** `tools/verify.py --tier commit\|step\|plan` (format, types, tests), stamping as the protocol expects; `docs/testing.md`; the layout test; the test that no layer reaches upward. | `unit` (both tests shown to fail once). |
| 3 | **The one door, and the independence test.** Early because it was the least certain. The door as described above, with a stand-in model. Then one short question each to `claude-fable-5-2`, `claude-opus-5-6` and `claude-sonnet-5-6` (each is the thing under test), started clean. About 15,000 tokens, at most about 100,000. | `unit` (the exact start-up line and environment; the private-strings refusal and the missing-yes refusal, each shown to fail once; reading recorded answers). `measurement`: the tokens the run says it read (a clean start reads a few hundred); what it reports it had loaded; the model repeats every instruction it was given; whether a fixed answer shape works with tools off. If a critic cannot be kept clean: stop and report. |
| 4 | **Records.** The shapes above. Statements S1–S10 and W-1–W-4 copied from the two logs into `claims.json`, each pointing at its log section; proofs split into numbered steps only for the claims the lab uses. `suite validate`. | `unit` (read and write back unchanged; a broken file refused, shown to fail once; all three real task folders load). |
| 5 | **Checks.** `lean compile`: a copy of the file plus the axiom audit for the theorems the claim names, through `og lean --json` and `mlock heavy`. `script`: a named script, a time limit, the values it must produce, each addressed in its output file (exact, or within a stated band). Results appended; staleness from fingerprints. | `unit` (stand-in runner; staleness; recorded `og` answers, refusals included) and `e2e`, slow (the real `Maj3Level.lean` passes with its audit; the broken copy is refused). |
| 6 | **Number trace, by declared sources.** A finding's numbers each name a value in a checked output or a short formula (evaluated by a small safe reader, never by running text as code). Declared for the two unposted texts. | `unit` (a wrong declaration and an undeclared decimal each refused, shown to fail once). |
| 7 | **Trust status.** The four parts, worked out. | `unit` (a table of cases; stale evidence shows as stale; a colleague's agreement changes nothing). |
| 8 | **Command line.** `suite status`, `suite check <claim> \| --stale`, `suite show <claim>`, `suite ask --dry-run`; every command with `--json`. | `e2e` on a small made-up opening. |
| 9 | **The planted-error set.** Five items from our own claims: two sound, three with a known mistake (a missing hypothesis; the real slip of the second run, written as the unjustified step it was; an algebra slip in the one-level map). Written by Claude by hand. The critic is never told whether an item has a mistake; the answer key names the faulty steps. | `unit` (each planted item has a script that tells it from the sound version; no view can read the key, shown to fail once). |
| 10 | **The first critic experiment.** "Attack" on the five items (the weakest step by its number, restated so that a script can settle it, or a counterexample) and "Blind forecast" on S3 and S5 (question only; the model's own answer), each with Fable 5.2, Opus 5.6 and Sonnet 5.6, attacking at high effort: 21 questions, 200,000 to 400,000 tokens. **The first three are measured, then the work stops for the owner's yes to the rest at the measured cost.** A scoreboard: caught, missed, false alarms, tokens, by recipe and model. An objection on a "sound" item that a check confirms is a real slip found, and is reported as one. | `measurement`. Five items give a first look, not a rate. |
| 11 | **The first colleague round**, on opening `475edf736ec8`. One question each to Opus 5.6 (research judgment needs the strong model) and Sonnet 5.6 (to measure what a cheaper colleague adds), shown the log, the ideas and the technique index, and asked what they would try that is not there, where the reasoning looks weakest, and what known result it resembles. Claude answers each point in the record (taken, or not taken and why); at most one follow-up each. About 50,000 tokens, at most about 150,000. | `measurement`: how many suggestions are new against `ideas.json` and the technique library, and how many survive a first check. |

All questions to other models in this plan: about 350,000 tokens as estimated, at most about 650,000. If a usage
limit of the subscription is met, the door stops and reports; it does not wait or retry in a loop.
The plan ends with the plan tier and a one-page report in `docs/testing/reports/` that says what was not tested.

## What is reused

- `tasks/475edf736ec8/lean/trials/Maj3LevelAudit.lean`: the `#assert_axioms` checker, tried on 2026-12-29 (passes
  on two real theorems, refuses an unproved one). It becomes the axiom audit of `lean compile`.
- `tasks/475edf736ec8/{atlas,profiles,towers,mk}.py` with their JSON outputs (no dates or timings inside, so a
  re-run leaves them byte for byte the same), and the scripts in `tasks/184b0b566a05/` and `tasks/ac06f268fe5f/`:
  they become declared `script` checks; not rewritten.
- `tasks/475edf736ec8/ideas.json`, both `exploration-log.md` files, `draft-hub-finding.txt`, `draft-hub-note.txt`.
- `og lean --json`, `mlock heavy` / `mlock quiet`, `~/.claude/skills/dev-protocol/template/` with its
  `hooks/selftest.py` and `hooks/stamp.py`, `decisions/find.py`, `decisions/sweep.py`.
- Claude Code's own command for one question to a named model, under the owner's subscription sign-in.

## Where the new files go

```
.claude/settings.json, testing.json, rules/     the protocol's template
.githooks/pre-commit, .gitattributes            the commit tier; line endings
config/tools.toml, models.toml                  declared tools; model names in one place
src/suite/domain/                               records, trust, staleness, numbers, scoring (pure)
src/suite/ports.py                              Store, CheckRunner, ModelRunner
src/suite/store/                                files on disk; versions; safe writes
src/suite/checks/                               the table of check kinds; lean, script, number trace
src/suite/models/                               the door; Claude Code for one question; the stand-in; the ledger
src/suite/critics/                              the table of recipes; attack, forecast; planted set; scoreboard
src/suite/colleagues/                           what a colleague is shown; its suggestions into the ideas record
src/suite/services.py, app.py, cli.py           the use cases; the wiring; the command line
tests/{domain,store,checks,models,critics,colleagues}/   the fast suite, mirroring src/suite/
tests/slow/, tests/e2e/, tests/meta/            real Lean compiles; command line; layout and layer rules
tests/fixtures/                                 a small made-up opening; recorded og and model answers
tools/verify.py                                 the runner
docs/testing.md, docs/testing/reports/          the test map; reports
docs/research-suite-1.md                        the run log
tasks/<opening>/claims.json, checks.json, checks/results.jsonl
tasks/<opening>/findings/<name>.sources.json    the declared sources of a finding's numbers
tasks/<opening>/colleagues/                     each round: which runs, the suggestions, Claude's replies
runs/                                           every question to a model: what was sent, the answer, tokens
critic-lab/planted/, critic-lab/keys/           the planted items; their answer keys
critic-lab/experiments/, scoreboard.md          which runs made up an experiment; the generated scoreboard
~/.local/state/suite/pnp/                       not in the project: environment, caches, lock, private strings
```

Implementation (Claude's to choose): Python 3.12 through `uv`; `pydantic` for the shapes; `pytest`, `ruff`,
`pyright`; the standard library for the command line. No web stack in this part.

## Certainty table

| What | Before the review | Now | It rests on | What would raise it |
|---|---|---|---|---|
| The architecture is maintainable and extensible | 80% | 85% | Checked against the real files: three task folders with different contents, two log styles, checks shared between claims, all fit without a special case; the layer rule is itself tested | Step 4 on the real folders; adding the second check kind and the second recipe without touching the middle |
| A question reaches Opus 5.6 and Sonnet 5.6 under the subscription | 85% | 90% | Documented; this computer is signed in; both full model names are inside this version of Claude Code (looked for in the program itself); the model the run reports is read back | Step 3 |
| A critic can be kept from seeing anything of ours | 60% | 85% | Documented switches for instruction files, notes, settings, tools and servers, each present in this version (looked for in the program and its help); untried together | Step 3, by the token count |
| A fixed answer shape works with all tools off | — | 60% | Not documented either way; the door also accepts plain JSON text and checks it | Step 3 |
| Other Claude models catch an error of Claude's in reasoning | 50% | 50% | One maker, shared blind spots; nothing can be learned without asking | Step 10: a first look |
| A colleague of another model adds something Claude did not have | 65% | 65% | Different training; four more months of knowledge | Step 11 |
| The lab tells us which ways of checking work | 70% | 70% | Planted errors measure it directly; five items are few | Every real slip added to the set |
| Lean compile and axiom audit inside the suite | 90% | 90% | Pass and refusal both seen today; `og`'s machine-readable answer read for a passing file (ok, file, judge image, warnings); its form for a refused file is recorded in step 5 | Step 5's slow test |
| The number trace is useful and not noisy | 65% | 80% | The naive design failed a real trial and was replaced by declared sources | Step 6 on the two real texts |
| Working from the Windows drive is fast enough | 70% | 85% | Measured roughly: 17 times slower per file, which matters for thousands of files, so the environment and caches moved to the Linux side | Step 1's quiet measurement |
| The protocol's hooks fit a Python runner | — | 85% | The stop hook reads only the code paths and the stamp; `stamp.py pass --tier …` is made to be called by a project's runner | Step 1's `selftest.py`, step 2 |

## Verification

- `python3 tools/verify.py --tier plan`: the whole fast suite, the layer and layout rules; the slow suite (two
  real Lean compiles through `mlock heavy`: `Maj3Level.lean` passes with its axiom audit, the broken copy is
  refused).
- `suite validate` on the three real task folders; `suite status` shows each claim's status worked out beside the
  typed label, and a touched file shows as stale until `suite check --stale` is run.
- The number trace passes on both unposted texts with every decimal declared.
- Step 3's report of what each model read; step 10's scoreboard; step 11's record with Claude's replies.
- Report in `docs/testing/reports/research-suite-1.md`, with what was not tested.

## Decisions this plan touches

- **D13**, **D14**: carried out. A new entry (step 0) for critics and colleagues.
- **D12**: ideas and Lean inside the software (steps 4, 5); its screens are the next plan; the shape of
  `ideas.json` stays a draft and is read unchanged.
- **D2** (what the viewer shows first): **changed (approved, 2026-12-29, 12:01)**:
  no screen in this part; our own openings, claims and checks come first in the next plan, the hub's tree and
  list later.
- **D6**, **D9**, **D10**, **D11**: used, not changed. **D1**, **D3**–**D5**, **D7**, **D8**: not changed.

## Not in this plan

Screens (next plan, sketches first); colleagues or critics with tools; brainstorming rounds among several models;
the tool server; a solver; the hub's views. Changes to the approved process page and skill (D11), and a short
skill for using the suite, are proposed after the first experiment, not made here. No task taken, nothing posted,
no remote for the repository. No question to another model beyond step 3, the first three of step 10 and step 11
without a further yes.
