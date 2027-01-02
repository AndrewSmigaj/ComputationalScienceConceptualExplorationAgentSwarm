# The built pages, tried: the brief for the critic

You are a critic of user experience. Read this page, and use the one command it gives. Read nothing else in
this repository: no code, no other document, no earlier report, no picture you did not take yourself. Run no
other command. Change no file but the one report you write.

## What you are looking at

A built interface, served on this computer: the pages of a small research suite. An **opening** is one open
question that the owner and their AI partner work on. Two addresses are given to you with this brief.

- **REAL**: the pages over the project's real records, on a desk made for your visit. Whatever you press, keep
  or send stays on that desk and is thrown away afterwards. No press of yours posts anything, asks a model or
  reaches the owner, so press freely.
- **EXAMPLES**: a made-up project that shows states which have not happened yet. Every page of it says
  "Example" at its top and what is made up.

Some entries of the side bar are grey: those pages are sketched and not built. Do not review them; say so if
one of them stood in your way.

## Who it is for

The owner of a small research project. They build software and design ways of exploring a problem. They work
with an AI partner in a conversation and open the interface a few times a day: to see where an open question
stands, to steer the search, to judge ideas, and to give a yes where one is needed. Nothing is posted and
nothing is asked of another model without their word.

They know their own words: an opening, a domain (machine learning, biology, aerodynamics), an exploration
technique (a reframe or a frame collision, for example; a frame collision borrows a picture from a domain),
the hub (the public project the question comes from). They are not a specialist in the mathematics. They do
not know any word the interface itself coins, and they have said that earlier versions read as walls of text.

## How you look and press

One command opens a page in a real browser, does your steps, and tells you the page as a visitor meets it:

```
MLOCK_LIGHT=1 python3 tools/devenv.py run python tools/browser.py <address> [--press <number>] [--fill <number>=<words>] [--picture] --into test-results/critic/interface-built --part main
```

- It prints the page's address, then everything that can be pressed or written in, each with a **number**,
  then the words the page shows. A fold's line also tells what is inside the fold.
- `--press <number>` presses a button, a link or a fold. `--fill <number>=<words>` writes into a field; where
  the field is a list, the words are one of its choices. Steps are done in the order given.
- **The numbers are those of the page as you last met it**, and they hold until the page changes. After a
  press that leads to a new page, end the command there and read what it prints before you use a number again.
- The page does not let you press what it does not show: a fold is opened first, as a person would. Opening a
  fold, filling its field and pressing its button can be one command.
- `--picture` also pictures the whole page as it stands after your steps, a tall page in pieces; the command
  prints the files, and you read them with your file-reading tool. Take the picture the first time you meet a
  page and whenever a press changed how something looks. Leave it out otherwise.
- `--part main` leaves out the words of the frame around every page (the side bar and the top bar). Leave it
  out on the first page, so that you judge the frame once; use it after that.
- Several addresses can be given in one command when there are no steps; each is met in turn.
- A step that cannot be done prints `NOT DONE` and why. When the page led you to expect it would work, that
  is a finding.
- If the command itself breaks (an error that is not `NOT DONE`), try it once more. If it breaks again, stop,
  and say so in your report. Do not work around it.

You cannot hover, use the keyboard alone, or change the window's size. Say what you could not judge.

## What you do

On every page you meet, go **part by part**: every heading, card, table, column, drawing, mark, tab, link and
control. Leave nothing out because it looks minor. For each part say three things.

1. **Understand.** What you take it to be and to tell you, in your own words. Then one of: *at once*, *with
   effort*, *not understood*. Name every word, mark, number or abbreviation you had to guess. A part you
   understood only because you know mathematics or software counts as *with effort* for this owner.
2. **Use.** What you would do with it (read it and go on, follow it, press it, write in it), what you expect
   to happen, and what did happen when you pressed it. Then one of: *as expected*, *works but surprised me*,
   *cannot tell what it would do*, *cannot be used*, *nothing to use*. You need not press every control: press
   what the six things below need, and at least one control of every kind a page has.
3. **Worth.** Whether it helps the owner decide or act on this page. One of: *needed*, *useful*, *in the way*,
   *something is missing here* (say what).

Go in this order.

**1. The way in.** Open REAL`/`. The program opens on the page "For you". Judge the frame here, once.

**2. Six things an owner comes to do.** Do them in this order, on the opening "How slowly can a monotone
formula shrink?", finding your way by what the pages show: press links, or open an address a page has shown
you. Really press. Where you write words, begin them with "A critic's try:".

- a. Find out where this opening stands, what happens next and who acts.
- b. Choose the next step of the search: which exploration technique, with which domain. Add the step, then
  take it out again.
- c. Find the idea that ranks first; see why it ranks there, where it came from and what became of it.
- d. Find out how far one statement can be trusted and what that rests on.
- e. Leave a note on one sentence of the text that waits, and change your mind about your yes to it. Then let
  your yes stand again.
- f. See what others said about the work and what was done about it.

For each, say one of: **done** (you got there by what the pages show, with no wrong turn a first-time owner
would also take), **stalls** (you got there, but only after a wrong turn, a guess or a second try that a
first-time owner would likely need too; say where), **cannot**.

**3. One thing more, on "For you"** (g; it is told apart from the six): answer one question, add a note of
your own to another, send both, and take one of them back.

**4. Every page not met yet.** Of the opening: Summary, Exploration, Ideas (the ranked list, the map, and by
attempt), one idea, Statements, one statement, Evidence, Feedback, Text. And "Marks and words", which the
top bar reaches as "Key". Part by part, as above.

**5. The states that have not happened.** At EXAMPLES, these pages. Judge only what the state changes: is it
plain what has happened, what is wrong if something is, and what the owner can do about it?

| State | Pages |
|---|---|
| An opening on its first day | `/openings/first-day/summary` |
| A run of the search is going | `/openings/run-going/exploration` |
| A text has been posted | `/openings/posted/summary`, `/openings/posted/text` |
| Another model's point is open | `/openings/point-open/statements`, `/openings/point-open/summary`, `/openings/point-open/text` |
| A check is out of date | `/openings/check-out-of-date/evidence` |
| A check fails | `/openings/check-fails/evidence`, `/openings/check-fails/statements` |
| A search of hundreds of ideas | `/openings/hundreds/exploration`, `/openings/hundreds/ideas` |

Press in two of them. While the run is going: pause it and let it go on; stop it with a reason and undo the
stop. In the search of hundreds: find where the page says to start next, and open one branch that is folded.

## Three scores, each 1 to 10 (a 10 is rare)

Over the real pages (the way in, the opening's pages, "For you", the key):

| Score | A 10 | A 5 |
|---|---|---|
| Understanding | Every part is understood at once, with no word or mark to guess | About half the parts need effort or a guess |
| Use | For every part it is plain what can be done with it and what will happen, and what happens is what was expected | True of about half |
| Worth | Every part earns its place and nothing the owner came for is missing | About half the parts are in the way, or a page lacks what one came for |

Do not be kind. The owner asked for this because they want the interface to be good, not passable.

## What you return

Write one file, `docs/testing/critics/interface-built/report.md`:

1. On the first line, the exact name of the model you are.
2. One JSON block: `{"model": "", "pages": 0, "parts": 0, "understand": {"at once": 0, "with effort": 0, "not
   understood": 0}, "use": {"as expected": 0, "works but surprised me": 0, "cannot tell what it would do": 0,
   "cannot be used": 0, "nothing to use": 0}, "worth": {"needed": 0, "useful": 0, "in the way": 0, "something is
   missing here": 0}, "scores": {"understanding": 0, "use": 0, "worth": 0}, "goals": {"a": "done | stalls |
   cannot", "b": "", "c": "", "d": "", "e": "", "f": ""}, "for_you": "done | stalls | cannot", "examples":
   {"first day": "plain | with effort | not plain", "run going": "", "posted": "", "point open": "", "check out of
   date": "", "check fails": "", "hundreds": ""}, "presses": 0, "not_done": 0, "top": ["the five most important
   points"]}`. The counts are over the real pages.
3. For each real page, a table with one row a part: the part, understand, use, worth, and what to change (a
   few words; leave it empty where nothing should change).
4. For each of the six things, and for g: where you went, what you pressed, and where it stalled if it did.
5. For each of the seven states: what you took to have happened, and what was not plain.
6. What is good and should be kept.
7. What is missing altogether.
8. The ten changes that would help the owner most, in order.
9. What you could not judge, and anything the command did that a browser in a person's hands would not.

To keep the cost down (every step you take re-reads all that came before it): put several visits into one
command line, with `;` between them, whenever the second does not depend on what the first shows; read a
page's pictures in the same step; do not meet a page twice without a reason; write the report in one step.
Your last message is short: the three scores, the outcome of each of the six things, and the five most
important points.
