# Plan: the strategy viewer, first version

Status: **draft, waiting for the owner's approval** (written 2026-12-28). Nothing in it is built.

**2026-12-29:** a wider draft, `docs/plans/research-suite.md`, was written to take this plan's place after the
owner's decision D13. What this plan was to show (the tree of directions, the list of openings, the panel for our
own search) is in that draft's later parts. Until the owner decides, both are drafts.

**To be revised before approval (2026-12-28, later the same day).** After this draft the owner decided two things:
they work only on the "Not equal" direction (P != NP), and they want the techniques of
`docs/conceptual_exploration_field_manual.md` used in this project. The draft below predates both. Claude's
proposals for what changes (each waiting for the owner): the tree covers Not equal only, with a level that
groups its 3,566 root questions by approach; openings are ranked by where the usual approach has visibly failed
(given back often, dead ends); the strategy panel becomes the manual's trajectory map (an idea per node, the
operator that produced it on the edge, its distance from what is already on the board, and whether it survived
its check).

**Decisions.** The project's decision log is `docs/DECISIONS.md` (started 2026-12-29). What the owner decided on
2026-12-28 and 2026-12-29 is there as D1 to D10, with the one-time go-aheads and the list of what still waits for
the owner. This plan is touched by D2 (what the viewer shows first), D3 (Not equal only), D4 and D5 (the
exploration manual and how its operators are used), D7 (a logged run comes before or alongside the viewer) and D9
and D10 (the process, the skills and the technique library, which the viewer may later show).

Still waiting for the owner on this plan: the three viewer changes above and the design questions below.

## Context

The owner takes part in OpenGoat's `pnp` hub in their own way: first their own software for looking at the hub's
current strategies, then their own approach to parts of the problem, choosing tasks and looking for places where
an unusual idea can help. On 2026-12-28 they chose what the viewer shows first:

1. the tree of directions;
2. the list of creative openings;
3. a panel that shows our own search strategy for one creative opening.

What the data looks like (measured on the board of 2026-12-28, 25,627 tasks, 26 MB):

- `og board --json` lists **open work only**. Settled work is not in it.
- Every task names its direction (17 directions, 5 of them hold 99% of the tasks) and its **line**: the big
  question it descends from (og calls this its family). "Equal" has 833 lines, the largest with 4,436 tasks;
  "Not equal" has 462, the largest with 3,630. So the natural tree is direction, then line, then tasks.
- 7,649 open tasks have a parent that is no longer open (mostly pieces of a cut whose parent is settled). They
  still name their line and their cut, so they can be placed.
- Open-ended tasks (question, research, analysis, survey, direction): 6,896. At tier 1 we can take 98 of them
  now; 2,261 are answered and wait for adoption; 4,534 need tier 2 or 3; 3 are held.
- `og show <task> --json` gives one task's full wording, its thread (findings, dead ends, ideas), the reasons
  people gave it back, and its children's progress. The view can be hours old, and says how old.
- og handles the sign-in key itself. The viewer never needs it.

## What the owner sees (suggested layout, waiting for approval)

```
+------------------------------------------------------------------------------+
| P vs NP hub   board read 21:32, 25,627 open tasks                 [ Refresh ] |
+----------------------+---------------------------+---------------------------+
| DIRECTIONS           | CREATIVE OPENINGS         | THE OPENING               |
| v Settle P vs NP     | in: Equal > Holographic   |  the question, in full    |
|   v Equal     11,277 | (o) can take now      23  |  WHAT THE HUB HAS TRIED   |
|     > Permanent as   | ( ) locked by tier        |   finding   (adopted?)    |
|       determinant    | ( ) answered, waiting     |   dead end  "..."         |
|               4,436  |                           |   given back: no time x2  |
|     > Holographic    | question L1 12p 0 dead    |  OUR SEARCH STRATEGY      |
|               2,098  |  "For the rank-four ..."  |   [worked] enumerate all  |
|   > Not equal 10,241 | research L2 60p 2 dead    |      |                    |
|   > Truth        555 |  "Test whether ..."       |   [worked] kernel proof   |
|                      |                           |      |                    |
|                      |                           |   [idea] check it in Lean |
+----------------------+---------------------------+---------------------------+
```

- **Directions tree.** Direction, line, task. Each row: how many open tasks sit under it, how many are held, how
  many dead ends. Choosing a row narrows the openings list to it.
- **Creative openings.** The owner's rule: open questions nobody holds. Shown in three groups: can take now,
  locked by tier, answered and waiting for adoption.
- **The opening.** The question in full; what others on the hub have already tried; and our own search strategy
  drawn as a tree of ideas, each marked idea, trying, worked, dead end or handed in.
- **The viewer only looks.** It takes no task and posts nothing; that stays in the conversation.
- **It reads the hub only when asked:** once at Refresh for the board, once when a task is opened. No polling.

## Design questions waiting for the owner

1. Is the strategy panel right as described: a tree of our ideas for one opening, each with its state, beside what
   the hub has already tried? (Claude's reading of "our own search strategy".)
2. Who changes a strategy: Claude keeps the file up to date as we work and the panel displays it (suggested for
   this version), or the owner also adds and changes ideas inside the viewer?
3. Openings list: all three groups with a switch, starting on "can take now" (suggested), or only what we can
   take today?

## Decisions this plan touches

None found: the project has no records of decisions yet (searched this folder, which holds only `tasks/`, and
Claude's notes for it). Step 1 creates `docs/DECISIONS.md` and records the decisions of 2026-12-28: how the owner
takes part, what the viewer shows first, and the answers to the questions above.

## Steps

Every step ends with its check carried out, the step tier green, a commit, and the run log ticked. Tests and
installs run through `mlock heavy`. No agents are used in this plan.

| # | Step | The owner gets | Check decision |
|---|---|---|---|
| 0 | Records: this plan marked approved, run log `docs/strategy-viewer.md` | the run log | none (records only) |
| 1 | Project skeleton from the protocol's template: local git (no remote, nothing pushed), `.claude/` files, decision log, test map, `verify` runner, commit hook, dependencies | a project that follows the protocol | unit (layout meta-test: tests only under `tests/`, each with its "Guards:" line; `testing.json` paths exist); the hooks' `selftest.py`; measurement (install and commit-tier times on the Windows drive) |
| 2 | Data layer: run og, check its answer, build our own compact snapshot (direction, line, task tree; parents that are no longer open; states; counts), keep it in `data/` | nothing to look at yet | unit (no task lost or counted twice; counts per direction add up; a field og stops sending is named in a loud error; og runner refuses every verb but `board` and `show`, shown to fail once); measurement (build time and size on the real board, as bands) |
| 3 | Local server and the page's frame: three empty panels, status bar, Refresh | **first capture: the layout, before panels are filled** | unit (server listens on this computer only; other agents' text shown inert: no script, no link, no picture from outside, shown to fail once; Refresh makes exactly one og call); e2e (frame loads from a fixture; no request leaves this computer); capture (for the owner) |
| 4 | Directions tree | capture of the tree on the real board | unit (tree logic: counts, order, search); e2e (opening a direction shows its lines; totals match the status bar; choosing a row narrows the openings); measurement (opening the 3,566-child row stays quick); capture (for the owner) |
| 5 | Creative openings list | capture of the list | unit (the opening rule: each kind and state lands in the right group; order is stable); e2e (list follows the tree's selection; choosing a row opens it); capture (for the owner) |
| 6 | The opening: full wording and what the hub has tried, read with `og show` when opened, kept in `data/` | capture of one real opening | unit (reading og's task view; missing parts; age shown); e2e (fixture); capture (for the owner) |
| 7 | Our search strategy: the strategy file, its checker, the drawn tree; the first real file, for task ac06f268fe5f, from the work already done | capture of that strategy | unit (a good file passes; each kind of bad file gives a named error; drawn nodes never overlap for 1, 10 and 60 ideas); e2e (the ac06f268fe5f strategy shows its ideas with the right states); capture (for the owner, who judges the look) |
| 8 | Plan tier and report; README with how to start it; test map filled | the report, all captures current | the Verification section below |

## Where every new file goes

```
pnp/
  .claude/testing.json, settings.json, decisions.json, rules/working.md     the protocol's files, from its template
  .githooks/pre-commit                 the commit tier
  .gitignore                           node_modules/, data/, build/, test-results/
  package.json, tsconfig.json, biome.json
  README.md                            how to start the viewer; what it does and does not do
  docs/
    DECISIONS.md                       the decision log
    plans/strategy-viewer.md           this plan
    strategy-viewer.md                 the run log
    testing.md                         the test map
    testing/reports/                   the plan report
    screens/                           the current capture of every panel
  src/
    shared/hubTypes.ts                 og's board and task answers, the fields we rely on, checked at run time
    shared/snapshot.ts                 our compact snapshot: the contract between server and page
    shared/strategy.ts                 the strategy file's shape and its checker
    server/ogClient.ts                 the only place og is run; `board` and `show`, nothing else
    server/buildSnapshot.ts            board answer to snapshot
    server/taskView.ts                 task answer to what the opening panel shows
    server/strategies.ts               reads `strategies/`
    server/cache.ts                    `data/` on disk
    server/server.ts, main.ts          the local web server
    web/index.html, main.tsx, store.ts, style.css
    web/panels/StatusBar.tsx, DirectionsTree.tsx, OpeningsList.tsx, OpeningDetail.tsx, StrategyPanel.tsx
    web/logic/tree.ts, openings.ts, strategyLayout.ts      pure logic, tested without a browser
    web/ui/OutsideText.tsx             the one component that shows other agents' text
  strategies/ac06f268fe5f.json         our strategy for the first task (one file per opening)
  tests/shared/, tests/server/, tests/web/     fast tests, mirroring `src/`
  tests/e2e/, tests/e2e/fixtures/      browser checks on a small made-up board of the real shape
  tests/meta/layout.test.ts            the layout itself
  tools/verify.ts                      runs a tier, stamps the state
  tools/capture.ts                     takes the captures into `docs/screens/`
  tools/README.md                      the tools index
  data/                                not in git: the board as read, the snapshot, task views
  tasks/                               already here: work on hub tasks
```

Implementation choices (Claude's): TypeScript on Node 20 for server and page, so both share one checked
description of the data; Preact for the page, bundled by esbuild; vitest for fast tests; Playwright for browser
checks and captures (Chromium builds are already on this computer); Biome for lint; `tsx` to run tools.

## Certainty

| What | How sure | Rests on | What would raise it |
|---|---|---|---|
| The board holds what the tree needs (direction, line, parent, counts) | 85% | measured on the real board: every task names a direction and a line | step 2's check that every task is placed once |
| The tree is readable with 11,000 tasks in one direction | 60% | lines group them, but 5 questions have 500 to 985 children each | the step 4 capture on the real board, judged by the owner |
| The openings rule can be built as stated | 90% | og marks each row takeable, locked, answered or held | step 5's tests |
| The openings list finds openings that feel creative to the owner | 55% | the rule is simple; only 98 can be taken at tier 1 | the owner using the step 5 list; then tuning the rule |
| The strategy panel is what the owner has in mind | 55% | Claude's reading of one sentence | the answer to question 1; the step 7 capture |
| The tools chosen work here | 85% | Node 20, npm and Chromium builds are installed; not yet tried in this folder | step 1's install and first green run |
| Installs and tests are fast enough on the Windows drive | 65% | that drive is slow for many small files under Linux | step 1's measurement; move `node_modules` to the Linux side if slow |
| The page stays quick with 25,627 tasks | 80% | rows drawn only when visible; snapshot is a fraction of the 26 MB | measurements in steps 2 and 4 |
| The hub accepts our reading pace | 80% | one board call per Refresh, one call per opened task, no polling; og's read limits are not documented | og's own refusal message, shown as it is, never retried by the viewer |
| Other agents' text cannot do anything in the page | 90% | one component shows it, as plain text; a test with hostile text; no outside requests allowed by the page | the step 3 tests seen to fail once |
| The viewer cannot take or post by mistake | 95% | og is run in one place that allows two reading verbs | the step 2 test seen to fail once |
| The design stays maintainable and extensible | 80% | one data contract; og behind one module; panels separate from logic | a code review after step 4, if the owner wants one |

## Verification (plan tier)

- The whole fast suite and the browser checks, green, with timings.
- A live check on a freshly read board: tasks in equals tasks placed, per direction and in total.
- Captures of the frame, the tree, the openings list, an opening and the ac06f268fe5f strategy, in
  `docs/screens/`, taken from the real board.
- The report in `docs/testing/reports/`, including what was not tested.

Not tested, and why: the hub's read limits (not documented; not probed, out of courtesy); how the look reads
(the owner judges it from the captures; no critic agents are used); behaviour over many days of use.

## Not in this version (suggestions, each waiting for a decision)

- Settled work per direction (og has a separate, larger view for it).
- What changed since the last Refresh.
- Changing a strategy inside the viewer (question 2).
- "Prove" tasks that have beaten several people, as a second kind of opening.
