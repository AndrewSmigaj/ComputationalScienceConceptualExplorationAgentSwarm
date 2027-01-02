"""Guards: the pages as a real program. It serves on this computer only, and the Windows browser opens it."""

from __future__ import annotations

import os
import signal
import socket
import subprocess
import sys
import time
import urllib.error
import urllib.request
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path

import pytest

from tests.project import a_project

REAL_PROJECT = Path(__file__).resolve().parents[2]
PROGRAM = Path(sys.executable).with_name("suite")
# The browser Windows has. There is none on the Linux side of this computer.
EDGE = Path("/mnt/c/Program Files (x86)/Microsoft/Edge/Application/msedge.exe")
# How long the program may take to answer its first request: it loads its libraries from a slow drive.
READY_WITHIN = 60.0


def a_free_port() -> int:
    with socket.socket() as probe:
        probe.bind(("127.0.0.1", 0))
        return int(probe.getsockname()[1])


def get(port: int, address: str, **headers: str) -> tuple[int, str]:
    request = urllib.request.Request(f"http://127.0.0.1:{port}{address}", headers=headers)
    try:
        with urllib.request.urlopen(request, timeout=10) as answer:
            return int(answer.status), answer.read().decode("utf-8")
    except urllib.error.HTTPError as refused:
        return refused.code, refused.read().decode("utf-8")


@contextmanager
def served(root: Path, home: Path) -> Iterator[tuple[int, subprocess.Popen[str]]]:
    """The suite's own program serving the pages of the project at `root`, until the block ends. It is
    then stopped the way Ctrl-C stops it."""
    port = a_free_port()
    kept = {name: value for name, value in os.environ.items() if not name.startswith("SUITE_")}
    program = subprocess.Popen(
        [str(PROGRAM), "serve", "--port", str(port)],
        env=kept | {"SUITE_ROOT": str(root), "SUITE_HOME": str(home)},
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    )
    try:
        started = time.monotonic()
        while True:
            if program.poll() is not None:
                raise AssertionError(f"the program ended at once: {program.stderr and program.stderr.read()}")
            try:
                get(port, "/key")
                break
            except (ConnectionError, urllib.error.URLError):
                if time.monotonic() - started > READY_WITHIN:
                    raise AssertionError(f"no answer within {READY_WITHIN:.0f} seconds") from None
                time.sleep(0.2)
        yield port, program
    finally:
        program.send_signal(signal.SIGINT)
        try:
            program.wait(timeout=20)
        except subprocess.TimeoutExpired:
            program.kill()
            program.wait(timeout=20)


def own_address_on_the_network() -> str | None:
    """This computer's address as another computer would reach it, or None when it has none."""
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as probe:
            probe.connect(("192.0.2.1", 9))  # nothing is sent: it only asks which address would be used
            address = str(probe.getsockname()[0])
    except OSError:
        return None
    return None if address.startswith("127.") else address


def test_the_program_serves_the_pages_of_a_project_and_ends_when_told(tmp_path: Path) -> None:
    project = a_project(tmp_path)
    with served(project.root, project.home) as (port, program):
        code, page = get(port, "/key")
        assert code == 200
        assert "<h1>Key: marks and words</h1>" in page and "widgets" in page
        assert get(port, "/no-such-page")[0] == 404
        assert get(port, "/static/app.css")[0] == 200
        # Under another name than this computer's, it answers nothing of its own.
        assert get(port, "/key", Host="example.org")[0] == 400
        press = urllib.request.Request(f"http://127.0.0.1:{port}/key", data=b"note=hello", method="POST")
        with pytest.raises(urllib.error.HTTPError) as refused:
            urllib.request.urlopen(press, timeout=10)
        assert refused.value.code == 403
    said, complained = program.communicate()
    assert program.returncode == 0
    assert said.startswith(f"The pages are at http://localhost:{port}/ on this computer only.")
    assert "Traceback" not in complained


def test_the_program_cannot_be_reached_from_outside_this_computer(tmp_path: Path) -> None:
    outside = own_address_on_the_network()
    if outside is None:
        pytest.skip("this computer has no address on a network, so there is no outside to try from")
    project = a_project(tmp_path)
    with served(project.root, project.home) as (port, _), socket.socket() as caller:
        caller.settimeout(5)
        assert caller.connect_ex((outside, port)) != 0


def test_the_real_records_are_served() -> None:
    with served(REAL_PROJECT, Path(os.environ["SUITE_HOME"])) as (port, _):
        code, page = get(port, "/key")
    assert code == 200
    assert "How slowly can a monotone formula shrink?" in page
    assert "The hub is " in page and "cannot be read" not in page


REAL_OPENINGS = ("475edf736ec8", "184b0b566a05", "ac06f268fe5f")


def test_every_built_page_of_the_three_real_openings_loads() -> None:
    """The opening in hand and the two older ones, whose folders hold less: each of their pages is read
    from the records as they stand, and says of nothing that it cannot be read."""
    pages = (
        "summary",
        "exploration",
        "ideas",
        "ideas?view=map",
        "ideas?view=attempts",
        "statements",
        "evidence",
        "feedback",
        "text",
    )
    with served(REAL_PROJECT, Path(os.environ["SUITE_HOME"])) as (port, _):
        answers = {
            f"{name}/{page}": get(port, f"/openings/{name}/{page}")
            for name in REAL_OPENINGS
            for page in pages
        }
        one = get(port, "/openings/475edf736ec8/statements/S1")
        idea = get(port, "/openings/475edf736ec8/ideas/R-6")
    assert {address: code for address, (code, _) in answers.items() if code != 200} == {}
    assert [address for address, (_, page) in answers.items() if "cannot be read" in page] == []
    assert one[0] == 200 and "The proof, in numbered steps" in one[1]
    assert "Where this opening stands" in answers["475edf736ec8/summary"][1]
    assert idea[0] == 200 and "The attempt on this idea, stage by stage" in idea[1]
    assert "Candidates to work on" in answers["475edf736ec8/ideas"][1]
    assert 'class="map"' in answers["475edf736ec8/ideas?view=map"][1]
    assert "No run of the exploration has made ideas" in answers["ac06f268fe5f/ideas"][1]
    # The search: the run's 14 steps as the tree has them, and the techniques counted against the real
    # manual, which the suite reads where it lies.
    searched = answers["475edf736ec8/exploration"][1]
    assert "14 steps: 11 from the opening, 3 from an idea already found" in searched
    assert (
        "13 of 26" in searched and "5 of 6" in searched and "What is tried next on this opening?" in searched
    )
    assert (
        "No run of the exploration is recorded for this opening yet."
        in answers["ac06f268fe5f/exploration"][1]
    )
    # The older openings say what they lack instead of showing nothing.
    assert "No statement is written yet" in answers["ac06f268fe5f/statements"][1]
    assert "This opening declares no check." in answers["ac06f268fe5f/evidence"][1]


@pytest.mark.skipif(not EDGE.exists(), reason="the Windows browser is not on this computer")
def test_the_windows_browser_opens_a_page(tmp_path: Path) -> None:
    project = a_project(tmp_path)
    with served(project.root, project.home) as (port, _):
        browser = subprocess.run(
            [str(EDGE), "--headless=new", "--disable-gpu", "--dump-dom", f"http://localhost:{port}/key"],
            capture_output=True,
            text=True,
            timeout=90,
            check=False,
        )
    assert "<h1>Key: marks and words</h1>" in browser.stdout
    assert 'class="f-checked"' in browser.stdout
