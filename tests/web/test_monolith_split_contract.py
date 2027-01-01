"""The structural contract the monolith split rests on (ADR-0297 p1, ADR-0349 p2, ADR-0350 p3).

The split is only safe while these stay true, and every one of them is the kind of
invariant that rots silently rather than failing loudly:

1. **`app.py` hands nothing on.** While the split went on it re-exported every name that had left
   it (ADR-0297's ``X as X``), so that old import paths kept working; at the end that was 353 of
   its 392 imports, read by nobody but old tests. They are gone (ADR-0609): a name has ONE home, a
   test that patches it patches the module that reads it, and an import here is one it uses.
2. **The dependency runs one way.** ``chrome`` → ``state`` → engine/ai/model. An import of
   ``web.app`` from ``chrome.py`` would make the cut circular; Python would often *tolerate*
   it, so no test would notice until an unrelated import-order change detonated.
3. **The layout lives where the source-text guards look for it.** Several guards read a
   module's *text* and search for ``_LAYOUT``'s script order (test_axis_titles,
   test_dd_line_ledger, test_bar_drill). Phase 2 taught the lesson the hard way: moving
   ``_LAYOUT`` out of ``app.py`` did not make those guards fail — it made them search a file
   that no longer contained their subject, which is a guard that has quietly stopped guarding.
   Phase 3 moves ~11k more lines, so the trap is pinned here rather than re-learned.
4. **A "nowhere in the view layer" guard reads EVERY view module.** ADR-0350's own near-miss:
   `_stat_cards` moved to ``components.py`` while the em-dash sentinel guard still read only
   ``app.py`` + ``chrome.py``. It would have gone on passing over a shrunken subject. Each
   split silently narrows those guards, so the module list they must enumerate is pinned here.
"""

from __future__ import annotations

import ast
import importlib
import re
import subprocess
import sys
from pathlib import Path

import pytest

import route_layer
import schedule_forensics.web.app as app_mod

WEB = Path(app_mod.__file__).parent

#: The view layer, lowest layer FIRST. A module may import only from those before it — that is
#: the whole acyclicity argument, and it scales to the per-page modules phase 3 still has to cut.
#: `driving.py` sits ABOVE `components.py`: a page module consumes the shared kernel, never the
#: reverse. That ordering is what forced `_task_name_across` / `_EVO_TIER_LABEL` DOWN into
#: `components` in ADR-0351 — `driving` needs both, and reaching up into `app` would be a cycle.
LAYER_ORDER = (
    # ADR-0539's std-lib leaves: below EVERYTHING — they import no web module at all, which is
    # what lets LODESTAR load them with no engine behind them.
    "htmlkit.py",
    "security.py",
    # ADR-0539: the One-Pager web layer LODESTAR carries — the shared protocol/explainer leaf, the
    # two page modules, the framework-neutral actions both servers call, and LODESTAR's frame.
    # They sit below `state`: none of them may reach the engine-laden session or the chrome.
    "onepager_common.py",
    "onepager.py",
    "onepager_compare.py",
    "onepager_actions.py",
    # LODESTAR 2.5: a schedule's document — the derivation imports no web module (the One-Pager's
    # reports only), and sits below the undo log, the one door and the studio, which hold one.
    "lodestar_schedule.py",
    # ADR-0543 (LODESTAR 2.0): the studio's own leaves — the inline icon sprite (which imports no
    # web module) and the undo log (which imports ONE: ``lodestar_schedule``, listed just above it;
    # STAGEF-030 — this said "which import no web module" of both) — then the one door every
    # change goes through (it calls the shared actions), the frame (it draws the sprite's icons),
    # the studio (it renders inside the frame) and the launch page (it borrows the studio's
    # list→slide animation). All of them sit below `state`, with the rest of what LODESTAR.pyz
    # carries.
    "lodestar_marco.py",
    "lodestar_icons.py",
    "lodestar_history.py",
    "lodestar_actions.py",
    "lodestar_shell.py",
    "lodestar_studio.py",
    "lodestar_launch.py",
    # ADR-0611: what a request is answered with — it calls the studio, the one door and the frame,
    # and both servers call it, so it sits over them and under `state`.
    "lodestar_desk.py",
    "state.py",
    "chrome.py",
    "components.py",
    "driving.py",
    "evolution.py",
    "integrity.py",
    "launch.py",
    "margin.py",
    "trend.py",
    "ssi.py",
    "mission.py",
    "sra.py",
    "forecast.py",
    "portfolio.py",
    "analysis.py",
    "evm.py",
    "performance.py",
    "resources.py",
    "scurve.py",
    "path.py",
    "compare.py",
    "risks.py",
    "standards.py",
    "wbs.py",
    "brief.py",
    "card.py",
    "scorecards.py",
    "briefing.py",
    "cei.py",
    "curves.py",
    "ribbon.py",
    "workbench.py",
    "volatility.py",
    "settings.py",
    # ADR-0599: the routes, one module per family, over the kit they share. They register on the
    # app that `create_app()` hands them, so `app.py` stays the top.
    "routekit.py",
    # ADR-0612: what Marco is told about POLARIS², for the one family that serves him.
    "marco.py",
    "routes_trends.py",
    "routes_onepager.py",
    "routes_quality.py",
    "routes_changes.py",
    "routes_schedule.py",
    "routes_margin.py",
    "routes_sra.py",
    "routes_ai.py",
    "routes_session.py",
    "app.py",
)

#: Web modules that are no layer of the pages: a leaf each, named here so that a NEW module cannot
#: stay outside :data:`LAYER_ORDER` unseen (ADR-0599).
OUTSIDE_THE_ORDER = ("__init__.py", "help.py", "i18n.py", "offload.py", "system.py")

#: Guards whose claim is "nowhere in the view layer" (as opposed to "in this module's markup").
#: They read raw source BY PATH, so a list of files typed into them shrinks their reach at the next
#: split without going red. They ask ``tests/route_layer.py`` instead (ADR-0599).
WHOLE_VIEW_LAYER_GUARDS = ("test_bar_drill.py", "test_presentation_fixes.py")


def test_app_py_imports_only_what_it_reads_itself() -> None:
    """An unread import is a second address for a name, and a patch put there reaches nobody. A
    plain one is refused by ``ruff``; the spelling that tells ``ruff`` to keep it (``import X as
    X``, a re-export) is refused here."""
    tree = ast.parse((WEB / "app.py").read_text(encoding="utf-8"))
    read = {n.id for n in ast.walk(tree) if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load)}
    local = {
        id(inner)
        for n in ast.walk(tree)
        if isinstance(n, ast.FunctionDef | ast.AsyncFunctionDef)
        for inner in ast.walk(n)
    }
    names = [
        a.asname or a.name.split(".")[0]
        for n in ast.walk(tree)  # under an `if` or a `try` as well
        if isinstance(n, ast.Import | ast.ImportFrom) and id(n) not in local
        if getattr(n, "module", "") != "__future__"
        for a in n.names
    ]
    assert len(names) >= 30, names  # the walk sees the imports
    assert not [n for n in names if n not in read]


@pytest.mark.parametrize("module_name", LAYER_ORDER)
def test_the_view_layer_only_ever_imports_downward(module_name: str) -> None:
    """A view module may import only from LOWER layers — `app → components → chrome → state`.

    This subsumes "chrome never imports app" and adds the direction ADR-0350 introduced:
    `components` imports `_e` from `chrome`, so a `chrome` → `components` import would close a
    cycle. Python often *tolerates* a cycle at runtime, so nothing else would notice until an
    unrelated import-order change detonated it.
    """
    allowed = set(LAYER_ORDER[: LAYER_ORDER.index(module_name)])
    forbidden = {m[:-3] for m in LAYER_ORDER if m not in allowed and m != module_name}
    tree = ast.parse((WEB / module_name).read_text(encoding="utf-8"))
    offenders: list[str] = []

    def _flag(dotted: str, lineno: int) -> None:
        """Flag `...web.<forbidden>`, however it is spelled."""
        parts = dotted.split(".")
        if len(parts) >= 2 and parts[-2] == "web" and parts[-1] in forbidden:
            offenders.append(f"line {lineno}: {dotted}")

    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for a in node.names:
                _flag(a.name, node.lineno)
        elif isinstance(node, ast.ImportFrom) and node.module:
            _flag(node.module, node.lineno)
            # `from schedule_forensics.web import app` — the module is the PACKAGE here.
            if node.module.split(".")[-1] == "web":
                for a in node.names:
                    _flag(f"{node.module}.{a.name}", node.lineno)
    assert not offenders, (
        f"{module_name} imports UPWARD in the view layer, which makes the split circular. The "
        f"order is {' → '.join(reversed(LAYER_ORDER))} (each may use only what precedes it): "
        f"{offenders}"
    )


@pytest.mark.parametrize("guard_file", WHOLE_VIEW_LAYER_GUARDS)
def test_whole_view_layer_guards_actually_read_the_whole_view_layer(guard_file: str) -> None:
    """A guard claiming "nowhere in the view layer" must read EVERY view module.

    ADR-0350's near-miss: `_stat_cards` moved into `components.py` while the em-dash sentinel guard
    still read `app.py` + `chrome.py` only. It kept passing — over a subject that had shrunk. The
    cure then was a list in each guard, held to `VIEW_MODULES` by this test; every split had to
    type its module three times. ADR-0599: the guards read the whole web layer, computed, and this
    test holds them to that reader.
    """
    src = (Path(__file__).parent / guard_file).read_text(encoding="utf-8")
    calls = {ast.unparse(n) for n in ast.walk(ast.parse(src)) if isinstance(n, ast.Call)}
    assert "route_layer.view_layer_text()" in calls, (
        f"{guard_file} asserts over the view layer but does not ask tests/route_layer.py for it"
    )


#: An HTML (or inline-SVG) element written in a module's source — what makes it "markup-carrying".
_MARKUP = re.compile(
    r"<(?:div|span|section|a|svg|symbol|path|form|button|main|header|footer|table|td|p|h[1-6])\b"
)


def test_the_view_layer_reader_sees_every_module_that_writes_markup() -> None:
    """The reader's own teeth: every module with HTML or inline SVG in its source, found by another
    walk over the package, is in what it reads — and it reads the modules, not an empty folder."""
    markup = [
        p.name for p in WEB.iterdir() if p.suffix == ".py" and _MARKUP.search(p.read_text("utf-8"))
    ]
    assert len(markup) >= 41, f"the markup census found only {len(markup)} — it has gone blind"
    read = {p.name for p in route_layer.view_layer()}
    assert not set(markup) - read
    # the split writes flat files (ADR-0599): a folder of routes would be out of every guard's reach
    assert not [p for p in WEB.iterdir() if p.is_dir() and (p / "__init__.py").exists()]


def test_every_web_module_has_its_place_in_the_order() -> None:
    """The downward-import test reads only what :data:`LAYER_ORDER` names, and forbids only that: a
    module left out is neither checked nor kept out of anyone's imports."""
    every = {p.name for p in WEB.glob("*.py")}
    assert every == set(LAYER_ORDER) | set(OUTSIDE_THE_ORDER), (
        f"no place in the order: {sorted(every - set(LAYER_ORDER) - set(OUTSIDE_THE_ORDER))}; "
        f"named but gone: {sorted((set(LAYER_ORDER) | set(OUTSIDE_THE_ORDER)) - every)}"
    )


def test_a_web_module_loads_without_the_whole_app_and_the_package_still_offers_its_names() -> None:
    """ADR-0600: ``schedule_forensics.web`` looks its six names up when they are asked for. While it
    imported them, importing any module of the package built ``web.app`` first, so a routes module
    was loaded by the app it sits below. In a process of its own: this one has loaded everything."""
    below = [
        Path(m).stem
        for m in (*LAYER_ORDER, *OUTSIDE_THE_ORDER)
        if m not in ("__init__.py", "app.py")
    ]
    assert len(below) >= 50, below
    code = f"""
import importlib, sys
import schedule_forensics.web as web
for name in {below!r}:
    importlib.import_module("schedule_forensics.web." + name)
    assert "schedule_forensics.web.app" not in sys.modules, name + " loaded the whole app"
from schedule_forensics.web import SessionState, create_app
from schedule_forensics.web import app, help, state
assert (create_app, SessionState) == (app.create_app, state.SessionState)
assert web.metric_doc is help.metric_doc and all(hasattr(web, n) for n in web.__all__)
assert not hasattr(web, "no_such_name")
print("held")
"""
    got = subprocess.run(
        [sys.executable, "-c", code], capture_output=True, text=True, timeout=120, check=False
    )
    assert got.stdout.strip() == "held", got.stderr[-2000:]


def test_every_lodestar_web_module_is_layered_below_the_session() -> None:
    """LODESTAR.pyz carries the `web/lodestar_*` modules with no engine behind them (ADR-0539), so
    each one is in `LAYER_ORDER` — where the downward-import test reads it — and below `state.py`
    (the engine-laden session), never above it."""
    lodestar = sorted(p.name for p in WEB.glob("lodestar_*.py"))
    assert len(lodestar) >= 6, lodestar
    unlayered = [m for m in lodestar if m not in LAYER_ORDER]
    assert not unlayered, f"LODESTAR web modules outside LAYER_ORDER: {unlayered}"
    above = [m for m in lodestar if LAYER_ORDER.index(m) > LAYER_ORDER.index("state.py")]
    assert not above, f"LODESTAR web modules layered above the session: {above}"


def _bound_at_module_level(tree: ast.Module) -> set[str]:
    """Every name a module makes itself: by ``def``, ``class`` or assignment, also under ``if``,
    ``try``, ``with`` or a loop. An import is not one: it hands on what another module made."""
    found: set[str] = set()
    todo: list[ast.AST] = list(tree.body)
    while todo:
        node = todo.pop()
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            found.add(node.name)
        elif isinstance(node, ast.Name) and isinstance(node.ctx, ast.Store):
            found.add(node.id)
        elif not isinstance(node, (ast.Lambda, ast.ListComp, ast.SetComp, ast.DictComp,
                                   ast.GeneratorExp)):  # fmt: skip
            todo.extend(ast.iter_child_nodes(node))
    return found


@pytest.mark.parametrize(
    "user,leaf,names",
    [
        ("app", "security", "_SECURITY_HEADERS _UNSAFE_METHODS _csrf_safe _host_allowed"),
        ("app", "chrome", "_ASSET_VERSION _cui_marking"),
        ("chrome", "htmlkit",
         "CUI_MARKING UNCLASSIFIED_MARKING _DRAWER_HTML _e _utility_takeaway"),
        ("components", "htmlkit", "_e _panel_head _shell_tools"),
    ],
)  # fmt: skip
def test_polaris_uses_the_very_objects_it_shares_with_marco(
    user: str, leaf: str, names: str
) -> None:
    """ADR-0539: Marco enforces the SAME security policy and draws the SAME page kit, by importing
    the same objects. A copy in ``app.py`` or ``chrome.py`` would answer alike today and drift
    tomorrow; ``is`` sees it, whatever it answers."""
    one = importlib.import_module(f"schedule_forensics.web.{user}")
    other = importlib.import_module(f"schedule_forensics.web.{leaf}")
    tree = ast.parse((WEB / f"{leaf}.py").read_text(encoding="utf-8"))
    shared = {name for name in _bound_at_module_level(tree) if hasattr(one, name)}
    assert shared == set(names.split()), f"{user}.py took up or dropped one of {leaf}.py's"
    assert not [n for n in sorted(shared) if getattr(one, n) is not getattr(other, n)]


#: The only functions there are twice: small helpers that Marco's modules spell out themselves.
TWICE = {
    "_switches": {"lodestar_actions.py", "lodestar_schedule.py"},
    "_d": {"lodestar_studio.py", "onepager_compare.py"},
    "_yes": {"lodestar_studio.py", "onepager_compare.py"},
}


def test_app_py_makes_no_name_that_another_web_module_is_the_home_of() -> None:
    """The old import list was refused a stale copy of any name it handed on, a constant like the
    version as much as a function. The list is gone (ADR-0609); what it was refused, still is."""
    made = {
        p.name: _bound_at_module_level(ast.parse(p.read_text(encoding="utf-8")))
        for p in sorted(WEB.glob("*.py"))
    }
    own = made.pop("app.py")
    assert {"create_app", "serve"} <= own and sum(map(len, made.values())) >= 1000
    kept = {n: sorted(f for f, names in made.items() if n in names) for n in sorted(own)}
    assert not {n: homes for n, homes in kept.items() if homes}
    # And what ``app.py`` HOLDS when it runs, however it came by it (an import of something else
    # under the name, a ``global``): for each name that has a home, the very object of a home.
    held = {n: [f for f, names in made.items() if n in names] for n in vars(app_mod)}
    held = {n: homes for n, homes in held.items() if homes}
    assert len(held) >= 15, held
    web = {f: importlib.import_module(f"schedule_forensics.web.{Path(f).stem}")
           for homes in held.values() for f in homes}  # fmt: skip
    assert not {n: homes for n, homes in held.items()
                if all(getattr(app_mod, n) is not getattr(web[f], n) for f in homes)}  # fmt: skip


def test_no_web_module_keeps_a_second_copy_of_another_ones_function() -> None:
    """What a move must not leave behind (ADR-0609): the same function in two files, under its own
    name or another. Both answer alike today, and the next fix reaches one of them. The old import
    list showed a copy in ``app.py`` only; this reads every module's code, whatever the function
    is called and whatever its docstring says."""
    bodies: dict[str, list[tuple[str, str]]] = {}
    for path in sorted(WEB.glob("*.py")):
        for node in ast.parse(path.read_text(encoding="utf-8")).body:
            if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                continue
            name, node.name = node.name, "_"
            if ast.get_docstring(node) is not None:
                del node.body[0]
            bodies.setdefault(ast.dump(node), []).append((path.name, name))
    assert sum(len(v) for v in bodies.values()) >= 800
    twice = [v for v in bodies.values() if len(v) > 1]
    assert {n for v in twice for _, n in v} == set(TWICE), twice
    assert all({f for f, _ in v} == TWICE[v[0][1]] for v in twice), twice


def test_the_layout_lives_where_the_source_text_guards_look_for_it() -> None:
    """`_LAYOUT` is defined EXACTLY ONCE in the web package, in the module the guards read.

    This is a signpost, not a style rule. Guards in test_axis_titles / test_dd_line_ledger /
    test_bar_drill read a module's raw text and assert the layout's script ORDER. Move the
    layout without moving them and they go on passing against a file that no longer contains
    it. When phase 3 moves this, fix those guards in the same commit — that is what this
    failure means.
    """
    holders = sorted(
        p.name for p in WEB.glob("*.py") if "_LAYOUT = Template(" in p.read_text(encoding="utf-8")
    )
    assert holders == ["chrome.py"], (
        "the page layout moved (or was duplicated). The source-text guards in "
        "tests/web/test_axis_titles.py, test_dd_line_ledger.py and test_bar_drill.py read it by "
        f"FILE PATH and must be repointed in the same commit — found in: {holders}"
    )
