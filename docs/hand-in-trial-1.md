# Run log: the first hand-in trial

## Read this first

- The plan: `docs/plans/hand-in-trial-1.md`, approved by the owner on 2026-12-29, 23:22. The working paper it
  tries out: `docs/design/hand-in-and-review.md`.
- Decisions: `docs/DECISIONS.md`. D19 (nothing is handed in with an error or a made-up fact), D21 (the nine
  answers), D17 (Fable 5.2 and Opus 5.5 only), D15 (critics and colleagues), D13 (hub participation paused).
- What binds every step:
  - **Nothing is posted and no task is taken.** The hub is read once, in step 7.
  - **Questions to other models:** only Fable 5.2 and Opus 5.5, as critics, single questions with no tools, one
    at a time through the door; at most 20 to each; the door stops the trial at 450,000 tokens (the entry
    `hand-in-trial-1` of `config/yes.toml`). A question that is declined or fails is not asked again, and none
    is reworded to get past a safeguard. Opus 5.6 and Sonnet 5.6 are not asked; Sonnet 5.5 is not used.
  - **No agents.** So no source is opened: a sentence about the literature stays only if a passage was kept.
  - The owner's private strings never in a question; nothing private in a tracked file (the repository is
    public).
  - If a usage limit of the subscription is met, the work stops and is reported. No waiting, no retry loop.
- Each step ends with its check, the step tier, a commit (files added by name), a push without force, and this
  log ticked.

## State

Step 1 is done: the five statements with objections are restated, every objection has its answer, and
the opening's 11 declared checks hold. Nothing asked of any model yet.

## In flight

Step 2, rebuilding the text from the claims, is next and not started. It owes three things step 1 turned
up (the entry of 23:40 below): S4 restated with its proof in numbered steps; a proof in numbered steps for
S3 (a), (c) and (d); and a decision, sentence by sentence, on what the old draft said about smallest
formulas and about the literature.

## Checklist

- [x] 1. Repair the claims (S2, S3, S6, S7, S9; ideas R-3, R-10, R-11; the five differences; round-1 scripts
      declared as checks; answers in `reviews.json`)
- [ ] 2. Rebuild the text from the claims, each sentence with its word
- [ ] 3. Two new looks for critics (`scope`, `reader`), with dry runs of every question
- [ ] 4. Is `scope` any good: the four statements as they stood, both models
- [ ] 5. The looks this text needs
- [ ] 6. Read, test, repair; one more look at what changed
- [ ] 7. Privacy check, the hub read once, the owner's page. Nothing posted
- [ ] 8. The report and the draft process page; the plan tier

## Entries

### 2026-12-29, 23:22 — approved

The owner approved the plan and its questions to other models (the table of go-aheads). The plan's status
line, this log and `.claude/testing.json` (`activeRunLog`) are set. The earlier plan's log,
`docs/research-suite-1.md`, is closed.

### 2026-12-29, 23:40 — step 1: the claims repaired

**Restated, each by saying less** (`tasks/475edf736ec8/claims.json`; the old wording is in the log and in
git):

- **S2**: the third of the hub's values is conditional on another account's size rule, open at 9 variables.
- **S3**: the yardstick's values are properties of the window and the constant; with constant 1 the yardstick
  gives 1.6 at every depth tried; the slope 1.6 describes p next to 1 only. Two sentences are taken out of
  the statement: the one on smallest formulas (it rests on another account's finding) and the one on the
  general value 2 (a source that was not opened).
- **S6**: towers as written; the exponent is given as what was computed, ln(leaves) / ln(slope); what it does
  not cover is in the statement. Its counts and lowest values are now held by the check.
- **S7**: three parts, each saying how far it reaches: at most 5 variables (5 to 8 leaves); one variable read
  twice (every case, 3 to 11 leaves); two pairs (a sample).
- **S9**: the score is given as what it is, and the place is said to turn on how a majority gate is charged.

**Every one of the nine objections is answered** in `reviews.json`: each stood against the earlier wording,
and its answer says what the statement says now.

**Checks: 7 before, 11 now, all hold.** The three round-1 scripts write their values to files and are
declared (`round-1-first-checks`, `round-1-merges`, `round-1-amplitude`). `towers` now writes and pins its
counts (208 gates, 136 and 20,732 towers), its lowest values and the 5-variable table.

**One new computation, because restating S7 showed a gap.** The round-1 sample charged a merged formula the
leaves it is written with. A formula with two pairs made equal could have a formula one leaf smaller, and
two of the sample's values (1.75 at 8 leaves, 1.9766 at 11) are above the read-once best one leaf down. So
whether one variable read twice can win was open. `one_repeat.py` goes through every read-once formula of up
to 11 leaves and every pair of its leaves (14,136 formulas at 11 leaves; the counts of formulas agree with
the known sequence 2, 4, 10, 24, 66, 180, ...): read-once is ahead in every case from 3 to 11 leaves. It
finds more than the sample did at 8 leaves (1.7656 against the sample's 1.75), and it gives the read-once
best a second way, which agrees with `towers.py` at every size. It is the declared check `one-repeat`.

**The five differences are settled, all the same way:** the idea was typed "checked" and is now typed
"partly checked", with the reason beside it (R-1, R-2, R-6, R-12; and R-4 and R-7, which the restating
would otherwise have made differ). `suite status` shows no difference. What this shows about the suite: its
one word cannot say "every part is checked, each by its own check" (S8, S9), so such a claim reads "partly
checked". The six words of the working paper would replace it.

**Ideas reworded:** R-3 (one direction only: a necessary condition, not the open question), R-10 (read as a
gauge of how hard the conjecture is, with the two bounds from a search summary, no source opened), R-11
(corrected: the formula collapses only when the lean is of the order of p or more). R-4, R-5, R-6, R-7 and
R-12 have their results brought into line with the restated statements.

**Found by Claude while restating, by no reviewer:** S4 gives a tower's exponent as ln(leaves) / ln(slope).
For a gate that repeats a variable that is not what constant propagation does to the tower as written: with
all but one child fixed, two copies of the live child can survive (for the 6-leaf gate
(a & (c | e)) | (b & (c | d)), fixing a = b = 1 and d = e = 0 leaves c | c), so in the lowest levels the size
grows faster than the slope. The quantity measures the tower's influence against its size. For majority of
3 the two agree (one copy survives), so S3 is not touched. S4 has no objection on record and the old draft
uses it; it is restated in step 2.

**Two tests caught mistakes of this step, before the commit:**

- The note added to the exploration log named two record files and the reworded idea R-6 said what critics
  had found. A colleague is shown the log and the ideas, and must not be shown either
  (`tests/colleagues/test_round_1.py`). Both reworded.
- The records were first written in another layout than the store's own
  (`tests/store/test_claimsets.py`). Rewritten through the store.

**Not done, not tested:**

- No look by another model at any restated statement: that is step 5.
- S6's floors (first_checks.py, part D) and the entropy inequality (part C) are pinned as numbers but are
  part of no claim: both rest on results from the literature that have not been opened.
- S8's two numbers (majority of 5 needs 14 leaves; 2.0 against 1.5) are still held by no check.
- Two variables read twice each: a sample only. More than 11 leaves: nothing.
