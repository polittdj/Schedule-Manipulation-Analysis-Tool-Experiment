"""Prove that moving routes between files changed no number and no page (ADR-0599).

POLARIS's 160 routes are being moved out of ``web/app.py`` by family, word for word. "Nothing
changed" is a claim, so every pull request of that series runs this against its base::

    python tools/route_move_proof.py --base origin/main \\
        --python <the pinned environment's python> --python <the floor environment's python>

It compares two TREES, each loaded in a process of its own (both are called
``schedule_forensics``: one process can hold only one). What it holds, and what each part catches:

(a) **Definitions.** Every function, constant and nested helper of the route layer (``app.py``,
    ``routekit.py``, ``routes_*.py``) exists exactly once on the other side, equal by syntax tree,
    decorators, defaults and annotations included; what is left of ``create_app()`` is equal
    statement by statement; and nothing is new but the scaffolding of a move. *A changed string,
    default, constant or decorator; a route lost, doubled or invented.*
(b) **Names.** Every global name such a definition uses is followed, import by import, to where it
    is really defined — and that is the same definition on both sides. A name that moved counts as
    itself only because (a) found it equal. *The right name from the wrong module; an import that
    only a type checker sees; a second copy.*
(c) **Wiring.** On the built app, every closure cell of every route holds the function of that very
    name. *Two helpers of one type swapped in the kit: mypy, (a) and (b) all pass that.*
(d) **The route table.** The same set of (path, methods, name, response class, parameters), the
    same order for every pair of routes that can match one request, the same OpenAPI content.
(e) **Pages.** Every page of ``tests/web/oracle_corpus.py`` and every step of
    ``tests/web/oracle_sequences.py``, byte for byte with its headers — ``/openapi.json`` by its
    content, because it lists the routes in the order they were registered.
(f) **Everything else.** Every other file under ``src/`` is the same, byte for byte (a Python file:
    but for its comments; one that takes a moved definition: but for that and its imports). *An edit
    that no page of (e) happens to show.* A file that had to be edited by hand is named with
    ``--edited``, and then the last line says so: that file is its reviewer's to judge, not this
    tool's.

And the scaffolding a move adds is held to ONE shape (:func:`refusals`), so nothing can hide in it.
The first draft skipped it unread, and its reviewer walked three changes of behaviour through it.

What it cannot see: a test's patch that no longer reaches its target
(``tests/guards/test_app_patches_reach_their_reader.py``), a file missing from the wheel (the
installer lockstep test), the order in which modules are first imported, timing, threads and logs.
Dev-side, standard library only; nothing here is imported by the shipped package. Its own teeth:
``tests/guards/test_route_move_proof.py``.
"""

from __future__ import annotations

import argparse
import ast
import builtins
import contextlib
import datetime as dt
import dis
import hashlib
import json
import os
import shutil
import subprocess
import symtable
import sys
import tempfile
from collections import Counter
from collections.abc import Iterator
from dataclasses import dataclass, field
from itertools import combinations
from pathlib import Path
from types import CodeType
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
PACKAGE = "schedule_forensics"
WEB = f"{PACKAGE}.web"
#: The function whose body holds the nested definitions of each kind of module.
FACTORY = "create_app"
KIT, KIT_FACTORY, KIT_CLASS = "routekit", "route_kit", "RouteKit"


# ───────────────────────────── (a) the definitions, by syntax tree ─────────────────────────────


@dataclass(frozen=True)
class Unit:
    """One definition of the route layer: where it is, and its syntax tree as text."""

    name: str
    module: str
    nested: bool
    dump: str


def _names_bound(node: ast.stmt) -> list[str]:
    if isinstance(node, ast.FunctionDef | ast.AsyncFunctionDef | ast.ClassDef):
        return [node.name]
    if isinstance(node, ast.Assign):
        return [t.id for t in node.targets if isinstance(t, ast.Name)]
    if isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name):
        return [node.target.id]
    return []


def _is_import(node: ast.stmt) -> bool:
    return isinstance(node, ast.Import | ast.ImportFrom)


@dataclass
class Tree:
    """A source tree, read as text: its modules, and the units of its route layer."""

    root: Path
    parsed: dict[str, ast.Module | None] = field(default_factory=dict)
    tables: dict[str, symtable.SymbolTable] = field(default_factory=dict)
    bound: dict[str, dict[str, ast.stmt]] = field(default_factory=dict)
    counted: dict[tuple[str, str], list[Unit]] = field(default_factory=dict)
    used: dict[Unit, set[str]] = field(default_factory=dict)

    @property
    def src(self) -> Path:
        return self.root / "src"

    def file(self, module: str) -> Path | None:
        path = self.src / module.replace(".", "/")
        for candidate in (path.with_suffix(".py"), path / "__init__.py"):
            if candidate.is_file():
                return candidate
        return None

    def module(self, name: str) -> ast.Module | None:
        if name not in self.parsed:
            path = self.file(name)
            self.parsed[name] = None if path is None else ast.parse(path.read_text("utf-8"))
        return self.parsed[name]

    def bindings(self, name: str) -> dict[str, ast.stmt]:
        """:func:`_bindings` of one of this tree's modules, worked out once."""
        if name not in self.bound:
            parsed = self.module(name)
            self.bound[name] = {} if parsed is None else _bindings(parsed)
        return self.bound[name]

    def table(self, name: str) -> symtable.SymbolTable:
        if name not in self.tables:
            path = self.file(name)
            assert path is not None, name
            self.tables[name] = symtable.symtable(path.read_text("utf-8"), str(path), "exec")
        return self.tables[name]

    def layer(self) -> list[str]:
        """The modules that hold routes or what only routes use."""
        files = sorted(p.stem for p in (self.src / PACKAGE / "web").glob("routes_*.py"))
        kit = [KIT] if self.file(f"{WEB}.{KIT}") else []
        return [f"{WEB}.{name}" for name in ("app", *kit, *files)]

    def factory(self, module: str) -> str:
        stem = module.rsplit(".", 1)[1]
        if stem == "app":
            return FACTORY
        return KIT_FACTORY if stem == KIT else f"register_{stem.removeprefix('routes_')}"

    def body(self, module: str) -> tuple[list[ast.stmt], list[ast.stmt]]:
        """(the module's own statements, those inside its factory function)."""
        tree = self.module(module)
        assert tree is not None, module
        return [n for n in tree.body if not _is_import(n)], self.factory_node(module).body

    def factory_node(self, module: str) -> ast.FunctionDef:
        tree, name = self.module(module), self.factory(module)
        assert tree is not None, module
        found = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == name]
        if len(found) != 1:
            raise SystemExit(f"{module} defines {name} {len(found)} times, not once")
        return found[0]

    def units(self) -> dict[tuple[str, str], list[Unit]]:
        """Every definition of the route layer, by (name, nested or not); worked out once."""
        found = self.counted
        if found:
            return found
        for module in self.layer():
            own, inside = self.body(module)
            for nested, nodes in ((False, own), (True, inside)):
                for node in nodes:
                    for name in _names_bound(node):
                        if _is_scaffolding(name, node, self.factory(module)):
                            continue
                        unit = Unit(name, module, nested, ast.dump(node))
                        found.setdefault((name, "nested" if nested else "top"), []).append(unit)
        return found

    def loose(self) -> list[str]:
        """The factory's other statements (settings of ``app``, the mount, the ``return``) and the
        modules' own: what is no definition, no import and no scaffolding of a move."""
        out: list[str] = []
        for module in self.layer():
            own, inside = self.body(module)
            if module == f"{WEB}.app":
                out.append(f"create_app itself: {ast.dump(_header(self.factory_node(module)))}")
            for where, nodes in (("top", own), ("inside", inside)):
                for node in nodes:
                    if _names_bound(node) or _is_docstring(node) or _registers(node):
                        continue
                    if module == f"{WEB}.{KIT}" and node is inside[-1]:
                        continue  # the kit's own return: `refusals` holds its shape
                    out.append(f"{where}: {ast.dump(node)}")
        return out


def _header(node: ast.FunctionDef) -> ast.FunctionDef:
    """The function without its body: its decorators, arguments, defaults and annotations."""
    bare = ast.parse("def f(): ...").body[0]
    assert isinstance(bare, ast.FunctionDef)
    bare.name, bare.args, bare.returns = node.name, node.args, node.returns
    bare.decorator_list = node.decorator_list
    return bare


def _is_docstring(node: ast.stmt) -> bool:
    return isinstance(node, ast.Expr) and isinstance(node.value, ast.Constant)


def _registers(node: ast.stmt) -> bool:
    """``register_<family>(app, kit)`` — and with those very arguments, nothing else."""
    return (
        isinstance(node, ast.Expr)
        and isinstance(node.value, ast.Call)
        and isinstance(node.value.func, ast.Name)
        and node.value.func.id.startswith("register_")
        and [ast.dump(a) for a in node.value.args]
        == [ast.dump(ast.Name(id=x, ctx=ast.Load())) for x in ("app", "kit")]
        and not node.value.keywords
    )


def kit_field(name: str) -> str:
    """The kit's field for a helper: its own name without the leading underscore, in lower case."""
    return name.lstrip("_").lower()


def _is_scaffolding(name: str, node: ast.stmt, factory: str) -> bool:
    """What a move adds and nothing else: the factory function itself, the kit's class, ``kit =
    route_kit(app)`` in ``create_app()``, and a helper taken from the kit under its own name. The
    first two are skipped here because :func:`refusals` reads them whole."""
    if name == factory and isinstance(node, ast.FunctionDef):
        return True
    if factory == KIT_FACTORY and name == KIT_CLASS and isinstance(node, ast.ClassDef):
        return True
    if not isinstance(node, ast.Assign) or len(node.targets) != 1:
        return False
    text = ast.unparse(node.value)
    if name == "kit":
        return factory == FACTORY and text == f"{KIT_FACTORY}(app)"
    return text == f"kit.{kit_field(name)}"


#: The one signature of each factory function a move adds: its arguments, and what it returns.
_SHAPES = {True: ("app: FastAPI", KIT_CLASS), False: (f"app: FastAPI, kit: {KIT_CLASS}", "None")}


def refusals(tree: Tree) -> list[str]:
    """What no move may contain, whatever it is said to do: scaffolding of any other shape than the
    one this series writes, and the two statements that make a name's origin unreadable."""
    wrong: list[str] = []
    for module in tree.layer():
        parsed = tree.module(module)
        assert parsed is not None
        for node in ast.walk(parsed):
            if isinstance(node, ast.ImportFrom) and any(a.name == "*" for a in node.names):
                wrong.append(f"{module}: `from {node.module} import *` can rebind any name")
            if isinstance(node, ast.Global):
                wrong.append(f"{module}: `global {', '.join(node.names)}` rebinds one module's own")
        if module == f"{WEB}.app":
            continue
        kit = module == f"{WEB}.{KIT}"
        factory = tree.factory_node(module)
        has = (ast.unparse(factory.args), ast.unparse(factory.returns or ast.Constant(None)))
        if factory.decorator_list or has != _SHAPES[kit]:
            wrong.append(f"{module}: {factory.name} is not the plain `({_SHAPES[kit][0]})`")
        if kit:
            wrong += _kit_refusals(parsed, factory)
    _, inside = tree.body(f"{WEB}.app")
    kits = [n for n in inside if isinstance(n, ast.Assign) and "kit" in _names_bound(n)]
    if len(kits) != (1 if tree.file(f"{WEB}.{KIT}") else 0):
        wrong.append(f"create_app binds `kit` {len(kits)} times")
    return wrong


def _kit_refusals(parsed: ast.Module, factory: ast.FunctionDef) -> list[str]:
    """The kit's class only names and types its fields; its factory hands each one the helper of
    that very name, and does nothing else on the way out."""
    fields: list[str] = []
    wrong: list[str] = []
    for node in parsed.body:
        if not isinstance(node, ast.ClassDef) or node.name != KIT_CLASS:
            continue
        shape = [ast.unparse(d) for d in node.decorator_list]
        if shape != ["dataclass(frozen=True)"] or node.bases or node.keywords:
            wrong.append(f"{KIT_CLASS} is not a plain `@dataclass(frozen=True)`")
        for line in node.body:
            if isinstance(line, ast.AnnAssign) and isinstance(line.target, ast.Name):
                fields.append(line.target.id)
                if line.value is not None:
                    wrong.append(f"{KIT_CLASS}.{line.target.id} has a default")
            elif not _is_docstring(line):
                wrong.append(f"{KIT_CLASS} holds more than fields: {ast.unparse(line)[:80]}")
    last = factory.body[-1]
    call = last.value if isinstance(last, ast.Return) else None
    if not isinstance(call, ast.Call) or ast.unparse(call.func) != KIT_CLASS or call.args:
        return [*wrong, f"{KIT_FACTORY} does not end in `return {KIT_CLASS}(field=helper, …)`"]
    given = [k.arg or "**" for k in call.keywords]
    if sorted(given) != sorted(fields):
        wrong.append(f"{KIT_FACTORY} hands over {sorted(given)}, the class has {sorted(fields)}")
    for k in call.keywords:
        if not isinstance(k.value, ast.Name) or kit_field(k.value.id) != k.arg:
            wrong.append(f"{KIT_FACTORY} fills {k.arg} with `{ast.unparse(k.value)[:80]}`")
    return wrong


# ───────────────────────────── (b) where every used name really comes from ─────────────────────


def _bindings(tree: ast.Module) -> dict[str, ast.stmt]:
    """What each module-level name is bound to, by statements that RUN at import: an import under
    ``if TYPE_CHECKING:`` binds nothing a running program could use."""
    bound: dict[str, ast.stmt] = {}
    for node in tree.body:
        if _is_import(node):
            assert isinstance(node, ast.Import | ast.ImportFrom)
            for a in node.names:
                bound[a.asname or a.name.split(".")[0]] = node
        elif isinstance(node, ast.Try):
            for inner in ast.walk(node):
                if isinstance(inner, ast.stmt):
                    for name in _names_bound(inner):
                        bound[name] = node
        for name in _names_bound(node):
            bound[name] = node
    return bound


def origin(tree: Tree, module: str, name: str) -> tuple[str, str]:
    """``(module, name)`` of the definition that ``name`` in ``module`` leads to."""
    for _ in range(12):
        parsed = tree.module(module)
        if parsed is None:
            return module, name  # not ours: the standard library or a dependency
        node = tree.bindings(module).get(name)
        if node is None and name == "__file__":
            return module.rpartition(".")[0], name  # what is made of it is the FOLDER's
        if node is None and name in ("__name__", "__doc__", "__spec__"):
            return module, name  # the module's own: it changes with a move, and must be seen to
        if node is None:
            if tree.file(f"{module}.{name}"):
                return f"{module}.{name}", ""  # a submodule taken from its package
            return ("builtins", name) if hasattr(builtins, name) else ("?", name)
        if isinstance(node, ast.Import):
            alias = next(a for a in node.names if (a.asname or a.name.split(".")[0]) == name)
            return (alias.name if alias.asname else name), ""
        if not isinstance(node, ast.ImportFrom):
            return module, name
        alias = next(a for a in node.names if (a.asname or a.name) == name)
        assert node.module and not node.level, (module, name)  # this package imports absolutely
        module, name = node.module, alias.name
    raise AssertionError(f"{module}.{name}: an import chain without an end")


def _globals_used(tree: Tree, unit: Unit) -> set[str]:
    """Every global name a unit uses, in its body, decorators, defaults and annotations (which are
    strings at run time, resolved by FastAPI through the function's own module). Once per unit."""
    if unit not in tree.used:
        tree.used[unit] = _globals_read(tree, unit)
    return tree.used[unit]


def _globals_read(tree: Tree, unit: Unit) -> set[str]:
    module = tree.module(unit.module)
    assert module is not None
    own, inside = tree.body(unit.module)
    nodes = inside if unit.nested else own
    node = next(n for n in nodes if unit.name in _names_bound(n) and ast.dump(n) == unit.dump)
    names: set[str] = set()
    outside: list[ast.AST] = []
    if isinstance(node, ast.FunctionDef | ast.AsyncFunctionDef | ast.ClassDef):
        table = tree.table(unit.module)
        if unit.nested:
            table = _child(table, tree.factory(unit.module))
        names |= _global_symbols(_child(table, unit.name))
        outside += node.decorator_list
        if isinstance(node, ast.ClassDef):
            outside += [*node.bases, *(k.value for k in node.keywords)]
        for inner in ast.walk(node):
            if isinstance(inner, ast.FunctionDef | ast.AsyncFunctionDef):
                a = inner.args
                every = [*a.posonlyargs, *a.args, *a.kwonlyargs, a.vararg, a.kwarg]
                outside += [x.annotation for x in every if x is not None and x.annotation]
                outside += [d for d in (*a.defaults, *a.kw_defaults) if d is not None]
                outside += [inner.returns] if inner.returns else []
            elif isinstance(inner, ast.AnnAssign):
                outside.append(inner.annotation)
    else:
        outside.append(node)
    inner_names = {n.arg for n in ast.walk(node) if isinstance(n, ast.arg)}
    inner_names |= {
        n.id for n in ast.walk(node) if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Store)
    }
    local = {n for stmt in inside for n in _names_bound(stmt)} | {"app", "kit"}
    for expression in outside:
        names |= {n.id for n in ast.walk(expression) if isinstance(n, ast.Name)}
    if isinstance(
        node, ast.Assign | ast.AnnAssign
    ):  # a comprehension's own variables, a lambda's arguments
        names -= inner_names
    return {n for n in names if n != unit.name and not (unit.nested and n in local)}


def _child(table: symtable.SymbolTable, name: str) -> symtable.SymbolTable:
    return next(c for c in table.get_children() if c.get_name() == name)


def _global_symbols(table: symtable.SymbolTable) -> set[str]:
    found = {s.get_name() for s in table.get_symbols() if s.is_global() and s.is_referenced()}
    for child in table.get_children():
        found |= _global_symbols(child)
    return found


def _strays(base: Tree, head: Tree) -> dict[str, Unit]:
    """Definitions that left the route layer for another web module (the SRA inputs, ``ssi.py``)."""
    before = base.units()
    known = {(m, n) for m in _web_modules(base) for n in _bindings_of(base, m)}
    found: dict[str, Unit] = {}
    for module in _web_modules(head):
        if module in head.layer():
            continue
        parsed = head.module(module)
        assert parsed is not None
        for node in parsed.body:
            for name in _names_bound(node):
                if (module, name) not in known and (name, "top") in before:
                    found[name] = Unit(name, module, False, ast.dump(node))
    return found


def _imported(tree: Tree) -> set[tuple[str, str]]:
    """``(module, name)`` of everything the route layer's modules import as they load."""
    found: set[tuple[str, str]] = set()
    for module in tree.layer():
        parsed = tree.module(module)
        assert parsed is not None
        for node in ast.walk(parsed):
            if isinstance(node, ast.ImportFrom):
                found |= {(node.module or "", a.name) for a in node.names}
            elif isinstance(node, ast.Import):
                found |= {(a.name, "") for a in node.names}
    return found


def compare_definitions(base: Tree, head: Tree) -> tuple[list[str], dict[str, str]]:
    """Parts (a) and (b). Returns what is wrong, and what moved: name → its new module."""
    wrong: list[str] = []
    moved: dict[str, str] = {}
    before, after = base.units(), head.units()
    strays = _strays(base, head)
    wrong += refusals(head)
    allowed = _imported(base) | {("dataclasses", "dataclass"), ("collections.abc", "Callable")}
    for where, name in sorted(_imported(head) - allowed):
        if where not in head.layer() and name not in strays:
            wrong.append(f"new import: {name or where} from {where} — a move adds none")
    for key in sorted(before.keys() | after.keys()):
        name, kind = key
        old, new = before.get(key, []), list(after.get(key, []))
        if kind == "top" and name in strays:
            new.append(strays[name])
        if not old:
            wrong.append(f"new: {kind} {name} in {[u.module for u in new]} — a move adds nothing")
        elif not new:
            wrong.append(f"lost: {kind} {name} of {old[0].module}")
        elif sorted(u.dump for u in old) != sorted(u.dump for u in new):
            wrong.append(f"changed: {kind} {name} ({old[0].module} → {new[0].module})")
        elif [u.module for u in old] != [u.module for u in new]:
            moved[name] = new[0].module
    if (a := Counter(base.loose())) != (b := Counter(head.loose())):
        wrong += [f"create_app lost a statement: {s[:160]}" for s in (a - b)]
        wrong += [f"create_app gained a statement: {s[:160]}" for s in (b - a)]
    elif [s for s in base.loose() if s in a] != [s for s in head.loose() if s in b]:
        wrong.append("create_app's own statements changed their order")

    def settled(tree: Tree, module: str, name: str) -> tuple[str, str]:
        """An origin, with a definition of the route layer standing for itself wherever it is."""
        where, what = origin(tree, module, name)
        own = where in tree.layer() or strays.get(what, Unit("", "", False, "")).module == where
        return ("the route layer", what) if own and (what, "top") in before else (where, what)

    for key in sorted(before.keys() & after.keys()):
        for old_unit, new_unit in zip(before[key], after[key], strict=False):
            if old_unit.dump != new_unit.dump:
                continue
            for used in sorted(_globals_used(head, new_unit) | _globals_used(base, old_unit)):
                was = settled(base, old_unit.module, used)
                now = settled(head, new_unit.module, used)
                if was != now or now[0] == "?":
                    wrong.append(
                        f"{key[0]} uses {used}: it came from {'.'.join(was)}, now "
                        f"from {'.'.join(now)} ({new_unit.module})"
                    )
    app = f"{WEB}.app"
    for node in ast.walk(_header(head.factory_node(app))):
        if isinstance(node, ast.Name) and settled(base, app, node.id) != settled(
            head, app, node.id
        ):
            wrong.append(f"create_app's own line uses {node.id}, which now leads elsewhere")
    return wrong, moved


# ───────────────────────────── (f) every other file ────────────────────────────────────────────


def _files(tree: Tree) -> dict[str, Path]:
    """Every file under ``src/`` but the route layer's own, by its path."""
    layer = {tree.file(m) for m in tree.layer()}
    found: dict[str, Path] = {}
    for folder, _, names in os.walk(tree.src, followlinks=True):
        for name in names:
            path = Path(folder) / name
            relative = path.relative_to(tree.root).as_posix()
            if (
                path not in layer
                and "__pycache__/" not in relative
                and ".egg-info/" not in relative
            ):
                found[relative] = path
    return found


def _without_docstrings(tree: ast.Module) -> str:
    for node in ast.walk(tree):
        if isinstance(node, ast.Module | ast.ClassDef | ast.FunctionDef | ast.AsyncFunctionDef):
            node.body = [n for n in node.body if not _is_docstring(n)] or [ast.Pass()]
    return ast.dump(tree)


def _same_code(
    was: ast.Module, now: ast.Module, took: set[str], layer_had: set[tuple[str, str]]
) -> bool:
    """One Python file on both sides, but for its comments — and, where it took moved definitions
    (``took``), but for those and the imports they need: what the route layer imported before
    (``layer_had``), under its own name, and a name that meant nothing here until now. (A reviewer
    put ``from math import fsum as sum`` there, and three counts became floats, unseen.)"""
    if not took:
        return ast.dump(was) == ast.dump(now)
    had, has = _bindings(was), _bindings(now)
    for name, node in has.items():
        if not _is_import(node) or name in took:
            continue
        if name in had:
            if not _is_import(had[name]) or _leads(node, name) != _leads(had[name], name):
                return False
        elif _leads(node, name) not in {(where, what) for where, what in layer_had if what == name}:
            return False
    return had.keys() <= has.keys() and [ast.dump(n) for n in was.body if not _is_import(n)] == [
        ast.dump(n) for n in now.body if not _is_import(n) and not took & set(_names_bound(n))
    ]


def _leads(node: ast.stmt, name: str) -> tuple[str, str]:
    """What an import statement binds ``name`` to."""
    assert isinstance(node, ast.Import | ast.ImportFrom)
    alias = next(a for a in node.names if (a.asname or a.name.split(".")[0]) == name)
    return (getattr(node, "module", None) or "", alias.name)


def compare_files(
    base: Tree, head: Tree, edited: tuple[str, ...] = ()
) -> tuple[list[str], list[str]]:
    """Part (f). Returns what is wrong, and what was said to be edited by hand and was."""
    wrong: list[str] = []
    told: list[str] = []
    before, after = _files(base), _files(head)
    strays, layer_had = _strays(base, head).values(), _imported(base)
    for name in sorted(before.keys() | after.keys()):
        if name not in after or name not in before:
            wrong.append(f"{'lost' if name in before else 'new'} file: {name}")
            continue
        was, now = before[name], after[name]
        if was.samefile(now) or was.read_bytes() == now.read_bytes():
            continue
        how = "its content"
        if name.endswith(".py"):
            old, new = (ast.parse(p.read_text("utf-8")) for p in (was, now))
            took = {u.name for u in strays if head.file(u.module) == now}
            if _same_code(old, new, took, layer_had):
                continue
            how = "code"
            if _without_docstrings(old) == _without_docstrings(new):
                how = "docstrings only"
        if name in edited:
            told.append(f"{name} ({how})")
        else:
            wrong.append(f"changed file outside the route layer: {name} ({how})")
    named = {line.split(" (")[0] for line in told}
    wrong += [f"--edited {name}, but it is unchanged" for name in edited if name not in named]
    return wrong, told


def _web_modules(tree: Tree) -> list[str]:
    return [f"{WEB}.{p.stem}" for p in sorted((tree.src / PACKAGE / "web").glob("*.py"))]


def _bindings_of(tree: Tree, module: str) -> list[str]:
    parsed = tree.module(module)
    assert parsed is not None
    return [n for node in parsed.body for n in _names_bound(node)]


# ───────────────────────────── (c) and (d): the built app ──────────────────────────────────────


def _fingerprint(code: CodeType) -> str:
    """What a function DOES, in one word that is the same in another process under this Python: its
    name alone let an imposter of the same name through. Read by instruction and not by byte: a
    method of a name that is IMPORTED is called by other instructions than one of a name defined in
    the same file (``logger.debug()``, once the logger is the kit's), so a jump is read by
    the step it lands on. Its file and its lines are left out: they change with a move."""
    every = list(dis.get_instructions(code))
    at: dict[int, int] = {}  # an instruction's offset → its place among those that count
    counted = 0
    for step in every:
        at[step.offset] = counted
        counted += step.opname != "PUSH_NULL"
    steps: list[object] = []
    for step in every:
        if step.opname == "PUSH_NULL":
            continue
        what = step.argval
        if isinstance(what, CodeType):
            what = _fingerprint(what)
        elif step.opcode in dis.hasjrel or step.opcode in dis.hasjabs:
            what = f"to step {at.get(what)}"
        steps.append((step.opname.replace("LOAD_METHOD", "LOAD_ATTR"), repr(what)))
    guarded = [  # which steps a `try` or a `with` covers, and where it goes on
        (at.get(e.start), at.get(e.end), at.get(e.target), e.depth, e.lasti)
        for e in dis.Bytecode(code).exception_entries  # type: ignore[attr-defined]
    ]
    shape = (code.co_varnames, code.co_flags, code.co_freevars, code.co_cellvars)
    counts = (code.co_argcount, code.co_posonlyargcount, code.co_kwonlyargcount)
    values = [repr(c) for c in code.co_consts if not isinstance(c, CodeType)]
    said = repr((steps, guarded, shape, counts, values))
    return hashlib.sha256(said.encode()).hexdigest()[:12]


def _defaults(function: Any) -> str:
    """A function's defaults; an object that has no telling text is named by its type."""
    plain = (str, bytes, int, float, tuple, frozenset, type(None))
    every = [*(function.__defaults__ or ()), *sorted((function.__kwdefaults__ or {}).items())]
    return repr([d if isinstance(d, plain) else type(d).__name__ for d in every])


def _described(value: Any, app: object) -> object:
    """A closure cell's content, in words that are the same in another process."""
    if value is app:
        return "the app"
    if callable(value) and hasattr(value, "__code__"):
        does = _fingerprint(value.__code__)
        return f"function {value.__name__} {does} {_defaults(value)}"
    if callable(value) and hasattr(value, "__name__"):
        return f"callable {value.__name__}"
    if isinstance(value, dict):
        return {str(k): _described(v, app) for k, v in value.items()}
    if isinstance(value, tuple):
        return [_described(v, app) for v in value]
    return f"{type(value).__name__} {value!r}"


def _wiring(function: Any, app: object, into: dict[str, dict[str, object]], key: str) -> None:
    if key in into or not hasattr(function, "__code__"):
        return
    into[key] = {"its own code": _fingerprint(function.__code__)}
    cells = zip(function.__code__.co_freevars, function.__closure__ or (), strict=True)
    for name, cell in cells:
        value = cell.cell_contents
        into[key][name] = _described(value, app)
        if callable(value) and value is not app and hasattr(value, "__code__"):
            _wiring(value, app, into, f"helper {value.__name__}")


def _segments(path: str) -> list[str]:
    return path.strip("/").split("/")


def can_both_match(a: str, b: str) -> bool:
    """Whether one request path can match both templates (no template here takes a slash)."""
    one, two = _segments(a), _segments(b)
    return len(one) == len(two) and all(
        "{" in x or "{" in y or x == y for x, y in zip(one, two, strict=True)
    )


def describe_app() -> dict[str, Any]:
    """The built app of the tree on ``sys.path``, as plain data (runs in a child process)."""
    import fastapi

    from schedule_forensics.web import app as module

    app = module.create_app(module.SessionState())
    table: list[str] = []
    order: list[tuple[str, str]] = []
    wiring: dict[str, dict[str, object]] = {}
    rows: list[tuple[str, set[str]]] = []
    for route in app.routes:
        path = str(getattr(route, "path", ""))
        methods = sorted(getattr(route, "methods", None) or ())
        rows.append((path, set(methods)))
        dependant = getattr(route, "dependant", None)
        kinds = ("path_params", "query_params", "header_params", "cookie_params", "body_params")
        parameters = [
            (kind, p.name, p.alias, repr(p.field_info)) for kind in kinds if dependant is not None
            for p in getattr(dependant, kind)
        ]  # fmt: skip
        answer = getattr(route, "response_class", None)
        answer = getattr(answer, "value", answer)  # FastAPI's DefaultPlaceholder
        table.append(
            json.dumps(
                [
                    path,
                    methods,
                    getattr(route, "name", ""),
                    getattr(answer, "__name__", str(type(answer).__name__)),
                    getattr(route, "status_code", None),
                    getattr(route, "include_in_schema", None),
                    parameters,
                ]
            )
        )
        endpoint = getattr(route, "endpoint", None)
        if endpoint is not None:
            _wiring(endpoint, app, wiring, f"{'/'.join(methods)} {path}")
    for (a, ma), (b, mb) in combinations(rows, 2):
        if ma & mb and can_both_match(a, b):
            order.append((a, b))
    return {
        "module": module.__file__,
        "fastapi": fastapi.__version__,
        "python": sys.version.split()[0],
        "table": table,
        "order": order,
        "wiring": wiring,
        "openapi": app.openapi(),
    }


def compare_apps(base: dict[str, Any], head: dict[str, Any]) -> list[str]:
    """Parts (c) and (d), on two :func:`describe_app` answers."""
    wrong: list[str] = []
    was, now = Counter(base["table"]), Counter(head["table"])
    wrong += [f"route lost or changed: {row[:220]}" for row in (was - now)]
    wrong += [f"route new or changed: {row[:220]}" for row in (now - was)]
    if [list(p) for p in base["order"]] != [list(p) for p in head["order"]]:
        wrong.append(f"overlapping routes changed order: {base['order']} → {head['order']}")
    if base["openapi"] != head["openapi"]:
        wrong.append("the OpenAPI content changed")
    for where in sorted(base["wiring"].keys() | head["wiring"].keys()):
        if base["wiring"].get(where) != head["wiring"].get(where):
            wrong.append(
                f"wiring of {where}: {base['wiring'].get(where)} → {head['wiring'].get(where)}"
            )
    for where, cells in head["wiring"].items():
        for name, held in cells.items():
            if str(held).startswith("function ") and str(held).split(" ")[1] != name:
                wrong.append(f"wiring of {where}: {name} holds {held}")
    return wrong


# ───────────────────────────── (e) the pages ───────────────────────────────────────────────────


def compare_pages(base: dict[str, bytes], head: dict[str, bytes]) -> list[str]:
    """Part (e): label by label, byte for byte; ``/openapi.json`` by its content."""
    wrong = [f"page lost: {k}" for k in sorted(base.keys() - head.keys())]
    wrong += [f"page new: {k}" for k in sorted(head.keys() - base.keys())]
    for label in sorted(base.keys() & head.keys()):
        was, now = base[label], head[label]
        if was != now and label.endswith("GET /openapi.json"):
            (*top_was, doc_was), (*top_now, doc_now) = was.split(b"\n", 2), now.split(b"\n", 2)
            if top_was == top_now and json.loads(doc_was) == json.loads(doc_now):
                continue
        if was != now:
            at = next((i for i, (x, y) in enumerate(zip(was, now, strict=False)) if x != y), -1)
            near = slice(max(0, at - 40), at + 60)
            wrong.append(f"page changed: {label} at byte {at}: {was[near]!r} → {now[near]!r}")
    return wrong


def _write_pages(out: Path) -> None:
    """Render the corpus and play the sequences for the tree on ``sys.path`` (a child process)."""
    sys.path.insert(0, str(ROOT / "tests" / "web"))
    import oracle_corpus  # type: ignore[import-not-found]
    import oracle_sequences  # type: ignore[import-not-found]

    pages = {
        **oracle_corpus.render(),
        **oracle_corpus.normalize_all(oracle_sequences.play(ROOT / "tests" / "fixtures")),
    }
    index = {}
    for label, body in pages.items():
        name = hashlib.sha256(label.encode()).hexdigest()[:20]
        (out / name).write_bytes(body)
        index[label] = name
    (out / "index.json").write_text(json.dumps(index), encoding="utf-8")


def _read_pages(out: Path) -> dict[str, bytes]:
    index = json.loads((out / "index.json").read_text("utf-8"))
    return {label: (out / name).read_bytes() for label, name in index.items()}


# ───────────────────────────── running it ──────────────────────────────────────────────────────


def _child_env(tree: Path, home: Path) -> dict[str, str]:
    """A process of its own: this tree's source, fresh folders, nothing of the machine's."""
    keep = ("PATH", "SYSTEMROOT", "TEMP", "TMP", "LANG")
    folders = {k: str(home / k.lower()) for k in ("SF_CACHE_DIR", "SF_SETTINGS_DIR")}
    return {
        **{k: v for k, v in os.environ.items() if k.upper() in keep},
        **folders,
        "SF_AI_LOG_DIR": str(home / "ai"),
        "HOME": str(home),
        "TZ": "UTC",
        "PYTHONPATH": str(tree / "src"),
        "PYTHONDONTWRITEBYTECODE": "1",
        "PYTHONHASHSEED": "0",
    }


def _run(python: str, tree: Path, what: str, out: Path) -> subprocess.Popen[str]:
    home = out.with_name(out.name + "-home")
    home.mkdir(parents=True)
    return subprocess.Popen(
        [python, str(Path(__file__).resolve()), what, str(out)],
        cwd=home, env=_child_env(tree, home), text=True,
        stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
    )  # fmt: skip


@contextlib.contextmanager
def _tree_of(ref: str) -> Iterator[tuple[Path, str]]:
    """The base tree: a folder as it is, or a commit checked out beside this one for the while."""
    if Path(ref).is_dir():
        yield Path(ref).resolve(), str(Path(ref).resolve())
        return
    git = ["git", "-C", str(ROOT)]
    sha = subprocess.run(
        [*git, "rev-parse", "--verify", f"{ref}^{{commit}}"],
        check=True, capture_output=True, text=True,
    ).stdout.strip()  # fmt: skip
    folder = Path(tempfile.mkdtemp(prefix="route-move-base-"))
    subprocess.run([*git, "worktree", "add", "-q", "--detach", str(folder), sha], check=True)
    try:
        yield folder, sha
    finally:
        subprocess.run([*git, "worktree", "remove", "--force", str(folder)], check=True)


def prove(
    base: Path,
    head: Path,
    pythons: list[str],
    *,
    pages: bool = True,
    edited: tuple[str, ...] = (),
) -> list[str]:
    """Every part, for every Python; what is wrong, empty when the claim held."""
    if base.resolve() == head.resolve():
        raise SystemExit("base and head are one folder: that comparison can only agree")
    wrong, moved = compare_definitions(Tree(base), Tree(head))
    by_module = Counter(moved.values())
    print(f"definitions: {len(moved)} moved {dict(by_module)}, {len(wrong)} wrong")
    others, told = compare_files(Tree(base), Tree(head), edited)
    print(f"every other file under src/: {len(others)} wrong")
    for line in told:
        print(f"  edited by hand, its reviewer's to judge: {line}")
    if not moved and not told and not wrong and not others:
        print("  nothing moved: this run shows only that the comparison is steady")
    wrong += others
    ran: list[tuple[str, str]] = []
    for python in pythons:
        work = Path(tempfile.mkdtemp(prefix="route-move-"))
        try:
            today = dt.date.today()
            jobs = {
                (side, what): _run(python, tree, what, work / f"{side}{what.strip('-')}")
                for side, tree in (("base", base), ("head", head))
                for what in (("--describe", "--render") if pages else ("--describe",))
            }
            for (side, what), job in jobs.items():
                said, _ = job.communicate()
                if job.returncode:
                    raise SystemExit(f"{side} {what} failed under {python}:\n{said[-4000:]}")
            if dt.date.today() != today:
                raise SystemExit("midnight passed between the two renders: run it again")
            apps = {
                side: json.loads((work / f"{side}describe").read_text("utf-8"))
                for side in ("base", "head")
            }
            for side, tree in (("base", base), ("head", head)):
                if not Path(apps[side]["module"]).is_relative_to(tree.resolve()):
                    raise SystemExit(f"{side} ran {apps[side]['module']}, not {tree}")
            here = compare_apps(apps["base"], apps["head"])
            seen = apps["head"]
            if (seen["python"], seen["fastapi"]) in ran:
                raise SystemExit(f"{python} is the Python and FastAPI of an earlier --python")
            ran.append((seen["python"], seen["fastapi"]))
            line = (
                f"Python {seen['python']}, FastAPI {seen['fastapi']}: {len(seen['table'])} routes"
            )
            if pages:
                was, now = (_read_pages(work / f"{side}render") for side in ("base", "head"))
                here += compare_pages(was, now)
                line += f", {len(now)} pages"
            print(f"{line}, {len(here)} wrong")
            wrong += here
        finally:
            shutil.rmtree(work, ignore_errors=True)
    return wrong


def main() -> int:
    parser = argparse.ArgumentParser(description=(__doc__ or "").split("\n")[0])
    parser.add_argument(
        "--base", default="origin/main", help="a commit, or a folder holding a tree"
    )
    parser.add_argument("--head", type=Path, default=ROOT, help="the tree to judge (this one)")
    parser.add_argument("--python", action="append", help="an interpreter to run both trees under")
    parser.add_argument("--no-pages", action="store_true", help="leave (e) out: quick, not a proof")
    parser.add_argument(
        "--edited", action="append", default=[], metavar="src/…",
        help="a file outside the route layer that this pull request edits by hand",
    )  # fmt: skip
    parser.add_argument("--describe", type=Path, help=argparse.SUPPRESS)
    parser.add_argument("--render", type=Path, help=argparse.SUPPRESS)
    args = parser.parse_args()
    if args.describe:
        args.describe.write_text(json.dumps(describe_app()), encoding="utf-8")
        return 0
    if args.render:
        args.render.mkdir()
        _write_pages(args.render)
        return 0
    with _tree_of(args.base) as (base, named):
        print(f"base {named}\nhead {args.head.resolve()}")
        pythons = args.python or [sys.executable]
        edited = tuple(args.edited)
        wrong = prove(base, args.head.resolve(), pythons, pages=not args.no_pages, edited=edited)
    for line in wrong[:60]:
        print("  WRONG", line)
    if len(wrong) > 60:
        print(f"  … and {len(wrong) - 60} more")
    held = "HELD: no route, number or page changed"
    if args.no_pages:
        held = "held so far, WITHOUT the pages: this is not the proof"
    elif edited:
        held += f" (but for what a reviewer must judge: {', '.join(edited)})"
    print("REFUTED" if wrong else held)
    return 1 if wrong else 0


if __name__ == "__main__":
    raise SystemExit(main())
