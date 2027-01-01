"""Every route POLARIS serves belongs to one family, and lives in that family's file (ADR-0599).

``route_families.tsv`` is the cut: 190 routes, ten families (nine product modules, and the six
routes that belong to the server itself). The live app must serve exactly those, and a family is
either wholly in ``web/routes_<family>.py`` or still wholly in ``web/app.py`` — a route left behind,
or one that wandered into another file, is named here.
"""

from __future__ import annotations

import ast
from collections import Counter
from collections.abc import Callable
from contextlib import AbstractContextManager
from pathlib import Path

import pytest
from fastapi import FastAPI

import route_layer
from schedule_forensics.web.app import SessionState, create_app

TABLE = Path(__file__).with_name("route_families.tsv")
#: Stays in ``app.py`` for good: what ``serve()``, the watchdog and the launcher talk to.
SERVER = "server"


def _rows() -> list[tuple[str, str, str, str]]:
    rows = [ln.split("\t") for ln in TABLE.read_text("utf-8").splitlines() if ln[:1] != "#"]
    return [(family, method, path, name) for family, method, path, name in rows]


@pytest.fixture(scope="module")
def app(put_logging_back: Callable[[], AbstractContextManager[None]]) -> FastAPI:
    with put_logging_back():
        return create_app(SessionState())


def _served(app: FastAPI) -> dict[tuple[str, str, str], str]:
    """(method, path, function) → the module the function was written in."""
    return {
        (method, route.path, route.endpoint.__name__): route.endpoint.__module__
        for route in app.routes
        if hasattr(route, "endpoint") and hasattr(route, "dependant")
        for method in route.methods - {"HEAD"}
    }


def test_the_app_serves_exactly_the_routes_of_the_table(app: FastAPI) -> None:
    listed = Counter(row[1:] for row in _rows())
    assert max(listed.values()) == 1, [r for r, n in listed.items() if n > 1]
    served = set(_served(app))
    assert len(listed) == 190  # 160 before Marco took the One-Pager's place (ADR-0612)
    assert served == set(listed), (
        f"not in the table: {sorted(served - set(listed))}; "
        f"not served: {sorted(set(listed) - served)}. A new route gets a row, and a family."
    )


def test_a_family_lives_in_its_own_file_or_not_yet(app: FastAPI) -> None:
    where = _served(app)
    here = {path.stem for path in route_layer.files()}
    wrong = []
    for family, *route in _rows():
        own = f"routes_{family}"
        expected = own if family != SERVER and own in here else "app"
        if (module := where[tuple(route)].rsplit(".", 1)[1]) != expected:
            wrong.append(
                f"{route[0]} {route[1]} is in {module}.py, its family's file is {expected}.py"
            )
    assert not wrong, "\n".join(wrong)


def test_the_slide_routes_are_asked_before_their_any_format_twins(app: FastAPI) -> None:
    """``/export/{fmt}/onepager`` would answer ``/export/pptx/onepager`` (and, since ADR-0612,
    ``/export/pdf/onepager``) with a refusal, were it asked first: the only pairs of the 190 whose
    order means anything."""
    paths = [getattr(r, "path", "") for r in app.routes]
    for page in ("onepager", "onepager-compare"):
        for kind in ("pptx", "pdf"):
            assert paths.index(f"/export/{kind}/{page}") < paths.index(f"/export/{{fmt}}/{page}")


def test_a_routes_file_holds_one_family_and_reaches_no_other() -> None:
    """One ``register_<family>(app, kit)``, and no import of ``web.app`` or of another family: a
    module that can be read, and one day served, without its neighbours."""
    for path in route_layer.files():
        if not path.stem.startswith("routes_"):
            continue
        tree = ast.parse(path.read_text(encoding="utf-8"))
        family = path.stem.removeprefix("routes_")
        assert family in {row[0] for row in _rows()}, path.name
        registers = [
            n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name.startswith("register")
        ]
        assert [n.name for n in registers] == [f"register_{family}"], path.name
        assert [a.arg for a in registers[0].args.args] == ["app", "kit"], path.name
        for node in ast.walk(tree):
            names = [node.module or ""] if isinstance(node, ast.ImportFrom) else []
            names += [a.name for a in node.names] if isinstance(node, ast.Import) else []
            if isinstance(node, ast.ImportFrom) and node.module == "schedule_forensics.web":
                names += [f"schedule_forensics.web.{a.name}" for a in node.names]
            reached = [n for n in names if n.startswith("schedule_forensics.web.")]
            bad = [n for n in reached if n.endswith(".app") or ".routes_" in n]
            assert not bad, f"{path.name}:{node.lineno} imports {bad}"


def test_a_moved_name_leaves_web_app() -> None:
    """What a family owns is not also an attribute of ``web.app``: a test that still patches it
    there fails at once, by name, instead of patching a copy nobody reads."""
    from schedule_forensics.web import app as module

    for path in route_layer.files():
        if path.stem.startswith("routes_"):
            tree = ast.parse(path.read_text(encoding="utf-8"))
            defined = {
                name
                for n in tree.body
                for name in (
                    [n.name]
                    if isinstance(n, ast.FunctionDef | ast.AsyncFunctionDef | ast.ClassDef)
                    else [t.id for t in n.targets if isinstance(t, ast.Name)]
                    if isinstance(n, ast.Assign)
                    else [n.target.id]
                    if isinstance(n, ast.AnnAssign) and isinstance(n.target, ast.Name)
                    else []
                )
            }
            left = sorted(
                n for n in defined if hasattr(module, n) and not n.startswith("register_")
            )
            assert not left, f"web.app still binds {left}, which {path.name} owns"
