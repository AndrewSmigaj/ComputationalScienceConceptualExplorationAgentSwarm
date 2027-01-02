# The built pages, tried: the second part of the round

You are a critic of user experience, taking up a round that another critic began. Read two pages and nothing
else in this repository:

1. `docs/testing/critics/interface-built/brief.md`, the brief of the whole round: what you are looking at,
   who it is for, how you look and press, and the three judgments for every part;
2. this page, which says which part of the round is yours and what differs for you.

Do not read the first critic's report, any code, any other document or any picture you did not take
yourself. Run no command but the one the brief gives. Change no file but the one report you write.

## What is yours

The first critic judged the frame, "For you" and most pages of the opening, and did the six things and the
one thing more on "For you". It did not reach what follows. That is your part; do no other.

**1. Two real pages, part by part** (the brief's "What you do": understand, use, worth for every part).

- **Ideas, by attempt.** Open REAL`/`, go to the opening "How slowly can a monotone formula shrink?" and to
  its Ideas, finding your way by what the pages show. The page shows its ideas in three ways. The ranked list
  and the map are judged already. Judge the third, by attempt: what it shows, how one gets to it and back,
  and whether it is plain what it is for beside the other two.
- **"Marks and words"**, which the top bar reaches as "Key".

The frame around every page (the side bar and the top bar) is judged already: use `--part main` from your
first command, and do not judge the frame again. Say so if something of the frame stood in your way.

**2. The seven states that have not happened** (section 5 of the brief), all of it, with the presses it
names: while the run is going, and in the search of hundreds.

## What differs for you

- **No scores.** The three scores are over all the real pages, and you see two of them. Give the counts for
  your two pages, and your word for each of the seven states.
- The six things and the one thing more are done. Do not do them again.
- Where you write words, begin them with "A critic's try:".
- The fault that stopped the first part is mended: a box of a drawing can now be pressed by its number.
- **If your own session refuses a press** (a permission check on your side, which is not the page's
  `NOT DONE`), do not try it another way. Say in your report which press it was, and go on with the rest.
  Every press here acts only on a desk made for your visit or on the made-up project, and is thrown away.
- Your pictures go into their own folder: write `--into test-results/critic/interface-built-2` in the
  command where the brief has `--into test-results/critic/interface-built`.

## What you return

Write one file, `docs/testing/critics/interface-built/report-2.md`:

1. On the first line, the exact name of the model you are.
2. One JSON block: `{"model": "", "pages": 2, "parts": 0, "understand": {"at once": 0, "with effort": 0, "not
   understood": 0}, "use": {"as expected": 0, "works but surprised me": 0, "cannot tell what it would do": 0,
   "cannot be used": 0, "nothing to use": 0}, "worth": {"needed": 0, "useful": 0, "in the way": 0, "something is
   missing here": 0}, "examples": {"first day": "plain | with effort | not plain", "run going": "", "posted": "",
   "point open": "", "check out of date": "", "check fails": "", "hundreds": ""}, "presses": 0, "not_done": 0,
   "refused_on_your_side": 0, "top": ["the five most important points"]}`. The counts are over your two real
   pages.
3. For each of the two real pages, a table with one row a part: the part, understand, use, worth, and what to
   change (a few words; leave it empty where nothing should change).
4. For each of the seven states: what you took to have happened, what was not plain, what you pressed and
   what it did.
5. What is good and should be kept.
6. What is missing altogether.
7. The changes that would help the owner most, in order; ten at most.
8. What you could not judge, and anything the command did that a browser in a person's hands would not.

The brief's last paragraph on keeping the cost down holds for you too. Your last message is short: the
counts for the two pages, your word for each of the seven states, and the five most important points.
