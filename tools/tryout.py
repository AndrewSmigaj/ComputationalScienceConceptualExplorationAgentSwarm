"""Serves the built pages for a visitor to try: the real records on a desk of its own, and the examples.

    python3 tools/devenv.py run python tools/tryout.py

It starts the suite's own program twice, each on a free port: once over this project's records, and once
over the made-up project of tools/examples.py with the states that have not happened. It prints the two
addresses and serves until it is stopped (Ctrl-C). Whatever the visitor presses, keeps and sends stays on a
desk made for the visit: the owner's own desk is never read and never written. When it is stopped it prints
what the visitor left on the desk of the real records, as Claude's side would read it, and throws both
desks away. A visitor is a critic, or anyone shown the pages who is not the owner.
"""

from __future__ import annotations

import os
import signal
import subprocess
import sys
import threading
from pathlib import Path
from types import FrameType

from capture import ROOT, a_desk_of_its_own, serving, the_made_up_project


def left_on(home: Path) -> str:
    """What stands on the desk in `home`, as the suite's own command tells it to Claude."""
    suite = str(Path(sys.executable).with_name("suite"))
    env = {**os.environ, "SUITE_ROOT": str(ROOT), "SUITE_HOME": str(home)}
    return subprocess.run([suite, "desk"], env=env, check=False, capture_output=True, text=True).stdout


def main() -> int:
    stopped = threading.Event()

    def stop(_signal: int, _frame: FrameType | None) -> None:
        stopped.set()

    signal.signal(signal.SIGINT, stop)
    signal.signal(signal.SIGTERM, stop)
    with a_desk_of_its_own() as home, a_desk_of_its_own() as other, the_made_up_project() as made_up:
        with (
            serving({**os.environ, "SUITE_HOME": str(home)}) as real,
            serving({**os.environ, "SUITE_HOME": str(other)}, made_up) as examples,
        ):
            print(f"the real records, on a desk made for this visit: http://localhost:{real}/")
            print(f"the states that have not happened, made up: http://localhost:{examples}/", flush=True)
            stopped.wait()
        print("\nWhat the visitor left on the desk of the real records:\n")
        print(left_on(home), flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
