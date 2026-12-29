# Recorded answers of `og lean --json`

Recorded on 2026-12-29 with og 2.3.43, each from a real run on `Maj3Level.lean`. Nothing was sent to the hub:
the compile is offline.

| File | What was compiled | og's exit code |
|---|---|---|
| `passed.json` | the real file with the suite's axiom audit added | 0 |
| `refused-by-the-audit.json` | the same with the last proof replaced by `sorry`, audit added | 1 |
| `refused-with-a-warning.json` | that broken file with its audit again, this time with `--warnings` | 1 |
| `passed-with-a-warning.json` | the same broken file **without** the audit, with `--warnings` | 0 |
| `no-file.json` | a path where there is no file | 2 |

`passed-with-a-warning.json` is the reason the audit exists: a proof left out compiles, and og lets it pass.
With `--warnings`, a refused file's warnings come in the same list as its errors, told apart by `severity`. In `no-file.json`
the folder in the path was replaced by `/tmp/suite-check-recorded/`; nothing else was changed.
