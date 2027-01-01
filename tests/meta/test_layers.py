"""Guards: the layer rule. No forbidden import; pure parts stay pure; no critic sees a key; no page acts."""

from __future__ import annotations

import ast
import tomllib
from collections.abc import Iterator
from dataclasses import dataclass, field
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
PACKAGE = "suite"


@dataclass(frozen=True)
class Rules:
    """The table in pyproject.toml: what each part may import, which parts must stay pure, and which
    modules the parts that make a critic's view may never import."""

    layers: dict[str, frozenset[str]]
    pure: frozenset[str]
    forbidden: frozenset[str]
    blind: frozenset[str] = frozenset()
    unseen: frozenset[str] = frozenset()
    libraries: dict[str, frozenset[str]] = field(default_factory=dict)  # a library, and the parts it is for


def read_rules(pyproject: Path) -> Rules:
    table = tomllib.loads(pyproject.read_text(encoding="utf-8"))["tool"]["suite"]
    return Rules(
        layers={part: frozenset(allowed) for part, allowed in table["layers"].items()},
        pure=frozenset(table["purity"]["parts"]),
        forbidden=frozenset(table["purity"]["forbidden"]),
        blind=frozenset(table["unseen"]["parts"]),
        unseen=frozenset(table["unseen"]["modules"]),
        libraries={name: frozenset(parts) for name, parts in table["libraries"].items()},
    )


def table_problems(rules: Rules) -> list[str]:
    """A table that cannot be a layering: it names a part it does not list, or two parts allow each other."""
    found = [
        f"the table lets '{part}' import '{name}', which it does not list"
        for part, allowed in rules.layers.items()
        for name in sorted(allowed - rules.layers.keys())
    ]
    found += [
        f"the purity list names '{part}', which the table does not list"
        for part in sorted(rules.pure - rules.layers.keys())
    ]
    found += [
        f"the unseen list names '{part}', which the table does not list"
        for part in sorted(rules.blind - rules.layers.keys())
    ]
    found += [
        f"the library '{name}' is for '{part}', which the table does not list"
        for name, parts in sorted(rules.libraries.items())
        for part in sorted(parts - rules.layers.keys())
    ]

    def reaches(start: str, goal: str, seen: frozenset[str] = frozenset()) -> bool:
        return any(
            nxt == goal or (nxt not in seen and reaches(nxt, goal, seen | {nxt}))
            for nxt in rules.layers.get(start, frozenset())
        )

    found += [
        f"the table lets '{part}' reach itself through its own imports"
        for part in rules.layers
        if reaches(part, part)
    ]
    return found


def imports(tree: ast.Module, package: tuple[str, ...]) -> Iterator[str]:
    """Every module a file imports, as a full dotted name; `package` is the package the file is in."""
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            yield from (alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom):
            base = package[: len(package) - (node.level - 1)] if node.level else ()
            prefix = ".".join([*base, *([node.module] if node.module else [])])
            # `from suite import store` names the part in what is imported, so both halves are joined.
            yield from (f"{prefix}.{alias.name}" for alias in node.names)


def opens_a_file(tree: ast.Module) -> bool:
    return any(
        isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "open"
        for node in ast.walk(tree)
    )


def violations(package_dir: Path, rules: Rules) -> list[str]:
    """Each breach of the table in the package at `package_dir`, one line per breach."""
    found = []
    for path in sorted(package_dir.rglob("*.py")):
        inside = path.relative_to(package_dir)
        where = inside.as_posix()
        is_package_file = inside == Path("__init__.py")
        part = "" if is_package_file else inside.parts[0].removesuffix(".py")
        if not is_package_file and part not in rules.layers:
            found.append(f"{where}: the part '{part}' is not in the table of layers in pyproject.toml")
            continue
        allowed = rules.layers.get(part, frozenset())
        tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
        for name in sorted(set(imports(tree, (PACKAGE, *inside.parts[:-1])))):
            top, *rest = name.split(".")
            if (
                top == PACKAGE
                and rest
                and rest[0] in rules.layers
                and rest[0] != part
                and rest[0] not in allowed
            ):
                found.append(f"{where}: '{part or PACKAGE}' may not import '{rest[0]}' ({name})")
            if top in rules.libraries and part not in rules.libraries[top]:
                only = ", ".join(sorted(rules.libraries[top]))
                found.append(f"{where}: the library '{top}' is for '{only}' alone")
            if part in rules.pure and top in rules.forbidden:
                found.append(f"{where}: '{part}' holds rules only and may not import '{top}'")
            hidden = next((one for one in sorted(rules.unseen) if f"{name}.".startswith(f"{one}.")), None)
            if part in rules.blind and hidden:
                found.append(
                    f"{where}: '{part}' makes what another model is shown and may not import '{hidden}'"
                )
        if part in rules.pure and opens_a_file(tree):
            found.append(f"{where}: '{part}' holds rules only and may not open a file")
    return found


RULES = Rules(
    layers={
        "domain": frozenset(),
        "ports": frozenset({"domain"}),
        "critics": frozenset({"domain"}),
        "store": frozenset({"domain", "ports"}),
        "services": frozenset({"domain", "ports", "critics"}),
        "views": frozenset({"domain", "ports"}),
        "web": frozenset({"views"}),
    },
    pure=frozenset({"domain"}),
    forbidden=frozenset({"pathlib", "subprocess"}),
    blind=frozenset({"critics"}),
    unseen=frozenset({"suite.domain.keys", "suite.domain.claimsets"}),
    libraries={"starlette": frozenset({"web"})},
)


def made_up_suite(root: Path, files: dict[str, str]) -> Path:
    package_dir = root / PACKAGE
    for name, text in {"__init__.py": "", **files}.items():
        path = package_dir / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
    return package_dir


def test_the_suite_keeps_to_its_table() -> None:
    rules = read_rules(ROOT / "pyproject.toml")
    assert table_problems(rules) == []
    assert violations(ROOT / "src" / PACKAGE, rules) == []


def test_imports_the_table_allows_pass(tmp_path: Path) -> None:
    files = {
        "domain/__init__.py": "",
        "domain/claims.py": "from . import shapes\nfrom .shapes import Claim\nimport json\n",
        "domain/shapes.py": "Claim = dict\n",
        "ports.py": "from suite.domain.shapes import Claim\n",
        "store/__init__.py": "from pathlib import Path\nfrom ..domain import shapes\n",
        "store/files.py": "from suite import ports\n",
        "services.py": "from . import ports\nfrom .domain import shapes, keys\nimport suite\n",
        "critics/__init__.py": "",
        "critics/views.py": "from suite.domain.claims import Claim\nfrom suite.domain import keyspace\n",
        "views/pages.py": "from suite.ports import ClaimSets\nfrom suite.domain import claims\n",
        "web/app.py": "from starlette.routing import Route\nfrom suite.views.pages import Pages\n",
    }
    assert violations(made_up_suite(tmp_path, files), RULES) == []


@pytest.mark.parametrize(
    ("file", "line", "part", "target"),
    [
        ("domain/claims.py", "from suite.store import files", "domain", "store"),
        ("domain/claims.py", "from suite import store", "domain", "store"),
        ("domain/claims.py", "import suite.store.files", "domain", "store"),
        ("domain/deep/claims.py", "from ...store import files", "domain", "store"),
        ("domain/claims.py", "from .. import ports", "domain", "ports"),
        ("ports.py", "from .services import ask", "ports", "services"),
        ("store/files.py", "from ..services import ask", "store", "services"),
        ("services.py", "from .store.files import read", "services", "store"),
        ("__init__.py", "from .domain import shapes", PACKAGE, "domain"),
        # A page can never act: neither what a page says nor the page itself reaches anything that could.
        ("web/app.py", "from suite.services.door import Door", "web", "services"),
        ("web/app.py", "from suite import services", "web", "services"),
        ("web/app.py", "from suite.store import files", "web", "store"),
        ("web/forms.py", "from ..domain import claims", "web", "domain"),
        ("web/app.py", "from suite import ports", "web", "ports"),
        ("views/pages.py", "from suite.services import door", "views", "services"),
        ("views/pages.py", "from suite.store.files import write_whole", "views", "store"),
    ],
)
def test_an_import_the_table_forbids_is_reported(
    tmp_path: Path, file: str, line: str, part: str, target: str
) -> None:
    found = violations(made_up_suite(tmp_path, {file: line + "\n"}), RULES)
    assert len(found) == 1
    assert f"'{part}' may not import '{target}'" in found[0]


@pytest.mark.parametrize(
    ("line", "hidden"),
    [
        ("from suite.domain.keys import Key", "suite.domain.keys"),
        ("from suite.domain import keys", "suite.domain.keys"),
        ("import suite.domain.keys", "suite.domain.keys"),
        ("from ..domain import keys", "suite.domain.keys"),
        ("from ..domain.keys import mismatches", "suite.domain.keys"),
        ("from suite.domain.claimsets import ClaimSet", "suite.domain.claimsets"),
    ],
)
def test_what_makes_a_critics_view_may_not_import_what_a_critic_must_not_see(
    tmp_path: Path, line: str, hidden: str
) -> None:
    found = violations(made_up_suite(tmp_path, {"critics/views.py": line + "\n"}), RULES)
    assert found == [
        f"critics/views.py: 'critics' makes what another model is shown and may not import '{hidden}'"
    ]


def test_a_page_is_given_what_it_says_and_nothing_that_acts() -> None:
    """The real table: the web face rests on the views alone, and the views on the records and on what reads
    them. Widening either is a change to what a page can do, and has to be made here as well."""
    rules = read_rules(ROOT / "pyproject.toml")
    assert rules.layers["web"] == frozenset({"views"})
    assert rules.layers["views"] == frozenset({"domain", "ports"})
    assert "views" in rules.pure


@pytest.mark.parametrize(
    ("file", "line"),
    [
        ("views/pages.py", "from starlette.responses import HTMLResponse"),
        ("services.py", "import starlette"),
        ("domain/claims.py", "from starlette import routing"),
    ],
)
def test_a_library_of_the_pages_outside_the_web_face_is_reported(
    tmp_path: Path, file: str, line: str
) -> None:
    found = violations(made_up_suite(tmp_path, {file: line + "\n"}), RULES)
    assert found == [f"{file}: the library 'starlette' is for 'web' alone"]


def test_a_part_the_table_does_not_list_is_reported(tmp_path: Path) -> None:
    found = violations(made_up_suite(tmp_path, {"helpers.py": "", "extras/__init__.py": ""}), RULES)
    assert [line.split(":")[0] for line in found] == ["extras/__init__.py", "helpers.py"]
    assert all("not in the table" in line for line in found)


@pytest.mark.parametrize(
    ("text", "said"),
    [
        ("from pathlib import Path\n", "may not import 'pathlib'"),
        ("import subprocess\n", "may not import 'subprocess'"),
        ("def load(name: str) -> str:\n    return open(name).read()\n", "may not open a file"),
    ],
)
def test_a_pure_part_that_touches_the_outside_is_reported(tmp_path: Path, text: str, said: str) -> None:
    found = violations(made_up_suite(tmp_path, {"domain/claims.py": text}), RULES)
    assert len(found) == 1
    assert said in found[0]


def test_a_table_that_is_not_a_layering_is_reported() -> None:
    unknown = Rules(
        {"domain": frozenset({"shapes"})}, frozenset({"rules"}), frozenset(), blind=frozenset({"critics"})
    )
    assert table_problems(unknown) == [
        "the table lets 'domain' import 'shapes', which it does not list",
        "the purity list names 'rules', which the table does not list",
        "the unseen list names 'critics', which the table does not list",
    ]
    stray = Rules({"domain": frozenset()}, frozenset(), frozenset(), libraries={"jinja2": frozenset({"web"})})
    assert table_problems(stray) == ["the library 'jinja2' is for 'web', which the table does not list"]
    circle = Rules(
        {"a": frozenset({"b"}), "b": frozenset({"c"}), "c": frozenset({"a"})}, frozenset(), frozenset()
    )
    assert len(table_problems(circle)) == 3
