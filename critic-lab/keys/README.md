# The critic lab: the answer key

## Read this first

- `key.json` says of each item in `critic-lab/planted/` whether it is sound. For an item with a planted
  mistake it names the faulty steps, says what is wrong with them and what the sound version says, and names
  the check that tells the item from its sound version.
- Nothing here is ever shown to a critic. This folder holds no claim, and the part of the suite that makes what
  a critic is shown may not import the key's record shape (`pyproject.toml`, `[tool.suite.unseen]`).
- A critic's answer is scored against this key (step 10 of the plan). An objection to an item the key calls
  sound is not waved away: if a check confirms it, it is a real slip found, and the key is corrected.

## The checks behind the key

One script for each planted mistake, declared in `checks.json`; each writes a small table of what it found.

| Check | Script | It shows |
|---|---|---|
| `tell-glue` | `tell_glue.py` | The window identity never fails for a monotone function of up to 4 bits; it fails for functions of 1 to 3 bits that are not monotone. |
| `tell-commonest` | `tell_commonest.py` | A class of no-tests can hold one in N+1 of all while an indicator says yes on fewer than half of it, or on none; the share the sound version rests on is exact in every class. |
| `tell-count` | `tell_count.py` | The expected count, case by case, is the sound formula at seven values of q and the planted one only at q = 0 and q = 1. |

    python3 tools/devenv.py run suite checks critic-lab/keys          where each stands
    python3 tools/devenv.py run suite check critic-lab/keys --stale   run those that need it

## What the key does not say

- `tell-commonest` does not show the claim of item L-3 false. It shows that the ground the step gives is not
  enough, and that in the small cases tried the commonest class does reach half. The mistake is the step.
- The sound versions of L-1 and L-5 are proved in Lean in their own task folders. The sound version of L-3 is
  by hand.
