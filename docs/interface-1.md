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

Steps 0 and 1 are done. Step 2 is next: the frame, served (`suite serve`, the layers `views` and `web`, the
side bar, the key). Nothing of the interface is built yet; step 1 mended the records the pages rest on.

For step 2, measured in step 1: reading the real records from the Windows drive is slow. Validating the
five claim sets takes 6 to 7 seconds, measured while the computer was quiet. A page that reads an opening
afresh at every request will not answer in half a second, so the program has to keep what it has read and
read a file again only when it has changed.

## In flight

Nothing.

## Checklist

- [x] 0. Records: the approval and the five choices, this log, the settings that name it
- [x] 1. The records the pages rest on, mended: the five missing looks; a look tied to the wording it saw;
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

### 2026-12-31 15:32 — step 1: the five looks, a look tied to its wording, "cited"

**Why the five looks were missing.** A look is asked through an experiment and kept as a run. Writing it
into the record of looks (`reviews.json`) was a step Claude made by hand, with a script of the moment, and
nothing held the two records against each other. After the second trial's first batch the step was simply
not made: scope on S13, S14 and S15, attack and scope on S16. All five had found nothing to object to.

**The cause, mended.**
- `suite look <claim set> <claim> <run>` records a look from its kept run (`src/suite/services/looks.py`).
  It refuses a run that was not shown the statement as it is worded now, a run with no usable answer, and
  a run already recorded. What a critic objected to is recorded as open; answering it stays a judgement,
  made by hand in the file.
- `suite validate` now names every look that an experiment asked at a claim of an opening and that is in
  no review, with the command that records it. The lab's own items are left out: a look at one of them is
  scored against the answer key. A test holds the real records to this in the fast suite.
- On the real records, before recording: `suite validate` named exactly the five. They were then recorded
  with the command, and the records hold together.

**A look is of one wording.** Every review now names what stands for the statement as it was worded for
that look (the statement's words; spacing and line breaks do not count). `reviews.json` is version 2. When
the statement is worded anew, the look stays in the record and counts for nothing; an objection it raised
stands until it is answered by hand. A new word for how a claim has been attacked: "looked at in an
earlier wording only".
- The 35 existing reviews were converted once, by a script of the moment. For a look by `attack` or
  `scope` the wording is the one its run was shown, read from the kept run: 21 were shown the present
  wording and one an earlier one (S11's first look). For a look that was not shown the statement (four
  forecasts, nine entries from the two colleagues) it is the wording committed before the look. Checked:
  each of the 35 is as it was, with the wording added and nothing else changed.
- What it changes on the real opening: S3 shows two looks at an earlier wording and S11 one; neither
  changes how the claim stands, because each has later looks at the present wording.

**"Cited".** A claim with nothing of our own behind it whose every source from the literature was opened
is now "cited" (support: "nothing of our own; cited from opened sources"). One source known from a summary
only, and it is "idea only" again. S13, S14 and S15 are cited.

**Measured on the real opening** (`suite status tasks/475edf736ec8`):
- S13, S14, S15: cited; attacked in part, nothing open (each held against its passages by `scope`).
- S16: partly checked; attacked, nothing open (`attack` and `scope`).

**Checks.** Unit, by tables of cases: cited (nine rows), a look at an earlier wording (six rows), a look
going out of date, recording a look, what is refused, what asks for no review; the command through the
command line on the made-up opening. Each new rule was broken on purpose once and its tests failed: an
unopened source no longer stopping "cited"; the word never given; a look counting whatever its wording; an
unrecorded look not named; a run shown another wording recorded all the same. The step tier passed
(15:28): privacy, format, lint, types, the fast suite.

**Design.** `Review.wording`; `Claim.wording`; `Recipe.part` (what of a claim a look by the recipe is of);
the service `Looks` with the port `ReviewedClaimSets`; `Ledger.record` reads one kept run, so that when
every look is recorded no run is read at all.

**Not tested.** No objection was recorded on the real records (none of the five looks objected), so the
path from an open objection to its answer by hand was tried on the made-up opening only. The wording of
the thirteen looks that were never shown a statement rests on git's history, not on a kept run. Nothing
was asked of any model.

**Found, for step 2.** Validating the five claim sets takes 6 to 7 seconds (measured quiet); the new check
adds 0.6 to 0.8 of them. Nearly all of it is reading from the Windows drive.
