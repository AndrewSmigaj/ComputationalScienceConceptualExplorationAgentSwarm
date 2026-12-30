# The research suite, part 1: plan verification, 2026-12-29 22:23

**Result:** pass. **Commit verified:** `190ee1b` (a clean tree; this report and the records written with it came
after and are documents only). **Run log:** `docs/research-suite-1.md`. **Plan:** `docs/plans/research-suite-1.md`.

## What changed

The folder became a repository with the development template, and the suite's first part exists
(`src/suite/`, in layers that a test holds apart). It has one door through which every question to another
model goes and is written down (`runs/`); records for claims, evidence and declared checks; two kinds of
check (a Lean compile with its axiom audit, a script with the values it must produce) whose results go out of
date when a file they read changes; a trace from every number of a text to its declared source; a trust status
worked out from the records in four parts; a command line (`suite status`, `show`, `check`, `ask`, `numbers`,
`experiment`, `round`); a critic lab with five planted items and its first experiment; and the first colleague
round on opening `475edf736ec8`. No screen was built: that is the next plan.

## The check decisions, and how each was carried out

| Step | Decision | Carried out | Result |
|---|---|---|---|
| 0 Records | none: records only | D15 written, the wider draft brought into line | done |
| 1 Git, template | measurement; hooks by the protocol's selftest | `git status` 0.04 s, pytest start 0.68 s, under `mlock quiet`; selftest 88 of 88 | pass |
| 2 Runner, layers | unit (shown to fail once: yes) | `tests/meta/`; a forbidden import and a file out of place planted and removed | pass |
| 3 The door, clean start | unit (yes); measurement | `tests/models/`, `tests/services/`; three questions, 8,244 tokens | clean starts by the run's record on all three; a fixed answer shape works with tools off |
| 4 Records | unit (yes) | `tests/domain/`, `tests/store/`; the three real folders load byte for byte | pass |
| 5 Checks | unit (yes); e2e, slow | `tests/checks/`; `tests/slow/test_lean_checks.py` | the real Lean file passes with its audit, the broken copy is refused |
| 6 Number trace | unit (yes) | `tests/domain/`, `tests/checks/`; both unposted texts | both trace in full |
| 7 Trust status | unit (yes) | tables of cases in `tests/domain/` | pass |
| 8 Command line | e2e on a made-up opening | `tests/cli/`, `tests/e2e/test_command_line.py` | pass |
| 9 Planted set | unit (yes) | `tests/critics/test_planted.py`, `tests/domain/test_keys.py` | pass |
| 10 Critic experiment | measurement | 16 questions, 93,335 tokens; `suite experiment first-look` | 6 of 6 planted mistakes caught, no false alarm on 4 sound questions, 4 forecasts agree with ours; 2 questions declined by Opus 5.6 and Sonnet 5.6 |
| 11 Colleague round | measurement; unit for one fault (failed before its fix) | 3 questions sent, 2 answered, about 351,000 tokens; `suite round tasks/475edf736ec8 round-1` | 28 points: 26 new to our records, 25 taken, 22 survive a first check, 1 fails, 5 not checked |

No step had a critic gate. What the plan was least sure of came out so: a second Claude can be started clean
(by the run's own record); another model catches planted mistakes of reasoning; and a colleague adds what
Claude did not have, to the point that five of ten statements (S2, S3, S6, S7, S9) now carry an open objection
that Claude's own first checks bore out. Questions to models took about 453,000 tokens in all, against the
plan's estimate of 350,000 and ceiling of 650,000. Step 11 took more than twice its own ceiling of 150,000: a
first try lost about 145,000 with no answer, and colleagues now think as long as Claude does (D18).

## What ran

`python3 tools/verify.py --tier plan`, stamped 2026-12-29 22:23:40.

| Suite or check | Files / cases | Time | Result |
|---|---|---|---|
| Privacy of every tracked file | all tracked files | 13.3 s | pass |
| Format, lint, types, types of the tools | `src`, `tests`, `tools` | 1.1 s | pass |
| Fast tests | 692 | 20.9 s | pass |
| Slow tests (two real Lean compiles) | 2 | 78.4 s | pass |
| Command-line tests (the real program) | 5 | 10.9 s | pass |
| Records (`suite validate`) | 5 claim sets: 3 task folders, 2 of the lab | 0.7 s | pass |
| Research checks (`suite checks`) | 13 declared checks: 10 of the tasks, 3 of the lab | 0.9 s | all hold |
| Numbers (`suite numbers`) | 2 texts | 1.1 s | pass |

## Not tested, and why

- **No source was opened.** Every citation in the round is a model's memory or a search summary; reading a
  page needs a helper agent, and the owner's yes each time.
- **First checks are not proofs.** They are grids and floating point; five points have none. The floor used
  for towers is the unweighted bound on the 40 stored towers, not all 208 gates; the merge search stops at 11
  leaves and two merges. The check scripts of round 1 are not declared checks of any claim.
- **Numbers no check holds:** S6's 208, 20,732 and 3.5410; S7's size-by-size comparison; S8's influence
  comparison and "majority of 5 needs 14 leaves"; the note's gate counts 9, 5, 5 (their table takes a compiled
  program and about 8 minutes).
- **Whether a model catches a mistake of Claude's that Claude does not know of** was not measured by the
  planted set, which Claude wrote and which proved easy. Round 1 is the only evidence, on one opening.
- **Outcomes that never occurred** have only made-up cases behind them: a forecast that differs from ours, a
  false alarm, a real slip in a sound item, a subscription limit met, a run cut off at the model's own maximum.
- **No answer from Opus 5.6 or Sonnet 5.6** to a critic's or colleague's question; neither is asked (D17).
- **The token bound of a clean start** (2.5 characters a token) is measured on the 20 answered questions only.
- **No command writes a review, a reading or a colleague's point with its answer:** one-off scripts did, through
  the suite's own shapes. That a review's run exists in `runs/` is not checked.
- **Nothing on the hub:** no post, no task; the hub's side of handing in is untried.

## Deferred, flaky or set aside

- No flaky test was seen.
- **The five places where an idea is typed "checked" and its evidence comes to "partly checked"** (R-6 against
  S1 and S3, R-12 against S2, R-2 against S4, R-1 against S8) were to be settled with this report and were
  not: round 1 has since put open objections on S2 and S3, so they are settled with the restating below.
- **What round 1 leaves on the opening** (no plan covers it): restating S2, S3, S6, S7 and the draft finding;
  rewording R-3, R-10, R-11; four computations taken from the colleagues. Listed in the run log.
- **Claim W-3 of `tasks/184b0b566a05`** speaks of one count where there are two, one apart. The claim stands
  for the edge counts it keeps; its wording should say so. Not changed.
- **Faults found and mended on the way:** the first colleague question (a cap on writing that Claude had set,
  a run restarted four times, a record saying 0 tokens), and the door calling two good starts "not clean"
  because it counted 3 characters a token. Each has its test.
- **Waiting for the owner:** when a text is ready to hand in and how much review it gets (D19; the working
  paper is `docs/design/hand-in-and-review.md`); the screens; the rest of the waiting list in `docs/DECISIONS.md`.
