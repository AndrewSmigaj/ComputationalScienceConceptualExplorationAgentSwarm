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

Approved and started. Nothing asked of any model yet.

## In flight

Step 1, repairing the claims of `tasks/475edf736ec8`. Resume by reading `suite status tasks/475edf736ec8` and
the open objections in `tasks/475edf736ec8/reviews.json`.

## Checklist

- [ ] 1. Repair the claims (S2, S3, S6, S7, S9; ideas R-3, R-10, R-11; the five differences; round-1 scripts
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
