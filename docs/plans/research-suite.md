# Plan: the research suite (working name), first part

Status: **the outline of the whole suite** (written 2026-12-29). Part 1 is approved and under way as
`docs/plans/research-suite-1.md`; the later parts here are an outline, each to get its own plan.

It takes the place of `docs/plans/strategy-viewer.md`, a draft that was never approved. What that plan was to show
comes back here in the later parts.

## Context

On 2026-12-29 the owner decided (D13) that the work is, for now, not taking part on the hub but building their own
software suite: a harness, a backend and a frontend. It is to check Claude's logic and ideas with an independent
critic framework and other feedback, let several models brainstorm and check together (mostly Claude Fable,
Opus 5.6 and Sonnet under the owner's Claude Code subscription), give Claude a way to reach tools it has no
harness for yet, and make findings as well supported as possible with Lean, Python and other means. It is to be
maintainable, organised, extensible and above all effective. There is no hurry.

**What exists.** Two proof-of-concept openings (`tasks/184b0b566a05/`, `tasks/475edf736ec8/`), each with a log,
scripts, Lean files, and for the second an `ideas.json` (14 ideas; shape a draft, D12). A process page, a
technique library of 15 entries and one skill (approved, D11). A decision log.

**What is missing, seen in those two runs.**
- Every check was run by Claude alone, and nobody else looked. Two slips in the second run were caught only
  because Claude happened to re-run something (an exponent read at the wrong point; a hand-made number that a
  script later contradicted).
- The trust label on a statement ("Lean", "script", "by hand") is typed by hand. Nothing ties it to a check that
  can be run again, and nothing notices when a file changes after its check.
- A Lean proof was compiled, but whether the Lean statement says what the English sentence says was judged by the
  one who wrote both.
- There is no screen: the owner reads Markdown and JSON.

**Facts found on 2026-12-29, and how each was checked.**

| Fact | Checked by |
|---|---|
| The current models are Fable 5.2 (`claude-fable-5-2`), Opus 5.6 (`claude-opus-5-6`), Sonnet 5.6 (`claude-sonnet-5-6`) and Haiku 5.5 (`claude-haiku-5-5`). Opus 5.6 and Sonnet 5.6 know the world up to October 2026, four months later than Fable. | Anthropic's models page, read today. |
| This computer's Claude Code (2.1.358) is signed in with the owner's plan. | `claude auth status`. |
| One question can be put to a named model with no terminal session (`claude -p --model …`), the answer held to a given JSON shape, with the token count and a cost estimate returned. | Claude Code's documentation and `claude --help`, read today. Not yet tried. |
| The mode of that command that loads nothing of ours (`--bare`) does not use the plan's sign-in; it needs a separate paid key. Under the plan a critic therefore runs in the ordinary mode with our instructions, memory, tools and hooks switched off one by one. | Same documentation. Whether the switches leave a critic that sees nothing of ours is **not yet tested** (step P). |
| `og lean` compiles one of our Lean files offline and says pass or fail with the compiler's errors. | Run on four files of ours (all pass) and on copies broken on purpose (refused, with the compiler's error). |
| `og lean` does not show what a file prints, so "which axioms does this theorem rest on" cannot be read off directly. But an audit written into the file can fail the compile: a short checker passed on both theorems of `Maj3Level.lean` (they rest only on Lean's three standard axioms) and refused a statement left unproved. | Two trial compiles today; the trial file is `tasks/475edf736ec8/lean/trials/Maj3LevelAudit.lean`. |
| The owner's critic and iteration rules (`critic.md`, `iteration.md`) are written for look and wording: a 1-to-10 rubric, side-by-side pictures. On 2026-12-29 the owner said the critics may be designed afresh (D14); what is kept from those pages is fresh critics who see only what they are given, and logged answers. | Both pages re-read today. |
| Free disk: 100 GB on C:, where this folder and the WSL disk live. | `df`. |

## The shape of the whole suite

Seven rules that every part follows:

1. **One core, three ways in.** All logic lives in one library. The command line, the tool server that models
   use, and the web address the frontend talks to are thin faces over it, so they cannot disagree.
2. **Files are the record.** Openings, ideas, claims, evidence and the technique library stay plain JSON and
   Markdown under git, readable without the suite. Whatever happened (a check's result, a question to a model, a
   critic round) is added to a log and never rewritten.
3. **Trust is worked out, never typed.** A claim's label comes from its evidence and the last result of each
   check. A file that changed after its check makes the label "stale" until the check runs again.
4. **Every claim names its evidence, and every piece of evidence has a check that can be run again.**
5. **Models are reached through one door.** A request names the model, why that model, exactly what it will be
   shown, and an estimated cost. It runs only once it has its yes. The answer and the real cost are recorded.
   A critic gets no tools and sees only what its recipe gives it.
6. **Text from outside is data.** The hub, papers and what a model answers are read as data in a fixed shape. A
   command that a model or a stranger suggests is never run by the suite; it can only become a proposed check
   that Claude or the owner writes.
7. **New things plug in.** A new tool, a new model, a new critic role or a new screen is added in one place
   without touching the rest.

The parts:

| Part | What it does | Built in |
|---|---|---|
| Records | Openings, ideas, claims, evidence: shapes, loading, checking the files | Part 1 |
| Checks and tools | Declared tools (Lean compile, scripts with expected results; later a solver, papers, the hub read-only), results logged, staleness | Part 1, more in part 4 |
| Trust | The label of each claim, worked out | Part 1 |
| Frontend | Screens over all of the above | first screens in part 1, more with each part |
| Models | The one door: requests, the yes, the answer, the cost ledger | test in part 1 (step P), built in part 2 |
| Critics | The critic lab: several ways of checking a claim or an idea with several models, each scored on planted errors; objections tracked until a check settles them | Part 2 |
| Search | Several models brainstorm an opening with the owner's operators and frames; ideas tracked, ranked, mapped | Part 3 |
| Tool server | The same tools for any Claude Code session, whichever model runs it | Part 4 |
| Hub, read-only | The tree of directions and the list of openings, from saved views | Part 4 |

## Part 1

Part 1 was approved by the owner on 2026-12-29 as its own plan, `docs/plans/research-suite-1.md`, in a changed
order: the one door to models, the records, the checks, the trust status, the critic lab's first experiment and a
first colleague round come first, with no screen; the screens are part 2, with sketches first. Its steps, file
layout, certainty table and verification are there. Where this page and that plan differ, that plan holds.

## Decisions this plan touches

- **D13** (the suite; participation paused): this plan carries it out.
- **D12** (ideas tracked, ranked and shown; Lean inside the software with screens): steps 3, 4 and 8.
- **D2** (what the viewer shows first: the tree of directions, the list of openings, the panel for our own
  search). **Changed (waiting for a decision):** this plan shows our own openings, claims and checks first and
  moves the hub's tree and list to part 4, because D13 puts the harness first and the hub is switched off.
- **D6** (what a run writes down), **D9** and **D10** (proof of concept; the technique library), **D11** (the
  approved process page is not changed). **D14** (the critics may be designed afresh): the critic lab below.
- **D1**, **D3** to **D5**, **D7**, **D8**: not changed.

## The critic lab (part 2; Claude's design, free to change: D14)

On 2026-12-29 the owner said the critics may be designed afresh and that experiments are welcome. So this part is
built as a lab: several ways of checking, each tried and scored, and the ones that earn their place kept.

**The idea in four lines.**
1. A critic is never asked "is this right?". It is asked for something a machine can settle: a counterexample to
   try, a step restated so that a script or Lean can decide it, a number predicted before it has seen ours, a
   consequence that must hold if the claim is true.
2. The machine is the judge wherever a check can exist. The models find what to check.
3. Every way of checking (a "recipe") is scored on planted errors: copies of our own claims with a known mistake
   put in, mixed unseen among sound ones. That gives each recipe and each model a catch rate, a false-alarm rate
   and a cost.
4. Every real slip we find becomes a planted error for good. The set starts with the two slips of the second run
   and the Lean files broken on purpose.

**Recipes to try first.** Each is one question with no tools, unless it says otherwise.

| Recipe | What the critic is shown | What must come back | Settled by |
|---|---|---|---|
| Blind forecast | the question only, never our answer | its own answer or number, with a short reason | the suite compares the numbers |
| Attack | the claim and its written proof | the weakest step, restated as a statement that can be tested, or a counterexample to try | a script or Lean where one can exist; otherwise it stays an open objection |
| Plain-words reading | one Lean statement and nothing else | what it claims, in plain words | set beside the English claim; a mismatch is an objection |
| Consequences | the claim only | special cases, limits and symmetries that must hold if it is true | scripts |
| Cross-examination | two models, one attacking and one defending, two exchanges | the smallest point they still disagree on, and the check that would settle it | that check |
| Barrier, and too good to be true | an idea, before work goes into it | which known barrier it meets (relativisation, natural proofs, algebrisation, the gap between monotone and general circuits), and what would follow if it worked | Claude and the owner; a hit is filed in the technique library |
| Known already? | the claim and the technique library's index | the nearest entry, or none | filed (D10) |
| Number trace (no model) | the text of a finding | every number in it traced to a value in a checked output file | the suite |

**Which model plays what** is the first experiment. Until it is measured, the strong models (Fable 5.2, Opus 5.6)
do the attacking and Sonnet 5.6 does the reading, as the owner's rule on models says. The experiment runs Attack
and Blind forecast on the planted set with each model and reads off who catches what, for how many tokens.

**Brainstorming together** uses the same lab (part 3): the models first answer unseen by one another, so that
they do not drift to one view, then see each other's ideas and are asked to collide them, not to agree.

**A claim is ready for the owner** when every check passes and none is stale, the number trace is clean, each Lean
statement's plain-words reading matches, and no objection is open. The result is shown with the measured strength
of what looked at it ("three attackers found nothing; on planted errors this setup catches so many of so many"),
so that "no objection" never stands alone.

**When to stop.** A token budget for each claim, set before starting. Stop when two rounds in a row bring no
objection that a check confirms. The owner is the gate.

**Records.** For every question: what was shown, the answer, the tokens, and how each objection ended (confirmed
by a check, refuted by a check, still open). A scoreboard for each recipe and model.

**Cost.** One question with no tools is about 10,000 to 30,000 tokens (an estimate). The first experiment is
about 20 questions, so 200,000 to 600,000 tokens; the first three are measured before the rest are asked for.

**A limit to say plainly.** The three models come from one maker and share blind spots. That is why the machine
is the judge and the models only find what to check. A model from another maker could be asked by hand (the suite
writes the question to a file, the owner pastes the answer back) with no account to wire up: the owner's choice.

## The later parts (an outline; each gets its own plan)

- **Part 2, critics and several models.** The one door for models, the yes for each request, the cost ledger;
  the critic lab above; screens for waiting requests, one claim's objections, and the scoreboard.
- **Part 3, the wider search.** The same opening, operators and frames given to each model unseen by the others;
  then a round where each sees the others' ideas and collides them; every idea keeps which model, operator and
  frame produced it; merging and ranking recorded; the idea map (the panel for our own search, D2).
- **Part 4, more reach.** The tool server, so that a session on any model has the same tools; a solver (its
  install waits for the owner); papers fetched and read with page references, "opened" kept apart from "search
  summary only"; the hub read-only from saved views: the tree of directions and the list of openings (D2).

## The owner's to decide

1. Whether part 1 goes ahead as written, or critics come first as a thin slice (records and checks without
   screens, then the first critic round, screens after).
2. What the first screens show (sketches come in step 8a either way).
3. Nothing on the critics before they are built (D14): the owner sees the first scoreboard and steers from there.
   Recipes the owner would like tried can be added at any time.
4. How a question to another model gets its yes: each one by the owner, as now, or a standing daily allowance
   inside which the suite may ask and above which it waits.
5. The suite's name.
6. Step P, the three-question test: about 15,000 tokens if the switches work as documented, up to about 100,000
   if Claude Code's own instructions still load.
