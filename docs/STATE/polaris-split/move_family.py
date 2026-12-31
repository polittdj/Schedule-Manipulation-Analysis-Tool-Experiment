"""Move one family of routes out of ``web/app.py``, word for word (ADR-0599).

    python docs/STATE/polaris-split/move_family.py trends          # the first one also makes the
    kit ruff check --fix … && ruff format …                      # sorts the imports it wrote

What it does: reads ``tests/web/route_families.tsv``, finds every helper only that family uses (to a
fixed point, by the compiler's own symbol tables), cuts routes and helpers out of ``app.py`` with
the comments glued on top of them, and writes ``web/routes_<family>.py`` with the imports they need.
It decides nothing: ``tools/route_move_proof.py`` judges what it wrote, and the guards say what
else has to follow (the layer order, the rounding ledger, the tests' patches). A tool of this
series; it goes when the series is done.
"""

from __future__ import annotations

import ast
import symtable
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
WEB = ROOT / "src" / "schedule_forensics" / "web"
APP = WEB / "app.py"

#: The shared helpers that are nested in ``create_app()``: the kit hands them over.
NESTED = (
    *("session", "_solvable_versions", "_pair_versions", "_skipped_notice"),
    *("_EXPORT_MEDIA", "_export_response", "_bad_format"),
)
#: The shared helpers that are module-level: plain imports from the kit.
SHARED = (
    *("logger", "_MAX_UPLOAD_BYTES", "_decimal_digits", "_parse_uid", "_parse_uid_list"),
    *("_clean_key", "_find_schedule"),
)
#: The run's inputs that /margin's risk and the SRA routes share: to ``web/ssi.py``, below both.
SRA_INPUTS = (
    "_ssi_three_point",
    "_correlation_spec",
    "_schedule_branches",
    "_schedule_conditionals",
)
#: What runs the server and stays, with everything it needs.
SERVER = ("serve", "_watchdog", "_cui_lifespan", "_trigger_shutdown", "_STATIC_DIR")

KIT = '''"""What the routes of several families share (ADR-0599).

Two kinds, handed over in two ways, and the difference matters:

* **What reads the running app** — the session, the versions that can be solved, an export's
  answer — was nested in ``create_app()`` and closed over it. :func:`route_kit` builds these once
  per app, and a family's ``register_<family>(app, kit)`` binds the ones it uses to their OLD
  names: the routes were moved word for word, and one guard finds the workbook routes by that very
  closure.
* **What needs no app** — parsing a UID, the upload cap, the logger — is module-level here and
  imported by name, so it is a global of the module that uses it, where a test can patch it.

A helper that only one family uses is not here: it lives in that family's file.
"""

from __future__ import annotations

{imports}


{shared}


@dataclass(frozen=True)
class RouteKit:
    """The shared helpers that read the running app, one field each, named as the helper is."""

    session: Callable[[], SessionState]
    solvable_versions: Callable[[], tuple[list[Schedule], list[CPMResult], list[str]]]
    pair_versions: Callable[[], tuple[list[Schedule], list[CPMResult], list[str]]]
    skipped_notice: Callable[[list[str]], str]
    export_media: dict[str, tuple[str, Callable[[TableSet], bytes]]]
    export_response: Callable[[str, TableSet, str], Response]
    bad_format: Callable[[str], JSONResponse | None]


def route_kit(app: FastAPI) -> RouteKit:
    """The kit of one app: each helper reads THAT app's session, on every call."""

{nested}

    return RouteKit(
        session=session,
        solvable_versions=_solvable_versions,
        pair_versions=_pair_versions,
        skipped_notice=_skipped_notice,
        export_media=_EXPORT_MEDIA,
        export_response=_export_response,
        bad_format=_bad_format,
    )
'''

ROUTES = '''"""{about}

Moved out of ``create_app()`` word for word (ADR-0599): :func:`register_{family}` holds the routes
as closures over the app and the shared kit, as ``create_app()`` did.
"""

from __future__ import annotations

{imports}


{helpers}def register_{family}(app: FastAPI, kit: RouteKit) -> None:
    """Add this family's routes to ``app``."""
{bindings}

{routes}
'''

ABOUT = {
    "trends": "The pages that follow a measure over time: trend, CEI, S-curve, curves, forecast.",
    "onepager": "The One-Pager Timeline and the One-Pager Compare.",
    "quality": "How sound a schedule is: ribbon, workbench, scorecards, drill-downs, performance.",
    "changes": "What changed between two versions, and what drives the finish.",
    "schedule": "One schedule's own pages, the wall of all of them, and how they are grouped.",
    "margin": "Margin, earned value and resources.",
    "sra": "The schedule risk analysis: the SSI run, its inputs, and the joint confidence level.",
    "ai": "What the local AI is asked and how it is set up: Ask, the brief, the settings.",
    "session": "What is loaded and how it is looked at: intake, projects, target, role, language.",
}


class App:
    """``app.py``, taken apart."""

    def __init__(self) -> None:
        self.text = APP.read_text(encoding="utf-8")
        self.lines = self.text.split("\n")
        tree = ast.parse(self.text)
        self.top: dict[str, ast.stmt] = {}
        self.nest: dict[str, ast.stmt] = {}
        self.imports: dict[str, str] = {}
        for node in tree.body:
            self._bind(self.top, node)
            if isinstance(node, ast.Import):
                for a in node.names:
                    said = f" as {a.asname}" if a.asname else ""
                    self.imports[a.asname or a.name.split(".")[0]] = f"import {a.name}{said}"
            elif isinstance(node, ast.ImportFrom):
                for a in node.names:
                    said = f" as {a.asname}" if a.asname and a.asname != a.name else ""
                    self.imports[a.asname or a.name] = f"from {node.module} import {a.name}{said}"
        factory = self.top.pop("create_app")
        assert isinstance(factory, ast.FunctionDef)
        for node in factory.body:
            self._bind(self.nest, node)
        table = symtable.symtable(self.text, "app", "exec")
        self.tables = (table, next(c for c in table.get_children() if c.get_name() == "create_app"))

    @staticmethod
    def _bind(into: dict[str, ast.stmt], node: ast.stmt) -> None:
        if isinstance(node, ast.FunctionDef | ast.AsyncFunctionDef | ast.ClassDef):
            into[node.name] = node
        elif isinstance(node, ast.Assign | ast.AnnAssign):
            for t in node.targets if isinstance(node, ast.Assign) else [node.target]:
                if isinstance(t, ast.Name):
                    into[t.id] = node

    def _symbols(self, table: symtable.SymbolTable) -> tuple[set[str], set[str]]:
        used, free = set(), set()
        for s in table.get_symbols():
            if s.is_global() and s.is_referenced():
                used.add(s.get_name())
            if s.is_free():
                free.add(s.get_name())
        own = {s.get_name() for s in table.get_symbols() if s.is_local()}
        for child in table.get_children():
            more, closed = self._symbols(child)
            used |= more
            free |= closed - own
        return used, free

    def uses(self, name: str, nested: bool) -> set[str]:
        """Every name a definition uses, annotations, decorators and ``cast("…")`` included."""
        node = (self.nest if nested else self.top)[name]
        said: list[ast.AST] = []
        names: set[str] = set()
        if isinstance(node, ast.FunctionDef | ast.AsyncFunctionDef | ast.ClassDef):
            table = self.tables[1 if nested else 0]
            used, free = self._symbols(
                next(c for c in table.get_children() if c.get_name() == name)
            )
            names |= used | free
            said += node.decorator_list
            for inner in ast.walk(node):
                if isinstance(inner, ast.FunctionDef | ast.AsyncFunctionDef):
                    a = inner.args
                    said += [x.annotation for x in (*a.args, *a.kwonlyargs) if x.annotation]
                    said += [d for d in (*a.defaults, *a.kw_defaults) if d is not None]
                    said += [inner.returns] if inner.returns else []
                elif isinstance(inner, ast.AnnAssign):
                    said.append(inner.annotation)
                elif isinstance(inner, ast.Call) and getattr(inner.func, "id", "") == "cast":
                    first = inner.args[0]
                    if isinstance(first, ast.Constant) and isinstance(first.value, str):
                        said.append(ast.parse(first.value))
        else:
            said.append(node)
        for expression in said:
            names |= {n.id for n in ast.walk(expression) if isinstance(n, ast.Name)}
        return names - {name}

    def closure(self, roots: list[tuple[str, bool]]) -> set[tuple[str, bool]]:
        seen: set[tuple[str, bool]] = set()
        todo = list(roots)
        while todo:
            name, nested = todo.pop()
            if (name, nested) in seen:
                continue
            seen.add((name, nested))
            for used in self.uses(name, nested):
                if nested and used in self.nest:
                    todo.append((used, True))
                elif used in self.top:
                    todo.append((used, False))
        return seen

    def span(self, name: str, nested: bool) -> range:
        """The definition's lines, with the comments glued on top of it."""
        node = (self.nest if nested else self.top)[name]
        first = (getattr(node, "decorator_list", None) or [node])[0].lineno
        while self.lines[first - 2].lstrip().startswith("#"):
            first -= 1
        assert node.end_lineno is not None
        return range(first - 1, node.end_lineno)

    def source(self, names: list[tuple[str, bool]]) -> str:
        spans = sorted((self.span(*n) for n in names), key=lambda r: r.start)
        gap = "\n\n" if names and names[0][1] else "\n\n\n"
        return gap.join("\n".join(self.lines[i] for i in r) for r in spans)

    def importing(self, names: set[str]) -> str:
        return "\n".join(sorted({self.imports[n] for n in names if n in self.imports}))


def _families() -> dict[str, list[str]]:
    found: dict[str, list[str]] = defaultdict(list)
    for line in (ROOT / "tests/web/route_families.tsv").read_text("utf-8").splitlines():
        if not line.startswith("#"):
            family, _method, _path, function = line.split("\t")
            found[family].append(function)
    return found


def _add_import(text: str, line: str) -> str:
    """After the last of the module's own imports; ``ruff --fix`` puts it in its place."""
    imports = [n for n in ast.parse(text).body if isinstance(n, ast.Import | ast.ImportFrom)]
    lines = text.split("\n")
    end = imports[-1].end_lineno
    assert end is not None
    return "\n".join([*lines[:end], line, *lines[end:]])


def main(family: str) -> None:
    app = App()
    families = _families()
    every = {name for names in families.values() for name in names}
    users: dict[tuple[str, bool], set[str]] = defaultdict(set)
    for other, names in families.items():
        for found in app.closure([(n, True) for n in names if n in app.nest]):
            if found[0] not in every:
                users[found].add(other)
    for found in app.closure([(n, False) for n in SERVER if n in app.top]):
        users[found].add("server itself")
    taken: list[tuple[str, bool]] = []
    first = not (WEB / "routekit.py").exists()
    if first:
        nested, shared = [(n, True) for n in NESTED], [(n, False) for n in SHARED]
        needed = {u for n in (*nested, *shared) for u in app.uses(*n)}
        imports = app.importing(needed) + (
            "\nfrom collections.abc import Callable\nfrom dataclasses import dataclass"
            "\nfrom fastapi import FastAPI"
        )
        (WEB / "routekit.py").write_text(
            KIT.format(imports=imports, shared=app.source(shared), nested=app.source(nested)),
            encoding="utf-8",
        )
        taken += nested + shared
    routes = [(n, True) for n in families[family]]
    placed = {*NESTED, *SHARED, *SRA_INPUTS, "app"}
    own = [f for f, who in users.items() if who == {family} and f[0] not in placed]
    inputs = [(n, False) for n in SRA_INPUTS if family == "margin" and n in app.top]
    if inputs:
        ssi = WEB / "ssi.py"
        needed = {u for n in inputs for u in app.uses(*n)}
        text = ssi.read_text(encoding="utf-8")
        head, sep, rest = text.partition("from __future__ import annotations\n")
        added = f"\n{app.importing(needed)}\n"
        ssi.write_text(f"{head}{sep}{added}{rest}\n\n{app.source(inputs)}\n", encoding="utf-8")
        taken += inputs
    needed = {u for n in (*routes, *own) for u in app.uses(*n)}
    from_kit = sorted(needed & set(SHARED))
    kit = f"from schedule_forensics.web.routekit import {', '.join(['RouteKit', *from_kit])}"
    imports = f"{app.importing(needed - set(SHARED))}\nfrom fastapi import FastAPI\n{kit}"
    if inputs or family == "sra":
        wanted = sorted(needed & set(SRA_INPUTS))
        imports += f"\nfrom schedule_forensics.web.ssi import {', '.join(wanted)}"
    helpers = app.source([o for o in own if not o[1]])
    bindings = [f"    {n} = kit.{n.lstrip('_').lower()}" for n in NESTED if n in needed]
    (WEB / f"routes_{family}.py").write_text(
        ROUTES.format(
            about=ABOUT[family],
            family=family,
            imports=imports,
            helpers=helpers + "\n\n\n" if helpers else "",
            bindings="\n".join(bindings),
            routes=app.source([*routes, *(o for o in own if o[1])]),
        ),
        encoding="utf-8",
    )
    taken += routes + own
    gone = {i for t in taken for i in app.span(*t)}
    text = "\n".join(line for i, line in enumerate(app.lines) if i not in gone)
    text = _add_import(
        text, f"from schedule_forensics.web.routes_{family} import register_{family}"
    )
    if first:
        # what is left in app.py goes on using them; `ruff --fix` drops each when its last user goes
        left = ", ".join(("route_kit", *SHARED))
        text = _add_import(text, f"from schedule_forensics.web.routekit import {left}")
        bound = "".join(f"    {n} = kit.{n.lstrip('_').lower()}\n" for n in NESTED)
        mount = '    app.mount("/static"'
        assert text.count(mount) == 1
        text = text.replace(mount, f"    kit = route_kit(app)\n{bound}{mount}")
    end = "\n    return app\n"
    assert text.count(end) == 1
    text = text.replace(end, f"\n    register_{family}(app, kit)\n    return app\n")
    APP.write_text(text, encoding="utf-8")
    print(f"{family}: {len(routes)} routes, {len(own)} helpers of its own, {len(gone)} lines moved")
    print("  needs from the kit:", ", ".join(from_kit))


if __name__ == "__main__":
    main(sys.argv[1])
