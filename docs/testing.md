# Testing: the map

How this project is checked, and where everything lives. The rules behind it are the dev-protocol
(`~/.claude/skills/dev-protocol/SKILL.md`); this page is the project's own part.

## The kinds of check

| Kind | Where | Run with | What it is for |
|---|---|---|---|
| fast tests | `tests/<area>/` | `python3 tools/verify.py --tier step` | the suite's logic, contracts and invariants; seconds |
| slow tests | `tests/slow/` | `python3 tools/verify.py --tier plan` | real Lean compiles through `og lean` and `mlock heavy`; minutes |
| command-line tests | `tests/cli/` | part of the fast tests | every command on a small made-up opening (`tests/project.py`), wired as the real suite is, with a harmless program in the model's place |
| e2e checks | `tests/e2e/` | part of the plan tier | the suite started as a real program: on the made-up opening, and by the launcher on the real records; the pages served for real and opened by the Windows browser |
| page tests | `tests/views/`, `tests/web/` | part of the fast tests | what each page says, by tables of cases on made-up records; the served pages, asked as a browser asks them; the guard in front of every press |
| pictures of the pages | `docs/screens/` | `python3 tools/devenv.py run python tools/capture.py` | one picture of every built page, for the owner and Claude to look at the same thing |
| the real records | `tasks/`, `critic-lab/` | part of the plan tier | `suite validate`, `suite checks`, `suite numbers`: they hold together, every declared check stands, every number has its source |
| meta tests | `tests/meta/` | part of every tier | the layout itself and the rule that no part of the suite imports one above it |
| research checks | `tasks/<opening>/checks.json` | `suite check` | the declared, re-runnable checks behind each claim; their results are in `checks/results.jsonl` |
| critic gates | `docs/testing/critics/` | by hand | experience no test can judge: the sketches of the interface (`interface-sketches.md`), and the built pages pressed by a critic (`interface-built.md`) |
| iteration loops | `docs/testing/loops/` | one JSON line a round | every measure-and-change loop on the software |
| colleague rounds | `tasks/<opening>/colleagues/` | `suite round` | an opening shown to other models as colleagues: who was asked, what each said, and Claude's answer to every point; its runs are in `runs/` |
| the critic lab | `critic-lab/` | `suite` commands | experiments on ways of checking a claim with other models: the items tried on critics, their answer key with the checks behind it, and each experiment's list of questions; its runs are in `runs/` |

Research scripts in `tasks/` are not part of the test suite: each is guarded by a declared research check.

## The research checks

A claim's evidence names checks; each is declared once in its claim set's `checks.json` and run by the suite.

    python3 tools/devenv.py run suite checks                         where every declared check stands; nothing is run
    python3 tools/devenv.py run suite check <claim set>              run all of a claim set's checks
    python3 tools/devenv.py run suite check <claim set> --stale      run only those with no result, or out of date

- **A Lean check** compiles a copy of the file with an audit added: every theorem the check names must exist and
  rest on the three standard axioms only. Without the audit a proof left out with `sorry` passes `og lean`
  (tried; the recorded answers are in `tests/fixtures/og/`).
- **A script check** runs the script on a copy of the files it declares and no others, under its time limit.
  It passes when the script ends without an error and every value expected of it is in the file it wrote
  (exactly, within a band, or a count). A passing run leaves the files it wrote in the claim set.
- **A result** is pass, fail, or could not run (the program is missing, the time ran out, the tool broke). Every
  run is added to `checks/results.jsonl` with the fingerprint of every file it could read and never changed
  afterwards.
- **Stale**: a check stands by its latest result. That result no longer speaks for it once a file it read, a
  file it left, or its declaration has changed; `suite checks` says which.

## The number trace

A text that states numbers (a finding or a note before it is posted) has a file of declared sources beside it,
`findings/<name>.sources.json`. Every decimal in the text must name where it comes from:

- **output**: a value in a JSON file that a declared check wrote, by its address in the file. It holds only
  while that check holds (passed, and not stale).
- **formula**: a short formula such as `ln(5)/ln(1.5)`, worked out by the suite's own small reader
  (`src/suite/domain/formulas.py`): numbers, `+ - * / ^`, brackets and `ln`, `log2`, `sqrt`. The text is never
  run as code.
- **given**: a number taken as given (a theorem's number, a figure from a table no check makes), with the
  reason. Nothing checks it, and every report lists it as not checked.

    python3 tools/devenv.py run suite numbers [<claim set>]          trace every text with declared sources

A value gives a number when, rounded to the places the text writes, it is the number: 3.96936 gives 3.9694 and
3.969, not 3.9693. A source says how many times the text holds its number, and can name the words it stands in
when the same numeral means two things. Refused: a decimal with no source, a source whose value is not the
number, a declared number that is no longer in the text, a file no declared check writes. A whole number
needs no source and may have one. Nothing is stored: the trace is worked out from the files each time.

## The sources

A sentence about the literature stays only with its source opened and the passage kept. A claim set's
`references.json` (`src/suite/domain/references.py`) holds each source that was opened: the work, where and
when it was read and by whom, the passages kept (each with its place in the work and its exact words), and
the kept copy: the text taken from the paper that was read, under `data/sources/<reference>/`, with its
fingerprint. The copies are other people's work and are not tracked. A piece of evidence from the literature
names its reference and passages; `suite validate` refuses a name that is not there; the `scope` look is
shown the passages word for word.

    python3 tools/devenv.py run suite sources [<claim set>]          hold every kept passage against its copy
    python3 -I tools/papertext.py <the PDF> <where the text goes>    the text of a downloaded paper

For each passage the answer is one of: **found**; **not found** (the words are not in the copy); **the copy
has changed** (its fingerprint is no longer the one recorded); **no copy on this computer**; **no copy was
kept**. Only "not found" and "changed" fail: a copy that is not here shows nothing either way. Words are
compared with white space and control signs left out (the text of an old PDF breaks words where the page did,
and has a control sign where the page has a digit) and with the letters a PDF joins into one sign taken apart;
nothing else is forgiven, so a passage is copied from the kept
text and not typed from memory. Where the text of a copy does not carry what the page shows (an exponent
written on the line, digits the text lost), the passage says in `shows` what the page shows, read by eye; no
machine holds that part, and it is said as such wherever the passage is shown.

## Trust status

How far a claim can be trusted is worked out from the records each time (`src/suite/domain/trust.py`), as four
separate answers that do not move each other:

- **support**: each kind of our own evidence with its reach, such as "by hand for the whole statement; Lean
  for a part; script on instances"; and in one word: checked (a check that can be run again covers the whole
  statement), partly checked, by hand, cited, idea only. A claim is cited when nothing of our own stands
  behind it and every source from the literature it names was opened; one source known from a summary
  only, and it is an idea again.
- **freshness**: the worst of the checks the evidence names: fresh, stale, never run, could not run, a check
  fails. A result on files that have changed since is stale, whatever it was.
- **attack**: untested, looked at in an earlier wording only, attacked in part with nothing open, attacked
  with nothing open, an open objection, refuted. It comes from the claim set's `reviews.json`: one entry for
  each look another model took at a claim, with its objections and what became of each. An objection counts
  whoever raised it; having been attacked with nothing found counts only from a critic, so a colleague's
  agreement changes nothing. A review says what part of the statement the look was of when it was not all
  of it (a blind forecast of two of a claim's numbers); until a critic has looked at the whole statement,
  the claim shows as attacked in part.
  - **A look is of one wording.** Every review names what stands for the statement as it was worded for
    that look. When the statement is worded anew, the look stays in the record and counts for nothing; an
    objection it raised stands until it is answered by hand.
  - **A look is recorded by a command, from its kept run:** `suite look <claim set> <claim> <run>`. What
    the critic objected to is recorded as open. `suite validate` names every look an experiment asked at
    a claim of an opening that is in no review, and a test holds the real records to that
    (`tests/services/test_looks.py`). Before 2026-12-31 this step was made by hand, and five looks of the
    second hand-in trial were never recorded.
- **known**: not looked, not found in the sources opened, known with the source opened, known from a summary
  only, stated on the hub; "a part only" when that is all the source covers.

The label typed by hand is kept beside it. Where an idea's typed status word differs from what the evidence
recorded for its claim comes to, that is listed as a difference for a person to settle.

## The command line

    python3 tools/devenv.py run suite status [<claim set>]           each claim's four answers beside the typed label
    python3 tools/devenv.py run suite show <claim set> <claim>       one claim: statement, proof, evidence, how it stands
    python3 tools/devenv.py run suite check <claim set> --claim <claim> [--stale]   the checks one claim's evidence names
    python3 tools/devenv.py run suite ask <recipe> <claim set> <claim> --model <model> --dry-run

Every command answers in JSON with `--json`. It ends with 0 when all is well, with 1 when something does not
hold, and with 2 when it refuses (the reason on the error stream).

- **A dry run** of a question prints all that would be sent (the system text, the prompt, the shape the answer
  must have), its estimate in tokens, and whether a yes of the owner's covers it as things stand. It is written
  to `runs/previews/` and nothing is sent. It needs no yes: it is what a yes is asked for with. Without
  `--dry-run` the door refuses a question that no yes covers.
- **What a critic is shown** is made of a claim's statement and the numbered steps of its proof and of nothing
  else (`src/suite/critics/views.py`): not its title, the label typed by hand, its evidence or where it was
  written down. A recipe (`src/suite/critics/`, one module each, listed in `table.py`) is handed that view and
  never the claim. The first recipe is `attack`.
- **The command-line tests** never reach a model: the made-up project names a program of its own in the model's
  place, which writes down what it was handed and prints a made-up answer.

## The critic lab

    python3 tools/devenv.py run suite checks critic-lab/keys          where the checks behind the answer key stand
    python3 tools/devenv.py run suite check critic-lab/keys --stale   run those that need it
    python3 tools/devenv.py run suite ask attack critic-lab/planted L-3 --model opus --dry-run
    python3 tools/devenv.py run suite experiment first-look           what each question came to; the scoreboard
    python3 tools/devenv.py run suite experiment first-look --ask-next --dry-run    read the next question

- **The items** (`critic-lab/planted/claims.json`) are five claims with proofs in numbered steps, written by
  hand from the project's own claims: two sound, three with one known mistake each (a missing hypothesis, an
  unjustified step, an algebra slip). Two of the three have their sound version among the five, word for word
  but for the mistake, so that a critic's answer can be compared on the pair.
- **The answer key** (`critic-lab/keys/key.json`) says which is which, names the faulty steps and what is
  wrong with them, and names for each planted mistake the check that tells the item from its sound version.
  Those checks are declared research checks like any other (`critic-lab/keys/checks.json`), so a key whose
  script has changed shows as stale.
- **No critic is shown the key.** Three things keep it so, each with its tests: a view is made of a claim's
  statement and steps only; the key lies in a folder that holds no claim, and `suite validate` reports a key
  found beside claims; and the part that makes what a critic is shown may not import the key's record shape
  a whole claim set, or the scoring of an experiment (`pyproject.toml`, `[tool.suite.unseen]`, checked by
  `tests/meta/test_layers.py`).
- `suite validate` holds a key against its items: every item keyed once, every faulty step a step the item
  has. `tests/critics/test_planted.py` reads the real lab: the key fits, each telling check passes and is
  fresh, the five items differ in nothing but their mathematics, and no word that would give an item away
  is in what a critic is sent.
- **An experiment** (`critic-lab/experiments/<id>.json`) is a list of questions, each a recipe, a claim and a
  model, with the run that answered it. `suite experiment <id> --ask-next --yes <id>` puts one question a
  call through the door and writes the run down, a failed one too. What each answer came to is worked out
  each time and stored nowhere: an attack on a lab item is held against the key, a forecast against our own
  numbers (`ours`, a formula the suite works out, with the band a model's number may lie in).
- **Only the model asked answers.** The makers' safeguards can decline a question in a model's place (seen
  on the first questions to Opus 5.6 and Sonnet 5.6: a combinatorics proof flagged as cryptanalysis), and
  Claude Code then hands the question to another model unless told not to. The door tells it not to
  (`CLAUDE_CODE_NO_MODEL_FALLBACK` in `src/suite/models/claude_code.py`), reads a decline as one, and counts
  what every model took. Such a question shows as "declined by the model asked", and whatever another model
  wrote in its place counts for nothing. Both real outputs are kept, cleaned, in
  `tests/fixtures/claude_code/`.
- **An objection counts only once it is read.** Whether an objection is the mistake the key names cannot be
  told from a step number, so each is read by hand and the reading is written beside the question with what
  settles it (`reading`, `settled_by`). Until then the question shows as "to be read". The rules are at the
  head of `src/suite/domain/experiments.py` and in the table of cases in `tests/domain/test_experiments.py`.
- **Two recipes, two views.** `attack` is shown a claim's statement and steps; `forecast` is shown only the
  question written for the claim and the names of the numbers wanted, never the statement or a number of
  ours. `tests/critics/test_first_look.py` reads the real experiment: its 16 questions are the first three the
  plan names and then the ones the owner decided on (D17), each can be asked, and no forecast it sends holds
  our answer.
- The lab's folders `planted` and `keys` are claim sets; `experiments` is not, and is not read as one
  (`LAB_CLAIM_SETS` in `src/suite/app.py`).

## Colleague rounds

    python3 tools/devenv.py run suite round <claim set> <round>                        what each colleague said, Claude's answer to each point, the tally
    python3 tools/devenv.py run suite round <claim set> <round> --ask-next --dry-run   read the next colleague's question
    python3 tools/devenv.py run suite round <claim set> <round> --ask-again <model>    once more to a colleague whose run brought no answer
    python3 tools/devenv.py run suite read-again <run>                                 read a stored run anew from its kept output; nothing is sent

- **A round** (`tasks/<opening>/colleagues/<id>.json`) names the colleagues of an opening, each with the run
  that answered it, and holds Claude's answer to each point. `--ask-next --yes <id>` puts the round's
  question to one colleague a call through the door and writes the run down, a failed one too.
- **A colleague works as Claude itself does** (the owner's decision D18): at the thinking setting `xhigh`,
  and with no limit of ours on what it may write; the one limit is its maker's (`most_written` in
  `config/models.toml`). A yes may say `tokens = "no ceiling"`; the door then refuses nothing for what a
  question may take, still counts the questions, and reports what each took.
- **A reply cut off at the limit ends the run.** Claude Code tells a model whose reply was cut off to
  resume and starts it again, up to three times, and each time the model thinks from nothing. The runner
  reads the program's output as it comes and stops it at the first such message, so a question costs at
  most what was sent and the most the model may write, once. A run stopped for this, or for hanging past
  the hour, is written down with what it started with and what it had taken until then, marked as lower
  bounds.
- **Asking again** is never the suite's own choice. `--ask-again <model> --yes <id>` puts the same question
  once more to a colleague whose last run brought no answer, for when the owner has said so; the earlier
  runs stay in the round's file and are shown with what they took.
- **What a colleague is shown** is the opening's log (every file its claims are written down in), its ideas
  put in words, and the technique library's page from its index on (`src/suite/colleagues/views.py`), and
  nothing else: no claim's record, no review, no check's result, no key. The part that makes it is under
  the same rule as the critics' (`[tool.suite.unseen]`): it cannot import a whole claim set.
- **The points** (something to try, a weak place, a known result) are read out of the runs each time, so the
  round's file cannot misquote a colleague. A run that was declined, failed, used another model or is not
  in the shape asked for gives no points and says why.
- **Claude's answer to a point** says whether it is taken and why, whether it was already in what the
  colleague was shown (and where), and what a first check found, if one was made. The tally by colleague is
  counted from these each time: points, new, taken, surviving a first check.
- **Nothing a colleague says moves a claim's trust by itself.** A weak place that stands is written into the
  claim set's `reviews.json` as an objection like any other; a colleague's agreement counts for nothing.
- `suite round` ends with 1 when the records do not fit: a run that is not in `runs/` or is not the round's
  question to that colleague, or an answer to a point no colleague made.

## The pages

`suite serve` serves the pages on this computer only (`http://localhost:8767/` unless `--port` names another).
It holds the port before it gives the address; a port another program has is refused in plain words.
Claude starts it when there are pages for the owner to look at (D31).
It is started through `mlock lock`, as anything that holds a port is:
`mlock lock suite-pages --why "the suite's pages" -- python3 tools/devenv.py run suite serve`.

- **Two parts.** A view (`src/suite/views/`) says what a page says, as a typed record with no HTML in it; it is
  tested by tables of cases with nothing running. The web face (`src/suite/web/`) lays a view out with a
  template and adds no words that depend on the records.
- **The map.** `src/suite/views/site.py` lists every page the sketches draw, with its address once it is built.
  The side bar, the tabs and the routes are read from it. A page with no address is grey and leads nowhere:
  "sketched, not built".
- **A page can never act.** The web face may import the views and nothing else of the suite, and the views only
  the records and what reads them (`tests/meta/test_layers.py`). The pages are made from what reads and nothing
  else (`Suite.pages` in `src/suite/app.py`), and `tests/web/test_cannot_act.py` serves every page with each
  part that could post, ask a model, start an agent or run a check replaced by a trap.
- **A press nobody made** (`src/suite/web/security.py`, `tests/web/test_security.py`). Every request must name
  this computer as its host. A request that changes something must come from a page of this program: its
  origin is the program's own, and its form carries the token of this run. Anything else is refused before any
  page is made. Every answer carries headers that let a page load nothing from outside, run no script written
  into it and sit in no frame; no page carries a script or a style of its own.
- **Words from outside stay words** (`tests/web/test_pages.py`). Every value a template writes is escaped. The
  test puts text that would be markup, a handler, an address or template code into an opening's name and into
  a record's error, and finds it on the page as words and as nothing else. No template may switch escaping off
  or mark a value as safe; a test reads the templates for it.
- **Kept in mind.** The program reads a record again only when a file has changed
  (`src/suite/store/remembered.py`): it keeps what it read with each file's size and time of writing. Measured
  on the real records through `mlock quiet` on 2026-12-31: a page answers in about 65 ms (324 ms the first
  time), against 145 ms for reading one opening afresh.
- **The hub's state** in the bar is what Claude's last look found (`hub/looks.json`), with the time. A page
  never looks. `suite hub --found on|off` writes a look down with the time of the clock; `suite hub` says how
  the last one found it.
- **Each new rule was shown to fail once** (2026-12-31): the token, the origin, the browser's own mark of where
  a request came from, the host, the headers, escaping switched off, one value marked safe, the web face
  importing the door to other models, the pages made with that door, a record never read again, a page that is
  not built given an address, and a look written out of order. Each was caught by its tests.

## The desk

The owner's desk is the record of what they keep, send, stop and take back on the pages. A page writes the
owner's word there and does nothing else; Claude reads it with `suite desk` and acts in the conversation.

- **What a press counts for** (`src/suite/domain/desk.py`, `tests/domain/test_desk.py`; the plan's choice 3).
  A stop holds from the press. Everything else (an answer, a note, a request) waits until Send. A yes to a
  post, to an agent or to a question to another model counts only once the owner has written to Claude after
  giving it; lifting a stop on one of the three is such a yes, so that stop goes on holding until then. The
  rules are functions of values, tested by a table of cases with nothing running.
- **How an entry stands:** kept, sent, picked up, answered, taken back. One answer a question, one stop a
  thing, one request of a kind a thing: a later one takes the earlier one's place. Notes stand side by side.
- **Two sides that cannot do each other's part** (`src/suite/services/desk.py`). The owner's side keeps,
  sends and takes back; it is what the pages will be handed. Claude's side reads and answers; it is what
  `suite desk` is handed. No command of the command line can keep, send or take back, and a test holds the
  command's options to that.
- **Reading is picking up.** `suite desk` shows Claude what was sent or stopped and marks it picked up in the
  same step, so nothing Claude has read can leave the desk without a trace: taking it back afterwards shows
  as taken back and is told to Claude. What Claude was never shown goes as if it had not been written. Of
  what the owner keeps and has not sent, Claude is shown the number and nothing else.
- **Where it lies** (`src/suite/store/desk.py`, `tests/store/test_desk.py`): in the suite's own folder on
  the Linux side (`~/.local/state/suite/pnp/desk/`), never in the project's folder, which is a public
  repository. The store refuses a place inside the project when it is made, also through a link. A change is
  read, made and written as one step under a lock, so a page and Claude never lose each other's change.
- **The line as a turn begins** (`tools/turn_line.py`, wired to `UserPromptSubmit` in `.claude/settings.json`).
  Claude Code runs it when a turn begins. It prints the one line the suite wrote with its last change (every
  stop the owner has not taken back, and how much Claude has not read; nothing when there is neither) and
  writes down the time, which the suite reads as the time of the owner's last message. It carries and does
  not judge: it knows nothing of the record. Measured through `mlock quiet` on 2026-12-31: about 41 ms a
  turn. A turn Claude Code began itself leaves no time, as far as the program knows how such a turn begins:
  a piece of background work ending, and a helper handing its report back. The second was not known until
  2027-01-01, when a critic's report was noted as the owner writing; the three cases added to
  `tests/store/test_desk.py` failed before the mend. The rule for a yes to a post, an agent or a question to
  another model does not rest on this note alone (W-7).
- **It may never hold up what the owner types.** The wired command does nothing when the file is missing and
  always ends with 0, and the program itself ends with 0 whatever goes wrong; `tests/meta/test_hooks.py` and
  the tests that run the program for real hold both to it. The file must not be renamed or removed while it
  is wired: unwire first, remove later.
- **What the time of the owner's last message rests on.** Claude Code also begins turns by itself (a helper
  reporting back, a scheduled task, a message from another session) and does not say who began one. The
  program leaves no time for the one such beginning it knows, a helper's report. So the suite's answer is
  the first check and not the only one: Claude acts on a yes to one of the three only in a turn that began
  with the owner's own message, and `suite desk` says so beside every such yes.
- **Each new rule was shown to fail once** (2026-12-31): a stop that waits for the owner to write; what is
  kept counting before Send; a yes to one of the three counting without the owner's message; a message before
  the yes taken for one after it; a lifted stop on a post free at once; a place inside the project taken; the
  place compared without following links; a reading that picks nothing up; what Claude has read gone without
  a trace; what is not sent shown to Claude; a helper's report taken for the owner writing; the program
  ending with the code that refuses what was typed; the wired command without its guard for a missing file;
  the wired command ending with the program's own code. Each was caught by its tests.

## The text that waits

A text on its way to the hub is a file of an opening with a record beside it (`hand-in/<name>/text.json`):
its lines, the word for how each sentence is known, the statements it uses, the looks other models took at
it, the owner's yes and the exact text that yes was for.

- **The ten conditions** (`src/suite/domain/ready.py`, `tests/domain/test_ready.py`) are functions of values:
  the record, the exact text, where the checks stand, the last look at the hub, the owner's stop and the list
  of private strings go in; each condition's state and one word for how the text stands come out. A table of
  cases makes each condition fail in turn and holds that it is the one not met. The conditions' wording is
  held against the process page's own.
- **The exact text.** A yes, a look and each of Claude's readings name the fingerprint of the text they were
  of. A changed text ends the yes. A look at an earlier wording counts only when the record says what was
  changed since, for the text as it now stands; the condition then says so on the page.
- **The owner's word** is a stop on their desk under the text's name: "Take my yes back" and "Hold it" are
  in force from the press; "My yes stands" lifts the stop, and because it held back a post the yes counts
  again only once the owner has written to Claude (`How.STANDS_AGAIN`). `suite text` gives Claude the same
  answer the page shows and ends with 1 while the text may not go.
- **A page reads and cannot act.** The pages are handed where checks stand by something that cannot run one
  (`services.checking.Standings`), and the owner's side of the desk. `tests/web/test_cannot_act.py` serves
  the text page and keeps a press with the door to other models, everything that runs a check, Claude's side
  of the desk and what writes down a post each replaced by a trap.
- **The form** is plain: three buttons, a note, the text's name and the fingerprint the page showed. A press
  for another wording than the page showed, a field the page does not send, a note over 2,000 characters or
  a press without this run's token keeps nothing (`tests/web/test_forms.py`, `tests/web/test_text.py`).
- **The real records** (`tests/services/test_texts.py`, `tests/store/test_texts.py`): the second trial's
  text is cut by its recorded lines, stands as approved and waiting only for the hub, and each look's
  recorded fingerprint is that of the text in its kept run's question. Nothing is written by these tests.
- **In the real browser** (`tests/e2e/test_text.py`, with `tools/browser.py`): "Take my yes back" is pressed
  in the Windows browser on a made-up project; the page, the opening's line and `suite text` all say it is
  stopped, and "My yes stands" undoes it. This check found that every press from a real browser was refused:
  the pages told the browser to say nothing of where a request came from, so it sent the program's own forms
  as coming from nowhere. The header now names this program alone.
- **Each critical rule was shown to fail once** (2026-12-31): 25 rules broken in turn, among them a yes
  counting for a changed text, a stop not holding, a lifted stop freeing the post at once, a text going with
  a condition not met, with the hub off, with the question not read again or found changed, with a private
  string in it, with no list of private strings, each of the first nine conditions always met, a press for
  another wording kept, and the pages handed what runs a check. Each was caught by its tests.
- **Measured** through `mlock quiet` on 2026-12-31, over the real records: the text page answers in 39 ms
  (median of 15; slowest 135 ms), and in about 1 s as the first page after the program starts.

## For you

For you shows what waits for the owner's word and keeps what they press. The questions are a tracked record
in Claude's wording (`desk/questions.json`); the owner's choices and notes lie on their desk, outside the
project.

- **The record of questions** (`src/suite/domain/waiting.py`, `tests/domain/test_waiting.py`): a question's
  pick is one of its choices, and a choice that is a yes to a post, to an agent or to a question to another
  model is marked so. `tests/store/test_waiting.py` reads the project's own record and holds it against the
  decision log: every entry begins an entry of "Waiting for the owner", every entry of that list is named,
  and Claude's pick is never such a yes.
- **What a press keeps** (`src/suite/views/for_you.py`, `tests/views/test_for_you.py`) is a function of the
  question, what the desk holds about it, the choice and the note: a table of cases. A question holds one
  thing not sent (a choice with its note, or a note alone); pressing exactly what was sent keeps nothing.
- **The presses through the pages** (`tests/views/test_for_you_page.py`): kept is not sent; Send sends
  nothing twice; "Claude's pick for the rest" leaves out a yes to one of the three and what the owner chose;
  a stop is not taken back from the list; a note at a place the pages do not have is refused. The rule the
  desk rests on is held here from the page to Claude's side: a yes given on a page counts only after the
  owner has written to Claude.
- **Served** (`tests/web/test_for_you.py`, `tests/web/test_forms.py`): every press is a plain form with the
  token of the run; without it, from another site or as a link it presses nothing; a form with a field the
  page does not send is refused; a press leads only to a page of this program; the owner's words and the
  record's words stay words.
- **Nothing acts, nothing of the owner's is written into the project** (`tests/web/test_cannot_act.py`): the
  whole round (choose, note, pick, send, take back, clear) is made with everything that can act replaced by a
  trap, and afterwards no file of the project has changed or holds the words that were written.
- **In the real browser** (`tests/e2e/test_for_you.py`): a choice, a folded question, a note on something
  Claude decided and on a line of the text, Send; `suite desk` shows nothing before Send and each thing
  after, with the yes to another model waiting for the owner's message; Claude's answer shows on the page.
- **Shown to fail once** (2026-12-31): eleven rules were broken in turn and each was caught, among them a
  guarded yes kept as a plain answer, Claude's pick taking such a yes along, a note at a page that is not
  built, a stop taken back from the list, and a form carrying a field the page does not send. The check
  against the decision log failed for real before the log's entry was brought up to date.
- **Not tested:** the pages with more than a handful of entries on the desk; a second browser window pressing
  at the same moment (the desk's file has one writer at a time, tested in `tests/store/test_desk.py`); how
  the pages read on a narrow window.

## An opening's pages

Summary, Statements, one statement, Evidence and Feedback are read from the opening's records and the log
of questions to other models. Claude's plain-words lines are a record of the opening
(`tasks/<opening>/readings.json`), each tied to the exact wording it was written for.

- **A line and what it reads** (`src/suite/domain/readings.py`, `tests/domain/test_readings.py`): a line
  written for an earlier wording of a statement, an earlier declaration of a check or another text is marked
  so, and a line about something that is not there is a fault of the record. `suite readings`
  (`tests/cli/test_readings.py`) lists every line with whether it fits, and ends with 1 while one does not.
- **The log of questions, read lightly** (`src/suite/store/runs.py`, `tests/store/test_runs.py`): only when,
  which model and in which role. What a model printed and the folders beside the records are never opened.
- **What every page of an opening says alike** (`src/suite/views/opening.py`, `tests/views/test_opening.py`):
  a statement's short name, its marks, the trust bar, who looked and when.
- **Each page as a table of cases on a made-up opening** (`tests/opening.py`; `tests/views/test_summary.py`,
  `test_statements.py`, `test_evidence.py`, `test_feedback.py`): the eight stages and what is next, state by
  state; the filters; a proof's steps with their notes; checks that pass, fail or are out of date; points
  open and answered; an opening that holds nothing says so.
- **The presses** (`tests/views/test_opening_pages.py`, `tests/web/test_opening.py`,
  `tests/web/test_forms.py`): a request ("Run all again") is kept on the desk and waits to be sent; one the
  page does not offer as things stand is refused and nothing is kept; a note at a statement or a step that
  is not there is refused; a form with a field the page does not send is refused.
- **Nothing acts** (`tests/web/test_cannot_act.py`): the six pages are served and a request for checks is
  kept with everything that can act replaced by a trap. No check runs and no file of the project changes.
- **The real records** (`tests/e2e/test_pages.py`, `tests/store/test_claimsets.py`): every built page of the
  opening in hand and of the two older ones answers and says of nothing that it cannot be read; the real
  lines are about things that are there.
- **Shown to fail once** (2026-12-31): ten rules were broken in turn and each was caught. Among them: a line
  for an earlier wording shown as current (for a statement, a check and the opening), a page not drawing
  the mark, a request kept while it is switched off, a note at a step the proof does not have, and the
  log's reader looking into the folders beside the records.
- **Measured** (2026-12-31, on a quiet computer): each of the seven built pages answers in 0.03 to 0.17 s.
- **Not tested:** the pages in the real browser beyond the pictures (no press on them is driven through the
  browser yet; step 9 does that); an opening with hundreds of statements or looks; a check that fails or is
  out of date in the real records (only in the made-up opening); how the pages read on a narrow window.

## The ideas of an opening

The record of ideas (`tasks/<opening>/ideas.json`, version 1) says of each idea which step of which run made
it and where it stands: a candidate, kept below the line, or set aside under one of the record's own reasons.
The pages (Ideas with its map and its attempts, and a page for each idea) show it with the owner's word on
top, and never write it: a move, a move of the line and "Bring back" are requests on the desk, a stop is in
force from the press, and Claude carries each out with `suite ideas`.

- **The record and every change to it** (`src/suite/domain/ideas.py`, `tests/domain/test_ideas.py`): a record
  that does not hold together is refused (an idea twice, a rank missing or twice, a candidate ranked after
  an idea below the line, a reason or a domain the record does not list); the order; a moved row; an idea
  brought back is the last candidate; the line; setting aside; how far an idea got, as a table of cases.
- **The real record** (`tests/store/test_claimsets.py`): the 14 ideas are read whole and written back byte
  for byte, and each was made by the step the exploration log gives it.
- **Claude's lines on ideas** (`tests/domain/test_readings.py`, `tests/cli/test_readings.py`): a short name,
  a line and what is gained, tied to the idea's statement as worded; `suite readings` lists them.
- **The pages as tables of cases on a made-up opening** (`tests/views/test_ideas.py`, `test_idea.py`,
  `test_idea_map.py`, `test_summary.py`): the order; the counts against the record; a moved row, one taken
  back, one that no longer fits the record; an idea brought back; the line; a stop and its lifting; the
  filters; 300 made-up ideas keep the candidates on top, show the rest a part at a time and group those set
  aside by reason; the map draws every idea, statement and the text once; Summary names the first three.
- **The presses, served** (`tests/web/test_ideas.py`, `tests/web/test_forms.py`): a move is kept as a request
  and shown at once; a second move of an idea replaces the first, and a row moved back leaves none; a press
  the page does not offer, a stop of an idea that is stopped or set aside, a lift with no stop, a wrong token
  and another origin are refused with nothing kept; what a record or the owner wrote is shown as words.
- **Nothing acts, and the record is not written** (`tests/web/test_cannot_act.py`): the pages of ideas are
  served, and an idea is stopped and the stop lifted, with everything that can act replaced by a trap; not
  one file of the project changes, and the owner's reason is on their desk only.
- **The command** (`tests/cli/test_ideas.py`): `suite ideas` lists the ideas by where each stands and writes
  nothing; each change is carried out and leaves the rest standing; a change that does not fit is refused
  with exit 2 and the record untouched.
- **The real pages** (`tests/e2e/test_pages.py`): Ideas, its map, its attempts and the page of one idea
  answer from the real records; an opening with no record of ideas says so.
- **Shown to fail once** (2027-01-01): fifteen rules were broken in turn and each was caught. Two were not
  caught at first (a request taken back after Claude had read it still moved its row; an idea could be
  stopped twice with only the refusal's words differing); a case was added for each, and both are caught.
- **Measured** (2027-01-01, on a quiet computer): Summary, Ideas, the map, the attempts, one idea and
  Statements answer in 0.10 to 0.31 s.
- **Not tested:** a press on these pages driven through the real browser, beyond the two pictured (step 9);
  the page of hundreds of ideas as a picture (its structure is tested and was read as words; step 9 shows
  it as an example); a record of ideas with more than one run; how the pages read on a narrow window.

## The search on an opening

A run of the search is a record (`tasks/<opening>/exploration/run-<n>.json`, version 1): for each step where
it started (the opening, or an idea already found), its chain of techniques, the domains its frame collision
set against each other, and the ideas it made. The techniques are read from the owner's manual where it lies,
never copied. The Exploration page shows the runs as a tree, says what is untried, asks what is tried next,
and lets the owner build steps of their own; it never writes a run. Claude writes the steps with
`suite steps`, and the owner's pause or stop of a run holds the next step from the press.

- **The record and its rules** (`src/suite/domain/explorations.py`, `tests/domain/test_explorations.py`): a
  domain comes in only with a frame collision; at most two domains, each once; a step in hand has made
  nothing; the tree, the furthest line, the collisions tried from a start; a run's three changes (a step
  begun, written, the run at rest); where a run and the record of ideas say different things.
- **On disk** (`tests/store/test_explorations.py`, `tests/store/test_manual.py`): a run is read and written
  back unchanged; runs in order; what the log tells of each step; a run against its log and against the
  record of ideas; the manual's techniques, and a manual that is missing.
- **The real run** (`tests/store/test_explorations.py`): run 1 holds together with the record of ideas and
  the log. Eight frame collisions are Claude's reading and marked so; the one technique the record of ideas
  names and the log's line does not (step 6) is listed by name.
- **The page as tables of cases on a made-up search** (`tests/views/test_exploration.py`): the tree against
  the run; a chain with its domains inside the frame collision, and a collision the log does not write
  marked; the four figures; the collisions of the record's domains tried or offered, and a domain added to
  the record adds its collisions; the techniques by the manual's levels; the log step by step; the
  question's choices, costs and Claude's pick in three states of the search; an address understood as far
  as the records know it; each press of the builder as the next address.
- **A built step reaches the desk** (the same file, and `tests/web/test_exploration.py` through the served
  page): it becomes one line of the owner's answer "Steps of my choice"; a second joins it; a step is taken
  out again and with the last one the answer goes; a step the records do not allow is refused with nothing
  kept; "Steps of my choice" is no answer without a step; another choice drops the steps; the steps stay in
  play once sent until Claude has answered.
- **A run that is going** (both files): a pause or a stop holds from the press and is lifted at once; a stop
  takes a pause's place; a hold on a run that is not going, or not there, is refused.
- **The search on the other pages** (`tests/views/test_search.py`): under an idea, where its step started
  and the chain that made it; the filters "Started from" and "Technique"; an idea set aside as a place to
  start from; the link to the step in the log; Summary's three lines.
- **Claude's side** (`tests/services/test_searching.py`, `tests/cli/test_steps.py`): a step is begun,
  written and the run put to rest, each written to the record; a start, a technique or a domain the records
  do not hold is refused; no step begins while the owner holds the run, and `suite steps` then ends with 1.
- **Nothing acts, and no run is written by a page** (`tests/web/test_cannot_act.py`): a step is chosen and
  taken out, a run paused, stopped and freed, with everything that can act replaced by a trap; not one file
  of the project changes.
- **The real page** (`tests/e2e/test_pages.py`): Exploration answers from the real records and the real
  manual for all three openings; the two without a run say so.
- **Shown to fail once** (2027-01-01): seventeen rules were broken in turn and each was caught, the plan's
  own among them (a step that names a domain without a frame collision). One broken line changed nothing
  any test could see and was dropped from the list; it is a second guard on what is already guarded.
- **Not tested:** a second run on an opening beyond the record's own rules; that the log opens at a step in
  a browser other than Edge; how the page reads on a narrow window.

## The states that have not happened, the links, and the presses in the real browser

Some states the pages must show have not happened: the first day of an opening, a run going, a text posted,
an open point, a check out of date or failing, a search of hundreds. `tools/examples.py` makes a project of
its own for them in a temporary folder (the real opening copied, one thing changed in each copy) and serves
it at `http://localhost:8766/`. An opening whose `opening.json` says what of it is made up (`example`) carries
a band "Example" at the top of every one of its pages. Nothing of it is written into this project, and the
owner's manual and private list are linked, never copied.

- **The mark** (`tests/views/test_frame.py`, `tests/web/test_opening.py`): an example opening says so on each
  of its pages, in words and never as markup; a real one on none.
- **A search of hundreds** (`tests/views/test_exploration.py`, `tests/views/test_search.py`,
  `tests/web/test_exploration.py`, on a made-up search of 54 steps): from 41 steps the tree is folded, the
  branches that lead to most candidates first; no step is lost or drawn twice; a branch counts the ideas and
  the candidates under it; "Where to start next" names the candidates no step started from, best first, and
  never one that was a start or stands below the line; the starting points fold after twelve, a collision's
  cell after four steps; "How the filter works" shows only once the ideas set aside are grouped by reason.
- **The key** (`tests/views/test_key.py`, `tests/web/test_opening.py`): trouble is explained with the very
  marks the rows carry, and only what is wrong is red; the words of an opening's mathematics show once its
  readings hold some, as words.
- **A stopped idea on the Text page** (`tests/views/test_idea.py`, `tests/web/test_ideas.py`): the text's
  page names the idea and the statements through which the text rests on it, and stops when it is undone.
- **Every link** (`tests/links.py`; `tests/web/test_opening.py` on the made-up opening;
  `tests/e2e/test_links.py` on the real records and on the examples, through the real program): every link
  on every page that can be reached is followed once; none leads to a page that is not there, to a place
  that is not on its page, or off this computer. A page that builds its links from what is chosen has no end
  of addresses: one of each kind is read. The test is shown to find a dead link.
- **The examples as served** (`tests/e2e/test_links.py`): each of the seven is marked on its pages and shows
  the words of the state it was made up for; `suite validate` holds on each (run by hand, 2027-01-01).
- **The presses in the real browser** (`tests/e2e/test_opening.py`, on the made-up opening): a run paused,
  let go, stopped with a reason that reaches Claude, and freed; a step built chip by chip, added and taken
  out, with the run's record unchanged; an idea moved and put back, stopped and freed, with the text flagged
  meanwhile; the list narrowed by its form; a note at a proof step; the checks asked for and taken back; a
  note on a page.
- **Shown to fail once** (2027-01-01): twenty-one rules were broken in turn and each was caught. One was
  missed on the first try (the key spelling a mark out with words of its own) and its test was tightened.
- **Measured** (2027-01-01, on a quiet computer): the Exploration page of 312 steps answers in 0.7 seconds
  and is 597 KB; Ideas of 312 in 0.3 seconds.
- **Not tested:** the examples in a browser other than Edge; a press on an example page (they are the same
  pages as the made-up opening's, which are pressed); a search of thousands; how the folded tree reads to a
  person, which is step 10's question.

## The pages tried by a visitor (a critic)

A critic gate on built pages needs a reader who presses. Two tools make that possible without the owner's
desk being touched (W-8).

- **`tools/tryout.py`** serves the built pages for a visitor: the real records on a desk made for the
  visit, and the examples beside them. When it is stopped it prints what the visitor left on that desk, and
  both desks are thrown away.
- **`tools/browser.py`** tells a page as a visitor meets it: its address, everything that can be pressed or
  written in, each with a number, and its words; with `--picture`, the whole page as it stands, in pieces.
  `--press <number>` and `--fill <number>=<words>` do what a person's press and typing do, and nothing the
  page does not show can be pressed: a fold is opened first.
- **The check** (`e2e`, `tests/e2e/test_browser.py`, on the made-up opening): the numbers run in the page's
  order; what a closed fold hides is refused until the fold is opened; a list takes only a choice it shows;
  the picture is as wide as a person works and cut into pieces; the command line says `NOT DONE` and still
  tells the page. The rule about hidden controls was broken once on purpose (2027-01-01) and the test failed.
  A link that is a shape of a drawing (a box of the map of ideas) is named by the drawing's words and
  pressed: the tool could not do this at first, which stopped the critic's round of 2027-01-01; the case
  fails on the tool as it was then.
- **Checked by hand** (2027-01-01): on the real Text page a note was kept on a line and the yes taken back
  through the tool, on the visit's desk; the times and sizes of the files of the owner's own desk were the
  same before and after, and no record of the project changed.
- **Not tested:** the tool on a page with a script of its own (the suite's pages have none); a second
  visitor at the same time.

## The tiers

`python3 tools/verify.py --tier commit|step|plan|release` (the protocol, section 2).

| Tier | When | Runs |
|---|---|---|
| commit | every commit (the git hook) | privacy, format, lint, types, the meta tests |
| step | before a turn that changed code ends | privacy, format, lint, types, the whole fast suite |
| plan | when a plan's checklist is done | the step tier, the slow suite, the suite as a real program, the real records; then a report |
| release | before a build leaves the computer | the same as plan: no build leaves this computer yet |

The privacy check (`tools/privacy.py`) fails a tier when a file git would take holds one of the owner's private
strings: the repository is public. The step tier always runs the whole fast suite: it takes seconds, so it is never narrowed to the area touched.
Each run leaves `test-results/verify/<tier>.json` and `<tier>.log`. Reports of plan verifications are in
`docs/testing/reports/`.

## The environment

The project's folder is on the Windows drive, where each file access is many times slower than on the Linux
side, so the Python environment and every cache live at `~/.local/state/suite/pnp/`. `tools/devenv.py` is the
one place that says so.

- Create or update it: `python3 tools/devenv.py sync`.
- Run one of its programs: `python3 tools/devenv.py run pytest tests/meta`.
- Code in `src/` and `tests/` is Python 3.12 and runs in that environment. The tools in `tools/` are started by
  the system's Python and are checked as Python 3.10; they are listed in `tools/README.md`. One of them,
  `tools/capture.py`, needs a picture library and is run inside the environment.

## The layer rule

`pyproject.toml` holds a table, `[tool.suite.layers]`: each part of `src/suite/` and the parts it may import.
`tests/meta/test_layers.py` fails the build when a part imports one its line does not allow, when a part is not
in the table, or when a part that holds rules only (`[tool.suite.purity]`) reaches for the disk, a process or
the network. A new part of the suite is a new line in that table. It also fails the build when a part that
makes what a critic is shown imports a module a critic must never see (`[tool.suite.unseen]`), and when a
library that serves the pages is imported outside the web face (`[tool.suite.libraries]`).

## The catalogue

<!-- catalogue:start (generated by tools/testmap.py; do not edit by hand) -->
| Test file | Guards |
|---|---|
| `tests/checks/test_lean.py` | the Lean check. The audit is added to a copy of the file, and og's answers are read as they are. |
| `tests/checks/test_runner.py` | each kind of check goes to the runner of its kind. |
| `tests/checks/test_script.py` | the script check. It runs on a copy of the declared files only, and leaves its files on a pass. |
| `tests/cli/test_ask.py` | the ask command. A dry run shows all that would be sent and sends nothing; no yes, no question. |
| `tests/cli/test_check.py` | the check command. It really runs a script, keeps the result, and can be aimed at one claim. |
| `tests/cli/test_clean_start.py` | clean-start and clean-runs as commands. A start is judged, judged again unsent; records cleaned. |
| `tests/cli/test_desk.py` | `suite desk`. Claude reads what was sent or stopped, and answers; it cannot speak for the owner. |
| `tests/cli/test_experiment.py` | the experiment command. One question a call, through the door; the scores and a scoreboard. |
| `tests/cli/test_hub.py` | the hub command. It says how the last look found the hub, writes down a look, and never looks. |
| `tests/cli/test_ideas.py` | `suite ideas`. It lists the ideas by where each stands, and writes one change at a time or none. |
| `tests/cli/test_look.py` | the look command. A look that was asked is a problem until recorded; it counts for one wording. |
| `tests/cli/test_reading.py` | the commands that only read: validate, checks, numbers, sources. In words and in JSON, with |
| `tests/cli/test_readings.py` | `suite readings`. It says of each plain-words line whether it still fits what it reads. |
| `tests/cli/test_round.py` | the round command. One colleague a call, through the door; each point answered; a tally. |
| `tests/cli/test_serve.py` | `suite serve`. No address is given for a port another program has; the start is refused. |
| `tests/cli/test_status.py` | status and show. Each claim's four answers beside the typed label; a changed file shows stale. |
| `tests/cli/test_steps.py` | `suite steps`. It lists a run's steps, writes one change at a time, honours the owner's hold. |
| `tests/cli/test_text.py` | `suite text`. Claude asks whether a text may go, and writes down the question read and the post. |
| `tests/colleagues/test_first.py` | a round's first question. It holds the three things shown and the task, and its reply is points. |
| `tests/colleagues/test_round_1.py` | the real first colleague round. Its records fit; its question shows the log, ideas and index. |
| `tests/colleagues/test_views.py` | what a colleague is shown of an opening. Its log, its ideas in words, the library's index only. |
| `tests/critics/test_asker.py` | the recipe "asker": shown the question as it was put and the text, it says what the text gives. |
| `tests/critics/test_attack.py` | the recipe "attack". Its question is the view alone; it asks where a mistake is first made. |
| `tests/critics/test_first_look.py` | the real first experiment. Its records fit; the forecasts it sends hold nothing of our answers. |
| `tests/critics/test_forecast.py` | the recipe "forecast". The critic gets the question and the names wanted, never our answer. |
| `tests/critics/test_hand_in_trial_1.py` | the real experiments of the first hand-in trial. The first: both models, the plan's order. The |
| `tests/critics/test_hand_in_trial_2.py` | the real experiments of the second hand-in trial. One model, the plan's order: the look `asker` on |
| `tests/critics/test_planted.py` | the lab's real items and key. Every item keyed, each mistake told by a fresh check, no key sent. |
| `tests/critics/test_reader.py` | the recipe "reader". Its question is the text alone; it asks what a stranger takes it to claim. |
| `tests/critics/test_scope.py` | the recipe "scope". Its question is the claim beside what it rests on; it asks what goes beyond. |
| `tests/critics/test_views.py` | what a critic is shown. Each of the four views holds what its recipe is for and nothing else. |
| `tests/domain/test_asking.py` | the door's rules. When a question is refused, how it is estimated, what makes a start not clean. |
| `tests/domain/test_checks.py` | the rules of checks. What a check reads, when a value is as expected, when a result is stale. |
| `tests/domain/test_claims.py` | the shape of a claim. Evidence fits its kind, steps are numbered; a wording is its words. |
| `tests/domain/test_claimsets.py` | a claim set holds together. A name used twice or a pointer to nothing is found and named. |
| `tests/domain/test_cleanstart.py` | the clean-start test. A model's own account of its start is read, and anything extra is found. |
| `tests/domain/test_desk.py` | what a press counts for. A stop at once, the rest at Send, a guarded yes at the owner's message. |
| `tests/domain/test_experiments.py` | scoring an experiment. Each answer held against the key or our numbers; unread counts for none. |
| `tests/domain/test_explorations.py` | a run of the search. A domain comes in only with a frame collision; the tree; a run's changes. |
| `tests/domain/test_forecasts.py` | a forecast. Our numbers are worked out from formulas; a model's agree only within the band. |
| `tests/domain/test_formulas.py` | the formula reader. It works out arithmetic and a few named functions, and refuses all else. |
| `tests/domain/test_hub.py` | the hub's state by the looks taken. The last look says how it stands, and since which look. |
| `tests/domain/test_ideas.py` | the record of ideas. Where each idea stands, the order, the line, and every change to them. |
| `tests/domain/test_keys.py` | the answer key. An entry is sound or says all of what was planted; a key must fit its items. |
| `tests/domain/test_numbers.py` | the number trace. Each decimal of a text has a declared source that gives it as written. |
| `tests/domain/test_openings.py` | what an opening is called. A title is needed; the short form falls back to it. |
| `tests/domain/test_private.py` | private strings are found whatever their capitals and are gone from anything written down. |
| `tests/domain/test_readings.py` | Claude's plain-words lines. A line is current only while what it reads stands as it was worded. |
| `tests/domain/test_ready.py` | whether a text may go. Each of the ten conditions is worked out; a changed text ends the yes. |
| `tests/domain/test_references.py` | an opened source and the passages kept from it. Quoted words are found in the kept copy or said |
| `tests/domain/test_reviews.py` | the shape of a review. It names the wording it is of; an objection says how it was settled. |
| `tests/domain/test_rounds.py` | the shape of a colleague round and its tally. Each point answered once, with why. |
| `tests/domain/test_texts.py` | the record of a text on its way out. A yes, a look and a reading each name the exact text. |
| `tests/domain/test_trust.py` | trust status. Four answers from the records; cited needs opened sources; a look can go stale. |
| `tests/domain/test_waiting.py` | the record of what waits for the owner. A pick is one of the choices; a guarded choice says so. |
| `tests/e2e/test_browser.py` | the browser tool for a visitor. Controls are numbered, and what a page hides is not pressed. |
| `tests/e2e/test_command_line.py` | the suite as a program. Started as the launcher starts it, it reads, runs, refuses and ends. |
| `tests/e2e/test_for_you.py` | For you in the real browser. A choice and a note are kept by a press and reach Claude when sent. |
| `tests/e2e/test_links.py` | no link on a built page leads nowhere, over the real records and over the made-up examples. |
| `tests/e2e/test_opening.py` | an opening's pages in the real browser. Each press does what its page says, and can be undone. |
| `tests/e2e/test_pages.py` | the pages as a real program. It serves on this computer only, and the Windows browser opens it. |
| `tests/e2e/test_text.py` | the owner's word on a text, pressed in the real browser. The page and Claude's command agree. |
| `tests/meta/test_hooks.py` | what is wired to the owner's typing can never hold it up. The command's form; its file is there. |
| `tests/meta/test_layers.py` | the layer rule. No forbidden import; pure parts stay pure; no critic sees a key; no page acts. |
| `tests/meta/test_layout.py` | the layout. Each test says what it guards and lives in tests/; the generated pages are current. |
| `tests/meta/test_privacy.py` | the privacy check. A private string in a file git would take is found, and never repeated. |
| `tests/meta/test_screens.py` | the pictures of the built pages. Every built page has its row in the capture tool and a picture. |
| `tests/models/test_claude_code.py` | how a second Claude is started. The exact start-up line and environment; reading its output. |
| `tests/services/test_checking.py` | running checks. Every run is kept with what it read; a changed file makes a pass stale. |
| `tests/services/test_critique.py` | asking a critic about a claim. Only its recipe's view is sent, through the door, or nothing. |
| `tests/services/test_desk.py` | the desk's two sides. The owner keeps, sends, takes back; Claude reads and answers; never mixed. |
| `tests/services/test_door.py` | the one door to models. It refuses, writes every question down, and never sends on a dry run. |
| `tests/services/test_lab.py` | the lab at work. The next question goes through the door once; scores come from the records. |
| `tests/services/test_looks.py` | the record of looks. A kept run is recorded once; a look that is in no review is named. |
| `tests/services/test_probe.py` | the clean-start test. The door's findings and the model's own account make one verdict. |
| `tests/services/test_records.py` | validating the records. Every claim set is read; a look in no review is a problem of its set. |
| `tests/services/test_rounds.py` | a colleague round at work. Only the log, ideas and index are sent; each point gets an answer. |
| `tests/services/test_searching.py` | keeping a run's steps. Begun, written, at rest; the owner's pause or stop holds the next step. |
| `tests/services/test_sourcing.py` | every passage kept from an opened source is held against the kept copy, as both stand now. |
| `tests/services/test_status.py` | trust status on disk. A changed file shows as stale at once; every real claim has its status. |
| `tests/services/test_texts.py` | how a text on its way out stands, read from the records, the hub's looks and the owner's desk. |
| `tests/services/test_tracing.py` | tracing numbers on disk. Texts, tables and checks are read as they stand; the real texts hold. |
| `tests/slow/test_lean_checks.py` | a real Lean compile with the axiom audit. The real proof passes; one with a step left out fails. |
| `tests/store/test_claimsets.py` | claim sets on disk. Written and read back unchanged; every file optional; the real folders load. |
| `tests/store/test_desk.py` | the desk's files. Never inside the project; one writer at a time; the turn-start program. |
| `tests/store/test_experiments.py` | experiments on disk. One file each, named by its id; written and read back unchanged. |
| `tests/store/test_explorations.py` | a run's record on disk. Read back as written, named by its number; run 1 against its real log. |
| `tests/store/test_hub.py` | the looks at the hub on disk. Only added to, in order; the real record reads. |
| `tests/store/test_ledger.py` | the log of questions. A record is read back as written; dry runs are kept apart, not counted. |
| `tests/store/test_library.py` | the technique library on disk. Its one page that lists the techniques is read; none is none. |
| `tests/store/test_manual.py` | the manual of exploration techniques as its one file. Read at run time; none where it is not. |
| `tests/store/test_references.py` | references.json and the kept copies on disk. The file is read and written back unchanged; a copy |
| `tests/store/test_remembered.py` | records kept in mind for the pages. Read again when a file changes, and only then. |
| `tests/store/test_runs.py` | the log of questions as the pages read it. When, which model, which role; nothing a model said. |
| `tests/store/test_settings.py` | the settings files. The project's own load; a broken one is refused; no private list is empty. |
| `tests/store/test_texts.py` | a text's record on disk. Read back as written, from the folder of its name; the real ones load. |
| `tests/store/test_waiting.py` | the file of what waits for the owner, and that it names every entry of the log's waiting list. |
| `tests/views/test_evidence.py` | the Evidence page. How each check stands, what can be asked of Claude, and the sources opened. |
| `tests/views/test_exploration.py` | the Exploration page. The tree against the run, what is untried, the question, a built step. |
| `tests/views/test_feedback.py` | the Feedback page. Every point a look raised with what became of it, the open ones first. |
| `tests/views/test_for_you.py` | what For you shows of a question and of the owner's desk, and what a press on a card keeps. |
| `tests/views/test_for_you_page.py` | For you and its presses. Kept is not sent; a guarded yes waits for the owner's message. |
| `tests/views/test_frame.py` | the frame round a page. What is not built is grey and leads nowhere; the hub's state says when. |
| `tests/views/test_idea.py` | the page of one idea. The attempt stage by stage, its statements, and the owner's stop on it. |
| `tests/views/test_idea_map.py` | the map of ideas. Every idea, statement and the text drawn once, joined as the records say. |
| `tests/views/test_ideas.py` | the Ideas page. The order, the counts against the record, the owner's word on top, hundreds. |
| `tests/views/test_key.py` | the key and the marks that carry a rule. Every trust word is explained; a stage fills its boxes. |
| `tests/views/test_notes.py` | the owner's notes. Where one can be left, how each stands in words, and what is counted unsent. |
| `tests/views/test_opening.py` | what every page of an opening says alike. Statement names, marks, the trust bar, who looked. |
| `tests/views/test_opening_pages.py` | an opening's pages over its folder, and their presses. A press not offered changes nothing. |
| `tests/views/test_pages.py` | what the web face asks. One opening that cannot be read does not take the pages down. |
| `tests/views/test_search.py` | a step of the search on the other pages. An idea's origin, the two filters, Summary's lines. |
| `tests/views/test_site.py` | the map of the pages. One key and one address a page; the program's own address leads somewhere. |
| `tests/views/test_statements.py` | the Statements page and one statement's page. A line for an earlier wording is marked. |
| `tests/views/test_summary.py` | the Summary page. The eight stages and what is next follow the records, state by state. |
| `tests/views/test_text.py` | what the Text page says. Every state of the owner's yes and of the ten conditions has its words. |
| `tests/views/test_text_page.py` | the Text page of an opening and its presses. A press that does not fit the page changes nothing. |
| `tests/web/test_cannot_act.py` | no page can act. The pages are served with everything that could act taken away, and answer. |
| `tests/web/test_exploration.py` | the Exploration page, served. A built step reaches the desk; a pause holds; nothing is started. |
| `tests/web/test_for_you.py` | For you, served. Each press is a plain form with the token; it is kept, and the page shows it. |
| `tests/web/test_forms.py` | the forms of the pages, read. Only the fields a page sends, each once, as text. |
| `tests/web/test_ideas.py` | the pages of ideas, served. A move is a request, a stop holds at once, no record is written. |
| `tests/web/test_opening.py` | an opening's pages, served. Inside the frame, no style of their own, what they show escaped. |
| `tests/web/test_pages.py` | the served pages. Every address answers; words from a record stay words; nothing from outside. |
| `tests/web/test_security.py` | a press nobody made. Without this run's token, or from another site, a request changes nothing. |
| `tests/web/test_server.py` | starting the pages. The port is held before its address is given; a taken one is refused. |
| `tests/web/test_text.py` | the Text page, served. A press is a plain form; it is kept, and the page shows how things stand. |
<!-- catalogue:end -->

## For the owner: reading a report

Each report says what changed, how each step was checked, what ran, and what was not tested and why.
