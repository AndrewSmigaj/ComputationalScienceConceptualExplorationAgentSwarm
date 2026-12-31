# Plan: the interface, part 1 — the opening's pages, built, with your word reaching Claude

Status: **approved by the owner as written on 2026-12-31, 15:05 (D30).** The run log is
`docs/interface-1.md`. Written 2026-12-31 under the go-ahead of 13:10 (a sixth version, then this plan).
Below this line the text is as the owner approved it.

**Changed 2026-12-31, 14:36 (D29, go-ahead of 14:11):** the owner said that the Exploration page's table of
every technique against every domain does not fit how the search goes. Exploration and Ideas are drawn again
as the seventh version (`docs/design/interface.md`, "The seventh version"), and choice 1, steps 7 and 8, one
line on the script and two rows of the certainty table are changed to match. Steps 0 to 6 are as first
written.

## In a few lines

- **What gets built:** the pages of one opening as the sketches draw them, Exploration and Ideas in their
  seventh version and the others in their sixth (Summary, Exploration, Ideas,
  Statements, Evidence, Feedback, Text, with one idea and one statement), the page **For you**, and the key.
  Pictures: `docs/design/interface/captures/`.
- **What is new against the sketches:** the pages are served by the suite on this computer, so a choice, a
  note and a stop are kept by the suite and reach Claude. Nothing is copied and pasted any more.
- **What a page can never do:** post on the hub, start an agent, ask another model, or run a check. A page
  records your word; acting on it stays with Claude, in the conversation.
- **The first thing you can use** comes after step 5: the page of the text that waits, where taking your yes
  back holds the post from the moment you press, and For you, where your answers are sent from.

## What approving this plan decides

These are design choices, so they are yours. Each is Claude's recommendation; say which you want otherwise,
and the rest stands.

1. **The sketches are what is built** for these pages: Exploration and Ideas as the seventh version draws
   them (a step is a start, a chain of techniques and, with a frame collision, its domains; the search is a
   tree; ideas are candidates or set aside with a reason), the others as the sixth. It is "changed (waiting
   for a decision)" until you say so; no critic and not you have seen it.
2. **These pages come first.** Decisions, Documents and Today come in the next plan; the hub's pages and the
   method's pages after that. *The other order:* Decisions and Documents first, the opening after.
   Claude's pick is the opening first, because For you already carries every question that waits for you.
3. **What a press counts for.**
   - A press that **stops** something (take a yes back, hold it, pause or stop a run, stop an idea) counts
     from the press.
   - **Everything else** (an answer, a note, a request for new work) waits on For you until you press Send.
   - A **yes to a post, to an agent or to a question to another model** counts when you next write to
     Claude in the conversation, and never while Claude is running alone. Why: these three are the ones
     you guard, and a yes that could arrive with no message of yours is one a slip or a fault could give.
4. **Your own words stay on this computer.** Notes and answers are kept outside the repository, which is
   public. Claude writes each decision into the decision log in plain words, as now.
5. **One fresh critic goes through the built pages at the end** (step 10), pressing the controls, with the
   six tasks of the two looks. One agent, as Opus 5.5: a judgment of design needs a strong model, and Opus
   5.5 did both looks. The two looks at pictures took 222,776 and 266,545 tokens; pressing takes more
   steps, so Claude's estimate is 300,000 to 600,000. That is an estimate and not a limit (D22). Its bar,
   set now: all six tasks done with no stall, and understanding, use and worth each at 7 of 10 or more.
   *Say "no critic" and the rest stands;* then you are the first to try the pages.

## What changes against the sketches

Each row is **changed (waiting for a decision; approving this plan decides it)**.

| In the sketch | Built | Why |
|---|---|---|
| "Copy for Claude", then paste | "Send": it reaches Claude at the start of its next turn | The sketch's way round a part that did not exist |
| A stop is "kept in this browser", with a note saying so | A stop is recorded at once; the note goes | It can now be true |
| Drawn buttons do nothing | Each leaves a request, with the reason asked where the sketch says so; it shows as sent, picked up, answered, and can be taken back | One way for every press |
| Choices and notes live in the browser | Kept by the suite on this computer | Nothing is lost with the browser |
| Every page in the side bar opens | A page not built yet is grey: "sketched, not built" | Honest status |
| EXAMPLE pages (the first day, a run going, after posting, when something is wrong) | Not pages of their own: they are states the real pages take. Shown to you from made-up records, marked EXAMPLE | They were pictures of states |
| "Start one from the hub", "Hand this to Claude" | Not built | Taking part on the hub is paused (D13) |
| Claude's plain-words lines are written by hand for the sketch | A record of the opening; a line written for an earlier wording says so | A reading must not outlive what it reads |

## Context

D26 asked that the interface be sketched in full and looked at by critics before anything is built; D27
asked that decisions and notes be made on the page. Six versions and two looks at the opening's pages later,
what the last look still found is mostly what a still picture cannot show: what a press does. The suite
underneath (records, checks, how far a statement is trusted, the one door to other models) was built in
`docs/plans/research-suite-1.md` and has no screen. `docs/plans/screens-1.md` stays set aside (D26).

Found while drawing, and mended here: five looks of the second trial are not in the record of looks
(step 1); the word "cited" is in the sketches and not in the suite's rules (step 1).

## How it is built (Claude's to decide)

```
faces      cli · web (new): routes, forms, templates; may use views and the desk service, nothing else
views      (new) what each page says, as typed records with no HTML; the suite's ids turned into words
services   as now, plus: the desk (keep, send, take back, pick up, answer) · whether a text may go
domain     as now, plus: a text on its way out · an exploration run's steps · readings · desk entries
ports, adapters   as now, plus the desk's file, outside the repository
```

- **A small program on this computer** (`suite serve`), reachable only from this computer. Tried today:
  the Windows browser opens a page served from the Linux side in 2 seconds.
- **Plain forms.** A press is an ordinary form sent to the suite; the page works with its script switched
  off. The script only opens folds and helps put a step together; the suite checks the step either way.
- **One function says whether a text may go.** The Text page and Claude's step before a post both ask it,
  so the page cannot say one thing and the post do another.
- **Against a press nobody made:** every form carries a token of this run of the program, and a request
  from another site is refused. **Against text from outside:** every value is escaped, nothing loads from
  outside, no script sits in a page, and words from the hub, a source or another model never become a link.
- **The web face cannot act.** The test of the layer rule fails if it imports anything that posts, asks a
  model or runs a check.
- **Claude is told at the start of each turn** that something was sent or stopped (one line; it can never
  hold up what you type), and reads it with `suite desk`.
- **Libraries added:** Starlette, Jinja2, Uvicorn, python-multipart; httpx for the tests. All install into
  the suite's environment (tried today, without installing).
- **The sketches stay as they are**, as the record of the design. Pictures of the built pages go to
  `docs/screens/` and are kept current.

## Steps

Each step ends with its check, the step tier, a commit (files added by name, pushed) and the run log ticked.

| # | Step | Check decision |
|---|---|---|
| 0 | **Records.** The approval and the five choices into `docs/DECISIONS.md`; the run log; `.claude/testing.json` names it. | `none` (records only). |
| 1 | **The records the pages rest on, mended.** Why five looks of the second trial are missing from the record of looks, the cause mended, and the looks added from their kept runs. A look is tied to the wording it saw and goes out of date when the statement changes. The word "cited" in the rules for how a statement stands. | `unit` (a table of cases for "cited" and for a look going out of date, each shown to fail once); `measurement` (`suite validate` and `suite status` on the real opening: S13 to S16 show as looked at). |
| 2 | **The frame, served.** `suite serve`; the layers `views` and `web` in the layer rule; the side bar, the bar and the tabs; the key; pages not built shown grey; the hub's state as last looked at, with the time. | `unit` (every route answers; a form without its token, or from another site, is refused; hostile text stays text: each shown to fail once). `e2e` (started as a real program; the browser opens it). `measurement` (a page in under half a second, through `mlock quiet`). |
| 3 | **The desk.** The record of what you keep, send, stop and take back, kept outside the repository; how each entry stands (kept, sent, picked up, answered, taken back); `suite desk` for Claude; the line at the start of a turn. | `unit` (a table of cases: a stop counts at once, the rest waits for Send, a yes of the three guarded kinds waits for your next message; the store refuses a place inside the repository: each shown to fail once). |
| 4 | **The text that waits.** The record of a text on its way out (its lines, the word for how each is known, its statements, your yes and the exact text it was for); the ten conditions worked out; the Text page; taking the yes back, holding it, and "My yes stands". | `unit` (each condition failing changes the count; a changed text ends the yes; a stop makes "may it go" say no: shown to fail once). `e2e` in the browser (press "Take my yes back": the page, the bar and `suite text` all say it is stopped; "My yes stands" undoes it). |
| 5 | **For you.** What waits for you, as questions with choices and Claude's pick; what is kept; Send; your requests with the way to take one back; a note on any page, line or step. **After this step you can use it.** | `unit` (the lifecycle through the forms). `e2e` in the browser. `capture (for the owner)`. |
| 6 | **Summary, Statements, one statement, Evidence, Feedback.** Read from the records; Claude's plain-words lines as a record of the opening, each tied to what it reads. | `unit` (views by tables of cases on a made-up opening; a line written for an earlier wording is marked: shown to fail once; the real opening and the two older ones load). |
| 7 | **Ideas.** The record of an idea gains the step that made it and where the idea stands: a candidate, kept below the line, or set aside with one line of reason. The record of ideas gets its first version number; the 14 are converted once and checked against the log. (This settles how ideas are stored, left open since the first plan.) The page: the count from ideas found down to candidates; the candidates in order, those in a text, those set aside with their reason; one idea, the map, the attempts. Moving a row, moving the line, bringing an idea back and stopping an idea are requests. | `unit` (the order; the count against the record; a moved row; an idea brought back; a made-up opening of 300 ideas keeps the candidates on top and groups the rest by reason). |
| 8 | **Exploration.** A run's steps as a record: for each step its start (the opening, or an idea already found), its chain of techniques, the domains of its frame collision and the idea it made. Run 1 is converted once from its log and checked against the ideas; a frame collision the log does not write is marked as Claude's reading and never written in as fact. The page: the search as a tree; a step built from a start, techniques and domains; what is untried, as your domains against your domains from one start and as the techniques by level; "what is tried next" as a question, with steps of your choice; pausing and stopping a run as stops. | `unit` (a step that names a domain without a frame collision is refused: shown to fail once; the tree against the log; the untried collisions against the library; a built step reaches the desk). |
| 9 | **Every page against its sketch.** Pictures of every built page in `docs/screens/`, beside the sketch's; every link leads to a built page or says "not built"; the pages pressed through in a browser; the states the sketches drew as EXAMPLE pages, from made-up records. The plan tier. | `e2e`; `capture (for the owner)`, side by side. |
| 10 | **One fresh critic** (choice 5), then the report. | `critic gate (the built opening's pages, pressed; all six tasks with no stall; understanding, use and worth each 7 of 10 or more)`. The owner is the gate. |

## Where the new files go

```
docs/plans/interface-1.md, docs/interface-1.md          this plan; the run log
docs/testing/reports/interface-1.md                     the report
docs/testing/critics/interface-built.md                 the critic gate: setup before the round, result, answers
docs/screens/                                           pictures of every built page, kept current
src/suite/domain/texts.py, explorations.py, readings.py, desk.py     the new records and their rules (pure)
src/suite/store/texts.py, explorations.py, readings.py, desk.py      read and written; the desk outside the repository
src/suite/services/texts.py, desk.py                    whether a text may go; keep, send, take back, pick up, answer
src/suite/views/                                        one module a page, and wording.py (ids into words)
src/suite/web/app.py, security.py, forms.py             the routes; token, origin and headers; the forms
src/suite/web/templates/, static/                       one template a page, shared parts; the style sheet and the small script
tests/domain/, store/, services/, views/, web/          the fast suite, mirroring src/suite/
tests/e2e/                                              the program started for real; the browser presses the controls
tools/capture.py                                        the pictures
tasks/<opening>/hand-in/<name>/text.json                a text on its way out
tasks/<opening>/exploration/run-<n>.json                a run's steps: start, chain, domains, the idea made
tasks/<opening>/ideas.json                              the record of ideas, in its first numbered version
tasks/<opening>/readings.json                           Claude's plain-words lines
desk/questions.json                                     what waits for you, as questions (Claude's wording)
~/.local/state/suite/pnp/desk/                          not in the project: your notes and answers
```

## Certainty table

| What | How sure | It rests on | What would raise it |
|---|---|---|---|
| The built pages look and read as the sketches | 85% | The same style sheet and the same markup, moved into templates; pictures set side by side in step 9 | Step 5's first pictures |
| The sketches are what the owner wants | 60% | Two looks by a critic on the versions before the sixth; nobody has seen the sixth or the seventh | The owner's look; step 10 |
| A step, the tree and the count are the owner's method | 75% | Drawn from their own account (D29), which Claude gave back in words before drawing; Claude had misread the method twice before (the word "lens", the table) | The owner's look at the seventh version; the first real step chosen on the built page |
| A press reaches the suite and Claude | 80% | Plain forms and one file. The line at the start of a turn is the least tried part | Step 3; one real try with the owner |
| A stop cannot be missed before a post | 85% | One function for the page and for the step before a post. The post itself is still made by Claude by hand, so it rests on Claude asking first | Making the post a command of the suite that cannot run otherwise (a later proposal) |
| No page can act | 95% | The web face may import only the views and the desk; the layer rule is a test | Step 2 |
| Text from outside cannot become markup or a link; another site cannot press for you | 90% | Escaping on for every value, nothing loaded from outside, a token and an origin check: common practice, each with a test shown to fail once | Step 2 |
| The Windows browser reaches the program | 95% | Tried today | Step 2's `e2e` |
| The design is maintainable and extensible, with no smells | 80% | Views are pure records tested by tables; the desk is one record with a pure lifecycle; the layering held through three plans | Step 2 looked over before pages are added; the second page added without touching the first |
| The new records fit the real openings | 75% | The text's lines and the run's 14 steps were already worked out for the sketches; the two older openings hold different files | Steps 4, 6 and 8 on the real folders |
| A critic can press real controls | 60% | A helper would drive the browser through scripts; not tried | Claude tries the driving itself in step 9, with no agent |
| Size | — | The sketch builder is about 4,800 lines; this is several working sessions | What each step took, reported as it ends |

## Verification

- `python3 tools/verify.py --tier plan`: the fast suite with the new tests, the layer and layout rules, the
  slow suite, and the browser checks through `mlock heavy`.
- `suite validate` on the three real task folders with the new records.
- In a browser, on the real opening: take the yes back, see `suite text` refuse, undo it; keep a note, send
  it, see it under your requests, see Claude's side pick it up.
- Pictures of every built page beside its sketch, in `docs/screens/`.
- The critic gate's result, if choice 5 stands. The report `docs/testing/reports/interface-1.md`, with
  what was not tested.

## Decisions this plan touches

- **D26**, **D27**: carried out for the first pages. **D20**: the page for decisions is in the next plan.
- **D12**: ideas tracked, ranked and shown (steps 7, 8). Lean shown as the name and result of its check;
  the Lean file itself on a page is not in this plan.
- **D21** (6), (7): the Text page is the one page the owner reads before a text goes (step 4).
- **D19**, **D22**, **D23**, **D24**: used, not changed. No question to another model is in this plan; the
  one agent is choice 5.
- **D28**: "domain" on every page; no page says "lens". **D8**: the domains shown are the owner's.
- **D29**: carried out in steps 7 and 8: a domain comes in only with a frame collision, a step can start
  from an idea already found, and ideas are candidates or set aside with a reason.
- **D13**: nothing here takes part on the hub. **D25**: one question, at the end of Claude's message.
- **The go-ahead of 2026-12-30, 22:28** (post the second trial's text when the hub is back): not changed.
  From step 4 on, taking the yes back on the Text page holds that post.
- **New, if approved:** choices 1 to 5 above, each written into the decision log in step 0.

## Not in this plan

Decisions, Documents, Today; the hub's pages; the method's pages; starting an opening from the hub; a
command of the suite that makes the post; search across an opening; the key beside the page; a phone-sized
layout; running the filter over a search of hundreds (the record and the page are made for it and tried on
made-up records; no run has made that many, and the filter's reasons are proposed on the example page). No task taken, nothing posted, no question to another model.
