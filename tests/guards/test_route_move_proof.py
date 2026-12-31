"""``tools/route_move_proof.py`` can be refuted (ADR-0599).

It is what every pull request of the route split shows as its evidence, so it is broken here on
purpose: a clean move passes, and each way a move can go wrong is named. The trees are real — copies
of this one's ``web`` package, with the rest of the source linked in — so the tool is judged on the
code it will judge, before the first family has moved and after the last.

The first draft of the tool said HELD of three trees whose behaviour its reviewer had changed: a
word gone from ``ai/citations.py``, a decorator on ``register_trends``, an imposter inside
``RouteKit``. Each is a test below, and so is every line of the tool that could be taken out
unnoticed.
"""

from __future__ import annotations

import importlib.util
import json
import os
import shutil
import subprocess
import sys
from collections.abc import Callable
from pathlib import Path
from types import ModuleType
from typing import Any

import pytest

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "src" / "schedule_forensics"


def _load() -> ModuleType:
    spec = importlib.util.spec_from_file_location(
        "route_move_proof", ROOT / "tools/route_move_proof.py"
    )
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module  # its dataclasses resolve their annotations through it
    spec.loader.exec_module(module)
    return module


proof = _load()


def _tree(folder: Path) -> Path:
    """A tree of its own: the package linked in, ``web``'s modules copied so they can be changed."""
    package = folder / "src" / "schedule_forensics"
    (package / "web").mkdir(parents=True)
    for item in SRC.iterdir():
        if item.name not in ("web", "__pycache__"):
            (package / item.name).symlink_to(item)
    for item in (SRC / "web").iterdir():
        if item.suffix == ".py":
            (package / "web" / item.name).write_bytes(item.read_bytes())
        elif item.name != "__pycache__":
            (package / "web" / item.name).symlink_to(item)
    return folder


#: The line every module begins its imports with: what is put after it runs at import.
_FIRST = "\nfrom __future__ import annotations\n"
#: Two routes that stay in ``app.py`` for good, taken out here as a family is: between them they use
#: the app itself, the session (which goes to the kit), FastAPI's classes, a constant of another
#: module and the standard library.
_ROUTES = ("whoami", "healthz")
_PROBE = '''"""A family for this test."""

from __future__ import annotations

import os

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from schedule_forensics.web.chrome import _ASSET_VERSION
from schedule_forensics.web.routekit import RouteKit


def register_probe(app: FastAPI, kit: RouteKit) -> None:
    """The routes of this family."""
    session = kit.session

'''
_KIT = '''"""The kit, for this test."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass

from fastapi import FastAPI

from schedule_forensics.web.state import SessionState


@dataclass(frozen=True)
class RouteKit:
    session: Callable[[], SessionState]


def route_kit(app: FastAPI) -> RouteKit:
'''
_KIT_END = "\n\n    return RouteKit(session=session)\n"


def _web(tree: Path, name: str) -> Path:
    return tree / "src" / "schedule_forensics" / "web" / f"{name}.py"


def _change(path: Path, *pairs: tuple[str, str]) -> None:
    text = path.read_text(encoding="utf-8")
    for old, new in pairs:
        assert text.count(old) == 1, (path.name, text.count(old), old)
        text = text.replace(old, new)
    path.write_text(text, encoding="utf-8")


#: Whether this tree already has the real kit: then the probe's routes use that one.
_HAS_KIT = (SRC / "web" / "routekit.py").exists()


def _move(tree: Path) -> Path:
    """The two routes in a file of their own and the session's reader in the kit, word for word:
    a clean move, as every pull request of the split makes one."""
    import ast

    app = _web(tree, "app")
    takes = _ROUTES if _HAS_KIT else (*_ROUTES, "session")
    text = app.read_text(encoding="utf-8")
    lines = text.split("\n")
    factory = next(
        n for n in ast.parse(text).body if isinstance(n, ast.FunctionDef) and n.name == "create_app"
    )
    taken: dict[str, str] = {}
    for node in reversed(factory.body):
        if isinstance(node, ast.FunctionDef) and node.name in takes:
            first = (node.decorator_list or [node])[0].lineno - 1
            taken[node.name] = "\n".join(lines[first : node.end_lineno])
            put = ["    kit = route_kit(app)", "    session = kit.session"]
            lines[first : node.end_lineno] = put if node.name == "session" else []
    routes = "\n\n".join(taken[name] for name in _ROUTES)
    _web(tree, "routes_probe").write_text(f"{_PROBE}{routes}\n", encoding="utf-8")
    app.write_text("\n".join(lines), encoding="utf-8")
    imports = "from schedule_forensics.web.routes_probe import register_probe\n"
    if not _HAS_KIT:
        kit = f"{_KIT}{taken['session']}{_KIT_END}"
        _web(tree, "routekit").write_text(kit, encoding="utf-8")
        imports += "from schedule_forensics.web.routekit import route_kit\n"
    _change(
        app,
        ("\n    return app\n", "\n    register_probe(app, kit)\n    return app\n"),
        (_FIRST, _FIRST + imports),
    )
    return tree


#: This tree, read once.
_BASE = proof.Tree(ROOT)


def _definitions(head: Path) -> list[str]:
    wrong, _ = proof.compare_definitions(_BASE, proof.Tree(head))
    return list(wrong)


def test_a_clean_move_passes_and_is_seen(tmp_path: Path) -> None:
    head = _move(_tree(tmp_path / "head"))
    wrong, moved = proof.compare_definitions(_BASE, proof.Tree(head))
    assert wrong == []
    probe = dict.fromkeys(_ROUTES, "schedule_forensics.web.routes_probe")
    kit = {} if _HAS_KIT else {"session": "schedule_forensics.web.routekit"}
    assert moved == {**probe, **kit}
    others, told = proof.compare_files(_BASE, proof.Tree(head))
    assert (others, told) == ([], [])


#: The kit's first field, in the probe's kit and in the real one.
_FIELD = "    session: Callable[[], SessionState]\n"
#: (what is done to the moved tree, what the tool must say)
_BREAKS: dict[str, tuple[Callable[[Path], None], str]] = {
    "a word in a moved route": (
        lambda t: _change(_web(t, "routes_probe"), ('"app": "schedule-forensics"', '"app": "sf"')),
        "changed: nested whoami",
    ),
    "a word in a route that stayed": (
        lambda t: _change(_web(t, "app"), ('{"stopping": True}', '{"stopping": 1}')),
        "changed: nested shutdown",
    ),
    "a decorator": (
        lambda t: _change(
            _web(t, "routes_probe"), ('@app.get("/healthz")', '@app.post("/healthz")')
        ),
        "changed: nested healthz",
    ),
    "a constant": (
        lambda t: _change(_web(t, "app"), ("CLOSE_GRACE = ", "CLOSE_GRACE = 1 + ")),
        "changed: top CLOSE_GRACE",
    ),
    "a route lost": (
        lambda t: _change(_web(t, "routes_probe"), ("    def healthz(", "    def health(")),
        "lost: nested healthz",
    ),
    "something new": (
        lambda t: _change(_web(t, "app"), (_FIRST, f"{_FIRST}EXTRA = 1\n")),
        "new: top EXTRA",
    ),
    "a statement beside the definitions": (
        lambda t: _change(
            _web(t, "routes_probe"), (_FIRST, f"{_FIRST}\ntry:\n    X = 1\nfinally: ...\n")
        ),
        "gained a statement: top: Try",
    ),
    "a route there twice": (
        lambda t: _twice(_web(t, "routes_probe"), '    @app.get("/healthz")'),
        "changed: nested healthz",
    ),
    "two statements of create_app in the other order": (
        lambda t: _swap(
            _web(t, "app"),
            "app.state.active_requests = 0",
            "app.state.shutting_down = False",
        ),
        "changed their order",
    ),
    "create_app's own line": (
        lambda t: _change(
            _web(t, "app"), ("\ndef create_app(", "\n@staticmethod\ndef create_app(")
        ),
        "gained a statement: create_app itself",
    ),
    "a name that only an annotation uses": (
        lambda t: _change(
            _web(t, "routes_probe"),
            (
                "import FastAPI, Request\n",
                "import FastAPI\nfrom starlette.requests import Request\n",
            ),
        ),
        "uses Request",
    ),
    "an import that no module had": (
        lambda t: _change(_web(t, "routes_probe"), (_FIRST, f"{_FIRST}import antigravity\n")),
        "new import: antigravity",
    ),
    "a star import": (
        lambda t: _change(_web(t, "routes_probe"), (_FIRST, f"{_FIRST}from os.path import *\n")),
        "can rebind any name",
    ),
    "a `global`": (
        lambda t: _change(
            _web(t, "routes_probe"),
            (
                "    session = kit.session\n",
                "    session = kit.session\n\n    def f() -> None:\n        global os\n",
            ),
        ),
        "`global os`",
    ),
    "a decorator on the family's function": (
        lambda t: _change(_web(t, "routes_probe"), ("\ndef register_", "\n@print\ndef register_")),
        "register_probe is not the plain",
    ),
    "a default in the family's signature": (
        lambda t: _change(
            _web(t, "routes_probe"), ("kit: RouteKit) ->", "kit: RouteKit, x=print()) ->")
        ),
        "register_probe is not the plain",
    ),
    "a way out of the family's function": (
        lambda t: _change(
            _web(t, "routes_probe"),
            ("    session = kit.session\n", "    session = kit.session\n    return\n"),
        ),
        "gained a statement: inside: Return",
    ),
    "a second target beside a helper": (
        lambda t: _change(
            _web(t, "routes_probe"),
            ("    session = kit.session\n", "    session = os.x = kit.session\n"),
        ),
        "changed: nested session",
    ),
    "a kit that does more than hold": (
        lambda t: _change(
            _web(t, "routekit"),
            (_FIELD, f"{_FIELD}\n    def __post_init__(self) -> None:\n        print()\n"),
        ),
        "RouteKit holds more than fields",
    ),
    "a field with a default": (
        lambda t: _change(_web(t, "routekit"), (_FIELD, f"{_FIELD}    more: int = 3\n")),
        "RouteKit.more has a default",
    ),
    "a kit of another kind": (
        lambda t: _change(_web(t, "routekit"), ("@dataclass(frozen=True)", "@dataclass")),
        "RouteKit is not a plain",
    ),
    "a kit filled with something else": (
        lambda t: _change(_web(t, "routekit"), ("session=session", "session=lambda: session()")),
        "route_kit fills session with",
    ),
    "a second kit": (
        lambda t: _change(
            _web(t, "app"),
            (
                "    register_probe(app, kit)\n",
                "    kit = route_kit(app)\n    register_probe(app, kit)\n",
            ),
        ),
        "binds `kit` 2 times",
    ),
    "a setting of the app": (
        lambda t: _change(
            _web(t, "app"), ("app.state.active_requests = 0", "app.state.active_requests = 1")
        ),
        "create_app gained a statement",
    ),
    "a family registered with something else": (
        lambda t: _change(
            _web(t, "app"), ("register_probe(app, kit)", "register_probe(app, None)")
        ),
        "create_app gained a statement",
    ),
    "a helper from the kit under another's name": (
        lambda t: _change(
            _web(t, "routes_probe"), ("session = kit.session", "session = kit.other")
        ),
        "changed: nested session",
    ),
    "the right name from another module": (
        lambda t: _change(
            _web(t, "routes_probe"),
            ("web.chrome import _ASSET_VERSION", "web.launch import _ASSET_VERSION"),
        ),
        "whoami uses _ASSET_VERSION",
    ),
    "an import only a type checker sees": (
        lambda t: _change(
            _web(t, "routes_probe"),
            ("import os\n", "import os\nfrom typing import TYPE_CHECKING\n"),
            (
                "from fastapi.responses import JSONResponse",
                "if TYPE_CHECKING:\n    from fastapi.responses import JSONResponse",
            ),
        ),
        "whoami uses JSONResponse",
    ),
    "an import forgotten": (
        lambda t: _change(_web(t, "routes_probe"), ("import os\n", "")),
        "whoami uses os",
    ),
}


def _twice(path: Path, first: str) -> None:
    """The definition that starts at ``first`` and runs to the end of the file, once more."""
    text = path.read_text(encoding="utf-8")
    path.write_text(text + "\n" + text[text.index(first) :], encoding="utf-8")


def _swap(path: Path, one: str, two: str) -> None:
    text = path.read_text(encoding="utf-8")
    assert text.count(one) == text.count(two) == 1
    text = text.replace(one, "<1>").replace(two, one).replace("<1>", two)
    path.write_text(text, encoding="utf-8")


@pytest.mark.parametrize("name", sorted(_BREAKS))
def test_a_move_that_changed_something_is_refuted_by_name(name: str, tmp_path: Path) -> None:
    head = _move(_tree(tmp_path / "head"))
    if name == "the right name from another module":  # a second definition of the name to confuse
        launch = _web(head, "launch")
        launch.write_text(launch.read_text("utf-8") + '\n_ASSET_VERSION = "0"\n', encoding="utf-8")
    do, says = _BREAKS[name]
    do(head)
    wrong = _definitions(head)
    assert any(says in line for line in wrong), wrong


def _described(tree: Path, tmp_path: Path) -> dict[str, Any]:
    out = tmp_path / f"{tree.name}.json"
    job = proof._run(sys.executable, tree, "--describe", out)
    said, _ = job.communicate(timeout=120)
    assert job.returncode == 0, said
    described: dict[str, Any] = json.loads(out.read_text("utf-8"))
    assert Path(described["module"]).is_relative_to(tree)
    return described


def test_the_built_apps_are_compared_down_to_what_each_closure_holds(tmp_path: Path) -> None:
    """Three trees built for real: a clean move is equal; two helpers of one type swapped — which
    mypy and the syntax trees of the routes let pass — and the two overlapping routes in the other
    order are named."""
    base = _described(_tree(tmp_path / "base"), tmp_path)
    assert len(base["table"]) == 162 and len(base["order"]) == 2
    moved = _described(_move(_tree(tmp_path / "moved")), tmp_path)
    assert proof.compare_apps(base, moved) == []
    # what a row says of a route, and that the helpers' own closures are followed too
    rows = {row[0]: row for row in map(json.loads, base["table"])}
    assert rows["/path"][1:4] == [["GET"], "path_view", "HTMLResponse"]
    assert [p[1] for p in rows["/analysis/{name}"][6] if p[0] == "path_params"] == ["name"]
    assert base["wiring"]["helper _export_response"].keys() >= {"_EXPORT_MEDIA", "session"}
    assert len(base["wiring"]["GET /healthz"]["its own code"]) == 12

    swapped = _tree(tmp_path / "swapped")
    at = '    @app.get("/path", response_class'
    layer = [_web(swapped, "app"), *(_web(swapped, "app").parent.glob("routes_*.py"))]
    holder = next(p for p in layer if at in p.read_text("utf-8"))
    _change(holder, (at, f"    _solvable_versions = _pair_versions\n\n{at}"))
    wrong = proof.compare_apps(base, _described(swapped, tmp_path))
    assert any("_solvable_versions holds function _pair_versions" in line for line in wrong), wrong


def test_a_helper_is_known_by_what_it_does_and_not_by_its_name() -> None:
    """The imposter that the first draft let pass had the right name, and closed over a name that
    was right too."""
    source = "def make(media):\n    def bad(fmt):\n        return fmt {} media\n    return bad\n"
    said = []
    for how, file in (("in", "a.py"), ("in", "b.py"), ("not in", "a.py")):
        space: dict[str, Any] = {}
        exec(compile("\n" * len(said) + source.format(how), file, "exec"), space)
        said.append(proof._described(space["make"]({"xlsx": 1}), object()))
    assert said[0] == said[1] != said[2]  # another file, another line: the same; another word: not

    # a name defined in the file, or imported into it: Python calls its method in two ways
    calls = "def f(x):\n    if x:\n        log.debug(x)\n    return x\n"
    spaces: list[dict[str, Any]] = [{}, {}, {}]
    exec("import logging\nlog = logging.getLogger('a')\n" + calls, spaces[0])
    exec("from logging import root as log\n" + calls, spaces[1])
    exec("from logging import root as log\n" + calls.replace("debug", "info"), spaces[2])
    codes = [space["f"].__code__ for space in spaces]
    assert codes[0].co_code != codes[1].co_code  # the control: the bytes do differ
    one, other, another = (proof._fingerprint(code) for code in codes)
    assert one == other != another


#: Two functions that differ in what they do: each pair once had, or could have, one fingerprint.
_PAIRS = {
    "a line out of an if": ("if x:\n  a()\n  b()\n c()", "if x:\n  a()\n b()\n c()"),
    "a line out of a try": (
        "try:\n  a()\n  b()\n except E:\n  c()\n d()",
        "try:\n  a()\n except E:\n  c()\n b()\n d()",
    ),
    "a line out of a try that comes back by itself": (  # no jump says so: only the table does
        "try:\n  a()\n  b()\n except E:\n  return 1\n return 2",
        "try:\n  a()\n except E:\n  return 1\n b()\n return 2",
    ),
    "a keyword": ("return g(a=1)", "return g(b=1)"),
    "a comparison": ("return x < y", "return x > y"),
    "a constant": ("return 480", "return 481"),
}


@pytest.mark.parametrize("what", sorted(_PAIRS))
def test_two_functions_that_do_different_things_have_two_fingerprints(what: str) -> None:
    codes = []
    for body in _PAIRS[what]:
        space: dict[str, Any] = {}
        exec(f"def f(x, y=1):\n {body}\n", space)
        codes.append(space["f"].__code__)
    assert proof._fingerprint(codes[0]) != proof._fingerprint(codes[1])


def test_a_helpers_names_and_defaults_are_part_of_it() -> None:
    def one(a, b=1, *, c=2):
        return a  # type: ignore[no-untyped-def]

    def two(a, b=2, *, c=2):
        return a  # type: ignore[no-untyped-def]

    def three(a, b=1, *, c=3):
        return a  # type: ignore[no-untyped-def]

    def four(a, d=1, *, c=2):
        return a  # type: ignore[no-untyped-def]

    said = {str(proof._described(f, None)).split(" ", 2)[2] for f in (one, two, three, four)}
    assert len(said) == 4


def test_the_base_of_a_class_is_followed_to_where_it_comes_from(tmp_path: Path) -> None:
    trees = []
    for side, home in (("base", "one"), ("head", "two")):
        web = tmp_path / side / "src/schedule_forensics/web"
        web.mkdir(parents=True)
        text = (
            f"from {home} import Base\nclass X(Base):\n    pass\ndef create_app():\n    return 1\n"
        )
        (web / "app.py").write_text(text, encoding="utf-8")
        trees.append(proof.Tree(tmp_path / side))
    wrong, _ = proof.compare_definitions(*trees)
    assert any(line.startswith("X uses Base: it came from one.Base") for line in wrong), wrong


def test_the_verdict_counts_a_file_that_no_page_shows(tmp_path: Path) -> None:
    head = _move(_tree(tmp_path / "head"))
    _change(_own(head, "ai") / "citations.py", ('        "fraud",\n', ""))
    wrong = proof.prove(ROOT, head, [sys.executable], pages=False)
    assert wrong == [
        "changed file outside the route layer: src/schedule_forensics/ai/citations.py (code)"
    ]


def _own(tree: Path, folder: str) -> Path:
    """A linked folder of the package, copied so that it can be changed."""
    path = tree / "src" / "schedule_forensics" / folder
    real = path.resolve()
    path.unlink()
    shutil.copytree(real, path, ignore=shutil.ignore_patterns("__pycache__"))
    return path


def test_a_change_outside_the_route_layer_is_seen_whether_a_page_shows_it_or_not(
    tmp_path: Path,
) -> None:
    """The first draft read the route files and the pages, and nothing else: a word gone from the
    list that stops the AI from accusing (ADR-0132) was HELD."""
    head = _move(_tree(tmp_path / "head"))
    words = _own(head, "ai") / "citations.py"
    name = "src/schedule_forensics/ai/citations.py"

    def says(*edited: str) -> tuple[list[str], list[str]]:
        wrong, told = proof.compare_files(_BASE, proof.Tree(head), edited)
        return list(wrong), list(told)

    assert says() == ([], [])
    whole = words.read_text("utf-8")
    words.write_text(whole + "\n# only a comment\n", encoding="utf-8")
    assert says() == ([], [])
    # an import is for a file that takes a moved definition; this one takes none
    words.write_text(whole + "\nfrom fastapi import FastAPI\n", encoding="utf-8")
    assert says()[0] == [f"changed file outside the route layer: {name} (code)"]
    words.write_text(whole.replace('"""', '"""Told anew. ', 1), encoding="utf-8")
    assert says()[0] == [f"changed file outside the route layer: {name} (docstrings only)"]
    assert says(name) == ([], [f"{name} (docstrings only)"])
    _change(words, ('        "fraud",\n', ""))
    assert says()[0] == [f"changed file outside the route layer: {name} (code)"]
    assert says(name) == ([], [f"{name} (code)"])
    words.write_text(whole, encoding="utf-8")
    assert says(name)[0] == [f"--edited {name}, but it is unchanged"]
    (words.parent / "extra.py").write_text("", encoding="utf-8")
    assert says()[0] == ["new file: src/schedule_forensics/ai/extra.py"]
    (words.parent / "extra.py").unlink()
    words.unlink()
    assert says()[0] == [f"lost file: {name}"]


def test_a_module_that_takes_a_moved_definition_is_otherwise_the_same(tmp_path: Path) -> None:
    """As ``ssi.py`` takes the four SRA inputs: the definition and the imports it needs may come,
    and what was there stays."""
    head = _move(_tree(tmp_path / "head"))
    app, ssi = _web(head, "app"), _web(head, "ssi")
    line = next(x for x in app.read_text("utf-8").split("\n") if x.startswith("CLOSE_GRACE = "))
    take = "from schedule_forensics.web.ssi import CLOSE_GRACE\n"
    _change(app, (f"\n{line}\n", "\n"), (_FIRST, _FIRST + take))
    whole = ssi.read_text("utf-8") + f"\n\n{line}\n"
    whole = whole.replace(_FIRST, f"{_FIRST}from fastapi.staticfiles import StaticFiles\n", 1)
    ssi.write_text(whole, encoding="utf-8")
    trees = _BASE, proof.Tree(head)
    wrong, moved = proof.compare_definitions(*trees)
    assert moved["CLOSE_GRACE"] == "schedule_forensics.web.ssi"
    assert [w for w in wrong if "CLOSE_GRACE" not in w] == [], wrong
    assert proof.compare_files(*trees) == ([], [])
    for old, new in (
        ("import contextlib\n", "import os as contextlib\n"),
        (_FIRST, f"{_FIRST}Y = 2\n"),
        (_FIRST, f"{_FIRST}from math import fsum as sum\n"),  # what a reviewer got past it
        (_FIRST, f"{_FIRST}from fastapi import FastAPI as Another\n"),
        (_FIRST, f"{_FIRST}import this\n"),
        (_FIRST, f"{_FIRST}from math import *\n"),
    ):
        ssi.write_text(whole.replace(old, new, 1), encoding="utf-8")
        assert proof.compare_files(_BASE, proof.Tree(head))[0], new


def test_the_route_table_is_compared_as_a_set_and_the_overlaps_in_their_order() -> None:
    row = '["/a", ["GET"]]'
    base = {
        "table": [row, '["/b", ["GET"]]'],
        "order": [("/x/pptx", "/x/{fmt}")],
        "openapi": {"paths": {"/a": 1, "/b": 2}},
        "wiring": {},
    }
    assert proof.compare_apps(base, {**base, "table": base["table"][::-1]}) == []
    assert proof.compare_apps(base, {**base, "openapi": {"paths": {"/b": 2, "/a": 1}}}) == []
    for change in (
        {"table": [row]},
        {"table": [row, row, '["/b", ["GET"]]']},
        {"order": [("/x/{fmt}", "/x/pptx")]},
        {"openapi": {"paths": {"/a": 1, "/b": 3}}},
        {"wiring": {"GET /a": {"session": "function other 0"}}},
        {"wiring": {"GET /a": {"limit": "int 3"}}},
    ):
        assert proof.compare_apps(base, {**base, **change}), change
    assert proof.can_both_match("/export/pptx/onepager", "/export/{fmt}/onepager")
    assert not proof.can_both_match("/export/{fmt}/onepager", "/export/{fmt}/onepager/{name}")


def test_a_page_is_compared_with_its_headers_and_the_openapi_list_by_its_content() -> None:
    page, listed = "[loaded] GET /trend", "[loaded] GET /openapi.json"
    base = {page: b"200\n{}\n<p>1</p>", listed: b'200\n{}\n{"a": 1, "b": 2}'}
    assert proof.compare_pages(base, {**base, listed: b'200\n{}\n{"b": 2, "a": 1}'}) == []
    for change in (
        {page: b"200\n{}\n<p>2</p>"},
        {page: b'200\n{"location": "/"}\n<p>1</p>'},
        {page: b"500\n{}\n<p>1</p>"},
        {page: b"200\n{}\n<p>1</p> "},
        {listed: b'200\n{}\n{"a": 1, "b": 3}'},
        {listed: b'404\n{}\n{"a": 1, "b": 2}'},
        {"[loaded] GET /new": b"200\n{}\n"},
    ):
        assert proof.compare_pages(base, {**base, **change}), change
    assert proof.compare_pages(base, {page: base[page]}) == [f"page lost: {listed}"]


def test_a_tree_is_never_compared_with_itself() -> None:
    with pytest.raises(SystemExit, match="can only agree"):
        proof.prove(ROOT, ROOT, [sys.executable])


def test_the_same_python_twice_is_not_two_witnesses(tmp_path: Path) -> None:
    with pytest.raises(SystemExit, match="of an earlier --python"):
        proof.prove(ROOT, _tree(tmp_path / "head"), [sys.executable] * 2, pages=False)


@pytest.mark.skipif(os.name == "nt", reason="the trees are linked together; CI runs this on Linux")
def test_the_command_line_says_refuted_and_fails(tmp_path: Path) -> None:
    head = _move(_tree(tmp_path / "head"))

    def run() -> tuple[int, str]:
        got = subprocess.run(
            [sys.executable, str(ROOT / "tools/route_move_proof.py"), "--no-pages",
             "--base", str(ROOT), "--head", str(head)],
            capture_output=True, text=True, timeout=120, check=False,
        )  # fmt: skip
        return got.returncode, (got.stdout + got.stderr).rstrip()

    code, said = run()
    assert code == 0 and said.endswith("WITHOUT the pages: this is not the proof"), said
    _BREAKS["a word in a moved route"][0](head)
    code, said = run()
    assert code == 1 and said.endswith("REFUTED"), said
