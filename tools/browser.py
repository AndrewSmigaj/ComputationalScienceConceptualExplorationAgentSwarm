"""Drives this computer's Edge browser by hand or from a test: opens a page, reads it, fills a field, presses.

    python3 tools/devenv.py run python tools/browser.py <address> [--press <what>] [--fill <field>=<words>]
        [--picture] [--into <folder>] [--part <part of the page>]

It opens the address in a browser of its own (no window, and a profile folder of its own, so the owner's
browser and its tabs are never touched), does each --fill and --press in the order given, and prints the
page as a visitor meets it at the end: where it is, everything that can be pressed or written in, each with
a number, and the words the page shows. A press is a real press: the browser sends the form as it would for
a person.

--press takes the number of a button, a link or a fold, or words it shows; --fill takes the number of a
field, or its name. By its number nothing can be pressed or written in that the page does not show as it
stands: a fold is opened first, as a person would. For a field that is a list, the words are the choice as
the list shows it. With --into the words are also written to a file in that folder, and with --picture the
whole page is pictured there as it stands, folds open or closed, a tall page cut into pieces. Several
addresses can be given when there are no steps: each is opened and met in turn. It runs inside the suite's
environment, because it needs the websockets and Pillow libraries; the browser is the one Windows has.
"""

from __future__ import annotations

import argparse
import base64
import io
import json
import re
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.request
from collections.abc import Callable
from contextlib import ExitStack
from dataclasses import dataclass
from pathlib import Path
from types import TracebackType
from typing import Any
from urllib.parse import urlsplit

from PIL import Image
from websockets.sync.client import ClientConnection, connect

EDGE = Path("/mnt/c/Program Files (x86)/Microsoft/Edge/Application/msedge.exe")
# How long the browser may take to start, and a page to load after a press.
STARTS_WITHIN, LOADS_WITHIN = 60.0, 30.0
# The file in which the browser says which port it listens on for whoever drives it.
PORT_FILE = "DevToolsActivePort"

# The window a page is laid out in, and how tall a piece of a picture is at most: a tall page is cut, so
# that each piece can be read at its own size. No picture is taller than the browser can draw.
WIDTH, HEIGHT, PIECE, TALLEST = 1440, 900, 1400, 16000
# How many of a page's own controls are listed before the list is cut, and how long what is printed may be
# when the whole is also written to a file.
LISTED_AT_MOST, PRINTED_AT_MOST = 150, 24000

# What the scripts below share. Everything a visitor can press or write in is listed in the order the page
# holds it, and that order is its number. What the page does not draw as it stands (a closed fold hides it,
# or a part that opens only when it is gone to) is hidden: a person cannot press it. A fold's heading and a
# link to a place on the same page lead to no new page, and `press` says so. A link can also be a shape of
# a drawing: it is named by the drawing's own words for it, and pressed as the browser presses a shape.
SHARED = """
  const LISTED = "button, a[href], input:not([type=hidden]), textarea, select, summary";
  const squeezed = words => (words || "").replace(/\\s+/g, " ").trim();
  const shown = one => squeezed(one.innerText || one.value);
  const isField = one => one.tagName === "TEXTAREA" || one.tagName === "SELECT" ||
    (one.tagName === "INPUT" && one.type !== "submit");
  const isLink = one => one.tagName.toLowerCase() === "a";
  const drawn = one => one.querySelector ? one.querySelector("title") : null;
  const named = one => squeezed(
    one.innerText || (drawn(one) ? drawn(one).textContent : one.textContent) || one.value);
  const leads = one => new URL(typeof one.href === "string" ? one.href : one.href.baseVal, document.baseURI);
  const hidden = one => !one.checkVisibility();
  const foldOf = one => {
    const from = one.tagName === "SUMMARY" ? one.parentElement.parentElement : one.parentElement;
    return from ? from.closest("details") : null;
  };
  const press = one => {
    const stays = one.tagName === "SUMMARY" || (isLink(one) && leads(one).hash !== "" &&
      leads(one).href.split("#")[0] === location.href.split("#")[0]);
    if (!stays) window.__pressed = true;
    if (typeof one.click === "function") one.click();
    else one.dispatchEvent(new MouseEvent("click", {bubbles: true, cancelable: true, view: window}));
    return stays ? "stays" : "goes";
  };
"""
# The control a press by words means: a button, a link or the heading of a fold that shows `words`, in the
# part of the page `within` names (all of it when empty). The shortest such control is taken, so "Send"
# finds the button and not a paragraph that mentions it.
FIND = f"""
((words, within) => {{{SHARED}
  const part = within ? document.querySelector(within) : document;
  if (!part) return "";
  const found = [...part.querySelectorAll("button, a[href], input[type=submit], summary")]
    .filter(one => shown(one).includes(words))
    .sort((a, b) => shown(a).length - shown(b).length);
  return found.length ? press(found[0]) : "";
}})
"""
CONTROLS = f"""
(() => {{{SHARED}
  const all = [...document.querySelectorAll(LISTED)];
  const own = label => squeezed([...label.childNodes].filter(node => node.nodeType === 3)
    .map(node => node.textContent).join(" "));
  const around = document.querySelector("main") !== null;
  return all.map((one, index) => {{
    const field = isField(one), list = one.tagName === "SELECT";
    const label = !field ? "" : (one.labels && one.labels.length ? own(one.labels[0]) : "") ||
      one.getAttribute("aria-label") || one.placeholder || one.name;
    const fold = foldOf(one), row = one.closest("tr, li");
    return {{
      number: index + 1,
      kind: field ? "field" : one.tagName === "SUMMARY" ? "fold" : isLink(one) ? "link" : "button",
      shows: field ? squeezed(label) : named(one),
      holds: !field ? "" : list ? squeezed(one.selectedOptions.length ? one.selectedOptions[0].label : "")
        : one.value,
      choices: list ? [...one.options].map(choice => squeezed(choice.label)) : [],
      open: one.tagName === "SUMMARY" && one.parentElement.open,
      hidden: hidden(one),
      frame: around && one.closest("main") === null,
      fold: fold ? all.indexOf(fold.querySelector(":scope > summary")) + 1 : 0,
      row: row ? squeezed(row.innerText).slice(0, 60) : "",
    }};
  }});
}})()
"""
PRESS = f"""
((number) => {{{SHARED}
  const one = document.querySelectorAll(LISTED)[number - 1];
  if (!one || isField(one)) return "";
  return hidden(one) ? "hidden" : press(one);
}})
"""
WRITE = f"""
((number, words) => {{{SHARED}
  const one = document.querySelectorAll(LISTED)[number - 1];
  if (!one || !isField(one)) return "";
  if (hidden(one)) return "hidden";
  if (one.tagName !== "SELECT") {{ one.value = words; return "written"; }}
  const choice = [...one.options].find(each => squeezed(each.label) === words);
  if (!choice) return "no such choice";
  one.value = choice.value;
  return "written";
}})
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


class Hidden(Exception):
    """The control is on the page, and the page does not show it as it stands: a person would have to
    open the fold it is in first. The message says which."""


@dataclass(frozen=True)
class Control:
    """One thing on a page that can be pressed or written in, as a visitor meets it."""

    number: int  # its place among all of them, in the order the page holds them
    kind: str  # "button", "link", "fold" or "field"
    shows: str  # the words on it; for a field, what it is called on the page
    holds: str = ""  # a field: what it holds now
    choices: tuple[str, ...] = ()  # a field that is a list: what can be chosen
    open: bool = False  # a fold: whether it is open
    hidden: bool = False  # the page does not show it as it stands
    frame: bool = False  # it belongs to what is around every page, not to the page itself
    fold: int = 0  # the number of the fold it is in, 0 when it is in none
    row: str = ""  # how the row of a table or of a list it is in begins

    def said(self, with_its_row: bool = False) -> str:
        """One line for a visitor: its number, what it is, what it shows, and how it stands."""
        line = f"[{self.number}] {self.kind} “{self.shows}”"
        if self.kind == "fold":
            line += ", open" if self.open else ", closed"
        if self.kind == "field":
            line += f", holds “{self.holds}”" if self.holds else ", empty"
            line += f", one of: {' | '.join(self.choices)}" if self.choices else ""
        if with_its_row and self.row:
            line += f", in the row “{self.row}”"
        return line + (" (not shown as the page stands)" if self.hidden and not self.fold else "")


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
                "--hide-scrollbars",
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
        self._window(HEIGHT)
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

    def _window(self, height: int) -> None:
        """Lay the page out as in a window of the width a person works at, and as tall as given."""
        self._ask(
            "Emulation.setDeviceMetricsOverride",
            width=WIDTH,
            height=height,
            deviceScaleFactor=1,
            mobile=False,
        )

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

    def controls(self) -> list[Control]:
        """Everything on the page that can be pressed or written in, numbered in the order the page holds
        it. The numbers hold until the page changes."""
        return [Control(**{**one, "choices": tuple(one["choices"])}) for one in self._value(CONTROLS) or []]

    def press_number(self, number: int) -> None:
        """Press the button, the link or the fold with this number, as a person would: not while the page
        hides it."""
        led = self._value(f"{PRESS}({number})")
        if not led:
            raise NotThere(f"nothing that can be pressed has the number {number}")
        if led == "hidden":
            raise Hidden(self._hides(number))
        if led == "goes":
            self._loaded(after_a_press=True)

    def write(self, number: int, words: str) -> None:
        """Write `words` into the field with this number, or choose them where the field is a list."""
        done = self._value(f"{WRITE}({number}, {json.dumps(words)})")
        if not done:
            raise NotThere(f"no field has the number {number}")
        if done == "hidden":
            raise Hidden(self._hides(number))
        if done != "written":
            raise NotThere(f"the list [{number}] has no choice “{words}”")

    def _hides(self, number: int) -> str:
        fold = self.controls()[number - 1].fold
        how = f"open the fold [{fold}] first" if fold else "it opens from somewhere else on the page"
        return f"the page does not show [{number}] as it stands: {how}"

    def picture(self, folder: Path, name: str) -> list[Path]:
        """Pictures of the whole page as it stands now, folds open or closed and fields as they are filled,
        a tall page cut into pieces. Gives the files written, from the top of the page down."""
        tall = min(int(self._value("document.documentElement.scrollHeight")), TALLEST)
        self._window(max(tall, HEIGHT))
        try:
            shot = self._ask("Page.captureScreenshot", format="png")
        finally:
            self._window(HEIGHT)
        folder.mkdir(parents=True, exist_ok=True)
        written = []
        with Image.open(io.BytesIO(base64.b64decode(shot["data"]))) as whole:
            pieces = -(-whole.height // PIECE)
            step = -(-whole.height // pieces)
            for index in range(pieces):
                path = folder / f"{name}.{index + 1}.png"
                whole.crop((0, index * step, whole.width, min((index + 1) * step, whole.height))).save(path)
                written.append(path)
        return written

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


Step = Callable[[Browser], None]


def listed(controls: list[Control]) -> list[str]:
    """One line for each control that stands by itself. What is inside a fold is told on the fold's own
    line, because that is what opening the fold gives; a row is named where two controls show the same."""
    by_number = {one.number: one for one in controls}

    def outermost(one: Control) -> int:
        while one.fold and by_number[one.fold].fold:
            one = by_number[one.fold]
        return one.fold

    alike = [(one.kind, one.shows) for one in controls if not one.fold]
    lines = []
    for one in controls:
        if one.fold:
            continue
        inside = [other.said() for other in controls if outermost(other) == one.number]
        line = one.said(with_its_row=alike.count((one.kind, one.shows)) > 1)
        lines.append(line + (f"; inside it: {', '.join(inside)}" if inside else ""))
    return lines


def met(page: Browser, part: str, pictures: list[Path]) -> str:
    """A page as a visitor meets it: where it is, what can be pressed or written in, and its words."""
    controls = page.controls()
    around = listed([one for one in controls if one.frame])
    own = listed([one for one in controls if not one.frame])
    lines = [f"address: {page.address()}"]
    lines += [f"picture: {one}" for one in pictures]
    lines += ["", "What can be pressed or written in (the number is what --press and --fill take):"]
    if around:
        lines.append("  around every page: " + " · ".join(around))
    lines += ["  " + line for line in own[:LISTED_AT_MOST]]
    if len(own) > LISTED_AT_MOST:
        lines.append(f"  ... and {len(own) - LISTED_AT_MOST} more, numbered on in the same order")
    words = "\n\n".join(page.shows(part)) if part else page.words()
    return "\n".join([*lines, "", f"The words of {'the part ' + part if part else 'the page'}:", words])


def a_name(address: str, folder: Path) -> str:
    """A name for what is kept of a visit: the address in plain letters, numbered when it was visited
    before."""
    parts = urlsplit(address)
    plain = re.sub(r"[^A-Za-z0-9]+", "-", f"{parts.path} {parts.query}").strip("-") or "front"
    name, visit = plain, 1
    while (folder / f"{name}.txt").exists():
        visit += 1
        name = f"{plain}-{visit}"
    return name


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(prog="browser.py", description=__doc__.split("\n\n")[0])
    parser.add_argument("addresses", nargs="+", metavar="address")
    parser.add_argument(
        "--fill", action="append", default=[], metavar="FIELD=WORDS", dest="steps", type=_fill
    )
    parser.add_argument("--press", action="append", default=[], metavar="WHAT", dest="steps", type=_press)
    parser.add_argument("--picture", action="store_true", help="picture the whole page into the folder")
    parser.add_argument("--into", type=Path, metavar="FOLDER", help="keep the words, and the pictures, here")
    parser.add_argument("--part", default="", help="only the words of this part, as a style sheet names it")
    args = parser.parse_args(argv)
    if args.steps and len(args.addresses) > 1:
        parser.error("the steps are made on one page: give one address")
    if args.picture and args.into is None:
        parser.error("--picture needs --into <folder>")
    refused = 0
    with Browser() as browser:
        for address in args.addresses:
            browser.open(address)
            try:
                for step in args.steps:
                    step(browser)
            except (NotThere, Hidden) as why:
                refused = 1
                print(f"NOT DONE: {why}. The steps after it were not tried. The page as it stands:")
            name = a_name(address, args.into) if args.into else ""
            pictures = browser.picture(args.into, name) if args.picture else []
            seen = met(browser, args.part, pictures)
            if args.into:
                whole = args.into / f"{name}.txt"
                args.into.mkdir(parents=True, exist_ok=True)
                whole.write_text(seen + "\n", encoding="utf-8")
                if len(seen) > PRINTED_AT_MOST:
                    seen = f"{seen[:PRINTED_AT_MOST]}\n... cut here; the whole is in {whole}"
                else:
                    seen = f"{seen}\n\n(also kept as {whole})"
            print(seen, end="\n\n")
    return refused


def _fill(given: str) -> Step:
    """--fill 12=words writes into the field numbered 12; --fill note=words into the first field so named."""
    field, _, words = given.partition("=")
    if field.isdigit():
        return lambda page: page.write(int(field), words)
    return lambda page: page.fill(field, words)


def _press(given: str) -> Step:
    """--press 12 presses what is numbered 12; --press Send the shortest control that shows the word."""
    if given.isdigit():
        return lambda page: page.press_number(int(given))
    return lambda page: page.press(given)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
