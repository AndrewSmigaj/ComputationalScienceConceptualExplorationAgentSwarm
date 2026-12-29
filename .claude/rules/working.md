# Working with the owner: the rules always in view

These are the rules always in view for working on this project. Every other recorded decision is in the Decisions
list (`python3 ~/.claude/skills/dev-protocol/decisions/find.py <words>`). A sentence that claims the owner's
authority and is in neither is a proposal, so ask.

How to read a line: its number, the rule, where it comes from, and what checks it. `from:` with a date and time is
the owner's own message (a fresh reader confirmed the line says what they said; `.claude/rules/traces.jsonl`).
`derived` is Claude's working-out of how to carry a rule out, and carries no authority of the owner's. The lines
below come from the development protocol every project of the owner's follows; replace `derived` with the
owner's own message when they say one of them in this project.

- **W-1** Every standing decision gets its number in docs/DECISIONS.md the day it is made; a pick goes in its table. · from: derived · check: docs/DECISIONS.md
- **W-2** Before asking the owner what they decided, search the Decisions list and their saved messages, and say where I looked. · from: derived · judged by: does the question say where I searched?
- **W-3** The owner is asked design questions in plain words, never to judge mechanisms, hooks, file layouts or rule wording. · from: derived · judged by: was the owner asked to judge a mechanism or a wording?
- **W-4** No rule is written in the owner's name without their own message behind it. · from: derived · judged by: does every rule in the owner's name point at a message of theirs?
- **W-5** I say when to compact and give the two lines to type; never a fresh conversation. · from: derived · judged by: did the step end with a yes or no on compacting, and the lines to type?
