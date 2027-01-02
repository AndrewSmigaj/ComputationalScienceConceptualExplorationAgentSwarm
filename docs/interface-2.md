# Run log: the interface, part 2 — the eleven changes to the built pages

## Read this first

- The plan: `docs/plans/interface-2.md`. The owner said yes to the eleven changes as Claude picked them on
  2027-01-02, 11:53 (D32). The plan is Claude's ordering of that work.
- Where the changes come from: the critic's round on the built pages,
  `docs/testing/critics/interface-built.md` (each point by its number). The questions as the owner saw them,
  each with Claude's pick, are in git at `0927dec`, file `desk/questions.json`.
- The run log of part 1, with everything carried forward from it: `docs/interface-1.md` (its State).
- What binds every step:
  - **No agent, no question to another model, no post, no task taken.** Every earlier yes for an agent or
    for a question is used. The one open go-ahead to post is the second trial's text, unchanged, once the
    hub is back, after one fresh look; the hub is looked at once per working session and never in a loop.
  - **The page of a posted text is not built** until the owner has said yes to its sketch.
  - **A page can never act**, and what a press counts for is unchanged (D30).
  - **The owner's desk is theirs** (W-6 to W-8): presses and pictures use a desk made for them.
  - **The domains are the owner's** (D8). Claude adds none.
  - Each change is shown before and after: `docs/screens/changed/`.
  - Heavy work through `mlock heavy`, a port through `mlock lock`; before a whole run of the suite Claude
    looks at `mlock status` and waits until at most one other heavy job runs.
- Each step ends with its check, the step tier, a commit (files added by name), a push without force, and
  this log ticked.

## State

Started 2027-01-02, 11:53. Steps 0 and 1 are done: the records are written, and the sketch of a posted
text is drawn and asked on For you (`docs/design/interface/captures/text-posted.png`). **Nothing of the
ten changes is built yet;** step 2 (a name beside every number) is next.

The pages are served at `http://localhost:8767/` (D31); Claude started the server at 10:41 in the background
of its session, and it ends with that session.

## In flight

- Nothing is running but the pages' server. Step 2 is next and not started.

## Checklist

- [x] 0. Records: D32, the questions and the waiting list, this log, the settings that name it
- [x] 1. The sketch of a posted text, asked on For you (nothing of it built)
- [ ] 2. A name beside every number
- [ ] 3. Trouble first: the Summary, a statement's word, the changed file
- [ ] 4. One statement: the plain reading first
- [ ] 5. Feedback: a colleague's suggestion in its row
- [ ] 6. For you: a note taken back comes back
- [ ] 7. Exploration: choosing steps
- [ ] 8. Exploration: a run that shows a press
- [ ] 9. Ideas: the third view, as "By stage"
- [ ] 10. The key: a way in from a mark
- [ ] 11. The small things
- [ ] 12. Every changed page against its picture; the plan tier; the report

## Entries

### 2027-01-02 12:03 — steps 0 and 1: the records, and the sketch of a posted text

**The owner's yes** (11:53) is D32 in `docs/DECISIONS.md`, with Claude's five readings. The eleven
questions left `desk/questions.json`, and their entry left the waiting list; one new entry took its place,
"The page of a posted text, as sketched", with one question on For you (asked now, Claude's pick: yes) and
one thing for later (the sketch of a first day). For you now asks two things now and nine when the owner
likes.

**The sketch.** `docs/design/interface/sketches/text-posted.html`, pictured in
`docs/design/interface/captures/text-posted.png`. What it shows is listed in `docs/design/interface.md`
under "Added beside the seventh version". Claude looked at the picture once: the page reads top to bottom
as "posted, nothing waits for you", the text itself is the largest thing on it, and every made-up time is
under the word Example.

**Found on the way.** The sketch builder no longer runs: the record of ideas changed its shape in part 1
(step 7) and the builder's own list of what waits has drifted from the decision log, which it checks
before it writes. Bringing it up to date would have redrawn every approved sketch from today's records.
So the one new page is put together by `docs/design/interface/builder/posted.py` from two sketches as they
were approved (the Text page and the page after a reply); it refuses to write if a piece is not where it
was. The other sketches are untouched.

**Checks.** The sketch's links all lead to a sketch that exists, and its tags balance (counted by a
script). `tests/store/test_waiting.py` and `tests/meta`: passed (the questions and the waiting list are in
step). No code of the suite changed.

**Not tested.** Nobody but Claude has looked at the sketch. The sketch is an example: no text is posted,
so nothing in it has been seen to happen.
