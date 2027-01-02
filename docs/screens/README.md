# The built pages, beside their sketches

To open them: `http://localhost:8767/` in the browser. Claude starts the server and says so (D31); by hand
it is `python3 tools/devenv.py run suite serve`. The
program opens on **For you**.

Every picture here is taken by `tools/capture.py` over the real records, on an empty desk made for the
picture. Nothing of the owner's own desk is ever in a picture. Words written into a picture say that they are
an example. A picture whose name begins with `example-` is of a state that has not happened, taken over
made-up records: see the second table.

| Page | Built | Sketch |
|---|---|---|
| For you, as it stands | [for-you.png](for-you.png) | [the sketch](../design/interface/captures/for-you.png) |
| For you, with answers and notes kept | [for-you-answered.png](for-you-answered.png) | [the sketch](../design/interface/captures/for-you-answered.png) |
| For you, after Send, read and answered by Claude | [for-you-sent.png](for-you-sent.png) | sketched on Today, a later plan |
| Text, as it stands | [text.png](text.png) | [the sketch](../design/interface/captures/text.png) |
| Text, with a hold in force | [text-held.png](text-held.png) | [the sketch](../design/interface/captures/text-in-use.png) |
| Text, with a note on a line | [text-noted.png](text-noted.png) | [the sketch](../design/interface/captures/text-in-use.png) |
| Key: marks and words | [key.png](key.png) | [the sketch](../design/interface/captures/states.png) |
| Summary of an opening | [summary.png](summary.png) | [the sketch](../design/interface/captures/opening.png) |
| Summary, after a request and a note were sent | [summary-sent.png](summary-sent.png) | [the sketch](../design/interface/captures/opening.png) |
| Ideas, ranked | [ideas.png](ideas.png) | [the sketch](../design/interface/captures/ideas.png) |
| Ideas, with one row moved and one idea brought back | [ideas-moved.png](ideas-moved.png) | [the sketch](../design/interface/captures/ideas-in-use.png) |
| Ideas, the map | [ideas-map.png](ideas-map.png) | [the sketch](../design/interface/captures/idea-map.png) |
| Ideas, the attempts | [ideas-attempts.png](ideas-attempts.png) | [the sketch](../design/interface/captures/idea-board.png) |
| One idea | [idea.png](idea.png) | [the sketch](../design/interface/captures/idea.png) |
| One idea, stopped by a press | [idea-stopped.png](idea-stopped.png) | [the sketch](../design/interface/captures/idea-in-use.png) |
| Statements | [statements.png](statements.png) | [the sketch](../design/interface/captures/statements.png) |
| One statement | [statement.png](statement.png) | [the sketch](../design/interface/captures/statement.png) |
| One statement, with a note at a proof step | [statement-noted.png](statement-noted.png) | [the sketch](../design/interface/captures/statement.png) |
| Evidence | [evidence.png](evidence.png) | [the sketch](../design/interface/captures/checks.png) |
| Evidence, after "Run all again" was pressed | [evidence-asked.png](evidence-asked.png) | [the sketch](../design/interface/captures/checks.png) |
| Feedback | [feedback.png](feedback.png) | [the sketch](../design/interface/captures/feedback.png) |
| Exploration, as it stands | [exploration.png](exploration.png) | [the sketch](../design/interface/captures/exploration.png) |
| Exploration, with a step being built | [exploration-building.png](exploration-building.png) | [the sketch](../design/interface/captures/exploration-in-use.png) |
| Exploration, with two steps chosen | [exploration-chosen.png](exploration-chosen.png) | [the sketch](../design/interface/captures/exploration-in-use.png) |
| Exploration, reached from an idea: the log opened at its step | [exploration-log.png](exploration-log.png) | [the sketch](../design/interface/captures/exploration-in-use.png) |

Every page of an opening is built. Every other page is grey in the side bar, and the side bar says what grey
means: sketched, not built. Where a built page names something that is not built, it says so in plain grey
words that end in "· sketched, not built", and nothing there looks as if it could be pressed.

## The states that have not happened, from made-up records

To open them: `python3 tools/devenv.py run python tools/examples.py`, then `http://localhost:8766/`. It is a
project of its own, made in a temporary folder by `tools/examples.py`: the real opening copied six times with
one thing changed in each, and one opening on its first day. Every page of such an opening says at its top,
in a band marked **Example**, what is made up. Nothing pressed there reaches your desk.

| State | Built, from made-up records | The sketch's example |
|---|---|---|
| The first day of an opening | [example-first-day.png](example-first-day.png) | [the sketch](../design/interface/captures/opening-new.png) |
| A run going, with a step in hand | [example-run-going.png](example-run-going.png) | [the sketch](../design/interface/captures/run.png) |
| The run paused by a press | [example-run-paused.png](example-run-paused.png) | [the sketch](../design/interface/captures/run-in-use.png) |
| The run stopped by a press, with a reason | [example-run-stopped.png](example-run-stopped.png) | [the sketch](../design/interface/captures/run-in-use.png) |
| After posting: Summary | [example-posted.png](example-posted.png) | [the sketch](../design/interface/captures/hub-reply.png) |
| After posting: Text | [example-posted-text.png](example-posted-text.png) | [the sketch](../design/interface/captures/hub-reply.png) |
| A point is open: Statements | [example-point-open.png](example-point-open.png) | [the sketch, case 1](../design/interface/captures/states.png) |
| A point is open: Summary | [example-point-open-summary.png](example-point-open-summary.png) | [the sketch, case 1](../design/interface/captures/states.png) |
| A point is open: Text | [example-point-open-text.png](example-point-open-text.png) | [the sketch, case 1](../design/interface/captures/states.png) |
| A check out of date: Evidence | [example-check-out-of-date.png](example-check-out-of-date.png) | [the sketch, case 2](../design/interface/captures/states.png) |
| A check fails: Evidence | [example-check-fails.png](example-check-fails.png) | [the sketch, case 3](../design/interface/captures/states.png) |
| A check fails: Statements | [example-check-fails-statements.png](example-check-fails-statements.png) | [the sketch, case 3](../design/interface/captures/states.png) |
| A search of hundreds: Ideas | [example-ideas-hundreds.png](example-ideas-hundreds.png) | [the sketch](../design/interface/captures/ideas-many.png) |
| A search of hundreds: Exploration | [example-exploration-hundreds.png](example-exploration-hundreds.png) | [the sketch](../design/interface/captures/exploration-many.png) |

## Mended after the critic's round (2027-01-02)

The critic's round found faults: things wrong that could be mended without changing what a page is for.
Each is **changed (approved, 2027-01-02)**: the owner said yes to mending them, shown before and after.
Left is the page as it stood, right as it is now. What each was, and the test behind each mend, is in
`docs/testing/critics/interface-built.md` under "Mended after the round". No critic has seen these.

| The critic's point | Before and after |
|---|---|
| What looked pressable and was not built now says so in plain words (2) | [Evidence](mended/02-evidence-not-built.png) · [Text, "More on this"](mended/02-text-more-on-this.png) |
| The Summary told two counts as one (3) | [Summary](mended/03-summary-two-counts.png) |
| The bar and the page counted the questions differently (4) | [For you, after Send](mended/04-for-you-one-count.png) |
| Nothing said what grey means in the side bar (6) | [the side bar](mended/06-side-bar-grey.png) |
| The key had two names (7) | [the key's top](mended/07-key-one-name.png) |
| L1 to L7 were not explained (13) | [Exploration, building a step](mended/13-exploration-levels-and-domains.png) |
| "Why it stands here" and "if it holds" said the same (16) | [Ideas](mended/16-ideas-if-it-holds.png) · [one idea](mended/16-one-idea-if-it-holds.png) |
| The map's label had a line through it (18) | [the map](mended/18-map-label.png) |
| With a point open, the Summary said every point was tested (27) | [the example](mended/27-point-open-summary.png) |
| With a check failing, a tile and a card disagreed; the strip called the check "mk" (28, 37) | [the example](mended/28-check-fails-tiles.png) |
| A row read "aerodynamics ()" (30) | [the example of a run going](mended/30-run-going-brackets.png) |
| The key said other than the pages (36) | [the dashed mark](mended/36-key-the-dashed-mark.png) · [names and levels](mended/36-key-names-and-levels.png) · [Text, "a point is open"](mended/36-text-a-point-is-open.png) |
| "6 candidates" stood over "Candidates · 5" (39) | [the example of hundreds](mended/39-hundreds-candidates.png) |

Mended and not pictured, because no kept picture shows the state: the sentence that says why a third domain
cannot be pressed (13: "A frame collision collides one domain or two. Take one out to choose another."),
the line under "Known already?" on the idea "Reading a variable twice" (17), and "1 point still open" on
a tile (27). Each of the first and the last has its test.

## Where the built pages differ from the sketches

Each of these is **changed (waiting for a decision)**. They are asked as one question on For you: "Do the
built pages stay as they are where they differ from the sketches?" Claude's pick: yes, keep them. Everything
not listed is as in the sketch, or changed (approved, 2026-12-31) by the plan's own table.

**For you**

1. **A choice is a button.** One press chooses and keeps it, with the note beside it. The sketch drew round
   marks and kept the choice in the browser. Why: a press that is kept at once needs no script and cannot be
   lost by closing the page.
2. **"Keep note"** keeps a note with the choice that stands, or alone when nothing is chosen.
3. **"Remove"** on each thing kept, and **"Clear all"**. The sketch had no way to drop one thing.
4. **"Sent to Claude"** is a list on For you, with "Take it back" on what Claude has not answered. The sketch
   drew it on Today, which is a later plan.
5. **"Approved, not yet done"** is worked out from the texts: a text with your yes shows there however the
   yes stands.
6. **A folded question says "you chose: …"** once you have chosen, in place of Claude's pick.
7. **"Take Claude's pick for the rest" leaves out a yes** to a post, to an agent or to a question to another
   model. Such a yes is given one at a time, and the page says how many it left out.
8. **"More on this"** shows the decisions' numbers as plain numbers, with the line "the page of your
   decisions is sketched, not built". They lead somewhere once the Decisions page is built. Status:
   placeholder.
9. **The questions are not the sketch's list.** Two of the sketch's were answered by the approval of the
   plan (what is built next; the word "cited"). One is new (this one). On "the six sources Claude could not
   open" the second choice now asks what a helper would cost; no agent starts from a page.

**Text**

10. **A line under conditions 6 and 7** says that one word of the text was moved after the last look of
    another model, and that the look was at the earlier wording.
11. **"A note goes with a choice that stops the post."** under the note field, because "My yes stands"
    carries no note.
12. **"Note on this line"** opens a field in the row of that line. The sketch opened it with a script.

**Every page**

13. **"Note on this page"** in the bar opens a strip under the bar. The notes left on the page show there.
14. **"Not sent: …"** in the bar leads to what is kept, on For you.

**The opening's pages** (Summary, Statements, one statement, Evidence, Feedback)

15. **Statements: the three filters take a press on "Show".** The sketch changed the list as you chose, with
    a script.
16. **One statement: "✎ Note" at a proof step** opens a field in the row of that step, as "Note on this
    line" does on Text.
17. **One statement: a look made at an earlier wording** of the statement says "of an earlier wording".
    The sketch had no such look to show.
18. **Feedback: the row "All · On statements · On the text · Colleagues · The hub · Yours"** jumps to that
    part of the page. The sketch hid the other parts with a script.
19. **Feedback: over the points on statements** the line reads "the point is answered; what became of it is
    in the last column", and the column is headed "What became of it". The sketch said each point was right
    and its statement reworded. The records say that a point is answered and how, not whether it was right.
20. **Side bar: an opening with no text waiting** shows what its records hold ("4 statements · no text on
    its way out"). The sketch's lines there ("Note written · on hold") are in no record.
21. **The numbers are the records'.** 40 looks by other models, where the sketch, drawn earlier, counted 35.

**The ideas of an opening** (Ideas, its map, its attempts, one idea)

22. *Closed by step 8 (2027-01-01):* under an idea now stand its step, where the step started and the
    techniques it chained, as in the sketch.
23. **The filters take a press on "Show".** The sketch changed the list as you chose, with a script. "Started
    from" and "Technique" came with step 8 and work the same way.
24. **Every idea has a page of its own**, so every idea's name is a link. The sketch drew one.
25. **The top row has no ▲ and the bottom row no ▼.** With a filter on, no row can be moved, and the page
    says so: the order is the order of all of them.
26. **A second move of the same idea takes the place of the first** while Claude has not read it, and a row
    moved back to where it stood leaves no request. The sketch did not say.
27. **"Stop it" asks for your reason in a fold**, with "Do it"; closing the fold cancels. The sketch drew a
    box with "Do it" and "Cancel". The stop is undone with "Undo the stop" on the idea's page; the sketch
    said from the list of your requests.
28. **A stopped idea shows at once under Set aside, as "Stopped by you"** with your reason. The record of
    ideas changes only when Claude carries it out. While a text still rests on the idea, its page says so.
29. **"What became of it"** on an idea set aside shows how far it got and its statements. The sketch's "filed
    under Known techniques" is not built: no record ties an idea to an entry of the library yet.
30. **The line under the counts** is worded from the record ("No line is drawn: with 14 ideas, …"). The
    sketch's link there, "how this page holds that size", leads to an example page (step 9).
31. **The map has no "Run 1" chooser** (there is one run), and the text's title takes two lines in its box.
32. **An idea's number inside a reason is plain words.** The sketch made it a link.
33. *Closed by step 8 (2027-01-01):* Summary says "Nothing is running on them now.", or that a run is going.
34. **The numbers are the records'.** 18 looks at the statements of R-6, where the sketch counted 16.

**Exploration** (and what it brought to Summary and Ideas)

35. **The run is named in words** ("Run 1 · 29 Dec"), where the sketch drew a chooser: there is one run. The
    sketch's chip "counted on 31 Dec 2026" is left out: the page counts from the records each time it opens.
36. **Building a step: every press loads the page again.** "Set" stands beside "Start from", and each
    technique and domain is a link. The sketch changed the page in place, with a script. What is built so
    far is in the page's address, which is how "Start a step here" and "Start a step from it" lead in.
37. **"Steps of my choice" cannot be pressed before a step is chosen.** It says "Build a step below, or press
    + on a collision not tried: it becomes your answer." Adding the first step makes it your answer.
38. **Taking another choice drops the steps you chose**, and the strip "Chosen:" says so. The sketch said
    there what your answer had been before.
39. **The "×" that takes a step out** is in the strip "Chosen:" only. The sketch also drew it inside the
    choice.
40. **A step that was taken before says so** under the builder ("This was step 1, which made R-1. A step can
    be tried again: another picture from the same domain is a new step."). The sketch did not draw it.
41. **Four sentences that name a day are left out or reworded:** "Run 1 took 14 of them in one day" and "as
    you decided on 29 Dec" (the question), "by your account of 31 Dec" (under the tree it reads "by your
    account of the search"), and on Summary "the work is on the suite itself, by your decision of 29 Dec".
    The pages read no record that holds those days.
42. **The line under the five counts** is the one on Ideas (30).
43. **A run that is going shows on this page itself**, under "While run 1 is going", with "Pause after this
    step", "Stop the run" and a note to the run. The sketch drew it as a page of its own, reached by "How a
    run looks while it is going"; that link is left out. "Stop the run" asks for your reason in a fold with
    "Do it", as "Stop it" does on an idea (27). Its pictures are the examples of a run going, paused and
    stopped, from made-up records, because no run is going.
44. **The row of the log an idea's page leads to is marked**, and the log opens at it. The sketch did not say.

**The states that have not happened, and the key** (step 9)

45. **The examples are a project of their own**, opened as said above. The sketch listed its example
    openings in the side bar among the real ones. Why: a made-up opening never stands among the real ones,
    and no press on an example reaches your desk.
46. **An example says so once, in the band at the top of each of its pages.** The sketch also tagged single
    rows and figures inside the page.
47. **The search of hundreds is one run of 312 steps, and its made-up ideas are named "Made-up idea N".**
    The sketch spoke of three runs, named no made-up idea and left the question and the step builder out.
    The built example is the real page over made-up records, so it has everything the real page has. The
    sketch's own note at the foot ("What stays the same at this size") is not part of the page.
48. **A large search folds by a rule, and its tree has no controls.** From 41 steps on: under each start
    the six branches that lead to the most candidates are drawn, the rest stand behind "Show them" (the
    sketch showed 25 more at each press); a
    branch says how many ideas lie under it and how many are candidates, and opens at a press. "Where to
    start next" appears with it. The sketch drew four controls over the tree ("Lines that reach a
    candidate / Everything", "Open to: 2 deep", "Domain: all", a search box) and did not say from what size
    the page folds. The page of today (14 steps) is as it was.
49. **Two tables fold too in a large search:** the starting points after twelve rows, and a collision's
    cell after four steps. The sketch left both tables out of its example.
50. **"How the filter works" counts from the records.** It shows once more than 25 ideas are set aside,
    tagged "Proposed", and its last line counts the steps that started from an idea now set aside. The
    sketch wrote that line by hand ("In run 1 that happened: two steps…").
51. **The key explains trouble in one table**: the three marks, what each means and where it shows. The
    sketch drew the three cases as example rows on the key itself; they are now the examples' own pages.
    The rule names two places where trouble shows, the row and the opening's summary; the sketch named a
    third, the top of Today, which is a later plan.

Built in step 9 and as in the sketch: on the key, "Words of the mathematics on this opening" (the sketch's
eleven words, kept with Claude's other plain-words lines of the opening) and "What Claude does by itself,
and what waits for you"; on Text, a red line at the top when an idea the text rests on was stopped.

Not built on these pages:

- The first day: the sketch drew five parts that no record feeds yet: "What Claude is doing now" with the
  steps inside the first three stages, "What you chose when you handed it over", "Change your mind",
  "What we already hold that touches it" and the hub's question in the hub's words. They come with handing
  an opening over, which the plan left out ("Start one from the hub"). The example shows the built pages
  empty.
- After posting: the hub's reply and a correction. They are on the hub's pages, a later plan. The example
  shows what the opening's own pages say once a text is posted.
- The key: the sketch's cases 4 and 5 (a question another model did not answer; the work stopped at the
  usage limit) and the strip "On Today". They read the log of questions and belong to later plans.
- Exploration: the four controls over the tree of a large search (48). The run chooser comes with a second
  run.
- Ideas: "filed under Known techniques". No step of this plan brings the record it needs.
- Summary: the wider question of the hub that the opening hangs under. No record holds it yet.
- Feedback: the filter "Statement: any".

How the filter from hundreds to a handful works is not decided: the card shows Claude's proposal.

A suggestion, not built: on Evidence, each source could open to show the passage kept from it.

## Two readings of Claude's that the pages show

They are listed on For you under "Claude decided these", each with a place for a note.

- "My yes stands" lifts a stop at once on the page, and counts for Claude only from your next message to it
  (D30, reading f).
- "Read again just before posting" means within the hour before the post.
