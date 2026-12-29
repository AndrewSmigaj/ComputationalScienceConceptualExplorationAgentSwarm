# Testing: the map

How this project is checked, and where everything lives. The rules behind it are the dev-protocol
(`~/.claude/skills/dev-protocol/SKILL.md`); this page is the project's own part.

## The kinds of check

| Kind | Where | Run with | What it is for |
|---|---|---|---|
| fast tests | `tests/<area>/` | `python3 tools/verify.py --tier step` | the suite's logic, contracts and invariants; seconds |
| slow tests | `tests/slow/` | `python3 tools/verify.py --tier plan` | real Lean compiles through `og lean` and `mlock heavy`; minutes |
| e2e checks | `tests/e2e/` | part of the plan tier | the command line on a small made-up opening |
| meta tests | `tests/meta/` | part of every tier from step up | the layout itself and the rule that no layer reaches upward |
| research checks | `tasks/<opening>/checks.json` | `suite check` | the declared, re-runnable checks behind each claim; their results are in `checks/results.jsonl` |
| critic gates | `docs/testing/critics/` | by hand | experience no test can judge (the screens, later) |
| iteration loops | `docs/testing/loops/` | one JSON line a round | every measure-and-change loop on the software |
| the critic lab | `critic-lab/` | `suite` commands | experiments on ways of checking a claim with other models; its runs are in `runs/` |

Research scripts in `tasks/` are not part of the test suite: each is guarded by a declared research check.

## The tiers

`python3 tools/verify.py --tier commit|step|plan` (see the protocol, section 2). Reports of plan verifications are
in `docs/testing/reports/`.

## The catalogue

<!-- generated from each test file's first line ("Guards: …") -->

## For the owner: reading a report

Each report says what changed, how each step was checked, what ran, and what was not tested and why.
