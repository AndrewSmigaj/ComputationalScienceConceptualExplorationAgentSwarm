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
  - **The desk is read before it can matter.** When a turn begins with the line "The owner's desk: ...",
    Claude reads `python3 tools/devenv.py run suite desk` before anything else. A stop holds from the press.
    A yes to a post, to an agent or to a question to another model that was given on a page counts only in
    a turn that began with the owner's own message, written after the yes; a turn begun by a helper's
    report or by anything else is not that. Claude never keeps, sends or takes back on the owner's side.
  - Heavy work goes through `mlock heavy`; a server or a port through `mlock lock`.
  - If a usage limit of the subscription is met, the work stops and is reported. No waiting, no retry loop.
- Each step ends with its check, the step tier, a commit (files added by name), a push without force, and
  this log ticked.

## State

**This log is closed.** The work goes on in `docs/interface-2.md` (the owner's yes of 2027-01-02, 11:53 to
the eleven changes, D32). What follows is how things stood when part 1 ended.

All eleven steps are carried out, and the plan's report is `docs/testing/reports/interface-1.md`.

**The critic's round stopped early, and its bar is not met** (`docs/testing/critics/interface-built.md`).
One critic, as Opus 5.5, pressed through 11 of the built pages on 2027-01-01 (137 parts, 274,192 tokens):
understanding 6, use 6, worth 7 of 10, where the bar is 7 each; five of the six things done. It did not
reach Ideas by attempt, the key or the seven states of the examples, because the pressing tool could not
press a link drawn as a shape (mended since). The change of the yes on the Text page was refused on the
critic's own side and was not tried by it. Claude answered each of its 24 points (8 faults, 9 that are the
owner's to decide, 7 polish); none is built.

**After the round: the owner's yes of 2027-01-02, 06:42** (the go-aheads table of `docs/DECISIONS.md`). It
covers three things, ticked in the checklist below as A, B and C:
- **A. A critic, as Opus 5.5, goes through what the round did not reach:** Ideas by attempt, the key and the
  seven states of the examples. Claude Code no longer holds the agent of 2027-01-01, so a fresh agent takes the
  same brief for those parts (`docs/testing/critics/interface-built/brief-2.md`); it is the round going on,
  not a second round. Claude's estimate: 150,000 to 300,000 tokens, an estimate and no limit of the owner's.
- **B. The round's eight faults are mended,** each shown before and after. None changes what a page is for.
- **C. The nine points that are the owner's to decide** are put in front of them as one list on For you.
  None of the nine and none of the seven points of polish is built before the owner has decided.
It covers no other agent, no second round, no question to another model and no post.

**Where that stands (2027-01-02, 07:55).** A is done: the critic reached all it was given. B is done: every
fault of both parts is mended (fifteen rows in the gate's page under "Mended after the round", each with
the case that fails without it), and each is shown before and after in `docs/screens/README.md`. One thing
stays and is said so: two names for the lead's measure. C is done: the points that are the owner's are on
For you as eleven questions under "The built pages", each with Claude's pick, and the question asked now
names three of the 49 differences on its card. **None of those points and no point of polish is built.**
D is done: the plan tier passed at 08:15 and the report has a section on what was done after the round.
**Everything the yes of 06:42 covered is carried out; what comes next is the owner's to say.**

**The owner can use the pages now**, at `http://localhost:8767/` on this computer only; the program opens
on For you. Claude starts the server itself (D31, 2027-01-02): `python3 tools/devenv.py run suite serve`
through the lock named in `docs/testing.md`. **The address written here until 2027-01-02, port 8765,
never worked on this computer** (another program holds that port; the entry of 10:47). What is built:
the frame
(side bar, bar, an opening's line and tabs), For you, the key ("Key: marks and words") and every page of an
opening: Summary, Exploration (the search as a tree, what is untried, what is tried next, a step of the
owner's own), Ideas (ranked, as a map and by attempt, with a page for each idea), Statements with a page
for each statement, Evidence, Feedback and Text.
On For you the owner answers a question with one press, adds notes, and sends them together; what they sent
shows with how it stands, and can be taken back until Claude has answered. A note can be left on any built
page, on a line of a text and on something Claude decided. Every other page is grey, "sketched, not built".
Claude reads the owner's desk with `suite desk` when a turn begins with the desk's line, and asks whether a
text may go with `suite text <claim set>`.

**The states that have not happened** (the first day of an opening, a run going, a text posted, an open
point, a check out of date or failing, a search of hundreds) are shown from made-up records:
`python3 tools/devenv.py run python tools/examples.py`, then `http://localhost:8766/`. Every page there says
"Example" at its top and what is made up. Nothing of it is in this project's records.

The built pages beside their sketches, with the short list of where they differ: `docs/screens/README.md`.
The owner has not seen the built pages yet. The one thing asked of them is on For you: whether the built
pages stay as they are where they differ from the sketches (Claude's pick: yes).

The questions For you shows are the tracked record `desk/questions.json`, in Claude's wording. **It is kept
in step with the list "Waiting for the owner" in `docs/DECISIONS.md` by hand**, and a test fails when the two
drift apart: when an entry of that list is added, answered or reworded, the record is changed with it. When
the owner answers on the page, Claude writes the decision into the log (W-1) and takes the question out of
the record.

Carried forward, for the steps that need it:
- **When the owner next sends from the desk:** the turn begins with the line "The owner's desk: ...". Claude
  reads `suite desk` first (W-6), answers each entry with `suite desk --answer <id> --says "..."`, and acts on
  a yes to one of the three only by W-7.
- **Step 6 on:** a new page gets its place for a note on the page by being built (`page:<opening>/<tab>`);
  "More on this" on a question shows the decisions' numbers in grey until the Decisions page is built (the
  next plan).
- **Seen and not done:** `suite validate` reads the claim sets and not `desk/questions.json`; that record is
  read by the fast suite at every step. For you has no way yet to show a question's picture or diagram, and
  none of today's questions needs one.
- **When the owner asks for something on an idea:** a move, a move of the line or "Bring back" comes as a
  request on the desk, a stop as a stop. Claude carries each out with `suite ideas <claim set> <idea>` and
  one of `--above`, `--beneath`, `--candidate`, `--below`, `--aside` (the entry at step 7 has the rest),
  writes the why in its own plain words, and answers the entry with `suite desk --answer`.
- **When the owner answers "What is tried next on this opening?":** the answer comes on the desk under
  the question `tried-next-<opening>`; "Steps of my choice" carries one line for each step they built.
  Claude runs a step with `suite steps <claim set> --begin --start <idea> --technique <code> --domain
  <name>` (`--new-run` for the first step of a new run), writes the idea it made into the record of ideas,
  then `--made <idea>` or `--made-nothing`, and `--rest` when the run ends. Before each step `suite steps
  <claim set>` must end with 0: while the owner's pause or stop holds the run it ends with 1 and no step
  begins. A run asks no other model; a new domain is the owner's to give (D8).
- **Before a whole run of the fast suite** Claude looks at what other sessions are running (`mlock status`)
  and waits until no more than one heavy job is; meanwhile only the small test files in hand. The owner's
  computer stalled on 2027-01-01 about 13:50 with six heavy jobs at once, this project's suite among them.
- **From step 8:** the run chooser comes with a second run.
- **Seen and not done in step 8:** `src/suite/views/pages.py` holds the reading and the pressing of every
  page and keeps growing; splitting the two is for a later plan. For step 6 of run 1 the record of ideas
  names a second technique (CEO-L3-03) that the log's own line does not; the run's record follows the
  record of ideas, the page does not mark it, and a test names it as the one known case.
- **Seen and not done in step 7:** "filed under Known techniques" needs a record that ties an idea to an
  entry of the library, and no step of this plan brings it. The seam between a stop on the desk and a stop
  carried out in the record is described in the entry of step 7.
- **Seen and not done in step 6:** the text's two readings of Claude's stay in the text's own record (they
  are read with the text and tied to it there). "What holds it" on the Text page still shows the record's
  words with the suite's own names of checks. The wider question of the hub that an opening hangs under is
  in no record, so Summary does not show it. Feedback's filter "Statement: any" is not built.
- **Seen and not mended:** the used go-ahead `hand-in-trial-2` still stands in `config/yes.toml`, and the
  door to other models would still accept it. No question is asked under it; taking it out is a change to
  the door's records and is put to the owner with the next plan that touches the door.
- **Step 6 on:** no page carries a style of its own (the headers forbid it), so a bar's sizes are drawn
  with classes or as a drawing, not with a style written into the page.
- **Seen and not done in step 9:** the first-day example shows the built pages empty: the five parts the
  sketch drew for a first day come with handing an opening over, which this plan left out. After posting,
  the hub's reply and a correction belong to the hub's pages. The key's cases 4 and 5 and "On Today" read
  the log of questions. The four controls over the tree of a large search are not built: it folds by a
  rule. `docs/screens/README.md` lists each under "Not built on these pages".
- **A visitor's round (a critic):** `tools/tryout.py` serves the real records on a desk made for the visit
  and the examples beside them (under the lock `suite-port`, in the background; stopped with an interrupt to
  the program itself, when it prints what the visitor left). `tools/browser.py` is what the visitor presses
  with; the brief of the round of 2027-01-01 is `docs/testing/critics/interface-built/brief.md`. If the
  critic goes on, it is told: the fault that stopped it is mended; not to press "Take my yes back" again
  (its own session refuses that press, and Claude does not make it in its place); to go on with Ideas by
  attempt, the key and the examples; and to add to its report, not to write it anew.
- **Seen in step 10 and mended:** the program that runs as a turn begins took a helper's report for the
  owner writing (`tools/turn_line.py`). The note it left on the owner's desk at 17:15 on 2027-01-01 is wrong
  until the owner next writes; nothing was waiting on it. Claude did not alter it (W-8).
- **Seen in step 10 and not mended:** the permission check of a helper's session can refuse a press that
  the page itself allows (it refused "Take my yes back" on a desk made for the visit). A round that must try
  such a press needs the owner to allow it for that round, or Claude makes the press itself and says so.

## In flight

Carrying out the owner's yes of 2027-01-02, 06:42 (State, above; the checklist's A to C). Where it stands is
told by the ticks below and by the last entry.

- **A is done** (06:50 to 06:59): the critic reached all it was given; 225,185 tokens; the result and the
  answer to each of its 14 points are in the gate's page. Nothing of this session is running.
- **B and C are done** and committed together as `edc2df4` (the entry of 07:55 below). The pictures as they
  stood before the mends are in the repository's history at `3190bb3`.
- **D is done** (the entry of 08:17 below). **Nothing is in hand and nothing of this session is running.**
  The go-ahead of 2027-01-02, 06:42 is used: no agent, no second round and no building of the owner's
  points is covered by anything now.
- **The owner's message of 10:38 (D31): Claude starts the server.** Done the same hour: the pages answer
  at `http://localhost:8767/`, started by Claude at 10:41 in the background of this session (lock name
  `port-8767`; from the next start on, the documented name `suite-pages`). It ends with this session;
  a later session starts it again and gives the address. The mend of the default address is the entry
  of 10:47.
- **What waits for the owner:** to look at the pages (`http://localhost:8767/`), and the questions on For
  you: the one asked now (do the built pages stay as they are where they differ from the sketches) and
  the eleven under "The built pages".
- The hub was looked at once today (06:48, switched off; `hub/looks.json`). Not again this working session.

## Checklist

- [x] 0. Records: the approval and the five choices, this log, the settings that name it
- [x] 1. The records the pages rest on, mended: the five missing looks; a look tied to the wording it saw;
      the word "cited"
- [x] 2. The frame, served: `suite serve`, the layers `views` and `web`, the side bar, the key
- [x] 3. The desk: what the owner keeps, sends, stops and takes back; `suite desk`
- [x] 4. The text that waits: its record, the ten conditions, the Text page, taking the yes back
- [x] 5. For you (after this step the owner can use it)
- [x] 6. Summary, Statements, one statement, Evidence, Feedback
- [x] 7. Ideas: the record of ideas in its first numbered version; the page
- [x] 8. Exploration: a run's steps as a record; the page
- [x] 9. Every page against its sketch; the plan tier
- [x] 10. One fresh critic, then the report (the round stopped early and its bar is not met; see State)

After the round (the owner's yes of 2027-01-02, 06:42), each with its check decision:
- [x] A. The critic goes on through Ideas by attempt, the key and the seven example states.
      Check: `critic gate` (the round's own setup; part two is set up in the gate's page before it starts)
- [x] B. The eight faults mended. Check: `unit` or `e2e` for each fault that is in what a page says or does
      (a case that fails before the mend); `capture` of each before and after, for the owner
- [x] C. The nine points for the owner as one list on For you. Check: `unit` (the record of questions and
      the waiting list stay in step); `capture` of For you
- [x] D. The plan tier, and what was done added to the report `docs/testing/reports/interface-1.md`

## Entries
### 2027-01-02 10:47 — the owner: Claude starts the server (D31); the address given so far never worked here

- The owner wrote at 10:38 that from now on Claude may start the server. Recorded as D31 with Claude's
  four readings (which program; through the lock and in the background; starting is not pressing, W-8
  stands; it is a yes to nothing else).
- **Found on the first start:** the program ended at once, port 8765 in use, after it had already printed
  that the pages were there. Looked up, changing nothing: this computer shares its ports between its
  Windows and Linux sides, and a program on the Windows side, not of this project, has listened on 8765
  since 2026-12-28 10:17. So since the pages were built, `suite serve` could not start at its default,
  and the address in every document led to that other program, which answers with a refusal. **Claude
  gave the owner that address more than once (the plan's report, State here, its messages at the end
  of steps) without ever having started the server there.** No test saw it: every test serves on a
  free port.
  That program is not Claude's and was left alone.
- **Now:** the pages are served at `http://localhost:8767/` (started 10:41; the style sheet answers 200
  from the suite's own server; no page of the owner's desk was asked for).
- **The mend** (implementation; nothing a page shows changes). Three cases written first and seen to
  fail (`tests/web/test_server.py`, `tests/cli/test_serve.py`, with `tests/ports.py`), then:
  `src/suite/web/server.py` holds the port itself before anything is said (`listen`), and the server runs
  on that held port; `suite serve` answers a taken port with "refused: port N is in use by another
  program on this computer; name a free one with --port" and gives no address; the default is 8767
  (free here; the examples stay on 8766).
- The address is corrected in `docs/screens/README.md`, `docs/testing.md`, State above and the plan's
  report. Older entries of this log keep the address as it was written then.
- **What ran.** The three new cases: failed before the mend, pass after. The step tier passed at 10:54
  (fast tests 106.4 s). `tests/e2e`, which starts and stops the real program through the changed code
  and opens it in the browser: 19 cases, exit 0, at 10:57. By hand at 10:57: `suite serve --port 8765`
  against the program that really holds that port answers with the refusal and exit 2, and gives no
  address.
- **Not tested.** The server that runs for the owner now was started before the mend, so it runs the
  earlier start; the mended start is what the tests ran. The slow tests (Lean) were not run: nothing
  they cover changed. No picture was retaken: no page changed.

### 2027-01-02 08:17 — the plan tier and the report (D); the yes of 06:42 is used

- `python3 tools/verify.py --tier plan` passed at 08:15 on `edc2df4`: the fast tests (226.9 s), the slow
  tests with the real Lean compiles (357.9 s), the command-line and browser tests (361.2 s), the records,
  the research checks, the numbers and the sources. Three other sessions were busy on the computer, so the
  times are no measure of the suite.
- The report `docs/testing/reports/interface-1.md` has a section "After the round" with what was done,
  what ran and what was not tested.
- The go-ahead of 2027-01-02, 06:42 is marked as used in `docs/DECISIONS.md`: one agent as Opus 5.5
  (225,185 tokens against Claude's estimate of 150,000 to 300,000), the faults mended, the owner's points
  on For you. Nothing of it is left open, and nothing else was started under it.
### 2027-01-02 07:55 — the faults mended (B), and the owner's points on For you (C)

- **Mended,** each with a case that fails without it: what looked pressable and is not built says so in
  plain words; the Summary tells the looks at statements and the looks at the text apart; the bar and the
  page count the waiting questions in one way; the side bar says what grey means; the key has one name; the
  levels carry their names, read from the owner's manual as the page is made and copied nowhere; a third
  domain says why it cannot be pressed; the map's label stands clear; "1 point"; a failing check no longer
  counts as out of date; a step in hand says so where its ideas would stand; the candidates' figure says
  how many are in a text; the key says what the pages say; an open point is "a point" on the Text page;
  the examples' strips name the check as the page does. In Claude's own records: the line on what is
  gained if an idea holds is written anew for eleven ideas, each checked against the idea's own statement
  and result, and one garbled line is whole sentences now.
- **What the browser tests found:** the first wording of the Summary's mend still left "every point was
  tested" beside an open point on a statement, because the sentence was about the text's points and did
  not say so. It now says "every one of those was tested". The case for it runs over the made-up example.
- **Not mended, and said so:** the statements' own words say "the lead's yardstick" where Claude's plain
  words say "measure". Rewording a statement would put the looks at it out of date, and the text that
  waits rests on them. The key says that the two are one thing.
- **The statements and the text stand exactly as before:** `suite status` for the opening gives the same
  output before and after, byte for byte; the text is approved and waits for the hub, 9 of 10 conditions.
  Its file was not touched.
- **Checked:** the step tier passed at 07:25 on the mends and again at 07:57 on the tree as committed; the browser tests (`tests/e2e`) failed once on
  the case above and passed whole after it; every picture in `docs/screens` was taken again, twice (the
  second time after one of Claude's lines was corrected to the record's own counts); Claude looked at each
  of the seventeen pairs before and after, and moved three bands that did not show their mend.
- **For the owner (C):** eleven questions under "The built pages" on For you, in step with one new entry
  of the waiting list; the question asked now names three of the differences on its card. For you now
  shows 1 question for now and 20 when you like; one press takes Claude's pick for all.
- **Not tested:** no critic has seen the mends; the pairs were looked at by Claude alone; the sentence for
  a refused third domain, R-4's line under "Known already?" and the tile "1 point still open" are in no
  kept picture; nothing was tried at another window size or by keyboard alone.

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
its way out there. `python-multipart` is not added yet (no page reads a form before step 4). Pillow, for the
picture tool only.

**Not tested.**
- No page has a form yet. The guard was tried on presses to an address that takes none, and on a made-up
  page inside its test; the first real form comes in step 4 (corrected at step 3: the desk has no page).
- No page of an opening is built, so the opening's line and its tabs were drawn through the template in a
  test and never served.
- The browser opened the page and drew it; there is nothing yet to press.
- Nobody but Claude has looked at the page. Other widths of the window were not tried.
- A file written anew to the same size within one tick of the drive's clock would not be noticed; not
  tried.

### 2026-12-31 16:51 — step 3: the desk

**What is built.** The owner's desk, with no page yet: the record of what they keep, send, stop and take
back, its rules, its files outside the project, `suite desk` for Claude, and the one line Claude is handed
as a turn begins.

**How it is put together.**
- `src/suite/domain/desk.py` holds the record and every rule as a function of values: how an entry stands
  (kept, sent, picked up, answered, taken back), what it counts for, and what each press does to the desk.
- `src/suite/services/desk.py` has two sides. The owner's side keeps, sends and takes back, and is what
  the pages will be handed. Claude's side reads and answers, and is what the command line is handed.
  Neither can do the other's part.
- `src/suite/store/desk.py` keeps it in `~/.local/state/suite/pnp/desk/` and refuses a place inside the
  project. A change is read, made and written as one step under a lock.
- `tools/turn_line.py` is wired to the start of a turn in `.claude/settings.json`. It prints the line the
  suite wrote with its last change and writes down the time the owner wrote. It knows nothing of the record.

**What a press counts for, as built** (choice 3). A stop holds from the press. Everything else waits for
Send. A yes to a post, to an agent or to a question to another model counts only once the owner has written
to Claude after it.

**Claude's readings in this step** (D30, readings f and g; open to correction).
- Lifting a stop on one of the three is itself such a yes: the stop goes on holding until the owner has
  written to Claude. So "My yes stands" will lift the stop on the page at once and count for Claude from the
  owner's next message. The owner sees this with step 5's pictures.
- The suite cannot see who began a turn. Claude Code also begins turns itself (a helper reporting back, a
  scheduled task, a message from another session) and does not say which; this is from Claude Code's own
  documentation as a search gave it back, not from the page opened. The program leaves no time for a
  helper's report, the one such beginning whose form is known here. The rest rests on Claude: a yes to one
  of the three is acted on only in a turn that began with the owner's own message.
- `suite desk` marks what it shows as picked up in the same step. A reading that left no mark would let
  something Claude has read be taken back without a trace.
- Of what the owner keeps and has not sent, Claude is shown the number and nothing else.

**Checks.**
- `unit` (82 new tests): the table of cases for what a press counts for; one place on the desk for an
  answer, a stop and a request; taking back, reading and answering; the record refused when it does not hold
  together; the store's place, its lock and its files; both sides through a stand-in store; `suite desk`
  on the made-up project; the program run as a turn begins, run for real on a scratch folder; the form of
  the wired command.
- Fourteen rules were broken on purpose once, and each was caught by its tests (listed in
  `docs/testing.md`, "The desk"). The four the plan names are among them: a stop counts at once, the rest
  waits for Send, a yes of the three guarded kinds waits for the owner's message, the store refuses a place
  inside the repository.
- `measurement`, through `mlock quiet`, which reported a quiet computer: the program run as a turn begins
  takes 41 ms (median of 20; 82 ms the first time; slowest 193 ms).
- On the real project: `suite desk` shows an empty desk and ends with 0; the wired command, run by hand
  with an empty input, ends with 0, prints nothing and leaves no time.
- The step tier passed at 16:51: privacy, format, lint, types, the fast suite (58 s).

**Not tested.**
- Whether Claude Code runs the wired program in this session. It was wired at 16:46 into a session already
  running; by 16:50 no time had been left, and no message of the owner's had come in between. It is tried
  with their next message (State, "Step 4 or 5").
- What the program is handed when a turn begins in any way but the owner typing. The one form it sets
  apart, a helper's report, is taken from how this session's own record writes such a report; the other
  beginnings are not told apart at all.
- No page writes to the desk yet, so the owner's side was only driven from tests. Two writers at the same
  moment were not raced against each other; the lock is the system's own.
- A desk with hundreds of entries: nothing is ever cleared away yet, and no size was tried.

### 2026-12-31 18:38 — step 4: the text that waits

**What is built.** The record of a text on its way to the hub, the ten conditions worked out from the
records, the Text page of an opening with the owner's yes as its first form, and `suite text` for Claude.
The second trial's text stands as **approved, and waits for the hub: 9 of 10**.

**How it is put together.**
- `src/suite/domain/texts.py` is the record: the lines, each sentence with the word for how it is known and
  the statements it uses, the looks, the points they raised, the owner's yes, the question read again, the
  post. The text itself stays the file it was; the exact text is that file without its last line break, and
  its fingerprint is what a yes, a look and a reading of Claude's each name.
- `src/suite/domain/ready.py` works out the ten conditions and one word for how the text stands, from
  values alone. `src/suite/services/texts.py` gathers those values (the records, where checks stand, the
  looks at the hub, the desk, the list of private strings) and has Claude's two writes: the question read
  again, and the post.
- The pages are handed only what reads: `Standings` tells where checks stand and cannot run one; the owner's
  side of the desk keeps and takes back. What is read from an opening's folder (its records, its files,
  where its checks stand) is kept in mind under one look at the folder.
- `src/suite/views/text.py` holds every word the page says; `src/suite/web/forms.py` reads the form.
- The owner's word is a stop on their desk under the text's name. A new stop takes the place of the earlier
  one; "My yes stands" lifts it.

**Away from the plan's list of files and libraries** (implementation, Claude's to choose):
- `python-multipart` is not added: the one form is read with Python's own library.
- The rules of readiness are their own file, `domain/ready.py`; a text's record is read and written by the
  store of its opening (`store/claimsets.py`), with no `store/texts.py`.
- New for the browser check: `tools/browser.py` drives the Windows browser (open, fill, press, read), with
  the library `websockets` among the development tools. `tools/capture.py` can picture a page in use: it
  starts the program over the real records with an empty desk made for the picture and presses there.

**Found while building.**
- **No look saw the text exactly as it now stands.** After the last reader's look, the word "[argued]" was
  moved from before one sentence to behind it (run log of the second trial, 2026-12-30 16:36; the owner's
  page said so before their yes). The record now holds, for each look, the fingerprint of the text it saw
  (worked out from the kept runs) and, for the two last looks, what changed since. Conditions 6 and 7 show
  as met with that line under them. Without the line they would not count.
- **Every press from a real browser was refused.** The pages told the browser to say nothing of where a
  request came from; a browser then sends the program's own form as coming from nowhere, and the guard
  refuses that. The tests that ask as a browser asks did not see it; the browser check did. The header now
  tells this program, and no other site, where a request came from.
- "Just before posting" is read as within one hour of the question being read again (Claude's reading of
  the process page; one constant).

**Against the sketch** (`docs/design/interface/captures/text.png`): the page follows it part for part. What
differs, all of it waiting to be shown to the owner with step 5's pictures:
- new: the line under conditions 6 and 7 (above);
- new: "A note goes with a choice that stops the post." under the note, because a note sent with "My yes
  stands" would have nowhere to go;
- left out until its step: "and that shows in your list" (step 5), "Note on this line" (step 5), the titles
  of D21 and D19 (the next plan), the other openings' second lines and their order (step 6);
- drawn grey, not built: "This page as it stood when you were asked"; the statements' numbers.

**Checked.**
- 145 new tests in 10 files, and four older files mended with four tests added; the fast suite passes
  whole (1,161 tests).
- 25 critical rules broken in turn, each caught by its tests (`docs/testing.md`, "The text that waits").
- In the Windows browser, on a made-up project: "Take my yes back" with a note; the page, the opening's
  line and `suite text` say it is stopped, and the note is not shown to Claude by that command; "My yes
  stands" undoes it and says from when it counts.
- On the real records: `suite validate` holds together with the three text records; each look's recorded
  fingerprint is that of the text in its kept run; with the hub on and the question read again, the text
  may go (worked out in a test, nothing written).
- Pictures looked at beside the sketch: `docs/screens/text.png` and `docs/screens/text-held.png`. The
  owner's own desk was not touched (its files last changed at 16:48).
- Measured through `mlock quiet` over the real records: the text page answers in 39 ms (median of 15,
  slowest 135 ms); the first page after the program starts takes about 1 s.
- The step tier passed at 18:38: privacy, format, lint, types, the fast suite (84 s). The browser check
  and the served-program checks were run by hand after the last change and passed.

**Not tested.**
- Nothing was posted and the hub was not looked at, so `--question-read` and `--posted` ran on made-up
  records only, and the path from "may go" to a post was not walked.
- The stopped states on the real text are pictured from a made-up desk; the owner's own desk was never
  pressed.
- Two presses at the same moment; a text of hundreds of lines; any browser but Edge; use by keyboard alone
  or with a screen reader.
- Whether the turn-start program runs: it is not live in this session (State).

### 2026-12-31 19:28 — step 5: For you

**What is built.** The page For you, the owner's notes on every built page, and the bar's two new pills
("For you: 1 now · 9 when you like", "Not sent: … · send"). The program now opens on For you.

**How it is put together.**
- `desk/questions.json` is what waits for the owner, in Claude's wording: ten questions (one asked for
  now), four things Claude decided, two that come up later. Its shape is `src/suite/domain/waiting.py`; each
  entry names the entry of the decision log's waiting list it comes from.
- The owner's answer is an entry on their desk under the question's name, with the choice in words; a
  choice that is a yes to a post, to an agent or to a question to another model carries that mark, so the
  desk's own rule makes it wait for their message. Nothing new was needed in the desk for this.
- `src/suite/views/for_you.py` works out each card from the question and the desk, and what a press keeps;
  `src/suite/views/notes.py` names the places a note can be left at. A form names a place by its short name
  only; the pages work out the words and the address to go back to, so a form cannot send the browser
  elsewhere or put words of its own beside a note.
- Six addresses take a form: an answer, a note, Send, Claude's pick for the rest, Clear all, and taking one
  thing back. Each answers with the page that shows what it did.
- `tools/browser.py` can now act inside a named part of a page and open a fold; `tools/capture.py` takes
  every picture on an empty desk made for the picture, and can run Claude's own command on that desk.

**Where the built pages differ from the sketches** (each changed, waiting for a decision): the fourteen
points of `docs/screens/README.md`, asked as one question on For you. The waiting list's first entry was
rewritten to match.

**Checked.**
- 107 new tests in 6 files, four more in two older files, and five older files mended; the fast suite
  passes whole (1,273 tests).
- 11 critical rules broken in turn, each caught by its tests (`docs/testing.md`, "For you"). The check of
  the record against the decision log failed for real before the log's entry was brought up to date.
- In the Windows browser, on a made-up project (`tests/e2e/test_for_you.py`, and the Text page's test run
  again): a choice with a note, a folded question with a yes to another model, a note on something Claude
  decided and on a line of the text, Send; `suite desk` shows a number and nothing else before Send, and
  afterwards each thing, with the yes waiting for the owner's own message; Claude's answer shows on the page;
  a sent note is taken back.
- Pictures taken and looked at: `for-you.png`, `for-you-answered.png`, `for-you-sent.png`, `text-noted.png`
  (and `key.png`, `text.png`, `text-held.png` again, for the bar). The sketches of For you were looked at
  before building.
- The owner's own desk was not touched: its record and its line for Claude last changed at 16:48.
- The program run as a turn begins is live: the time of the owner's message of 18:47 was written.
- Measured through `mlock quiet` (the computer stayed quiet), over the real records with two answers and two
  notes kept: For you answers in 34 ms (median of 15, slowest 194 ms), the Text page in 36 ms (slowest
  227 ms), the key in 25 ms.
- The step tier passed at 19:27: privacy, format, lint, types, the fast suite (90 s).

**Not tested.**
- The owner has not used the pages: whether the questions read well to them, and whether a press does what
  they expect, is not known. Step 10's critic is the first outside look.
- A desk with more than a handful of entries; two browser windows pressing at the same moment; a narrow
  window; any browser but Edge; use by keyboard alone or with a screen reader.
- The built For you was compared with its sketch by eye, from reduced pictures, not point by point; step 9
  sets every page against its sketch.
- A real turn that begins with the desk's line: nothing was sent from the owner's own desk, so Claude has
  not yet read a real entry.

### 2026-12-31 20:29 — step 6: Summary, Statements, one statement, Evidence, Feedback

Built: five pages of an opening, read from its records. The owner can now go from the side bar to an
opening's Summary, through its statements to one statement with its proof, checks and looks, to Evidence
(checks and sources) and to Feedback (points raised, looks that found nothing, colleagues' suggestions).

What was decided in building (Claude's, implementation):

- **Claude's plain-words lines are a record**, `tasks/<opening>/readings.json`: one line for the opening
  (tied to the exact text it was written for), a short name and a line for each statement (tied to the
  statement's wording), a name for each check (tied to its declaration). A line whose tie no longer holds
  is shown with the dashed mark "written for an earlier wording". `suite readings` lists every line with
  whether it fits and ends with 1 while one does not. The real opening's lines were taken from the sketch's
  and fit: 34 of 34.
- **Two stage words are written in the opening's record** (`opening.json`): how it was chosen and how much
  was read. For the opening in hand: "picked with you" and "the whole thread", as the sketch had them and
  as its exploration log records. An opening without them says "not recorded".
- **Who looked and when comes from the log of questions**, read lightly: when, which model, which role.
  What a model printed is never opened by a page.
- **A press that asks Claude for something is a request** kept on the desk: one address for all of them
  (`/requests`), and each page says which it offers as things stand. Evidence offers "Run what is out of
  date" and "Run all again". Neither is a yes to a post, an agent or a question to another model. A page
  still runs nothing.
- **New places for a note:** a statement, a step of its proof, and the page of each new tab.
- **The side bar** puts an opening with a text waiting first and says of the others what their records
  hold.
- The Text page's statement numbers now lead to the statements' pages, by the names every page uses.

Where the built pages differ from the sketches: seven more entries (15 to 21) in `docs/screens/README.md`,
each changed (waiting for a decision) under the one question already on For you; the waiting list and the
question's words are brought up to date with them. What is not built yet on these pages is listed there
with the step that brings it. One thing was built and taken out again to stay with the sketch (a fold on
Evidence showing the passage kept from each source); it stands in that page as a suggestion.

Checks carried out (the plan's decision: `unit`, a line for an earlier wording shown to fail once, the real
opening and the two older ones load):

- Tables of cases on a made-up opening for every view, the presses through the pages, the served pages and
  the forms; the guard that no page can act covers the new pages and the request for checks.
- Shown to fail once: ten rules broken in turn, each caught (the list is in `docs/testing.md`, "An
  opening's pages").
- The real records: every built page of the three real openings answers and says of nothing that it cannot
  be read (`tests/e2e/test_pages.py`).
- Measured on a quiet computer: each built page answers in 0.03 to 0.17 s.
- Pictures of all fifteen states retaken into `docs/screens/`, and looked at.

Not tested: a press on these pages driven through the real browser (step 9); an opening with hundreds of
statements or looks; a failing or out-of-date check in the real records (in the made-up opening only); a
narrow window.

No agent was started, no model was asked, the hub was not looked at, nothing was posted, and the owner's
own desk was not touched.

### 2027-01-01 12:54 — step 7: Ideas

Built: the record of ideas in its first numbered version, and the pages that show it. The owner can now go
from an opening's tab Ideas to the ranked list (the count from ideas found down to candidates, the
candidates in order, those in a text, those set aside with their reason), to the map, to the attempts, and
to a page for each idea. Summary names the first three ideas to work on and says what Claude starts with.

What was decided in building (Claude's, implementation):

- **The record of ideas, version 1** (`tasks/<opening>/ideas.json`). An idea gains the step that made it
  (`made_by`: run and step) and where it stands (`stands`: a candidate or below the line with its rank, or
  set aside with a reason and one line of why). The reasons an idea can be set aside under are the
  record's own list, because how the filter works is not decided (D30, reading e). A picture an idea
  borrowed names the domain it came from; the record lists its runs and the owner's three domains, and none
  was added (D8). The 14 real ideas were converted once and checked against the exploration log: each was
  made by the step the log gives it, and the file is read and written back byte for byte. This settles how
  ideas are stored, open since the first plan.
- **A page never writes the record.** A move in the order, a move of the line and "Bring back" are requests
  on the desk (`idea:<opening>/<id>`), waiting on For you until sent. **A stop is in force from the press**
  (the desk's stop, with the owner's reason) and is lifted at once on the idea's page: it holds back none of
  the three things that need the owner's own message (D30, reading f).
- **The pages show the owner's arrangement at once.** What they asked for and Claude has not answered is
  laid over the record, in the order pressed; a word that no longer fits the record moves nothing. A stopped
  idea shows under Set aside as "Stopped by you".
- **Claude carries a request out with `suite ideas`**: `--above`, `--beneath`, `--candidate`, `--below`,
  `--aside` with `--reason` (and `--add-reason` for a new one) and `--why`, one change at a time; then
  answers the entry on the desk. The why is written in Claude's plain words, never the owner's own.
- **Claude's short name and line for each idea** are in `readings.json` beside the statements', tied to
  the idea's statement as worded. `suite readings` lists them: 48 of 48 lines fit.
- **What step 7 shows of the search and what waits for step 8:** under an idea stand its run, its step and
  the domains its pictures came from. Where the step started, its chain of techniques, the filters
  "Started from" and "Technique", "Start a step from it" and "N steps started from it" need the run's
  record.
- One line of the real record was brought up to date: the next check of R-6 said that posting needed the
  owner's yes, which was given on 2026-12-30; it now says that posting waits for the hub.

A seam, known and left: once Claude has carried a stop out in the record, the owner's stop still holds on
the desk. Lifting it then ends the stop only; "Bring back" is what returns the idea.

Where the built pages differ from the sketches: thirteen more entries (22 to 34) in
`docs/screens/README.md`, each changed (waiting for a decision) under the one question on For you; the
waiting list and the question's words are brought up to date with them (34 in all). Set beside the
sketches, three things were first built otherwise and changed back to the sketch: the attempts' columns
(wide where there are cards), the set-aside cards beside "Reading the columns", and the table of an idea's
statements.

Checks carried out (the plan's decision: `unit`, the order; the count against the record; a moved row; an
idea brought back; a made-up opening of 300 ideas keeps the candidates on top and groups the rest by
reason):

- All five, as tables of cases on a made-up opening, with the record's own rules, the presses through the
  served pages, the forms, the command and the guard that no page can act (`docs/testing.md`, "The ideas
  of an opening").
- Shown to fail once: fifteen rules broken in turn. Two were not caught at first; a case was added for
  each, and all fifteen are caught.
- The real records: Ideas, its map, its attempts and one idea's page answer from them
  (`tests/e2e/test_pages.py`).
- Measured on a quiet computer: the six pages answer in 0.10 to 0.31 s.
- Pictures of all 21 states retaken into `docs/screens/`; the six new ones were set beside their sketches
  and looked at.

Not tested: a press on these pages through the real browser beyond the two pictured (step 9); the page
of hundreds of ideas as a picture (tested in structure and read as words); a record with more than one
run; a narrow window.

The hub was looked at once for this working day (11:45, switched off; written down with `suite hub`), and
not again. No agent was started, no model was asked, nothing was posted, and the owner's own desk was not
touched.

### 2027-01-01 14:43 — step 8: Exploration

Built: a run of the search as a record, and the Exploration page that shows it. From an opening's tab the
owner now sees the search as a tree (each step under the place it started from, with its chain of
techniques, the domains inside the frame collision and the idea it made), four figures, what is untried
(their domains collided from the opening, the ideas steps have started from, the techniques by the levels
of their manual), the run step by step in the log's words, and the question "What is tried next on this
opening?" with a builder for steps of their own. Summary says how far the search went and leads to the
question; the pages of ideas say where each idea's step started and which techniques it chained.

What was decided in building (Claude's, implementation):

- **The run's record** (`tasks/<opening>/exploration/run-<n>.json`, version 1): the run's number and day,
  whether it is going, the log and the section that tells it, and its steps. A step has its start (the
  opening, or an idea), its chain of techniques by the manual's codes, at most two domains, whether it
  borrowed from our own earlier work, the ideas it made, and whether it is in hand. **A domain comes in
  only with a frame collision in the chain** (D29); a step that names one without it is refused.
- **Run 1 was converted once from its log** (14 steps) and is checked against the record of ideas and the
  log at every load. Eight frame collisions are not written in the log: the step borrowed a picture from a
  domain, which by the owner's account of the search is a frame collision. Each is marked in the record as
  Claude's reading and shown so on the page, never as fact. "Written" means that the run's own records name
  the technique for the step: its log, or the record of the idea the step made.
- **The techniques are read from the owner's manual where it lies**, each time the program starts. Its text
  is copied nowhere; the tests use a made-up manual with made-up techniques.
- **The page has no script, so the step being built is in the page's address.** Each technique and domain
  is a link to the next address; "Add this step" is the one press that keeps anything.
- **A built step is one line of the owner's answer** "Steps of my choice" to the page's question, on the
  desk like every other answer: it waits on For you until sent. The question is made from the records each
  time (its choices, what each costs in steps, and Claude's pick), so it is not in `desk/questions.json`.
- **A run that is going** shows on the page with "Pause after this step" and "Stop the run". Both are stops
  on the desk, in force from the press, and are lifted at once: they hold back none of the three things
  that need the owner's own message (D30, reading f). The page never writes a run.
- **Claude's side is `suite steps`**: it lists the runs and says whether each may go on; `--begin` with a
  start, techniques and domains, `--made` or `--made-nothing`, `--rest`, one change at a time. No step
  begins while the owner holds the run, and the command then ends with 1.
- **No technique is set against a domain anywhere** (D29): the page counts collisions of the owner's
  domains with each other and the techniques on their own. No domain was added (D8).

Where the built pages differ from the sketch: ten more entries (35 to 44) in `docs/screens/README.md`,
each changed (waiting for a decision) under the one question on For you. Two entries of step 7 are closed
(22 and 33), so 42 stand; the waiting list and the question's words are brought up to date with them.

Checks carried out (the plan's decision: `unit`, a step that names a domain without a frame collision is
refused, shown to fail once; the tree against the log; the untried collisions against the library; a built
step reaches the desk):

- All four, with the record's other rules, the store, the page as tables of cases on a made-up search, the
  presses through the served page, the forms, Claude's command and the guard that no page can act
  (`docs/testing.md`, "The search on an opening").
- Shown to fail once: seventeen rules broken in turn, each caught.
- The real records: the run holds together with the log and the record of ideas, and the page answers from
  them and from the real manual (`tests/e2e/test_pages.py`).
- The step tier passed at 14:34 (privacy, format, lint, types, the whole fast suite in 159 s), and the
  end-to-end tests of the served pages passed (12, on the real records, with the Windows browser).
- Measured on a quiet computer: Exploration, Summary, Ideas and one idea answer in 0.07 to 0.21 s.
- Pictures: the four new ones were set beside the sketch and looked at, with one look at the two folded
  tables opened.
  All 25 pictures were retaken into `docs/screens/`; Summary and Ideas were looked at again.

Not tested: a press on the page through the real browser; a run going, paused or stopped as a picture
(both step 9); a second run on an opening beyond the record's own rules; the log opening at a step in a
browser other than Edge; a narrow window.

The hub was not looked at again this working day (once, at 11:45, switched off). No agent was started, no
model was asked, nothing was posted, and the owner's own desk was not touched.

### 2027-01-01 16:13 — step 9: every page against its sketch

Built: the states that have not happened, shown from made-up records; what a search of hundreds looks like
on the real pages; the two parts of the key that were missing; the line on Text about a stopped idea; a
check that no link leads nowhere; and the presses of an opening's pages through the real browser.

What was decided in building (Claude's, implementation, unless it says otherwise):

- **An example is an opening that says so.** `opening.json` has a new field, `example`: what of the opening
  is made up, in a sentence or two. Every page of such an opening shows it in a band at its top, as the
  sketch's example pages did. No page has a switch for "example": the band follows the record.
- **The examples are a project of their own** (`tools/examples.py`), made in a temporary folder and served
  on port 8766: the real opening copied six times with one thing changed in each (a run going with a step
  in hand; a text posted; an open point on S3; a file of a check changed; a failing result; 312 ideas and
  steps), and one opening with nothing but its question. The runs, the models' names and the manual are
  linked, never copied. Every copy passes `suite validate`. No new domain is made up (D8), and the made-up
  ideas are named "Made-up idea N".
- **A search of more than 40 steps folds** (`FOLD_FROM`): under each start the six branches that lead to the
  most candidates are drawn and the rest stand behind "Show them"; a branch with steps under it is closed
  below the first level and says how many ideas lie under it and how many are candidates. "Where to start
  next" lists the candidates no step has started from, best first. The table of starting points folds after
  twelve rows, a collision's cell after four steps. The page of today (14 steps) is unchanged.
- **"How the filter works"** shows on Ideas once the ideas set aside are grouped by reason, tagged
  "Proposed". It is Claude's proposal from the sketch, not a decision: the question stays on the waiting
  list.
- **The key** got its two missing parts. "Words of the mathematics on this opening" reads a new list
  `words` in the opening's `readings.json` (the sketch's eleven words, written there once); it reads no
  other record, so it cannot go out of date against one, and the page says it is checked by nobody. "When
  something is wrong" is a table of the three marks as the rows carry them (the same objects, so the key
  cannot drift from the pages), each with where it shows; the wording of "where it shows" was checked
  against the example pages and says only what they were seen to do.
- **Text says when an idea it rests on was stopped**, in a red line at its top, with the statements through
  which it rests on it. The text is not withdrawn by a stop on an idea.
- **Links** (`tests/links.py`): every link reachable from the first page is followed once. An address that
  only differs in what is chosen counts as one kind of address, or the Exploration page would have no end
  of them.
- **The figure of the furthest line** names its first three ideas and counts the rest ("→ 4 ideas more"),
  as the sketch of hundreds drew it. Seen when the built page was set beside that sketch.

What the checks found on the way:

- The picture of the stopped run first showed no reason: the tool had written it into the field of the note
  on the run, which stands above the stop's own field. The browser test found it (Claude's look at the desk
  did not hold the reason). Both now name the stop's own fold.
- One of twenty-one rules broken on purpose was not caught at first (the key spelling a mark out itself);
  its test now compares the very marks.

Against the sketches: seven differences are new (45 to 51 in `docs/screens/README.md`), so 49 stand, all
"changed (waiting for a decision)"; the waiting list and the question's words on For you say 49. What the
sketches drew and is not built is listed there too, each with why.

Checks: the plan tier passed at 16:31 on the final code (the fast suite 115 s, the slow suite 45 s, the
suite as a real program with the browser 218 s, the real records 14 s). It had passed once before, at
16:23; one figure was changed while that run went, so it was run again whole. Twenty-one rules were broken
on purpose in turn and each was caught. Measured on a quiet computer: the Exploration page of 312 steps
answers in 0.7 s (597 KB), Ideas of 312 in 0.3 s. By hand: `suite validate` on each of the seven examples;
every picture retaken (25 of the real pages, 14 of the examples); the first day and the search of hundreds
looked at beside their sketches, and the key's new parts and the stopped run in their own pictures.

Not tested: the examples in a browser other than Edge; a press on an example page (the same pages are
pressed on the made-up opening); a search of thousands; whether the folded tree and the examples read well
to a person, which is what step 10's critic is for.

### 2027-01-01 17:33 — step 10: one fresh critic, then the report

**What was built for it.** A critic that presses needs a way to press without the owner's desk being
touched, and no such way existed. Two tools, both Claude's to design:
- `tools/browser.py` now tells a page as a visitor meets it: every control with a number, the page's words,
  and on request a picture of the whole page as it stands. A press or a fill by number is refused for what
  the page does not show, so a fold is opened first, as a person would.
- `tools/tryout.py` serves the real records on a desk made for the visit and the examples beside them, and
  prints what the visitor left when it is stopped.
- In `tools/capture.py` the desk made for a picture is now called a desk of its own, because a visit uses it
  too.

**The round.** The setup and the brief were written and committed first (`6751459`, 17:04). One critic, as
Opus 5.5, from 17:05 to 17:15: 274,192 tokens. It judged 11 pages and 137 parts (understanding 6, use 6,
worth 7) and did five of the six things. It stopped early, as its brief told it to, when the pressing tool
broke twice on a box of the map of ideas; the key, Ideas by attempt and the seven example states were not
reached. Its own session refused the press of "Take my yes back", so that half of the fifth thing was not
tried. The bar is not met. All of it, with Claude's own look (written before the report was read) and an
answer to each of the 24 points: `docs/testing/critics/interface-built.md`.

**The estimate.** The plan said 300,000 to 600,000 tokens. Before starting, Claude told the owner this was
too low and expected 2 to 5 million. That was wrong: the figure Claude Code reports for a helper does not
grow with each step re-reading its context. What the part done took is below the plan's first figure.

**Two faults found and mended.**
- The pressing tool could not press a link drawn as a shape. Mended; a case presses a box of the made-up
  opening's map, and fails on the tool as it was.
- The program that runs as a turn begins (`tools/turn_line.py`) took the critic's report for the owner
  writing, and noted 17:15 as the time of the owner's last message. Found because the files of the owner's
  desk were compared before and after the round, by their times and sizes only: the file of what is kept and
  sent was untouched, and that note had changed. Nothing was waiting for the owner's message, so no yes was
  made to count. The program now knows how a helper's report begins; three cases failed before the mend.
  Claude did not alter the note (W-8); the owner's next message sets it right.

**Checks.** The browser tool's own test (`tests/e2e/test_browser.py`): its rule about hidden controls was
broken once on purpose and the test failed. The other browser tests that use the tool pass. The plan tier:
passed at 17:33 (fast 110.3 s, slow 54.4 s, the browser and command-line tests 204.6 s).

**Not tested.** What the critic did not reach; the change of the yes, by the critic; a second visitor at
once; the tool on a page that changes under it. What the owner makes of the pages: they have not looked yet.

**Open.** Whether the same critic goes through what it did not reach, and which of its points are built:
both the owner's to say (State).

### 2027-01-02 07:02 — after the round: the owner's yes, and the critic's second part (A)

- **The owner's yes** (06:42) is in the go-aheads table: the critic goes on, the faults are mended, the
  points that are theirs are put on For you. The list an automatic compaction is told to keep
  (`.claude/decisions.json`) named the first plan, finished long ago; it now points at this log's State and
  In flight, at the gate's page and at the two tables of `docs/DECISIONS.md`.
- **The hub** was looked at once (06:48): switched off. Nothing posted.
- **The second part** was set up in the gate's page and committed (`db720eb`) before it started. Claude
  Code no longer held the agent of 2027-01-01, so a fresh one as Opus 5.5 took the same brief and one page
  more. 06:50 to 06:59, 225,185 tokens, 62 uses of its tools; it reached both real pages and all seven
  states, and no press was refused. Of the states it found one plain, five with effort and one not plain
  (a check that fails). It gives no scores, so the round's bar stays not met.
- **Checked from outside:** its report is the only file it made; the owner's desk has the same files, times
  and sizes as before (the mend to `tools/turn_line.py` held: a helper's report was not taken for the
  owner's message); the visit's desk was empty and thrown away.
- **Claude's own look** at the same pages was written into the gate's page before the report was read.
- **Not tested:** as the gate's page lists under "Not tested in the second part".

