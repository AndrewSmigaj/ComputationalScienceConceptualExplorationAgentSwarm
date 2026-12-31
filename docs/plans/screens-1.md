# Plan: the first screens

**State: set aside on 2026-12-31 (D26). Not approved; nothing in it is built.** The owner asked for the whole
interface to be sketched and looked at by UI/UX critics first; that work is in `docs/design/interface.md`.
What follows is the draft as it stood. Written on 2026-12-30 under the
owner's go-ahead of that day, 22:28 (check the idea alone, then draft this plan with sketches). On approval the
run log is `docs/screens-1.md`.

## In a few lines

- **What you would get:** five pages that show where the work stands, built by the suite from its own records
  each time they are asked for. You open them in your browser by double-clicking one file.
- **They only show.** Nothing can be changed, approved or posted from a page. Your yes is still given in the
  conversation.
- **The pictures below are sketches**, drawn by hand with the project's real content of 30 December. You can
  also click through them: open `docs/plans/screens-1/sketches/index.html` from the project folder.
- **No other model and no agent** is used anywhere in this plan.

## The five sketches

### 1. Where everything stands

What needs your word, what waits on something else, each opening in one line, each text on its way out, what
was asked of other models, and what happened lately.

![Sketch 1: where everything stands](screens-1/captures/overview.png)

### 2. One opening

The hub's question (shown as data, in a marked box), our ideas in ranked order with the frame each came from,
every statement with its standing, the checks and the sources opened.

![Sketch 2: one opening](screens-1/captures/opening.png)

### 3. One statement

The statement, everything that holds it and how much each piece covers, its proof in numbered steps, the Lean
file with the compiler's answer, and every look by a critic.

![Sketch 3: one statement](screens-1/captures/statement.png)

### 4. A text before it goes

The page you read before saying yes to a post: the exact text, what it answers, each sentence with how we
know it, what is not checked and what it took. Once you have said yes it shows that, and what it waits for.

![Sketch 4: a text before it goes](screens-1/captures/text.png)

### 5. Decisions

Your standing decisions, your one-time go-aheads with their state, and what waits for you. This is where the
pages for following the development (D20) begin; pages for the design and the architecture come later, built
the same way.

![Sketch 5: decisions](screens-1/captures/decisions.png)

## What approving this plan decides

These are design choices, so they are yours. Each is what I recommend and why; say so if you want one
otherwise, and the rest stands.

1. **These five pages come first.** They cover our own openings, statements, checks and texts (D2 as changed
   on 2026-12-29, D12), the one screen that coordinates the work and the one page you read before a post
   (D21), and the page for decisions (D20). The map of ideas for one opening, the scoreboard of the critics,
   and the hub's tree of directions and list of openings come in later plans.
2. **Pages only show.** A page that could approve or post would be a new way of giving a yes, and a slip of
   the mouse could then post. For now the yes stays in the conversation, where it is recorded.
3. **The word "cited"** is shown for a statement that only reports what an opened source says. The suite now
   words such a statement "idea only", which is true to its rules and reads badly. This was a suggestion of
   mine waiting for your decision; the sketches use it, and step 1 builds it.
4. **Short words on the pages.** "Checks up to date" and "out of date" for what the suite calls fresh and
   stale; "known in part, source opened" for its longer wording. The records keep their own words.
5. **Text from outside is always marked.** What the hub, a source or another model wrote is shown in a
   marked box, as plain text. A link or an instruction inside it is never live.
6. **The suite's name** is not chosen; the pages say "Research suite" until you name it.

## Context

Decisions D12, D20 and D21 ask for screens: ideas tracked and shown, Lean viewable in the owner's own
software, one screen that says where everything stands, one page to read before a text goes, and a page for
decisions. The first plan (`docs/plans/research-suite-1.md`) built everything those screens need and no
screen: the records, the checks, the worked-out standing of each statement, the door to other models and its
ledger. Two hand-in trials then wrote the owner's page by hand, twice. This plan turns what was written by
hand into pages the suite builds.

An earlier draft, `docs/plans/strategy-viewer.md`, drew the hub's tree and its openings. It was never
approved and is set aside by D2 as changed; its panel for our own search returns later as the map of ideas.

## How it is built (Claude's to decide)

- **Pages are files, not a running program.** `suite pages` writes a folder `pages/` of plain HTML from the
  records. Why: everything a page shows is already in the records; a file cannot post or change anything;
  nothing has to be kept running and no port is taken on a computer that other sessions share; it opens with
  a double-click. The folder is rebuilt at the end of every step of work and is not tracked in git.
- **Two new parts, in the layers the suite already has.** `views` works out what each page says, as plain
  typed records with no HTML in them: it sits above `services` and is tested by tables of cases. `pages`
  turns a view into HTML through templates and writes the folder: it is a face, like the command line. If a
  live program is wanted later it serves the same views through the same templates.
- **One new record: a text on its way out.** Today the table "each sentence, and how we know it" is written
  by hand in `trace.md`. It becomes a record (`hand-in/<name>/text.json`: the sentences, the word and the
  statements of each, the state of the text, the go-ahead that covers it), checked by `suite validate`
  against the text and the statements. The two trial texts are converted by hand.
- **Decisions are read from `docs/DECISIONS.md`**, which stays the one place they are written.
- **Templates through Jinja2**, a small and widely used library, added to the suite's environment. Its
  escaping is on for every value, so text from outside cannot become markup. Pages carry no script at all,
  and a line in each page tells the browser to load nothing from outside the folder.
- **Captures.** `tools/capture.py` takes a picture of every page with the Edge browser already on this
  computer (tried for the sketches) into `docs/screens/`, so that the owner and Claude look at the same thing.

## Steps

Each step ends with its check decision carried out, the step tier green, a commit (files added by name), a
push, and the run log ticked. After each of steps 3 to 7 the page is captured and set beside its sketch.

| # | Step | Check decision |
|---|---|---|
| 0 | **Records.** The owner's approval and the six choices above into `docs/DECISIONS.md`; the run log `docs/screens-1.md`; `.claude/testing.json` names it. | `none` (records only). |
| 1 | **The word "cited"** in the rules that work out a statement's standing: a statement whose only evidence is passages kept from opened sources. | `unit` (a table of cases; the real S13, S14 and S15; shown to fail once). |
| 2 | **The frame.** `suite pages`; the layers `views` and `pages` and their place in the layer rule; the shared top of every page (the name, the four links, the hub's state as last asked, when the pages were built); the stylesheet from the sketches; escaping, no script, nothing loaded from outside. | `unit` (a text from outside holding markup and a link comes out as plain text, shown to fail once; no page holds a script; building twice gives the same bytes; the layer rule). |
| 3 | **Decisions page.** A reader for `docs/DECISIONS.md`: standing decisions, go-aheads with their state, the waiting list; each decision opens to its whole entry. | `unit` (a small made-up file; the real file gives 25 decisions and its go-aheads, and a malformed row is reported, not skipped) and `capture (for the owner)`. |
| 4 | **Opening page.** Ideas in ranked order, statements with their standing, checks with their last result and whether they are up to date, sources opened, the hub's question as data. | `unit` (the view on the made-up opening, every case of standing; counts equal `suite status`) and `capture (for the owner)`. |
| 5 | **Statement page**, and the page of one look: evidence and what each piece covers, the typed label beside the worked-out one with a difference marked, the proof, the Lean file with the compiler's recorded answer, each look with the question as sent and the answer as it came (marked as text from outside). | `unit` (the views; a difference between the two labels shows; a private string in a record is refused, as the door already does) and `capture (for the owner)`. |
| 6 | **Text page**, with the new record of a text: the exact text, what it answers, each sentence, who looked, what is not checked, what it took, its state and the go-ahead that covers it. One changed character in the text makes the page say that the yes no longer counts. | `unit` (the record's rules: every statement named exists, every sentence is in the text, a changed text loses its yes; each shown to fail once) and `capture (for the owner)`. |
| 7 | **Overview page.** What needs the owner's word, what waits on something else, the openings, the texts and where each stands, the questions asked by model, what happened lately. | `unit` (the view on made-up records; the sums of questions and tokens equal the ledger) and `capture (for the owner)`. |
| 8 | **Every page against its sketch.** Captures of all pages current in `docs/screens/` beside the sketches; every link on every page leads to a page that was built; the plan tier; the report. | `e2e` (`suite pages` on the made-up project and on the real one; the link check) and `capture (for the owner)`: the owner is the gate. Before the owner looks, Claude goes through a list of yes-or-no faults written in step 2 (a number that differs from the command line, clipped text at two widths, a standing shown by colour alone). No critic agents. |

No question to another model and no agent in any step. Claude's own work only; my estimate is seven working
steps of about the size of a step of the first plan.

## Where every new file goes

```
src/suite/domain/texts.py            the record of a text on its way out, and its rules
src/suite/domain/decisions.py        the shapes read from the decision log
src/suite/store/decisions.py         reading docs/DECISIONS.md
src/suite/store/claimsets.py         (changed) reads hand-in/<name>/text.json
src/suite/views/                     one module a page: overview, opening, statement, look, text, decisions
src/suite/pages/                     build.py (writes the folder), templates/, static/suite.css
src/suite/cli.py                     (changed) the command `suite pages`
tests/views/, tests/pages/           the fast tests, mirroring src/suite/
tests/e2e/test_pages.py              the whole build, and the link check
tests/fixtures/                      a made-up decision log; a text from outside that holds markup
tools/capture.py                     pictures of every page, with the browser on this computer
tasks/<opening>/hand-in/<name>/text.json   the record of each text
pages/                               built by `suite pages`; not tracked
docs/screens/                        the current picture of every page, beside its sketch
docs/plans/screens-1/                the sketches and their pictures (this plan)
docs/screens-1.md                    the run log
docs/testing/reports/screens-1.md    the report
```

## Certainty table

| What | How sure | It rests on | What would raise it |
|---|---|---|---|
| These five pages are what the owner wants first | 70% | D2 as changed, D12, D20, D21; the earlier owner's pages were read and used | The owner's look at the sketches |
| Files in place of a running program are enough for now | 85% | Everything shown is already in the records; nothing on a page needs an answer from the owner | Step 2; the first week of use |
| The design is maintainable and extensible (views with no HTML, pages as one more face) | 85% | It is the shape the command line already has over the services; a later live program reuses views and templates; the layer rule is tested | Step 2, and adding the second page without touching the first |
| Text from outside cannot act or mislead on a page | 90% | Escaping on for every value, no script, nothing loaded from outside, a test with hostile text shown to fail once | Step 2 |
| The decisions page can be read from the decision log as it is written | 80% | Its headings and tables are regular; counted by hand today: 25 decisions, 16 go-aheads | Step 3 on the real file |
| A text's sentences can be kept as a record | 70% | Two traces written by hand have one shape; the record is new | Step 6 on the two trial texts |
| The word "cited" fits the rules without disturbing the other standings | 80% | Three real statements have that one pattern of evidence | Step 1's table of cases |
| Captures work unattended | 90% | The browser took the five sketch pictures today, three times over | Step 3 |
| Jinja2 can be added | 90% | Not in the environment now (looked); the environment is managed by `uv`, which added the present libraries | Step 2 |

## Verification

- `python3 tools/verify.py --tier plan`: the fast suite with the new tests of views and pages, the layer and
  layout rules, the slow suite, the command-line tests with `suite pages` on the made-up project.
- `suite pages` on the real project: every page builds, every link leads to a built page, no page holds a
  script, building twice gives the same bytes.
- Every number on a page equals what the command line gives for the same records.
- The pictures in `docs/screens/` are current, each beside its sketch; the owner looks at them.
- The report `docs/testing/reports/screens-1.md`, with what was not tested.

## Decisions this plan touches

Searched: `docs/DECISIONS.md` (the Decisions list) for screens, viewer, page, frontend, web app, cited.

- **D2** (what the viewer shows first), as changed on 2026-12-29: carried out for our own openings,
  statements and checks. The hub's tree and list stay for a later plan.
- **D12** (ideas tracked and shown; Lean viewable in the frontend): carried out for viewing. Ranking stays as
  the records have it; the shape of `ideas.json` stays a draft and is read unchanged.
- **D20** (a web app to follow the development): begun with the decisions page; the pages for design and
  architecture are not in this plan.
- **D21**, answers 6 and 7 (one screen coordinates; the owner reads every text from one page): carried out
  as pages that show. The yes itself stays in the conversation.
- **D19**, **D24**, **D25**: used, not changed. **D13** (the pause): not touched; no page posts anything.
- The waiting suggestion of a word "cited": **changed (waiting for a decision; approving this plan decides
  it)**.
- The waiting list's "where the pages for following the development belong": answered by choice 1 and
  sketch 5, if approved. The suite's name and how a question to another model gets its yes later: still
  waiting, not needed here.

## Not in this plan

The map of ideas for one opening (the panel for our own search); the critics' scoreboard; the hub's tree of
directions and its list of openings; anything that changes a record from a page; a live program behind the
pages; a layout for a phone; a dark version; pages for the design and the architecture; any question to
another model; any agent; any post.
