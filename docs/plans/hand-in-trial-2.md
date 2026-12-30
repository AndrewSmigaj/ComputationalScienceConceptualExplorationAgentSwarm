# Plan: hand-in trial 2 — the sources, and the reader who has the question

Status: **approved by the owner on 2026-12-30, 14:13**, from Claude's description of it in the conversation
(the go-aheads table of `docs/DECISIONS.md`). Written out here the same hour. The run log is
`docs/hand-in-trial-2.md`. Nothing is posted, no task is taken, no agent is started.

## Context

The first hand-in trial (`docs/testing/reports/hand-in-trial-1.md`) walked one text through the whole path
by hand. Three things it left untried, and the owner's answers after it (D24), are what this plan is for.

- **No source was opened.** The hub's question `b8327bb1efd7` asks for sources for any known value, and the
  text says "no source opened, none cited". The owner left sources to Claude, and Claude found afterwards
  that a paper kept on an open archive can be downloaded and read here with no helper.
- **The reader's look saw the text alone.** What no look caught in trial 1 was that the text compared with
  something the question had not asked for. A reader who has the question could have caught it. The reader
  has no item with a known answer either.
- **No critic has been asked at the setting the owner chose** (Opus 5.5 alone, at Claude's own thinking
  setting, D24).

## What is tried

1. Sources opened by Claude itself and kept as records a machine can hold the quoted words against.
2. A new look, `asker`: the text is read as the one who asked the question would read it.
3. The text of trial 1 brought up to date with what the sources say, through the looks of the process page
   (`docs/process/handing-in.md`), ending with the owner's page.

## Steps

Each step ends with its check, the step tier, a commit (files added by name, pushed) and the run log ticked.

| # | Step | Check decision |
|---|---|---|
| 0 | **Records.** The go-ahead in the table and in `config/yes.toml`; this plan; the run log; the run log named in `.claude/testing.json`. | `none` (records only). |
| 1 | **Source records.** A claim set may hold `references.json`: for each source the work, where and when it was read and by whom, the kept copy (its place under `data/sources/`, which is not tracked, with its fingerprint) and the passages kept, each with its place in the work and its exact words. A piece of evidence from the literature may name its reference and passages. `suite validate` refuses a link to a reference or a passage that is not there. `suite sources <claim set>` holds every kept passage against the kept copy and says for each: found, not found, the copy has changed, or no copy on this computer. Only "not found" and "changed" fail; a copy that is not here is said and does not fail. The `scope` look is shown the passages a claim's evidence names. A small tool takes the text out of a downloaded PDF, kept apart from the download. | `unit`: a file read and written back unchanged; a link to a missing reference or passage refused (shown to fail once); words that are not in the copy reported as not found (shown to fail once); a changed copy reported; the view for `scope` carries the passages and nothing else new. `e2e`: `suite sources` on the made-up opening. |
| 2 | **Find and open the sources.** For the value 2 the question names; for what is known of read-once formulas under restriction (already used in two claims, "no passage was kept"); and the five works the colleague round named (the 2018 report on compositions with majority, Boppana 1989, Dubiner and Zwick, Mossel and O'Donnell, Laplante, Lee and Szegedy). Each paper goes into a new empty folder of its own; its passages are recorded; for each of our claims, where it was looked for and not found is recorded. | `measurement`: how many were looked for, opened, and could not be had directly; every passage confirmed by `suite sources`; how many steps it took. A work that cannot be downloaded directly is listed and not fetched by a helper. |
| 3 | **Claims from the sources.** Each statement the text would cite becomes a claim whose evidence names its reference and passage; the two pieces of evidence without a passage get theirs. If a source states what we found, the claim says so and the technique goes into the library (`docs/techniques/`): a known technique is a result. | `unit` through the records (`suite validate`, `suite status`, `suite sources`); the guard tests that count claims are brought up to date. |
| 4 | **The look `asker`.** A recipe of its own: it is shown the text and the question the text answers, as the hub wrote it, and nothing else of ours. It says what the question asks for, item by item, and for each whether the text answers it (yes, in part, no) with the words; what the text gives that was not asked; then what the reader gives (what the text is taken to claim, places read two ways, what neither the question nor the text explains). An experiment's question names the file that holds what the text answers. One item with a known answer, written down before anything is asked: the first cut of trial 1's text, which compared with the tower and not with the read-once tree, and gave no source. | `unit`: the question is made of the text, the question it answers and the recipe's own words (shown to fail once); it cannot be asked of a text with nothing to answer; no view reads the key. `measurement`: two questions to Opus 5.5, the first cut (is the wrong comparison found?) and trial 1's final text (beside the reader's last look: places read two ways, unexplained terms). The first is measured (tokens, time) and written into the run log; the rest follow. |
| 5 | **The text brought up to date.** Sentences that cite carry the word *cited*; the hub's limit is met by cutting what was not asked; every number keeps its source. Then the looks: `scope` on each cited claim beside its passages and on any claim restated; `attack` on any new argument by hand; `asker` on the exact text; one more look if its points change the text. Every point is tested before anything changes. | `measurement`, and the existing guards (`suite numbers`, `suite validate`, the tracing tests brought up to date). |
| 6 | **The owner's page** for this text, opening with a few plain lines: what the text claims, what Claude would do and why, what could still be wrong (D24). The report. The plan tier. | `capture (for the owner)`. |

## The questions to another model

All to **Opus 5.5 as a critic, at Claude's own thinking setting** (D23, D24), single questions with no
tools, one after another, each through `mlock heavy`, as one background run that stops at the first
question that fails, is declined or is refused. None is asked again by itself and none is reworded to get
past a safeguard. Claude's estimate: 6 to 9 questions, 100,000 to 250,000 tokens. It is an estimate and not
a limit (D22), and a loose one: no critic has been asked at this setting; at the setting below it a
question took 7,400 tokens on average. What each took is reported. The three safeguards of D18 stay.

## Where the new files go

```
docs/plans/hand-in-trial-2.md, docs/hand-in-trial-2.md     this plan; the run log
docs/testing/reports/hand-in-trial-2.md                    the report
src/suite/domain/references.py                             the source records; whether quoted words are in a text (pure)
src/suite/domain/claims.py, claimsets.py                   evidence names its reference and passages; the cross-check
src/suite/store/                                           references.json read and written; the kept copies under data/sources/
src/suite/services/sourcing.py                             every kept passage held against its kept copy
src/suite/critics/asker.py, table.py, subjects.py, views.py   the new look; a text with what it answers; passages in scope's view
src/suite/domain/experiments.py, services/critique.py      an experiment's question names what its text answers
src/suite/cli.py, app.py                                   `suite sources`
tools/papertext.py                                         the text of a downloaded PDF, for the kept copy
tests/domain/, tests/store/, tests/services/, tests/critics/, tests/e2e/   mirroring the above
tasks/475edf736ec8/references.json                         the sources of this opening
tasks/475edf736ec8/hand-in/trial-2/                        text.txt, question.txt, trace.md, page.md
critic-lab/planted/…, critic-lab/keys/README.md            the first cut as an item; its known answer
critic-lab/experiments/hand-in-trial-2*.json               the questions asked
data/sources/<reference>/                                  not tracked: the downloaded paper and its text
```

## Certainty table

| What | How sure | It rests on | What would raise it |
|---|---|---|---|
| The papers can be downloaded and read here without a helper | 85% | One report downloaded from an open archive and its first page read (2026-12-30). Older papers may sit only behind a publisher's wall | Step 2; a work that cannot be had is listed |
| The source records are maintainable and fit the suite | 85% | The evidence shape already has literature evidence with its source and whether it was opened, and claims already list where they were looked for; this adds a typed record beside them and no special case | Step 1 on the two real openings, which hold literature evidence of both kinds |
| Holding quoted words against a copy works on text taken from a PDF | 70% | PDF text carries ligatures and line breaks; unicode folding and collapsing spaces handle the page read in the probe; hyphens at line ends are not handled and such passages are avoided | Step 2, on every passage |
| A critic at Claude's own setting answers, and at a cost near the estimate | 65% | Colleague questions at this setting answered (73,000 and 104,000 tokens written, with far more to read); one earlier run at it thought to the maker's limit four times and was stopped. A critic's question is narrower | Step 4's first question, measured |
| The look `asker` finds a comparison that was not asked for | 60% | It is what a reader holding the question does first; nothing is measured | Step 4 on the first cut |
| The sources change nothing in what the text claims | 50% | Not looked: every claim's "is it known" stands at "not looked". A source may show part of it is known, which would be said | Steps 2 and 3 |
| The text with its citations fits the hub's 2,000 characters | 70% | It stands at 1,994; a cited sentence needs room, and part 3 holds a sentence the question did not ask for | Step 5 |

## Verification

- `python3 tools/verify.py --tier plan`: the fast suite with the new tests, the layer and layout rules, the
  slow suite, the records, the research checks, the numbers, and `suite sources` on every claim set that
  holds references.
- `suite validate` on all claim sets; `suite sources tasks/475edf736ec8`: every passage found in its copy.
- Step 4's two questions read against the known answer written down before; step 5's looks with every
  point tested.
- The report `docs/testing/reports/hand-in-trial-2.md`, with what was not tested.

## Decisions this plan touches

- **D24**: carried out (one model at Claude's own setting; sources opened by Claude; the reader shown the
  question, as an experiment; the page opening with plain lines).
- **D19**, **D21**: used. Answer 3 of D21 (nothing about the literature from memory) is carried out for the
  first time. Answer 4 (two models) was changed by the owner in D24.
- **D22**, **D18**: no limit of Claude's on the questions; the three safeguards stay.
- **D23**, **D17**: Opus 5.5 checks; Fable 5.2, Opus 5.6, Sonnet 5.6 and Sonnet 5.5 are not asked here.
- **D14**: the new look is Claude's design and is tried as an experiment.
- **D13**: nothing posted, no task taken. **D10**: a known technique found in a source goes to the library.
- **D12**, **D20**, **D2**: not touched; the screens are a later plan.

## Not in this plan

Posting anything; taking a task; any agent, so no page-reading helper; a colleague round; a question to any
model but Opus 5.5; the gate that works out what a text still needs; any screen; reviews that go out of date
with the wording; installing anything outside the suite's own environment.
