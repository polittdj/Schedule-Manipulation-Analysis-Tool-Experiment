"""Every runtime subprocess spawn must be console-window-safe (ADR-0149).

The deployed desktop app runs **windowless** (``pythonw.exe`` on Windows). A child console
process spawned without ``CREATE_NO_WINDOW`` flashes a black popup window — and a probe loop
doing so every few seconds flashes it continuously from tool open to quit (operator report,
2026-07-07: the telemetry layer's ``nvidia-smi``/``powershell`` probes). ``mpp_mpxj.py`` had
already learned this lesson for the Java converter; this test generalizes it: **every**
``subprocess.run(...)`` / ``subprocess.Popen(...)`` call in ``src/schedule_forensics/`` must
pass an explicit ``creationflags`` (0 / no-op on POSIX) and an explicit ``stdin`` (a console
child inheriting an invalid console stdin handle can hang forever).

Since ADR-0549 the guard reads NAMES, not one spelling (``tests/ast_reach.py``, the resolver the
Law-1 transport census uses, ADR-0547): ``import subprocess as sp``, ``from subprocess import run``,
``getattr(subprocess, "run")`` and ``sp = subprocess`` are judged like ``subprocess.run``, and its
class is whole — ``asyncio``'s two spawners must carry the same two keywords, and a spawn that
CANNOT carry ``creationflags`` at all (``os.system``, ``os.popen``, ``os.spawn*``,
``subprocess.getoutput`` / ``getstatusoutput``) is an offender wherever it appears. Before it, the
guard saw only ``subprocess.<fn>(`` with ``subprocess`` as a bare name (all 12 spawns on ``main``
were spelled that way, so nothing had escaped yet).
"""

from __future__ import annotations

import ast
from pathlib import Path

import pytest

from ast_reach import Names, module_path

SRC = Path(__file__).resolve().parents[1] / "src" / "schedule_forensics"

#: Spawns a windowless deployment must call with an explicit ``creationflags`` and ``stdin``.
FLAGGED = frozenset(
    {
        "subprocess.run",
        "subprocess.Popen",
        "subprocess.check_output",
        "subprocess.check_call",
        "subprocess.call",
        "asyncio.create_subprocess_exec",
        "asyncio.create_subprocess_shell",
    }
)
#: Spawns that take no ``creationflags`` at all: on a windowless Windows deployment each flashes a
#: console every time, so each is an offender wherever it appears.
UNFLAGGABLE = frozenset(
    {
        "subprocess.getoutput",
        "subprocess.getstatusoutput",
        "os.system",
        "os.popen",
        *(f"os.spawn{s}" for s in ("l", "le", "lp", "lpe", "v", "ve", "vp", "vpe")),
    }
)


def spawn_offenders(source: str, rel: str) -> tuple[int, list[str]]:
    """``(spawns found, offenders)`` in one module's source — every call whose target RESOLVES to a
    spawn, however it is spelled."""
    tree = ast.parse(source)
    dotted, is_package = module_path(rel)
    names = Names(tree, dotted, is_package, guarded=True)
    total, offenders = 0, []
    for node in ast.walk(tree):
        if not isinstance(node, ast.Call):
            continue
        target = names.resolve(node.func)
        if target in UNFLAGGABLE:
            total += 1
            offenders.append(f"{rel}:{node.lineno} {target} cannot carry creationflags")
        elif target in FLAGGED:
            total += 1
            missing = {"creationflags", "stdin"} - {kw.arg for kw in node.keywords if kw.arg}
            if missing:
                offenders.append(f"{rel}:{node.lineno} {target} missing {sorted(missing)}")
    return total, offenders


def test_every_subprocess_spawn_is_windowless_and_stdin_safe() -> None:
    offenders: list[str] = []
    total = 0
    for py in sorted(SRC.rglob("*.py")):
        rel = py.relative_to(SRC).as_posix()
        found, bad = spawn_offenders(py.read_text(encoding="utf-8"), rel)
        total += found
        offenders += [f"src/schedule_forensics/{line}" for line in bad]
    assert total >= 7, "expected to find the known spawn sites — AST scan broke?"
    assert not offenders, (
        "subprocess spawns without explicit creationflags/stdin — on a windowless "
        "(pythonw) deployment each spawn flashes a console popup and can hang on an "
        "inherited console handle. Add creationflags=<CREATE_NO_WINDOW-or-0> and "
        "stdin=subprocess.DEVNULL:\n" + "\n".join(offenders)
    )


#: Unsafe spawns, one spelling each — the guard before ADR-0549 named none of them (red first).
UNSAFE = {
    "an alias": "import subprocess as sp\nsp.run(['x'])\n",
    "a from-import": "from subprocess import Popen\nPopen(['x'], stdin=None)\n",
    "a renamed from-import": "from subprocess import run as r\nr(['x'], creationflags=0)\n",
    "getattr": "import subprocess\ngetattr(subprocess, 'check_output')(['x'])\n",
    "an assignment alias": "import subprocess\nsp = subprocess\nsp.call(['x'])\n",
    "an asyncio spawn": "import asyncio\nasyncio.create_subprocess_exec('x')\n",
    "os.system": "import os\nos.system('x')\n",
    "os.popen": "from os import popen\npopen('x')\n",
    "os.spawnv": "import os\nos.spawnv(os.P_WAIT, 'x', ['x'])\n",
    "subprocess.getoutput": "import subprocess\nsubprocess.getoutput('x')\n",
}
#: Safe ones in the same spellings, and calls that only LOOK like spawns — named by none.
SAFE = {
    "an alias with both": (
        "import subprocess as sp\nsp.run(['x'], creationflags=0, stdin=sp.DEVNULL)\n"
    ),
    "an asyncio spawn with both": (
        "import asyncio, subprocess\n"
        "asyncio.create_subprocess_exec('x', creationflags=0, stdin=subprocess.DEVNULL)\n"
    ),
    "a local function named run": "def run(argv):\n    return argv\nrun(['x'])\n",
    "a method named run": "class T:\n    def run(self):\n        pass\nT().run()\n",
}


@pytest.mark.parametrize("spelling", sorted(UNSAFE), ids=lambda s: s.replace(" ", "-"))
def test_mutation_an_unsafe_spawn_is_named_however_it_is_spelled(spelling: str) -> None:
    found, offenders = spawn_offenders(UNSAFE[spelling], "zz_new.py")
    assert found == 1 and len(offenders) == 1, (found, offenders)


@pytest.mark.parametrize("spelling", sorted(SAFE), ids=lambda s: s.replace(" ", "-"))
def test_a_safe_spawn_or_a_lookalike_is_not_named(spelling: str) -> None:
    assert spawn_offenders(SAFE[spelling], "zz_new.py")[1] == []
