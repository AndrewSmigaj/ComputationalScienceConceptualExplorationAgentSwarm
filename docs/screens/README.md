# The built pages, beside their sketches

To open them: `python3 tools/devenv.py run suite serve`, then `http://localhost:8765/` in the browser. The
program opens on **For you**.

Every picture here is taken by `tools/capture.py` over the real records, on an empty desk made for the
picture. Nothing of the owner's own desk is ever in a picture. Words written into a picture say that they are
an example.

| Page | Built | Sketch |
|---|---|---|
| For you, as it stands | [for-you.png](for-you.png) | [the sketch](../design/interface/captures/for-you.png) |
| For you, with answers and notes kept | [for-you-answered.png](for-you-answered.png) | [the sketch](../design/interface/captures/for-you-answered.png) |
| For you, after Send, read and answered by Claude | [for-you-sent.png](for-you-sent.png) | sketched on Today, a later plan |
| Text, as it stands | [text.png](text.png) | [the sketch](../design/interface/captures/text.png) |
| Text, with a hold in force | [text-held.png](text-held.png) | [the sketch](../design/interface/captures/text-in-use.png) |
| Text, with a note on a line | [text-noted.png](text-noted.png) | [the sketch](../design/interface/captures/text-in-use.png) |
| Marks and words (the key) | [key.png](key.png) | [the sketch](../design/interface/captures/states.png) |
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

Exploration is the next step. Every other page is grey in the side bar: sketched, not built.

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
8. **"More on this"** shows the decisions' numbers in grey. They lead somewhere once the Decisions page is
   built. Status: placeholder.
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

22. **Under an idea: "run 1 · step 6" and the domains its pictures were borrowed from.** The sketch also says
    where the step started and which techniques it chained. No record holds those until the steps of a run
    are a record (step 8).
23. **The filters are Domain, Stage reached and a search, and take a press on "Show".** The sketch's "Started
    from" and "Technique" come with step 8.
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
33. **Summary, "After that":** the sketch's sentence "Nothing is running on them now." is left out. The
    suite cannot know it before the runs are a record (step 8).
34. **The numbers are the records'.** 18 looks at the statements of R-6, where the sketch counted 16.

Not built yet on these pages, each with the step that brings it:

- Ideas: where a step started and its chain of techniques, the filters "Started from" and "Technique",
  "Start a step from it", "N steps started from it", the link "step 6 of run 1, in the log" and the run
  chooser on the map (step 8, Exploration).
- Ideas: the page with hundreds of ideas as an example, with the card "How the filter works" (step 9). The
  page itself is built for that size and tested on 300 made-up ideas; how the filter works is not decided.
- Ideas: "filed under Known techniques". No step of this plan brings the record it needs.
- Text: a line saying that an idea the text rests on was stopped (step 9). The idea's own page says it now.
- Summary: "3 domains, 14 steps" under Explored (it says "run 1" now) and "What is tried next in the search"
  (step 8, Exploration).
- Summary: the wider question of the hub that the opening hangs under. No record holds it yet.
- Feedback: the filter "Statement: any".

A suggestion, not built: on Evidence, each source could open to show the passage kept from it.

## Two readings of Claude's that the pages show

They are listed on For you under "Claude decided these", each with a place for a note.

- "My yes stands" lifts a stop at once on the page, and counts for Claude only from your next message to it
  (D30, reading f).
- "Read again just before posting" means within the hour before the post.
