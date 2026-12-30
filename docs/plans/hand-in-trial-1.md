# Plan: the first hand-in trial — one text walked through the whole path, nothing posted

Status: **approved by the owner on 2026-12-29, 23:22**, with its questions to other models (the table of
go-aheads in `docs/DECISIONS.md`). Its run log is `docs/hand-in-trial-1.md`.

## Context

The owner's standard (D19): nothing is handed in with an error or a made-up fact. Their nine answers (D21) fix
the rule's main points, and answer 8 is this trial: the path of `docs/design/hand-in-and-review.md` is walked by
hand on one text, with nothing posted, before any of it is built into the suite.

The text is the draft finding for hub question `b8327bb1efd7`
(`tasks/475edf736ec8/draft-hub-finding.txt`, 395 words, never approved). It is a good test piece because it
already fails the rule in four known ways:

- Its part 3 prints 3.1448 and 1.6 bare. Both colleagues showed they are properties of our measuring window
  and its constant (open objections on S3).
- Its part 4 states a result "from memory" (D21, answer 3: a source is opened or the sentence is left out) and
  cites two papers of which no passage is kept.
- Its part 4 rests on another account's finding on the hub. That is a stranger's text: data, and a condition
  to be stated, not a fact of ours.
- Several of its sentences ("by hand") belong to no claim in our records, so nothing has ever been reviewed
  for them.

The trial answers three things the working paper could only guess: whether a cheap critic that sees one claim
can catch the kind of mistake we really make (saying too much), what the reader's look adds, and what the whole
path costs.

## Steps

Each step ends with its check, the step tier, a commit (files added by name), a push, and the run log ticked.

| # | Step | Check decision |
|---|---|---|
| 1 | **Repair the claims.** Restate S2, S3, S6, S7 and S9 so that each objection that stands is met by saying less. Reword the ideas R-3, R-10, R-11. Settle the five places where an idea is typed "checked" and its evidence says "partly". The round-1 scripts a restated claim rests on become declared checks with their values in output files. Each objection gets its answer in `reviews.json`. | `measurement`: `suite validate`, every declared check holds and is fresh, `suite status` beside each restated claim. |
| 2 | **Rebuild the text from the claims.** Every sentence that asserts something names its claim and carries one of the six words. Sentences that belong to no claim get a claim (with its proof in numbered steps where it is argued) or are cut. The from-memory sentence goes. A cited sentence stays only if the passage was kept when the source was opened; this plan opens no source. What rests on the stranger's finding is stated as a condition. A second route by script for each headline number. | `measurement`: `suite numbers` passes on the new text; a table of sentence, claim and word with no sentence left out. |
| 3 | **Two new looks for critics.** `scope`: the critic is shown one claim's statement and what each piece of its evidence covers (for Lean evidence, the theorem as written), and is asked which part of the statement says more than that, and how it would have to read. `reader`: the critic is shown only a text and lists what a reader would take it to claim. Each is a recipe like the two that exist; the reader's look takes a text of a claim set in place of a claim. Dry runs of every question of steps 4 and 5 give the trial's cost before anything is sent. | `unit` (what each look may show and nothing else, shown to fail once; the reply shapes; no answer key within reach); `e2e` (dry runs on the made-up opening). |
| 4 | **Is `scope` any good? Asked on our own real mistakes.** The four statements as they stood before repair (S2, S3, S6, S7) join the lab's planted set, each with the round-1 check that bore its objection out; their repaired versions are the sound counterparts. Each is asked of both models, which are never told which is which. | `measurement`: of four real cases of saying too much, how many each model catches; false alarms on the repaired versions. |
| 5 | **The looks this text needs.** `scope` on every claim the text uses, in its present wording; `attack` on each claim it argues by hand; `reader` on the text. Two models each. | `measurement`: objections by look and model. |
| 6 | **Read, test, repair.** Every objection is tested by a check or a worked argument before anything changes. One that stands narrows the claim or cuts the sentence. What changed is looked at once more; a claim that would need a third repair is cut. | `measurement`: how many objections stood, what each changed, what the second pass found. |
| 7 | **The last stages, by hand.** The privacy check on the exact text. The hub read once (reading posts nothing): is the question still open, has someone posted the same, and what form does the hub ask of a finding. Then the owner's page: the text; each sentence with its word and its claim; who looked at what and what they found; what is not checked; the tokens it took. **Nothing is posted.** | `capture (for the owner)`: the page is theirs to judge (D21, answer 7). |
| 8 | **Report**, and a draft of the process page `docs/process/handing-in.md` for the owner: what each stage found and cost, what the path lacked, what should change in the rule. | `none` (documents); the plan tier. |

## The questions to other models, which approving this plan allows

- **Who:** Fable 5.2 and Opus 5.5 (D17; two Claude models, D21 answer 4), as critics: single questions with
  no tools, one at a time through the door, each started clean. No colleague round: the opening has had one.
- **Changed on 2026-12-30 by the owner's word (D22):** the plan as approved said at most 20 questions to
  each model, a stop at 450,000 tokens, the thinking setting `high` and caps of 16,000 and 32,000 tokens on
  what a critic writes. All of that was Claude's own and is taken out. The three points below are as they
  stand now.
- **Changed on 2026-12-30 by the owner's word (D23):** from step 6 on, the checking questions go to Opus 5.5
  alone; Fable 5.2 is kept for conceptual exploration. So the second pass is asked of one model, not two.
- **How many:** as many as the trial's list comes to: 30 on the first pass (15 to each model), then the
  second pass on what changed (Opus 5.5).
- **Tokens:** no ceiling. What each question took is reported, and the two models are set beside each other:
  what each caught and what each took.
- **Settings:** every critic is asked at the thinking setting `high`, one below Claude's own (the owner's
  choice), with no cap of Claude's on what it writes. A run cut off at the maker's own most is stopped and not asked again; a run that hangs
  is stopped after an hour; if the subscription's usage limit is met the work stops and is reported.
- A question that is declined or fails is not asked again, and none is reworded to get past a safeguard.
- No agents. So no source is opened in this trial, and the report says what the text lost by that.

## Where the new files go

```
docs/plans/hand-in-trial-1.md, docs/hand-in-trial-1.md    this plan; its run log
src/suite/critics/scope.py, reader.py                     the two looks; a line each in table.py; views in views.py
tests/critics/test_scope.py, test_reader.py               what each may show; its reply
config/yes.toml                                           the yes this plan's approval gives
critic-lab/planted/claims.json, critic-lab/keys/          the four statements as they stood, and their key
critic-lab/experiments/hand-in-trial-1.json               which runs made up the trial
tasks/475edf736ec8/claims.json, checks.json, reviews.json, ideas.json     the repair
tasks/475edf736ec8/colleagues/round-1-checks/             outputs for the checks now declared
tasks/475edf736ec8/hand-in/trial-1/text.txt               the rebuilt text (the old draft stays as it is)
tasks/475edf736ec8/hand-in/trial-1/trace.md, page.md      sentence, claim and word; the owner's page
tasks/475edf736ec8/findings/                              the number sources of the rebuilt text
runs/                                                     every question and its answer
docs/testing/reports/hand-in-trial-1.md                   the report
docs/process/handing-in.md                                the process page, a draft for the owner
```

## Certainty table

| What | How sure | It rests on | What would raise it |
|---|---|---|---|
| The repaired claims meet the objections | 85% | Each objection is already borne out by a first check, and the repair is to say less | Step 5's looks at the restated claims |
| A critic that sees one claim catches our saying too much, once shown what the evidence covers | 50% | Critics caught 6 of 6 planted wrong steps; saying too much was found only by reviewers who saw the whole log | Step 4, on four real cases |
| The reader's look finds something the others miss | 50% | Untried | Step 5 |
| The two looks fit the suite as the first two did | 80% | A recipe is one module and one line; no recipe has yet taken a text in place of a claim | Step 3 and its tests |
| The rebuilt text still says something worth posting | 70% | It loses its from-memory sentence and perhaps its citations; its numbers stay, relabelled | Step 2 |
| What the trial takes in tokens | about 200,000 to 400,000 for the thirty | The ceiling of 450,000 is gone (D22). At `high` a critic's question took 3,000 to 13,400 with a cap of 16,000 that is now gone; the two new looks are not measured | The first questions of step 4 |
| The owner's page is clear to the owner | 50% | Never made; the owner was unsure what it is | The owner reads it (step 7) |
| The design stays maintainable and extensible | 85% | The same layers and tests; the gate itself is built only after the trial has shown what it needs | The plan tier |

## Verification

- The step tier after every step; `python3 tools/verify.py --tier plan` at the end (the fast suite, the two
  real Lean compiles, the command-line tests, records, checks, numbers).
- `suite validate`, `suite checks` and `suite numbers` on the repaired opening and the rebuilt text.
- `suite experiment hand-in-trial-1`: the scoreboard of the looks.
- The report `docs/testing/reports/hand-in-trial-1.md`, with what was not tested.

## Decisions this plan touches

- **D19, D21:** carried out as a trial. Answer 7 (the owner's page) is shown to the owner for the first time.
- **D14:** two new looks for critics, as experiments. **D15:** both are critics' looks; a critic still sees
  only a claim's own fields, or only the text.
- **D22 (2026-12-30):** no limit of Claude's making; it replaces what this plan said of counts, ceilings
  and critics' settings.
- **D23 (2026-12-30):** the second pass is asked of Opus 5.5 alone; this changes "two models each" for
  what is left of the trial.
- **D17:** Fable 5.2 and Opus 5.5 only. **D18:** this plan first said that critics keep a setting of their
  own; D22 ends that.
- **D13:** nothing posted, no task taken; the hub is only read. **D11:** the approved process page is not
  changed; a new one is proposed.
- **D12, D20:** not touched. No screen, and nothing of the gate is built into the suite here.

## Not in this plan

Posting; taking a task; agents of any kind, so no source is opened; a colleague round; the screens; the gate,
the claim trace and out-of-date reviews built into the suite (the trial says what they must do).
