"""A test's patch on a module of the route layer reaches code that reads it (ADR-0599).

``monkeypatch.setattr(app_mod, "X", fake)`` works only where ``web.app``'s OWN code reads ``X``.
Move the reader to ``routes_ai.py`` and the patch still succeeds, as long as ``app.py`` keeps
importing the name: the fake is never called, and a test that asserts "zero calls", or only that
nothing broke, stays green while it tests nothing. Two of those would be serious: the one on
``POST /session/wipe`` (LAW 1), and the gateway tests', which would go on to build the REAL
gateway client.

ADR-0297 named the trap, ADR-0390 found that it is per CALL SITE. This check needs no one to
remember it: every such patch in the suite is found, and its name must be read by the code of the
very module it is put on. On ``web.app`` there is a second rule, for a name that both the code left
there and a moved route read: it is refused unless :data:`READ_IN_BOTH` says why it is right.
"""

from __future__ import annotations

import ast
from collections.abc import Iterator
from pathlib import Path

import pytest

import route_layer

TESTS = Path(__file__).resolve().parents[1]
APP = "schedule_forensics.web.app"
#: Counted on ``main`` @ ``d20db743``: 54 calls on ``web.app``, one of them through a loop variable
#: (the approved gateway's, LAW 1: with its route moved it would have gone on, green, to the real
#: client; it is spelled out now, and :func:`patches` reads a loop too). A patch re-aimed at a
#: routes file still counts, so the number falls only when a test goes, or when this census goes
#: blind.
AT_LEAST = 54

#: ``(test file, name)`` → why a patch on ``web.app`` is right although a moved route reads it too.
READ_IN_BOTH: dict[tuple[str, str], str] = {
    ("web/test_manifest_projection_memo.py", "compute_activity_makeup"): (
        "as non_summary, below: /api/dashboard is still in web.app"
    ),
    ("web/test_manifest_projection_memo.py", "non_summary"): (
        "/api/dashboard's projection, the one it counts, is still in web.app; the test's own "
        "control goes red when that moves"
    ),
    ("web/test_sra_excel_templates.py", "_MAX_UPLOAD_BYTES"): (
        "the two SRA template uploads it sends are still in web.app; the test expects the refusal, "
        "so it goes red when they move"
    ),
    ("web/test_offload.py", "run_maybe_offloaded"): (
        "/api/sra, whose offload decisions it records, is still in web.app; it demands at least "
        "one, so it goes red when that moves"
    ),
    ("perf/test_perf_regression.py", "compute_sra"): (
        "/api/sra, whose runs it counts, is still in web.app; the first count it expects is 1, so "
        "it goes red when that moves"
    ),
}


def _layer() -> dict[str, str]:
    """Module name → source, for every file that holds routes."""
    return {
        f"schedule_forensics.web.{path.stem}": path.read_text(encoding="utf-8")
        for path in route_layer.files()
    }


def _aliases(tree: ast.Module, modules: set[str]) -> dict[str, str]:
    """The names a test file gives to a module of the route layer, wherever it imports it."""
    found: dict[str, str] = {}
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for a in node.names:
                if a.name in modules and a.asname:
                    found[a.asname] = a.name
        elif isinstance(node, ast.ImportFrom) and node.module:
            for a in node.names:
                if f"{node.module}.{a.name}" in modules:
                    found[a.asname or a.name] = f"{node.module}.{a.name}"
    return found


def patches(source: str, modules: set[str]) -> Iterator[tuple[int, str, str]]:
    """``(line, module, name)`` of every ``setattr`` on a module of the layer, however the module
    is spelled: an alias, or a dotted string."""
    tree = ast.parse(source)
    known = _aliases(tree, modules)
    looped: dict[str, list[str]] = {}  # `for module in (settings, app): setattr(module, …)`
    for node in ast.walk(tree):
        if isinstance(node, ast.For | ast.comprehension) and isinstance(node.target, ast.Name):
            held = [known[n.id] for n in ast.walk(node.iter) if getattr(n, "id", None) in known]
            looped.setdefault(node.target.id, []).extend(held)
    for node in ast.walk(tree):
        if not (isinstance(node, ast.Call) and node.args):
            continue
        called = node.func.attr if isinstance(node.func, ast.Attribute) else ""
        called = node.func.id if isinstance(node.func, ast.Name) else called
        if called not in ("setattr", "patch", "object"):
            continue
        target = node.args[0]
        if isinstance(target, ast.Constant) and isinstance(target.value, str):
            module, _, name = target.value.rpartition(".")
            if module in modules:
                yield node.lineno, module, name
        elif isinstance(target, ast.Name) and len(node.args) > 1:
            name_node = node.args[1]
            if isinstance(name_node, ast.Constant) and isinstance(name_node.value, str):
                aimed = [known[target.id]] if target.id in known else looped.get(target.id, [])
                for module in aimed:
                    yield node.lineno, module, name_node.value


def read_by(source: str) -> set[str]:
    """Every name a module's own code reads — an import, or a re-export, reads nothing."""
    return {
        n.id
        for n in ast.walk(ast.parse(source))
        if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load)
    }


def judge(where: str, source: str, reads: dict[str, set[str]]) -> tuple[int, list[str]]:
    """How many patches a test file holds, and which of them reach nothing or half of it.
    ``reads``: what each module of the layer reads (:func:`read_by`)."""
    count, wrong = 0, []
    for line, module, name in patches(source, set(reads)):
        count += 1
        if name not in reads[module]:
            others = sorted(m.rsplit(".", 1)[1] for m, names in reads.items() if name in names)
            read = f"read only by {others or 'none'}"
            wrong.append(f"{where}:{line} patches {module}.{name}, {read}")
        elif module == APP and (where, name) not in READ_IN_BOTH:
            moved = sorted(m.rsplit(".", 1)[1] for m in reads if m != APP and name in reads[m])
            if moved:
                wrong.append(f"{where}:{line} patches {APP}.{name}, which {moved} read too")
    return count, wrong


def test_every_patch_on_the_route_layer_reaches_its_reader() -> None:
    reads = {module: read_by(text) for module, text in _layer().items()}
    total, wrong = 0, []
    for path in sorted(TESTS.rglob("*.py")):
        source = path.read_text(encoding="utf-8")
        if "setattr" in source or "patch" in source:
            count, bad = judge(path.relative_to(TESTS).as_posix(), source, reads)
            total, wrong = total + count, wrong + bad
    assert total >= AT_LEAST, f"the census found only {total} patches: it has gone blind"
    assert not wrong, (
        "these patches reach no code, or not all of it. Aim each at the module that READS the "
        "name — per call site, not per name (ADR-0390):\n" + "\n".join(wrong)
    )


_LAYER = {
    APP: "from x import moved, kept\nfrom y import both as both\ndef f():\n    kept(); both()\n",
    "schedule_forensics.web.routes_ai": "from x import moved, both\ndef g():\n  moved(); both()\n",
}


@pytest.mark.parametrize(
    "line,says",
    [
        ('m.setattr(app, "kept", 1)', None),
        ('m.setattr(ai, "moved", 1)', None),
        ('m.setattr(app, "moved", 1)', "read only by ['routes_ai']"),
        ('m.setattr("schedule_forensics.web.app.moved", 1)', "read only by ['routes_ai']"),
        ('m.setattr(app, "gone", 1)', "read only by none"),
        ('m.setattr(app, "both", 1)', "which ['routes_ai'] read too"),
        ('[m.setattr(x, "moved", 1) for x in (m, app)]', "read only by ['routes_ai']"),
        ('for x in (m, app): m.setattr(x, "moved", 1)', "read only by ['routes_ai']"),
    ],
)
def test_the_census_has_teeth(line: str, says: str | None) -> None:
    """Each way a patch can miss is named, and a patch that reaches its reader is not."""
    source = f"from schedule_forensics.web import app, routes_ai as ai\ndef t(m):\n    {line}\n"
    count, wrong = judge("t.py", source, {m: read_by(text) for m, text in _LAYER.items()})
    assert count == 1
    assert (wrong == []) if says is None else (len(wrong) == 1 and says in wrong[0]), wrong
