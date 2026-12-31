# Run log: the interface, part 1 — the opening's pages, built

## Read this first

- The plan: `docs/plans/interface-1.md`, approved by the owner as written on 2026-12-31, 15:05 (D30).
- The design it builds: the sketches in `docs/design/interface/sketches/` with their pictures in
  `docs/design/interface/captures/`, described in `docs/design/interface.md`. Exploration and Ideas are in
  their seventh version, the opening's other pages in their sixth. The sketches are kept as they stood at
  the approval; the sketch builder is not run again unless the design changes.
- Decisions: `docs/DECISIONS.md`. D30 (the approval and its five choices), D29 (a step is a start, a chain
  of techniques and, with a frame collision, its domains; the search is a tree; hundreds of ideas are
  filtered down to a handful), D28 (a domain is never called a lens), D26 and D27 (a good interface, with
  notes and choices on the page), D25 (one plain question, with Claude's pick), D22 (a token figure of
  Claude's is an estimate, never the owner's limit), D13 (taking part on the hub is paused).
- What binds every step:
  - **A page can never act.** It cannot post, start an agent, ask another model or run a check. It records
    the owner's word; acting on it stays with Claude, in the conversation.
  - **What a press counts for** (choice 3): a stop counts from the press; everything else waits for Send; a
    yes to a post, to an agent or to a question to another model counts only when the owner next writes to
    Claude, never while Claude is running alone.
  - **The owner's own words stay on this computer**, outside the repository, which is public. Nothing
    private goes into a tracked file.
  - **One agent only, and only at step 10:** one fresh critic as Opus 5.5 that presses through the built
    pages. No other agent, no second round, without the owner's new yes. Claude says when it starts it and
    reports what it took.
  - **No question to another model** through the suite's door. The plan has none, and every earlier yes is
    used.
  - **Nothing is posted and no task is taken**, except the one post that has its own go-ahead (2026-12-30,
    22:28): the second trial's text, unchanged, once the hub is back, after one fresh look at the question.
    The hub is looked at once at the start of a working session, never in a loop.
  - **The domains are the owner's** (D8). Claude adds none.
  - Design changes against the sketches are shown to the owner before they are built, the sketch beside the
    proposal. The eight changes the plan lists are approved.
  - Heavy work goes through `mlock heavy`; a server or a port through `mlock lock`.
  - If a usage limit of the subscription is met, the work stops and is reported. No waiting, no retry loop.
- Each step ends with its check, the step tier, a commit (files added by name), a push without force, and
  this log ticked.

## State

Step 0 is done. Step 1 is next: why five looks of the second trial are missing from the record of looks.
Nothing of the interface is built yet.

## In flight

Nothing.

## Checklist

- [x] 0. Records: the approval and the five choices, this log, the settings that name it
- [ ] 1. The records the pages rest on, mended: the five missing looks; a look tied to the wording it saw;
      the word "cited"
- [ ] 2. The frame, served: `suite serve`, the layers `views` and `web`, the side bar, the key
- [ ] 3. The desk: what the owner keeps, sends, stops and takes back; `suite desk`
- [ ] 4. The text that waits: its record, the ten conditions, the Text page, taking the yes back
- [ ] 5. For you (after this step the owner can use it)
- [ ] 6. Summary, Statements, one statement, Evidence, Feedback
- [ ] 7. Ideas: the record of ideas in its first numbered version; the page
- [ ] 8. Exploration: a run's steps as a record; the page
- [ ] 9. Every page against its sketch; the plan tier
- [ ] 10. One fresh critic, then the report

## Entries

### 2026-12-31 15:07 — the plan is approved; step 0

The owner approved the plan as written at 15:05. Written down: D30 in the decision log with the five
choices and Claude's readings of what the approval covers, a row in the table of go-aheads, and the waiting
list brought up to date (the entry on the design of the interface and the entry on the word "cited" are
answered and taken out; how the filter from hundreds of ideas to a handful works is added, because the
plan leaves it as Claude's proposal). The plan's status line says approved; its text is otherwise as the
owner approved it. `.claude/testing.json` names this log.

The sketches are kept as they stood at the approval. The sketch builder reads the project's live records
and refuses to build when its own list of what waits for the owner no longer matches the decision log, so
it would refuse now; that is left so, and said at the top of `docs/design/interface.md`. If a sketch has to
change, that list (`docs/design/interface/data/desk.json`) is brought up to date first.

Not tested: nothing was run for this step; it is records only.
