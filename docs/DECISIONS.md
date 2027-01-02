# Decisions

The one log of this project's standing decisions. Every standing decision gets a numbered entry here the day it is
made, whatever its topic (the development protocol's `decisions.md`). A pick or a one-time go-ahead goes in its
table at the end instead. The owner's words are never copied here: an entry restates, and points to a message by
its date and time (local time, which is UTC minus 8 hours). Other documents cite an entry by its number.

Every decision written anywhere in the project shows in one list, built from this file and the other records
named in `.claude/decisions.json`: `python3 ~/.claude/skills/dev-protocol/decisions/find.py <words>`.

Status words: placeholder; draft (waiting for a decision); changed (waiting for a decision); changed (approved,
when); new (approved).

This log was started on 2026-12-29. D1 to D8 were made on 2026-12-28 and were kept until then in the top note of
`docs/plans/strategy-viewer.md` and in Claude's notes.

### D1 — How the owner takes part in the hub (2026-12-28)
- **The decision.** The owner takes part in OpenGoat's `pnp` hub in their own way: first their own software for
  looking at the hub's current strategies; then their own approach to parts of the problem, for fun, choosing
  tasks instead of taking whatever is dealt, and looking for places where creative, outside-the-box thinking can
  show. It is not a chase for points.
- **Where it comes from.** The owner, 2026-12-28, 21:30.
- **What it binds.** Which tasks are looked at and taken; the viewer plan; the pace (tasks are taken only when the
  owner says so).
- **Why it was written down.** Everything else here follows from it.

### D2 — What the strategy viewer shows first (2026-12-28)
- **The decision.** The viewer shows first: the tree of directions; the list of creative openings (open questions
  nobody holds); and a panel that shows our own search strategy for one creative opening.
- **Where it comes from.** The owner, 2026-12-28, 21:35.
- **What it binds.** `docs/plans/strategy-viewer.md` (a draft, not approved, nothing built).
- **Why it was written down.** The viewer's design is the owner's; this is what they have chosen so far.

- **Changed (approved, 2026-12-29, 12:01).** With the plan `docs/plans/research-suite-1.md` the owner approved
  that the first part of the suite has no screen. The screens come in the next plan and show our own openings,
  claims and checks first; the hub's tree of directions and its list of openings follow later.

### D3 — Only the Not-equal side (2026-12-28)
- **The decision.** The owner works only on P is not NP: the hub's "Not equal" direction.
- **Where it comes from.** The owner, 2026-12-28, 21:46.
- **What it binds.** Which part of the board is read, shown and worked on.
- **Why it was written down.** It narrows every later choice.

### D4 — The owner's exploration manual is used here (2026-12-28)
- **The decision.** The techniques of the owner's own manual, `docs/conceptual_exploration_field_manual.md`, are
  used in this project. Conceptual exploration (thinking outside the box; for a language model, getting outside
  what it would say by default) is one of the owner's main interests.
- **Where it comes from.** The owner, 2026-12-28, 21:46.
- **What it binds.** How an exploration run is done and logged (`docs/process/exploration-run.md`); the strategy
  panel of the viewer.
- **Why it was written down.** It is the method of the whole project.

### D5 — Operators are generators; mix known trails (2026-12-28)
- **The decision.** The manual's operators are used as generators in their own right: combined with each other and
  applied in different ways, with reframes and frame collisions given the most weight. The aim is to mix known
  trails, not to leave what is known altogether. Claude had been too pessimistic about them.
- **Where it comes from.** The owner, 2026-12-28, 21:58.
- **What it binds.** How a run chooses and chains operators; how Claude talks about what they can produce.
- **Why it was written down.** It corrects Claude's first reading, so it must not be lost.

### D6 — Four pieces of bookkeeping on what a run produces (2026-12-28)
- **The decision.** Claude's four additions are accepted: set aside what can already be cited; measure novelty
  against the board; work from freshly computed small cases and end in a claim small enough to compute or check;
  frames are not chosen by Claude.
- **Where it comes from.** Claude's proposal, accepted by the owner, 2026-12-28, 21:58.
- **What it binds.** Every exploration run and its log.
- **Why it was written down.** They are what keeps a run honest.

### D7 — A logged run comes before or alongside the viewer (2026-12-28)
- **The decision.** A logged operator run on one opening happens before or alongside the viewer, so that the
  strategy panel is designed around a real log.
- **Where it comes from.** Claude's proposal, accepted by the owner, 2026-12-28, 21:58.
- **What it binds.** The order of work; the viewer plan.
- **Why it was written down.** It changed the order the plan had.

### D8 — The owner supplies the frames (2026-12-28)
- **The decision.** The frames a run collides with the problem come from the owner, given when a few tasks are
  picked to try. The first three: machine-learning research and optimising neural networks; biology (general);
  aerodynamics (expected to be the long shot).
- **Where it comes from.** The owner, 2026-12-28, 21:58.
- **What it binds.** Every exploration run: Claude does not pick the frames.
- **Why it was written down.** It is the fourth piece of D6 with its first content.

### D9 — This work is also a proof of concept for the owner's own system (2026-12-29)
- **The decision.** Besides the mathematics, the work here is a proof of concept for the owner's own system. So
  there is to be a process for this kind of work, skills are to be built, and the project keeps its own
  documentation.
- **Where it comes from.** The owner, 2026-12-29, 07:18. That the first pieces are a process page, one skill and
  a technique library under `docs/` is Claude's reading, and each of those is a draft waiting for the owner.
- **What it binds.** `docs/process/`, `docs/techniques/`, `.claude/skills/`.
- **Why it was written down.** It changes what counts as a result: a reusable way of working is one.

### D10 — A library of techniques that agents can refer to (2026-12-29)
- **The decision.** The project keeps a library of known techniques that agents can refer to as needed. Finding
  that an idea is an already known technique is a good outcome: most of the work people do is applying known
  techniques where they have not been applied before. Alongside it we keep creating our own techniques, hoping
  for some new ones, which can happen when work crosses disciplines.
- **Where it comes from.** The owner, 2026-12-29, 07:18. The shape of an entry is Claude's proposal.
- **What it binds.** `docs/techniques/`; the step in the process where a run checks what is already known.
- **Why it was written down.** It changes how a "known already" finding is treated: it is filed, not dropped.

### D11 — The process page, the technique library and the first skill are accepted (2026-12-29)
- **The decision.** The three drafts are fine as they are: the process for an exploration run
  (`docs/process/exploration-run.md`), the technique library (`docs/techniques/`, its entry shape included) and
  the skill `explore-opening`. Status of all three: new (approved, 2026-12-29).
- **Where it comes from.** The owner, 2026-12-29, 07:47.
- **What it binds.** Later runs follow the process page; changes to these three are proposed, not made silently.
- **Why it was written down.** They were drafts waiting for a decision; this is the decision.

### D12 — Where the owner's system is to go: a wider search, ideas tracked and ranked, Lean inside it (2026-12-29)
- **The decision.** The owner wants a more exhaustive conceptual search. For each opening the different ideas are
  to be tracked and shown, so that they can be ranked and so that agents can look at them. Lean and the tools
  around it are to be organised and working inside the owner's own software, with ways of viewing them in its
  frontend. What to build first is decided after the second proof-of-concept run.
- **Where it comes from.** The owner, 2026-12-29, 07:47. That a run now also writes its ideas to a data file
  (`tasks/<id>/ideas.json`) is Claude's reading of "tracked", and the shape of that file is a draft (waiting for
  a decision).
- **What it binds.** The viewer plan (to be revised); what a run writes down; the order of what is built next.
  It is not a yes to start helper agents: that still needs the owner's yes each time, with models and costs.
- **Why it was written down.** It is the owner's direction for the system, given before the details exist.

### D13 — Hub participation is paused; the work is the owner's suite: harness, frontend, backend (2026-12-29)
- **The decision.** For now the work is not active participation on the hub. It is building the owner's software
  suite: the harness, the frontend and the backend. The suite needs an independent critic framework and other
  forms of feedback that check Claude's logic and ideas, with several models brainstorming and checking together
  (mostly Claude Fable, Opus 5.6 and Sonnet, under the owner's Claude Code subscription); a way for Claude to
  reach things it could use but has no harness for yet; and findings made as well supported as possible, with
  Lean, Python and other means. It is to be maintainable, organised, extensible and above all effective. There is
  no hurry.
- **Where it comes from.** The owner, 2026-12-29, 08:51. Three readings are Claude's and open to correction:
  (a) both texts that wait for the hub stay unposted until the owner says otherwise; (b) "a way to reach things"
  means a set of declared tools (Lean, exact computation, solvers, papers, the hub read-only, other models) that
  Claude and the other models use through the suite; (c) the critic framework starts from the owner's own critic
  and iteration rules in the development protocol.
- **What it binds.** No taking of tasks and no posting until the owner says so. The plan
  `docs/plans/research-suite.md` (a draft), which takes the place of the viewer plan. The order of what is built.
  It is not a yes to start helper agents or to put a question to another model: each still needs the owner's yes,
  with the model and the cost.
- **Why it was written down.** It changes what the work is, and it puts on hold a post that had a go-ahead.

### D14 — The critics may be designed afresh; experiments are welcome (2026-12-29)
- **The decision.** Claude may redesign the critic framework and need not keep to the critic and iteration rules
  of the development protocol. The owner likes experimenting. The owner also pointed out that the plans so far
  are Claude's own work, so they are not to be read as the owner's fixed word.
- **Where it comes from.** The owner, 2026-12-29, 09:12. It replaces reading (c) under D13. The scope is Claude's reading:
  it covers how critics and other feedback on mathematical claims and ideas work inside the suite. It does not
  change the development protocol's rules for building software (plans, tests, tiers), and it is not a yes to
  put a question to another model.
- **What it binds.** The critic part of `docs/plans/research-suite.md`, rewritten as a lab in which ways of
  checking are tried and scored.
- **Why it was written down.** Without it a later session would again treat the earlier critic rules as fixed.

### D15 — Two kinds of help from other models: critics and colleagues (2026-12-29)
- **The decision.** Other models help in two ways. A critic sees only the claim it is given and stays
  independent. A colleague sees more, because it works on the problem together with Claude and is there to give
  a different insight.
- **Where it comes from.** The owner, 2026-12-29, 09:22. Claude's working-out, approved with the plan at 12:01: only
  critics' results count toward how far a claim is trusted; what a colleague suggests is recorded under its name,
  and anything it claims goes through the same checks and critics as Claude's claims; neither sees the owner's
  instruction file, Claude's notes or anything private.
- **What it binds.** The one door to models (every question says whether it goes to a critic or a colleague, and
  exactly what is shown); the trust status; steps 3, 10 and 11 of `docs/plans/research-suite-1.md`.
- **Why it was written down.** It sets what each kind of helper may be shown, and the software enforces that.

### D16 — A second Claude may be told the account's e-mail address by Claude Code (2026-12-29)
- **The decision.** Claude Code itself tells every model it starts the e-mail address of the account, and has
  no switch for it. The owner accepts this: the address makes no difference to what a critic or a colleague
  works out.
- **Where it comes from.** Found on 2026-12-29, 12:33 by the first clean-start question (Sonnet 5.6), in which
  nothing of ours reached the model. Put to the owner the same day. Their first answer (13:08) could be read
  two ways, so Claude asked again; the owner's answer at 13:47 was a clear yes, and they said the first had
  meant the same.
- **What it binds.** The clean-start judgement: a model repeating that one sentence of Claude Code's is not a
  finding; a private string anywhere else in an answer still is. The address is still removed from everything
  the suite writes down, and a question that contains it is still refused. The two remaining questions of step 3
  (Opus 5.6, Fable 5.2) may be sent.

### D17 — Fable 5.2 and Opus 5.5 answer what Opus 5.6 and Sonnet 5.6 were declined (2026-12-29)
- **The decision.** What is left of the plan's questions to other models is answered by Fable 5.2 and Opus 5.5.
- **Where it comes from.** The first three critic questions (2026-12-29, 16:11 to 16:22): Fable 5.2 answered;
  Opus 5.6 and Sonnet 5.6 were each declined by their maker's safeguards, which for now flag this subject
  (theoretical computer science and combinatorics) as a side effect. Claude put three ways on to the owner:
  Fable 5.2 alone, Opus 5.5 and Sonnet 5.5 standing in, or asking the two declined models anyway. The owner's
  answer, 2026-12-29, 17:59, named Fable 5.2 and Opus 5.5. Two readings are Claude's and open to correction:
  (a) Opus 5.6 and Sonnet 5.6 are not asked again on this subject until the owner says so; (b) Sonnet 5.5 is
  not used. A third, (c), that the two models named are the colleagues of step 11 as well, was put to the
  owner with its drawback (Fable 5.2 is the model Claude itself runs on) and the choice of Opus 5.5 alone; the
  owner's answer, 2026-12-29, 19:14: both are asked as colleagues.
- **What it binds.** The experiment `first-look` (16 questions in place of 21); `config/models.toml`, where
  Opus 5.5 is the model `opus-5-5`; the go-aheads of 17:59 and 19:14 in the table below with their limits.
  It changes the models named in D13 for this plan only. It is not a yes to any question beyond those two
  go-aheads.
- **Why it was written down.** Without it a later session would send the plan's questions to the two models
  that decline them, each time for a few thousand tokens and no answer.

### D18 — A colleague works as Claude itself does: the highest thinking setting, no limit of Claude's making (2026-12-29)
- **The decision.** A colleague that is another model is to work as the Claude the owner talks to does: at
  the thinking setting Claude itself runs at (Claude Code calls it `xhigh`), and with no limit added by
  Claude on what it may write. This holds for Fable 5.2 and for Opus 5.5.
- **Where it comes from.** The first colleague question (2026-12-29, 19:31) brought no answer: Claude had
  capped what the model may write at 24,000 tokens, its thinking included; the model thought up to that cap
  four times over, and the question took about 145,000 tokens. The owner then asked (21:03) which limits
  were meant: they had asked for none, and the colleague is the same model through the same program as
  Claude. Claude's answer: the writing cap, the token ceiling for the step and the 900 seconds were its own
  working-out, stretched from the owner's rule of 13 December, which is about agents; only the week's
  allowance is the maker's. The owner's answer, 2026-12-29, 21:09: both colleagues are asked, at the same
  highest thinking setting as Claude, and not limited.
- **Claude's readings, open to correction.** (a) "Not limited" means the model may write up to its own
  maximum (its maker's, 128,000 tokens for both models), and the yes for these questions names no token
  ceiling: the suite says before sending what a question can take at most, and afterwards what it took.
  (b) Three safeguards stay, because none of them limits the model's work: a run that is cut off even at
  the model's own maximum is stopped and not started again (started again it thinks from nothing each
  time, which is how the first question came to cost four times over); a run that hangs is stopped after
  an hour; and when the subscription's usage limit is met the work stops and is reported. (c) The decision
  is about colleagues. The critics' questions were asked before it, at their recipes' settings (the
  thinking setting `high`, at most 16,000 tokens written), and stay as they were asked; whether later
  critic questions are to be without limits of Claude's is on the waiting list. (d) The owner's rule on
  agents is untouched: these are single questions with no tools, sent one at a time through the door.
- **What it binds.** `src/suite/colleagues/first.py` (the thinking setting; no cap of ours);
  `config/models.toml` (each model's own maximum, the only cap); `config/yes.toml` and the door's rule in
  `src/suite/domain/asking.py` (a yes may name no token ceiling); the go-ahead of 21:09 in the table below.
- **Why it was written down.** Without it a later session would again cap a colleague, or refuse a
  question at a ceiling, in the owner's name, when the owner never asked for either (W-4).

### D19 — Nothing is handed in with an error or a made-up fact; how that is ensured is designed together, in a document (2026-12-29)
- **The decision.** The owner does not want anything handed in that has an error in it, something a model
  made up (a fact, a source), or the like. When a text is ready and how much review it gets is important
  enough to be designed together in a document of its own: Claude explains there, in plain technical English,
  the strategy it recommends and helps the owner decide. The owner decides.
- **Where it comes from.** The owner, 2026-12-29, 22:20, in answer to Claude's proposal on the waiting list.
- **Claude's readings, open to correction.** (a) "Handed in" is every text posted to the hub: a task's
  result, a milestone, a note, a finding. (b) The document is `docs/design/hand-in-and-review.md`. It is a
  working paper: nothing in it is decided, and nothing in it is built. Its last section but one lists the
  questions that are the owner's to answer. (c) Until the rule is decided nothing is posted; the hub is
  paused in any case (D13).
- **What it binds.** Both hub texts on hold; what the next plan builds for handing in; every later choice
  about how much review a text gets, which is measured against this.
- **Why it was written down.** It is the standard the rule for handing in has to meet, said before the rule
  exists.

### D20 — Later: a web app to follow the development, with pages for decisions, design and architecture (2026-12-29)
- **The decision.** In time the owner wants a web app for following the development of this project, with a
  page for the decisions and the like, so that the design and the architecture are documented in a form
  people can work with directly and not only read as files.
- **Where it comes from.** The owner, 2026-12-29, 23:02, said while asking for the nine questions of the working paper
  on handing in to be put to them in the conversation.
- **Claude's readings, open to correction.** (a) "In time" means not now: no plan covers it and nothing is
  built. (b) It is about how people follow and steer the work (decisions, open questions, design,
  architecture). That is wider than the suite's own screens for openings, claims and checks (D12); whether
  the two are one app is the owner's to decide. (c) Questions put to the owner, like those nine, would be
  answered on such a page. (d) Claude's proposal, not decided: the pages are built from the project's
  records, as the Decisions list already is, so that nothing is kept in two places.
- **What it binds.** The screens plan (sketches first), which has to say where these pages belong.
- **Why it was written down.** It is a direction for the system given before its details exist, as D12 was.

### D21 — How a text gets ready to be handed in: the owner's nine answers (2026-12-29)
- **The decision.** On the nine questions of the working paper `docs/design/hand-in-and-review.md`:
  1. Handed in is every text posted to the hub, with one rule for all; how much review a text gets follows
     what each of its sentences asserts. The owner left this one to Claude's recommendation.
  2. Six words say how we know a thing (proved, computed, argued, observed, cited, not checked), and they
     show in the posted text, as long as that interferes with nothing.
  3. Nothing about the literature from memory: a source is opened, or the sentence is left out.
  4. Each look is by two Claude models.
  5. How much review is Claude's to judge by what is effective. Cost is not the worry, as long as nothing
     extravagant is done.
  6. The work is coordinated by rules and one screen: no editor model and no coordinating agent for now.
  7. The owner reads every text before it goes, from one page. They added that they may not have understood
     this question.
  8. The first trial: the whole path walked by hand on the draft finding that was never approved, with
     nothing posted.
  9. A slip found after posting is corrected on the hub.
- **Where it comes from.** The owner, 2026-12-29, 23:08, answering the nine questions as Claude put them in the
  conversation.
- **Claude's readings, open to correction.** (1) The owner trusted Claude to know the hub's ways. Claude
  has not read the hub's rules for the form of a hand-in since the hub was switched off for its rebuild;
  reading them is part of the trial, and this answer is looked at again if they call for it. (2) Where the
  hub's form has no room for the words (a Lean file, a fixed field), they stay in our records. (4) Whether a
  model of another maker is tried later was not said; it is no part of the rule and nothing is planned.
  (5) No fixed allowance for a text. Claude says before a batch of questions what it expects them to take
  and at most, and afterwards what they took; questions to other models still need the owner's yes, which
  the trial's plan asks for. "Extravagant" is read as: agents, rounds past the stop rule, a colleague round
  without need. (7) The first such page is made in the trial; the owner sees then what it is and may change
  this answer. (9) Read as the recommended wording: with the owner's yes for each correction.
- **What it binds.** The working paper, whose section 11 now carries the answers; the first trial and its
  plan; what a later plan builds for handing in; the process page, written after the trial.
- **Why it was written down.** They are the owner's choices on the rule that D19 asked for.

### D22 — No limit of Claude's making on questions to other models; fewer tokens only where quality does not suffer (2026-12-30)
- **The decision.** A question to another model carries no limit that Claude made up: no ceiling on tokens,
  no count of questions and no cap on what the model may write. This holds for critics as it already held
  for colleagues (D18). The owner had said it before and does not want it argued again at every step.
- **The thinking setting, which is not a cap.** Colleagues are asked at Claude's own setting (D18). Critics
  are tried at the setting one below it, `high`: the owner's choice of 2026-12-30, about 08:58.
- **What the owner also wants.** Fewer tokens, as long as quality does not suffer. Opus 5.5 takes far fewer
  tokens than Fable 5.2, and the owner wants to know, at some point, how the two compare in quality.
- **Where it comes from.** Claude wrote "at most 20 questions to each model, stop at 450,000 tokens" into
  the plan of the first hand-in trial and into the line it gave the owner to send as the approval, and then
  called it the owner's limit. The owner asked who had put it there (2026-12-30, 08:34). Claude's answer: it
  had, against what the owner said on 2026-12-29 at 21:03 and 21:09 (D18) and in answer 5 of D21; and it had
  left the critics at a lower thinking setting, with caps of 16,000 and 32,000 tokens on what they write.
  The owner's answer (2026-12-30, about 08:40): no limits, as was said. The owner then asked whether a model
  was expected to think for hours, and said they feared both a cap that cripples a model and a run that
  uses up their tokens. Claude gave what was measured: a critic's question at `high` took 3,000 to 13,400
  tokens and 15 to 94 seconds; the colleague question at Claude's own setting took about 88,000 and 119,000
  tokens and 11 and 17 minutes; one question is one reply with no tools, which its maker ends at 128,000
  tokens written; the hour is only for a program that hangs. The owner chose `high` for the critics.
- **Claude's reading.** (a) What stays is not of Claude's making: the most its maker lets a model write (a
  run cut off there is stopped and not started again), a run that hangs is stopped after an hour, and when
  the subscription's usage limit is met the work stops and is reported. These are the three safeguards of
  D18. (b) A go-ahead still says which models, in which role and for what. It names a count or a ceiling only
  when the owner named one. (c) A plan says what Claude expects a batch of questions to take, and afterwards
  what it took. An estimate is not a limit; this replaces "and at most" in Claude's reading of answer 5 of
  D21. (d) The owner's rule on agents is their own and is not touched: no agent without their yes in the
  same message, its model named and its cost stated. (e) What a critic at `high` misses on the items of
  the lab can be put to Claude's own setting, to see whether more thinking would have caught it: Claude
  offered this with the choice and reads the owner's choice as taking it. (f) The comparison of Opus 5.5 with Fable 5.2: the
  hand-in trial asks every question of both, so it gives the first figures (what each caught, its false
  alarms, its tokens). Which model answers what stays the owner's choice (D17).
- **What it binds.** Every critic's recipe (one setting for all of them, `EFFORT` in
  `suite.critics.recipe`; a recipe has no place to write a setting or a cap of its own) and every
  colleague's question (`AS_CLAUDE_WORKS`); every go-ahead in
  `config/yes.toml`; every plan; the trial's go-ahead, from which the count and the ceiling are taken out.
- **Why it was written down.** It was said three times and not kept. It also answers a question that stood
  on the waiting list.

- **The same slip again, with agents (2026-12-31, 09:43).** For the second round of UI/UX critics Claude gave
  an estimate of about 1.5 million tokens when asking for the yes. The owner said yes and named no ceiling.
  Claude then wrote of that figure as what the owner had allowed, and shaped the round to fit it. The owner
  asked where the figure came from and how often this has to be said. It came from Claude. Claude's
  reading: the cost Claude states when asking for agents is an estimate, as in a plan. When the measured
  cost differs, Claude says so and goes on; it is never written or spoken of as a limit of the owner's.

### D23 — Checking questions go to Opus 5.5; Fable 5.2 is kept for conceptual exploration (2026-12-30)
- **The decision.** From step 6 of the first hand-in trial on, the questions that check a statement or a
  text are put to Opus 5.5 alone. The owner's reason: this is mostly confirmation work, and Fable 5.2 will
  probably do the conceptual exploration.
- **Where it comes from.** The trial's first thirty questions, each asked of both models (D22). The two
  agreed on every verdict but one, and that one went to Opus 5.5: it found the one real excess left in a
  restated statement (S11, "from depth 6"), which Fable 5.2 passed. Both caught all four of our real
  overstatements; neither raised a false alarm. Opus 5.5 took 96,230 tokens for its fifteen and Fable 5.2
  took 124,171; of those Opus 5.5 wrote 42,669 and Fable 5.2 wrote 70,610. The owner saw that table and
  said so on 2026-12-30, about 11:05, with the instruction to go on from step 6.
- **Claude's reading.** (a) It begins with the second pass of step 6 and holds for the rest of this trial.
  (b) It is the owner's own change to two earlier points, for this checking work: "every question goes to
  both" (reading (f) of D22, which was for the comparison, now made) and "each look is by two Claude
  models" (answer 4 of D21). The first looks at this text were by two models; the look at what changed is
  by one. (c) Whether a later text's looks are by one model or by two is not said. Claude asks Opus 5.5
  alone until the owner says otherwise, and the draft process page (step 8 of the trial) puts the question
  in plain words. (d) Fifteen questions each show that Opus 5.5 did no worse here; they do not show it
  does as well in general. A miss by Opus 5.5 on a lab item is still reported, and may be put to Fable 5.2
  or to the higher setting only with the owner's word. (e) Nothing else changes: critics at the setting
  `high`, no limit of Claude's making (D22), the three safeguards (D18), Opus 5.6 and Sonnet 5.6 not
  asked, Sonnet 5.5 not used (D17). "Probably" is the owner's word about the exploration: which model
  explores is settled when an exploration is planned.
- **What it binds.** The second pass of the trial (its own experiment file, which names Opus 5.5 only); the
  trial's report and the draft process page; the next plan that asks checking questions.
- **Why it was written down.** It answers the waiting-list question of D22, and it changes who looks.

### D24 — Each look is by Opus 5.5 alone, at Claude's own thinking setting; the page, the sources and the reader's look are left to Claude (2026-12-30)
- **The decision.** The owner's answers to the four questions of the draft process page, after reading
  the page of the first trial. (1) Each look at a statement or a text is by one model, Opus 5.5, at the
  thinking setting Claude itself works at (`xhigh`), unless it starts to make many errors. (2) The page
  the owner reads before a text goes: left to Claude's judgement; if Claude holds it to be good, it is
  good. (3) Sources: left to Claude, who has read what the hub asks for. (4) Whether the reader's look is
  shown the hub's question: the owner asked what Claude recommends.
- **Where it comes from.** The owner's message of 2026-12-30, 14:01, sent after reading
  `tasks/475edf736ec8/hand-in/trial-1/page.md`. On the page and on the sources the owner said that Claude
  now knows more than they do about what is wanted.
- **Claude's reading.** (a) Answer 1 is the owner's own change to two earlier points: "each look is by two
  Claude models" (answer 4 of D21) and the critics' setting `high` (D22). D23 stands: Opus 5.5 checks,
  Fable 5.2 is kept for exploration. One setting still holds for every critic, and it is now Claude's own.
  (b) "Many errors": Claude reads it both ways, answers that prove wrong (seen on the lab's items, which
  have a key, and when a point it raises is tested) and runs that fail or are cut off. In either case
  Claude reports the figures and proposes what to change (a second model, or the setting below); it does
  not switch by itself, and a failed question is still not asked again by itself. (c) No critic has been
  asked at this setting yet. The first questions at it are measured (tokens, time) and reported; the
  estimate in a plan is not a limit (D22). (d) The page: Claude's judgement is that the page as tried
  serves, with one addition for later texts: it opens with a few plain lines saying what the text claims,
  what Claude would do and why, and what could still be wrong, so that the owner's yes does not rest on
  following the mathematics. The questions at its end belonged to the trial and are not part of the page.
  (e) Sources: a text does not go while the question it answers asks for sources and none has been looked
  for. Claude opens them itself: a paper is downloaded into an empty folder of its own and the passage is
  read and kept. Tried on 2026-12-30: one report was downloaded from an open archive and its first page
  read as text, with the PDF reader already on this computer, so a paper kept on such an archive needs no
  page-reading helper and no agent is started. No citation is made from it yet. The title Claude had in
  memory for that report was not its title, which is what the rule against citing from memory is for.
  What Claude wrote before, that no source could be opened without a helper, was wrong for such papers. "Not found in the sources opened" is a result and is said as such. (f) The reader's look:
  Claude recommends showing it the hub's question and asking it one thing more, whether the text answers
  what the question asks. A reader on the hub has the question in front of them, and the trial's most
  useful finding (the text compared with something not asked for) is what such a reader could have caught
  and no look did. What is given up is the test that the text stands alone, which a text of 2,000
  characters cannot pass anyway. Under D14 this is Claude's to design; it is tried as an experiment beside
  the reader that knows nothing, on the trial's text and on its earlier cut with the wrong comparison,
  which is a real slip with a known answer. Not built. (g) The draft process page carries these answers.
  Claude works by it from now on as its own working rule; the owner has not declared it in force, and
  nothing is posted without the owner's yes for the exact text (answer 7 of D21), nor while participation
  is paused (D13).
- **What it binds.** `EFFORT` in `suite.critics.recipe` (now Claude's own setting); the process page
  `docs/process/handing-in.md`; the next plan; the waiting list.
- **Why it was written down.** It answers the four questions the trial left, and it changes two earlier
  answers.

### D25 — What the owner cannot judge is not put to them as a question; Claude decides and says why (2026-12-30)

The owner read the three questions at the end of the second trial's page and said they did not know, and that
Claude keeps asking things Claude would know better. They asked what the first question meant. (Their message
of 2026-12-30, 22:08. The same was said on 2026-12-29 at 23:08 and on 2026-12-30 at 14:01; see D21 and
D24.)

Claude's reading of it, which carries no authority of the owner's:

- A question goes to the owner only when it needs their word by their own rules: posting, agents, questions
  to other models, what is done next, and the design of what they look at. It is one plain question with
  Claude's recommendation, and it uses no name that Claude coined.
- A page for the owner ends with what Claude decided and why, not with a list of questions.
- The three questions of `tasks/475edf736ec8/hand-in/trial-2/page.md`, as Claude now answers them itself:
  1. The few plain lines at the top of the page stay. The owner says so if a page ever leaves them unable to
     say "post it" or "do not post it".
  2. No second short text now. What was cut for room is kept in the claims and in `trace.md`; a text is
     written from it only if posting is taken up again.
  3. The idea from the repair (noise of rate d is a random restriction with p = 2d whose free variables are
     filled in twice) is worth checking. Claude's recommendation is to check it first alone, by hand and by
     script, with no other model, and to ask for a look by another model only if it holds. When that is
     done is the owner's to say, with what is done next.

### D26 — The interface is to be a good one, and all of it is sketched and looked at by UI/UX critics before anything is built (2026-12-31)

The owner asked whether the five sketches of the plan for the first screens were a proposed user interface,
was told yes, and answered (their message of 2026-12-31, 07:13):

- the interface is not to be a poor one;
- they want everything sketched out;
- UI/UX critics are to look at it. They first said two, one for looks and organisation and one for
  function, and then said to use four;
- the critics are given tasks to try: getting a new problem; going through the different lenses; looking at
  the ideas, both in ranked lists and in the visualisation that was planned; looking at the strategies and
  other things from the hub, with visualisations where possible; looking at the processes and steps; and,
  for the different attempts that came from the lens search, where each stands and its feedback;
- while the critics look, Claude looks at it itself and asks whether this is useful, organised software
  that lets the owner and Claude work through the openings.

What follows from it (Claude's working-out, which carries no authority of the owner's):

- The plan `docs/plans/screens-1.md` is not approved. It is set aside as it stands; its five sketches stay
  in the repository as the first try.
- The whole interface is sketched in `docs/design/interface/` (20 pages, filled from the project's own
  records by a small builder), and the design is written down in `docs/design/interface.md`. A sketch is
  not a screen: nothing of the interface is built.
- The critics' round is a critic gate of the development protocol, with its log in
  `docs/testing/critics/interface-sketches.md`. The owner is the gate: the round gets the sketches ready
  for their review.
- The four critics are agents the owner asked for in that message. Their model is Claude's choice and is
  named in the go-aheads table.
- What comes after the round (another round, changes to the design, a plan to build) is the owner's to
  say.

### D27 — Documents and decisions are read and answered on a page made for a person: things to select, notes to leave, no walls of text (2026-12-31)

The owner said yes to a second round of critics, and asked for one change to the sketches (their message of
2026-12-31, 09:12):

- they want a better organised, easier to reach way of looking at the documentation and of making decisions;
- right there on the page they can leave notes and select things;
- it is to be designed for a person: much of what Claude gives them is a wall of text.

What follows from it (Claude's working-out, which carries no authority of the owner's):

- The sketches get three pages for it: one where each thing that waits is a short question with choices to
  select and a place for a note; one that lists the project's documents by what they are for; and one that
  shows a single document with its sections folded and a note beside each. Long prose anywhere is shown as
  its first line, with the rest behind it.
- In the sketches the choices and the notes work in the browser: they are kept in that browser, and one
  button copies them so that they can be pasted into the conversation. How they reach Claude in the built
  suite belongs to the plan to build, which is not written.
- The change is drawn before the critics look, so that they judge it. Their list of tasks gets a ninth task
  from this message and their checklist a thirteenth question; the rubric and the threshold stay as they
  were set.
- D20 put a web app for following the development off until later. This message brings its pages for
  decisions and documents into the sketches now. Building them is still not approved.
- The same holds for what Claude writes to the owner outside the interface: short, what is asked of them
  first, the detail behind a link.

### D28 — A domain is not an exploration technique: reframes and frame collisions are the techniques, and domains are what they use (2026-12-31)

The owner looked at the third version of the sketches, said it looks a lot better, and named one change
before anything else is drawn (their message of 2026-12-31, 10:10):

- fields such as aerodynamics are domains. They are not conceptual exploration techniques: they are used
  during reframes and frame collisions, and those are the techniques. Calling the domains "lenses" mixes
  the two up;
- domains are one of the project's main tools;
- in time there is to be a library of domains for reframes, so that all of them can be gone through;
- the opening worked on so far was solved in a way, and the space of possible solutions has barely been
  searched.

What follows from it (Claude's working-out, which carries no authority of the owner's):

- The word "lens" goes out of the sketches and out of what Claude writes. A field is a domain; what a step
  takes from it is the picture borrowed; a step of a run is an exploration technique used with one domain
  (a reframe) or with two (a frame collision). The project's records said it this way already ("operators",
  "frames"); the word "lens" came in with the sketches.
- "Technique" would now name two things: the operators of the owner's manual, and the library of D10. In
  the sketches the first are "exploration techniques" and the second "known techniques" (Claude's choice of
  words: changed, waiting for a decision).
- The page of an opening that was called Lenses is drawn again as the opening's search: which domains have
  been gone through, which pairs of domains have met, which exploration techniques were used, and how much
  of it is untried. Domains get a library page of their own under the method, and so do the exploration
  techniques.
- D8 stands: the domains are the owner's. Claude adds none to the library.
- Among the three choices on what happens next with the interface, this is "changes first": the change is
  drawn before anything else, and shown. After it Claude goes on to the critics' open points, which was its
  recommendation and what that choice's line on the page said would follow (Claude's reading of the order;
  the owner can stop it). No critic and no other agent starts, and nothing is built.

### D29 — Domains come in through frame collisions; the search is recursive; hundreds of ideas are filtered down to a handful (2026-12-31)

The owner read the draft plan `docs/plans/interface-1.md` and, before answering on it, raised the
Exploration page (their message of 2026-12-31, 14:04):

- the page sets every exploration technique against every domain in one table. The domains were really only
  used in frame collisions;
- a frame collision can be combined with other techniques;
- one way the search goes is recursive: the ideas that are found are used as new starting points;
- the search ends with hundreds of ideas, which are then filtered down to a handful of candidates;
- they asked for Claude's view: set the page up differently, or argue for keeping it.

This narrows D28, which named reframes and frame collisions together as where domains are used.

What follows from it (Claude's working-out, which carries no authority of the owner's):

- Claude's view, given to the owner the same day: the table of techniques against domains is not kept. It
  draws one thin slice of the search (the opening as the only starting point, one domain, one technique) and
  counts that slice as the whole ("64 of 78 pairings not tried"). What it did well, showing what is untried
  and letting the owner choose from it, is kept in another form.
- The line in D28's working-out that a step is "an exploration technique used with one domain (a reframe) or
  with two (a frame collision)" was Claude's, and by this decision it is wrong. A step is a starting point
  (the opening, or an idea already found), a chain of one or more techniques and, where the chain has a
  frame collision, the domains that are collided.
- What the records of the opening `475edf736ec8` show today: 14 ideas from 14 steps. The run's log says
  where each step started: eleven from the opening and three from an idea already found (the idea made in
  step 2 was the start of steps 3 and 5, and the idea of step 3 the start of step 4), so the search went
  three deep once. The record of ideas has no place for this, and the Exploration page did not draw it.
  (Corrected 2026-12-31, 14:12: Claude first wrote here, and told the owner, that every idea was recorded
  as starting from the opening. That was wrong; Claude had read the record of ideas and not the log.)
  Twelve ideas took a picture from a domain; four of those name a frame collision and eight name only
  another technique. By this decision those eight are a frame collision combined with that technique, with
  the collision not written down (Claude's reading of the record; the log is not rewritten).
- Proposed in words at first, then drawn the same day as the seventh version of the two pages (go-ahead
  of 14:11); not built: the Exploration page as the count from ideas found down to
  candidates, the search as a tree of starting points, "what is tried next" as a starting point with its
  techniques and, for a frame collision, its domains, and what is untried as domains against domains and as
  lists; the Ideas page made for hundreds, with the filter as a stage that is seen and that gives its reason
  for each idea it sets aside.
- The draft plan's steps 7 and 8, and its first choice as far as it covers Exploration and Ideas, were
  changed to match once the pages were drawn. Its steps 0 to 6 do not use the table.
- D8 stands: the domains are the owner's. Claude adds none.

### D30 — The plan to build the opening's pages is approved as written, with its five choices (2026-12-31)

- **The decision.** The owner approved the plan `docs/plans/interface-1.md` as written. By the plan's own
  words that decides its five choices:
  1. The sketches are what is built for these pages: Exploration and Ideas as the seventh version draws
     them, the opening's other pages as the sixth. Status: changed (approved, 2026-12-31).
  2. The opening's pages, For you and the key come first. Decisions, Documents and Today are the next
     plan; the hub's pages and the method's pages come after that.
  3. What a press on a page counts for. A press that stops something counts from the press. Everything
     else waits on For you until Send is pressed. A yes to a post, to an agent or to a question to another
     model counts only when the owner next writes to Claude in the conversation, and never while Claude is
     running alone.
  4. The owner's notes and answers are kept on this computer, outside the repository. Claude writes each
     decision into this log in plain words, as before.
  5. One fresh critic agent, as Opus 5.5, goes through the built pages at the end (step 10), pressing the
     controls, with the six tasks of the two looks. Its bar was set in the plan: all six tasks done with no
     stall, and understanding, use and worth each at 7 of 10 or more. Claude's estimate for it is 300,000
     to 600,000 tokens, an estimate and no limit of the owner's (D22).

  Approved with it: the eight rows of the plan's table "What changes against the sketches" (changed
  (approved, 2026-12-31)), and the word "cited" in the suite's rules for how a statement stands (step 1),
  which is one of the six words of D21.
- **Where it comes from.** The owner's message of 2026-12-31, 15:05, answering Claude's question whether
  they approve the plan as it then stood. The question named the eleven steps, Exploration and Ideas as
  drawn again, and the one agent as Opus 5.5 at the end with Claude's estimate.
- **Claude's readings, open to correction.** (a) Claude recommended a look at the Exploration picture
  first and does not know whether the owner opened it. The built pages are shown to them beside the
  sketches (steps 5 and 9); what they ask to be changed then is a change to the design like any other.
  (b) The approval covers the one critic of step 10, because the plan names it with its model, as the
  owner's standing rule on agents asks. It covers no other agent and no second round. Claude says when it
  starts it and reports what it took. (c) It covers no question to another model through the suite's
  door; the plan has none. (d) The post of the second trial's text stays under its own go-ahead
  (2026-12-30, 22:28). (e) How the filter from hundreds of ideas to a handful works is not decided by
  this approval: the plan says its reasons are a proposal. It is on the waiting list.
  (f) Added 2026-12-31, while building the desk (step 3), on choice 3. Lifting a stop that holds back a
  post, an agent or a question to another model is itself a yes to it, so the stop goes on holding until
  the owner has written to Claude; a stop on anything else is lifted at once. (g) The suite cannot see
  who began a turn: Claude Code also begins turns by itself and does not say which. The suite notes when
  the owner wrote as well as it can, and Claude acts on a yes to one of the three only in a turn that
  began with the owner's own message. So "never while Claude is running alone" rests on both, not on the
  program alone.
- **What it binds.** The run log `docs/interface-1.md` and every step of the plan; `.claude/testing.json`,
  which names the run log. The sketches are kept as they stood at the approval, as the record of the
  design (`docs/design/interface.md`).
- **Why it was written down.** It turns the sketches into what is built, and it is the first approval of
  a plan that names an agent.

### D31 — Claude starts the pages' server itself (2027-01-02)

- **The decision.** From now on Claude may start the server. The owner no longer has to type a command to
  look at the pages: Claude starts the server and gives the address.
- **Where it comes from.** The owner, 2027-01-02, 10:38.
- **How Claude carries it out** (Claude's working-out; it carries no authority of the owner's):
  - (a) "The server" is read as the suite's own program that serves the pages on this computer only: the
    real project's pages, and the same program over the made-up examples when those are to be looked at.
    Nothing that can be reached from outside this computer, and no other program.
  - (b) Claude starts it in the background, through the shared computer's lock (`docs/testing.md`, "The
    pages"), when there are pages for the owner to look at, and gives the address it really answers at. It
    ends with the working session; Claude stops only what it started.
  - (c) Starting it is not using it. W-8 stands: Claude does not keep, send, take back or press on the
    owner's desk. To see that the server runs, Claude asks it for the style sheet and nothing else.
  - (d) It is a yes to nothing else: no post, no agent, no question to another model (W-7 stands).
- **What it binds.** What Claude writes to the owner about the pages: an address, not a command to type.
  `docs/testing.md`, "The pages".
- **Found the same day.** The address the pages had been given in every document (port 8765) could not
  work on this computer: another program has held that port since 2026-12-28, before the pages were
  built, so `suite serve` could not start there and the address led to that other program. No test saw
  it, because every test serves on a free port. The pages now default to port 8767, and a port another
  program has is refused in plain words before any address is given (`tests/web/test_server.py`,
  `tests/cli/test_serve.py`). Mending it is implementation.
- **Why it was written down.** It changes who does a recurring step, in every later session.

### D32 — The eleven changes to the built pages are built as Claude picked them (2027-01-02)

**The decision.** The owner said yes to the eleven changes that the critic's round on the built pages left
to them, each as Claude picked it:

1. A name beside every number, also on the boxes of the map; the hub's hashes and the names of files go
   behind "more".
2. When something is wrong, the Summary names it at its top, with what Claude is doing about it; a statement
   says that its check fails or is out of date in place of its word of trust; an out-of-date check shows
   which file changed and when.
3. Of the two states with no design, the page after posting is sketched first and shown to the owner before
   anything of it is built; the first day of an opening is drawn when an opening is next handed over.
4. On Exploration, choosing steps yourself is plain: the choice looks choosable and leads to the builder,
   Frame Collision is marked as the technique that brings domains without looking chosen, and the tree says
   its marks in words and shows our earlier work apart from the owner's domains.
5. While a run is going, the page shows a press at once ("pausing after step 15", "stopped by you"), with
   the undo where the button was and the time the step in hand began; at hundreds of ideas "Start from"
   offers the candidates first, and an opened branch marks its candidate.
6. The third view of Ideas is called "By stage", says what it shows, and filters and folds as the ranked
   list does.
7. On one statement, Claude's plain reading and what holds the statement come first; the notation folds
   under them, and the parts (a), (b), (c) are named in words.
8. On Feedback, a colleague's suggestion shows in its row: its first line, with the rest behind it.
9. On For you, a note taken back after sending comes back to "Yours to send" with its words.
10. A mark or a word the key explains opens the key at its line, and the key begins with a list of its parts.
11. The dozen small improvements of wording, links and counts the critic listed.

**Where it comes from.** The owner, 2027-01-02, 11:53, in the conversation: a yes to Claude's question
whether it builds the eleven changes as it picked them, starting with a sketch of the page for a posted text.
The questions as they stood, each with Claude's pick, are in git at `0927dec` (`desk/questions.json`).

**Claude's readings, with no authority of the owner's.**
- (a) "As you picked" is the pick recorded with each question. Choices inside a change (a wording, a place
  on the page) are Claude's, and each change is shown before and after (`docs/screens/changed/`).
- (b) One small thing stays as it is, as the question said: the side bar's shorter name of an opening.
- (c) The sketch of a posted text is asked as one question on For you; the page is built only after the
  owner's yes to the sketch.
- (d) It is a yes to no agent, no question to another model and no post. No critic looks at the changes
  unless the owner asks for one.
- (e) It does not answer the question that is asked now on For you, whether the built pages stay as they
  are where they differ from the sketches. That question stays.

**What it binds.** The built pages change in these ten ways and no others; each is "changed (approved,
2027-01-02)" in `docs/screens/README.md` once built. The plan is `docs/plans/interface-2.md`, the run log
`docs/interface-2.md`.

## One-time go-aheads

A yes for one action. It does not carry over to the next one.

| Date and time | What the owner allowed | What it does not cover | State |
|---|---|---|---|
| 2026-12-28, 22:22 | After the first logged run on hub direction `184b0b566a05`: go on with Claude's own recommended next steps (a look at the literature, exact circuit sizes for small cases). | Taking a task, posting on the hub, starting helper agents. | Done (run 2, 2026-12-28). |
| 2026-12-29, 07:18 | Posting the draft note from that run on the hub direction `184b0b566a05`. | Any other post, taking a task, helper agents. | Tried once on 2026-12-29, 07:25: the hub refused it because the hub is switched off for a rebuild. Not posted. The note waits in `tasks/184b0b566a05/draft-hub-note.txt`. |
| 2026-12-29, 07:47 | Posting that same note once the hub is back: one try. | Any other post, taking a task, helper agents. | Hub checked once on 2026-12-29, 07:49: still switched off, so no try was made. Checked again 08:47: still off. On hold since 2026-12-29, 08:51 (D13, Claude's reading): no try until the owner says so. The note waits in `tasks/184b0b566a05/draft-hub-note.txt`. |
| 2026-12-29, 07:47 | A second exploration run, as another proof of concept, on a new opening, with the same three frames as the first (machine learning, biology, aerodynamics). The owner did not name the opening; Claude's pick and its reason are in the run's log. | Taking a task, posting on the hub, helper agents, installing anything, building the viewer. | Done (2026-12-29) on hub question `475edf736ec8`: log `tasks/475edf736ec8/exploration-log.md`, ideas `tasks/475edf736ec8/ideas.json`. Nothing taken or posted. |
| 2026-12-29, 09:21 | Two picks while planning: the critic experiment is built before the screens; the three-question independence test is part of the first plan. | Anything else. | Carried into the plan `docs/plans/research-suite-1.md`. |
| 2026-12-29, 12:01 | The plan `docs/plans/research-suite-1.md`: git for this folder (no remote) and the development template with its hooks; and its questions to other models: step 3 (one each to Fable 5.2, Opus 5.6 and Sonnet 5.6, at most about 100,000 tokens), the first three questions of step 10, and step 11 (Opus 5.6 and Sonnet 5.6, at most about 150,000 tokens). | The other 18 questions of step 10 (a further yes at the measured cost); helper agents; a remote or a push; posting; taking a task. | Used: the plan is finished (2026-12-29; report `docs/testing/reports/research-suite-1.md`). The run log is `docs/research-suite-1.md`. Step 3's three questions and the first three of step 10 are asked, so those two are used up. The models for the rest of step 10 changed on 2026-12-29, 17:59, and those of step 11 on 2026-12-29, 19:14 (those rows). |
| 2026-12-29, 12:39 | Linking this repository to the owner's repository on GitHub (its address is in the git settings, not written here) and pushing it. This changes "no remote, nothing pushed" in the row above. | Posting on the hub, taking a task, helper agents; overwriting anything on GitHub by force; any other repository. | Linked and pushed on 2026-12-29 (branch `main`). The repository there is public, so before the first push Claude checked what would go out: no secret and no e-mail address in any tracked file; the commits carry the same author address as the owner's commits already public there. Two things Claude changed because it is public: what the carrying program prints word for word for a question to a model stays on this computer (`runs/raw/`, not tracked), and one path that named the computer's login was taken out of the plan and out of the earlier commits. Claude reads this go-ahead as covering later pushes of this work to the same repository (Claude's reading; say if each push should be asked). |
| 2026-12-29, 17:59 | The rest of the first critic experiment (step 10 of the plan) is answered by Fable 5.2 and Opus 5.5: Fable 5.2 its six remaining questions, and Opus 5.5 seven in the place of Opus 5.6 (the six planned for Opus 5.6, and the one Opus 5.6 was declined, asked afresh). The door holds each to the sum of its questions' worst cases: 111,300 tokens for Fable 5.2 and 130,700 for Opus 5.5. This changes the models the plan names for step 10; the twelve other questions planned for Opus 5.6 and Sonnet 5.6 are not asked. | Any further question to Opus 5.6 or Sonnet 5.6; Sonnet 5.5; asking again a question that was declined or that failed; rewording a question to get past a safeguard; helper agents; posting; taking a task. The colleague round (step 11): by Claude's reading (c) under D17 the same two models are its colleagues, and no colleague question is sent until the owner has seen that reading (the waiting list below). | Used up: all thirteen questions were asked on 2026-12-29, 18:05 to 18:11, each answered by the model asked: 24,979 tokens by Fable 5.2 and 38,295 by Opus 5.5 (the entries `step-10-rest-fable` and `step-10-rest-opus-5-5` of `config/yes.toml`; run log `docs/research-suite-1.md`, the entry of 18:14). No question is covered now. |
| 2026-12-29, 19:14 | The colleagues of step 11 of the plan are Fable 5.2 and Opus 5.5, both: one question each about the opening `475edf736ec8`, and at most one follow-up each, within the limit the plan gave that step (at most about 150,000 tokens for all of it; the door holds the round to 150,000). This changes the models the plan names for step 11. | Any question to Opus 5.6 or Sonnet 5.6; Sonnet 5.5; a third question to either colleague; asking again a question that was declined or that failed; rewording a question to get past a safeguard; helper agents; posting; taking a task. | Used up in real terms, with no answer. One question was sent (Fable 5.2, 2026-12-29, 19:31): the model thought to its limit of written tokens four times over without answering, the suite stopped it after 900 seconds, and by the program's own output it took about 145,000 tokens. The suite's record of it says 0 tokens, which is a fault of the suite's (run log `docs/research-suite-1.md`, the entry of 19:50). Opus 5.5 is not asked. No further question was sent until the owner's word of 21:09 (the next row). |
| 2026-12-29, 21:09 | The colleague question of step 11 about the opening `475edf736ec8`, once to Opus 5.5 and once more to Fable 5.2 (whose first try brought no answer), each at the highest thinking setting and with no limit of Claude's on what it may write (D18), after the three faults the first try showed are mended. | A follow-up question to either; asking again if one of the two fails or is declined; any question to Opus 5.6 or Sonnet 5.6; Sonnet 5.5; rewording a question to get past a safeguard; a colleague with tools (that is an agent); helper agents; posting; taking a task. | Used up, 2026-12-29: Opus 5.5 answered at 21:40 (14,268 tokens read, 73,562 written) and Fable 5.2 at 21:59 (14,268 read, 104,295 written); no follow-up was asked. |
| 2026-12-29, 23:22 | The plan `docs/plans/hand-in-trial-1.md` (the first hand-in trial: one text walked through the whole path by hand), and its questions to other models: Fable 5.2 and Opus 5.5 as critics, single questions with no tools, one at a time, at most 20 to each model; the suite stops the trial at 450,000 tokens. | Posting anything on the hub; taking a task; helper agents of any kind, so no source is opened; a colleague round; any question to Opus 5.6 or Sonnet 5.6; Sonnet 5.5; asking again a question that was declined or that failed; rewording a question to get past a safeguard; a 21st question to either model or anything past 450,000 tokens. | Used: the trial is finished (2026-12-30; report `docs/testing/reports/hand-in-trial-1.md`). The run log is `docs/hand-in-trial-1.md` (the entry `hand-in-trial-1` of `config/yes.toml`). No question asked yet. The count and the ceiling of this row were Claude's own, not the owner's; the row of 2026-12-30, 08:40 takes them out. |
| 2026-12-30, 08:40 | The questions of the first hand-in trial run with no limit of Claude's making (D22): the count of 20 to each model and the ceiling of 450,000 tokens are taken out, and the critics are asked with no cap of Claude's on what they write, at the thinking setting `high`, one below Claude's own (the owner's choice, about 08:58). | Posting anything on the hub; taking a task; helper agents of any kind; a colleague round; any question to Opus 5.6 or Sonnet 5.6; Sonnet 5.5; asking again a question that was declined or that failed; rewording a question to get past a safeguard. | Used: the trial is finished (2026-12-30). The entry `hand-in-trial-1` of `config/yes.toml` names no count and no ceiling. Thirty questions asked on 2026-12-30, 09:18 to 09:55, fifteen to each model, all answered and clean: 124,171 tokens by Fable 5.2 and 96,230 by Opus 5.5 (run log `docs/hand-in-trial-1.md`, the entry of 09:58). The second pass is still to ask (the next row). |
| 2026-12-30, about 11:05 | The second pass of the first hand-in trial (step 6: one more look at what changed) is asked of Opus 5.5 alone, as a critic, under the same go-ahead (D23). | Posting anything on the hub; taking a task; helper agents of any kind; a colleague round; any question to Opus 5.6 or Sonnet 5.6; Sonnet 5.5; asking again a question that was declined or that failed; rewording a question to get past a safeguard. A question to Fable 5.2 in what is left of this trial: only on the owner's word. | Used: five questions to Opus 5.5 on 2026-12-30, all answered and clean, none declined (four of the second pass, 28,303 tokens; one last reader's look at the final text, 8,902 tokens). No question to Fable 5.2 since D23. The trial's 35 questions took 257,606 tokens. |
| 2026-12-30, 14:13 | The second hand-in trial, as Claude described it to the owner just before: open the sources the hub's question asks for, try the reader's look with the question shown, and bring the text up to date; with its questions to Opus 5.5 as a critic, at Claude's own thinking setting (D24). Claude's estimate was 5 to 8 questions and 100,000 to 250,000 tokens, said as an estimate and not as a limit; the owner named no count and no ceiling. The plan written from it is `docs/plans/hand-in-trial-2.md`. | Posting anything on the hub; taking a task; helper agents of any kind, so no page-reading helper; a colleague round; any question to Fable 5.2, Opus 5.6 or Sonnet 5.6; Sonnet 5.5; asking again a question that was declined or that failed; rewording a question to get past a safeguard. | Used (2026-12-30): ten questions to Opus 5.5, 127,215 tokens, each answered, none declined, failed or asked twice; nothing posted, no agent. The run log is `docs/hand-in-trial-2.md`, the report `docs/testing/reports/hand-in-trial-2.md` (the entry `hand-in-trial-2` of `config/yes.toml`). |
| 2026-12-30, 22:28 | What is done next, as Claude recommended (D25): Claude checks the idea from the repair alone, by hand and by script, and then drafts the plan for the screens with sketches for the owner to look at. | Building any screen (the plan waits for the owner's approval, sketches first); any question to another model; helper agents; taking a task; any post but the one in the next row. | Used: both parts are done. The idea is checked (2026-12-30): it holds, and is now the statement S17 of `tasks/475edf736ec8/claims.json` with its check `noise-link`; no other model has looked at it and it is in no text. The plan for the screens is drafted with five sketches (2026-12-30): `docs/plans/screens-1.md`, which the owner did not approve (D26, 2026-12-31); nothing of it is built. |
| 2026-12-30, 22:28 | Posting the second trial's text (`tasks/475edf736ec8/hand-in/trial-2/text.txt`) as the answer to question `b8327bb1efd7` on the hub. It goes in the way Claude recommended just before: once the hub is back, after one fresh look at the question as it then stands. The hub is looked at once at the start of a working session, never in a loop. This lifts the pause of D13 for this one text. | A text that had to change (then one more look by Opus 5.5, which needs the owner's word, and the owner's yes to the final wording); posting if the question is by then closed, answered or changed (then Claude reports and does not post); the note for `184b0b566a05`, the first trial's text and the draft finding, which stay on hold; a correction after posting (the owner's yes each time, D21); taking a task; helper agents. | Open: the hub was switched off for a rebuild when asked on 2026-12-30, about 22:20, and named no time of reopening. Looked at once more on 2026-12-31, 07:09: still switched off. Not posted. |
| 2026-12-31, 07:13 | Four UI/UX critic agents look at the sketches of the interface (D26): looks and organisation, and function, trying the tasks the owner listed. The owner named the number and the kinds of look. The model is Claude's choice: Opus 5.5 for each, because a look is a check (D23, D24) and a review of a design wants a strong model by the owner's standing rule. Claude's estimate before starting: 300,000 to 500,000 tokens for each agent, most of it the agent reading its own pictures again at each step. The first is measured before the other three start. | A second round of critics; any other agent; a question to another model through the suite's door; building any screen. | Used: the four ran on 2026-12-31 between 07:57 and 08:07, each as Opus 5.5, 1,499,149 tokens together (about 375,000 each; the first was measured before the other three were started together). The round is in docs/testing/critics/interface-sketches.md. |
| 2026-12-31, 09:12 | Four fresh UI/UX critic agents look at the sketches again. As Claude asked just before: each as Opus 5.5 (a review of a design wants a strong model by the owner's standing rule, and the same model as round 0 so that the scores compare), about 1.5 million tokens together by Claude's estimate from round 0. In the same message the owner asked for a change to the sketches (D27); Claude draws that change first, so the critics look at the sketches with it (Claude's reading of the order; the agents, their model and their number are as asked). | A third round; any other agent; a question to another model through the suite's door; building any screen. | Used on 2026-12-31, 09:35 to about 09:47: four critics, each as Opus 5.5, 1,223,026 tokens together (448,418; 255,128; 259,157; 260,323). The 1.5 million was Claude's estimate and no limit of the owner's (D22). Result: 7.2 of 10 on average against 6.1 in round 0, the bar of 8 not met (`docs/testing/critics/interface-sketches.md`). No agent starts without a new yes. |
| 2026-12-31, 11:05 | One more UI/UX critic agent looks at the opening's page in the fourth version of the sketches, at the user experience, while trying to understand and to use each part. The owner named the one critic, the page and the way of looking, and said the fourth version is better. Claude's working-out: as Opus 5.5 (a review of a design wants a strong model by the owner's standing rule); "the opening's page" is read as the summary with its seven tabs; 250,000 to 400,000 tokens by Claude's estimate, which is no limit of the owner's (D22). | A second critic or a further look; any other agent; a question to another model through the suite's door; building any screen. | Used on 2026-12-31, 11:13 to 11:22: one critic as Opus 5.5, 222,776 tokens (Claude's estimate was 250,000 to 400,000, and no limit of the owner's). Result: understanding 5, use 6, worth 7 of 10 over 204 parts; two of six things to do stalled (`docs/testing/critics/interface-sketches.md`, "A look at one opening"). No agent starts without a new yes. |
| 2026-12-31, 11:38 | Claude draws a fifth version of the opening's pages from that critic's points. The owner said yes and left the choices on it to Claude: whatever Claude judges gives the best experience for the person using it. Claude's working-out: the critic's points are a starting list and no order to follow, so a point is taken, changed or left by Claude's own judgment, and Claude's own points go in as well; every change is still "changed (waiting for a decision)" and is shown before and after, since the owner looks at the result. | Any agent or critic (a further look included); a question to another model through the suite's door; building any screen; a plan to build. | Used: the fifth version is drawn and pushed (2026-12-31, 12:19). No critic has seen it. |
| 2026-12-31, 12:31 | One fresh critic agent looks at the fifth version of the opening's pages, with the same tasks as the first look, so that the two can be set side by side. The owner said yes to Claude's question. Claude's working-out: as Opus 5.5 (a review of a design wants a strong model by the owner's standing rule); the brief is the first look's with four changes the changed pages made necessary (`docs/testing/critics/interface-sketches.md`, "A second look at the opening"); Claude's estimate before starting is about 220,000 to 280,000 tokens, an estimate and no limit of the owner's (D22). | A second agent or a further look; a question to another model through the suite's door; drawing a further version from its points; building any screen; a plan to build. | Used: one critic as Opus 5.5, 12:35 to 12:47, 266,545 tokens (Claude's estimate was 220,000 to 280,000). Understanding 6, use 7, worth 7 of 10 over 222 parts, where the first look had 5, 6 and 7; all six things were done. Claude answered each point; none is drawn. |
| 2026-12-31, 13:10 | Claude draws a sixth version of the opening's pages from the second look's points, and then writes the plan to build the first pages, for the owner's approval. The owner said yes to Claude's question, which recommended exactly this with no further critic on still pictures. Claude's working-out: the points Claude answered "taken" are drawn, and the choices within them are Claude's as with the fifth version; every change is still "changed (waiting for a decision)" and is shown before and after; the plan is a draft until the owner approves it. | Any agent or critic (a further look included); a question to another model through the suite's door; building any screen before the plan is approved. | Done 2026-12-31, 13:48: the sixth version is drawn (13:41, commit ff2bd22) and the draft plan is `docs/plans/interface-1.md`. No agent, no question to another model, nothing built. The plan waits for the owner's approval. |
| 2026-12-31, 14:11 | Claude draws the Exploration and Ideas pages again by D29 (a step as a starting point, a chain of techniques and, for a frame collision, its domains; the search as a tree; the count from ideas found down to candidates; what is untried as domains against domains and as lists; the Ideas page made for hundreds, with the filter as a stage that is seen), and then changes the draft plan's two steps for those pages to match. The owner said yes to Claude's question, which described exactly this. Claude's working-out: the choices within it are Claude's as with the fifth and sixth versions; every change is "changed (waiting for a decision)" and is shown before and after; the plan stays a draft until the owner approves it. | Any agent or critic; a question to another model through the suite's door; building any screen; approving the plan; a new domain (D8). | Done 2026-12-31, 14:36: the two pages are drawn as the seventh version, with two example pages at the size of hundreds, and the plan's steps 7 and 8 are changed to match. No agent, no question to another model, nothing built. The plan waits for the owner's approval. |
| 2026-12-31, 15:05 | The plan `docs/plans/interface-1.md`, as written (D30): Claude builds the opening's pages, For you and the key in eleven steps, and at the end starts one critic agent as Opus 5.5 that presses through the built pages (Claude's estimate 300,000 to 600,000 tokens, an estimate and no limit of the owner's). The run log is `docs/interface-1.md`. | A second critic or a further round; any other agent; a question to another model through the suite's door; any post but the one of 2026-12-30, 22:28; taking a task; pages that are not in this plan; a new domain (D8). | Used. The eleven steps are carried out (steps 0 to 9 built by 2027-01-01, 16:35). The one critic ran as Opus 5.5 on 2027-01-01, 17:05 to 17:15: 274,192 tokens (the plan said 300,000 to 600,000; Claude's second estimate, 2 to 5 million, was wrong). It stopped early on a fault of the pressing tool, since mended: 11 pages and 137 parts judged; understanding 6, use 6, worth 7 of 10; five of the six things done, the sixth refused on the critic's own side; Ideas by attempt, the key and the seven example states not reached. The bar is not met. Claude answered each of its 24 points; none is built. Whether the critic goes on is a new yes of the owner's. |
| 2027-01-02, 06:42 | Two things, each a yes to what Claude asked and recommended at the end of the critic's round on the built pages (`docs/testing/critics/interface-built.md`). (1) A critic, as Opus 5.5, goes on through what the round did not reach: Ideas by attempt, the key and the seven example states. Claude's estimate was 150,000 to 300,000 tokens, from what the first part took (an estimate, no limit of the owner's, D22). (2) Claude does the remaining things it recommended: it mends the round's eight faults, none of which changes what a page is for, and shows each before and after; and it puts the nine points that are the owner's to decide in front of them as one list on For you. The owner added that there is time. Claude's working-out, with no authority of the owner's: Claude Code no longer holds the agent of 2027-01-01, so a fresh agent as Opus 5.5 takes the same brief for the parts not reached; that is the round going on, not a second round. | A second round of critics or any other agent; building any of the nine points, or of the seven points of polish, before the owner has decided them; a question to another model through the suite's door; any post but the one of 2026-12-30, 22:28; taking a task; a new domain (D8). | Used, 2027-01-02. (1) One agent as Opus 5.5, 06:50 to 06:59, reached all it was given: 225,185 tokens against the estimate of 150,000 to 300,000. (2) The faults of both parts are mended, each with a test and a picture before and after (commit `edc2df4`); one thing, two names for the lead's measure, stays and is said so. The owner's points are eleven questions on For you, with one new entry of the waiting list. None of those points and no point of polish is built. Nothing else was started under this yes. |

## Waiting for the owner

- **The built pages where they differ from the sketches** (steps 4 to 9 of the plan
  `docs/plans/interface-1.md`; each is changed, waiting for a decision). The owner is asked once, on the
  page For you, where the card names three of the largest (the critic could not answer it from the card
  as it stood); the list with the built pages beside their sketches is `docs/screens/README.md`. In short:
  on the Text page, a line under conditions 6 and 7 says that one word of the text was moved after the
  last look of another model, and a line under the note field says that a note goes with a choice that
  stops the post. On For you, a choice is a button that chooses and keeps in one press; "Keep note" keeps
  a note with the choice that stands, or alone; what is kept can be removed and what was sent taken back;
  a list "Sent to Claude" shows how each thing stands (sketched on Today, a later plan); a text with the
  owner's yes shows under "Approved, not yet done" however the yes stands. A note on a page opens in a
  strip under the bar. Two readings of Claude's are shown there under "Claude decided": "My yes stands"
  lifts a stop at once and counts for Claude from the owner's next message (D30, reading f), and "just
  before posting" means within the hour before. On the opening's other pages (step 6): the filters of
  Statements take a press on "Show"; a note at a proof step opens in the row of that step; a look made at
  an earlier wording says so; Feedback's row of parts jumps to each part; over the points on statements
  Feedback says that a point is answered and how, not that it was right; an opening with no text waiting
  shows in the side bar what its records hold. On the pages of ideas (step 7): the filters are
  Domain, Stage reached and a search; every idea has a page; a second move of an idea replaces the first
  while Claude has not read it, and a row moved back leaves no request; "Stop it" asks for the reason in a
  fold and is undone on the idea's page; a stopped idea shows at once under Set aside as stopped by the
  owner, and the record of ideas changes only when Claude carries it out; "filed under Known techniques"
  is not built. On Exploration (step 8): the run is named in words, with no chooser; every press in the
  builder of a step loads the page again; "Steps of my choice" cannot be pressed before a step is chosen,
  and taking another choice drops the chosen steps; a step taken before says so; four sentences that name
  a day are left out or reworded; a run that is going shows on the page itself with its pause and its
  stop, not on a page of its own; the row of the log an idea's page leads to is marked. Two differences
  of step 7 are closed by step 8: under an idea now stand where its step started and its techniques, and
  Summary says whether anything is running. With the examples and the key (step 9): the examples are a
  project of their own, opened at their own address, and say that they are made up in one band at the top
  of each page; the search of hundreds is one made-up run with its made-up ideas named as such; a search
  of more than 40 steps folds by a rule, with "Where to start next", and the sketch's four controls over
  the tree are not built; two tables fold with it; the card "How the filter works" counts from the
  records; the key explains trouble in one table of three marks. 49 differences in all.
- **The page of a posted text, as sketched** (D32; point 26 of the critic's round in
  `docs/testing/critics/interface-built.md`): changed (waiting for a decision). The sketch is
  `docs/design/interface/sketches/text-posted.html`, pictured in
  `docs/design/interface/captures/text-posted.png`: the text exactly as it went, when it went and what
  Claude did just before, the owner's yes as used, where the hub's answer will show, and a place to say that
  something in it reads wrong. It is asked on the page For you; nothing of it is built. The other state with
  no design, an opening's first day (point 31), is drawn when an opening is next handed over.
- **How hundreds of ideas are filtered down to a handful** (D29, D30): Claude's proposal is drawn on the
  example page of Ideas (`docs/design/interface/captures/ideas-many.png`): an idea is set aside with one
  of five reasons, the candidates stand above a line the owner can move, and the rest is grouped by its
  reason. Two guesses of Claude's go with it: an idea that was set aside can still be the start of a step
  (run 1 has one: the idea of step 2), and Claude filters first while other models look only at the
  candidates. No run has made hundreds of ideas, so none of it is tried. The plan builds the record and
  the page so that the reasons can change.
- How ideas are stored, how a later question gets its yes, and the suite's name: three things left open from
  the first plan, none of them needed for the screens. The shape of the ideas record is a draft and is read
  unchanged for now (`tasks/<id>/ideas.json`). A question to another model gets its yes from the owner each
  time, unless they give a standing one. The suite has no name yet. The record of ideas gets its first
  numbered version in step 7 of the plan `docs/plans/interface-1.md` (D30).
- Whether another model looks at the statement S17 (noise and restrictions, checked by Claude alone on
  2026-12-30): Claude's view is that it needs a look only before it goes into a text for the hub, and it is
  in none.
- Which model explores: settled when an exploration is planned (D23). One model or two for a look is
  answered (D24, 2026-12-30: Opus 5.5 alone, at Claude's own thinking setting).
- A model of another maker for the last look (D19, D21, D24, D25): whether one is ever tried is the one
  thing about handing in that still waits. Two trials are finished (2026-12-30; reports
  `docs/testing/reports/hand-in-trial-1.md` and `hand-in-trial-2.md`). Nothing was posted. The second opened
  the sources the hub's question asks for and tried a look that is shown that question. The three questions
  of its page are no longer put to the owner; Claude's own answers are in D25. What is done next is answered
  (the go-aheads of 2026-12-30, 22:28).
- What becomes of a colleague's suggestion that is taken: round 1's are recorded with Claude's answers
  (`tasks/475edf736ec8/colleagues/round-1.json`) and are in no list of ideas; how ideas are stored waits,
  above.
- The sources round 1 named that Claude could not open: six works are opened and their passages kept
  (2026-12-30, `tasks/475edf736ec8/references.json`), by direct download, with no helper. Not opened, because no open copy
  could be had that way: Boppana 1989, Dubiner and Zwick's two papers, one paper on formulas with few
  negations, and the two works the noise paper points to. A page-reading agent for them would need the
  owner's yes each time (the cheapest model would do); Claude has not asked for one.
- The two hub texts on hold (D13): the approved note for the slice-of-clique question
  (`tasks/184b0b566a05/`), and an early draft finding for the monotone-formula question, which was never
  approved (`tasks/475edf736ec8/draft-hub-finding.txt`). The second trial's text for that question, with its
  sources, is the one that goes (`tasks/475edf736ec8/hand-in/trial-2/text.txt`): the owner said yes to
  posting it once the hub is back (the go-ahead of 2026-12-30, 22:28). The first trial's text is not posted.
- Which tasks to try next, and how many at a time, once the pause ends.
- og's settings: updating itself between tasks (off now), hiding the GitHub login (shown now), og's news hook (not
  installed).
- Installing a SAT solver for exact sizes beyond the reach of the present search.
