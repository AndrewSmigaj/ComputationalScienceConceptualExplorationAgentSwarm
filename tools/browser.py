"""Drives this computer's Edge browser by hand or from a test: opens a page, reads it, fills a field, presses.

    python3 tools/devenv.py run python tools/browser.py <address> [--fill <name>=<words>] [--press <words>]

It opens the address in a browser of its own (no window, and a profile folder of its own, so the owner's
browser and its tabs are never touched), does each --fill and --press in the order given, and prints the
words the page shows at the end. A press is a real press: the browser sends the form as it would for a
person. It runs inside the suite's environment, because it needs the websockets library; the browser is the
one Windows has.
"""

from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.request
from contextlib import ExitStack
from pathlib import Path
from types import TracebackType
from typing import Any

from websockets.sync.client import ClientConnection, connect

EDGE = Path("/mnt/c/Program Files (x86)/Microsoft/Edge/Application/msedge.exe")
# How long the browser may take to start, and a page to load after a press.
STARTS_WITHIN, LOADS_WITHIN = 60.0, 30.0
# The file in which the browser says which port it listens on for whoever drives it.
PORT_FILE = "DevToolsActivePort"

# The control a press means: a button, a link or the heading of a fold that shows `words`, in the part of the
# page `within` names (all of it when empty). The shortest such control is taken, so "Send" finds the button
# and not a paragraph that mentions it. A fold's heading and a link to a place on the same page lead to no
# new page, and the script says so.
FIND = """
((words, within) => {
  const part = within ? document.querySelector(within) : document;
  if (!part) return "";
  const shown = one => (one.innerText || one.value || "").replace(/\\s+/g, " ").trim();
  const found = [...part.querySelectorAll("button, a[href], input[type=submit], summary")]
    .filter(one => shown(one).includes(words))
    .sort((a, b) => shown(a).length - shown(b).length);
  if (!found.length) return "";
  const one = found[0];
  const stays = one.tagName === "SUMMARY" ||
    (one.tagName === "A" && one.hash !== "" && one.pathname === location.pathname);
  if (!stays) window.__pressed = true;
  one.click();
  return stays ? "stays" : "goes";
})
"""
HOLDS = """
((name, within) => {
  const part = within ? document.querySelector(within) : document;
  const field = part ? part.querySelector(`[name="${name}"]`) : null;
  return field ? field.value : null;
})
"""
FILL = """
((name, words, within) => {
  const part = within ? document.querySelector(within) : document;
  const field = part ? part.querySelector(`[name="${name}"]`) : null;
  if (!field) return false;
  field.value = words;
  return true;
})
"""


class NotThere(Exception):
    """The page has no such control or field. The message says what was looked for."""


def _in(within: str) -> str:
    return f" in {within}" if within else ""


def _windows(path: Path) -> str:
    done = subprocess.run(["wslpath", "-w", str(path)], check=True, capture_output=True, text=True)
    return done.stdout.strip()


def _windows_temp() -> Path:
    """Windows' own folder for passing files, as a path of the Linux side. The browser is a Windows
    program and keeps its profile only in a Windows folder."""
    said = subprocess.run(
        ["cmd.exe", "/c", "echo %TEMP%"], check=True, capture_output=True, text=True, cwd="/mnt/c"
    )
    there = subprocess.run(["wslpath", "-u", said.stdout.strip()], check=True, capture_output=True, text=True)
    return Path(there.stdout.strip())


class Browser:
    """One browser with one page, started when the block begins and closed when it ends."""

    def __init__(self) -> None:
        self._profile = Path(tempfile.mkdtemp(prefix="suite-browser-", dir=_windows_temp()))
        self._edge: subprocess.Popen[bytes] | None = None
        self._page: ClientConnection | None = None
        self._open = ExitStack()
        self._port = 0
        self._sent = 0

    def __enter__(self) -> Browser:
        self._edge = subprocess.Popen(
            [
                str(EDGE),
                "--headless=new",
                "--disable-gpu",
                "--no-first-run",
                "--remote-debugging-port=0",
                f"--user-data-dir={_windows(self._profile)}",
                "about:blank",
            ],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        self._port = self._its_port()
        with urllib.request.urlopen(f"http://127.0.0.1:{self._port}/json/list", timeout=10) as answer:
            pages = [one for one in json.load(answer) if one.get("type") == "page"]
        page = connect(pages[0]["webSocketDebuggerUrl"], max_size=None, open_timeout=STARTS_WITHIN)
        self._page = self._open.enter_context(page)
        return self

    def __exit__(
        self, kind: type[BaseException] | None, error: BaseException | None, trace: TracebackType | None
    ) -> None:
        try:
            self._open.close()
            if self._port:
                self._close_the_browser()
        finally:
            if self._edge is not None:
                try:
                    self._edge.wait(timeout=20)
                except subprocess.TimeoutExpired:
                    self._edge.kill()
            shutil.rmtree(self._profile, ignore_errors=True)

    def _its_port(self) -> int:
        file, started = self._profile / PORT_FILE, time.monotonic()
        while time.monotonic() - started < STARTS_WITHIN:
            if file.is_file() and (lines := file.read_text(encoding="utf-8").split()):
                return int(lines[0])
            time.sleep(0.2)
        raise TimeoutError(f"the browser did not start within {STARTS_WITHIN:.0f} seconds")

    def _close_the_browser(self) -> None:
        """Ask the browser itself to close: it then ends every process it started."""
        try:
            with urllib.request.urlopen(f"http://127.0.0.1:{self._port}/json/version", timeout=10) as answer:
                whole = json.load(answer)["webSocketDebuggerUrl"]
            with connect(whole, open_timeout=10) as browser:
                browser.send(json.dumps({"id": 1, "method": "Browser.close"}))
        except OSError:
            pass  # it has gone already

    def _ask(self, method: str, **params: Any) -> dict[str, Any]:
        assert self._page is not None, "the browser is used inside its block"
        self._sent += 1
        self._page.send(json.dumps({"id": self._sent, "method": method, "params": params}))
        while True:
            said = json.loads(self._page.recv(timeout=LOADS_WITHIN))
            if said.get("id") == self._sent:
                if "error" in said:
                    raise RuntimeError(f"{method}: {said['error'].get('message', said['error'])}")
                return dict(said.get("result", {}))

    def _value(self, expression: str) -> Any:
        said = self._ask("Runtime.evaluate", expression=expression, returnByValue=True)
        if "exceptionDetails" in said:
            raise RuntimeError(f"the page's script failed: {said['exceptionDetails'].get('text', '')}")
        return said["result"].get("value")

    def _loaded(self, after_a_press: bool = False) -> None:
        """Wait until the page is whole. After a press, that is the page the press led to: the page that
        was pressed carries a mark, and the one that follows does not."""
        ready = "document.readyState === 'complete'" + (
            " && window.__pressed !== true" if after_a_press else ""
        )
        started = time.monotonic()
        while time.monotonic() - started < LOADS_WITHIN:
            try:
                if self._value(ready):
                    return
            except RuntimeError:
                pass  # between two pages there is nothing to ask
            time.sleep(0.1)
        raise TimeoutError(f"no page was whole within {LOADS_WITHIN:.0f} seconds")

    def open(self, address: str) -> None:
        self._ask("Page.navigate", url=address)
        time.sleep(0.1)
        self._loaded()

    def fill(self, name: str, words: str, within: str = "") -> None:
        """Put `words` into the field called `name`. `within` names the part of the page it is in, as a
        style sheet names parts; the first such field of the whole page when empty."""
        if not self._value(f"{FILL}({json.dumps(name)}, {json.dumps(words)}, {json.dumps(within)})"):
            raise NotThere(f"no field called '{name}'{_in(within)}")

    def holds(self, name: str, within: str = "") -> str:
        """What the field called `name` holds now."""
        held = self._value(f"{HOLDS}({json.dumps(name)}, {json.dumps(within)})")
        if held is None:
            raise NotThere(f"no field called '{name}'{_in(within)}")
        return str(held)

    def press(self, words: str, within: str = "") -> None:
        """Press the button, the link or the heading of a fold that shows `words`, and wait for the page
        it leads to. A fold's heading and a link to a place on the same page lead to no new page."""
        led = self._value(f"{FIND}({json.dumps(words)}, {json.dumps(within)})")
        if not led:
            raise NotThere(f"no button, link or fold shows '{words}'{_in(within)}")
        if led == "goes":
            self._loaded(after_a_press=True)

    def words(self) -> str:
        """Everything the page shows, as words."""
        return str(self._value("document.body.innerText"))

    def address(self) -> str:
        return str(self._value("location.href"))

    def shows(self, selector: str) -> list[str]:
        """The words of each part of the page that `selector` (as a style sheet names parts) finds."""
        found = self._value(
            f"[...document.querySelectorAll({json.dumps(selector)})].map(one => one.innerText.trim())"
        )
        return [str(one) for one in found or []]


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(prog="browser.py", description=__doc__.split("\n\n")[0])
    parser.add_argument("address")
    parser.add_argument("--fill", action="append", default=[], metavar="NAME=WORDS", dest="steps", type=_fill)
    parser.add_argument("--press", action="append", default=[], metavar="WORDS", dest="steps", type=_press)
    args = parser.parse_args(argv)
    with Browser() as browser:
        browser.open(args.address)
        for step, *what in args.steps:
            getattr(browser, step)(*what)
        print(browser.address())
        print(browser.words())
    return 0


def _fill(given: str) -> tuple[str, str, str]:
    name, _, words = given.partition("=")
    return "fill", name, words


def _press(given: str) -> tuple[str, str]:
    return "press", given


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
