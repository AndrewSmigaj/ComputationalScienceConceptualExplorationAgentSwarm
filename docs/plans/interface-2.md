# Plan: the interface, part 2 — the eleven changes to the built pages

Status: **the owner said yes to the eleven changes as Claude picked them on 2027-01-02, 11:53 (D32).** The
run log is `docs/interface-2.md`. This page is Claude's ordering of that work; it asks nothing new of the
owner.

## Context

One critic pressed through the built pages in two parts (`docs/testing/critics/interface-built.md`). Its
faults are mended. What was left was the owner's to decide: eleven changes to what a page shows or how it
works, put to them on For you, each with Claude's pick. They said yes to all eleven as picked (D32).

What that is, in short:

- **Ten changes are built**, each shown before and after.
- **One is a sketch first:** the page of a text once it is posted. It is drawn and shown to the owner, and
  built only when they have said yes to the sketch. The other state with no design, an opening's first day,
  is drawn when an opening is next handed over.
- **One small thing stays as it is:** the side bar's shorter name of an opening (short for the width).

Nothing here starts an agent, asks another model, posts or takes a task. No critic looks at the changes
unless the owner asks for one; the owner is the gate, with the pictures.

## The steps

Each step ends with its check, the step tier, a commit (files added by name), a push without force and the
run log ticked. "Before and after" means two pictures of the page in `docs/screens/changed/`, the first
copied from `docs/screens/` before anything is built.

| # | Step | The critic's points | Check decision |
|---|---|---|---|
| 0 | **Records.** D32; the eleven questions leave For you and the waiting list; this plan, its run log, the settings that name it. | — | `none` (records only; the fast suite holds the questions and the waiting list in step) |
| 1 | **The sketch of a posted text**, put to the owner as one question on For you. Nothing of it is built. | 26 | `capture (for the owner)` |
| 2 | **A name beside every number.** A statement, an idea, a check, a decision, a look: the short name stands beside the number on every page and on the boxes of the map. The hub's hashes and the names of files go behind "more". | 1, 18, 20, 23 | `unit` (no number of a record stands on a page without its name; a hash or a file name shows only inside a fold); `capture` before and after |
| 3 | **Trouble first.** With a point open or a check failing or out of date, the Summary names it at its top with what Claude is doing about it, and its last stage is red. A statement whose check fails or is out of date says so in place of its word of trust. An out-of-date check says which file changed and when, and the Text page says that the text is held. | 27, 28, 37, 38 | `unit` (the Summary, a statement's word, the changed file); `e2e` over the three examples of trouble; `capture` |
| 4 | **One statement: the plain reading first.** Claude's reading and what holds the statement come first, the notation folds under them, and the parts (a), (b), (c) are named in words. | 19 | `unit` (the order of the page; a part has a name); `capture` |
| 5 | **Feedback: a colleague's suggestion in its row.** Its first line shows, the rest behind it. | 22 | `unit`; `capture` |
| 6 | **For you: a note taken back comes back** to "Yours to send" with its words, to be changed or removed. | 9 | `unit` (the desk); `e2e` (the press, through the served page); `capture` |
| 7 | **Exploration: choosing steps.** "Steps of my choice" looks choosable and leads to the builder. Frame Collision is marked as the technique that brings domains and does not look chosen before it is. The tree says its marks in words, and our earlier work stands apart from the owner's domains. | 12, 13, 14 | `unit` (what the page says and offers in each state of the builder; the Domain filter); `capture` |
| 8 | **Exploration: a run that shows a press.** After "Pause" or "Stop" the page says "pausing after step 15" or "stopped by you", with the undo where the button was, and says when the step in hand began. At hundreds, "Start from" offers the candidates first, and an opened branch marks its candidate. | 29, 30, 39 | `unit`; `e2e` (a pause and a stop pressed on a desk made for the test); `capture` |
| 9 | **Ideas: the third view, as "By stage".** Its name, one line on what it shows, the ranked list's filters, a fold at the ranked list's size; the filter is kept between the views and on the way back from an idea. On its cards: a statement's chip is a link, the ideas not worked on stand apart from those with no statement yet, a column's count says what it counts, and a card set aside has its mark and "Bring back". | 32, 33, 34 | `unit`; `e2e` (the filter survives a change of view); `capture` |
| 10 | **The key: a way in from a mark.** The key begins with a list of its parts; its words stand in order, with the ones the pages use and it lacked; a mark or a word the key explains opens the key at its line. | 35 | `unit` (every link into the key lands on a place the key has; the words in order); `e2e` (one mark followed); `capture` |
| 11 | **The small things.** For you: a sent row gives its time once, a question's card shows that a note was sent with it, "Take Claude's pick for the rest" says how many, and two of Claude's sentences are said plainly. The funnel shows one tile while "kept" and "candidates" are the same. The links to the examples say that they leave for the examples. "Claude's reading" is explained where it first stands on a page. A run's two counts are said in one way. "1 statement has a point open" and "S3: an open point" lead to the statement. | 10, 11, 15, 21, 24, 30, 38 | `unit` for each that is in what a page says or does; `capture` |
| 12 | **Every changed page against its picture**, the list in `docs/screens/README.md` with each change as "changed (approved, 2027-01-02)", the plan tier, and the report. | — | `capture (for the owner)`; the plan tier |

The order is Claude's: the sketch first, as asked; then the change every look has asked for (names); then
trouble, because the key promises it; then the pages in the order a reader meets them.

## Where the new files go

```
docs/plans/interface-2.md                      this plan
docs/interface-2.md                            the run log
docs/testing/reports/interface-2.md            the report (step 12)
docs/design/interface/builder/posted.py        draws the one new sketch
docs/design/interface/sketches/text-posted.html, captures/text-posted.png
docs/screens/changed/                          each changed page before and after
src/suite/views/, src/suite/web/templates/     the changes, in the files that hold each page now
src/suite/views/names.py                       the short name of a record's number, in one place (step 2)
tests/views/, tests/web/, tests/e2e/           a case for each change, beside the cases of its page
```

No new layer, no new record shape and no script on a page. If a step shows that a record needs a new field
(the time a step began, for step 8), the field is added with a default, so that every record written before
still reads.

## Certainty table

| What | How sure | It rests on | What would raise it |
|---|---|---|---|
| The ten changes are what the owner said yes to | 90% | Each is built from the question as it stood on For you, with its pick (in git at `0927dec`); the choices inside a change are Claude's and are shown before and after | The owner looking at the pairs |
| Names beside numbers can be done in one place, not page by page | 70% | The pages already draw a number through shared parts (`parts.html`, `views/marks.py`); not yet read for every page | Step 2's first hour: a list of every place a number is drawn |
| The Summary can name trouble from what the records already hold | 85% | The examples of trouble exist and the Summary already counts open points and checks | Step 3 over the three examples |
| A press on a run can show at once | 80% | The desk already holds a pause and a stop from the press; the page reads the run's record and not the desk | Step 8's test on a desk made for it |
| The time a step began is in the records | 50% | Not looked at; a step is written when it ends | Step 8; if it is not there, a field with a default |
| The third view can share the ranked list's filters and fold | 80% | Both views read one list of ideas in `views/ideas.py` | Step 9 |
| A mark can lead into the key without a script | 90% | A link to a place on a page needs none; the key's places need names | Step 10 |
| The design stays maintainable: no page grows a second way of doing one thing | 75% | `views/pages.py` is already large and is not split in this plan; each change goes where its page is | Splitting the reading from the pressing, a later plan |
| The sketch of a posted text is what the owner wants | 60% | It follows the approved sketch of the page after a reply, without the reply | Their look at it |

## Verification

- `python3 tools/verify.py --tier plan` at the end: the fast suite, the layer and layout rules, the slow
  suite, the browser tests.
- Every changed page pictured again with `tools/capture.py`, and set beside its picture from before.
- `docs/screens/README.md` lists each change with its status word.
- The report `docs/testing/reports/interface-2.md`, with what was not tested.

## Decisions this plan touches

- **D32**: carried out (the ten built; the sketch drawn and asked; the first day left for later).
- **D26**, **D27**: the changes come from a critic's round, and are shown as pictures before and after.
- **D25**: the owner is asked one thing, the sketch, as one plain question with Claude's pick.
- **D28**, **D29**, **D8**: step 7 shows our earlier work apart from the owner's domains; no domain is added.
- **D30**: what a press counts for is unchanged; step 8 shows a press, it does not change when it counts.
- **D21**: the sketch of a posted text says that a correction needs the owner's yes each time.
- **D31**: Claude starts the pages' server for the owner to look.
- **D13**, **D22**: not changed. No agent, no question to another model, no post.

## Not in this plan

The page of a posted text, built (it waits for the owner's word on the sketch). The sketch of a first day.
Any critic. The 49 differences between the built pages and the sketches (still asked on For you). Pages the
first plan did not build. Splitting `views/pages.py`.
