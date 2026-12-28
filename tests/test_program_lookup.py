"""ADR-0561 — a program the tool runs is taken only from a folder named by an ABSOLUTE path.

Measured on ``main`` @ ``5b907599`` before the fix: with ``PATH`` holding ``.``, an empty entry
(leading, middle or trailing — POSIX reads each as the working folder) or a relative folder — or
``PATH=""``, which ``subprocess`` itself reads as the working folder — a stand-in ``ollama``,
``nvidia-smi``, ``pkill``, ``sysctl``, ``vm_stat`` and ``gio`` planted in the folder the tool was
started from were each FOUND and RUN by the tool's own code, and the planted ``nvidia-smi``'s GPU
name reached the system read-out. A relative ``LOCALAPPDATA`` / ``ProgramFiles`` handed Ollama's
install-folder scan a planted ``ollama.exe`` the same way, and a real program that is a
``#!/usr/bin/env sh`` wrapper ran a ``sh`` planted there through the ``PATH`` it inherited.

Each stand-in appends a line to a marker file when it runs, so "RUN" and "never RUN" are observed,
not inferred — the planted ones to one file, the real ones (in an absolute folder) to another, so a
fix that stopped running the program at all is caught too. The product tests use only names that
exist on ``main``, so there they fail by ASSERTION — except the Windows install-folder test, whose
``_WINDOWS`` seam does not exist there (it fails on the missing attribute); the helper's own tests
import it inside the test. POSIX ``PATH`` semantics are executed; Windows is simulated
(UNVERIFIED by execution, ADR-0561).
"""

from __future__ import annotations

import ast
import os
import re
import sys
import textwrap
from pathlib import Path
from types import SimpleNamespace

import pytest

from schedule_forensics.ai import ollama_process as op
from schedule_forensics.lodestar import shortcut as sc
from schedule_forensics.web import system as sy

POSIX_ONLY = pytest.mark.skipif(
    os.name == "nt", reason="POSIX PATH semantics (a planted shell script); Windows is simulated"
)
PROGRAMS = ("ollama", "nvidia-smi", "pkill", "sysctl", "vm_stat", "gio")
SEP = os.pathsep
SRC = Path(__file__).resolve().parents[1] / "src" / "schedule_forensics"
REAL_CANDIDATE_PATHS = op._candidate_paths


def _stand_in(path: Path, marker: Path, name: str, gpu: str = "PLANTED-GPU") -> Path:
    """An executable that records that it was RUN (and answers like the real one would)."""
    path.parent.mkdir(parents=True, exist_ok=True)
    body = f"#!/bin/sh\necho 'RUN {name}' >> '{marker}'\n"
    if name.startswith("nvidia-smi"):
        body += f"echo '{gpu}, 5, 1, 2, 3'\n"
    if name == "sysctl":
        body += "echo 1073741824\n"
    path.write_text(body, encoding="utf-8")
    path.chmod(0o755)
    return path


def _inside(found: str | None, work: Path) -> bool:
    """Whether a lookup's answer is (or would be read as) a program in the working folder."""
    if found is None:
        return False
    return not os.path.isabs(found) or Path(found).resolve().is_relative_to(work.resolve())


def _ran(marker: Path) -> list[str]:
    return marker.read_text(encoding="utf-8").splitlines()


def _launcher(tmp: Path) -> op.OllamaLauncher:
    """The product's Ollama lifecycle, hermetic: no endpoint, no unload, no model list."""
    return op.OllamaLauncher(
        prober=lambda endpoint: False,
        start_timeout=0.05,
        marker_dir=str(tmp / "markers"),
        unloader=lambda endpoint, only: 0,
        ps_reader=lambda endpoint, timeout: [],
    )


@pytest.fixture
def planted(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> SimpleNamespace:
    """Every program planted in the working folder AND in a relative folder ``rel`` under it
    (recording to ``ran.log``); the same programs in an absolute folder ``real`` that is NOT on
    ``PATH`` unless a test puts it there (recording to ``real.log``); the tool started from the
    working folder; an absolute ``empty`` folder that holds nothing."""
    work, empty, real = tmp_path / "work", tmp_path / "empty", tmp_path / "real"
    marker, real_marker = tmp_path / "ran.log", tmp_path / "real.log"
    empty.mkdir()
    marker.write_text("", encoding="utf-8")
    real_marker.write_text("", encoding="utf-8")
    for name in PROGRAMS:
        for folder in (work, work / "rel"):
            _stand_in(folder / name, marker, name)
        _stand_in(real / name, real_marker, name, gpu="REAL-GPU")
    monkeypatch.chdir(work)
    monkeypatch.setattr(op, "_candidate_paths", list)  # hermetic: no machine's real install
    return SimpleNamespace(
        work=work, marker=marker, empty=empty, real=real, real_marker=real_marker, tmp=tmp_path
    )


#: Every shape of ``PATH`` that names the working folder (each beside an absolute folder that
#: holds nothing), and ``PATH=""``.
SHAPES = {
    "dot-first": ".{s}{e}",
    "empty-first": "{s}{e}",
    "empty-last": "{e}{s}",
    "empty-middle": "{e}{s}{s}{e}",
    "relative-folder": "rel{s}{e}",
    # PATH="" names no folder for ``shutil.which``, but ``subprocess`` reads it as the working
    # folder: measured, a bare ``sysctl`` / ``pkill`` planted there was RUN (ADR-0561)
    "path-empty": "",
}


@pytest.fixture(params=sorted(SHAPES))
def bad_path(
    request: pytest.FixtureRequest, planted: SimpleNamespace, monkeypatch: pytest.MonkeyPatch
) -> SimpleNamespace:
    monkeypatch.setenv("PATH", SHAPES[request.param].format(s=SEP, e=planted.empty))
    return planted


@POSIX_ONLY
def test_ollama_is_never_taken_from_the_working_folder(bad_path: SimpleNamespace) -> None:
    found = op.find_ollama_executable()
    assert not _inside(found, bad_path.work), found


@POSIX_ONLY
def test_starting_and_stopping_ollama_runs_no_planted_program(bad_path: SimpleNamespace) -> None:
    """The product's own path — enable the backend (``ollama serve``), then quit (``pkill``)."""
    launcher = _launcher(bad_path.tmp)
    status = launcher.ensure_running()
    launcher.shutdown()
    assert _ran(bad_path.marker) == [], status
    assert status == "no-binary"


@POSIX_ONLY
def test_the_gpu_read_out_never_runs_a_planted_nvidia_smi(bad_path: SimpleNamespace) -> None:
    assert not _inside(sy._find_nvidia_smi(), bad_path.work)
    gpu = sy._probe_gpu() or {}
    assert gpu.get("name") != "PLANTED-GPU"
    assert _ran(bad_path.marker) == []


@POSIX_ONLY
def test_the_mac_memory_read_out_runs_no_planted_program(bad_path: SimpleNamespace) -> None:
    sy._mac_memory()  # sysctl + vm_stat (macOS); executed here for the lookup it makes
    assert _ran(bad_path.marker) == []


@POSIX_ONLY
def test_the_lodestar_shortcut_runs_no_planted_gio(bad_path: SimpleNamespace) -> None:
    desk = bad_path.tmp / "desk"
    desk.mkdir()
    entry = sc.write_linux(desk, bad_path.tmp / "L.pyz", sys.executable, [], bad_path.tmp / "L.png")
    assert entry == desk / f"{sc.NAME}.desktop" and entry.is_file()  # whatever it is called
    assert _ran(bad_path.marker) == []


@POSIX_ONLY
def test_the_shortcuts_windows_interpreter_is_never_a_planted_py(
    bad_path: SimpleNamespace, monkeypatch: pytest.MonkeyPatch
) -> None:
    """On Windows the shortcut starts ``py -3`` when the Python launcher is found (simulated:
    LODESTAR's own ``sys.platform`` reads ``win32``); a ``py`` planted in the working folder is
    never the program the desktop shortcut is written to start."""
    for folder in (bad_path.work, bad_path.work / "rel"):
        _stand_in(folder / "py", bad_path.marker, "py")
    monkeypatch.setattr(sc, "sys", SimpleNamespace(platform="win32", executable=sys.executable))
    program, args = sc._interpreter()
    assert not _inside(program, bad_path.work), program
    assert (program, args) == (sys.executable, [])


@POSIX_ONLY
def test_the_windows_shortcut_writer_never_runs_a_planted_powershell(
    bad_path: SimpleNamespace,
) -> None:
    """``write_windows`` runs PowerShell (or ``pwsh``) to write the ``.lnk``: neither is ever the
    working folder's — with none in an absolute folder, it says PowerShell was not found."""
    for name in ("powershell", "pwsh"):
        for folder in (bad_path.work, bad_path.work / "rel"):
            _stand_in(folder / name, bad_path.marker, name)
    with pytest.raises(OSError, match="PowerShell was not found"):
        sc.write_windows(
            bad_path.tmp, bad_path.tmp / "L.pyz", sys.executable, [], bad_path.tmp / "L.ico"
        )
    assert _ran(bad_path.marker) == []


@POSIX_ONLY
def test_each_program_still_runs_from_an_absolute_folder_past_relative_ones(
    planted: SimpleNamespace, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The positive half: with relative entries FIRST and the real folder after them, every
    program the tool runs is the real one — none planted runs, and none is skipped."""
    monkeypatch.setenv("PATH", f"rel{SEP}.{SEP}{SEP}{planted.real}")
    assert op.find_ollama_executable() == str(planted.real / "ollama")
    assert sy._find_nvidia_smi() == str(planted.real / "nvidia-smi")
    launcher = _launcher(planted.tmp)
    launcher.ensure_running()
    launcher.shutdown()
    assert (sy._probe_gpu() or {}).get("name") == "REAL-GPU"
    assert sy._mac_memory()["total_gb"] == 1.0
    desk = planted.tmp / "desk"
    desk.mkdir()
    sc.write_linux(desk, planted.tmp / "L.pyz", sys.executable, [], planted.tmp / "L.png")
    assert _ran(planted.marker) == []
    assert sorted(set(_ran(planted.real_marker))) == sorted(f"RUN {name}" for name in PROGRAMS)


@POSIX_ONLY
def test_a_started_program_inherits_no_relative_path_folder(
    planted: SimpleNamespace, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A real ``nvidia-smi`` that is a ``#!/usr/bin/env sh`` wrapper: ``env`` looks ``sh`` up in
    the ``PATH`` the tool handed it. Measured on the first fix (with LODESTAR's ``gio``, which has
    a rule of its own since LODESTAR 2.5): a ``sh`` planted in the working folder ran instead of
    the wrapper. Now the started program's ``PATH`` holds only absolute folders
    (:func:`~schedule_forensics.program_lookup.absolute_path_env`)."""
    wrapper = planted.real / "nvidia-smi"
    wrapper.write_text(f"#!/usr/bin/env sh\necho 'RUN wrapper' >> '{planted.real_marker}'\n")
    _stand_in(planted.work / "sh", planted.marker, "planted-sh")
    monkeypatch.setenv("PATH", f".{SEP}{planted.real}{SEP}/usr/bin{SEP}/bin")
    sy._probe_gpu()
    assert _ran(planted.marker) == []
    assert _ran(planted.real_marker) == ["RUN wrapper"]


@POSIX_ONLY
def test_path_order_among_absolute_folders_holds(
    planted: SimpleNamespace, monkeypatch: pytest.MonkeyPatch
) -> None:
    first, second = planted.tmp / "first", planted.tmp / "second"
    for folder in (first, second):
        _stand_in(folder / "nvidia-smi", planted.marker, "nvidia-smi")
    monkeypatch.setenv("PATH", f"{first}{SEP}{second}")
    assert sy._find_nvidia_smi() == str(first / "nvidia-smi")


@POSIX_ONLY
def test_a_relative_ollama_install_root_is_passed_over(
    planted: SimpleNamespace, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(op, "_candidate_paths", REAL_CANDIDATE_PATHS)  # the real scan
    monkeypatch.setenv("PATH", str(planted.empty))
    roots = {"LOCALAPPDATA": "appdata", "ProgramFiles": "pf", "ProgramFiles(x86)": "pf86"}
    for env, root in roots.items():
        tail = ("Programs", "Ollama") if env == "LOCALAPPDATA" else ("Ollama",)
        _stand_in(planted.work.joinpath(root, *tail, "ollama.exe"), planted.marker, "ollama")
        monkeypatch.setenv(env, root)
    assert not _inside(op.find_ollama_executable(), planted.work)
    absolute = planted.tmp / "abs-appdata"
    _stand_in(absolute / "Programs" / "Ollama" / "ollama.exe", planted.marker, "ollama")
    monkeypatch.setenv("LOCALAPPDATA", str(absolute))  # positive control: absolute is searched
    assert op.find_ollama_executable() == str(absolute / "Programs" / "Ollama" / "ollama.exe")


@POSIX_ONLY
def test_a_relative_windows_nvidia_root_is_passed_over(
    planted: SimpleNamespace, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Windows' install-folder scan, simulated (``_WINDOWS``): a relative ``SYSTEMROOT`` /
    ``PROGRAMFILES`` is never read from the working folder; an absolute one still is."""
    monkeypatch.setattr(sy, "_WINDOWS", True)
    monkeypatch.setenv("PATH", str(planted.empty))
    system32 = planted.work / "sysroot" / "System32" / "nvidia-smi.exe"
    _stand_in(system32, planted.marker, "nvidia-smi")
    nvsmi = planted.work / "pfiles" / "NVIDIA Corporation" / "NVSMI" / "nvidia-smi.exe"
    _stand_in(nvsmi, planted.marker, "nvidia-smi")
    monkeypatch.setenv("SYSTEMROOT", "sysroot")
    monkeypatch.setenv("PROGRAMFILES", "pfiles")
    assert not _inside(sy._find_nvidia_smi(), planted.work)
    monkeypatch.setenv("SYSTEMROOT", str(planted.work / "sysroot"))  # positive control
    assert sy._find_nvidia_smi() == str(system32)


# ── the helper itself ─────────────────────────────────────────────────────────────────────────


@POSIX_ONLY
def test_an_unset_path_is_read_as_shutil_which_reads_it(
    planted: SimpleNamespace, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Unset: ``os.confstr("CS_PATH")`` first, ``os.defpath`` where the system has none — and
    ``PATH=""`` names no folder at all (the working folder's program is not found)."""
    from schedule_forensics import program_lookup as pl

    cs_bin, def_bin = planted.tmp / "cs", planted.tmp / "def"
    _stand_in(cs_bin / "tool", planted.marker, "tool")
    _stand_in(def_bin / "tool", planted.marker, "tool")
    _stand_in(planted.work / "tool", planted.marker, "tool")
    monkeypatch.delenv("PATH")
    monkeypatch.setattr(pl.os, "defpath", str(def_bin))
    monkeypatch.setattr(pl.os, "confstr", lambda name: str(cs_bin), raising=False)
    assert pl.find_program("tool") == str(cs_bin / "tool")

    def no_cs_path(name: str) -> str:
        raise ValueError(name)

    monkeypatch.setattr(pl.os, "confstr", no_cs_path, raising=False)
    assert pl.find_program("tool") == str(def_bin / "tool")
    monkeypatch.setenv("PATH", "")
    assert pl.find_program("tool") is None


def test_the_environment_a_started_program_inherits(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """``PATH`` keeps its absolute folders, in order; ``extra`` lands on top; with none left the
    default path's absolute folders stand in; with none there either, ``PATH`` is removed —
    never handed on empty (``subprocess`` / ``execvp`` read ``""`` as the working folder)."""
    from schedule_forensics import program_lookup as pl

    a, b = str(tmp_path / "a"), str(tmp_path / "b")
    monkeypatch.setenv("PATH", SEP.join([".", "rel", "", a, "", b]))
    env = pl.absolute_path_env({"OLLAMA_HOST": "127.0.0.1:1"})
    assert env["PATH"] == SEP.join([a, b])
    assert env["OLLAMA_HOST"] == "127.0.0.1:1"
    assert os.environ["PATH"].startswith(".")  # the tool's own environment is not changed
    monkeypatch.setenv("PATH", SEP.join([".", "rel"]))
    monkeypatch.setattr(pl.os, "confstr", lambda name: SEP.join(["", b]), raising=False)
    assert pl.absolute_path_env()["PATH"] == b
    monkeypatch.delenv("PATH")
    assert pl.absolute_path_env()["PATH"] == b
    monkeypatch.setattr(pl.os, "confstr", lambda name: ".", raising=False)
    assert "PATH" not in pl.absolute_path_env()


def test_on_windows_an_answer_that_is_not_absolute_is_refused(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Windows keeps the standard library's lookup (simulated), and refuses a relative answer —
    the form it gives for a program found in the working folder."""
    from schedule_forensics import program_lookup as pl

    monkeypatch.setattr(pl, "_WINDOWS", True)
    monkeypatch.delenv("SYSTEMROOT", raising=False)
    monkeypatch.setattr(pl.shutil, "which", lambda name: os.path.join(".", f"{name}.exe"))
    assert pl.find_program("taskkill") is None
    with pytest.raises(FileNotFoundError, match="ADR-0561"):
        pl.require_program("taskkill")
    real = str(tmp_path / "taskkill.exe")
    monkeypatch.setattr(pl.shutil, "which", lambda name: real)
    assert pl.find_program("taskkill") == real
    assert pl.require_program("taskkill") == real
    monkeypatch.setattr(pl.shutil, "which", lambda name: None)
    assert pl.find_program("taskkill") is None


def test_on_windows_its_own_programs_are_found_in_the_system_folder(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A bare ``taskkill`` / ``powershell`` used to reach ``CreateProcess``'s search of the system
    folder even when ``PATH`` lacked it; with the standard library's answer unusable, the helper
    asks ``%SystemRoot%\\System32`` — only when ``SYSTEMROOT`` is absolute, and only for Windows'
    own programs (simulated)."""
    from schedule_forensics import program_lookup as pl

    root = tmp_path / "Windows"
    taskkill = root / "System32" / "taskkill.exe"
    powershell = root / "System32" / "WindowsPowerShell" / "v1.0" / "powershell.exe"
    for exe in (taskkill, powershell):
        exe.parent.mkdir(parents=True, exist_ok=True)
        exe.write_bytes(b"MZ")
    monkeypatch.setattr(pl, "_WINDOWS", True)
    monkeypatch.setattr(pl.shutil, "which", lambda name: os.path.join(".", f"{name}.exe"))
    monkeypatch.setenv("SYSTEMROOT", str(root))
    assert pl.find_program("taskkill") == str(taskkill)
    assert pl.find_program("powershell") == str(powershell)
    assert pl.find_program("nvidia-smi") is None  # not Windows' own: no system-folder guess
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("SYSTEMROOT", "Windows")  # relative: read from the working folder
    assert pl.find_program("taskkill") is None


# ── the census: the class stays closed ───────────────────────────────────────────────────────

#: Calls that start a program. The ``os`` / ``getoutput`` ones look the program up (or run a
#: shell) themselves, so they are never allowed; ``subprocess``'s four are allowed with an argv
#: the reader can see, whose first element is not a string, and ``env=absolute_path_env(...)``.
_LOOKS_UP_ITSELF = {("subprocess", "getoutput"), ("subprocess", "getstatusoutput")} | {
    ("os", name)
    for name in (
        "system",
        "popen",
        "execvp",
        "execvpe",
        "execlp",
        "execlpe",
        "spawnvp",
        "spawnvpe",
        "spawnlp",
        "spawnlpe",
        "posix_spawnp",
    )
}
_SPAWNS = {("subprocess", n) for n in ("run", "Popen", "call", "check_call", "check_output")}
#: ``importers/mpp_mpxj.py`` (the Java lookup) is ADR-0556's: its own gate, its own tests. The
#: three LODESTAR modules that start a program look it up by LODESTAR's one rule since 2.5
#: (``mpp_bridge._program_on_path``, the same walk): named one by one, so a NEW LODESTAR module
#: that starts something is still seen here.
_LODESTARS_OWN = {"lodestar/__main__.py", "lodestar/mpp_bridge.py", "lodestar/shortcut.py"}
_EXEMPT = {"program_lookup.py", "importers/mpp_mpxj.py"} | _LODESTARS_OWN


def _census(source: str) -> list[str]:
    """Every place ``source`` looks a program up, or starts one, other than through the helper."""
    tree = ast.parse(source)
    modules: dict[str, str] = {}  # local name -> "os" / "shutil" / "subprocess"
    names: dict[str, tuple[str, str]] = {}  # local name -> (module, attribute)
    problems: list[str] = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                if alias.name in ("os", "shutil", "subprocess"):
                    modules[alias.asname or alias.name] = alias.name
        elif isinstance(node, ast.ImportFrom) and node.module in ("os", "shutil", "subprocess"):
            for alias in node.names:
                names[alias.asname or alias.name] = (node.module, alias.name)
                if (node.module, alias.name) == ("shutil", "which"):
                    problems.append(f"{node.lineno}: from shutil import which")
    for node in ast.walk(tree):
        if (
            isinstance(node, ast.Attribute)
            and isinstance(node.value, ast.Name)
            and modules.get(node.value.id) == "shutil"
            and node.attr == "which"
        ):
            problems.append(f"{node.lineno}: shutil.which")
        if not isinstance(node, ast.Call):
            continue
        func = node.func
        named = [a.value for a in node.args if isinstance(a, ast.Constant)]
        by_name = (isinstance(func, ast.Name) and func.id == "__import__") or (
            isinstance(func, ast.Attribute) and func.attr == "import_module"
        )
        if by_name and {"os", "shutil", "subprocess"} & set(named):
            problems.append(f"{node.lineno}: a module that looks programs up, imported by name")
        if isinstance(func, ast.Name) and func.id == "getattr" and "which" in named:
            problems.append(f"{node.lineno}: getattr(..., 'which')")
        if isinstance(func, ast.Attribute) and isinstance(func.value, ast.Name):
            target = (modules.get(func.value.id, ""), func.attr)
        elif isinstance(func, ast.Name):
            target = names.get(func.id, ("", ""))
        else:
            continue
        if target in _LOOKS_UP_ITSELF:
            problems.append(f"{node.lineno}: {'.'.join(target)} looks the program up itself")
        if target not in _SPAWNS:
            continue
        keywords = {k.arg: k.value for k in node.keywords if k.arg}
        argv = node.args[0] if node.args else keywords.get("args")
        shell = keywords.get("shell")
        if shell is not None and not (isinstance(shell, ast.Constant) and shell.value is False):
            problems.append(f"{node.lineno}: shell=")
        if not isinstance(argv, (ast.List, ast.Tuple)) or not argv.elts:
            problems.append(f"{node.lineno}: an argv the reader cannot see")
        elif isinstance(argv.elts[0], (ast.Constant, ast.JoinedStr)):
            problems.append(f"{node.lineno}: a program by its bare name")
        env = keywords.get("env")
        if env is None or not any(
            isinstance(n, ast.Call) and isinstance(n.func, ast.Name)
            and n.func.id == "absolute_path_env"
            for n in ast.walk(env)
        ):  # fmt: skip
            problems.append(f"{node.lineno}: no env=absolute_path_env(...)")
    return problems


def test_no_program_is_looked_up_or_run_outside_the_lookup() -> None:
    """The class stays closed: every program the product runs is found by
    :func:`~schedule_forensics.program_lookup.find_program` and started with
    :func:`~schedule_forensics.program_lookup.absolute_path_env` (census of
    ``src/schedule_forensics``)."""
    offenders = []
    files = sorted(SRC.rglob("*.py"))
    for path in files:
        rel = path.relative_to(SRC).as_posix()
        if rel not in _EXEMPT:
            offenders += [f"{rel}:{p}" for p in _census(path.read_text(encoding="utf-8"))]
    assert offenders == [], offenders
    assert len(files) > 150  # the census saw the tree, not an empty glob
    # LODESTAR's three ask the standard library in ONE place, inside its own rule
    asked = {
        rel: [p for p in _census((SRC / rel).read_text(encoding="utf-8")) if "which" in p]
        for rel in _LODESTARS_OWN
    }
    assert {rel for rel, found in asked.items() if found} == {"lodestar/mpp_bridge.py"}


#: Each way a program can be looked up or started that the census must see (the adversarial
#: review's list, plus the variable argv ``main``'s ``pkill`` sweep used), and one that is clean.
EVASIONS = {
    "tuple argv": 'import subprocess\nsubprocess.run(("x", "-y"), env=absolute_path_env())',
    "variable argv": "import subprocess\nsubprocess.run(cmd, env=absolute_path_env())",
    "args= keyword": 'import subprocess\nsubprocess.run(args=["x"], env=absolute_path_env())',
    "f-string name": 'import subprocess\nsubprocess.run([f"{n}"], env=absolute_path_env())',
    "literal name": 'import subprocess\nsubprocess.run(["x"], env=absolute_path_env())',
    "shell=True": "import subprocess\nsubprocess.run([p], shell=True, env=absolute_path_env())",
    "no env": "import subprocess\nsubprocess.run([p])",
    "env without the helper": "import subprocess, os\nsubprocess.run([p], env=dict(os.environ))",
    "getoutput": 'import subprocess\nsubprocess.getoutput("x")',
    "os.system": 'import os\nos.system("x")',
    "os.execvp": 'import os\nos.execvp("x", ["x"])',
    "aliased module": 'import shutil as sh\nsh.which("x")',
    "multi-line from-import": "from shutil import (\n    which,\n)\nwhich('x')",
    "from-imported spawn": 'from subprocess import run as r\nr(["x"], env=absolute_path_env())',
    "aliased subprocess": 'import subprocess as sp\nsp.Popen(["x"], env=absolute_path_env())',
    "dunder import": '__import__("shutil").which("x")',
    "import_module": 'import importlib\nimportlib.import_module("subprocess").run(["x"])',
    "getattr which": 'import shutil\ngetattr(shutil, "which")("x")',
}
CLEAN = "import subprocess\nsubprocess.run([require_program('x'), '-y'], env=absolute_path_env())"


@pytest.mark.parametrize("case", sorted(EVASIONS))
def test_the_census_sees_every_way_a_program_is_started(case: str) -> None:
    """The census's own teeth: each form is flagged by name (and the clean form is not)."""
    assert _census(textwrap.dedent(EVASIONS[case])), case
    assert _census(CLEAN) == []


def test_the_census_saw_mains_own_offenders() -> None:
    """Red on ``main`` @ ``5b907599``'s ``pkill`` sweep — the variable-argv spawn whose planted
    ``pkill`` was RUN, and which the first, regex census of this pull request missed."""
    main_sweep = """
        import subprocess
        def _default_stop_server():
            for cmd in cmds:
                res = subprocess.run(  # nosec B603 B607
                    cmd,
                    capture_output=True,
                )
    """
    assert any(
        re.search("argv the reader cannot see", p) for p in _census(textwrap.dedent(main_sweep))
    )
