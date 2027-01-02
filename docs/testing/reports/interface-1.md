# The interface, part 1: plan verification, 2027-01-01 17:33

**Result:** the checks pass; **the critic gate is not met, and its round stopped early.** **Commit verified:**
the code of `2f19967` (the check ran on that tree just before it was committed; this line names the commit
and was added after, a change to this document only). **Run log:** `docs/interface-1.md`.
**Plan:** `docs/plans/interface-1.md`, approved as written on 2026-12-31 (D30).

## What changed

The suite has pages. `python3 tools/devenv.py run suite serve` serves them on this computer only, at
`http://localhost:8767/` (corrected 2027-01-02; see "Found on the way, and mended"), and the program opens
on "For you".

- **Built:** the frame, "For you", the key, and every page of an opening: Summary, Exploration, Ideas
  (ranked, as a map, by attempt, one idea), Statements and one statement, Evidence, Feedback, Text. Every
  other page is grey, "sketched, not built".
- **A page never acts.** It records the owner's word on a desk kept outside the repository. A stop counts
  from the press; everything else waits for "Send"; a yes to a post, an agent or a question to another model
  counts only from the owner's next message to Claude.
- **The records the pages rest on:** a text on its way out with its ten conditions, a run's steps, the ideas
  in their first numbered version, Claude's plain-words readings, and the questions that wait for the owner.
- **States that have not happened** are shown from made-up records
  (`python3 tools/devenv.py run python tools/examples.py`, `http://localhost:8766/`), each page marked
  "Example".
- **Every built page beside its sketch:** `docs/screens/README.md`, with 49 differences, each "changed
  (waiting for a decision)". The owner has not looked at the pages yet.
- **Nothing was posted, no task was taken, no other model was asked.** One agent was used: the critic.

## The check decisions, and how each was carried out

The detail of each step, with what was not tested, is its entry in the run log.

| Step | Decision | Carried out | Result |
|---|---|---|---|
| 0 Records | none | D30, the go-ahead's row, the run log | Done |
| 1 The records, mended | unit; measurement | Tables of cases for "cited" and for a look going out of date, each rule broken once; `suite status` on the real opening | Pass |
| 2 The frame, served | unit; e2e; measurement | Every route; token and origin; hostile text stays text (12 rules broken once); the program started for real and opened by the Windows browser; a page well under half a second | Pass |
| 3 The desk | unit | The lifecycle by a table of cases; the store refuses a place inside the repository (14 rules broken once) | Pass |
| 4 The text that waits | unit; e2e | The ten conditions; a changed text ends the yes (25 rules broken once); "Take my yes back" pressed in the browser and undone | Pass |
| 5 For you | unit; e2e; capture | The forms; a choice and a note kept, sent and picked up in the browser (11 rules broken once); pictures | Pass; the pictures wait for the owner |
| 6 Summary to Feedback | unit | Views by tables of cases; a line for an earlier wording is marked (10 rules broken once); the real openings load | Pass |
| 7 Ideas | unit | The order, the counts, moves, a made-up opening of 300 ideas (15 rules broken once) | Pass |
| 8 Exploration | unit | The tree against the log; a domain without a frame collision refused; a built step reaches the desk (17 rules broken once) | Pass |
| 9 Every page against its sketch | e2e; capture | Every link followed on the real records and the examples; an opening's pages pressed in the browser; 39 pictures beside the sketches (21 rules broken once) | Pass; the differences wait for the owner |
| 10 One fresh critic | critic gate | One critic as Opus 5.5 pressed through 11 built pages | **Not met; the round stopped early** (below) |

## What ran

`python3 tools/verify.py --tier plan`, 17:33: **passed**.

| Check | Result | Took |
|---|---|---|
| privacy | passed | 9.2 s |
| format, lint | passed | 0.3 s |
| types, types of the tools | passed | 1.3 s |
| fast tests | passed | 110.3 s |
| slow tests (the real Lean compiles among them) | passed | 54.4 s |
| command-line and browser tests (`tests/e2e`) | passed | 204.6 s |
| records (`suite validate` on the real openings) | passed | 9.5 s |
| research checks, numbers, sources | passed | 5.5 s |

Before it, by themselves: the browser tool's test, with its rule about hidden controls broken once on purpose
(the test failed) and its case for a drawn link run on the tool as it was (it failed); the three new cases
for the turn's beginning, which failed before the mend.

## The critic gate

`docs/testing/critics/interface-built.md`. The bar, set at the approval: all six things done with no stall,
and understanding, use and worth each 7 of 10 or more.

- **As far as it got:** understanding 6, use 6, worth 7, over 137 parts of 11 pages; five of six things
  done. 274,192 tokens in about ten minutes (the plan said 300,000 to 600,000).
- **It stopped early.** The tool the critic pressed with could not press a link drawn as a shape (a box of
  the map of ideas). Not reached: Ideas by attempt, the key, the seven example states. The tool is mended.
- **One thing was not tried by it:** the change of the yes on the Text page. The permission check of the
  critic's own session refused that press before it reached the page.
- **Its 24 points, each answered:** 8 faults, 9 that are the owner's to decide, 7 polish. The three that
  matter most: codes and marks the owner has to guess (R-4, S7, D30, L1 to L7); things that look pressable
  and do nothing; and the one question asked now on "For you", which cannot be answered from the page.
  None is built.

## After the round (2027-01-02, on the owner's yes of 06:42)

- **The critic went on** through what the round had not reached (one fresh agent as Opus 5.5, 06:50 to
  06:59, 225,185 tokens): Ideas by attempt, the key and the seven example states. 49 parts of two pages
  judged; of the seven states one was plain, five took effort, one (a check fails) was not plain. No scores
  were given, so the bar stays not met. Its 14 points are answered in the gate's page.
- **The faults of both parts are mended** (commit `edc2df4`): fifteen rows in the gate's page under "Mended
  after the round", each with the case that fails without it. Check decision `unit` or `e2e`: carried out;
  each case was seen to fail first, but for three written in one step with their mend. Check decision
  `capture`: every picture taken again, and seventeen pairs before and after in `docs/screens/mended`,
  each looked at by Claude. One thing was not mended and is said so: the statements' own words say "the
  lead's yardstick" where Claude's plain words say "measure".
- **The owner's points** are eleven questions on For you, each with Claude's pick, in step with the waiting
  list (`tests/store/test_waiting.py`). None is built, and no point of polish.
- **What ran:** `python3 tools/verify.py --tier plan`, 08:15, **passed** on `edc2df4`: privacy 15.7 s; format
  and lint 0.4 s; types 2.0 s; fast tests 226.9 s; slow tests 357.9 s; command-line and browser tests
  361.2 s; records 22.9 s; research checks, numbers and sources 12.3 s. Other sessions were busy on the
  computer, so the times are no measure. Before it, the browser tests by themselves failed once, on a new
  case: the first wording of the Summary's mend left "every point was tested" beside an open point. It was
  reworded, and they passed.
- **Not tested after the round:** no critic has seen the mends; the pairs were looked at by Claude alone;
  three mends are in no kept picture (the sentence for a refused third domain, one line on the idea
  "Reading a variable twice", the tile "1 point still open"); the change of the yes on the Text page has
  still not been tried by a critic; another window size, the keyboard alone, another browser.

## Found on the way, and mended

- **The address this report gave did not work on this computer (found 2027-01-02, 10:40, after the
  plan).** It said port 8765. Another program, not of this project, has held that port since before the
  pages were built, so `suite serve` could not start at its default and the address led to that other
  program. Claude had never started the server at its default address; every test serves on a free
  port. The default is now 8767, the program holds its port before it gives an address, and a taken port
  is refused in plain words; three cases failed before the mend. From 2027-01-02 Claude starts the
  server itself (D31).
- **A helper's report was taken for the owner writing.** The program that runs as a turn begins noted the
  time the critic ended as the time of the owner's message. Nothing on the owner's desk was waiting on it,
  and Claude's own rule (W-7) does not rest on that note. The program now knows that beginning; three cases
  failed before the mend.

## Not tested

- The pages that the critic did not reach in its first part (Ideas by attempt, the key, the seven example
  states) were reached on 2027-01-02: see "After the round".
- What the owner makes of the pages: they have not looked yet.
- A browser other than Edge; a narrow window; the keyboard alone; what a pointer shows.
- More than a handful of entries on the desk; two windows pressing at once; a search of thousands; an
  opening with hundreds of statements.
- The post itself: no command of the suite makes it, and the hub has been off at every look.
- The pressing tool on a page that changes under it (the numbers of controls shift when a press adds one).

## Deferred, or seen and not done

- The five parts the sketch drew for a first day, the hub's reply after posting, the key's cases 4 and 5,
  the four controls over a large tree: each listed in `docs/screens/README.md` under "Not built on these
  pages".
- `src/suite/views/pages.py` holds the reading and the pressing of every page and keeps growing.
- The used go-ahead `hand-in-trial-2` still stands in `config/yes.toml`.
- A helper's own permission check can refuse a press the page allows; a round that must try such a press
  needs the owner to allow it for that round.
- No test is flaky or set aside.
