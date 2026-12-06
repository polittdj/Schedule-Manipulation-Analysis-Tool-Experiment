"""LODESTAR runs on the Python its README promises — 3.10 — measured on a real 3.10 (ADR-0548).

``lodestar/README.md``, the three launchers and the archive's own ``__main__`` all say "Python 3.10
or newer". Before ADR-0548 nothing ran one: CI's ``test`` matrix runs 3.11 and 3.13, and the
archive's import scan (``test_lodestar_pyz.py``) judges "std-lib" by the interpreter running it —
so ``import tomllib`` (3.11+), ``datetime.UTC`` in a function body and any dynamic import passed
every check (an attack agent's finding during LODESTAR 2.4, pull request 738). This module runs
the SHIPPED file on a real CPython 3.10:

* **which Python** — the interpreter named IS a 3.10; one that is not would make every test here
  vacuous, so the fixture refuses it;
* **starts** — ``--version`` prints ``LODESTAR <version>``; under ``-I -S`` every member imports,
  from the archive, bringing in nothing but 3.10's std-lib;
* **every name** — each std-lib name any member reaches (function bodies included, which no import
  and no single run reaches) that THIS Python has, 3.10 has too — asked of the 3.10 itself, so no
  hand-typed list of 3.11+ names exists to rot. A GUARDED reach — ``getattr(x, "name",
  default)``, a ``try`` catching ``ImportError`` / ``AttributeError``, an ``if
  sys.version_info`` / ``hasattr`` branch — is a deliberate fallback and is not judged (the
  archive's ``__main__`` reads ``getattr(sys, "_stdlib_dir", None)``, a 3.11 name, on purpose);
* **the import scan** — judged against 3.10's own ``sys.stdlib_module_names``;
* **runs** — the end-to-end job (a workbook uploaded, a logic link added, the PowerPoint export,
  Quit with exit 0 and an empty stderr) on the 3.10.

Where the 3.10 comes from: ``LODESTAR_PYTHON310`` — CI's ``lodestar-py310`` job sets it from
``actions/setup-python``; an interpreter NAMED there that is missing or is not a 3.10 FAILS, never
skips — else ``python3.10`` on the PATH, else every test here SKIPS, and the CI job turns a skip
into a failure (the measured-box rule, ADR-0305). Locally: ``uv python install 3.10``, then
``LODESTAR_PYTHON310=$(uv python find 3.10) python -m pytest
tests/lodestar/test_lodestar_py310.py``.

Red first (2026-12-02, ADR-0548): on the pristine tree the archive (2.2.1) passed every check here
on CPython 3.10.20, and each check has a twin that breaks the archive one way and must go red by
name: a module-level ``import tomllib`` (the census and the scan name it; this interpreter's census
and scan pass it — the old blindness, kept visible), ``datetime.UTC`` / ``enum.StrEnum`` /
``typing.Self`` in a function body (named, though every member still imports on 3.10), and a
3.11-only BEHAVIOUR on the upload path (``date.fromisoformat("20270101")``: the import census and
the name check both pass it; only the run on 3.10 fails, while the same archive's run on this
interpreter passes).

Out of a Linux 3.10's reach — UNVERIFIED: names only Windows or macOS has (``winreg``,
``subprocess.CREATE_NO_WINDOW``, absent on every Linux Python, so neither side of the comparison
can judge them); and behaviour on the paths the end-to-end job does not take (the Compare slide,
the PDF and Excel exports, a restore), which are judged here by name and by import only.
"""

from __future__ import annotations

import ast
import http.client
import importlib.util
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path
from types import ModuleType

import pytest
import test_lodestar_pyz as pyz

from ast_reach import Names, guarded_nodes, module_path, reaches

#: The variable CI's ``lodestar-py310`` job sets to ``actions/setup-python``'s ``python-path``
#: (the name pull request 738's draft 3.10 replay reads too).
PY310_ENV = "LODESTAR_PYTHON310"
#: Asked of an interpreter: which of these dotted names exist there — a module, or an attribute
#: chain under the longest importable prefix.
_EXISTS = r"""
import importlib, json, sys
MISSING = object()
def exists(name):
    parts = name.split(".")
    for cut in range(len(parts), 0, -1):
        try:
            obj = importlib.import_module(".".join(parts[:cut]))
        except ImportError:
            continue
        for attr in parts[cut:]:
            obj = getattr(obj, attr, MISSING)
            if obj is MISSING:
                return False
        return True
    return False
print(json.dumps({name: exists(name) for name in json.load(sys.stdin)}))
"""
_STDLIB = "import json, sys; print(json.dumps(sorted(sys.stdlib_module_names)))"
#: What a member reaches with each mutation below (never called: only what is READ matters).
_FUNCTION_BODY_3_11 = (
    "\n\ndef _mutant_names():\n    import datetime, enum, typing\n"
    "    return datetime.UTC, enum.StrEnum, typing.Self\n"
)
_UPLOAD_PATH_3_11 = (
    "\n\n_mutant_post = _Handler.do_POST\n\n\ndef _mutant_do_post(self):\n"
    "    import datetime\n"
    '    datetime.date.fromisoformat("20270101")  # 3.11+ reads the basic format; 3.10 refuses\n'
    "    return _mutant_post(self)\n\n\n_Handler.do_POST = _mutant_do_post\n"
)


def _run(exe: str, code: str, stdin: str = "") -> str:
    proc = subprocess.run(
        [exe, "-I", "-S", "-c", code],
        input=stdin,
        capture_output=True,
        text=True,
        timeout=120,
        check=False,
    )
    assert proc.returncode == 0, f"{exe} failed: {proc.stderr[-2000:]}"
    return proc.stdout


@pytest.fixture(scope="module")
def py310() -> str:
    """A real CPython 3.10: the one ``LODESTAR_PYTHON310`` names (then it MUST be a 3.10 — a
    missing or wrong one fails, never skips), else ``python3.10`` on the PATH, else a skip."""
    named = os.environ.get(PY310_ENV)
    exe = named or shutil.which("python3.10")
    if not exe:
        pytest.skip(
            f"no Python 3.10 here: set {PY310_ENV} (CI's lodestar-py310 job does) or put "
            "python3.10 on the PATH (`uv python install 3.10`)"
        )
    assert shutil.which(exe), f"{PY310_ENV}={exe!r} names no runnable interpreter"
    version = _run(exe, "import sys; print(*sys.version_info[:3])").split()
    assert version[:2] == ["3", "10"], f"{exe} is Python {'.'.join(version)}, not a 3.10"
    return exe


@pytest.fixture
def tool() -> ModuleType:
    """The build tool, fresh per test (``test_lodestar_pyz.py``'s own fixture, by the same path)."""
    spec = importlib.util.spec_from_file_location("build_lodestar_under_test_310", pyz.TOOL)
    assert spec is not None and spec.loader is not None, f"no build tool at {pyz.TOOL}"
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _mutant(
    tool: ModuleType, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, member: str, extra: str
) -> Path:
    """The archive built by the REAL builder with ``extra`` appended to one member's source."""
    real = tool.members()
    source = tmp_path / "mutant_source.py"
    source.write_text(Path(real[member]).read_text(encoding="utf-8") + extra, encoding="utf-8")
    patched = {**real, member: source}
    monkeypatch.setattr(tool, "members", lambda: dict(sorted(patched.items())))
    out = tmp_path / "MUTANT.pyz"
    out.write_bytes(tool.build())
    return out


def _std_names_reached(members: dict[str, bytes]) -> dict[str, set[str]]:
    """``{std-lib dotted name: the members that reach it}`` — every name and attribute read and
    every import, anywhere in a member (resolved through imports and aliases by
    ``tests/ast_reach.py``), but never inside a guarded reach, and never through a name bound
    only there."""
    std = set(sys.stdlib_module_names)
    reached: dict[str, set[str]] = {}
    for member, data in sorted(members.items()):
        if not member.endswith(".py"):
            continue
        tree = ast.parse(data)
        skip = guarded_nodes(tree)
        dotted, is_package = module_path(member, "")
        names = Names(tree, dotted, is_package, guarded=False, ignore=skip)
        for path, _line in reaches(tree, names, skip):
            if path.split(".")[0] in std and "<" not in path and not path.endswith(".*"):
                reached.setdefault(path, set()).add(member)
    return reached


def _exists(exe: str, names: dict[str, set[str]]) -> dict[str, bool]:
    return dict(json.loads(_run(exe, _EXISTS, json.dumps(sorted(names)))))


def _names_problem(reached: dict[str, set[str]], py310: str) -> str | None:
    """``None`` when every reached name THIS Python has, the 3.10 has too; else each missing name
    with the members that reach it."""
    here, there = _exists(sys.executable, reached), _exists(py310, reached)
    missing = sorted(name for name in reached if here[name] and not there[name])
    if not missing:
        return None
    return "names Python 3.10 lacks: " + "; ".join(
        f"{name} (in {', '.join(sorted(reached[name]))})" for name in missing
    )


def _stdlib(exe: str) -> frozenset[str]:
    return frozenset(json.loads(_run(exe, _STDLIB)))


# ── the shipped archive, on a real 3.10 ───────────────────────────────────────────────────────


def test_the_interpreter_named_is_a_python_3_10(py310: str) -> None:
    """The fixture refuses anything else; this says so in the run's own list of passes."""
    assert _run(py310, "import sys; print(sys.version_info[:2])").strip() == "(3, 10)"


def test_the_archive_reports_its_version_on_python_3_10(py310: str, tmp_path: Path) -> None:
    from schedule_forensics.web.lodestar_shell import VERSION

    proc = subprocess.run(
        [py310, str(pyz.PYZ), "--version"],
        capture_output=True,
        text=True,
        timeout=60,
        cwd=tmp_path,
        env=pyz._clean_env(),
        stdin=subprocess.DEVNULL,
        check=False,
    )
    assert proc.returncode == 0, proc.stderr
    assert proc.stdout.strip() == f"LODESTAR {VERSION}"


def test_every_member_imports_on_python_3_10_from_the_archive_alone(
    py310: str, tmp_path: Path
) -> None:
    """Under ``python3.10 -I -S`` every module of the shipped file imports, from the file,
    bringing in no top-level name but 3.10's std-lib and ``schedule_forensics``."""
    assert pyz._census(pyz.PYZ, tmp_path, py310) == {
        "non_std": ["schedule_forensics"],
        "outside": [],
    }


def test_every_std_lib_name_the_archive_reaches_exists_on_python_3_10(py310: str) -> None:
    """Function bodies included — where an import census and an end-to-end run never look."""
    reached = _std_names_reached(pyz._contents(pyz.PYZ.read_bytes()))
    # guard the guard: an empty sweep is vacuously green — LODESTAR reads and writes zip packages
    # and serves HTTP, so a sweep that misses those reached nothing
    assert {"zipfile.ZipFile", "http.server.ThreadingHTTPServer"} <= set(reached), sorted(reached)
    problem = _names_problem(reached, py310)
    assert problem is None, problem


def test_the_import_scan_passes_against_python_3_10s_std_lib(py310: str) -> None:
    assert pyz._import_problems(pyz._contents(pyz.PYZ.read_bytes()), _stdlib(py310)) == []


def test_end_to_end_on_python_3_10(py310: str, tmp_path: Path) -> None:
    """The operator's whole job — upload, link, PowerPoint export, Quit — on the 3.10."""
    pyz._end_to_end(py310, pyz.PYZ, tmp_path)


def test_a_second_bind_on_a_running_lodestars_port_is_refused(py310: str, tmp_path: Path) -> None:
    """R-L1 (6), on the REAL platform (CI's windows-latest job runs this module): LODESTAR started
    from the archive, then a second socket — made the attacker's way, ``SO_REUSEADDR`` set — binds
    its address. On Windows that bind SUCCEEDED while LODESTAR set ``SO_REUSEADDR`` itself (another
    account's socket too, by Microsoft's table); LODESTAR now sets ``SO_EXCLUSIVEADDRUSE`` and not
    ``SO_REUSEADDR``, so it is REFUSED (``WSAEACCES``, or ``WSAEADDRINUSE``). On POSIX the same bind
    is refused whatever LODESTAR sets (``EADDRINUSE``): there this is the Linux control, not proof.
    No skip: the platform is a branch, not a reason to stop."""
    import errno
    import socket

    proc, port, _out, _err = pyz._launch(
        [py310, str(pyz.PYZ), "--no-browser", "--no-shortcut"], tmp_path
    )
    try:
        attacker = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        try:
            attacker.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            with pytest.raises(OSError) as refused:
                attacker.bind(("127.0.0.1", port))
        finally:
            attacker.close()
        if os.name == "nt":
            # Winsock's codes: WSAEACCES 10013 (the table's ACCESS), WSAEADDRINUSE 10048 (INUSE)
            assert refused.value.errno in (10013, 10048, errno.EACCES, errno.EADDRINUSE), refused
        else:
            assert refused.value.errno == errno.EADDRINUSE, refused
    finally:
        pyz._quit(port)
        try:
            proc.wait(timeout=30)
        finally:
            pyz._stop(proc)


# ── twins: each check, broken one way, red by name ────────────────────────────────────────────


def test_mutation_a_3_11_module_is_named_by_the_3_10_census_and_scan_and_passes_here(
    py310: str, tool: ModuleType, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """MUTATION: ``import tomllib`` at a member's module level. The 3.10 census fails naming it,
    the scan judged by 3.10's std-lib names it — and this interpreter's census and scan pass the
    same archive (the blindness ADR-0548 closed, kept visible)."""
    mutant = _mutant(tool, tmp_path, monkeypatch, pyz.ONEPAGER_MEMBER, "\n\nimport tomllib\n")
    with pytest.raises(AssertionError, match="No module named 'tomllib'"):
        pyz._census(mutant, tmp_path, py310)
    assert pyz._census(mutant, tmp_path) == {"non_std": ["schedule_forensics"], "outside": []}
    members = pyz._contents(mutant.read_bytes())
    expected = [f"{pyz.ONEPAGER_MEMBER} imports tomllib (not std-lib)"]
    assert pyz._import_problems(members, _stdlib(py310)) == expected
    assert pyz._import_problems(members) == []


def test_mutation_a_3_11_name_in_a_function_body_is_named_though_every_member_imports(
    py310: str, tool: ModuleType, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """MUTATION: ``datetime.UTC``, ``enum.StrEnum`` and ``typing.Self`` read in a function body that
    nothing calls. Every member still imports on 3.10 (the census cannot see a body); the name
    check names all three, with the member."""
    mutant = _mutant(tool, tmp_path, monkeypatch, pyz.ONEPAGER_MEMBER, _FUNCTION_BODY_3_11)
    assert pyz._census(mutant, tmp_path, py310) == {
        "non_std": ["schedule_forensics"],
        "outside": [],
    }
    problem = _names_problem(_std_names_reached(pyz._contents(mutant.read_bytes())), py310)
    for name in ("datetime.UTC", "enum.StrEnum", "typing.Self"):
        assert problem is not None and f"{name} (in {pyz.ONEPAGER_MEMBER})" in problem, problem


def test_mutation_a_3_11_behaviour_on_the_upload_path_fails_only_the_run_on_3_10(
    py310: str, tool: ModuleType, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """MUTATION: every POST first calls ``date.fromisoformat("20270101")`` — a name 3.10 has, with
    a format only 3.11+ reads. The import census and the name check pass it; on 3.10 the handler
    raises, so the server drops the upload unanswered — ``RemoteDisconnected``, the mutation's own
    fingerprint, and nothing broader: a 3.11 posing as 3.10 once "passed" a looser version of this
    twin by failing on an unrelated stderr line. The same archive's run on THIS interpreter passes
    (the mutant is otherwise healthy, so the 3.10 run is what caught it)."""
    member = "schedule_forensics/lodestar/server.py"
    mutant = _mutant(tool, tmp_path, monkeypatch, member, _UPLOAD_PATH_3_11)
    assert pyz._census(mutant, tmp_path, py310) == {
        "non_std": ["schedule_forensics"],
        "outside": [],
    }
    assert _names_problem(_std_names_reached(pyz._contents(mutant.read_bytes())), py310) is None
    here = tmp_path / "here"
    here.mkdir()
    pyz._end_to_end(sys.executable, mutant, here)
    there = tmp_path / "there"
    there.mkdir()
    with pytest.raises(http.client.RemoteDisconnected):
        pyz._end_to_end(py310, mutant, there)


#: A member that reaches 3.11+ names only the ways code reaches what may not exist, and its twin
#: that reaches the same names bare.
_GUARDED = (
    b"import sys\nfrom datetime import timezone\n"
    b"try:\n    from datetime import UTC\nexcept ImportError:\n    UTC = timezone.utc\n"
    b"if sys.version_info >= (3, 11):\n    import tomllib\n"
    b"Self = getattr(__import__('typing'), 'Self', None)\n"
    b"def stamp():\n    return UTC, Self\n"
)
_BARE = (
    b"import typing\nfrom datetime import UTC\nimport tomllib\n"
    b"def stamp():\n    return UTC, typing.Self, tomllib\n"
)


def test_a_guarded_reach_is_not_judged_and_its_bare_twin_is(py310: str) -> None:
    """The guarded member reaches nothing 3.10 lacks — its later ``UTC`` stands for the fallback,
    not for ``datetime.UTC``; the bare twin is named three times."""
    assert _names_problem(_std_names_reached({"g/guarded.py": _GUARDED}), py310) is None
    problem = _names_problem(_std_names_reached({"g/bare.py": _BARE}), py310)
    for name in ("datetime.UTC", "tomllib", "typing.Self"):
        assert problem is not None and f"{name} (in g/bare.py)" in problem, problem
