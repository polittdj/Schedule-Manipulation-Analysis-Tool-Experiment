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

Since LODESTAR 2.5 two more runs take the archive's real doors on both interpreters and require
the same answer (one input, one answer): a SCHEDULE read, mapped and exported to PowerPoint and
Excel, and the committed reference conversion of Large Test File 2 read (E-20-F1, lead rulings
R-89 / R-177; a PowerPoint or workbook compared by its members' bytes, never its zip bytes, which
two zlib builds may deflate differently); and every record door handed a JSON nested past any
record or a string that never ends — a restore from a PowerPoint's record and from its alt text, a
PDF attachment, a studio call (R-110 D1 / D2, ATTACK-R A-1: before, 3.10 answered "not JSON" or
HTTP 500 where 3.13 restored).

Since LODESTAR 2.10.1 (ADR-0584) ``LODESTAR.bat`` is run too, by the real ``cmd.exe`` of CI's
windows-latest job, with a real Python and with programs that are only named python: it took the
Microsoft Store's stand-in for a Python, and never said what to do.

Out of a Linux 3.10's reach — UNVERIFIED: names only Windows or macOS has (``winreg``,
``subprocess.CREATE_NO_WINDOW``, absent on every Linux Python, so neither side of the comparison
can judge them); and behaviour on the paths none of these runs takes, which are judged here by
name and by import only. (Until LODESTAR 2.10 those were the Compare slide and the PDF export too:
a chosen timeline is now drawn on both slides and in both exports on the 3.10.)
"""

from __future__ import annotations

import ast
import importlib.util
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path
from types import ModuleType

import pytest
import test_lodestar_pyz as pyz
from lodestar_probe import multipart, request

from ast_reach import Names, guarded_nodes, module_path, reaches
from schedule_forensics.reports.pptx_read import read_pptx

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


#: A program that is named ``python.exe`` or ``py.exe`` and is none. What it plays is in a variable,
#: ``LS_FAKE_PYTHON`` / ``LS_FAKE_PY``: ``store`` (the stand-in Windows ships: its sentence, and an
#: end code that is not 0), ``none`` (the launcher ``py`` where no Python is left), or the path of a
#: real Python, which then runs. Compiled on the spot: no program is kept in the repository.
_FAKE = r"""using System; using System.Diagnostics; using System.IO; using System.Text;
public static class Fake {
  public static int Main(string[] a) {
    string me = Path.GetFileNameWithoutExtension(Environment.GetCommandLineArgs()[0]);
    string role = Environment.GetEnvironmentVariable("LS_FAKE_" + me.ToUpperInvariant());
    if (role == "store") {
      Console.Error.WriteLine("Python was not found; run without arguments to install from the "
        + "Microsoft Store (" + String.Join(" ", a) + ")");
      return 9009;
    }
    if (role == "none") { Console.Error.WriteLine("No suitable Python runtime found"); return 103; }
    StringBuilder line = new StringBuilder();
    foreach (string x in a) if (x != "-3") line.Append("\"" + x + "\" ");
    ProcessStartInfo go = new ProcessStartInfo(role, line.ToString());
    go.UseShellExecute = false;
    using (Process p = Process.Start(go)) { p.WaitForExit(); return p.ExitCode; }
  }
}
"""


def _fakes(tmp_path: Path, system: Path) -> tuple[Path, Path]:
    """``(the folder of a python.exe, of a py.exe)`` that are :data:`_FAKE`."""
    source = tmp_path / "fake.cs"
    source.write_text(_FAKE, encoding="utf-8")
    python, py = tmp_path / "python" / "python.exe", tmp_path / "py" / "py.exe"
    for exe in (python, py):
        exe.parent.mkdir()
    # Windows PowerShell's own modules, not those a PowerShell 7 parent names
    env = {k: v for k, v in os.environ.items() if k.upper() != "PSMODULEPATH"}
    got = subprocess.run(
        [str(system / "WindowsPowerShell" / "v1.0" / "powershell.exe"), "-NoProfile",
         "-NonInteractive", "-Command",
         f"Add-Type -TypeDefinition (Get-Content -Raw '{source}') -OutputAssembly '{python}' "
         "-OutputType ConsoleApplication"],
        env=env, capture_output=True, text=True, timeout=120, check=False,
    )  # fmt: skip
    assert python.is_file(), (got.stdout, got.stderr)
    shutil.copy(python, py)
    return python.parent, py.parent


def test_lodestar_bat_starts_only_a_python_that_runs(py310: str, tmp_path: Path) -> None:
    """The shipped ``LODESTAR.bat`` under the real ``cmd.exe``, on every kind of computer: it starts
    LODESTAR wherever a Python runs, and says what to do where none does — never "start" the
    Microsoft Store's stand-in. No skip: elsewhere the file is only read, by
    ``test_lodestar_pyz.py`` (the platform is a branch, as above)."""
    from schedule_forensics.web.lodestar_shell import VERSION

    if os.name != "nt":
        return
    system = Path(os.environ["SYSTEMROOT"]) / "System32"
    python, py = _fakes(tmp_path, system)
    real = Path(py310).parent
    shim = tmp_path / "shim"  # pyenv's python is a .bat file
    shim.mkdir()
    (shim / "python.bat").write_bytes(f'@echo off\r\n"{py310}" %*\r\n'.encode())
    home = tmp_path / "a folder with spaces"
    home.mkdir()
    for name in ("LODESTAR.bat", "LODESTAR.pyz"):
        shutil.copy(pyz.SHIPPED / name, home / name)
    starts = {
        "a good python": ([real], "", ""),
        "a good py": ([py], "", py310),
        "the stand-in first, and a good py": ([python, py], "store", py310),
        "a py without a Python, and a good python": ([py, real], "", "none"),
        "a python that is a .bat file": ([shim], "", ""),
        "a good python, and PYTHONINSPECT set": ([real], "", ""),
    }
    refused = {
        "nothing at all": ([], "", ""),
        "the stand-in": ([python], "store", ""),
        "a py without a Python, and the stand-in": ([py, python], "store", "none"),
    }
    own = Path(os.environ.get("LOCALAPPDATA", "")) / "Microsoft" / "WindowsApps"
    if os.path.lexists(own / "python.exe"):  # this computer's real stand-in, where it has one
        refused["Windows's own stand-in"] = ([own], "", "")
    wrong = {}
    for case, (folders, as_python, as_py) in {**starts, **refused}.items():
        env = {
            **os.environ,
            "PATH": os.pathsep.join(map(str, [*folders, system])),
            "LS_FAKE_PYTHON": as_python,
            "LS_FAKE_PY": as_py,
        }
        if "PYTHONINSPECT" in case:  # a Python so set does not end when it is told to
            env["PYTHONINSPECT"] = "1"
        got = subprocess.run(
            [str(system / "cmd.exe"), "/d", "/c", str(home / "LODESTAR.bat"), "--version"],
            env=env, stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=120,
            check=False,
        )  # fmt: skip
        said = got.stdout + got.stderr
        started = f"LODESTAR {VERSION}" in said
        told = all(w in said for w in pyz.BAT_SAYS)
        handed_over = "run without arguments" in said  # the stand-in was given LODESTAR to run
        if (started, told, handed_over) != (case in starts, case in refused, False):
            wrong[case] = (got.returncode, said)
    assert wrong == {}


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
    raises, so the server drops the upload unanswered — a dropped connection, the mutation's own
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
    # lead note: was ``http.client.RemoteDisconnected``, which is a ``ConnectionResetError``. A
    # server that closes with the upload unread sends a reset, and macOS then raises the parent (CI
    # job 158791901045). The healthy archive raises neither (``test_end_to_end_on_python_3_10``).
    with pytest.raises(ConnectionResetError):
        pyz._end_to_end(py310, mutant, there)


# ── a SCHEDULE on the floor (stage E's E-20-F1, lead ruling R-89) ─────────────────────────────

#: The synthetic schedule of the page tests (``schedule_page.schedule``: calendars, an elapsed
#: duration, the five marks, a left-out task) with ONE duration on task 1 — so a duration extra
#: (``std:Duration``) is drawn and exported too.
_GOLDEN = pyz.ROOT / "tests" / "fixtures" / "golden" / "fuse_ltf" / "Large_Test_File2.mspdi.xml.gz"
#: What every schedule request carries (the POST gate of ADR-0539 asks for one of the two).
_SAME = [("Sec-Fetch-Site", "same-origin")]


def _schedule_run(python: str, archive: Path, work: Path) -> dict[str, str]:
    """A SCHEDULE through the real doors of a real LODESTAR started from ``archive`` on
    ``python``: the synthetic schedule uploaded, its fields chosen by the page's own form (swimlane,
    include flag, Phase, Duration), then the page's state, the PowerPoint and the workbook; and the
    committed reference conversion of Large Test File 2 (2,125 task rows) uploaded and read. What it
    answers, as digests of the bytes — the same requests on two interpreters must give the same
    bytes (R-94: one input, one answer)."""
    import gzip
    import hashlib
    import io
    import zipfile
    from urllib.parse import urlencode

    import schedule_page as sp

    def sha(body: bytes) -> str:
        # a PowerPoint or a workbook is compared by its MEMBERS — each name and its decompressed
        # bytes — never by the zip's own bytes: two interpreters may link two zlib builds whose
        # deflate output differs for the same member (ATTACK-R P9; CI's macOS / Windows runners)
        if body[:4] == b"PK\x03\x04":
            with zipfile.ZipFile(io.BytesIO(body)) as z:
                members = [
                    [i.filename, hashlib.sha256(z.read(i)).hexdigest()] for i in z.infolist()
                ]
            return "zip " + hashlib.sha256(json.dumps(members).encode()).hexdigest()
        return hashlib.sha256(body).hexdigest()

    def drop(name: str, data: bytes) -> int:
        body, ctype = multipart({}, name, data)
        return request(
            port,
            "POST",
            "/onepager/upload",
            body=body,
            headers=[("Content-Type", ctype), *_SAME],
            timeout=120,
        ).status

    def press(path: str, fields: dict[str, str]) -> int:
        return request(
            port,
            "POST",
            path,
            body=urlencode(fields).encode(),
            headers=[("Content-Type", "application/x-www-form-urlencoded"), *_SAME],
        ).status

    xml = sp.schedule().replace(
        b"<Name>Design</Name>", b"<Name>Design</Name><Duration>PT76H0M0S</Duration>", 1
    )
    proc, port, _out, err = pyz._launch(
        [python, str(archive), "--no-browser", "--no-shortcut"], work
    )
    got: dict[str, str] = {}
    try:
        got["drop"] = str(drop("Schedule.xml", xml))
        got["map"] = str(
            press("/onepager/mapping", {"slot": "list", "lane": sp.LANE, "include": sp.FLAG})
        )
        for key in (sp.PHASE, "std:Duration"):
            press("/onepager/mapping", {"slot": "list", "add": key})
        for path in ("/api/state?page=timeline", "/export/pptx/onepager", "/export/xlsx/onepager"):
            reply = request(port, "GET", path, timeout=120)
            got[path] = f"{reply.status} {sha(reply.body)}"
        got["golden"] = str(drop("Large_Test_File2.xml", gzip.decompress(_GOLDEN.read_bytes())))
        state = request(port, "GET", "/api/state?page=timeline", timeout=120)
        said = re.search(r"is a schedule of ([0-9,]+) tasks", state.text)
        got["golden read"] = said.group(1) if said else state.text[:300]
        got["golden state"] = f"{state.status} {sha(state.body)}"
        bye = pyz._quit(port)
        assert bye is None or bye.status == 200
        proc.wait(timeout=30)
    finally:
        pyz._stop(proc)
    got["stderr"] = err.read_text(errors="replace")
    return got


def test_a_schedule_is_read_and_exported_alike_on_python_3_10(py310: str, tmp_path: Path) -> None:
    """E-20-F1: a SCHEDULE — not only an Excel list — through the shipped archive on the 3.10,
    against the same archive on THIS interpreter (the oracle: the same requests, another Python).
    Every answer is a success and every byte is the same."""
    here, there = tmp_path / "here", tmp_path / "there"
    here.mkdir()
    there.mkdir()
    mine = _schedule_run(sys.executable, pyz.PYZ, here)
    # 2,125 <Task> rows in the file (a byte count of the gz member; Unique ID 0 among them)
    assert mine["drop"] == "303" and mine["golden read"] == "2,125", mine
    assert all(v.startswith("200 ") for k, v in mine.items() if k.startswith(("/", "golden s"))), (
        mine
    )
    assert _schedule_run(py310, pyz.PYZ, there) == mine


# ── a chosen timeline on the floor (LODESTAR 2.10) ────────────────────────────────────────────


def _timescale_run(python: str, archive: Path, work: Path) -> dict[str, list[str]]:
    """The example list and the example pair in a real LODESTAR started from ``archive`` on
    ``python``, a timeline chosen on each by its own form: the words of the rows in every one of
    the four exports, and what is said on standard error."""
    from urllib.parse import urlencode

    def press(path: str, fields: dict[str, str]) -> int:
        return request(
            port,
            "POST",
            path,
            body=urlencode(fields).encode(),
            headers=[("Content-Type", "application/x-www-form-urlencoded"), *_SAME],
        ).status

    proc, port, _out, err = pyz._launch(
        [python, str(archive), "--no-browser", "--no-shortcut"], work
    )
    got: dict[str, list[str]] = {}
    try:
        for page, export in (("onepager", "onepager"), ("onepager-compare", "onepager-compare")):
            assert press(f"/{page}/example", {}) == 303
            chosen = {"row1": "years:long", "row2": "quarters:short", "row3": "months:short"}
            assert press(f"/{page}/timescale", {**chosen, "years": "fiscal"}) == 303
            for kind in ("pptx", "pdf"):
                reply = request(port, "GET", f"/export/{kind}/{export}", timeout=120)
                assert reply.status == 200, (page, kind, reply.status)
                got[f"{page} {kind}"] = _row_labels(reply.body)
        bye = pyz._quit(port)
        assert bye is None or bye.status == 200
        proc.wait(timeout=30)
    finally:
        pyz._stop(proc)
    got["stderr"] = err.read_text(errors="replace").splitlines()
    return got


def _row_labels(data: bytes) -> list[str]:
    """Every label of the chosen rows in a PowerPoint or a PDF, by the name of its shape."""
    import io
    import zipfile
    import zlib

    if data[:4] == b"PK\x03\x04":
        with zipfile.ZipFile(io.BytesIO(data)) as z:
            text = z.read("ppt/slides/slide1.xml").decode("utf-8")
        return re.findall(r'name="Timescale \w+ label: ([^"]*)"', text)
    pages = b""
    for found in re.finditer(rb"stream\n", data):
        try:
            pages += zlib.decompressobj().decompress(data[found.end() :])
        except zlib.error:
            continue
    return re.findall(r"% Timescale \w+ label: (.*)", pages.decode("latin-1"))


def test_a_chosen_timeline_is_drawn_on_python_3_10_on_both_slides_and_both_exports(
    py310: str, tmp_path: Path
) -> None:
    """Fiscal years, quarters and months from the shipped archive on the 3.10: the example's
    October 2026 to March 2028, typed. The PowerPoint and the PDF of both slides say the same."""
    months = "Oct Nov Dec Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec Jan Feb Mar"
    want = ["FY2027", "FY2028", *["Q1", "Q2", "Q3", "Q4", "Q1", "Q2"], *months.split()]
    got = _timescale_run(py310, pyz.PYZ, tmp_path)
    assert got.pop("stderr") == []
    assert set(got) == {
        f"{page} {kind}" for page in ("onepager", "onepager-compare") for kind in ("pptx", "pdf")
    }
    for where, labels in got.items():
        assert labels == want, where


# ── one JSON, one answer: a nesting bound before any parser recurses (R-110 D1 / D2) ──────────


def _nested(n: int) -> str:
    return "[" * n + "]" * n


def _pdf_attaching(body: bytes) -> bytes:
    """The smallest PDF a restore reads an attachment from: one ``/Type /EmbeddedFile`` stream."""
    return (
        b"%PDF-1.4\n1 0 obj\n<< /Type /EmbeddedFile /Length "
        + str(len(body)).encode()
        + b" >>\nstream\n"
        + body
        + b"\nendstream\nendobj\ntrailer\n<< >>\n%%EOF\n"
    )


def _with_alt_text(deck: bytes, extra: bytes) -> bytes:
    """``deck`` with ``extra`` put at the head of its first item's alt-text record (XML-escaped)."""
    import io
    import zipfile

    out = io.BytesIO()
    with zipfile.ZipFile(io.BytesIO(deck)) as src, zipfile.ZipFile(out, "w") as dst:
        for info in src.infolist():
            blob = src.read(info.filename)
            if info.filename == "ppt/slides/slide1.xml":
                head = b'descr="LODESTAR item: {'
                assert head in blob
                blob = blob.replace(head, head + extra.replace(b'"', b"&quot;") + b",", 1)
            dst.writestr(info.filename, blob, zipfile.ZIP_DEFLATED)
    return out.getvalue()


def _with_record_text(deck: bytes, text: str) -> bytes:
    """``deck`` with its custom XML record's text replaced by ``text`` (XML-escaped)."""
    import io
    import zipfile

    esc = text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").encode()
    out = io.BytesIO()
    with zipfile.ZipFile(io.BytesIO(deck)) as src, zipfile.ZipFile(out, "w") as dst:
        for info in src.infolist():
            blob = src.read(info.filename)
            if info.filename.startswith("customXml/item") and b"urn:lodestar:session" in blob:
                blob = re.sub(
                    rb"(<lodestar\b[^>]*>).*(</lodestar>)",
                    lambda m: m.group(1) + esc + m.group(2),
                    blob,
                    flags=re.S,
                )
            dst.writestr(info.filename, blob, zipfile.ZIP_DEFLATED)
    return out.getvalue()


def _deep_run(python: str, archive: Path, work: Path) -> dict[str, str]:
    """The record doors of a real LODESTAR started from ``archive`` on ``python``, each handed a
    JSON nested past any record, or a 200 KB string that never ends: a real Timeline export's
    record given a 1,100-deep value (W10); the same deck with no record and a 3,000-deep alt text,
    and with its record kept (W11); a studio call's body 3,000 deep (W12); a PDF attachment 1,100
    and 3,000 deep (W14); and the unterminated strings at the record, the call and the PDF (W15a,
    ATTACK-R A-1: each must answer within 20 s — v1's scan held the one lock past any answer).
    What each answers: its status and the sentence the page is given."""
    import schedule_page as sp
    from lodestar_probe import ROWS, twin_xlsx

    def restore(name: str, data: bytes) -> str:
        body, ctype = multipart({}, name, data)
        reply = request(
            port,
            "POST",
            "/onepager/restore/upload",
            body=body,
            headers=[("Content-Type", ctype), ("Accept", "application/json"), *_SAME],
            timeout=20,
        )
        if reply.status == 200:
            return f"200 {json.loads(reply.body)['toast']['text']}"
        return f"{reply.status} {reply.text[:120]}"

    def call(body: bytes) -> str:
        reply = request(
            port,
            "POST",
            "/api/title",
            body=body,
            headers=[("Content-Type", "application/json"), *_SAME],
            timeout=20,
        )
        return f"{reply.status} {reply.text[:120]}"

    proc, port, _out, err = pyz._launch(
        [python, str(archive), "--no-browser", "--no-shortcut"], work
    )
    got: dict[str, str] = {}
    try:
        body, ctype = multipart({}, "list.xlsx", twin_xlsx(ROWS, omit_blank=True))
        loaded = request(
            port,
            "POST",
            "/onepager/upload",
            body=body,
            headers=[("Content-Type", ctype), *_SAME],
        )
        assert loaded.status == 303
        deck = request(port, "GET", "/export/pptx/onepager", timeout=60).body
        record = json.loads(read_pptx(deck).payload or b"{}")
        assert record["lodestar"]["page"] == "timeline"
        text = json.dumps(record)
        deep = text[:-2] + ', "deep": ' + _nested(1100) + "}}"
        got["W10 record 1,100 deep"] = restore("deep.pptx", _with_record_text(deck, deep))
        alt = b'"deep": ' + _nested(3000).encode()
        got["W11 alt text 3,000 deep"] = restore(
            "alt.pptx", _with_alt_text(sp.without_record(deck), alt)
        )
        got["W11 alt text 3,000 deep, record kept"] = restore("alt.pptx", _with_alt_text(deck, alt))
        got["W12 call 3,000 deep"] = call(
            ('{"page": "timeline", "title": ' + _nested(3000) + "}").encode()
        )
        for n in (1100, 3000):
            pdf = _pdf_attaching(('{"lodestar": ' + _nested(n) + "}").encode())
            got[f"W14 PDF attachment {n:,} deep"] = restore("deep.pdf", pdf)
        endless = '{"lodestar": {"x": "' + '\\"' * 100_000
        got["W15a record 200 KB unterminated"] = restore("q.pptx", _with_record_text(deck, endless))
        got["W15a call 60 KB unterminated"] = call(('{"title": "' + '\\"' * 30_000).encode())
        got["W15a PDF unterminated"] = restore("q.pdf", _pdf_attaching(endless.encode()))
        bye = pyz._quit(port)
        assert bye is None or bye.status == 200
        proc.wait(timeout=30)
    finally:
        pyz._stop(proc)
    got["stderr"] = err.read_text(errors="replace")
    return got


@pytest.fixture(scope="module")
def deep_runs(py310: str, tmp_path_factory: pytest.TempPathFactory) -> tuple[dict[str, str], ...]:
    """:func:`_deep_run` on THIS interpreter and on the 3.10, once for the module."""
    here, there = tmp_path_factory.mktemp("deep_here"), tmp_path_factory.mktemp("deep_there")
    return _deep_run(sys.executable, pyz.PYZ, here), _deep_run(py310, pyz.PYZ, there)


#: What each door answers — typed from DESIGN-R-v2 §5 and the restore's own sentences (default
#: words, the operator's to change); measured on f197e16: 3.13 restored W10, W11's deep item and
#: read W12's call to its end, while 3.10 said "the record is not JSON" (false) and answered W11,
#: W12 and W14 with HTTP 500.
_DEEP_ANSWERS = {
    "W10 record 1,100 deep": (
        "200 Nothing restored from deep.pptx: the record is nested deeper than any LODESTAR record."
    ),
    "W12 call 3,000 deep": '400 {"error": "the request body is not JSON"}',
    "W15a record 200 KB unterminated": "200 Nothing restored from q.pptx: the record is not JSON.",
    "W15a call 60 KB unterminated": '400 {"error": "the request body is not JSON"}',
}
#: A PDF attachment that is no record is passed over: the file then carries none.
_NO_RECORD = "200 That file carries no slide record"


@pytest.mark.parametrize("door", ["W10 record 1,100 deep", "W12 call 3,000 deep"])
def test_w10_w12_a_record_or_a_call_nested_past_the_bound_is_one_answer_on_3_10_and_here(
    deep_runs: tuple[dict[str, str], dict[str, str]], door: str
) -> None:
    mine, there = deep_runs
    assert mine[door] == there[door] == _DEEP_ANSWERS[door], (mine[door], there[door])


@pytest.mark.parametrize(
    "door", ["W11 alt text 3,000 deep", "W11 alt text 3,000 deep, record kept"]
)
def test_w11_an_alt_text_nested_past_the_bound_is_skipped_and_counted_on_3_10_and_here(
    deep_runs: tuple[dict[str, str], dict[str, str]], door: str
) -> None:
    """The deep item is not a record: the deck restores the other items (three of four, when the
    record is gone and the slide is read from its alt text; four, from the record kept) — never an
    HTTP 500. (``read_pptx`` counts the skipped one in a note the restore's sentence does not
    carry: so it was before this change, for any alt text that is not a record.)"""
    mine, there = deep_runs
    assert mine[door] == there[door], (mine[door], there[door])
    assert mine[door].startswith("200 Restored the Timeline slide from list.xlsx: "), mine[door]
    assert ("4 item(s)" if "kept" in door else "3 item(s)") in mine[door], mine[door]


@pytest.mark.parametrize("door", ["W14 PDF attachment 1,100 deep", "W14 PDF attachment 3,000 deep"])
def test_w14_a_pdf_attachment_nested_past_the_bound_is_no_record_on_3_10_and_here(
    deep_runs: tuple[dict[str, str], dict[str, str]], door: str
) -> None:
    mine, there = deep_runs
    assert mine[door] == there[door], (mine[door], there[door])
    assert mine[door].startswith(_NO_RECORD), mine[door]


@pytest.mark.parametrize(
    "door",
    ["W15a record 200 KB unterminated", "W15a call 60 KB unterminated", "W15a PDF unterminated"],
)
def test_w15a_a_string_that_never_ends_is_answered_at_every_door_on_3_10_and_here(
    deep_runs: tuple[dict[str, str], dict[str, str]], door: str
) -> None:
    """ATTACK-R A-1: the scan is linear — each door answered within its 20 s timeout (v1's
    quadratic scan answered none of them, and held the lock)."""
    mine, there = deep_runs
    assert mine[door] == there[door], (mine[door], there[door])
    assert mine[door] == _DEEP_ANSWERS.get(door, mine[door])
    if "PDF" in door:
        assert mine[door].startswith(_NO_RECORD), mine[door]


def test_the_deep_runs_wrote_nothing_to_stderr(
    deep_runs: tuple[dict[str, str], dict[str, str]],
) -> None:
    """LAW 1 and R-94: no traceback, no echoed input, on either interpreter."""
    mine, there = deep_runs
    assert mine["stderr"] == there["stderr"] == "", (mine["stderr"][-500:], there["stderr"][-500:])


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


#: E-20's mutant M2, kept: the READER calls ``date.fromisoformat("20270101")`` (3.11+ reads the
#: basic format; 3.10 raises) — every import and name check passes it; only a schedule read on 3.10
#: fails.
_READ_PATH_3_11 = (
    '\n\n_mutant_read = read_mspdi\n\n\ndef read_mspdi(data, source=""):\n'
    "    import datetime\n"
    '    datetime.date.fromisoformat("20270101")\n'
    "    return _mutant_read(data, source)\n"
)


def test_mutation_a_3_11_behaviour_in_the_reader_fails_the_schedule_run_on_3_10(
    py310: str, tool: ModuleType, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """MUTATION (E-20's M2, which 50 tests let through): the reader uses a 3.11-only behaviour.
    The schedule run on this interpreter is untouched; on 3.10 it answers differently — so
    :func:`test_a_schedule_is_read_and_exported_alike_on_python_3_10` goes red by name."""
    mutant = _mutant(
        tool, tmp_path, monkeypatch, "schedule_forensics/reports/schedule_read.py", _READ_PATH_3_11
    )
    here, there = tmp_path / "here", tmp_path / "there"
    here.mkdir()
    there.mkdir()
    mine = _schedule_run(sys.executable, mutant, here)
    assert mine["drop"] == "303" and mine["golden read"] == "2,125", mine
    assert _schedule_run(py310, mutant, there) != mine


def test_a_guarded_reach_is_not_judged_and_its_bare_twin_is(py310: str) -> None:
    """The guarded member reaches nothing 3.10 lacks — its later ``UTC`` stands for the fallback,
    not for ``datetime.UTC``; the bare twin is named three times."""
    assert _names_problem(_std_names_reached({"g/guarded.py": _GUARDED}), py310) is None
    problem = _names_problem(_std_names_reached({"g/bare.py": _BARE}), py310)
    for name in ("datetime.UTC", "tomllib", "typing.Self"):
        assert problem is not None and f"{name} (in g/bare.py)" in problem, problem
