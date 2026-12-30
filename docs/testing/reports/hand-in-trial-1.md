# The first hand-in trial: plan verification, 2026-12-30 12:06

**Result:** pass. **Commit verified:** `2568620` (a clean tree; this report and the run log's last entry
came after and are documents only). **Run log:** `docs/hand-in-trial-1.md`. **Plan:**
`docs/plans/hand-in-trial-1.md`.

## What changed

The whole path from claims to a text the owner could say yes to was walked once, by hand, on the draft
finding for opening `475edf736ec8`. **Nothing was posted and no task was taken.**

- **The claims** of the opening: five restated after the colleague round, one taken apart so that each claim
  has one kind of support, two new (S11, S12), and proofs in numbered steps for the four argued by hand. 12
  claims and 14 declared checks (7 before), all holding.
- **The text**, rebuilt from the claims: `tasks/475edf736ec8/hand-in/trial-1/text.txt`, 1,994 characters,
  every asserting sentence with its claim and one of the six words; `trace.md` beside it (each sentence, each
  point a reviewer raised and what became of it); `page.md`, the page the owner reads before a text goes.
- **The suite:** two new looks for critics, `scope` (a statement held against what its evidence covers) and
  `reader` (a text read by a stranger); a fourth kind of mistake in the lab's key (says more than its
  evidence) with nine statements of ours as lab items; the door's clean-start bound counted by what a text is
  made of. The limits on questions that Claude had set were taken out (D22).
- **Documents:** the draft process page `docs/process/handing-in.md` (waiting for a decision); D22 and D23.

## The check decisions, and how each was carried out

| Step | Decision | Carried out | Result |
|---|---|---|---|
| 1 Repair the claims | measurement | `suite validate`, `suite checks`, `suite status` | All hold; the five typed-against-worked-out differences settled; one gap of our own found and closed by a new computation (`one-repeat`) |
| 2 Rebuild the text | measurement | `suite numbers`; a table of 16 sentences | Every decimal sourced; no sentence without a claim |
| 3 Two new looks | unit (shown to fail once: yes, four tests); e2e (dry runs) | `tests/critics/`; dry runs of every question | pass |
| 4 Is `scope` any good | measurement | 18 questions, two models | Each model caught 4 of 4 real overstatements of ours; no false alarm on five restated statements; one real excess found in one of them, by Opus 5.5 |
| 5 The looks the text needs | measurement | 12 questions, two models | No objection to three hand proofs; the readers listed 15 and 16 places read two ways |
| 6 Read, test, repair | measurement | 16 points tested by a check or a worked argument; 5 more questions, Opus 5.5 alone | 11 points changed something, 5 did not; two new checks, one new claim; the second pass found no objection and two places to make exact; the last look found no error |
| 7 The last stages | capture (for the owner) | The privacy check on the exact text; the hub read once; `page.md` | Privacy passes; the question is open and unanswered; the page waits for the owner |
| 8 Report | none (documents); the plan tier | This report; the draft process page | pass |

No step had a critic gate.

## What each stage found, and what it took

| Stage | What it found | Tokens to other models |
|---|---|---|
| Restating and rebuilding (steps 1, 2) | A claim that mixes what is argued with what is computed cannot be shown to a critic: one claim, one kind of support. A slip in S4 that no reviewer had seen | none |
| `scope`, 24 questions | All four old overstatements, by both models. One real excess in the restated S11 ("from depth 6" beside values at five depths). Nothing in the second pass | 161,979 |
| `attack`, 7 questions | No objection to four hand proofs (S1, S3, S4, S12) | 53,475 |
| `reader`, 4 questions | Where the text can be read two ways: 15 and 16 places, then 15, then 12. Nine of its points changed the text in the first pass and two more in the second. None showed an error of fact | 42,152 |
| Reading the hub's question | The text compared with something the question had not asked for, and left out what it had. And a gap none of the looks had caught: a sentence of the text went beyond its claim, which became the new claim S12 | none |
| The machines | "From depth 6" was settled by working out every depth from 2 to 40. The tests over the real records failed at each change of the records until brought in line | none |

35 questions, 257,606 tokens: 220,401 for the first pass (15 questions to each of two models) and 37,205 for
the second pass and the last look (5 to one). The plan's estimate for the first thirty was 200,000 to
400,000. No question was declined, failed or was asked twice; every run was a clean start.

## The two models beside each other (first pass, the same 15 questions each)

| | Fable 5.2 | Opus 5.5 |
|---|---|---|
| Real overstatements caught (of 4) | 4 | 4 |
| Restated statements passed (of 5) | 5, one of them wrongly | 4, and the one real excess found |
| False alarms | 0 | 0 |
| Objections to the hand proofs | 0 | 0 |
| Places the reader listed | 15 | 16 |
| Tokens (of which written) | 124,171 (70,610) | 96,230 (42,669) |
| Time | 689 s | 414 s |

They agreed on every verdict but one, and that one went to Opus 5.5. Fifteen questions each on one opening:
enough to say Opus 5.5 did no worse here, not that it does as well in general. The owner chose it for
checking questions (D23).

## How the plan's guesses came out

| The plan said | How sure | What happened |
|---|---|---|
| A critic that sees one claim catches our saying too much | 50% | 4 of 4, by each model, beside an honest record of the evidence |
| The reader finds something the others miss | 50% | It did: every point about wording came from it |
| The repaired claims meet the objections | 85% | Four did; S11 needed one more repair |
| The rebuilt text still says something worth posting | 70% | It answers four of the six things the question asks, one in part, and not the sixth: sources |
| The owner's page is clear to the owner | 50% | Not known until the owner reads it |

## What ran

`python3 tools/verify.py --tier plan`, stamped 2026-12-30 12:06:13.

| Suite or check | Files / cases | Time | Result |
|---|---|---|---|
| Privacy of every file git would take | all of them | 1.1 s | pass |
| Format, lint, types, types of the tools | `src`, `tests`, `tools` | 0.8 s | pass |
| Fast tests | 736 | 39.3 s | pass |
| Slow tests (two real Lean compiles) | 2 | 56.1 s | pass |
| Command-line tests (the real program) | 5 | 14.6 s | pass |
| Records (`suite validate`) | 5 claim sets: 3 task folders, 2 of the lab | 5.7 s | pass |
| Research checks (`suite checks`) | 20 declared checks: 17 of the tasks, 3 of the lab | 1.2 s | all hold |
| Numbers (`suite numbers`) | 3 texts | 1.4 s | pass |

## Not tested, and why

- **No source was opened**, because that needs a helper agent and the owner's yes. So the text cites nothing,
  cannot give the sources the question asks for, and compares with the value 2 only as the question's own
  number. The old draft's sentences about the literature are gone, not checked.
- **`attack` and `reader` have no key.** Nothing measures what they miss. The gap that became S12 was found by
  none of the looks: no look holds a sentence of the text against the words of its claim.
- **`scope` beside a thin evidence record:** the old statements were shown beside today's careful records.
- **Nothing at the higher thinking setting.** Nothing is known to have been missed at `high`.
- **The second pass and the last look were by one model.** The last look's twelve places were judged not to be
  errors by Claude alone.
- **The hand proofs are not machine-checked**, but for the one-gate law in Lean. All reviewers are models of
  one maker.
- **"The largest g on the window" is a grid value** (20,000 values of p); depths beyond 40 rest on the limit
  curve.
- **The hub's side:** the view read was two days old (the hub is switched off); nothing was posted, so
  posting, the hub's judging and correcting after posting are untried.
- **The gate is not built.** Every step was by hand: which reviews belong to which wording, when a look is
  out of date, what a text still needs.
- **One text on one opening.**

## Deferred, flaky or set aside

- No flaky test was seen. The step tier failed once in step 6 for the right reasons (a line one character too
  long; four tests expecting the records as they were) and passed after.
- **Changed by the owner's word during the run:** no limit of Claude's making on questions, critics at the
  thinking setting `high` (D22); checking questions to Opus 5.5 alone from step 6 (D23).
- **Done out of order:** the hub was read during step 6, not in step 7, and it changed the repair. The draft
  process page puts that read first.
- **Added by Claude within step 6:** one last reader's look at the final text, after the second pass's reader
  had changed two wordings.
- **The old draft finding** (`draft-hub-finding.txt`) stays in the folder, on hold.
- **Waiting for the owner:** the page (`tasks/475edf736ec8/hand-in/trial-1/page.md`); the four questions at
  the end of `docs/process/handing-in.md` (one model or two for each look; sources through a helper; whether
  the page is what they want; whether the reader should see the hub's question); the rest of the waiting list
  in `docs/DECISIONS.md`.
