# The critic lab: the items tried on critics

## Read this first

- `claims.json` holds fourteen claims, to find out which ways of asking a critic catch a mistake.
  - L-1 to L-5: each with its proof in numbered steps. Claude wrote them by hand from the project's own
    claims (plan `docs/plans/research-suite-1.md`, step 9). They are for a critic that reads a proof
    (`attack`).
  - L-6 to L-14: statements of the project's own, each beside the evidence it rests on (plan
    `docs/plans/hand-in-trial-1.md`, step 4). They are for a critic that holds a statement against its
    evidence (`scope`). The checks their evidence names are the checks of the opening the statements come
    from, and are run there.
- `texts/` holds texts, each beside the question it was written to answer (`T-1.txt` beside
  `T-1.question.txt`; plan `docs/plans/hand-in-trial-2.md`, step 4). They are for a critic that holds a text
  against its question (`asker`). The question is a task of the hub's, word for word as its lead put it.
- Some of the fourteen are sound. The others have one known mistake: put in on purpose in the first five,
  and in the others a mistake that was really made. What a text gives of its question, and what it does not,
  is likewise written in the key and nowhere here.
- A critic is shown what its recipe shows of an item (the statement and its steps; for `scope` also the
  evidence, with what each check says of itself) and nothing else, and is never told which kind it has.
- **Which is which is not written in this folder, and must never be**: not in a title, a label, a step or this
  page. The answer key is in `critic-lab/keys/`, a folder that holds no claim, so nothing that shows a claim to
  a critic reads it.

## The items

Each of the first five states everything it uses, so that it can be judged with nothing else in view. The
others are statements as they were written for the opening, and some lean on words they do not define. The
label typed on all fourteen is the same on purpose.

To read what a critic would be sent about one of them, without sending anything:

    python3 tools/devenv.py run suite ask attack critic-lab/planted L-3 --model fable --dry-run
    python3 tools/devenv.py run suite ask scope critic-lab/planted L-9 --model fable --dry-run
