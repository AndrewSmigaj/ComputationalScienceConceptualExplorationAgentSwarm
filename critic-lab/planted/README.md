# The critic lab: the items tried on critics

## Read this first

- `claims.json` holds five claims, L-1 to L-5, each with its proof in numbered steps. Claude wrote them by hand
  from the project's own claims (plan `docs/plans/research-suite-1.md`, step 9), to find out which ways of
  asking a critic catch a mistake.
- Some of the five are sound. The others have one known mistake put in on purpose.
- A critic is shown an item's statement and its steps and nothing else, and is never told which kind it has.
- **Which is which is not written in this folder, and must never be**: not in a title, a label, a step or this
  page. The answer key is in `critic-lab/keys/`, a folder that holds no claim, so nothing that shows a claim to
  a critic reads it.

## The items

Each item states everything it uses, so that it can be judged with nothing else in view. The label typed on all
five is the same on purpose.

To read what a critic would be sent about one of them, without sending anything:

    python3 tools/devenv.py run suite ask attack critic-lab/planted L-3 --model opus --dry-run
