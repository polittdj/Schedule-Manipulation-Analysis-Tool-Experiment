"""What a module's code REACHES, by dotted name — the resolver two guards share (ADR-0547/0548).

``tests/ai/test_txlog_law1.py`` asks it which runtime modules reach a socket or a process (the Law-1
transport census); ``tests/lodestar/test_lodestar_py310.py`` asks it which std-lib names LODESTAR's
archive reaches, to judge them against a real Python 3.10. Both questions were answered before by
reading SPELLINGS — a line holding ``subprocess.run(``, an ``import`` statement — and both were
blind to the same things: ``import subprocess as sp``, ``from subprocess import run as r``,
``getattr(subprocess, "run")``, ``importlib.import_module("subprocess")``, ``sp = subprocess``.

This module reads NAMES instead. :class:`Names` binds every name a module's code gives to a module
or to a module's attribute (imports — relative ones against the module's package — and, to a
fixpoint, assignments whose value is itself such a name), and :meth:`Names.resolve` turns a
``Name`` / ``Attribute`` / ``getattr`` / ``import_module`` / ``__import__`` node into the dotted
path it stands for. :func:`reaches` walks a tree and yields every path the code reaches: each name
or attribute READ (not stored, and not inside an annotation, which reaches nothing at run time),
each ``getattr``/``import_module``/``__import__`` form, each name an import statement binds, each
star import. Flow- and scope-insensitive on purpose: a binding anywhere in a module counts
everywhere in it, so the walk errs toward naming, never toward silence.

What no walk of a module's source can see is said where it matters: a name COMPUTED at run time is
reported as ``<module>.<dynamic>`` / ``<dynamic import>`` rather than resolved (so it is named, not
lost), and ``ctypes``, ``exec`` of a string and C extensions are out of reach entirely.
"""

from __future__ import annotations

import ast
from collections.abc import Iterator

#: The path :meth:`Names.resolve` gives ``getattr(m, name)`` when ``name`` is not a literal.
DYNAMIC = "<dynamic>"
#: The path it gives ``importlib.import_module(name)`` / ``__import__(name)`` when ``name`` is not
#: a literal: no static walk can say what that imports, so it is reported, never dropped.
DYNAMIC_IMPORT = "<dynamic import>"


def literal(node: ast.AST) -> str | None:
    """The string a node is, when it is a string literal."""
    return node.value if isinstance(node, ast.Constant) and isinstance(node.value, str) else None


def module_path(rel: str, package: str = "schedule_forensics") -> tuple[str, bool]:
    """``ai/gateway.py`` -> ``("schedule_forensics.ai.gateway", False)``; a package's
    ``__init__.py`` -> ``(<the package>, True)``."""
    parts = rel.removesuffix(".py").split("/")
    is_package = parts[-1] == "__init__"
    return ".".join([package, *(parts[:-1] if is_package else parts)]).strip("."), is_package


class Names:
    """The names ONE module binds to dotted paths, and the resolver that reads them.

    ``guarded`` decides what ``getattr(x, "name", default)`` stands for. For the Law-1 census it is
    ``x.name`` (a reach with a fallback is still a reach); for the Python 3.10 check it stands for
    nothing (a default is how code says "this may not exist here": ``getattr(sys, "_stdlib_dir",
    None)`` is LODESTAR's deliberate 3.10 fallback, not a 3.11 dependency). ``ignore`` holds the
    ids of nodes whose BINDINGS are not recorded — the 3.10 check passes :func:`guarded_nodes`, so
    ``try: from datetime import UTC`` / ``except ImportError: UTC = timezone.utc`` leaves ``UTC``
    standing for the fallback, never for ``datetime.UTC``, wherever it is used.
    """

    def __init__(
        self,
        tree: ast.Module,
        module: str,
        is_package: bool,
        *,
        guarded: bool,
        ignore: set[int] | None = None,
    ) -> None:
        self.package = module if is_package else module.rpartition(".")[0]
        self.guarded = guarded
        self.ignore = ignore or set()
        self.bound: dict[str, str] = {}
        self.stars: list[str] = []
        for node in ast.walk(tree):
            if id(node) in self.ignore:
                continue
            if isinstance(node, ast.Import):
                for alias in node.names:
                    top = alias.name.split(".")[0]
                    self.bound[alias.asname or top] = alias.name if alias.asname else top
            elif isinstance(node, ast.ImportFrom):
                base = self.from_base(node)
                for alias in node.names:
                    if alias.name == "*":
                        self.stars.append(base)
                    else:
                        self.bound[alias.asname or alias.name] = f"{base}.{alias.name}"
        for _ in range(8):  # assignment aliases to a fixpoint; real chains are one or two deep
            if not self._bind_assignments(tree):
                break

    def from_base(self, node: ast.ImportFrom) -> str:
        """The module a ``from … import`` reads from, a relative one resolved."""
        if not node.level:
            return node.module or ""
        parts = self.package.split(".")
        base = parts[: len(parts) - node.level + 1]
        return ".".join([*base, *([node.module] if node.module else [])])

    def _bind_assignments(self, tree: ast.Module) -> bool:
        changed = False
        for node in ast.walk(tree):
            if id(node) in self.ignore:
                continue
            if isinstance(node, ast.Assign):
                targets, value = list(node.targets), node.value
            elif isinstance(node, (ast.AnnAssign, ast.NamedExpr)) and node.value is not None:
                targets, value = [node.target], node.value
            else:
                continue
            path = self.resolve(value)
            for target in targets:
                if path and isinstance(target, ast.Name) and self.bound.get(target.id) != path:
                    self.bound[target.id] = path
                    changed = True
        return changed

    def resolve(self, node: ast.AST) -> str | None:
        """The dotted path ``node`` stands for, or ``None`` when it stands for no bound name."""
        if isinstance(node, ast.Name):
            return self.bound.get(node.id)
        if isinstance(node, ast.Attribute):
            base = self.resolve(node.value)
            return f"{base}.{node.attr}" if base else None
        if not isinstance(node, ast.Call) or not node.args:
            return None
        func, args = node.func, node.args
        if isinstance(func, ast.Name) and func.id == "getattr" and len(args) >= 2:
            if len(args) > 2 and not self.guarded:
                return None  # getattr(x, "name", default): a guarded reach
            base = self.resolve(args[0])
            name = literal(args[1])
            return f"{base}.{name or DYNAMIC}" if base else None
        dunder = isinstance(func, ast.Name) and func.id == "__import__"
        if dunder or self.resolve(func) == "importlib.import_module":
            name = literal(args[0])
            if name is None:
                return DYNAMIC_IMPORT
            fromlist = len(args) > 3 or any(k.arg == "fromlist" for k in node.keywords)
            return name.split(".")[0] if dunder and not fromlist else name  # __import__("a.b") is a
        return None


def annotation_nodes(tree: ast.AST) -> set[int]:
    """The ids of every node inside an annotation — a parameter's, a return's, an annotated
    assignment's — which names a type and reaches nothing when the code runs."""
    found: set[int] = set()

    def mark(node: ast.AST | None) -> None:
        if node is not None:
            found.update(id(n) for n in ast.walk(node))

    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            mark(node.returns)
            spec = node.args
            for arg in [*spec.posonlyargs, *spec.args, *spec.kwonlyargs, spec.vararg, spec.kwarg]:
                if arg is not None:
                    mark(arg.annotation)
        elif isinstance(node, ast.AnnAssign):
            mark(node.annotation)
    return found


#: Exceptions whose handler marks the ``try`` body as a guarded reach (the 3.10 check only).
GUARD_EXCEPTIONS = frozenset(
    {"ImportError", "ModuleNotFoundError", "AttributeError", "Exception", "BaseException"}
)


def guarded_nodes(tree: ast.AST) -> set[int]:
    """The ids of every node a module reaches only DELIBERATELY CONDITIONALLY — the body of a
    ``try`` whose handlers catch ``ImportError`` / ``AttributeError`` (or broader), and both
    branches of an ``if`` that tests ``sys.version_info`` or ``hasattr(…)``. Those are the idioms
    code uses to run on a Python that lacks a name; the 3.10 check does not judge them."""
    found: set[int] = set()

    def mark(nodes: list[ast.stmt]) -> None:
        for node in nodes:
            found.update(id(n) for n in ast.walk(node))

    for node in ast.walk(tree):
        if isinstance(node, ast.Try):
            caught: set[str] = set()
            for handler in node.handlers:
                kinds = handler.type.elts if isinstance(handler.type, ast.Tuple) else [handler.type]
                for kind in kinds:
                    if kind is None:
                        caught.add("BaseException")
                    elif isinstance(kind, ast.Name):
                        caught.add(kind.id)
                    elif isinstance(kind, ast.Attribute):
                        caught.add(kind.attr)
            if caught & GUARD_EXCEPTIONS:
                mark(node.body)
        elif isinstance(node, ast.If):
            test = ast.unparse(node.test)
            if "sys.version_info" in test or "hasattr(" in test:
                mark(node.body)
                mark(node.orelse)
    return found


def reaches(
    tree: ast.Module, names: Names, skip: set[int] | None = None
) -> Iterator[tuple[str, int]]:
    """Every ``(dotted path, line)`` the module's code reaches: names and attributes read, the
    ``getattr`` / ``import_module`` / ``__import__`` forms, the names an import binds, and each
    star import as ``<module>.*``. Nodes whose id is in ``skip`` are not judged; annotations never
    are."""
    skip = annotation_nodes(tree) | (skip or set())
    for node in ast.walk(tree):
        if id(node) in skip:
            continue
        if isinstance(node, (ast.Name, ast.Attribute)) and isinstance(node.ctx, ast.Load):
            path = names.resolve(node)
        elif isinstance(node, ast.Call):
            path = names.resolve(node)  # only the getattr / import forms resolve
        elif isinstance(node, ast.Import):
            for alias in node.names:
                yield alias.name, node.lineno
            continue
        elif isinstance(node, ast.ImportFrom):
            base = names.from_base(node)
            for alias in node.names:
                yield (f"{base}.*" if alias.name == "*" else f"{base}.{alias.name}"), node.lineno
            continue
        else:
            continue
        if path:
            yield path, node.lineno
