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

Steps 0 to 2 are done. Step 3 is next: the desk (what the owner keeps, sends, stops and takes back, kept
outside the repository; `suite desk`; the line at the start of a turn).

What is built of the interface: the frame (side bar, bar, an opening's line and tabs) and one page, the key
("Marks and words"). `python3 tools/devenv.py run suite serve` serves it at `http://localhost:8765/` on this
computer only; its picture is `docs/screens/key.png`. Every other page is grey, "sketched, not built". The
owner has not seen it; the first thing for them comes after step 5.

Carried forward, for the steps that need it:
- **Step 3:** the first form. The guard already refuses a press without this run's token or from another
  site; `python-multipart` is added when a page first reads a form.
- **Steps 4 and 6:** each opening's second line in the side bar (where it stands), and the order of the
  openings: they stand in the order of their folders' names now, and the sketch puts the one in hand first.
- **Step 6:** how a claim stands is worked out through `Checking.standing`, and `Checking` can also run a
  check. The pages must be handed something that reads how checks stand and cannot run one. Working it out
  takes about 0.45 s for the opening, so it is kept in mind like the records. The words of the mathematics
  of an opening belong on the key and come with the opening's readings.
- **Step 6 on:** no page carries a style of its own (the headers forbid it), so a bar's sizes are drawn
  with classes or as a drawing, not with a style written into the page.
- **Step 9:** the key's part "When something is wrong" in the sketch is a set of example states; they are
  shown from made-up records then.

## In flight

Nothing.

## Checklist

- [x] 0. Records: the approval and the five choices, this log, the settings that name it
- [x] 1. The records the pages rest on, mended: the five missing looks; a look tied to the wording it saw;
      the word "cited"
- [x] 2. The frame, served: `suite serve`, the layers `views` and `web`, the side bar, the key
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

### 2026-12-31 16:13 — step 2: the frame, served

**Built.** `suite serve` serves the pages on this computer only. The frame is the sketches' own: the side
bar, the bar across the top (where the page is, the hub's state, the way to the key, For you) and an
opening's line with its tabs. One page has content, the key. Its picture is `docs/screens/key.png`, taken by
`tools/capture.py`.

**How it is put together.**
- `src/suite/views/`: what a page says, as typed records with no HTML. `site.py` is the map of every page
  the sketches draw, with an address once a page is built; the side bar, the tabs and the routes are read
  from it, so a page is switched on in one place. `pages.py` is the one thing the web face asks.
- `src/suite/web/`: the routes, the templates, the style sheet (the sketches' own, carried over) and the
  guard. A template lays out; every value it writes is escaped.
- **No page can act**, held three ways: the web face may import the views and nothing else of the suite,
  and the views only the records and what reads them; the libraries that serve pages may be imported by
  the web face alone; and the pages are made from what reads and nothing else, which a test proves by
  serving every page with each part that could act replaced by a trap.
- **The guard** stands in front of every request: it must name this computer as its host; one that changes
  something must have the program's own origin and carry the token of this run in a form. Every answer
  carries headers under which a page loads nothing from outside, runs no script written into it and sits
  in no frame. No page carries a script or a style of its own.
- **Kept in mind:** a record is read again only when a file changed (its size or its time of writing).
- **New records.** `tasks/<opening>/opening.json`: what the opening is called (Claude's working titles, as
  the sketches had them). `hub/looks.json`: what each look at the hub found, with its time; the five looks
  so far are written in from the decision log (the one of "about 22:20" as 22:20). `suite hub --found on|off`
  writes a look down with the time of the clock. The hub was not looked at in this step.

**Against the sketch** (each follows the plan's table of changes, or is said here):
- Grey means "sketched, not built": every page of the side bar but the key, every tab, For you in the bar.
- "+ Start one from the hub" and the EXAMPLE opening are not in the side bar (the plan's table).
- The key holds the marks, the numbers, the five trust words and 38 words. Left for later steps, as listed
  under State: the example states of "When something is wrong" (step 9) and the words of the mathematics
  (step 6). The mark REPLAY is left out: no built page uses it.
- Three entries of the key are worded for the built pages: "Kept, and sent" (kept by the suite, not by the
  browser), "In force" (with choice 3: a yes to a post, to an agent or to a question to another model counts
  only once the owner next writes to Claude), and a new one, "An earlier wording" (step 1's rule).
- The hub's pill says since when every look found it switched off: 29 Dec by the record of looks, where the
  sketch said 30 Dec.
- An opening has no second line yet, and the openings stand in the order of their folders' names.

**Checks.**
- `unit`: the map, the frame, the key and the marks by tables of cases; every built address answers, an
  address with nothing behind it says so inside the frame; a press without the token, with another run's
  token, from another origin, under another host, or as anything but a form is refused, and one that is let
  through reaches its page whole; text that would be markup, a handler, an address or template code, put
  into an opening's name and into a record's error, is on the page as words and makes nothing; no template
  switches escaping off, marks a value safe, or carries a script or a style. Twelve rules were broken on
  purpose once, and each was caught by its tests (listed in `docs/testing.md`, "The pages").
- `e2e` (`tests/e2e/test_pages.py`): the program started as the launcher starts it serves the made-up
  project and the real records, refuses a press without the token, ends cleanly when stopped the way Ctrl-C
  stops it, and cannot be reached under this computer's address on the network. Windows Edge, run without
  a window, opened the served page and drew the key.
- `measurement`, through `mlock quiet`, which reported a quiet computer: the program listens 0.61 s after
  it is started; the key answers in 324 ms the first time, then in 65 ms (median of 20; slowest 97 ms); an
  address with nothing behind it in 61 ms; the style sheet in 15 ms; the first page after a record was
  written anew in 79 ms. The bar was half a second.
- The step tier passed at 16:12: privacy, format, lint, types, the fast suite (81 s). `suite validate` on
  the real records holds together with the three new files.

**Libraries.** Starlette 1.11.2, Jinja2 3.1.6, Uvicorn 0.58.0. For the tests `httpx2` 2.18.4 in place of
the plan's `httpx`: the installed Starlette names `httpx2` for its test client and warns that `httpx` is on
its way out there. `python-multipart` is not added yet (no page reads a form before step 3). Pillow, for the
picture tool only.

**Not tested.**
- No page has a form yet. The guard was tried on presses to an address that takes none, and on a made-up
  page inside its test; the first real form comes in step 3.
- No page of an opening is built, so the opening's line and its tabs were drawn through the template in a
  test and never served.
- The browser opened the page and drew it; there is nothing yet to press.
- Nobody but Claude has looked at the page. Other widths of the window were not tried.
- A file written anew to the same size within one tick of the drive's clock would not be noticed; not
  tried.
