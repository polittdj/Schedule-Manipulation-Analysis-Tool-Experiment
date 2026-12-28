"""LODESTAR's bridge to the vendored ``.mpp`` converter (``lodestar/mpp_bridge.py``).

Nothing here needs a JVM except the two real runs at the end (one conversion, one refusal).
Everything else runs a FAKE java: a small executable script written into ``tmp_path`` that
answers ``-version`` the way a JVM does (the ``Picked up JAVA_TOOL_OPTIONS`` echo included) and
imitates the converter's command line — it records exactly what it was started with, leaves a
working copy of its input in ``java.io.tmpdir`` the way MPXJ does, and then behaves as its spec
says (write the output, refuse, crash with a stack trace, hang). A real process is started every
time, so the argument list, the working directory, the closed standard input and the kill on a
timeout are observed, not assumed. The canned error texts are the real converter's, captured
from it.

Three oracles are independent of the module under test: the product's own bridge
(``importers.mpp_mpxj`` — the install folders it scans, and which java it finds in a given
layout), the committed converter class file (the Java it needs), and the committed MSPDI golden
of ``Project5.mpp`` (what a real conversion must say). A real JVM is a fourth: it is asked
whether every class name a message may carry is a Throwable it can load.

LODESTAR 2.5's attack added three groups, each first seen red on the module before its fix: no
folder above LODESTAR is searched and nobody else's program is run; no word of the JVM's stderr
reaches a message; and a LODESTAR stopped mid-conversion — LODESTAR's REAL ``main()`` in a child
process, the conversion in the server's own request thread — leaves no folder and no converter,
while one killed outright leaves its folder only until the next start or conversion sweeps it.

R10 (the product's ADR-0553, counted here beside it) added a fourth, seen red the same way: a
RELATIVE path — in a setting, or the one LODESTAR itself was started by — is never an uncaught
error when the working folder it would be read from is gone; it is refused, or passed over, by name.

R10's three leftovers added a fifth, seen red the same way: a Java is looked for only where the
operator put it — a root that is no full path on this platform (the Windows install folders on
POSIX, ``/`` on Windows) is never looked in, nor is a relative ``LOCALAPPDATA`` — and a Java is
asked its version in a private folder of its own, never the working folder, so a Java named by a
full path answers when the working folder is gone.

Stage B7 (contract G31's bridge half, G33, G47) added a sixth, seen red the same way: ONE
conversion at a time, a second refused by name before anything starts for it; the converter's
output watched while it runs and the converter stopped past the cap; ``stop()`` returning every
folder still on disk, a folder an ended conversion could not remove remembered until it is gone;
a conversion ``stop()`` ended saying LODESTAR is stopping; and ``main()`` naming each such folder
on the way out. (Every LODESTAR test starts from a fresh bridge: ``tests/lodestar/conftest.py``.)

Stage B7b (the product's ADR-0556, ported: found by the review of #746, by execution) added a
seventh, seen red the same way: a relative ``JAVA_HOME`` or folder of ``PATH`` is never looked in
either — a ``java`` planted in the working folder under any name such a setting reads is never
run, nothing under the working folder is even asked about — ``PATH`` is walked folder by folder,
its full folders only (on Windows its own lookup is kept and an answer that is no full path is
refused), and the refusal names every setting passed over, as written, in the product's words.
"""

from __future__ import annotations

import ast
import dataclasses
import errno
import gc
import hashlib
import http.client
import inspect
import json
import os
import re
import shutil
import signal
import site
import stat
import struct
import subprocess
import sys
import tempfile
import textwrap
import threading
import time
import types
import zipfile
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from pathlib import Path, PurePosixPath, PureWindowsPath
from typing import Any
from xml.etree import ElementTree as ET

import pytest

from schedule_forensics.importers import mpp_mpxj
from schedule_forensics.lodestar import mpp_bridge
from schedule_forensics.lodestar.mpp_bridge import BridgeError, Capability
from schedule_forensics.reports import schedule_read

REPO = Path(__file__).resolve().parents[2]
SRC = REPO / "src"
VENDORED = REPO / "tools" / "mpxj"
PROJECT5 = REPO / "00_REFERENCE_INTAKE" / "mpp" / "Project5.mpp"
GOLDEN5 = REPO / "tests" / "fixtures" / "golden" / "project2_5" / "Project5.mspdi.xml"

#: The host's real java, found before any fixture empties ``PATH`` (the ``machine`` fixture does).
_REAL_JAVA = shutil.which("java")
needs_java = pytest.mark.skipif(
    _REAL_JAVA is None, reason="Java runtime not available in this environment"
)
needs_mpp = pytest.mark.skipif(
    not PROJECT5.is_file(), reason="Project5.mpp not present in the reference intake"
)
#: The fake java is started by its ``#!`` line, which cannot carry an interpreter path with a
#: space in it and means nothing to Windows.
fake_jvm = pytest.mark.skipif(
    os.name == "nt" or " " in sys.executable,
    reason="the fake java is a POSIX script started by its #! line",
)
#: Owner and mode bits are what the POSIX rule reads; Windows ACLs are not read (UNVERIFIED).
posix_only = pytest.mark.skipif(os.name == "nt", reason="POSIX owner and mode bits")

PINS = ("LODESTAR_JAVA", "SF_JAVA", "JAVA_HOME", "LODESTAR_MPXJ", "SF_MPXJ_HOME", "LOCALAPPDATA")
#: Synthetic bytes that begin the way an OLE2 document does — not a schedule.
MPP = bytes.fromhex("d0cf11e0a1b11ae1") + b"synthetic bytes, not a schedule. " * 64
#: What the fake converter "converts" them to.
XML = b'<?xml version="1.0" encoding="UTF-8"?><Project><Name>synthetic</Name></Project>\n'
#: The operator's file name in every conversion below; it must never be a path or an argument.
NAME = "Top Secret Program.mpp"
_REAL_RUN = subprocess.run
_REAL_POPEN = subprocess.Popen
#: The install roots AS SHIPPED, read before any fixture points them at a machine of its own.
_SHIPPED_WINDOWS_ROOTS = mpp_bridge._WINDOWS_JAVA_ROOTS
_SHIPPED_POSIX_ROOT = mpp_bridge._POSIX_ROOT
#: The converter pin AS SHIPPED (lane CONV): what the real vendored converter is judged against.
_SHIPPED_PIN = mpp_bridge._PIN

# What the real converter printed, captured from it (tools/mpxj, MPXJ 16.2.0, OpenJDK 21):
UNRECOGNISED = "MPXJ could not recognize the file: {source}\n"  # exit 2
OUT_OF_MEMORY = (  # exit 1, -Xmx12m on the largest reference file
    'Exception in thread "main" java.lang.OutOfMemoryError: Java heap space\n'
    "\tat org.apache.poi.poifs.filesystem.POIFSFileSystem.<init>(POIFSFileSystem.java:303)\n"
    "\tat MpxjToMspdi.main(MpxjToMspdi.java:82)\n"
)
NO_JARS = (  # exit 1, the class path without lib/*
    "Error: Unable to initialize main class MpxjToMspdi\n"
    "Caused by: java.lang.NoClassDefFoundError: org/mpxj/FieldContainer\n"
)
# Not captured (no older JVM here): the JDK's own wording for a class file newer than the JVM.
CLASS_TOO_NEW = (
    "Error: LinkageError occurred while loading main class MpxjToMspdi\n"
    "\tjava.lang.UnsupportedClassVersionError: MpxjToMspdi has been compiled by a more recent "
    "version of the Java Runtime (class file version 65.0), this version of the Java Runtime "
    "only recognizes class file versions up to 61.0\n"
)
#: A crash whose deepest cause QUOTES the file and names the private folder.
CRASH = (
    'Exception in thread "main" java.lang.RuntimeException: could not read {source}\n'
    "\tat org.mpxj.reader.UniversalProjectReader.read(UniversalProjectReader.java:112)\n"
    "\tat MpxjToMspdi.main(MpxjToMspdi.java:82)\n"
    'Caused by: java.lang.NumberFormatException: For input string: "ACTIVITY 4471 REDESIGN"\n'
    "\tat java.base/java.lang.Integer.parseInt(Integer.java:652)\n"
    "\t... 3 more\n"
)

_FAKE_JAVA = '''\
#!{python} -IS
"""A stand-in for java: `-version`, and MpxjToMspdi's command line. Spec and log sit beside it."""
import hashlib, json, os, stat, sys, time

me = os.path.realpath(__file__)
spec = json.load(open(me + ".spec.json"))
null, zero = os.stat(os.devnull), os.fstat(0)
call = {{
    "argv": sys.argv,
    "cwd": os.getcwd(),
    "cwd_mode": oct(os.stat(os.curdir).st_mode & 0o777),
    "pid": os.getpid(),
    "stdin_is_devnull": stat.S_ISCHR(zero.st_mode) and zero.st_rdev == null.st_rdev,
    # whether it was started at the head of a process group of its own (POSIX: a new session)
    "leads_its_group": os.getpgid(0) == os.getpid() == os.getsid(0),
}}


def log():
    with open(me + ".calls.jsonl", "a") as fh:
        fh.write(json.dumps(call) + "\\n")


args = sys.argv[1:]
if args == ["-version"]:
    log()
    time.sleep(spec["version_sleep"])
    sys.stderr.write(spec["banner"])
    sys.stdout.write(spec["banner_stdout"])
    sys.exit(spec["version_exit"])
at = args.index("MpxjToMspdi")
source, output = args[at + 1], args[at + 2]
flag = [a.split("=", 1)[1] for a in args if a.startswith("-Djava.io.tmpdir=")]
call["folder"] = sorted(os.listdir(os.path.dirname(source)))
call["folder_mode"] = oct(os.stat(os.path.dirname(source)).st_mode & 0o777)
call["input_sha256"] = hashlib.sha256(open(source, "rb").read()).hexdigest()
log()
# MPXJ copies its input into java.io.tmpdir and leaves the copy behind when it refuses a file
# or is stopped; a JVM with no such flag uses the system temp folder
tmpdir = flag[0] if flag else spec["system_tmp"]
with open(os.path.join(tmpdir, "mpxj-working-copy.dat"), "wb") as fh:
    fh.write(open(source, "rb").read())
with open("hs_err_pid.log", "w") as fh:  # where a crashing JVM drops its log: the working folder
    fh.write("crash log")
for i in range(spec["files"]):  # a private folder that takes a while to remove
    open(os.path.join(os.path.dirname(source), "part%05d.dat" % i), "wb").close()
if spec["child_sleep"]:
    # a java WRAPPER that does not exec (a shim): the "JVM" is its CHILD, holding the same
    # stdout and stderr, and the wrapper waits for it; `child_escapes` makes that child leave the
    # wrapper's process group (setsid), out of reach of a group kill
    import subprocess
    kid = subprocess.Popen(
        [sys.executable, "-IS", "-c", "import sys, time; time.sleep(float(sys.argv[1]))",
         str(spec["child_sleep"])],
        stdin=subprocess.DEVNULL,
        start_new_session=spec["child_escapes"],
    )
    with open(me + ".children", "a") as fh:
        fh.write(str(kid.pid) + "\\n")
    kid.wait()
time.sleep(spec["sleep"])
if spec["grow"]:  # a converter still writing: a chunk of XML now and then, until it is stopped
    chunk, every = spec["grow"]
    with open(output, "wb") as fh:
        while True:
            fh.write(b"<" * chunk)
            fh.flush()
            time.sleep(every)
if spec["size"] is not None:
    with open(output, "wb") as fh:
        fh.truncate(spec["size"])
elif spec["payload"] is not None:
    with open(output, "wb") as fh:
        fh.write(bytes.fromhex(spec["payload"]))
    with open(output + ".views.json", "w") as fh:  # the real converter's sidecar
        fh.write("{{}}")
time.sleep(spec["linger"])  # the output written, the converter not yet ended
sys.stdout.write(spec["stdout"])
sys.stderr.write(spec["stderr"].replace("{{source}}", source))
sys.exit(spec["exit"])
'''


def banner(version: str, launcher: str = "openjdk") -> str:
    """What ``java -version`` prints on stderr here: the options echo first, then the version."""
    return (
        "Picked up JAVA_TOOL_OPTIONS: -Dhttps.proxyHost=127.0.0.1 -Dhttps.proxyPort=37135\n"
        f'{launcher} version "{version}" 2024-07-16\n'
        "OpenJDK Runtime Environment (build 0+0)\n"
        "OpenJDK 64-Bit Server VM (build 0+0, mixed mode, sharing)\n"
    )


#: The fake converter :meth:`Machine.mpxj` writes: a real class-file header, and one empty jar.
FAKE_CLASS = bytes.fromhex("cafebabe0000003d")
FAKE_JAR = b"PK\x05\x06" + bytes(18)
#: LODESTAR 2.5, lane CONV (lead ruling R-139): the bridge runs only the converter it was built
#: with — ``mpp_bridge._PIN``, the SHA-256 of every file the JVM loads from it. A machine of our
#: own pins ITS converter, the fake one above, so every test here keeps testing what it tested
#: (the fixture move BY NAME; no assert changes). The pin's own tests are
#: ``tests/lodestar/test_lodestar_converter_pin.py``.
FAKE_PIN = {
    "classes/MpxjToMspdi.class": hashlib.sha256(FAKE_CLASS).hexdigest(),
    "lib/mpxj-0.jar": hashlib.sha256(FAKE_JAR).hexdigest(),
}


class Machine:
    """A machine of our own under ``tmp_path``: where LODESTAR.pyz is, which javas and
    converters exist, and the system temp folder — nothing of the real host is visible."""

    def __init__(self, root: Path, warned: pytest.WarningsRecorder) -> None:
        self.root = root
        self.warned = warned
        self.app = root / "app"  # the folder that holds LODESTAR.pyz
        self.systmp = root / "systmp"  # stands in for the system temp folder
        self.cwd = root / "cwd"  # where LODESTAR itself was started

    def java(self, where: Path, version: str = "21.0.4", **spec: Any) -> Path:
        """An executable fake java at ``where``; ``spec`` overrides its behaviour."""
        full: dict[str, Any] = {
            "banner": banner(version),
            "banner_stdout": "",
            "version_exit": 0,
            "version_sleep": 0,
            "system_tmp": str(self.systmp),
            "sleep": 0,
            "files": 0,
            "child_sleep": 0,
            "child_escapes": False,
            "payload": XML.hex(),
            "size": None,
            "grow": None,
            "linger": 0,
            "stdout": "",
            "stderr": "",
            "exit": 0,
        }
        assert set(spec) <= set(full), sorted(set(spec) - set(full))
        full.update(spec)
        where.parent.mkdir(parents=True, exist_ok=True)
        where.write_text(_FAKE_JAVA.format(python=sys.executable), encoding="utf-8")
        where.chmod(0o755)
        Path(f"{where}.spec.json").write_text(json.dumps(full), encoding="utf-8")
        return where

    def mpxj(self, where: Path, *, jars: bool = True) -> Path:
        """A converter folder: the class file (a real class-file header) and one jar — the
        converter the ``machine`` fixture PINS (:data:`FAKE_PIN`, lane CONV's fixture move)."""
        (where / "classes").mkdir(parents=True)
        (where / "classes" / "MpxjToMspdi.class").write_bytes(FAKE_CLASS)
        (where / "lib").mkdir()
        if jars:
            (where / "lib" / "mpxj-0.jar").write_bytes(FAKE_JAR)
        return where

    def ready(self, monkeypatch: pytest.MonkeyPatch, **spec: Any) -> tuple[Path, Path]:
        """A machine that can convert: the converter beside LODESTAR, a Java 21 pinned."""
        java = self.java(self.root / "pinned java" / "bin" / "java", **spec)
        monkeypatch.setenv("LODESTAR_JAVA", str(java))
        return java, self.mpxj(self.app / "mpxj")

    def as_checkout(self, monkeypatch: pytest.MonkeyPatch) -> Path:
        """LODESTAR.pyz in a checkout of THIS repository: ``<root>/lodestar/LODESTAR.pyz``, with
        the archive's builder at ``<root>/tools/lodestar/build_lodestar.py``. Returns ``<root>``."""
        self.app = self.root / "lodestar"
        self.app.mkdir(exist_ok=True)
        (self.app / "LODESTAR.pyz").write_bytes(b"PK\x05\x06" + bytes(18))
        builder = self.root / "tools" / "lodestar" / "build_lodestar.py"
        builder.parent.mkdir(parents=True, exist_ok=True)
        builder.write_text("# the archive's builder\n", encoding="utf-8")
        inside = self.app / "LODESTAR.pyz" / "schedule_forensics" / "lodestar" / "mpp_bridge.py"
        monkeypatch.setattr(mpp_bridge, "_HERE", inside)
        return self.root

    def left(self) -> list[str]:
        """What a conversion left behind. On disk, where it could leave something: the system
        temp folder (the private folder lives and dies there) and LODESTAR's own working
        directory. And any folder it left for the garbage collector to remove — CPython frees
        an abandoned ``TemporaryDirectory`` at once and the standard library says so with a
        ``ResourceWarning``, so "the folder is gone" alone cannot tell the conversion's own
        cleanup from that safety net."""
        gc.collect()
        said = [str(warning.message) for warning in self.warned]
        orphaned = [m for m in said if "Implicitly cleaning up" in m and str(self.systmp) in m]
        on_disk = sorted(p.name for folder in (self.systmp, self.cwd) for p in folder.iterdir())
        return on_disk + orphaned


def calls(java: Path) -> list[dict[str, Any]]:
    """Every start of that fake java, as the fake itself saw it."""
    log = Path(f"{os.path.realpath(java)}.calls.jsonl")
    if not log.is_file():
        return []
    return [json.loads(line) for line in log.read_text(encoding="utf-8").splitlines()]


def conversions(java: Path) -> list[dict[str, Any]]:
    return [call for call in calls(java) if "MpxjToMspdi" in call["argv"]]


def children(java: Path, *, wait: bool = False) -> list[int]:
    """The process ids of the "JVMs" that fake java started as a wrapper (``child_sleep``); with
    ``wait``, waits (bounded) for the first one to have been started."""
    record = Path(f"{os.path.realpath(java)}.children")
    deadline = time.monotonic() + (30 if wait else 0)
    while True:
        if record.is_file():
            pids = [int(line) for line in record.read_text(encoding="utf-8").split()]
            if pids:
                return pids
        if time.monotonic() >= deadline:
            if wait:
                pytest.fail("the wrapper never started its JVM")
            return []
        time.sleep(0.05)


class Spy:
    """Records every process the module starts — each ``subprocess.run`` (``java -version``) and
    each ``subprocess.Popen`` (the converter, which :func:`mpp_bridge.stop` must be able to end)
    — then really starts it."""

    def __init__(self) -> None:
        self.calls: list[tuple[list[str], dict[str, Any]]] = []
        self.answers: list[subprocess.CompletedProcess[bytes]] = []
        #: what each converter wrote on stderr, exactly as the module was handed it
        self.stderr: list[bytes] = []
        #: the timeout of every wait on a converter, in order
        self.waits: list[float | None] = []
        self.before: Callable[[list[str]], None] = lambda _argv: None
        self.inside_run = False

    def __call__(self, argv: list[str], **kwargs: Any) -> Any:
        self.calls.append((list(argv), dict(kwargs)))
        self.before(list(argv))
        self.inside_run = True  # run() starts a Popen of its own: that is not a second start
        try:
            self.answers.append(_REAL_RUN(argv, **kwargs))
        finally:
            self.inside_run = False
        return self.answers[-1]

    def popen(self) -> type:
        spy = self

        class Started(_REAL_POPEN):
            def __init__(self, argv: list[str], **kwargs: Any) -> None:
                if not spy.inside_run:
                    spy.calls.append((list(argv), dict(kwargs)))
                    spy.before(list(argv))
                super().__init__(argv, **kwargs)

            def communicate(self, data: Any = None, timeout: float | None = None) -> Any:
                if spy.inside_run:
                    return super().communicate(data, timeout)
                spy.waits.append(timeout)
                out, err = super().communicate(data, timeout)
                spy.stderr.append(err)
                return out, err

        return Started

    def asked(self) -> list[str]:
        """The javas asked their version, in order."""
        return [argv[0] for argv, _kw in self.calls if argv[1:] == ["-version"]]

    def converted(self) -> list[tuple[list[str], dict[str, Any]]]:
        return [(argv, kw) for argv, kw in self.calls if "MpxjToMspdi" in argv]


@pytest.fixture
def machine(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, recwarn: pytest.WarningsRecorder
) -> Machine:
    box = Machine(tmp_path, recwarn)
    for var in (*PINS, "_JAVA_OPTIONS", "JAVA_TOOL_OPTIONS"):
        monkeypatch.delenv(var, raising=False)
    (tmp_path / "empty path").mkdir()
    monkeypatch.setenv("PATH", str(tmp_path / "empty path"))
    # Polaris²'s install folders live under the home folder: an empty one of our own
    monkeypatch.setenv("HOME", str(tmp_path / "home"))
    for folder in (box.app, box.systmp, box.cwd):
        folder.mkdir()
    monkeypatch.chdir(box.cwd)
    (box.app / "LODESTAR.pyz").write_bytes(b"PK\x05\x06" + bytes(18))
    inside = box.app / "LODESTAR.pyz" / "schedule_forensics" / "lodestar" / "mpp_bridge.py"
    monkeypatch.setattr(mpp_bridge, "_HERE", inside)
    monkeypatch.setattr(mpp_bridge, "_PIN", FAKE_PIN)  # lane CONV: this machine's converter
    monkeypatch.setattr(mpp_bridge, "_WINDOWS_JAVA_ROOTS", (tmp_path / "Program Files" / "Java",))
    monkeypatch.setattr(mpp_bridge, "_POSIX_ROOT", tmp_path / "posix")
    monkeypatch.setattr(mpp_bridge, "_DISCARD_WAIT_S", 0)
    monkeypatch.setattr(tempfile, "tempdir", str(box.systmp))
    # each test its own table of live conversions, and a stop() of one test never reaches the next
    monkeypatch.setattr(mpp_bridge, "_LIVE", {})
    monkeypatch.setattr(mpp_bridge, "_STOPPED", threading.Event())
    return box


@pytest.fixture
def spy(monkeypatch: pytest.MonkeyPatch) -> Spy:
    recorder = Spy()
    monkeypatch.setattr(mpp_bridge.subprocess, "run", recorder)
    monkeypatch.setattr(mpp_bridge.subprocess, "Popen", recorder.popen())
    return recorder


# ── the contract later stages are written against ────────────────────────────────────────────


def test_the_names_other_stages_use_are_these() -> None:
    assert issubclass(BridgeError, ValueError)
    # PIN MOVED BY NAME (lane CONV, lead ruling R-139 Q1 / design D3): Capability gains a LAST
    # field, ``fingerprint`` (the converter class's SHA-256, default "", no part in ==), so every
    # positional construction of the four is still valid. Was: ["available", "java", "mpxj",
    # "reason"].
    assert [f.name for f in dataclasses.fields(Capability)] == [
        "available",
        "java",
        "mpxj",
        "reason",
        "fingerprint",
    ]
    assert list(inspect.signature(mpp_bridge.convert).parameters) == ["data", "name"]
    assert list(inspect.signature(mpp_bridge.capability).parameters) == []
    usable = Capability(True, "/usr/bin/java", Path("/opt/mpxj"), "")
    with pytest.raises(dataclasses.FrozenInstanceError):
        usable.reason = "changed"  # type: ignore[misc]


@pytest.mark.parametrize(
    ("available", "java", "mpxj", "reason"),
    [
        (True, "/usr/bin/java", Path("/opt/mpxj"), "but there is a reason"),
        (True, None, Path("/opt/mpxj"), ""),
        (True, "/usr/bin/java", None, ""),
        (False, None, None, ""),
        (False, None, Path("/opt/mpxj"), ""),
    ],
)
def test_a_capability_cannot_be_built_that_contradicts_itself(
    available: bool, java: str | None, mpxj: Path | None, reason: str
) -> None:
    """``reason`` is empty EXACTLY when ``available`` — by construction, so a stand-in built in
    another stage's test cannot break it either."""
    with pytest.raises(ValueError, match="must say why"):
        Capability(available, java, mpxj, reason)


# ── finding the converter ────────────────────────────────────────────────────────────────────


@fake_jvm
def test_the_converter_is_looked_for_in_the_documented_order(
    machine: Machine, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The two pins, the two folders beside LODESTAR.pyz, the repository checkout it sits in,
    then Polaris²'s three install folders as its installers name them — in that order, and
    nowhere else (LODESTAR 2.5: no folder above LODESTAR is searched any more)."""
    root = machine.as_checkout(monkeypatch)  # <root>/lodestar/LODESTAR.pyz in a checkout
    java = machine.java(root / "pinned java" / "bin" / "java")
    monkeypatch.setenv("LODESTAR_JAVA", str(java))
    monkeypatch.setenv("LOCALAPPDATA", str(root / "LocalAppData"))
    installs = {
        "the Windows install": root / "LocalAppData",
        "the Linux install": root / "home" / ".local" / "share",
        "the macOS install": root / "home" / "Library" / "Application Support",
    }
    places = {
        "LODESTAR_MPXJ": machine.mpxj(root / "pinned for lodestar"),
        "SF_MPXJ_HOME": machine.mpxj(root / "pinned for the product"),
        "beside": machine.mpxj(machine.app / "mpxj"),
        "tools beside": machine.mpxj(machine.app / "tools" / "mpxj"),
        "the checkout": machine.mpxj(root / "tools" / "mpxj"),
        **{
            which: machine.mpxj(under / "ScheduleForensics" / "tools" / "mpxj")
            for which, under in installs.items()
        },
    }
    monkeypatch.setenv("LODESTAR_MPXJ", str(places["LODESTAR_MPXJ"]))
    monkeypatch.setenv("SF_MPXJ_HOME", str(places["SF_MPXJ_HOME"]))
    for source, expected in places.items():
        assert mpp_bridge.capability().mpxj == expected, source
        if source in PINS:
            monkeypatch.delenv(source)
        shutil.rmtree(expected)
    nothing = mpp_bridge.capability()
    assert (nothing.available, nothing.java, nothing.mpxj) == (False, None, None)
    assert nothing.reason.startswith(
        "The .mpp converter was not found: there is no mpxj folder beside LODESTAR"
    )


def test_from_a_source_checkout_the_vendored_converter_is_found(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """No archive at all (this test run): ``tools/mpxj`` is found by walking up from the file."""
    for var in PINS:
        monkeypatch.delenv(var, raising=False)
    assert mpp_bridge._archive_dir() is None
    assert mpp_bridge._find_mpxj() == (VENDORED, "")


@fake_jvm
@pytest.mark.parametrize("pin", ["LODESTAR_MPXJ", "SF_MPXJ_HOME"])
def test_a_pinned_converter_that_is_not_there_is_refused_never_passed_over(
    pin: str, machine: Machine, monkeypatch: pytest.MonkeyPatch, spy: Spy
) -> None:
    """WHICH converter runs decides what the schedule says, so a pin is the answer or a refusal
    — the good converter beside LODESTAR is not quietly used in its place."""
    machine.ready(monkeypatch)
    monkeypatch.setenv(pin, str(machine.root / "not here"))
    cap = mpp_bridge.capability()
    assert (cap.available, cap.java, cap.mpxj) == (False, None, None)
    assert cap.reason.startswith(
        f"The .mpp converter was not found: {pin} points to {machine.root / 'not here'}, which "
        "does not hold it (classes/MpxjToMspdi.class). Correct or remove that setting."
    )
    assert spy.calls == []  # the converter comes BEFORE java: no java was even asked


@fake_jvm
def test_a_converter_folder_without_its_jars_is_refused_by_name(
    machine: Machine, monkeypatch: pytest.MonkeyPatch
) -> None:
    machine.java(machine.root / "java", version="21")
    monkeypatch.setenv("LODESTAR_JAVA", str(machine.root / "java"))
    home = machine.mpxj(machine.app / "mpxj", jars=False)
    cap = mpp_bridge.capability()
    assert not cap.available and cap.mpxj is None
    assert cap.reason.startswith(
        f"The .mpp converter at {home} is incomplete: its lib folder holds no .jar file."
    )


@fake_jvm
def test_a_converter_whose_path_would_split_the_class_path_is_refused_by_name(
    machine: Machine, monkeypatch: pytest.MonkeyPatch, spy: Spy
) -> None:
    """Measured on the real JVM: a converter under ``odd:dir/mpxj`` fails with "Could not find
    or load main class" — which would read as an incomplete folder. It is named for what it is."""
    machine.ready(monkeypatch)
    home = machine.mpxj(machine.root / f"odd{os.pathsep}dir" / "mpxj")
    monkeypatch.setenv("LODESTAR_MPXJ", str(home))
    cap = mpp_bridge.capability()
    assert (cap.available, cap.mpxj) == (False, None)
    assert cap.reason.startswith(
        f"The .mpp converter at {home} cannot be used: Java's class path cannot name a folder "
        f"whose path contains {os.pathsep!r}. Move the mpxj folder. "
    )
    assert spy.calls == []


# ── only where the operator put it: nothing above LODESTAR, nobody else's program ───────────


@fake_jvm
def test_nothing_in_a_folder_above_lodestar_is_looked_at_and_nothing_there_runs(
    machine: Machine, monkeypatch: pytest.MonkeyPatch, spy: Spy
) -> None:
    """The stage-A attack (V-02): with no mpxj beside LODESTAR.pyz, a ``tools/mpxj`` in ANY folder
    above it was taken, and ``capability()`` alone then ran the ``tools/jre/bin/java`` beside it
    — another user's program, when LODESTAR is run from inside a folder others can write."""
    root = machine.root
    machine.mpxj(root / "tools" / "mpxj")  # one folder above LODESTAR's own
    planted = machine.java(root / "tools" / "jre" / "bin" / "java")
    machine.java(root / "jre" / "bin" / "java")
    cap = mpp_bridge.capability()
    assert (cap.available, cap.java, cap.mpxj) == (False, None, None)
    assert cap.reason.startswith(
        "The .mpp converter was not found: there is no mpxj folder beside LODESTAR"
    )
    assert spy.calls == [] and calls(planted) == []
    # the converter beside LODESTAR: the jre folders above it are still never asked
    machine.mpxj(machine.app / "mpxj")
    cap = mpp_bridge.capability()
    assert (cap.available, cap.java) == (False, None)
    assert cap.reason.startswith("No Java runtime was found")
    assert spy.calls == [] and calls(planted) == []


@fake_jvm
def test_a_pinned_converter_brings_no_java_of_its_neighbours(
    machine: Machine, monkeypatch: pytest.MonkeyPatch, spy: Spy
) -> None:
    """A ``jre`` beside the converter is looked at only when the converter itself was found in
    one of LODESTAR's own places — not beside a converter a setting points to, wherever that is."""
    pinned = machine.mpxj(machine.root / "somewhere" / "mpxj")
    beside_it = machine.java(machine.root / "somewhere" / "jre" / "bin" / "java")
    monkeypatch.setenv("LODESTAR_MPXJ", str(pinned))
    cap = mpp_bridge.capability()
    assert (cap.available, cap.mpxj) == (False, pinned)
    assert cap.reason.startswith("No Java runtime was found")
    assert spy.calls == [] and calls(beside_it) == []
    monkeypatch.delenv("LODESTAR_MPXJ")
    own = machine.mpxj(machine.app / "tools" / "mpxj")
    with_it = machine.java(machine.app / "tools" / "jre" / "bin" / "java")
    assert (mpp_bridge.capability().mpxj, mpp_bridge.capability().java) == (own, str(with_it))


@fake_jvm
def test_a_checkout_is_recognised_by_its_exact_layout_and_nothing_else(
    machine: Machine, monkeypatch: pytest.MonkeyPatch
) -> None:
    """``<repo>/lodestar/LODESTAR.pyz`` with the archive's builder in ``<repo>/tools/lodestar``:
    then ``<repo>/tools/mpxj`` and ``<repo>/tools/jre`` are this repository's own. Any other name,
    folder or depth is not a checkout, and the folder above is not looked at."""
    root = machine.as_checkout(monkeypatch)
    converter = machine.mpxj(root / "tools" / "mpxj")
    java = machine.java(root / "tools" / "jre" / "bin" / "java")
    cap = mpp_bridge.capability()
    assert (cap.available, cap.mpxj, cap.java) == (True, converter, str(java))
    builder = root / "tools" / "lodestar" / "build_lodestar.py"
    builder.unlink()  # without its builder the folder is not a checkout of this repository
    assert mpp_bridge.capability().mpxj is None
    builder.write_text("# the archive's builder\n", encoding="utf-8")
    for archive in (
        root / "lodestar" / "PROBE.pyz",  # the archive under another name
        root / "elsewhere" / "LODESTAR.pyz",  # in a folder of another name
        root / "deeper" / "lodestar" / "LODESTAR.pyz",  # one folder deeper: <root> is not its repo
    ):
        archive.parent.mkdir(parents=True, exist_ok=True)
        archive.write_bytes(b"PK\x05\x06" + bytes(18))
        inside = archive / "schedule_forensics" / "lodestar" / "mpp_bridge.py"
        monkeypatch.setattr(mpp_bridge, "_HERE", inside)
        assert mpp_bridge.capability().mpxj is None, archive


def test_from_source_the_checkout_is_recognised_by_its_exact_layout_only(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """From source the module itself is ``<repo>/src/schedule_forensics/lodestar/mpp_bridge.py``;
    a tree that only LOOKS like one (no builder), or another layout (an installed wheel's
    ``site-packages``), is not this repository, and nothing above it is looked at."""
    for var in PINS:
        monkeypatch.delenv(var, raising=False)
    monkeypatch.setenv("HOME", str(tmp_path / "home"))
    repo = tmp_path / "repo"
    converter = repo / "tools" / "mpxj"
    (converter / "classes").mkdir(parents=True)
    (converter / "classes" / "MpxjToMspdi.class").write_bytes(bytes.fromhex("cafebabe0000003d"))
    (converter / "lib").mkdir()
    (converter / "lib" / "mpxj-0.jar").write_bytes(b"PK\x05\x06" + bytes(18))
    module = repo / "src" / "schedule_forensics" / "lodestar" / "mpp_bridge.py"
    module.parent.mkdir(parents=True)
    module.write_text("", encoding="utf-8")
    monkeypatch.setattr(mpp_bridge, "_HERE", module)
    monkeypatch.setattr(mpp_bridge, "_PIN", FAKE_PIN)  # lane CONV: this converter is the fake
    assert mpp_bridge._find_mpxj()[0] is None  # no builder: not THIS repository
    builder = repo / "tools" / "lodestar" / "build_lodestar.py"
    builder.parent.mkdir(parents=True)
    builder.write_text("# the archive's builder\n", encoding="utf-8")
    assert mpp_bridge._find_mpxj() == (converter, "")
    wheel = repo / "lib" / "site-packages" / "schedule_forensics" / "lodestar" / "mpp_bridge.py"
    wheel.parent.mkdir(parents=True)
    wheel.write_text("", encoding="utf-8")
    monkeypatch.setattr(mpp_bridge, "_HERE", wheel)
    assert mpp_bridge._find_mpxj()[0] is None


@fake_jvm
@pytest.mark.parametrize("install", ["Windows", "Linux", "macOS"])
def test_polaris_installs_are_found_where_its_installers_put_them(
    install: str, machine: Machine, monkeypatch: pytest.MonkeyPatch
) -> None:
    """``tools/installer``: ``%LOCALAPPDATA%\\ScheduleForensics`` (``template.ps1``),
    ``~/.local/share/ScheduleForensics`` (``template.sh``), ``~/Library/Application Support/
    ScheduleForensics`` (``template.command``) — the converter in ``tools/mpxj`` there and a
    portable Java in ``tools/jre`` beside it. A RELATIVE setting names no folder at all: it would
    mean the folder LODESTAR happens to be started in."""
    root = machine.root
    under = {
        "Windows": root / "LocalAppData",
        "Linux": root / "home" / ".local" / "share",
        "macOS": root / "home" / "Library" / "Application Support",
    }[install]
    monkeypatch.setenv("LOCALAPPDATA", str(root / "LocalAppData"))
    converter = machine.mpxj(under / "ScheduleForensics" / "tools" / "mpxj")
    java = machine.java(under / "ScheduleForensics" / "tools" / "jre" / "bin" / "java")
    cap = mpp_bridge.capability()
    assert (cap.available, cap.mpxj, cap.java) == (True, converter, str(java))
    monkeypatch.chdir(root)
    monkeypatch.setenv("LOCALAPPDATA", "LocalAppData")
    monkeypatch.setenv("HOME", "home")
    assert mpp_bridge.capability().mpxj is None


def _give_away(place: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Make ``place`` another user's: as root, really (it is given to ``nobody``); otherwise the
    module is made to see itself as someone else, which makes EVERY place this test owns another
    user's — so a test using it names only the first place judged."""
    if os.geteuid() == 0:
        os.chown(place, 65534, -1)
    else:
        monkeypatch.setattr(os, "geteuid", lambda: os.getuid() + 4242)


@fake_jvm
@posix_only
@pytest.mark.parametrize(
    "where",
    ["the folder", "classes", "lib", "the class", "a jar", "the folder above", "another's folder"],
)
def test_a_converter_another_user_can_change_is_refused_by_name_and_nothing_runs(
    where: str, machine: Machine, monkeypatch: pytest.MonkeyPatch, spy: Spy
) -> None:
    """Everything the JVM loads code from — the converter folder, ``classes``, ``lib``, the class
    and every jar — and every folder above it must be changeable by no user but this one (or
    root). Otherwise the converter is refused by name, before any Java is even asked."""
    _java, home = machine.ready(monkeypatch)
    place = {
        "the folder": home,
        "classes": home / "classes",
        "lib": home / "lib",
        "the class": home / "classes" / "MpxjToMspdi.class",
        "a jar": home / "lib" / "mpxj-0.jar",
        "the folder above": machine.app,
        "another's folder": home,
    }[where]
    if where == "another's folder":
        _give_away(place, monkeypatch)
    else:
        place.chmod(place.stat().st_mode | stat.S_IWOTH)  # anyone may write it
    cap = mpp_bridge.capability()
    assert (cap.available, cap.java, cap.mpxj) == (False, None, None)
    assert cap.reason.startswith(
        f"The .mpp converter at {home} cannot be used: {place} can be changed by another user of "
        "this computer, so the converter is not run. Keep the mpxj folder where only you can "
        "change it. "
    )
    with pytest.raises(BridgeError) as refused:
        mpp_bridge.convert(MPP, NAME)
    assert str(refused.value) == cap.reason
    assert spy.calls == [] and machine.left() == []


@fake_jvm
@posix_only
def test_a_sticky_folder_above_the_converter_like_tmp_is_no_door(
    machine: Machine, monkeypatch: pytest.MonkeyPatch
) -> None:
    """In a sticky folder (``/tmp``) others may add names but not rename or remove this user's:
    the converter below it stays this user's own. The converter folder ITSELF gets no such pass
    (a jar anyone adds to ``lib`` is loaded)."""
    _java, home = machine.ready(monkeypatch)
    machine.app.chmod(0o1777)
    assert mpp_bridge.capability().available
    home.chmod(0o1777)
    assert mpp_bridge.capability().reason.startswith(
        f"The .mpp converter at {home} cannot be used: {home} can be changed by another user"
    )


def _through_a_link(machine: Machine, mode: int) -> tuple[Path, Path]:
    """``safe jars`` (this user's, 0755) holds the jar; ``srv`` holds a LINK ``l`` to it; ``srv``
    gets ``mode``. Returns ``(srv, the path through it)``."""
    safe = machine.root / "safe jars"
    safe.mkdir()
    (safe / "extra.jar").write_bytes(b"PK\x05\x06" + bytes(18))
    srv = machine.root / "srv"
    srv.mkdir()
    (srv / "l").symlink_to(safe)
    safe.chmod(0o755)
    srv.chmod(mode)
    return srv, srv / "l" / "extra.jar"


@fake_jvm
@posix_only
@pytest.mark.parametrize(
    ("mode", "available"),
    [(0o777, False), (0o755, True), (0o1777, True)],
    ids=["world-writable", "this user's own", "sticky"],
)
def test_a_jar_reached_through_a_link_in_another_users_folder_is_refused(
    mode: int, available: bool, machine: Machine, monkeypatch: pytest.MonkeyPatch
) -> None:
    """C6 (session 2): ``lib/extra.jar`` links to ``srv/l/extra.jar``, where ``l`` is ITSELF a link
    kept in ``srv``. The real path is safe, but whoever can write ``srv`` can swap ``l`` and so the
    jar the JVM opens (proven with the kernel: another uid replaced such a link). Every link met on
    the way is judged — its folder with every folder above it. Seen red on ``810cbabe``."""
    _java, home = machine.ready(monkeypatch)
    srv, through = _through_a_link(machine, mode)
    (home / "lib" / "extra.jar").symlink_to(through)
    # lane CONV: the jar reached through the link is part of THIS machine's pinned converter
    monkeypatch.setitem(mpp_bridge._PIN, "lib/extra.jar", hashlib.sha256(FAKE_JAR).hexdigest())
    cap = mpp_bridge.capability()
    assert cap.available is available
    if not available:
        assert cap.reason.startswith(
            f"The .mpp converter at {home} cannot be used: {srv} can be changed by another user"
        )


@pytest.mark.skipif(
    os.name != "posix" or os.geteuid() != 0, reason="giving a link to another uid needs root"
)
@fake_jvm
def test_a_link_another_user_owns_is_refused_even_in_a_sticky_folder(
    machine: Machine, monkeypatch: pytest.MonkeyPatch
) -> None:
    """C6 (session 2): in a sticky folder an entry's OWNER may replace it, so a link there that
    another uid owns is theirs to repoint: refused by name. Seen red on ``810cbabe``."""
    _java, home = machine.ready(monkeypatch)
    _srv, through = _through_a_link(machine, 0o1777)
    os.lchown(through.parent, 4242, -1)
    (home / "lib" / "extra.jar").symlink_to(through)
    assert mpp_bridge.capability().reason.startswith(
        f"The .mpp converter at {home} cannot be used: {through.parent} can be changed"
    )


@posix_only
def test_links_are_followed_as_the_kernel_follows_them(tmp_path: Path) -> None:
    """The walk behind C6 — the SAME function the product's importer carries (one design) — against
    a chain whose answer is known by construction: relative, absolute, and through ``..``, met in
    that order. Seen red on ``810cbabe`` (no such walk)."""
    for name in ("a", "b", "c", "d", "safe"):
        (tmp_path / name).mkdir()
    (tmp_path / "safe" / "x.jar").write_bytes(b"PK")
    (tmp_path / "a" / "l1").symlink_to("../b/l2")
    (tmp_path / "b" / "l2").symlink_to(tmp_path / "c" / "l3")
    (tmp_path / "c" / "l3").symlink_to("../d/../safe")
    path = tmp_path / "a" / "l1" / "x.jar"
    assert os.path.realpath(path) == os.path.realpath(tmp_path / "safe" / "x.jar")
    real = Path(os.path.realpath(tmp_path))
    assert mpp_bridge._links_on_the_way(path) == [
        real / "a" / "l1",
        real / "b" / "l2",
        real / "c" / "l3",
    ]


def test_the_walk_behind_c6_is_one_text_in_the_product_and_the_bridge() -> None:
    """G22: ``_links_on_the_way`` is ONE design in two modules — the product's importer
    (``importers/mpp_mpxj.py``, ADR-0550's amendment C6) and this bridge — so its text is held
    byte-identical, and every name it reads (``os``, ``errno``, ``Path``, ``_MAX_LINKS``, the
    builtins) is bound to the same thing in both: the same text over different globals would be
    two designs. A change to one copy alone fails here by name; carry it to the other.

    Seen red: one word of the product's docstring changed; the bridge's ``_MAX_LINKS`` changed
    (the text then identical); a statement of the bridge's walk changed."""
    product, bridge = mpp_mpxj._links_on_the_way, mpp_bridge._links_on_the_way
    assert inspect.getsource(bridge) == inspect.getsource(product), (
        "importers/mpp_mpxj.py and lodestar/mpp_bridge.py no longer carry the same "
        "_links_on_the_way (G22, ADR-0550 C6): carry the change to both"
    )
    reads_product, reads_bridge = inspect.getclosurevars(product), inspect.getclosurevars(bridge)
    assert set(reads_bridge.globals) == {"os", "errno", "Path", "_MAX_LINKS"}
    assert reads_bridge.globals == reads_product.globals
    assert reads_bridge.builtins == reads_product.builtins
    assert reads_bridge.nonlocals == reads_product.nonlocals == {}


@fake_jvm
@posix_only
@pytest.mark.parametrize(
    ("group", "members", "primary", "shared", "usable"),
    [
        ("operator", [], True, False, True),  # the owner's private group: umask 002 makes it g+w
        ("staff", [], True, False, False),  # a group named for no one in particular
        ("operator", ["someone"], True, False, False),  # a private group that lists someone else
        ("operator", [], False, False, False),  # not the owner's primary group
        # the stage-A re-check (AV-05): ANOTHER account's primary group too (`useradd -g operator
        # bob`) — a primary group is listed in no member list; only the password database tells
        ("operator", [], True, True, False),
    ],
)
def test_a_group_writable_converter_is_refused_unless_the_group_is_its_owners_own(
    group: str,
    members: list[str],
    primary: bool,
    shared: bool,
    usable: bool,
    machine: Machine,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    import grp
    import pwd

    _java, home = machine.ready(monkeypatch)
    home.chmod(home.stat().st_mode | stat.S_IWGRP)
    uid, gid = home.stat().st_uid, home.stat().st_gid
    owner = types.SimpleNamespace(
        pw_name="operator", pw_uid=uid, pw_gid=gid if primary else gid + 1
    )
    # the whole password database, as the bridge must now read it: the owner, an alias of the
    # owner (same account, another name), and one other account
    alias = types.SimpleNamespace(pw_name="op-alias", pw_uid=uid, pw_gid=gid)
    bob = types.SimpleNamespace(pw_name="bob", pw_uid=uid + 1, pw_gid=gid if shared else gid + 2)
    named = types.SimpleNamespace(gr_name=group, gr_mem=members)
    monkeypatch.setattr(pwd, "getpwuid", lambda _uid: owner)
    monkeypatch.setattr(pwd, "getpwall", lambda: [owner, alias, bob])
    monkeypatch.setattr(grp, "getgrgid", lambda _gid: named)
    cap = mpp_bridge.capability()
    assert cap.available is usable, cap.reason
    if not usable:
        assert cap.reason.startswith(f"The .mpp converter at {home} cannot be used: {home} can ")


_JAR = b"PK\x05\x06" + bytes(18)
_CLASS = bytes.fromhex("cafebabe0000003d")


@fake_jvm
@posix_only
@pytest.mark.parametrize(
    "where",
    [
        "an upper-case jar",
        "a mixed-case jar",
        "a hidden jar",
        "a folder named like a jar",
        "a class in a folder named like a jar",
        "a folder in classes",
        "a class deep in classes",
        "a resource in classes",
        "a link in classes to a folder anyone may change",
        "a class in a folder a link in classes leads to",
    ],
)
def test_everything_the_jvm_may_load_code_from_is_judged(
    where: str, machine: Machine, monkeypatch: pytest.MonkeyPatch, spy: Spy
) -> None:
    """The stage-A re-check (AV-04): the bridge judged the ``lib/*.jar`` FILES and the one class,
    but Java's ``lib/*`` takes every ``.jar`` and ``.JAR`` — hidden ones too, and a FOLDER so
    named, as a folder of classes — and the class path's ``classes`` entry is that whole folder,
    every sub-folder of it (measured with a real JDK 21: a real JVM ran another user's class from
    a 0666 ``A.JAR`` and from a 0777 ``classes/org``). Now every one of them is judged: a
    ``.jar`` in ANY case (a superset of Linux's two; Windows may match without regard to case),
    a folder all the way down, a link where it really leads."""
    _java, home = machine.ready(monkeypatch)
    lib, classes = home / "lib", home / "classes"
    if where == "an upper-case jar":
        place = lib / "A.JAR"
        place.write_bytes(_JAR)
    elif where == "a mixed-case jar":
        place = lib / "x.Jar"
        place.write_bytes(_JAR)
    elif where == "a hidden jar":
        place = lib / ".hidden.jar"
        place.write_bytes(_JAR)
    elif where == "a folder named like a jar":
        place = lib / "exploded.jar"
        place.mkdir()
    elif where == "a class in a folder named like a jar":
        (lib / "exploded.jar" / "org").mkdir(parents=True)
        place = lib / "exploded.jar" / "org" / "Planted.class"
        place.write_bytes(_CLASS)
    elif where == "a folder in classes":
        place = classes / "org"
        place.mkdir()
    elif where == "a class deep in classes":
        (classes / "org" / "mpxj" / "reader").mkdir(parents=True)
        place = classes / "org" / "mpxj" / "reader" / "UniversalProjectReader.class"
        place.write_bytes(_CLASS)
    elif where == "a resource in classes":
        (classes / "META-INF" / "services").mkdir(parents=True)
        place = classes / "META-INF" / "services" / "java.nio.file.spi.FileSystemProvider"
        place.write_text("org.example.Planted\n", encoding="utf-8")
    elif where == "a link in classes to a folder anyone may change":
        place = machine.root / "shared org"
        place.mkdir()
        (classes / "org").symlink_to(place)
    else:  # the folder the link leads to is safe; a class INSIDE it is not
        (machine.root / "elsewhere org").mkdir()
        (classes / "org").symlink_to(machine.root / "elsewhere org")
        place = machine.root / "elsewhere org" / "Planted.class"
        place.write_bytes(_CLASS)
    place.chmod(place.stat().st_mode | stat.S_IWOTH)  # anyone may write it
    cap = mpp_bridge.capability()
    assert (cap.available, cap.java, cap.mpxj) == (False, None, None)
    assert cap.reason.startswith(
        f"The .mpp converter at {home} cannot be used: {place} can be changed by another user of "
        "this computer, so the converter is not run. "
    ), cap.reason
    assert spy.calls == []


@fake_jvm
@posix_only
def test_a_converter_folder_whose_contents_cannot_be_listed_is_refused_by_name(
    machine: Machine, monkeypatch: pytest.MonkeyPatch, spy: Spy
) -> None:
    """What cannot be listed cannot be vouched for: a folder of the converter whose entries this
    user cannot read (here a sub-folder of ``classes``; the listing refused as the system would)
    refuses the converter, naming why — the JVM can still open a class in it by name."""
    _java, home = machine.ready(monkeypatch)
    hidden = home / "classes" / "org"
    hidden.mkdir()
    real_listdir = os.listdir

    def listdir(path: Any = ".") -> list[str]:
        if os.fspath(path) == str(hidden):
            raise PermissionError(13, "Permission denied", str(path))
        return real_listdir(path)

    monkeypatch.setattr(os, "listdir", listdir)
    cap = mpp_bridge.capability()
    assert (cap.available, cap.java, cap.mpxj) == (False, None, None)
    assert cap.reason.startswith(
        f"The .mpp converter at {home} cannot be used: {hidden} cannot be read (Permission "
        "denied), so what is in it cannot be vouched for. Keep the mpxj folder where only you "
        "can change it. "
    ), cap.reason
    assert spy.calls == []


@fake_jvm
@posix_only
def test_what_the_jvm_never_loads_from_lib_is_not_judged(
    machine: Machine, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The other side of that rule: a file in ``lib`` that ``lib/*`` does not take (a note, a zip,
    a name that only contains ".jar") is no part of the converter, so anyone being able to change
    it refuses nothing — ``lib`` itself, which decides what is in it, is judged."""
    _java, home = machine.ready(monkeypatch)
    for name in ("README.txt", "old.zip", "mpxj-0.jar.bak", "jar"):
        (home / "lib" / name).write_bytes(b"not code")
        (home / "lib" / name).chmod(0o666)
    assert mpp_bridge.capability().available


#: A Linux POSIX ACL entry's tags, as the kernel stores them (``linux/posix_acl_xattr.h``).
_ACL_TAG = {"user_obj": 1, "user": 2, "group_obj": 4, "group": 8, "mask": 16, "other": 32}
#: An account (and a group) that is neither this test's nor root's.
OTHER_ID = 4242 + (os.getuid() if hasattr(os, "getuid") else 0)


def _acl(*entries: tuple[str, int | None, int]) -> bytes:
    """A POSIX ACL as Linux keeps it in its xattr: version 2, then every entry — tag, permissions
    (read 4, write 2, execute 1), id — little-endian, in the order the kernel requires."""
    data = struct.pack("<I", 2)
    for tag, who, perm in sorted(
        entries, key=lambda e: (_ACL_TAG[e[0]], -1 if e[1] is None else e[1])
    ):
        data += struct.pack("<HHI", _ACL_TAG[tag], perm, 0xFFFFFFFF if who is None else who)
    return data


def _writable_by(who: int, *, folder: bool, mask: int | None = None) -> bytes:
    """An ACL that gives ``who`` (a user) write; ``mask`` defaults to letting it through."""
    full = 7 if folder else 6
    some = 5 if folder else 4
    return _acl(
        ("user_obj", None, full),
        ("user", who, full),
        ("group_obj", None, some),
        ("mask", None, full if mask is None else mask),
        ("other", None, some),
    )


def _read_only_for(who: int) -> bytes:
    """An ACL that names ``who`` (a user) but lets it only read — under a mask that would let a
    write through."""
    return _acl(
        ("user_obj", None, 6),
        ("user", who, 4),
        ("group_obj", None, 4),
        ("mask", None, 6),
        ("other", None, 4),
    )


def _set_acl(place: Path, data: bytes, *, default: bool = False) -> None:
    """Give ``place`` that ACL through the kernel, as ``setfacl`` does. Where the file system
    takes none, there is nothing such a rule could see: the test is skipped, saying so."""
    attribute = "system.posix_acl_default" if default else "system.posix_acl_access"
    if not hasattr(os, "setxattr"):
        pytest.skip("POSIX ACLs are read on Linux only")
    try:
        os.setxattr(place, attribute, data)
    except OSError as exc:
        pytest.skip(f"this file system takes no POSIX ACL ({exc.strerror})")
    assert os.getxattr(place, attribute) == data  # the kernel holds it as it was given


@fake_jvm
@posix_only
@pytest.mark.parametrize(
    "where",
    [
        "a jar",
        "the class",
        "the folder",
        "lib, for what is made in it",
        "classes, for what is made in it",
        "the folder above",
    ],
)
def test_a_converter_an_acl_lets_another_user_change_is_refused_by_name(
    where: str, machine: Machine, monkeypatch: pytest.MonkeyPatch, spy: Spy
) -> None:
    """The stage-A re-check (AV-02): the rule read the mode bits only — and with an ACL the group
    bits are the MASK, so ``setfacl -m u:nobody:rw`` on a jar of the operator's own passed, and a
    real JVM then ran user nobody's class as the operator. Now an ACL entry that gives write to
    anyone but the owner refuses the place by name, exactly as a mode bit does — and so does a
    folder's DEFAULT ACL, which hands that write to everything made in the folder later."""
    _java, home = machine.ready(monkeypatch)
    place, default = {
        "a jar": (home / "lib" / "mpxj-0.jar", False),
        "the class": (home / "classes" / "MpxjToMspdi.class", False),
        "the folder": (home, False),
        "lib, for what is made in it": (home / "lib", True),
        "classes, for what is made in it": (home / "classes", True),
        "the folder above": (machine.app, False),
    }[where]
    _set_acl(place, _writable_by(OTHER_ID, folder=place.is_dir()), default=default)
    cap = mpp_bridge.capability()
    assert (cap.available, cap.java, cap.mpxj) == (False, None, None)
    assert cap.reason.startswith(
        f"The .mpp converter at {home} cannot be used: {place} can be changed by another user of "
        "this computer, so the converter is not run. "
    ), cap.reason
    with pytest.raises(BridgeError):
        mpp_bridge.convert(MPP, NAME)
    assert spy.calls == [] and machine.left() == []


@fake_jvm
@posix_only
@pytest.mark.parametrize(
    "entry",
    [
        "another user, read only",
        "another user's write, masked off",
        "this user",
        "root",
        "another user, on a sticky folder above",
    ],
)
def test_an_acl_that_lets_nobody_else_change_the_place_refuses_nothing(
    entry: str, machine: Machine, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The other side: an ACL refuses a place only for a write it really gives — after the mask,
    as the kernel applies it — to someone but this user and root; on a sticky folder ABOVE the
    converter it is no door, exactly as the mode's write bits are not. And with an ACL the mode's
    group bits are the MASK, not a group's write: the owning group here is no private group, so
    reading those bits as the group's would refuse a jar no group can write."""
    import grp

    staff = types.SimpleNamespace(gr_name="staff", gr_mem=["someone"])
    monkeypatch.setattr(grp, "getgrgid", lambda _gid: staff)
    _java, home = machine.ready(monkeypatch)
    jar = home / "lib" / "mpxj-0.jar"
    if entry == "another user, read only":
        _set_acl(jar, _read_only_for(OTHER_ID))
    elif entry == "another user's write, masked off":
        _set_acl(jar, _writable_by(OTHER_ID, folder=False, mask=4))
    elif entry in ("this user", "root"):
        _set_acl(jar, _writable_by(os.geteuid() if entry == "this user" else 0, folder=False))
    else:
        machine.app.chmod(0o1755)
        _set_acl(machine.app, _writable_by(OTHER_ID, folder=True))
        assert machine.app.stat().st_mode & stat.S_ISVTX
    cap = mpp_bridge.capability()
    assert cap.available, cap.reason


@fake_jvm
@posix_only
def test_a_java_an_acl_lets_another_user_change_is_never_run(
    machine: Machine, monkeypatch: pytest.MonkeyPatch, spy: Spy
) -> None:
    """The same rule for Java: asking a Java its version RUNS it, so one whose program an ACL
    lets another user rewrite is refused by name, unrun."""
    machine.mpxj(machine.app / "mpxj")
    java = machine.java(machine.root / "acl java" / "bin" / "java")
    _set_acl(java, _writable_by(OTHER_ID, folder=True))
    monkeypatch.setenv("LODESTAR_JAVA", str(java))
    cap = mpp_bridge.capability()
    assert (cap.available, cap.java) == (False, None)
    assert cap.reason.startswith(
        f"LODESTAR_JAVA points to {java}, but {java} can be changed by another user of this "
        "computer, so it was not run; "
    ), cap.reason
    assert spy.calls == [] and calls(java) == []


def _entry_case(case: str, me: int, own_group: int) -> tuple[bytes | OSError, bool]:
    """The ACL the kernel would hand over for ``case`` (or the error it would raise), and whether
    it lets someone but this user and root write."""
    owner_only = [("user_obj", None, 6), ("other", None, 4)]
    cases: dict[str, tuple[bytes | OSError, bool]] = {
        "a named user who may write": (_writable_by(OTHER_ID, folder=False), True),
        "a named user whose write the mask takes away": (
            _writable_by(OTHER_ID, folder=False, mask=4),
            False,
        ),
        "a named user who may only read": (_read_only_for(OTHER_ID), False),
        "this user, named": (_writable_by(me, folder=False), False),
        "root, named": (_writable_by(0, folder=False), False),
        "a named group that is not the owner's own": (
            _acl(*owner_only, ("group_obj", None, 4), ("group", OTHER_ID, 6), ("mask", None, 6)),
            True,
        ),
        "the owner's own group, named": (
            _acl(*owner_only, ("group_obj", None, 4), ("group", own_group, 6), ("mask", None, 6)),
            False,
        ),
        "the owning group, through the mask": (
            _acl(*owner_only, ("user", OTHER_ID, 4), ("group_obj", None, 6), ("mask", None, 6)),
            True,
        ),
        "the owning group, its write masked off": (
            _acl(*owner_only, ("user", OTHER_ID, 4), ("group_obj", None, 6), ("mask", None, 4)),
            False,
        ),
        "everyone else": (
            _acl(
                ("user_obj", None, 6),
                ("user", OTHER_ID, 4),
                ("group_obj", None, 4),
                ("mask", None, 4),
                ("other", None, 6),
            ),
            True,
        ),
        "an ACL of another version": (
            struct.pack("<I", 1) + _writable_by(OTHER_ID, folder=False, mask=4)[4:],
            True,
        ),
        "an ACL cut short": (_writable_by(OTHER_ID, folder=False, mask=4)[:-3], True),
        "an ACL that cannot be read": (OSError(errno.EACCES, "Permission denied"), True),
        "a file system without ACLs": (OSError(errno.EOPNOTSUPP, "Operation not supported"), False),
        "no ACL at all": (OSError(errno.ENODATA, "No data available"), False),
    }
    return cases[case]


_ENTRY_CASE_NAMES = (
    "a named user who may write",
    "a named user whose write the mask takes away",
    "a named user who may only read",
    "this user, named",
    "root, named",
    "a named group that is not the owner's own",
    "the owner's own group, named",
    "the owning group, through the mask",
    "the owning group, its write masked off",
    "everyone else",
    "an ACL of another version",
    "an ACL cut short",
    "an ACL that cannot be read",
    "a file system without ACLs",
    "no ACL at all",
)


@posix_only
@pytest.mark.parametrize("case", _ENTRY_CASE_NAMES)
@pytest.mark.parametrize("attribute", ["system.posix_acl_access", "system.posix_acl_default"])
def test_every_acl_entry_is_judged_as_the_kernel_applies_it(
    case: str, attribute: str, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Every kind of entry, through the mask as the kernel applies it, with the kernel's answer
    stood in for (``os.getxattr``), on a folder — which carries both ACLs: its own, and the
    DEFAULT one it hands to everything made in it later. An ACL that cannot be read, or is not
    one, cannot be vouched for, so it is named like a door; "no ACL" and "a file system without
    ACLs" are no door. Which group is the owner's own is stood in for too: that rule has tests of
    its own."""
    folder = tmp_path / "judged"
    folder.mkdir()
    folder.chmod(0o755)
    me, own_group = os.geteuid(), OTHER_ID + 1000  # never OTHER_ID, nor the folder's own group
    assert own_group != os.getgid()
    data, door = _entry_case(case, me, own_group)

    def kernel(path: Any, name: str, *, follow_symlinks: bool = True) -> bytes:
        assert follow_symlinks is False  # judged where it is, never through a link put there since
        if os.fspath(path) == str(folder) and name == attribute:
            if isinstance(data, OSError):
                raise data
            return data
        raise OSError(errno.ENODATA, "No data available")

    monkeypatch.setattr(os, "getxattr", kernel, raising=False)
    monkeypatch.setattr(mpp_bridge, "_owners_own_group", lambda _uid, gid: gid == own_group)
    assert mpp_bridge._foreign_writer(folder) == (str(folder) if door else "")


@fake_jvm
@posix_only
def test_a_java_another_user_can_change_is_never_run_not_even_asked_its_version(
    machine: Machine, monkeypatch: pytest.MonkeyPatch, spy: Spy
) -> None:
    """Asking a Java its version RUNS it — so one whose program, or a folder on the way to it,
    another user can change is judged first and passed over unrun; a pin to it is refused by
    name. A link is judged where it really leads."""
    machine.mpxj(machine.app / "mpxj")
    shared = machine.root / "shared"
    unsafe = machine.java(shared / "java")
    shared.chmod(0o777)  # anyone may put a program there
    monkeypatch.setenv("PATH", str(shared))
    cap = mpp_bridge.capability()
    assert (cap.available, cap.java) == (False, None)
    assert cap.reason.startswith(
        f"Java was found at {unsafe}, but {shared} can be changed by another user of this "
        "computer, so it was not run; the .mpp converter needs Java 17 or newer. "
    )
    assert spy.calls == [] and calls(unsafe) == []
    good = machine.java(machine.root / "Program Files" / "Java" / "jdk-21" / "bin" / "java.exe")
    cap = mpp_bridge.capability()
    assert (cap.available, cap.java) == (True, str(good))
    assert spy.asked() == [str(good)] and calls(unsafe) == []
    (machine.root / "safe").mkdir()
    (machine.root / "safe" / "java").symlink_to(unsafe)  # a safe folder, an unsafe program
    for pinned in (unsafe, machine.root / "safe" / "java"):
        monkeypatch.setenv("LODESTAR_JAVA", str(pinned))
        spy.calls.clear()
        cap = mpp_bridge.capability()
        assert (cap.available, cap.java) == (False, None)
        assert cap.reason.startswith(
            f"LODESTAR_JAVA points to {unsafe}, but {shared} can be changed by another user of "
            "this computer, so it was not run; the .mpp converter needs Java 17 or newer. "
            "Correct or remove that setting. "
        )
        assert spy.calls == [] and calls(unsafe) == []
    shared.chmod(0o755)
    unsafe.chmod(0o757)  # the program itself, writable by anyone
    monkeypatch.delenv("LODESTAR_JAVA")
    assert mpp_bridge.capability().java == str(good) and calls(unsafe) == []


# ── finding java ─────────────────────────────────────────────────────────────────────────────


@fake_jvm
def test_java_is_looked_for_in_the_documented_order(
    machine: Machine, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = machine.root
    machine.mpxj(machine.app / "tools" / "mpxj")  # tools/mpxj beside LODESTAR: tools/jre with it
    javas = {
        "LODESTAR_JAVA": machine.java(root / "pin lodestar" / "java"),
        "SF_JAVA": machine.java(root / "pin product" / "java"),
        "JAVA_HOME": machine.java(root / "java home" / "bin" / "java"),
        "PATH": machine.java(root / "on path" / "java"),
        "jre beside the archive": machine.java(machine.app / "jre" / "bin" / "java"),
        "jre beside the converter": machine.java(machine.app / "tools" / "jre" / "bin" / "java"),
        "an install folder": machine.java(
            root / "Program Files" / "Java" / "jdk-21.0.4+7" / "bin" / "java.exe"
        ),
    }
    monkeypatch.setenv("LODESTAR_JAVA", str(javas["LODESTAR_JAVA"]))
    monkeypatch.setenv("SF_JAVA", str(javas["SF_JAVA"]))
    monkeypatch.setenv("JAVA_HOME", str(root / "java home"))
    monkeypatch.setenv("PATH", str(root / "on path"))
    for source, expected in javas.items():
        assert mpp_bridge.capability().java == str(expected), source
        if source in PINS:
            monkeypatch.delenv(source)
        expected.unlink()
    gone = mpp_bridge.capability()
    assert (gone.available, gone.java) == (False, None)
    assert gone.mpxj == machine.app / "tools" / "mpxj"  # the converter WAS found
    assert gone.reason.startswith(
        "No Java runtime was found (checked LODESTAR_JAVA, SF_JAVA, JAVA_HOME, PATH, a jre "
        "folder beside LODESTAR and the standard install folders); the .mpp converter needs "
        "Java 17 or newer."
    )


@fake_jvm
def test_a_pin_may_name_the_java_folder_and_a_relative_one_is_made_absolute(
    machine: Machine, monkeypatch: pytest.MonkeyPatch
) -> None:
    machine.mpxj(machine.app / "mpxj")
    java = machine.java(machine.root / "jdk-21" / "bin" / "java")
    monkeypatch.setenv("LODESTAR_JAVA", str(machine.root / "jdk-21"))  # the folder, JAVA_HOME-style
    assert mpp_bridge.capability().java == str(java)
    monkeypatch.chdir(machine.root)
    monkeypatch.setenv("LODESTAR_JAVA", os.path.join("jdk-21", "bin", "java"))
    monkeypatch.setenv("LODESTAR_MPXJ", os.path.join("app", "mpxj"))
    cap = mpp_bridge.capability()
    assert (cap.java, cap.mpxj) == (str(java), machine.app / "mpxj")
    # the converter is started in ANOTHER working directory, where a relative path means nothing
    assert mpp_bridge.convert(MPP, NAME) == XML


@fake_jvm
def test_among_install_folders_the_newest_wins_by_number_not_by_spelling(
    machine: Machine, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The three places the product pools — user-scope installs, machine-wide installs and the
    POSIX JVM folders — are pooled here too: 21 beats 17 beats 9 wherever each one lives."""
    machine.mpxj(machine.app / "mpxj")
    local = machine.root / "LocalAppData"
    monkeypatch.setenv("LOCALAPPDATA", str(local))
    nine = machine.java(local / "Programs" / "Microsoft" / "jdk-9.0.4" / "bin" / "java.exe")
    newest = machine.java(
        machine.root / "posix" / "usr" / "lib" / "jvm" / "jdk-21.0.4+7" / "bin" / "java"
    )
    older = machine.java(
        machine.root / "Program Files" / "Java" / "jdk-17.0.2" / "bin" / "java.exe"
    )
    assert mpp_bridge.capability().java == str(newest)
    newest.unlink()
    assert mpp_bridge.capability().java == str(older)
    older.unlink()
    assert mpp_bridge.capability().java == str(nine)  # its folder says 9; it ANSWERS 21


@fake_jvm
def test_an_old_java_early_in_the_order_does_not_hide_a_usable_one_later(
    machine: Machine, monkeypatch: pytest.MonkeyPatch, spy: Spy
) -> None:
    """The product stops at the first java it finds and never asks its version: a Java 8 on PATH
    then loses the conversion at class load, with a good one sitting in a folder it scans."""
    machine.mpxj(machine.app / "mpxj")
    on_path = machine.java(machine.root / "on path" / "java", version="1.8.0_292")
    monkeypatch.setenv("PATH", str(machine.root / "on path"))
    good = machine.java(machine.root / "Program Files" / "Java" / "jdk-21" / "bin" / "java.exe")
    cap = mpp_bridge.capability()
    assert (cap.available, cap.java, cap.reason) == (True, str(good), "")
    assert spy.asked() == [str(on_path), str(good)]
    assert mpp_bridge.convert(MPP, NAME) == XML and len(conversions(good)) == 1
    assert conversions(on_path) == []
    good.unlink()  # with nothing usable left, the sentence names the first one found
    assert mpp_bridge.capability().reason.startswith(f"Java 8 was found at {on_path}; ")


@fake_jvm
@pytest.mark.parametrize("pin", ["LODESTAR_JAVA", "SF_JAVA"])
@pytest.mark.parametrize(
    ("spec", "said"),
    [
        pytest.param({"version": "11.0.20"}, "which is Java 11", id="too-old"),
        pytest.param(
            {"banner": "no version here\n"},
            "but its version could not be read (it printed no version)",
            id="no-version",
        ),
    ],
)
def test_a_pinned_java_that_cannot_be_used_is_refused_by_name_never_passed_over(
    pin: str,
    spec: dict[str, Any],
    said: str,
    machine: Machine,
    monkeypatch: pytest.MonkeyPatch,
    spy: Spy,
) -> None:
    """A pin names THE Java to use (LODESTAR 2.5, the lead's ruling on the stage-A flag): one that
    is too old or will not say its version is refused by name — a usable Java elsewhere is not
    quietly used in its place, and nothing but the pin is asked."""
    home = machine.mpxj(machine.app / "mpxj")
    pinned = machine.java(machine.root / "pinned" / "bin" / "java", **spec)
    good = machine.java(machine.root / "on path" / "java")
    monkeypatch.setenv("PATH", str(machine.root / "on path"))
    monkeypatch.setenv(pin, str(pinned))
    cap = mpp_bridge.capability()
    assert (cap.available, cap.java, cap.mpxj) == (False, None, home)
    assert cap.reason.startswith(
        f"{pin} points to {pinned}, {said}; the .mpp converter needs Java 17 or newer. Correct "
        "or remove that setting. "
    )
    assert spy.asked() == [str(pinned)]
    with pytest.raises(BridgeError) as refused:
        mpp_bridge.convert(MPP, NAME)
    assert str(refused.value) == cap.reason
    assert calls(good) == [] and conversions(pinned) == [] and machine.left() == []


@fake_jvm
def test_the_first_java_pin_that_is_set_is_the_answer(
    machine: Machine, monkeypatch: pytest.MonkeyPatch, spy: Spy
) -> None:
    """``LODESTAR_JAVA`` set: ``SF_JAVA`` is not consulted, however good the Java it names."""
    machine.mpxj(machine.app / "mpxj")
    old = machine.java(machine.root / "old" / "java", version="1.8.0_292")
    good = machine.java(machine.root / "good" / "java")
    monkeypatch.setenv("LODESTAR_JAVA", str(old))
    monkeypatch.setenv("SF_JAVA", str(good))
    assert mpp_bridge.capability().reason.startswith(
        f"LODESTAR_JAVA points to {old}, which is Java 8; "
    )
    assert spy.asked() == [str(old)] and calls(good) == []
    monkeypatch.delenv("LODESTAR_JAVA")
    assert mpp_bridge.capability().java == str(good)


@fake_jvm
def test_one_java_reached_by_two_routes_is_asked_once(
    machine: Machine, monkeypatch: pytest.MonkeyPatch, spy: Spy
) -> None:
    machine.mpxj(machine.app / "mpxj")
    real = machine.java(machine.root / "jdk-11" / "bin" / "java", version="11.0.20")
    (machine.root / "on path").mkdir()
    (machine.root / "on path" / "java").symlink_to(real)  # /usr/bin/java -> the JDK's own
    monkeypatch.setenv("JAVA_HOME", str(machine.root / "jdk-11"))
    monkeypatch.setenv("PATH", str(machine.root / "on path"))
    assert not mpp_bridge.capability().available
    assert spy.asked() == [str(real)]


# ── the version the converter needs ──────────────────────────────────────────────────────────


def test_the_java_asked_for_is_the_one_the_committed_converter_class_needs() -> None:
    """A class file states the Java it was compiled for (major 61 = Java 17); the number in the
    module and in every sentence is read against the committed file, not typed twice."""
    header = (VENDORED / "classes" / "MpxjToMspdi.class").read_bytes()[:8]
    assert header[:4] == bytes.fromhex("cafebabe")
    assert int.from_bytes(header[6:8], "big") - 44 == mpp_bridge.MIN_JAVA == 17


@pytest.mark.parametrize(
    ("text", "major"),
    [
        (banner("21.0.13.1"), 21),
        (banner("17.0.9"), 17),
        (banner("11.0.20"), 11),
        (banner("1.8.0_292", launcher="java"), 8),
        (banner("1.7.0_80", launcher="java"), 7),
        (banner("9"), 9),
        (banner("22-ea"), 22),
        ('java version "21.0.1" 2023-10-17 LTS\r\nJava(TM) SE Runtime Environment\r\n', 21),
        ('Picked up _JAVA_OPTIONS: -Dnote=old version "8" kept\nopenjdk version "17.0.2"\n', 17),
        ("Picked up JAVA_TOOL_OPTIONS: -Dhttps.proxyPort=37135\n", None),
        ('openjdk version "internal"\n', None),
        ("The operation couldn't be completed. Unable to locate a Java Runtime.\n", None),
        ("", None),
    ],
)
def test_the_version_is_read_from_the_line_that_states_it(text: str, major: int | None) -> None:
    assert mpp_bridge._java_major(text) == major


@fake_jvm
@pytest.mark.parametrize(
    ("version", "said"),
    [("11.0.20", "Java 11"), ("1.8.0_292", "Java 8"), ("16.0.2", "Java 16")],
)
def test_a_java_older_than_the_converter_needs_is_named_with_where_it_is(
    version: str, said: str, machine: Machine, monkeypatch: pytest.MonkeyPatch
) -> None:
    home = machine.mpxj(machine.app / "mpxj")
    java = machine.java(machine.root / "on path" / "java", version=version)
    monkeypatch.setenv("PATH", str(machine.root / "on path"))
    cap = mpp_bridge.capability()
    assert (cap.available, cap.java, cap.mpxj) == (False, None, home)
    assert cap.reason.startswith(
        f"{said} was found at {java}; the .mpp converter needs Java 17 or newer. "
    )
    with pytest.raises(BridgeError) as refused:
        mpp_bridge.convert(MPP, NAME)
    assert str(refused.value) == cap.reason
    assert conversions(java) == [] and machine.left() == []  # nothing started, nothing written


@fake_jvm
@pytest.mark.parametrize(
    ("spec", "why"),
    [
        ({"banner": "garbage, no version here 99\n"}, "it printed no version"),
        ({"banner": ""}, "it printed no version"),
        ({"version_sleep": 30}, "it did not answer within 1.5 seconds"),
    ],
)
def test_a_java_whose_version_cannot_be_read_is_named_with_why(
    spec: dict[str, Any], why: str, machine: Machine, monkeypatch: pytest.MonkeyPatch
) -> None:
    machine.mpxj(machine.app / "mpxj")
    monkeypatch.setattr(mpp_bridge, "VERSION_TIMEOUT_S", 1.5)
    java = machine.java(machine.root / "on path" / "java", **spec)
    monkeypatch.setenv("PATH", str(machine.root / "on path"))
    cap = mpp_bridge.capability()
    assert not cap.available and cap.java is None
    assert cap.reason.startswith(
        f"Java was found at {java}, but its version could not be read ({why}); the .mpp "
        "converter needs Java 17 or newer. "
    )


@fake_jvm
def test_a_file_that_is_no_program_is_named_and_a_pin_that_names_nothing_is_named(
    machine: Machine, monkeypatch: pytest.MonkeyPatch
) -> None:
    machine.mpxj(machine.app / "mpxj")
    (machine.root / "on path").mkdir()
    (machine.root / "on path" / "java").write_text("not a program\n", encoding="utf-8")
    (machine.root / "on path" / "java").chmod(0o755)
    monkeypatch.setenv("PATH", str(machine.root / "on path"))
    reason = mpp_bridge.capability().reason
    assert reason.startswith(
        f"Java was found at {machine.root / 'on path' / 'java'}, but its version could not be "
        "read (it could not be started); "
    )
    monkeypatch.setenv("LODESTAR_JAVA", str(machine.root / "nowhere"))
    reason = mpp_bridge.capability().reason  # the FIRST thing in the order is what is named
    assert reason.startswith(
        f"LODESTAR_JAVA points to {machine.root / 'nowhere'}, which is not a Java program; the "
        ".mpp converter needs Java 17 or newer. "
    )


@fake_jvm
def test_nonsense_in_every_setting_is_a_sentence_never_an_exception(
    machine: Machine, monkeypatch: pytest.MonkeyPatch
) -> None:
    """``capability()`` is asked while a page is drawn: whatever the environment holds, it
    answers with a ``Capability``."""
    machine.mpxj(machine.app / "mpxj")
    (machine.root / "a file").write_text("x", encoding="utf-8")
    for var in ("LODESTAR_JAVA", "SF_JAVA", "JAVA_HOME", "LOCALAPPDATA"):
        monkeypatch.setenv(var, str(machine.root / "a file" / "below a file"))
    monkeypatch.setenv("PATH", f"{machine.root / 'a file'}{os.pathsep}relative{os.pathsep}")
    cap = mpp_bridge.capability()
    assert (cap.available, cap.java, cap.mpxj) == (False, None, machine.app / "mpxj")
    assert cap.reason.startswith("LODESTAR_JAVA points to ")
    for var in ("LODESTAR_MPXJ", "SF_MPXJ_HOME"):
        monkeypatch.setenv(var, str(machine.root / "a file" / "below a file"))
    cap = mpp_bridge.capability()
    assert (cap.available, cap.mpxj) == (False, None)
    assert cap.reason.startswith("The .mpp converter was not found: LODESTAR_MPXJ points to ")


@fake_jvm
def test_a_version_banner_on_stdout_is_read_and_nothing_reaches_the_console(
    machine: Machine, monkeypatch: pytest.MonkeyPatch, capfd: pytest.CaptureFixture[str]
) -> None:
    _java, home = machine.ready(
        monkeypatch,
        banner="",
        banner_stdout=banner("21.0.4"),
        # what the real JVM says during a GOOD conversion here: one line on each stream
        stdout="2026-12-01T22:17:18Z main ERROR Log4j API could not find a logging provider.\n",
        stderr="Picked up JAVA_TOOL_OPTIONS: -Dhttps.proxyHost=127.0.0.1\n",
    )
    assert mpp_bridge.capability().available
    assert mpp_bridge.convert(MPP, NAME) == XML
    # PIN MOVED BY NAME (lane CONV, R-139 D4 (b)): the console carries ONE line of LODESTAR's own
    # per conversion — the converter's folder and its class's hash — and still NOTHING a JVM
    # says. Was: ``assert capfd.readouterr() == ("", "")``.
    own = hashlib.sha256(FAKE_CLASS).hexdigest()[:16]
    assert capfd.readouterr() == (
        f"Read with the .mpp converter at {home} (MpxjToMspdi.class sha256 {own}…), the "
        "converter this LODESTAR was built with.\n",
        "",
    )  # LODESTAR's console says which converter ran — and nothing whatever a JVM says


@fake_jvm
def test_every_reason_tells_the_operator_both_ways_forward(
    machine: Machine, monkeypatch: pytest.MonkeyPatch
) -> None:
    reasons = [mpp_bridge.capability().reason]  # no converter
    machine.mpxj(machine.app / "mpxj")
    reasons.append(mpp_bridge.capability().reason)  # no java
    machine.java(machine.root / "on path" / "java", version="11.0.20")
    monkeypatch.setenv("PATH", str(machine.root / "on path"))
    reasons.append(mpp_bridge.capability().reason)  # a java too old
    monkeypatch.setenv("LODESTAR_MPXJ", str(machine.root / "nowhere"))
    reasons.append(mpp_bridge.capability().reason)  # a pinned converter that is not there
    assert len(set(reasons)) == 4
    for reason in reasons:
        assert (
            "Java 17 or newer" in reason and "mpxj folder" in reason and "beside LODESTAR" in reason
        )
        assert reason.endswith(
            "Or load the schedule with none of this: in MS Project choose File > Save As > XML "
            "Format and load that .xml file, which needs nothing but Python."
        )
        assert "\n" not in reason and "http" not in reason


# ── a relative path, and no working folder left to read it from (R10) ────────────────────────

#: What every R10 sentence says after naming the setting — the cause in the system's own words
#: for a folder that is not there, then the two things that work: the path written in full (a
#: Java is asked its version in a folder of its own, so the Java a full path names answers with
#: the working folder gone — the two controls below), or a working folder that exists to read the
#: relative path from, which is what a RELATIVE path needs.
_NO_FOLDER = (
    ", which is read from the folder LODESTAR was started in, and that folder cannot be read "
    f"({os.strerror(errno.ENOENT)}) — write it as a full path, or start LODESTAR again from a "
    "folder that exists"
)
_XML_WAY = (
    "Or load the schedule with none of this: in MS Project choose File > Save As > XML Format "
    "and load that .xml file, which needs nothing but Python."
)
#: What a refusal of the unpinned Java search adds when a setting was passed over for naming a
#: folder by no full path (B7b): the product's own words (ADR-0556's ``_no_java_reason``), in
#: LODESTAR's voice — each setting as written, and the one thing to do.
_PASSED_OVER = (
    "Passed over: {named} — each names a folder by a path that is not a full path on this "
    "system, which would be read from whatever folder LODESTAR was started in. Give the full "
    "path. "
)
#: The way forward every refusal of the Java search gives before the way that needs none of it.
_JAVA_WAY = (
    "Install Java 17 or newer, or set LODESTAR_JAVA to its java program (no admin rights? "
    "extract a portable Java 17+ zip into a folder named jre beside LODESTAR), and keep the "
    "mpxj folder beside LODESTAR. "
)


@contextmanager
def _working_folder_gone(box: Machine) -> Iterator[None]:
    """The process's working folder DELETED under it — as when the folder LODESTAR was started
    in is removed while it runs: ``os.getcwd()`` fails, and with it every reading of a relative
    path. A folder of this test's own beside the machine's ``cwd`` (which :meth:`Machine.left`
    goes on looking at), so that ``../x`` names the same place from either. A live working
    folder is back when the block ends, HOWEVER it ends: no later test inherits a dead one."""
    folder = box.root / "started here"
    folder.mkdir()
    os.chdir(folder)
    try:
        folder.rmdir()
        with pytest.raises(FileNotFoundError):
            os.getcwd()  # the premise, seen: this process has no working folder now
        yield
    finally:
        os.chdir(box.cwd)


def _one_line_both_ways_and_no_more_of_a_path(reason: str, box: Machine) -> None:
    """What every reason owes the operator — one line that ends with the way that needs none of
    this — and Law 1's part: of a path, an R10 sentence carries the setting AS IT WAS WRITTEN and
    nothing of this machine's folders (less than the refusals beside it, which name the place)."""
    assert reason.endswith(_XML_WAY) and "\n" not in reason and "http" not in reason
    assert str(box.root) not in reason


@fake_jvm
@posix_only
@pytest.mark.parametrize("pin", ["LODESTAR_MPXJ", "SF_MPXJ_HOME"])
def test_a_relative_converter_pin_is_refused_by_name_when_the_working_folder_is_gone(
    pin: str, machine: Machine, monkeypatch: pytest.MonkeyPatch, spy: Spy
) -> None:
    """R10 (the product's ADR-0553; measured here: ``os.path.abspath`` of the pin raised
    ``FileNotFoundError`` out of ``capability()``, which "never raises"). A pin is the answer or
    a refusal: the converter beside LODESTAR is not taken in its place, the path the kernel could
    still follow (``..`` of a deleted folder) is not followed unjudged, and nothing is run. With
    a folder that exists the same setting is made absolute and used — before, and again after."""
    machine.ready(monkeypatch)  # a usable converter beside LODESTAR, and a Java
    pinned = machine.mpxj(machine.root / "conv")
    written = os.path.join(os.pardir, "conv")
    monkeypatch.setenv(pin, written)
    assert mpp_bridge.capability().mpxj == pinned
    spy.calls.clear()
    with _working_folder_gone(machine):
        cap = mpp_bridge.capability()
        assert (cap.available, cap.java, cap.mpxj) == (False, None, None)
        assert cap.reason.startswith(
            f"The .mpp converter was not looked for: {pin} is set to a relative path ({written})"
            f"{_NO_FOLDER}. Keep the whole mpxj folder (classes and lib) beside LODESTAR.pyz, "
        )
        _one_line_both_ways_and_no_more_of_a_path(cap.reason, machine)
        with pytest.raises(BridgeError) as refused:
            mpp_bridge.convert(MPP, NAME)
        assert str(refused.value) == cap.reason
        assert spy.calls == []  # the converter comes BEFORE java: nothing was even asked
    assert machine.left() == []
    assert mpp_bridge.capability().mpxj == pinned  # nothing is remembered


@fake_jvm
@posix_only
@pytest.mark.parametrize("pin", ["LODESTAR_JAVA", "SF_JAVA"])
@pytest.mark.parametrize(
    "written",
    [
        pytest.param(os.path.join(os.pardir, "jdk-21", "bin", "java"), id="the-program"),
        pytest.param(os.path.join(os.pardir, "jdk-21"), id="the-java-folder"),
    ],
)
def test_a_relative_java_pin_is_refused_by_name_when_the_working_folder_is_gone(
    pin: str, written: str, machine: Machine, monkeypatch: pytest.MonkeyPatch, spy: Spy
) -> None:
    """The Java pins, in both forms a pin may take. G15 holds here too: the pin is THE Java — the
    usable one on PATH is not asked in its place, and the pin itself, which cannot be judged, is
    not run."""
    home = machine.mpxj(machine.app / "mpxj")
    java = machine.java(machine.root / "jdk-21" / "bin" / "java")
    elsewhere = machine.java(machine.root / "on path" / "java")
    monkeypatch.setenv("PATH", str(machine.root / "on path"))
    monkeypatch.setenv(pin, written)
    assert mpp_bridge.capability().java == str(java)
    spy.calls.clear()
    with _working_folder_gone(machine):
        cap = mpp_bridge.capability()
        assert (cap.available, cap.java, cap.mpxj) == (False, None, home)
        assert cap.reason.startswith(
            f"{pin} is set to a relative path ({written}){_NO_FOLDER}; the .mpp converter needs "
            "Java 17 or newer. Correct or remove that setting. "
        )
        _one_line_both_ways_and_no_more_of_a_path(cap.reason, machine)
        with pytest.raises(BridgeError) as refused:
            mpp_bridge.convert(MPP, NAME)
        assert str(refused.value) == cap.reason
        assert spy.calls == []
    assert calls(elsewhere) == [] and conversions(java) == [] and machine.left() == []
    assert mpp_bridge.capability().java == str(java)


def _each_question_in_a_folder_of_its_own(spy: Spy, box: Machine) -> list[str]:
    """F1: where every ``java -version`` the spy saw was asked — each in a private folder of its
    OWN in the temporary folder, named as a conversion's is (so one a killed LODESTAR left is
    swept), the fake java started THERE and found it this user's alone (0o700), and the folder
    gone afterwards. Returns the folders, in the order asked."""
    folders: list[str] = []
    for argv, kwargs in spy.calls:
        if argv[1:] != ["-version"]:
            continue
        folder = Path(kwargs["cwd"])
        assert folder.parent == box.systmp and mpp_bridge._TMP_NAME.fullmatch(folder.name)
        assert not os.path.lexists(folder)
        answered = [c for c in calls(Path(argv[0])) if c["argv"][1:] == ["-version"]]
        assert [c["cwd_mode"] for c in answered if c["cwd"] == str(folder)] == ["0o700"]
        folders.append(str(folder))
    assert folders and len(set(folders)) == len(folders)  # one folder per question
    return folders


@fake_jvm
@posix_only
@pytest.mark.parametrize("setting", ["JAVA_HOME", "PATH"])
def test_a_relative_unpinned_java_is_passed_over_and_named_when_the_working_folder_is_gone(
    setting: str, machine: Machine, monkeypatch: pytest.MonkeyPatch, spy: Spy
) -> None:
    """The two settings that are no pin and that, relative, were once read from the working
    folder — each raised ``FileNotFoundError`` when it was gone (``JAVA_HOME`` whatever it held,
    ``PATH`` through ``..``, which the kernel still follows out of a deleted folder). Since B7b
    (the product's ADR-0556) neither is read at all, the working folder there or not: a relative
    setting names a folder of the working folder, whatever is there, so it is never looked in and
    there is nothing for R10 to fail on. It is passed over like an unpinned Java that cannot be
    used (G16): the next Java in the order IS asked — in a folder of its own, so it answers
    (F1) — and is used when it qualifies; when none does, the sentence says what was found, then
    names the setting passed over, as written, and the one thing to do. Moved by name: this test
    pinned "a folder that exists: found, as ever" and R10's sentence for the setting ("… is set to
    a relative path (…), which is read from the folder LODESTAR was started in …") — the very
    behaviour B7b removes. Seen red on ``1b59ed73``: the relative setting's Java was the answer.
    The twin: the same folder by its full path is looked in, and its Java used."""
    home = machine.mpxj(machine.app / "mpxj")
    root = machine.root
    if setting == "JAVA_HOME":
        java = machine.java(root / "jdk-21" / "bin" / "java")
        written, full = os.path.join(os.pardir, "jdk-21"), root / "jdk-21"
    else:
        java = machine.java(root / "on path" / "java")
        written, full = os.path.join(os.pardir, "on path"), root / "on path"
    named = _PASSED_OVER.format(named=f"{setting} ({written})")
    monkeypatch.setenv(setting, written)
    cap = mpp_bridge.capability()  # a working folder that exists: the setting is not read
    assert (cap.available, cap.java, cap.mpxj) == (False, None, home)
    assert cap.reason == f"{_NO_JAVA}{named}{_JAVA_WAY}{_XML_WAY}"
    _one_line_both_ways_and_no_more_of_a_path(cap.reason, machine)
    assert spy.calls == [] and calls(java) == []
    later = machine.java(root / "Program Files" / "Java" / "jdk-21" / "bin" / "java.exe")
    spy.calls.clear()
    with _working_folder_gone(machine):
        assert mpp_bridge.capability() == Capability(True, str(later), home, "")
        assert spy.asked() == [str(later)]  # passed over: the next one was asked, and is used
        machine.java(later, version="11.0.20")  # and now no later Java qualifies
        spy.calls.clear()
        cap = mpp_bridge.capability()
        assert (cap.available, cap.java, cap.mpxj) == (False, None, home)
        assert cap.reason == (
            f"Java 11 was found at {later}; the .mpp converter needs Java 17 or newer. "
            f"{named}{_JAVA_WAY}{_XML_WAY}"
        )
        assert spy.asked() == [str(later)]  # passed over, not the answer: the next one was asked
        with pytest.raises(BridgeError) as refused:
            mpp_bridge.convert(MPP, NAME)
        assert str(refused.value) == cap.reason
    assert calls(java) == [] and conversions(later) == [] and machine.left() == []
    monkeypatch.setenv(setting, str(full))  # the twin: the same folder, its full path
    assert mpp_bridge.capability() == Capability(True, str(java), home, "")


@fake_jvm
@posix_only
@pytest.mark.parametrize(
    ("converter_pin", "java_pin"),
    [
        pytest.param("LODESTAR_MPXJ", "LODESTAR_JAVA", id="lodestar-pins"),
        pytest.param("SF_MPXJ_HOME", "SF_JAVA", id="product-pins"),
    ],
)
def test_full_path_pins_work_when_the_working_folder_is_gone(
    converter_pin: str,
    java_pin: str,
    machine: Machine,
    monkeypatch: pytest.MonkeyPatch,
    spy: Spy,
) -> None:
    """The control: R10's sentences are for a RELATIVE path only. With full paths the pinned
    converter is found and judged, and the pinned Java is found, judged and asked — in a private
    folder of its own (F1), so it ANSWERS, is used, and a .mpp converts with the working folder
    gone. Moved by name from ``…_are_read_as_before_when_the_working_folder_is_gone``, which
    pinned the sentence before F1: the question was started in the working folder, where a JVM
    does not start (OpenJDK 21: "Could not determine current working directory", exit 1; the
    fake java reads its working folder first too), so a CORRECT pin read as "its version could
    not be read (it printed no version) … Correct or remove that setting" — a false sentence."""
    machine.mpxj(machine.app / "mpxj")  # beside LODESTAR: the pin is the one found
    conv = machine.mpxj(machine.root / "conv")
    java = machine.java(machine.root / "jdk-21" / "bin" / "java")
    monkeypatch.setenv(converter_pin, str(conv))
    monkeypatch.setenv(java_pin, str(java))
    with _working_folder_gone(machine):
        assert mpp_bridge.capability() == Capability(True, str(java), conv, "")
        assert mpp_bridge.convert(MPP, NAME) == XML  # convert() asks again: once each
        assert spy.asked() == [str(java)] * 2
        assert [answer.returncode for answer in spy.answers] == [0, 0]
        _each_question_in_a_folder_of_its_own(spy, machine)
        (seen,) = conversions(java)
        assert Path(seen["cwd"]).parent == machine.systmp  # the conversion in a folder of ITS own
    assert machine.left() == []
    assert mpp_bridge.capability() == Capability(True, str(java), conv, "")


@fake_jvm
@posix_only
def test_full_path_unpinned_settings_work_when_the_working_folder_is_gone(
    machine: Machine, monkeypatch: pytest.MonkeyPatch, spy: Spy
) -> None:
    """The control for the three settings that are no pin: each holds a full path, so each is
    read in the documented order with the working folder gone, and the Java each names answers
    (F1: asked in a folder of its own) — the first one found is used, and with it gone the next.
    Moved by name from ``…_are_read_as_before_when_the_working_folder_is_gone``, which pinned the
    sentence before F1: none answered, and the sentence named the first one found as a Java
    whose version could not be read."""
    home = machine.mpxj(machine.app / "mpxj")
    root = machine.root
    first = machine.java(root / "jdk-21" / "bin" / "java")
    second = machine.java(root / "on path" / "java")
    third = machine.java(root / "Local" / "Programs" / "Java" / "jdk-25" / "bin" / "java.exe")
    monkeypatch.setenv("JAVA_HOME", str(root / "jdk-21"))
    monkeypatch.setenv("PATH", str(root / "on path"))
    monkeypatch.setenv("LOCALAPPDATA", str(root / "Local"))
    with _working_folder_gone(machine):
        assert mpp_bridge.capability() == Capability(True, str(first), home, "")
        first.unlink()
        assert mpp_bridge.capability() == Capability(True, str(second), home, "")
        second.unlink()
        assert mpp_bridge.capability() == Capability(True, str(third), home, "")
        assert spy.asked() == [str(first), str(second), str(third)]
        _each_question_in_a_folder_of_its_own(spy, machine)
    assert machine.left() == []
    assert mpp_bridge.capability() == Capability(True, str(third), home, "")


@fake_jvm
def test_where_lodestar_is_cannot_be_told_nothing_beside_it_is_looked_for_and_it_says_so(
    machine: Machine, monkeypatch: pytest.MonkeyPatch, spy: Spy
) -> None:
    """The state the archive test near the end of this file reaches for real — a LODESTAR
    started by a relative path from a folder already gone cannot make its own place absolute —
    stood in for here: ``_HERE`` is ``None``. Then no folder beside LODESTAR is a place (not its
    ``mpxj``, not a checkout's, not a ``jre``), nothing is run, and the reason says which folder
    is missing and what to do — whatever the settings hold (kept as it was: since F1 a Java named
    by a full path would answer here, but which settings are full paths is not this refusal's
    question)."""
    java, beside = machine.ready(monkeypatch)
    assert mpp_bridge.capability() == Capability(True, str(java), beside, "")
    spy.calls.clear()
    monkeypatch.setattr(mpp_bridge, "_HERE", None)
    assert mpp_bridge._archive_dir() is None and mpp_bridge._checkout() is None
    places = mpp_bridge._converter_places()
    assert places == [folder / "tools" / "mpxj" for folder in mpp_bridge._install_roots()]
    assert not any(machine.app in place.parents for place in places)
    monkeypatch.setattr(mpp_bridge, "_HERE_UNREAD", os.strerror(errno.ENOENT))
    cap = mpp_bridge.capability()
    assert (cap.available, cap.java, cap.mpxj) == (False, None, None)
    assert cap.reason == (
        "The .mpp converter was not looked for: LODESTAR was started by a relative path from a "
        f"folder that cannot be read ({os.strerror(errno.ENOENT)}), so it cannot tell which "
        f"folder it is in — start LODESTAR again from a folder that exists. {_XML_WAY}"
    )
    _one_line_both_ways_and_no_more_of_a_path(cap.reason, machine)
    with pytest.raises(BridgeError) as refused:
        mpp_bridge.convert(MPP, NAME)
    assert str(refused.value) == cap.reason
    assert spy.calls == [] and machine.left() == []


# ── a Java is looked for only where a FULL path names the place (F5, F2) ──────────────────────────

#: The sentence for no Java at all, up to its two ways forward.
_NO_JAVA = (
    "No Java runtime was found (checked LODESTAR_JAVA, SF_JAVA, JAVA_HOME, PATH, a jre folder "
    "beside LODESTAR and the standard install folders); the .mpp converter needs Java 17 or "
    "newer. "
)


@contextmanager
def _where_it_looks() -> Iterator[list[str]]:
    """Every place ``os.path.isdir`` and ``Path.glob`` are asked about while the block runs —
    what "looked in" means, short of running anything."""
    looked: list[str] = []
    real_isdir, real_glob = os.path.isdir, Path.glob

    def isdir(place: Any) -> bool:
        looked.append(os.fspath(place))
        return real_isdir(place)

    def glob(self: Path, pattern: str, *args: Any, **kwargs: Any) -> Any:
        looked.append(os.fspath(self))
        return real_glob(self, pattern, *args, **kwargs)

    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(os.path, "isdir", isdir)
        patch.setattr(Path, "glob", glob)
        yield looked


@fake_jvm
@posix_only
@pytest.mark.parametrize("kind", ["the-windows-install-folders", "a-root-of-no-full-path"])
def test_a_root_that_is_no_full_path_on_this_platform_is_never_looked_in(
    kind: str, machine: Machine, monkeypatch: pytest.MonkeyPatch, spy: Spy
) -> None:
    """F5 (G16: a Java is looked for ONLY where the operator put it). On POSIX each of the seven
    Windows install folders AS SHIPPED is a RELATIVE name (``C:\\Program Files\\Java`` is one
    file name here), so the scan read it from the working folder: a working folder holding a
    folder named like one had its ``jdk-*/bin/java.exe`` asked its version — RUN (measured on
    the module before this fix, each of the seven). The mirror image: ``/`` is no full path on
    Windows (the root of the working folder's DRIVE), played here by a relative ``_POSIX_ROOT``.
    A root that is no full path on this platform is never looked in — not listed, not globbed,
    nothing run — and the sentence is the one for no Java at all. The twin: the very same
    folders, named by their full paths, are looked in and every Java there is asked."""
    home = machine.mpxj(machine.app / "mpxj")
    cwd = machine.cwd
    relative: tuple[Path, ...] | Path
    full: tuple[Path, ...] | Path
    if kind == "the-windows-install-folders":
        attribute, relative = "_WINDOWS_JAVA_ROOTS", _SHIPPED_WINDOWS_ROOTS
        full = tuple(cwd / str(root) for root in _SHIPPED_WINDOWS_ROOTS)
        planted = [root / "jdk-99" / "bin" / "java.exe" for root in full]
    else:
        attribute, relative, full = "_POSIX_ROOT", Path("posix"), cwd / "posix"
        planted = [full / glob.replace("*", "jdk-99") for glob in mpp_bridge._POSIX_JAVA_GLOBS]
    for java in planted:
        machine.java(java, version="11.0.20")  # each one answers, so the twin asks every one
    monkeypatch.setattr(mpp_bridge, attribute, relative)
    with _where_it_looks() as looked:
        cap = mpp_bridge.capability()
    started = {str(java.relative_to(cwd)): len(calls(java)) for java in planted}
    assert started == dict.fromkeys(started, 0)  # the marker each would write: never run
    assert (cap.available, cap.java, cap.mpxj) == (False, None, home)
    assert cap.reason.startswith(_NO_JAVA)
    assert [place for place in looked if not os.path.isabs(place)] == [] and spy.calls == []
    monkeypatch.setattr(mpp_bridge, attribute, full)  # the twin: the same folders, full paths
    cap = mpp_bridge.capability()
    assert cap.reason.startswith(f"Java 11 was found at {planted[0]}; ")
    assert spy.asked() == [str(java) for java in planted]


@fake_jvm
@posix_only
@pytest.mark.parametrize(
    "written",
    [
        pytest.param("Local", id="plain"),
        pytest.param(os.path.join(os.pardir, "Local"), id="through-dotdot"),
    ],
)
def test_a_relative_localappdata_is_never_looked_in(
    written: str, machine: Machine, monkeypatch: pytest.MonkeyPatch, spy: Spy
) -> None:
    """F2, the same class: a RELATIVE ``LOCALAPPDATA`` names a folder of the working folder —
    whatever is there — so its ``Programs\\<vendor>`` roots are never looked in, as
    ``_install_roots`` already rules for Polaris²'s own install folder. With a working folder
    that exists, a Java planted there is not run (it was: measured before this fix); with none
    left (R10) the setting is not read at all either, so R10's sentence is never its sentence
    (moved here from ``test_a_relative_unpinned_java_is_passed_over_and_named_when_the_working_
    folder_is_gone[LOCALAPPDATA]``). Either way the refusal NAMES it as passed over, as written —
    the product's rule (ADR-0556), carried here by B7b; F2 had named nothing (seen red on
    ``1b59ed73``: the sentence for no Java, alone). The twin: the same folder by its full path is
    looked in, and the Java there is used."""
    home = machine.mpxj(machine.app / "mpxj")
    local = Path(os.path.normpath(machine.cwd / written))
    planted = machine.java(local / "Programs" / "Java" / "jdk-25" / "bin" / "java.exe")
    monkeypatch.setenv("LOCALAPPDATA", written)
    assert [root for root in mpp_bridge._install_roots() if "Local" in root.parts] == []
    named = _PASSED_OVER.format(named=f"LOCALAPPDATA ({written})")
    with _where_it_looks() as looked:
        cap = mpp_bridge.capability()
    assert calls(planted) == []  # the marker it would write: never run
    assert (cap.available, cap.java, cap.mpxj) == (False, None, home)
    assert cap.reason == f"{_NO_JAVA}{named}{_JAVA_WAY}{_XML_WAY}"
    assert [place for place in looked if not os.path.isabs(place)] == [] and spy.calls == []
    with _working_folder_gone(machine):
        with _where_it_looks() as looked:
            cap = mpp_bridge.capability()
        assert cap.reason == f"{_NO_JAVA}{named}{_JAVA_WAY}{_XML_WAY}"  # never R10's sentence
        assert [place for place in looked if not os.path.isabs(place)] == [] and spy.calls == []
    assert calls(planted) == []
    monkeypatch.setenv("LOCALAPPDATA", str(local))  # the twin: the same folder, its full path
    assert mpp_bridge.capability() == Capability(True, str(planted), home, "")


def test_a_full_path_is_pathlibs_rule_for_the_platform_never_os_path_isabs(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Whether a root is a FULL path is read by pathlib's rule for the platform — never
    ``os.path.isabs``, which on Windows before Python 3.13 calls a path with a root and no drive
    (``\\Users\\x``, ``/``) absolute, though Windows reads it on the working folder's drive. Each
    root as shipped is a full path on ONE platform only (F5's census). Windows is played here by
    pathlib's Windows flavour in the module's ``Path`` — the rule, not a Windows run, which no
    host here makes (UNVERIFIED)."""
    for root in _SHIPPED_WINDOWS_ROOTS:
        assert PureWindowsPath(str(root)).is_absolute()
        assert not PurePosixPath(str(root)).is_absolute()
    assert PurePosixPath(str(_SHIPPED_POSIX_ROOT)).is_absolute()
    assert not PureWindowsPath(str(_SHIPPED_POSIX_ROOT)).is_absolute()
    windows = os.name == "nt"
    assert [mpp_bridge._full(root) for root in _SHIPPED_WINDOWS_ROOTS] == [windows] * 7
    assert mpp_bridge._full(_SHIPPED_POSIX_ROOT) is (not windows)
    monkeypatch.setattr(mpp_bridge, "Path", PureWindowsPath)
    rule = {
        "C:\\Program Files\\Java": True,
        "\\\\server\\share\\Java": True,
        "/": False,
        "\\Users\\someone\\AppData\\Local": False,
        "/Users/someone/AppData/Local": False,
        "C:relative": False,
        "Local": False,
        "..\\Local": False,
    }
    assert {place: mpp_bridge._full(place) for place in rule} == rule
    assert [mpp_bridge._full(root) for root in _SHIPPED_WINDOWS_ROOTS] == [True] * 7
    assert mpp_bridge._full(_SHIPPED_POSIX_ROOT) is False
    for local, kept in (
        ("/Users/someone/AppData/Local", False),
        ("C:\\Users\\someone\\AppData\\Local", True),
    ):
        monkeypatch.setenv("LOCALAPPDATA", local)
        assert (PureWindowsPath(local, "ScheduleForensics") in mpp_bridge._install_roots()) is kept


# ── nor a relative JAVA_HOME or folder of PATH (B7b: the product's ADR-0556, ported) ──────────

#: Stand-ins planted in the working folder, under every name a relative setting below reads.
_PLANTS = ("java", os.path.join("bin", "java"), os.path.join("jdk", "bin", "java"))
#: Each relative setting the review of #746 saw RUN a planted ``java`` (``PATH=.``, an empty
#: entry of ``PATH``, ``PATH=bin``, ``JAVA_HOME=jdk``) and two more of their kind: what the
#: environment says (``{FULL}``: an absolute folder that holds nothing; ``{CWD}``: the working
#: folder by its full path), how the refusal names it, the same setting written in full (the
#: twin), and the plant that full setting names.
_RELATIVE: dict[str, tuple[dict[str, str], str, dict[str, str], str]] = {
    "PATH-dot": (
        {"PATH": os.pathsep.join([".", "{FULL}"])},
        "PATH (.)",
        {"PATH": os.pathsep.join(["{CWD}", "{FULL}"])},
        "java",
    ),
    "PATH-an-empty-entry-first": (
        {"PATH": os.pathsep.join(["", "{FULL}"])},
        "PATH (an empty entry)",
        {"PATH": os.pathsep.join(["{CWD}", "{FULL}"])},
        "java",
    ),
    "PATH-an-empty-entry-last": (
        {"PATH": os.pathsep.join(["{FULL}", ""])},
        "PATH (an empty entry)",
        {"PATH": os.pathsep.join(["{FULL}", "{CWD}"])},
        "java",
    ),
    "PATH-bin": (
        {"PATH": os.pathsep.join(["bin", "{FULL}"])},
        "PATH (bin)",
        {"PATH": os.pathsep.join([os.path.join("{CWD}", "bin"), "{FULL}"])},
        os.path.join("bin", "java"),
    ),
    "JAVA_HOME-jdk": (
        {"JAVA_HOME": "jdk"},
        "JAVA_HOME (jdk)",
        {"JAVA_HOME": os.path.join("{CWD}", "jdk")},
        os.path.join("jdk", "bin", "java"),
    ),
    "JAVA_HOME-dot": (
        {"JAVA_HOME": "."},
        "JAVA_HOME (.)",
        {"JAVA_HOME": "{CWD}"},
        os.path.join("bin", "java"),
    ),
}


@contextmanager
def _asked_about() -> Iterator[list[str]]:
    """Every path the file system is asked about while the block runs, as it was asked (so maybe
    relative): through ``os`` — ``stat``, ``lstat``, ``access``, ``scandir``, ``listdir``, what
    ``os.path``, ``shutil.which`` and ``pathlib`` call — and, as :func:`_where_it_looks` watches
    them, ``os.path.isdir`` and ``Path.glob`` (Python 3.13's glob took its own ``os`` functions
    at import). What "looked in" means, short of running anything."""
    asked: list[str] = []

    def watching(real: Callable[..., Any]) -> Callable[..., Any]:
        def ask(*args: Any, **kwargs: Any) -> Any:
            path = args[0] if args else kwargs.get("path", os.curdir)
            if isinstance(path, (str, bytes, os.PathLike)):
                asked.append(os.fsdecode(path))
            return real(*args, **kwargs)

        return ask

    with _where_it_looks() as looked, pytest.MonkeyPatch.context() as patch:
        for name in ("stat", "lstat", "access", "scandir", "listdir"):
            patch.setattr(os, name, watching(getattr(os, name)))
        yield asked
    asked.extend(looked)


def _in_the_working_folder(asked: list[str], cwd: Path) -> list[str]:
    """Those of ``asked`` that name the working folder or anything in it: a relative name is read
    from it, whatever it names; a full one is in it when it is the folder or lies below it."""
    here = {os.path.normpath(cwd), os.path.realpath(cwd)}
    return [
        place
        for place in asked
        if not os.path.isabs(place)
        or any(
            os.path.normpath(place) == folder or os.path.normpath(place).startswith(folder + os.sep)
            for folder in here
        )
    ]


@fake_jvm
@posix_only
@pytest.mark.parametrize("case", list(_RELATIVE))
def test_a_java_in_the_working_folder_is_never_run_whatever_relative_setting_names_it(
    case: str, machine: Machine, monkeypatch: pytest.MonkeyPatch, spy: Spy
) -> None:
    """B7b, found by the review of #746 by execution: this module RAN — asked ``-version`` — a
    ``java`` planted in the working folder and RETURNED it as the capability's Java for
    ``PATH=.``, an empty entry of ``PATH``, ``PATH=bin`` and ``JAVA_HOME=jdk``, though ebb37133
    says the bridge "never looks in or runs from the working folder". The product's rule
    (ADR-0556), ported: a relative ``JAVA_HOME`` or folder of ``PATH`` names a folder of the
    working folder — a downloads folder, an extracted archive, whatever is there — so it is
    never looked in. No stand-in planted there, under any name such a setting reads, is run;
    nothing in the working folder is even asked about (the control: the watch does see the
    lookup — ``PATH``'s full folder is asked for its ``java``); and the refusal is the one for no
    Java at all, naming the setting as written and the one thing to do. The twin: the same
    folder written as a full path IS looked in, and its Java — the very plant — is asked and
    used. Seen red on ``1b59ed73`` in all six: the plant ran, and was the answer."""
    home = machine.mpxj(machine.app / "mpxj")
    relative, named, written_in_full, plant = _RELATIVE[case]
    cwd = machine.cwd
    planted = [machine.java(cwd / name) for name in _PLANTS]  # each would answer Java 21
    fill = {"{FULL}": str(machine.root / "empty path"), "{CWD}": str(cwd)}

    def settings(written: dict[str, str]) -> None:
        for var, value in written.items():
            for mark, place in fill.items():
                value = value.replace(mark, place)
            monkeypatch.setenv(var, value)

    settings(relative)
    with _asked_about() as asked:
        cap = mpp_bridge.capability()
    ran = {str(java.relative_to(cwd)): len(calls(java)) for java in planted}
    assert ran == dict.fromkeys(_PLANTS, 0), "a program in the working folder RAN"
    assert (cap.available, cap.java, cap.mpxj) == (False, None, home)
    assert cap.reason == f"{_NO_JAVA}{_PASSED_OVER.format(named=named)}{_JAVA_WAY}{_XML_WAY}"
    _one_line_both_ways_and_no_more_of_a_path(cap.reason, machine)
    assert spy.calls == []
    assert str(machine.root / "empty path" / "java") in asked  # the control: the watch sees
    assert _in_the_working_folder(asked, cwd) == []
    with pytest.raises(BridgeError) as refused:
        mpp_bridge.convert(MPP, NAME)
    assert str(refused.value) == cap.reason
    assert [len(calls(java)) for java in planted] == [0] * len(_PLANTS) and spy.calls == []
    settings(written_in_full)  # the twin: the same folder by its full path
    assert mpp_bridge.capability() == Capability(True, str(cwd / plant), home, "")
    assert spy.asked() == [str(cwd / plant)]


@fake_jvm
@posix_only
def test_path_is_walked_in_its_order_and_only_its_full_folders_are_asked(
    machine: Machine, monkeypatch: pytest.MonkeyPatch, spy: Spy
) -> None:
    """The ``PATH`` step as the product walks it (ADR-0556 decision 2): only the folders ``PATH``
    names by a full path are asked, each for its own ``java``, in ``PATH``'s order — a relative
    folder before them hides nothing, a full folder with no ``java`` is walked past — and the
    step is still ONE candidate, the first ``java`` found (the product's answer, and
    ``shutil.which``'s): one after it is not asked. An unset ``PATH`` is the system's default,
    read as the standard library reads it (``os.confstr("CS_PATH")``, else ``os.defpath`` — also
    where the system knows the name and gives no value, an ``OSError`` the standard library lets
    escape while ``capability()`` never raises) and walked the same way. Seen red on
    ``1b59ed73``: the working folder's ``./java`` was the answer, and with ``PATH`` unset the
    default's relative ``bin``'s ``java``."""
    home = machine.mpxj(machine.app / "mpxj")
    planted = [machine.java(machine.cwd / name) for name in _PLANTS]
    nothing = machine.root / "empty path"
    first = machine.java(machine.root / "first" / "java")
    second = machine.java(machine.root / "second" / "java")
    walked = [".", str(nothing), "", "bin", str(first.parent), str(second.parent)]
    monkeypatch.setenv("PATH", os.pathsep.join(walked))
    assert mpp_bridge.capability() == Capability(True, str(first), home, "")
    machine.java(first, version="11.0.20")  # the first found, and too old: still the step's one
    assert mpp_bridge.capability().reason.startswith(f"Java 11 was found at {first}; ")
    assert spy.asked() == [str(first)] * 2  # the one after it was not asked
    monkeypatch.delenv("PATH")  # the system's default PATH: CS_PATH, else os.defpath
    defaults = {"CS_PATH": os.pathsep.join(["bin", str(second.parent)])}
    unanswered: list[Exception] = []  # what os.confstr raises for a name it gives no value

    def confstr(name: str) -> str:
        if name in defaults:
            return defaults[name]
        raise unanswered[0]

    monkeypatch.setattr(os, "confstr", confstr)
    monkeypatch.setattr(os, "defpath", os.pathsep.join([".", str(first.parent)]))
    assert mpp_bridge.capability() == Capability(True, str(second), home, "")
    defaults.clear()  # no CS_PATH: os.defpath, walked the same way
    machine.java(first)  # Java 21 again
    for why in (  # a name the system does not know; one it knows and gives no value (never raised)
        ValueError("unrecognized configuration name"),
        OSError(errno.EINVAL, os.strerror(errno.EINVAL)),
    ):
        unanswered[:] = [why]
        assert mpp_bridge.capability() == Capability(True, str(first), home, ""), why
    assert [len(calls(java)) for java in planted] == [0] * len(_PLANTS)


@fake_jvm
@posix_only
def test_every_refusal_of_the_java_search_names_every_setting_passed_over(
    machine: Machine, monkeypatch: pytest.MonkeyPatch, spy: Spy
) -> None:
    """The operator is told (ADR-0556 decision 5, in the product's words): a refusal of the
    unpinned search names each setting it passed over — ``JAVA_HOME``, the folders of ``PATH``
    (an empty entry by that name, each folder once, in ``PATH``'s order), ``LOCALAPPDATA`` — as
    written, and the one thing to do; without it the sentence says ``JAVA_HOME`` and ``PATH``
    were checked when a folder they name was, by design, passed over. Said on EVERY such
    refusal, a Java found but unusable too — the product names them only when it finds none,
    because it never asks a version; this bridge does, and "Java 11 was found at …" alone would
    hide the setting the operator meant. Not said with nothing relative (the twin), for a
    ``PATH`` set but empty (no folder at all, as in the standard library), or on a pin's
    refusal: a pin is the answer and nothing after it is consulted, so nothing was passed over.
    Seen red on ``1b59ed73``: the sentence for no Java, alone, while three settings were read
    from the working folder."""
    home = machine.mpxj(machine.app / "mpxj")
    nothing = machine.root / "empty path"
    assert mpp_bridge.capability().reason == f"{_NO_JAVA}{_JAVA_WAY}{_XML_WAY}"  # the twin
    monkeypatch.setenv("JAVA_HOME", "jdk")
    monkeypatch.setenv("LOCALAPPDATA", "appdata")
    monkeypatch.setenv("PATH", os.pathsep.join(["bin", str(nothing), "", ".", "bin"]))
    all_three = _PASSED_OVER.format(
        named="JAVA_HOME (jdk); PATH (bin, an empty entry, .); LOCALAPPDATA (appdata)"
    )
    cap = mpp_bridge.capability()
    assert (cap.available, cap.java, cap.mpxj) == (False, None, home)
    assert cap.reason == f"{_NO_JAVA}{all_three}{_JAVA_WAY}{_XML_WAY}"
    old = machine.java(nothing / "java", version="11.0.20")  # a Java found, too old to use
    assert mpp_bridge.capability().reason == (
        f"Java 11 was found at {old}; the .mpp converter needs Java 17 or newer. "
        f"{all_three}{_JAVA_WAY}{_XML_WAY}"
    )
    assert spy.asked() == [str(old)]
    monkeypatch.setenv("LODESTAR_JAVA", str(old))  # a pin: the answer; nothing passed over
    assert mpp_bridge.capability().reason == (
        f"LODESTAR_JAVA points to {old}, which is Java 11; the .mpp converter needs Java 17 or "
        f"newer. Correct or remove that setting. {_JAVA_WAY}{_XML_WAY}"
    )
    monkeypatch.delenv("LODESTAR_JAVA")
    old.unlink()
    monkeypatch.setenv("PATH", "")  # set, but empty: no folder at all
    monkeypatch.delenv("LOCALAPPDATA")
    assert mpp_bridge.capability().reason == (
        f"{_NO_JAVA}{_PASSED_OVER.format(named='JAVA_HOME (jdk)')}{_JAVA_WAY}{_XML_WAY}"
    )


def test_on_windows_an_answer_of_paths_own_lookup_that_is_no_full_path_is_never_used(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """SIMULATED — no Windows host builds this (UNVERIFIED there). On Windows the standard
    library's own ``PATH`` lookup is kept, as the product keeps it (ADR-0556 decision 3: it reads
    ``PATHEXT``, and asking a folder directly does that differently from one Python to the
    next) — and it looks in the working folder BEFORE ``PATH`` (read in its source, 3.10 and
    3.13). What is added is the rule on its answer: one that is no full path on Windows is never
    used. Played by the module's ``_WINDOWS`` and a stand-in lookup that answers as Windows'
    would; "full" is pathlib's Windows rule in the module's ``Path`` (a drive AND a root). Seen
    red on ``1b59ed73``: no such seam — the bare lookup's answer, whatever it was, was used."""
    monkeypatch.setattr(mpp_bridge, "_WINDOWS", True)
    asked: list[str] = []

    def from_the_working_folder(name: str) -> str:
        asked.append(name)
        return os.path.join(os.curdir, "java.EXE")

    monkeypatch.setattr(mpp_bridge.shutil, "which", from_the_working_folder)
    assert mpp_bridge._java_on_path() is None
    assert asked == ["java"]  # Windows' own lookup, kept: one question, by the bare name
    on_path = str(tmp_path / "jdk" / "bin" / "java.EXE")  # a full path on this host
    monkeypatch.setattr(mpp_bridge.shutil, "which", lambda _name: on_path)
    assert mpp_bridge._java_on_path() == on_path
    monkeypatch.setattr(mpp_bridge, "Path", PureWindowsPath)  # Windows' rule for "full"
    for answer, used in (
        ("C:\\Program Files\\Java\\jdk-21\\bin\\java.EXE", True),
        ("\\\\server\\share\\jdk\\bin\\java.EXE", True),
        (".\\java.EXE", False),  # the working folder, which Windows' lookup asks first
        ("bin\\java.EXE", False),  # a relative folder of PATH
        ("\\jdk\\bin\\java.EXE", False),  # no drive: the working folder's drive
        ("C:java.EXE", False),  # a drive and no root: that drive's working folder
    ):
        monkeypatch.setattr(mpp_bridge.shutil, "which", lambda _name, found=answer: found)
        assert mpp_bridge._java_on_path() == (answer if used else None), answer


def test_on_windows_the_settings_passed_over_are_those_with_no_drive_and_root(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """SIMULATED, as above: which settings a refusal names on Windows — each that is no full path
    by Windows' own rule (pathlib's Windows flavour in the module's ``Path``), ``PATH`` split at
    Windows' own separator (``os.pathsep``, ``;`` there). A folder with no drive (``\\tools``) or
    a drive and no root (``C:rel``) is read from a working folder there; ``C:\\…`` and
    ``\\\\server\\share\\…`` are full and are not named. Seen red on ``1b59ed73``:
    ``_passed_over`` is not there."""
    monkeypatch.setattr(mpp_bridge, "Path", PureWindowsPath)
    folders = ["C:\\Windows\\system32", "bin", "", "\\\\server\\share\\jdk\\bin", "\\tools"]
    monkeypatch.setenv("PATH", ";".join([*folders, "C:rel", "bin"]))
    monkeypatch.setenv("JAVA_HOME", "\\jdk")
    monkeypatch.setenv("LOCALAPPDATA", "C:\\Users\\op\\AppData\\Local")

    def on_windows() -> list[str]:
        with pytest.MonkeyPatch.context() as windows:
            windows.setattr(os, "pathsep", ";")
            return mpp_bridge._passed_over()

    assert on_windows() == ["JAVA_HOME (\\jdk)", "PATH (bin, an empty entry, \\tools, C:rel)"]
    monkeypatch.setenv("JAVA_HOME", "C:\\Program Files\\Java\\jdk-21")
    monkeypatch.setenv("LOCALAPPDATA", "/Users/op/AppData/Local")  # no drive: not full there
    assert on_windows() == [
        "PATH (bin, an empty entry, \\tools, C:rel)",
        "LOCALAPPDATA (/Users/op/AppData/Local)",
    ]


# ── one conversion ───────────────────────────────────────────────────────────────────────────


@fake_jvm
def test_the_converter_is_started_with_exactly_this_and_nothing_of_the_operators_name(
    machine: Machine, monkeypatch: pytest.MonkeyPatch, spy: Spy
) -> None:
    java, home = machine.ready(monkeypatch)
    assert mpp_bridge.convert(MPP, f"C:\\Users\\someone\\Plans\\{NAME}") == XML
    (seen,) = conversions(java)
    tmp = Path(seen["argv"][-2]).parent
    assert tmp.parent == machine.systmp and tmp.name.startswith("lodestar-mpp-")
    assert seen["argv"] == [
        str(java),
        "-Xmx512m",
        f"-Djava.io.tmpdir={tmp}",
        "-cp",
        f"{home / 'classes'}{os.pathsep}{home / 'lib'}{os.sep}*",
        "MpxjToMspdi",
        str(tmp / "input.mpp"),
        str(tmp / "converted.xml"),
    ]
    assert seen["cwd"] == str(tmp) and seen["stdin_is_devnull"] is True
    assert seen["leads_its_group"] is True  # AV-08: so that one kill reaches all it starts
    assert seen["folder"] == ["input.mpp"] and seen["folder_mode"] == "0o700"
    assert seen["input_sha256"] == hashlib.sha256(MPP).hexdigest()
    ((argv, kwargs),) = spy.converted()
    assert argv == seen["argv"]
    # the whole start: no shell, nothing inherited — a Popen (LODESTAR 2.5), so that stop() can
    # end it from another thread; subprocess.run's own pipes, and a timeout on every wait.
    # AV-08: at the head of a process group of its own (POSIX: a new session; Windows: a new
    # process group), so that a kill reaches every process it starts, a wrapper's JVM included
    assert kwargs == {
        "stdin": subprocess.DEVNULL,
        "stdout": subprocess.PIPE,
        "stderr": subprocess.PIPE,
        "creationflags": getattr(subprocess, "CREATE_NO_WINDOW", 0)
        | getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0),
        "start_new_session": True,
        "cwd": tmp,
    }
    # nothing unbounded: B7's watch (G31) waits on the converter a quarter-second at a time, its
    # output measured between, until the 180 s cap — once ONE wait of 180 s
    assert spy.waits and set(spy.waits) == {mpp_bridge._WATCH_S} == {0.25}
    (_asked, version_kwargs) = spy.calls[0]
    # F1: the version is asked in a private folder of its OWN — never the working folder, which
    # a JVM reads when it starts and in which it does not start when it is gone — made as the
    # conversion's is and gone afterwards; and not the conversion's folder either
    assert _each_question_in_a_folder_of_its_own(spy, machine) == [version_kwargs["cwd"]]
    assert version_kwargs["cwd"] != str(tmp)
    assert version_kwargs == {
        "stdin": subprocess.DEVNULL,
        "capture_output": True,
        "timeout": 20,
        "check": False,
        "creationflags": getattr(subprocess, "CREATE_NO_WINDOW", 0),
        "cwd": version_kwargs["cwd"],
    }
    started_with = json.dumps(seen).replace(str(machine.root), "")
    for word in ("Top", "Secret", "Program", "someone", "Plans"):
        assert word not in started_with  # not an argument, not a file, not a folder


@fake_jvm
@pytest.mark.parametrize(
    "spec",
    [
        pytest.param({}, id="success"),
        pytest.param({"exit": 2, "payload": None, "stderr": UNRECOGNISED}, id="refused"),
        pytest.param({"exit": 1, "payload": None, "stderr": CRASH}, id="crashed"),
        pytest.param({"exit": 0, "payload": None}, id="wrote-nothing"),
        pytest.param({"sleep": 30}, id="hung"),
    ],
)
def test_every_copy_of_the_schedule_is_gone_afterwards_on_every_path(
    spec: dict[str, Any], machine: Machine, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The private folder, MPXJ's working copy in ``java.io.tmpdir`` and whatever the JVM dropped
    in its working directory: all inside ONE folder, and that folder is gone — whichever way
    the conversion ended. (Measured on the real converter: without the flag a refused file's
    working copy stays in the system temp folder.)"""
    monkeypatch.setattr(mpp_bridge, "CONVERT_TIMEOUT_S", 1.5)
    java, _home = machine.ready(monkeypatch, **spec)
    if spec:
        with pytest.raises(BridgeError):
            mpp_bridge.convert(MPP, NAME)
    else:
        assert mpp_bridge.convert(MPP, NAME) == XML
    (seen,) = conversions(java)
    assert not Path(seen["argv"][-2]).parent.exists()
    assert machine.left() == []


@fake_jvm
def test_a_converter_that_hangs_is_stopped_and_said(
    machine: Machine, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(mpp_bridge, "CONVERT_TIMEOUT_S", 1.5)
    java, _home = machine.ready(monkeypatch, sleep=30)
    began = time.monotonic()
    with pytest.raises(BridgeError) as stopped:
        mpp_bridge.convert(MPP, NAME)
    # stopped AT the timeout: a converter merely waited for would take its own 30 s (LODESTAR 2.5
    # starts it with Popen and kills it itself; nothing may wait it out)
    assert time.monotonic() - began < 10
    assert str(stopped.value) == (
        f"The .mpp converter did not finish {NAME} within 1.5 seconds and was stopped. Open the "
        "schedule in MS Project and save it again, or save it as XML (File > Save As > XML "
        "Format) and load that file."
    )
    (seen,) = conversions(java)
    os.kill(os.getpid(), 0)  # the probe below does see a process that is alive
    with pytest.raises(ProcessLookupError):  # stopped means gone, not left running
        os.kill(seen["pid"], 0)
    assert machine.left() == []


class _Runaway(Exception):
    """The converter's watch loop was still polling long after its hard timeout."""


@fake_jvm
def test_the_hard_timeout_fires_and_is_not_an_endless_loop_named_by_a_hang(
    machine: Machine, monkeypatch: pytest.MonkeyPatch
) -> None:
    """LAW 1, the hard timeout (E-08-K1). A conversion that never ends is stopped AT the cap, by
    the watch loop's own clock. The mutant "the timeout never fires" (``deadline`` never
    compared) is not a failed assertion in the tests above: the loop's wait becomes 0 s at the
    deadline and ``communicate(timeout=0)`` raises ``TimeoutExpired`` for ever, so the test hangs
    on a busy loop with no name. This test puts a limit on the loop itself: the clock the watch
    reads (``mpp_bridge.monotonic``) is wrapped so that a poll made more than 4 s past the cap
    raises, which kills the converter on the way out (``_converter``'s own clean-up) and turns
    the hang into a red test that says so."""
    cap = 1.5
    monkeypatch.setattr(mpp_bridge, "CONVERT_TIMEOUT_S", cap)
    machine.ready(monkeypatch, sleep=30)
    started = time.monotonic()
    real_clock = mpp_bridge.monotonic

    def watched_clock() -> float:
        if time.monotonic() - started > cap + 4:
            raise _Runaway
        return real_clock()

    monkeypatch.setattr(mpp_bridge, "monotonic", watched_clock)
    try:
        with pytest.raises(BridgeError) as stopped:
            mpp_bridge.convert(MPP, NAME)
    except _Runaway:
        pytest.fail(
            f"the watch loop was still polling {cap + 4} s after a {cap} s hard timeout: "
            "the timeout never fired"
        )
    assert "did not finish" in str(stopped.value) and f"within {cap} seconds" in str(stopped.value)
    assert time.monotonic() - started < cap + 4  # stopped near the cap, not at the converter's 30 s


@fake_jvm
@posix_only
def test_a_java_wrapper_is_stopped_at_the_cap_and_the_jvm_it_runs_goes_with_it(
    machine: Machine, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The stage-A re-check (AV-08): a ``java`` that is a WRAPPER — it runs the JVM as its CHILD
    instead of becoming it (a shim that does not exec) — held a conversion 20 s past a 2 s cap,
    while its sentence still said "within 2 seconds": the kill reached the wrapper alone, and the
    wait read the pipes until the JVM, still running, let go of them. The converter now leads a
    process group of its own and the timeout kills the whole group, so the conversion ends at the
    cap its sentence names, and the JVM goes with it."""
    monkeypatch.setattr(mpp_bridge, "CONVERT_TIMEOUT_S", 1.5)
    java, _home = machine.ready(monkeypatch, child_sleep=20)
    began = time.monotonic()
    try:
        with pytest.raises(BridgeError) as stopped:
            mpp_bridge.convert(MPP, NAME)
        took = time.monotonic() - began
        (jvm,) = children(java)
        (seen,) = conversions(java)
        outlived = [pid for pid in (seen["pid"], jvm) if not _gone(pid)]
    finally:
        for pid in children(java):
            if _running(pid):
                os.kill(pid, signal.SIGKILL)  # never leave a stray "JVM" behind this test
    said = re.search(r" within ([0-9.]+) seconds and was stopped\. ", str(stopped.value))
    assert said is not None, str(stopped.value)
    assert float(said.group(1)) == 1.5 and took < 1.5 + 1.0, took  # the cap it names, kept
    assert outlived == [], "the wrapper's JVM outlived the timeout"
    assert machine.left() == []


@fake_jvm
@posix_only
def test_no_wait_after_a_kill_is_open_ended_not_even_for_a_process_that_left_the_group(
    machine: Machine, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A process the converter started that LEFT its group (``setsid``) is out of reach of the
    group kill and can hold the converter's pipes for as long as it likes. The bridge stops
    reading them after :data:`mpp_bridge._KILL_WAIT_S`: the conversion ends within the cap and
    that wait, never at that process's pleasure. The process itself runs on (a stated limitation
    of the bridge): this test ends it."""
    monkeypatch.setattr(mpp_bridge, "CONVERT_TIMEOUT_S", 1.5)
    monkeypatch.setattr(mpp_bridge, "_KILL_WAIT_S", 1.0, raising=False)
    java, _home = machine.ready(monkeypatch, child_sleep=20, child_escapes=True)
    began = time.monotonic()
    try:
        with pytest.raises(BridgeError, match=r" within 1\.5 seconds and was stopped\. "):
            mpp_bridge.convert(MPP, NAME)
        took = time.monotonic() - began
        (escaped,) = children(java)
        still_there = _running(escaped)
    finally:
        for pid in children(java):
            if _running(pid):
                os.kill(pid, signal.SIGKILL)
    assert took < 1.5 + 1.0 + 1.0, took
    assert still_there  # the case this test is about: the process that left is not reached
    assert machine.left() == []


@fake_jvm
def test_the_folder_goes_even_when_the_conversion_is_interrupted(
    machine: Machine, monkeypatch: pytest.MonkeyPatch, spy: Spy
) -> None:
    """Ctrl-C while the JVM runs is not a ``BridgeError`` — and still nothing is left behind."""
    machine.ready(monkeypatch)
    held: list[Path] = []

    def interrupt(argv: list[str]) -> None:
        if "MpxjToMspdi" in argv:
            held.append(Path(argv[-2]).parent)
            assert (held[0] / "input.mpp").read_bytes() == MPP  # the copy IS on disk right now
            raise KeyboardInterrupt

    spy.before = interrupt
    with pytest.raises(KeyboardInterrupt):
        mpp_bridge.convert(MPP, NAME)
    assert held and not held[0].exists() and machine.left() == []


@fake_jvm
def test_an_output_that_cannot_be_read_back_is_said_and_the_folder_still_goes(
    machine: Machine, monkeypatch: pytest.MonkeyPatch
) -> None:
    java, _home = machine.ready(monkeypatch)
    real_read = Path.read_bytes

    def unreadable(self: Path) -> bytes:
        if self.name == "converted.xml":
            raise PermissionError(13, "Permission denied", str(self))
        return real_read(self)

    monkeypatch.setattr(Path, "read_bytes", unreadable)
    with pytest.raises(BridgeError) as failed:
        mpp_bridge.convert(MPP, NAME)
    assert str(failed.value) == (
        f"The converted schedule of {NAME} could not be read back (Permission denied). Load the "
        "file again."
    )
    (seen,) = conversions(java)
    assert not Path(seen["argv"][-2]).parent.exists() and machine.left() == []


@fake_jvm
def test_a_schedule_that_cannot_be_copied_to_disk_is_said(
    machine: Machine, monkeypatch: pytest.MonkeyPatch, spy: Spy
) -> None:
    machine.ready(monkeypatch)
    real_write = Path.write_bytes

    def full_disk(self: Path, data: bytes) -> int:
        if self.name == "input.mpp":
            raise OSError(28, "No space left on device", str(self))
        return real_write(self, data)

    monkeypatch.setattr(Path, "write_bytes", full_disk)
    with pytest.raises(BridgeError) as failed:
        mpp_bridge.convert(MPP, NAME)
    assert str(failed.value) == (
        f"The .mpp could not be converted: {NAME} could not be copied to a temporary folder (No "
        "space left on device). Check the disk and the TEMP folder, then load the file again."
    )
    assert spy.converted() == [] and machine.left() == []


@fake_jvm
def test_a_machine_with_no_usable_temp_folder_is_said(
    machine: Machine, monkeypatch: pytest.MonkeyPatch, spy: Spy
) -> None:
    """Since F1 a Java is asked its version in a temporary folder too, so with none to be made
    ``capability()`` says so FIRST — no Java named, no setting called wrong, nothing started (it
    is no Java's fault) — and ``convert`` says the same. A temp folder that goes between the
    question and the conversion still gets the conversion's own sentence, as before."""
    java, home = machine.ready(monkeypatch)
    nowhere = str(machine.root / "no such folder")
    monkeypatch.setattr(tempfile, "tempdir", nowhere)
    cap = mpp_bridge.capability()
    assert (cap.available, cap.java, cap.mpxj) == (False, None, home)
    assert cap.reason == (
        f"No temporary folder could be made ({os.strerror(errno.ENOENT)}): Java is asked its "
        "version in one, and a .mpp is converted in one. Check the disk and the TEMP folder. "
        f"{_XML_WAY}"
    )
    _one_line_both_ways_and_no_more_of_a_path(cap.reason, machine)
    with pytest.raises(BridgeError) as failed:
        mpp_bridge.convert(MPP, NAME)
    assert str(failed.value) == cap.reason
    assert spy.calls == [] and calls(java) == [] and machine.left() == []
    # the temp folder goes once the Java has answered: the conversion's own sentence, as before
    monkeypatch.setattr(tempfile, "tempdir", str(machine.systmp))
    spy.before = lambda argv: monkeypatch.setattr(tempfile, "tempdir", nowhere)
    with pytest.raises(BridgeError) as failed:
        mpp_bridge.convert(MPP, NAME)
    assert str(failed.value) == (
        "The .mpp could not be converted: no temporary folder could be made (No such file or "
        "directory). Check the disk and the TEMP folder, then load the file again."
    )
    assert spy.asked() == [str(java)] and spy.converted() == [] and machine.left() == []


@fake_jvm
def test_a_folder_that_will_not_go_is_said_never_kept_quiet(
    machine: Machine, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A copy of the schedule left on disk is the one thing a conversion may not keep to itself:
    after a good conversion and after a refused one, the sentence names the folder."""
    java, _home = machine.ready(monkeypatch)
    real_rmtree = shutil.rmtree
    waits: list[float] = []
    tried: list[str] = []
    monkeypatch.setattr(mpp_bridge, "_DISCARD_WAIT_S", 0.25)
    # the module's NAME `time`, not the real module: subprocess sleeps through the real one
    clock = types.SimpleNamespace(sleep=waits.append, time=time.time, monotonic=time.monotonic)
    monkeypatch.setattr(mpp_bridge, "time", clock)

    def locked(path: str, *_args: Any, **_kwargs: Any) -> None:  # a scanner holds a file open
        tried.append(str(path))
        raise PermissionError(13, "Permission denied", str(path))

    def cannot_remove(stand_in: Callable[..., None]) -> None:
        # ``TemporaryDirectory`` reaches ``rmtree`` through ``shutil`` on some Pythons and
        # through an alias of its own, bound at import, on others (Debian's 3.11 and 3.12)
        monkeypatch.setattr(shutil, "rmtree", stand_in)
        monkeypatch.setattr(tempfile, "_rmtree", stand_in, raising=False)

    cannot_remove(locked)
    with pytest.raises(BridgeError) as kept:
        mpp_bridge.convert(MPP, NAME)
    (folder,) = machine.left()
    assert str(kept.value) == (
        f"The temporary folder {machine.systmp / folder} could not be removed (Permission "
        "denied); it holds a copy of the schedule — delete that folder by hand."
    )
    # tried four times, further apart each time, before saying so
    assert tried == [str(machine.systmp / folder)] * 4 and waits == [0.25, 0.5, 0.75]
    real_rmtree(machine.systmp / folder)

    machine.java(java, exit=2, payload=None)
    with pytest.raises(BridgeError) as both:
        mpp_bridge.convert(MPP, NAME)
    (folder,) = machine.left()
    assert str(both.value).startswith(f"The .mpp converter did not recognise {NAME} as ")
    assert str(both.value).endswith(
        f" The temporary folder {machine.systmp / folder} could not be removed (Permission "
        "denied); it holds a copy of the schedule — delete that folder by hand."
    )
    real_rmtree(machine.systmp / folder)

    # a scanner that lets go: the second try removes it and the conversion is simply good
    waits.clear()
    tried.clear()

    def held_once(path: str, *args: Any, **kwargs: Any) -> None:
        tried.append(str(path))
        if len(tried) == 1:
            raise PermissionError(13, "Permission denied", str(path))
        real_rmtree(path, *args, **kwargs)

    cannot_remove(held_once)
    machine.java(java)
    assert mpp_bridge.convert(MPP, NAME) == XML
    assert len(tried) == 2 and waits == [0.25] and machine.left() == []


def _removals(monkeypatch: pytest.MonkeyPatch, stand_in: Callable[..., None]) -> None:
    """Every removal of a folder done by ``stand_in`` instead: ``TemporaryDirectory`` reaches
    ``rmtree`` through ``shutil`` on some Pythons and through an alias of its own, bound at
    import, on others (Debian's 3.11 and 3.12)."""
    monkeypatch.setattr(shutil, "rmtree", stand_in)
    monkeypatch.setattr(tempfile, "_rmtree", stand_in, raising=False)


def _locked(path: str, *_args: Any, **_kwargs: Any) -> None:
    """A removal that fails: a scanner holds a file of the folder open."""
    raise PermissionError(13, "Permission denied", str(path))


#: ``_discard``'s sentence, typed here from the bridge's words (not imported from it).
_LEFT_BEHIND = (
    "The temporary folder {folder} could not be removed ({why}); it holds a copy of the "
    "schedule — delete that folder by hand."
)


@fake_jvm
def test_a_second_conversion_is_refused_by_name_while_one_runs(
    machine: Machine, monkeypatch: pytest.MonkeyPatch, spy: Spy
) -> None:
    """G31 (law1's correction, B7): two conversions asked for at once both RAN — two JVMs, two
    copies of a schedule on disk (map M2, S6). Now ONE runs at a time: a second asked for while
    one runs is refused at once, by name — never queued with its input waiting on disk — and
    before anything is started for it: no ``java -version`` (``capability()`` starts a JVM), no
    private folder, no converter. Once the first is done, the next one converts."""
    java, _home = machine.ready(monkeypatch, sleep=3)
    first: list[object] = []

    def work() -> None:
        try:
            first.append(mpp_bridge.convert(MPP, "First.mpp"))
        except BaseException as exc:  # what the first request was told, whatever it was
            first.append(exc)

    worker = threading.Thread(target=work, daemon=True)
    worker.start()
    _converting(java)  # the first one's converter runs, its input on disk
    started = len(spy.calls)
    on_disk = sorted(p.name for p in machine.systmp.iterdir())
    began = time.monotonic()
    with pytest.raises(BridgeError) as refused:
        mpp_bridge.convert(MPP, NAME)
    took = time.monotonic() - began
    assert str(refused.value) == (
        f"{NAME} was not converted: another .mpp is being converted right now, and LODESTAR "
        "converts one at a time. Load it again once that one is done."
    )
    assert took < 1.0, took  # at once — not once the first is done
    assert spy.calls[started:] == []  # nothing started for it: no java -version, no converter
    assert sorted(p.name for p in machine.systmp.iterdir()) == on_disk  # no folder, no input
    worker.join(timeout=30)
    assert first == [XML]
    assert mpp_bridge.convert(MPP, NAME) == XML  # one at a time, not one ever
    assert len(conversions(java)) == 2 and machine.left() == []


# ── when LODESTAR itself stops mid-conversion ────────────────────────────────────────────────

#: LODESTAR's REAL ``main()`` in a child process, with ONE route added in that child: a GET of
#: ``/convert`` runs one conversion in the server's own request thread — the shape the upload
#: route of a later stage has. ``argv``: the bytes to convert (hex), then, optionally, the sweep
#: age to start with.
_CONVERTING_LODESTAR = r"""
import signal, sys
# as from a terminal, however this test run was started (a background job inherits SIGINT and
# a nohup'd one SIGHUP ignored — LODESTAR leaves an ignored signal ignored)
signal.signal(signal.SIGINT, signal.default_int_handler)
signal.signal(signal.SIGTERM, signal.SIG_DFL)
signal.signal(signal.SIGHUP, signal.SIG_DFL)
from schedule_forensics.lodestar import mpp_bridge, server
from schedule_forensics.lodestar.__main__ import main
if len(sys.argv) > 2:
    mpp_bridge.SWEEP_AFTER_S = float(sys.argv[2])
_route = server._Handler._route
def route(self, method):
    if self.path == "/convert":
        try:
            mpp_bridge.convert(bytes.fromhex(sys.argv[1]), "plan.mpp")
            return server._Reply(200, b"converted", "text/plain")
        except mpp_bridge.BridgeError:
            return server._Reply(422, b"refused", "text/plain")
    return _route(self, method)
server._Handler._route = route
raise SystemExit(main(["--no-browser", "--no-shortcut"]))
"""


def _lodestar(machine: Machine, *args: str) -> tuple[subprocess.Popen[bytes], int, Path]:
    """Start that LODESTAR, its temporary folder the machine's; wait (bounded) for its banner."""
    out = machine.root / f"lodestar-{time.monotonic_ns()}.out"
    env = {**os.environ, "TMPDIR": str(machine.systmp)}
    if site.USER_BASE:  # HOME is the machine's own: keep the user's packages where they are
        env.setdefault("PYTHONUSERBASE", site.USER_BASE)
    with out.open("wb") as sink:
        proc = _REAL_POPEN(
            [sys.executable, "-c", _CONVERTING_LODESTAR, *args],
            cwd=machine.cwd,
            env=env,
            stdin=subprocess.DEVNULL,
            stdout=sink,
            stderr=subprocess.STDOUT,
        )
    deadline = time.monotonic() + 60
    while time.monotonic() < deadline:
        said = out.read_text(encoding="utf-8", errors="replace")
        found = re.search(r"Running at http://127\.0\.0\.1:(\d+)/", said)
        if found:
            return proc, int(found.group(1)), out
        if proc.poll() is not None:
            break
        time.sleep(0.05)
    _end(proc)
    pytest.fail(f"LODESTAR never printed its address: {out.read_text(errors='replace')!r}")


def _get(port: int, path: str) -> None:
    """One GET, its answer ignored — the server may well be stopped under it."""
    try:
        conn = http.client.HTTPConnection("127.0.0.1", port, timeout=60)
        conn.request("GET", path)
        conn.getresponse().read()
    except (OSError, http.client.HTTPException):
        pass


def _converting(java: Path) -> dict[str, Any]:
    """Wait (bounded) for the fake converter to have started once; its own record of the start."""
    deadline = time.monotonic() + 30
    while time.monotonic() < deadline:
        started = conversions(java)
        if started:
            (seen,) = started
            return seen
        time.sleep(0.05)
    pytest.fail("the converter never started")


def _running(pid: int) -> bool:
    """Whether that process still runs (a zombie waiting to be reaped is not running)."""
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    if not Path("/proc/self/stat").is_file():  # no procfs here (macOS): the signal is all there is
        return True
    try:
        state = Path(f"/proc/{pid}/stat").read_text().rsplit(")", 1)[-1].split()[0]
    except (FileNotFoundError, ProcessLookupError):
        # reaped since the signal, or while it was read (procfs answers ESRCH: R-150, CI's floor
        # job, 2026-12-11) — a process whose stat is gone is not running. It was ASKED for first
        # until 2026-12-27, and a "no such file" there read as "running": main's floor job for
        # 0e6e6a79 said that a killed JVM had outlived stop()
        return False
    return state != "Z"


@pytest.mark.skipif(not Path("/proc/self/stat").is_file(), reason="needs procfs (Linux)")
def test_a_process_reaped_while_it_is_looked_at_is_not_running(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """The helper's own teeth: a killed child is reaped at any moment, also right after the signal
    found it. Then its file in /proc is gone, and the answer is "not running", not the opposite."""
    pid = os.fork()
    if pid == 0:
        os._exit(0)
    deadline = time.monotonic() + 10
    while _running(pid) and time.monotonic() < deadline:
        time.sleep(0.01)
    assert not _running(pid)  # the control: a zombie nobody has reaped
    real_kill, reaped = os.kill, []

    def found_then_reaped(target: int, signum: int) -> None:
        real_kill(target, signum)
        if target == pid and not reaped:
            reaped.append(os.waitpid(pid, 0))

    monkeypatch.setattr(os, "kill", found_then_reaped)
    assert not _running(pid) and reaped


def _gone(pid: int) -> bool:
    """Whether that process is gone within a few seconds (a killed child is reaped by now, or by
    the system once its parent has exited)."""
    deadline = time.monotonic() + 5
    while _running(pid) and time.monotonic() < deadline:
        time.sleep(0.05)
    return not _running(pid)


def _end(proc: subprocess.Popen[bytes]) -> None:
    if proc.poll() is None:
        proc.kill()
        proc.wait(timeout=10)


@fake_jvm
@posix_only
@pytest.mark.parametrize("signame", ["SIGTERM", "SIGINT", "SIGHUP"])
def test_a_lodestar_stopped_mid_conversion_leaves_no_folder_and_no_converter(
    signame: str, machine: Machine, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The stage-A attack (V-01): SIGTERM killed LODESTAR where it stood — the private folder with
    the schedule stayed, and the converter ran on and wrote into it. And in LODESTAR's real shape
    even Ctrl+C left the converter running: the request threads are daemons nobody waits for.
    Now a termination signal (SIGTERM; a closed terminal's SIGHUP) ends LODESTAR the way Ctrl+C
    does, and both stop every conversion before the process exits."""
    java, _home = machine.ready(monkeypatch, sleep=30)
    proc, port, out = _lodestar(machine, MPP.hex())
    pid = 0
    try:
        threading.Thread(target=_get, args=(port, "/convert"), daemon=True).start()
        seen = _converting(java)
        pid = seen["pid"]
        private = Path(seen["argv"][-2]).parent
        assert (private / "input.mpp").read_bytes() == MPP  # the copy IS on disk right now
        proc.send_signal(getattr(signal, signame))
        code = proc.wait(timeout=30)
        outlived = not _gone(pid)  # judged BEFORE this test ends a stray converter itself
    finally:
        _end(proc)
        if pid and _running(pid):
            os.kill(pid, signal.SIGKILL)  # never leave a stray converter behind this test
    said = out.read_text(encoding="utf-8", errors="replace")
    assert (code, said.splitlines()[-1]) == (0, "LODESTAR stopped."), said
    assert not private.exists() and machine.left() == []
    assert not outlived, "the converter outlived LODESTAR"


@fake_jvm
@posix_only
def test_a_lodestar_stopped_while_a_java_wrapper_converts_leaves_no_jvm_and_does_not_linger(
    machine: Machine, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The stage-A re-check (AV-08), SIGTERM's side: with a ``java`` that runs the JVM as its child,
    LODESTAR sat out its whole 10 s stop wait (the request thread was still reading the pipes the
    JVM held) and then exited with the JVM still running. Now the kill reaches the converter's
    whole process group: LODESTAR stops at once, and nothing it started is left running."""
    java, _home = machine.ready(monkeypatch, child_sleep=30)
    proc, port, out = _lodestar(machine, MPP.hex())
    started: list[int] = []
    try:
        threading.Thread(target=_get, args=(port, "/convert"), daemon=True).start()
        seen = _converting(java)
        started = [seen["pid"], *children(java, wait=True)]
        private = Path(seen["argv"][-2]).parent
        began = time.monotonic()
        proc.send_signal(signal.SIGTERM)
        code = proc.wait(timeout=30)
        took = time.monotonic() - began
        outlived = [pid for pid in started if not _gone(pid)]
    finally:
        _end(proc)
        for pid in started:
            if _running(pid):
                os.kill(pid, signal.SIGKILL)
    said = out.read_text(encoding="utf-8", errors="replace")
    assert (code, said.splitlines()[-1]) == (0, "LODESTAR stopped."), said
    assert took < 5, took  # not the 10 s stop wait
    assert not private.exists() and machine.left() == []
    assert outlived == [], "the wrapper's JVM outlived LODESTAR"


@fake_jvm
@posix_only
@pytest.mark.parametrize(
    "first, second", [("SIGTERM", "SIGINT"), ("SIGINT", "SIGINT"), ("SIGINT", "SIGTERM")]
)
def test_a_second_signal_cannot_cut_lodestars_clean_up_short(
    first: str, second: str, machine: Machine, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The stage-A re-check (AV-01): a Ctrl+C that landed while LODESTAR was cleaning up after a
    first signal raised KeyboardInterrupt out of the clean-up itself; LODESTAR died mid-way, its
    request thread halted mid-removal, and the private folder with the schedule's copy STAYED.
    Now the first terminating signal of ANY kind — SIGINT included — mutes every later one until
    the clean-up has finished. The fake converter fills the folder with 10,000 files, so that
    removing it takes long enough (70 ms here, measured) for the second signal, sent 3 ms after
    the first, to land in the middle of the clean-up however the machine is loaded."""
    java, _home = machine.ready(monkeypatch, sleep=30, files=10000)
    proc, port, out = _lodestar(machine, MPP.hex())
    pid = 0
    try:
        threading.Thread(target=_get, args=(port, "/convert"), daemon=True).start()
        seen = _converting(java)
        pid = seen["pid"]
        private = Path(seen["argv"][-2]).parent
        assert (private / "input.mpp").read_bytes() == MPP
        deadline = time.monotonic() + 30
        while len(os.listdir(private)) < 10000 and time.monotonic() < deadline:
            time.sleep(0.05)  # until the fake converter has filled the folder
        proc.send_signal(getattr(signal, first))
        time.sleep(0.003)
        proc.send_signal(getattr(signal, second))
        code = proc.wait(timeout=30)
        outlived = not _gone(pid)
    finally:
        _end(proc)
        if pid and _running(pid):
            os.kill(pid, signal.SIGKILL)
    said = out.read_text(encoding="utf-8", errors="replace")
    assert (code, said.splitlines()[-1]) == (0, "LODESTAR stopped."), said
    assert not private.exists() and machine.left() == []
    assert not outlived, "the converter outlived LODESTAR"


@fake_jvm
@posix_only
def test_a_killed_lodestars_folder_stays_only_until_the_next_start_sweeps_it(
    machine: Machine, monkeypatch: pytest.MonkeyPatch
) -> None:
    """SIGKILL runs no code of LODESTAR's at all, so its private folder stays (this is the part no
    program can prevent) — until LODESTAR's next start, which sweeps a folder of that name, of
    this user, older than any conversion can live (the age is set to 0 s here)."""
    java, _home = machine.ready(monkeypatch, sleep=30)
    proc, port, _out = _lodestar(machine, MPP.hex())
    pid = 0
    try:
        threading.Thread(target=_get, args=(port, "/convert"), daemon=True).start()
        seen = _converting(java)
        pid = seen["pid"]
        proc.send_signal(signal.SIGKILL)
        proc.wait(timeout=30)
    finally:
        _end(proc)
        if pid and _running(pid):
            os.kill(pid, signal.SIGKILL)  # the converter outlives a killed LODESTAR: end it here
    private = Path(seen["argv"][-2]).parent
    assert (private / "input.mpp").read_bytes() == MPP
    proc, _port, out = _lodestar(machine, MPP.hex(), "0")
    try:
        assert not private.exists() and machine.left() == []
        proc.send_signal(signal.SIGTERM)
        assert proc.wait(timeout=30) == 0, out.read_text(errors="replace")
    finally:
        _end(proc)


@posix_only
def test_the_stop_hook_takes_only_signals_at_their_default_mutes_them_and_puts_them_back() -> None:
    """LODESTAR's hook (``lodestar.__main__``) turns SIGTERM — and, since the stage-A re-check
    (AV-01), SIGINT too when it is at Python's own default — into the Ctrl+C path; a signal the
    operator chose to ignore (``nohup`` ignores SIGHUP, a shell's background job SIGINT) stays
    ignored; once ONE has arrived, every later one of them, of ANY kind, is a no-op until the
    clean-up has finished (the hook mutes them itself: SIG_IGN prints "Signal N ignored due to
    race condition" when two arrive together, measured), and so is every one that arrives once
    ``main()`` has begun its clean-up without one (Quit); on the way out each signal is put back
    as it was."""
    from schedule_forensics.lodestar import __main__ as entry

    numbers = (signal.SIGINT, signal.SIGTERM, signal.SIGHUP)
    before = {number: signal.getsignal(number) for number in numbers}

    def at_their_defaults() -> None:
        signal.signal(signal.SIGINT, signal.default_int_handler)
        signal.signal(signal.SIGTERM, signal.SIG_DFL)
        signal.signal(signal.SIGHUP, signal.SIG_IGN)

    def muted(hook: Any, number: int) -> object:
        # a KeyboardInterrupt let out of a test ends the whole pytest run: say it, by name
        try:
            return hook(number, None)
        except KeyboardInterrupt:
            pytest.fail(f"signal {number} was not muted once the clean-up had begun")

    try:
        for first, then in ((signal.SIGTERM, signal.SIGINT), (signal.SIGINT, signal.SIGTERM)):
            at_their_defaults()
            restore = entry._stop_on_signals()
            try:
                assert signal.getsignal(signal.SIGHUP) is signal.SIG_IGN
                hooks = {n: signal.getsignal(n) for n in (signal.SIGINT, signal.SIGTERM)}
                for hook in hooks.values():
                    assert callable(hook) and hook is not signal.default_int_handler
                with pytest.raises(KeyboardInterrupt):
                    hooks[first](first, None)
                # muted for the clean-up: every later signal, of either kind, is a no-op
                assert muted(hooks[then], then) is None
                assert muted(hooks[first], first) is None
                assert {n: signal.getsignal(n) for n in hooks} == hooks  # still the hook's own
            finally:
                restore()
            assert signal.getsignal(signal.SIGINT) is signal.default_int_handler
            assert signal.getsignal(signal.SIGTERM) is signal.SIG_DFL
            assert signal.getsignal(signal.SIGHUP) is signal.SIG_IGN
        # a clean-up begun with no signal at all (Quit): the first signal is muted as well
        at_their_defaults()
        clean_up = entry._CleanUp()
        restore = entry._stop_on_signals(clean_up)
        try:
            hook = signal.getsignal(signal.SIGINT)
            assert callable(hook)
            clean_up.begun = True
            assert muted(hook, signal.SIGINT) is None
        finally:
            restore()
        signal.signal(signal.SIGINT, signal.SIG_IGN)  # a background job's: it stays ignored
        restore = entry._stop_on_signals()
        try:
            assert signal.getsignal(signal.SIGINT) is signal.SIG_IGN
        finally:
            restore()
    finally:
        for number, handler in before.items():
            signal.signal(number, handler)


@posix_only
def test_a_ctrl_c_during_a_clean_up_that_quit_began_cannot_cut_it_short(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """Quit ends ``serve_forever()`` with no signal at all; ``main()`` then marks its clean-up as
    begun, so a Ctrl+C that lands IN it is muted like a second one (the stage-A re-check, AV-01)
    and the clean-up — ``mpp_bridge.stop()`` and the server's close — runs to its end. LODESTAR's
    real ``main()``, its server and the bridge's stop stood in for. (Since B7 the server's Quit
    runs a ``stop()`` of its own on the request thread BEFORE it answers; this is ``main()``'s,
    after it, and it returns the folders it could not remove: here none.)"""
    from schedule_forensics.lodestar import __main__ as entry

    done: list[str] = []

    class Quit:
        server_port = 1

        def serve_forever(self, poll_interval: float) -> None:
            return None  # what Quit's shutdown() makes it do

        def server_close(self) -> None:
            done.append("closed")

    def stop() -> list[str]:
        os.kill(os.getpid(), signal.SIGINT)  # Ctrl+C, in the middle of the clean-up
        for _ in range(100_000):  # bytecode for the signal's handler to run in
            pass
        done.append("stopped")
        return []  # every folder removed

    monkeypatch.setattr(entry, "serve", lambda _port: Quit())
    monkeypatch.setattr(entry.mpp_bridge, "sweep", lambda: [])
    monkeypatch.setattr(entry.mpp_bridge, "stop", stop)
    before = signal.getsignal(signal.SIGINT)
    signal.signal(signal.SIGINT, signal.default_int_handler)  # as from a terminal
    try:
        try:
            code = entry.main(["--no-browser", "--no-shortcut"])
        except KeyboardInterrupt:
            pytest.fail("a Ctrl+C during the clean-up cut it short")
        restored = signal.getsignal(signal.SIGINT)
    finally:
        signal.signal(signal.SIGINT, before)
    assert (code, done) == (0, ["stopped", "closed"])
    assert capsys.readouterr().out.splitlines()[-1] == "LODESTAR stopped."
    assert restored is signal.default_int_handler  # main() put it back as it found it


def test_main_names_each_folder_stop_left_on_the_way_out_after_a_ctrl_c(
    machine: Machine, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """Attack SK2-03 (G47 as amended): on the Ctrl+C way out ``main()`` threw away what its own
    ``stop()`` could not remove and printed "LODESTAR stopped." over a copy of the schedule still
    on disk. EVERY way out names what is left: each folder ``stop()`` returns is printed in
    ``_discard``'s sentence before that last line. LODESTAR's real ``main()``; its server, the
    shortcut and the start-up sweep stood in for; the removal fails (``rmtree`` a no-op, as a held
    file makes it on Windows)."""
    from schedule_forensics.lodestar import __main__ as entry

    folders = [machine.systmp / "lodestar-mpp-abcdefgh", machine.systmp / "lodestar-mpp-ijklmnop"]
    for folder in folders:
        folder.mkdir()
        (folder / "input.mpp").write_bytes(MPP)
        mpp_bridge._LIVE[str(folder)] = None  # a conversion between two of its steps
    monkeypatch.setattr(mpp_bridge, "STOP_WAIT_S", 0.05)
    _removals(monkeypatch, lambda *_args, **_kwargs: None)  # the removal fails, and says nothing

    class CtrlC:
        server_port = 1

        def serve_forever(self, poll_interval: float) -> None:
            raise KeyboardInterrupt  # the operator presses Ctrl+C

        def server_close(self) -> None:
            return None

    monkeypatch.setattr(entry, "serve", lambda _port: CtrlC())
    monkeypatch.setattr(entry.mpp_bridge, "sweep", lambda: [])
    before = signal.getsignal(signal.SIGINT)
    try:
        code = entry.main(["--no-browser", "--no-shortcut"])
    finally:
        signal.signal(signal.SIGINT, before)
    printed = capsys.readouterr().out.splitlines()
    assert code == 0 and all((folder / "input.mpp").is_file() for folder in folders)
    assert printed[-3:] == [
        *(_LEFT_BEHIND.format(folder=folder, why="it is still there") for folder in folders),
        "LODESTAR stopped.",
    ]


_CONVERTING_HERE = r"""
import signal, sys
signal.signal(signal.SIGINT, signal.default_int_handler)  # as from a terminal
from schedule_forensics.lodestar import mpp_bridge
mpp_bridge.convert(bytes.fromhex(sys.argv[1]), "plan.mpp")
"""


@fake_jvm
@posix_only
def test_ctrl_c_in_the_thread_that_converts_ends_the_converter_too(
    machine: Machine, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Ctrl+C lands in the thread that is waiting on the converter: the converter is killed and
    its folder removed on the way out, as ``subprocess.run`` did before the converter was
    started through ``Popen`` (the stage-A attack's 6i shape: a conversion in the main thread)."""
    java, _home = machine.ready(monkeypatch, sleep=30)
    env = {**os.environ, "TMPDIR": str(machine.systmp)}
    if site.USER_BASE:
        env.setdefault("PYTHONUSERBASE", site.USER_BASE)
    proc = _REAL_POPEN(
        [sys.executable, "-c", _CONVERTING_HERE, MPP.hex()],
        cwd=machine.cwd,
        env=env,
        stdin=subprocess.DEVNULL,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )
    pid = 0
    try:
        seen = _converting(java)
        pid = seen["pid"]
        proc.send_signal(signal.SIGINT)
        _out, err = proc.communicate(timeout=30)
        outlived = not _gone(pid)
    finally:
        _end(proc)
        if pid and _running(pid):
            os.kill(pid, signal.SIGKILL)
    assert b"KeyboardInterrupt" in err
    assert not Path(seen["argv"][-2]).parent.exists() and machine.left() == []
    assert not outlived, "the converter outlived Ctrl+C"


@fake_jvm
def test_the_next_conversion_sweeps_what_a_killed_lodestar_left(
    machine: Machine, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The same sweep runs before every conversion: here the clock reads a day later."""
    machine.ready(monkeypatch)
    left = machine.systmp / "lodestar-mpp-k1lled00"
    left.mkdir()
    (left / "input.mpp").write_bytes(MPP)
    clock = time.time
    monkeypatch.setattr(
        mpp_bridge, "time", types.SimpleNamespace(time=lambda: clock() + 86400, sleep=time.sleep)
    )
    assert mpp_bridge.convert(MPP, NAME) == XML
    assert not left.exists() and machine.left() == []


@posix_only
def test_the_sweep_removes_only_old_private_folders_of_this_users_making(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Never anything else: not a younger folder (another LODESTAR may be converting in it right
    now), not a name of another shape, not a file or a link of that name (nor what the link
    names), not another user's folder, not one this process is using — and a link INSIDE a folder
    it removes is removed as a link, what it names stays."""
    systmp = tmp_path / "systmp"
    systmp.mkdir()
    monkeypatch.setattr(tempfile, "tempdir", str(systmp))
    monkeypatch.setattr(mpp_bridge, "_LIVE", {})
    outside = tmp_path / "outside"
    outside.mkdir()
    (outside / "keep.txt").write_text("not the sweep's", encoding="utf-8")
    old = systmp / "lodestar-mpp-old_0042"
    (old / "deeper").mkdir(parents=True)
    (old / "input.mpp").write_bytes(MPP)
    (old / "deeper" / "converted.xml").write_bytes(XML)
    (old / "a link out").symlink_to(outside)
    kept = [
        systmp / shape
        for shape in (
            "lodestar-mpp-OLD_0042",  # another case
            "lodestar-mpp-old_004",  # seven characters
            "lodestar-mpp-old_00420",  # nine
            "lodestar-mppXold_0042",
            "xlodestar-mpp-old_0042",
            "sf-mpxj-old_0042",  # the product's own prefix
        )
    ]
    for folder in kept:
        folder.mkdir()
    a_file = systmp / "lodestar-mpp-afile000"
    a_file.write_bytes(MPP)
    a_link = systmp / "lodestar-mpp-alink000"
    a_link.symlink_to(outside)
    in_use = systmp / "lodestar-mpp-inuse000"
    in_use.mkdir()
    mpp_bridge._LIVE[str(in_use)] = None
    others = systmp / "lodestar-mpp-others00"
    others.mkdir()
    if os.geteuid() == 0:
        os.chown(others, 65534, -1)
    every = [old, *kept, a_file, a_link, in_use, others]
    young = time.time() + mpp_bridge.SWEEP_AFTER_S - 60  # all of them changed a minute "ago"
    assert mpp_bridge.sweep(now=young) == []
    assert all(os.path.lexists(place) for place in every)
    later = time.time() + mpp_bridge.SWEEP_AFTER_S + 60
    swept = mpp_bridge.sweep(now=later)
    expected = [str(old)] + ([] if os.geteuid() == 0 else [str(others)])
    assert sorted(swept) == sorted(expected)
    assert not os.path.lexists(old)
    assert all(os.path.lexists(place) for place in every if str(place) not in expected)
    assert (outside / "keep.txt").read_text(encoding="utf-8") == "not the sweep's"
    assert a_link.resolve() == outside.resolve()


@posix_only
def test_the_sweep_leaves_another_users_folder_alone(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Every folder this test makes is its own; seen by ANOTHER user's LODESTAR, none is."""
    monkeypatch.setattr(tempfile, "tempdir", str(tmp_path))
    mine = tmp_path / "lodestar-mpp-mine0000"
    mine.mkdir()
    monkeypatch.setattr(os, "geteuid", lambda: os.getuid() + 4242)
    assert mpp_bridge.sweep(now=time.time() + 86400) == [] and mine.is_dir()


def test_a_sweep_of_a_temp_folder_that_cannot_be_read_says_nothing_and_removes_nothing(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(tempfile, "tempdir", str(tmp_path / "no such folder"))
    assert mpp_bridge.sweep(now=time.time() + 86400) == []


@fake_jvm
def test_stop_ends_a_conversion_running_in_another_thread_and_starts_no_new_one(
    machine: Machine, monkeypatch: pytest.MonkeyPatch
) -> None:
    """What LODESTAR's termination hook calls: the converter is killed at once (not left to its
    180 s), its folder goes, and no conversion starts after it."""
    java, _home = machine.ready(monkeypatch, sleep=30)
    failed: list[BaseException] = []

    def work() -> None:
        try:
            mpp_bridge.convert(MPP, NAME)
        except BaseException as exc:  # what the request thread was told, whatever it was
            failed.append(exc)

    worker = threading.Thread(target=work, daemon=True)
    worker.start()
    seen = _converting(java)
    began = time.monotonic()
    mpp_bridge.stop()
    assert time.monotonic() - began < 5
    worker.join(timeout=10)
    assert not worker.is_alive() and len(failed) == 1 and isinstance(failed[0], BridgeError)
    assert not Path(seen["argv"][-2]).parent.exists() and machine.left() == []
    assert _gone(seen["pid"])
    with pytest.raises(BridgeError, match=r"LODESTAR is stopping, so the \.mpp was not converted"):
        mpp_bridge.convert(MPP, NAME)
    assert len(conversions(java)) == 1


@fake_jvm
def test_stop_removes_a_folder_its_conversion_did_not_remove_in_time(
    machine: Machine, monkeypatch: pytest.MonkeyPatch
) -> None:
    stranded = machine.systmp / "lodestar-mpp-stuck000"
    stranded.mkdir()
    (stranded / "input.mpp").write_bytes(MPP)
    mpp_bridge._LIVE[str(stranded)] = None  # a conversion whose thread never comes back
    monkeypatch.setattr(mpp_bridge, "STOP_WAIT_S", 0.2)
    began = time.monotonic()
    mpp_bridge.stop()
    assert time.monotonic() - began < 2 and not stranded.exists()


def test_stop_removes_a_folder_its_conversion_came_back_without_removing(
    machine: Machine, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A conversion that comes back in time but could NOT remove its own folder (a scanner held a
    file; its sentence says so) leaves the table of live conversions with the folder still on
    disk: stop() looks at every folder that was live when it began, and removes that one too."""
    left = machine.systmp / "lodestar-mpp-failed00"
    left.mkdir()
    (left / "input.mpp").write_bytes(MPP)
    mpp_bridge._LIVE[str(left)] = None

    def comes_back() -> None:
        time.sleep(0.2)
        with mpp_bridge._LIVE_CHANGED:  # as a conversion's way out does, its removal having failed
            mpp_bridge._LIVE.pop(str(left))
            mpp_bridge._LIVE_CHANGED.notify_all()

    worker = threading.Thread(target=comes_back, daemon=True)
    worker.start()
    mpp_bridge.stop()
    worker.join(timeout=5)
    assert not os.path.lexists(left)


def test_stop_returns_every_folder_it_could_not_remove(
    machine: Machine, monkeypatch: pytest.MonkeyPatch
) -> None:
    """G33 (B7): ``stop()`` returned None and never looked after ``_remove`` — whose contract is
    that the caller looks — so with the removal failing a copy of the schedule stayed on disk and
    nothing said so (map M2, S1). Now it returns every folder still on disk once it has tried: one
    whose conversion never came back, and one whose conversion came back without removing it —
    and only those: a folder it did remove is not named. A second ``stop()`` (``main()``'s own,
    after Quit's) names them again while they are there."""
    stuck = machine.systmp / "lodestar-mpp-stuck000"
    back = machine.systmp / "lodestar-mpp-back0000"
    goes = machine.systmp / "lodestar-mpp-goes0000"
    for folder in (stuck, back, goes):
        folder.mkdir()
        (folder / "input.mpp").write_bytes(MPP)
        mpp_bridge._LIVE[str(folder)] = None
    real_rmtree = shutil.rmtree

    def held(path: str, *args: Any, **kwargs: Any) -> None:  # a scanner holds two of them
        if Path(path) == goes:
            real_rmtree(path, *args, **kwargs)
        # stuck's and back's files are held open: nothing is removed, and nothing is said

    _removals(monkeypatch, held)
    monkeypatch.setattr(mpp_bridge, "STOP_WAIT_S", 0.5)

    def comes_back() -> None:
        time.sleep(0.1)
        with mpp_bridge._LIVE_CHANGED:  # as a conversion's way out does, its removal having failed
            mpp_bridge._LIVE.pop(str(back))
            mpp_bridge._LIVE_CHANGED.notify_all()

    worker = threading.Thread(target=comes_back, daemon=True)
    worker.start()
    left = mpp_bridge.stop()
    worker.join(timeout=5)
    assert isinstance(left, list) and sorted(left) == sorted([str(stuck), str(back)])
    assert len(set(left)) == len(left)  # each folder once
    assert stuck.is_dir() and back.is_dir() and not goes.exists()
    again = mpp_bridge.stop()  # back is no longer live: only the bridge's memory can name it
    assert sorted(again) == sorted([str(stuck), str(back)])
    real_rmtree(stuck)
    assert mpp_bridge.stop() == [str(back)]  # gone by hand: named no more
    real_rmtree(back)


@fake_jvm
def test_a_folder_a_finished_conversion_left_is_remembered_until_it_is_gone(
    machine: Machine, monkeypatch: pytest.MonkeyPatch
) -> None:
    """G47 (map M2, H2 a): a conversion that FINISHED and could not remove its folder told its
    own upload so (``_discard``'s sentence) — and then dropped the folder from the table of live
    conversions: a later ``stop()``, with a working removal at hand, neither removed it nor could
    name it, and Quit's page said "gone" over ``input.mpp`` and ``converted.xml`` (S13). The bridge
    now REMEMBERS such a folder until it is gone: ``stop()`` names it while it cannot be removed,
    removes it once it can, and names it no more once it is gone."""
    java, _home = machine.ready(monkeypatch)
    real_rmtree = shutil.rmtree
    _removals(monkeypatch, _locked)
    with pytest.raises(BridgeError) as kept:
        mpp_bridge.convert(MPP, NAME)
    (seen,) = conversions(java)
    left = Path(seen["argv"][-2]).parent
    assert str(kept.value) == _LEFT_BEHIND.format(folder=left, why="Permission denied")
    assert {"input.mpp", "converted.xml"} <= set(os.listdir(left))  # a copy of the schedule, twice
    assert mpp_bridge.stop() == [str(left)]  # still held: remembered, and named
    assert mpp_bridge.stop() == [str(left)]  # main()'s own stop() after Quit's names it again
    _removals(monkeypatch, real_rmtree)  # the scanner lets go
    assert mpp_bridge.stop() == [] and not left.exists()  # removed now, and named no more
    assert machine.left() == []
    # one removed by hand (or swept) meanwhile is named no more either
    monkeypatch.setattr(mpp_bridge, "_STOPPED", threading.Event())
    _removals(monkeypatch, _locked)
    with pytest.raises(BridgeError):
        mpp_bridge.convert(MPP, NAME)
    (other,) = [Path(c["argv"][-2]).parent for c in conversions(java)][1:]
    assert other.is_dir()
    real_rmtree(other)
    assert mpp_bridge.stop() == []


@fake_jvm
def test_a_conversion_that_quit_stopped_says_lodestar_is_stopping(
    machine: Machine, monkeypatch: pytest.MonkeyPatch, spy: Spy
) -> None:
    """Map M2, H2 c (B7): a conversion ``stop()`` ended told its upload "The .mpp converter
    stopped on … (exit -9). Open the schedule in MS Project and save it again …" — advice that is
    false: nothing is wrong with the file, LODESTAR is stopping. Now it says so. And no conversion
    asked for once LODESTAR is stopping starts anything — not even ``java -version`` — however
    close the two come: a ``stop()`` that lands between ``convert()``'s first look and the moment
    it holds its lock is caught by the second look, before ``capability()``."""
    stopping = "LODESTAR is stopping, so the .mpp was not converted."
    java, _home = machine.ready(monkeypatch, sleep=30)
    told: list[BaseException] = []

    def work() -> None:
        try:
            mpp_bridge.convert(MPP, NAME)
        except BaseException as exc:  # what the request thread was told, whatever it was
            told.append(exc)

    worker = threading.Thread(target=work, daemon=True)
    worker.start()
    seen = _converting(java)
    mpp_bridge.stop()
    worker.join(timeout=10)
    assert [(type(exc), str(exc)) for exc in told] == [(BridgeError, stopping)]
    assert _gone(seen["pid"]) and machine.left() == []
    started = len(spy.calls)
    with pytest.raises(BridgeError) as after:
        mpp_bridge.convert(MPP, NAME)
    assert str(after.value) == stopping and spy.calls[started:] == []  # nothing started

    # stop() landing in the instant between convert()'s first look at it and holding the lock
    monkeypatch.setattr(mpp_bridge, "_STOPPED", threading.Event())
    machine.java(java)  # a converter that would answer at once

    class StopLandsHere:
        def __init__(self) -> None:
            self.lock = threading.Lock()

        def acquire(self, blocking: bool = True, timeout: float = -1) -> bool:
            mpp_bridge.stop()
            return self.lock.acquire(blocking, timeout)

        def release(self) -> None:
            self.lock.release()

    monkeypatch.setattr(mpp_bridge, "_CONVERTING", StopLandsHere(), raising=False)
    started = len(spy.calls)
    with pytest.raises(BridgeError) as raced:
        mpp_bridge.convert(MPP, NAME)
    assert str(raced.value) == stopping and spy.calls[started:] == []
    assert len(conversions(java)) == 1 and machine.left() == []

    # asked for while stop() is still ending the one that holds the lock: stopping, not "busy"
    held = threading.Lock()
    held.acquire()  # the conversion stop() is ending holds it
    monkeypatch.setattr(mpp_bridge, "_CONVERTING", held)
    with pytest.raises(BridgeError) as meanwhile:
        mpp_bridge.convert(MPP, NAME)
    assert str(meanwhile.value) == stopping and spy.calls[started:] == []


@fake_jvm
@posix_only
def test_stop_ends_a_java_wrapper_and_the_jvm_it_runs_at_once(
    machine: Machine, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The stage-A re-check (AV-08): with a ``java`` that runs the JVM as its child, stop() killed
    the wrapper alone and then sat out its whole wait, because the converting thread was still
    reading pipes the JVM held. Now the kill reaches the converter's whole process group."""
    java, _home = machine.ready(monkeypatch, child_sleep=30)
    failed: list[BaseException] = []

    def work() -> None:
        try:
            mpp_bridge.convert(MPP, NAME)
        except BaseException as exc:  # what the request thread was told, whatever it was
            failed.append(exc)

    worker = threading.Thread(target=work, daemon=True)
    worker.start()
    started: list[int] = []
    try:
        seen = _converting(java)
        started = [seen["pid"], *children(java, wait=True)]
        began = time.monotonic()
        mpp_bridge.stop()
        took = time.monotonic() - began
        worker.join(timeout=10)
        outlived = [pid for pid in started if not _gone(pid)]
    finally:
        for pid in started:
            if _running(pid):
                os.kill(pid, signal.SIGKILL)
    assert took < 5, took  # STOP_WAIT_S is 10: a stop() that waited on the pipes sat it out
    assert not worker.is_alive() and len(failed) == 1 and isinstance(failed[0], BridgeError)
    assert outlived == [], "the wrapper's JVM outlived stop()"
    assert not Path(seen["argv"][-2]).parent.exists() and machine.left() == []


def _cut_the_first_removal_short(monkeypatch: pytest.MonkeyPatch) -> list[str]:
    """Make the FIRST removal of a folder stop part-way with Ctrl+C — it deletes one file of the
    folder, then raises KeyboardInterrupt — and every later one the real removal. Returns the
    folder whose removal was cut short."""
    real_rmtree = shutil.rmtree
    cut: list[str] = []

    def cut_short(path: str, *args: Any, **kwargs: Any) -> None:
        if not cut:
            cut.append(str(path))
            next(p for p in sorted(Path(path).rglob("*")) if p.is_file()).unlink()
            raise KeyboardInterrupt
        real_rmtree(path, *args, **kwargs)

    # ``TemporaryDirectory`` reaches ``rmtree`` through ``shutil`` on some Pythons and through an
    # alias of its own, bound at import, on others (Debian's 3.11 and 3.12)
    monkeypatch.setattr(shutil, "rmtree", cut_short)
    monkeypatch.setattr(tempfile, "_rmtree", cut_short, raising=False)
    return cut


@fake_jvm
def test_a_conversions_removal_a_ctrl_c_cuts_short_is_finished_before_it_goes_on(
    machine: Machine, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The stage-A re-check (AV-01): ``TemporaryDirectory`` gives up its own safety net when its
    clean-up STARTS, so a Ctrl+C that lands part-way through removing the private folder left the
    rest of it — the schedule's copy — on disk. Now the removal is finished first; then the
    interruption goes on."""
    java, _home = machine.ready(monkeypatch)
    cut = _cut_the_first_removal_short(monkeypatch)
    with pytest.raises(KeyboardInterrupt):
        mpp_bridge.convert(MPP, NAME)
    (seen,) = conversions(java)
    assert cut == [str(Path(seen["argv"][-2]).parent)]
    assert machine.left() == []


def test_stop_finishes_a_removal_an_interruption_cuts_short(
    machine: Machine, monkeypatch: pytest.MonkeyPatch
) -> None:
    stranded = machine.systmp / "lodestar-mpp-stuck000"
    stranded.mkdir()
    for n in range(3):
        (stranded / f"part{n}.dat").write_bytes(MPP)
    mpp_bridge._LIVE[str(stranded)] = None  # a conversion whose thread never comes back
    monkeypatch.setattr(mpp_bridge, "STOP_WAIT_S", 0.2)
    cut = _cut_the_first_removal_short(monkeypatch)
    with pytest.raises(KeyboardInterrupt):
        mpp_bridge.stop()
    assert cut == [str(stranded)] and not os.path.lexists(stranded)


def test_the_sweep_finishes_a_removal_an_interruption_cuts_short(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """At LODESTAR's start the sweep runs before any signal is LODESTAR's own: a Ctrl+C then is
    the operator's to give, and it is honoured — once the folder under removal is gone."""
    monkeypatch.setattr(tempfile, "tempdir", str(tmp_path))
    monkeypatch.setattr(mpp_bridge, "_LIVE", {})
    old = tmp_path / "lodestar-mpp-old_0042"
    old.mkdir()
    for n in range(3):
        (old / f"part{n}.dat").write_bytes(MPP)
    cut = _cut_the_first_removal_short(monkeypatch)
    with pytest.raises(KeyboardInterrupt):
        mpp_bridge.sweep(now=time.time() + 86400)
    assert cut == [str(old)] and not os.path.lexists(old)


def test_a_remembered_folder_is_swept_once_old_and_forgotten_once_gone(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """B7: a folder an ended conversion could not remove is REMEMBERED, not live — so the sweep
    (the next start, the next conversion) still removes it once it is older than any conversion
    can live; and the bridge forgets a remembered folder once it is gone, swept or removed by hand,
    while one still on disk stays remembered."""
    monkeypatch.setattr(tempfile, "tempdir", str(tmp_path))
    old = tmp_path / "lodestar-mpp-left0000"
    old.mkdir()
    (old / "input.mpp").write_bytes(MPP)
    by_hand = tmp_path / "lodestar-mpp-hand0000"  # removed by the operator meanwhile
    elsewhere = tmp_path / "another temp folder" / "lodestar-mpp-else0000"  # TEMP changed since
    elsewhere.mkdir(parents=True)
    for folder in (old, by_hand, elsewhere):
        mpp_bridge._LEFT[str(folder)] = None
    assert mpp_bridge.sweep(now=time.time() + mpp_bridge.SWEEP_AFTER_S + 60) == [str(old)]
    assert not old.exists() and list(mpp_bridge._LEFT) == [str(elsewhere)]


# ── what a failure says ──────────────────────────────────────────────────────────────────────

_RESAVE = (
    "Open the schedule in MS Project and save it again, or save it as XML (File > Save As > XML "
    "Format) and load that file."
)


@fake_jvm
def test_a_failing_converters_message_carries_no_folder_and_no_word_of_the_file(
    machine: Machine, monkeypatch: pytest.MonkeyPatch, spy: Spy
) -> None:
    """The crash names the private folder and QUOTES an activity. What the operator is shown is
    the exit code and the exception's CLASS — the last stderr line is a stack frame anyway."""
    java, _home = machine.ready(monkeypatch, exit=1, payload=None, stderr=CRASH)
    with pytest.raises(BridgeError) as crashed:
        mpp_bridge.convert(MPP, NAME)
    assert str(crashed.value) == (
        f"The .mpp converter stopped on {NAME} (exit 1, java.lang.NumberFormatException). {_RESAVE}"
    )
    (seen,) = conversions(java)
    private = Path(seen["argv"][-2]).parent
    printed = spy.stderr[-1].decode()  # what the module was handed: both ARE in it
    assert f"could not read {private / 'input.mpp'}\n" in printed
    assert 'For input string: "ACTIVITY 4471 REDESIGN"\n' in printed
    for leak in (str(private), private.name, "ACTIVITY", "4471", "REDESIGN", os.sep, "\\"):
        assert leak not in str(crashed.value), leak


@fake_jvm
@pytest.mark.parametrize(
    ("spec", "said"),
    [
        pytest.param(
            {"exit": 2, "stderr": UNRECOGNISED},
            f"The .mpp converter did not recognise {NAME} as an MS Project schedule (it may be "
            f"damaged, or saved in a form the converter cannot read). {_RESAVE}",
            id="unrecognised",
        ),
        pytest.param(
            {"exit": 1, "stderr": OUT_OF_MEMORY},
            f"The .mpp converter ran out of memory on {NAME} (it is limited to 512 MB). Save the "
            "schedule from MS Project as XML (File > Save As > XML Format) and load that file.",
            id="out-of-memory",
        ),
        pytest.param(
            {
                "exit": 1,
                "stderr": 'Exception in thread "main" org.mpxj.MPXJException: File is password '
                "protected. Please enter password.\n\tat org.mpxj.mpp.MPPReader.read(X.java:1)\n",
            },
            f"{NAME} is password-protected, so the .mpp converter cannot open it. Save a copy "
            "without the password in MS Project, or save it as XML (File > Save As > XML "
            "Format), and load that file.",
            id="password",
        ),
        pytest.param(
            {
                "exit": 1,
                "stderr": 'Exception in thread "main" org.mpxj.MPXJException: Invalid file format\n'
                "\tat org.mpxj.reader.UniversalProjectReader.read(X.java:1)\n\t... 3 more\n",
            },
            f"The .mpp converter stopped on {NAME} (exit 1, org.mpxj.MPXJException: Invalid file "
            f"format). {_RESAVE}",
            id="mpxj-own-phrase",
        ),
        pytest.param(
            {
                "exit": 1,
                "stderr": 'Exception in thread "main" org.mpxj.MPXJException: Invalid file format '
                "in ACTIVITY 4471\n",
            },
            f"The .mpp converter stopped on {NAME} (exit 1, org.mpxj.MPXJException). {_RESAVE}",
            id="mpxj-free-text-is-not-quoted",
        ),
        pytest.param(
            {"exit": 1, "stderr": 'Exception in thread "main" java.lang.StackOverflowError\r\n'},
            f"The .mpp converter stopped on {NAME} (exit 1, java.lang.StackOverflowError). "
            f"{_RESAVE}",
            id="windows-line-endings",
        ),
        pytest.param(
            {"exit": 137, "stderr": ""},
            f"The .mpp converter stopped on {NAME} (exit 137). {_RESAVE}",
            id="no-word-at-all",
        ),
        pytest.param(
            {"exit": 0, "payload": ""},
            f"The .mpp converter finished but wrote nothing for {NAME}. {_RESAVE}",
            id="an-empty-output",
        ),
        pytest.param(
            {"exit": 0, "payload": None},
            f"The .mpp converter finished but wrote nothing for {NAME}. {_RESAVE}",
            id="no-output",
        ),
    ],
)
def test_each_way_a_conversion_fails_has_its_own_sentence(
    spec: dict[str, Any], said: str, machine: Machine, monkeypatch: pytest.MonkeyPatch
) -> None:
    machine.ready(monkeypatch, **{"payload": None, **spec})
    with pytest.raises(BridgeError) as failed:
        mpp_bridge.convert(MPP, NAME)
    assert str(failed.value) == said
    assert machine.left() == []


CANARY = "ZQXCANARY7781"


@fake_jvm
@pytest.mark.parametrize(
    ("stderr", "named"),
    [
        pytest.param(
            'Exception in thread "main" java.lang.IllegalArgumentException: cannot read task\n'
            f"   acme.secret.{CANARY}\n\tat org.mpxj.X.read(X.java:1)\n",
            "java.lang.IllegalArgumentException",
            id="a-message-line-that-is-one-dotted-word",
        ),
        pytest.param(
            'Exception in thread "main" java.lang.IllegalArgumentException: x\n'
            f"\tproject.codename.Falcon{CANARY}: budget 4,000,000\n",
            "java.lang.IllegalArgumentException",
            id="a-message-line-shaped-like-a-class-and-its-text",
        ),
        pytest.param(
            f'Exception in thread "{CANARY}" secret.codename.{CANARY}Plan: text\n',
            None,
            id="a-class-shaped-word-after-the-thread-name",
        ),
        pytest.param(
            'Exception in thread "main" java.lang.RuntimeException: wrapper\n'
            f"Caused by: acme.secret.{CANARY}Exception: more\n",
            "java.lang.RuntimeException",
            id="a-caused-by-line-written-by-a-message",
        ),
        pytest.param(
            'Exception in thread "main" java.lang.IllegalStateException: bad\n'
            f"\tjava.lang.{CANARY}Exception\n",
            "java.lang.IllegalStateException",
            id="a-made-up-class-in-a-real-package",
        ),
        pytest.param(
            f"Caused by: org.mpxj.{CANARY}: Invalid file format\n",
            None,
            id="a-made-up-mpxj-class-with-an-mpxj-phrase",
        ),
    ],
)
def test_no_word_of_the_jvms_stderr_ever_reaches_a_message(
    stderr: str, named: str | None, machine: Machine, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The stage-A attack (V-03): an exception's message can span lines, so ANY dotted word can
    stand where a class name stands — after ``Caused by:``, alone on an indented line, after the
    thread's name. A class is named only as the module's own table spells it; the rest of what
    the JVM printed never reaches the operator."""
    machine.ready(monkeypatch, exit=1, payload=None, stderr=stderr)
    with pytest.raises(BridgeError) as failed:
        mpp_bridge.convert(MPP, NAME)
    detail = "exit 1" + (f", {named}" if named else "")
    assert str(failed.value) == f"The .mpp converter stopped on {NAME} ({detail}). {_RESAVE}"
    assert CANARY not in str(failed.value)


#: What the REAL converter (MPXJ 16.2.0, OpenJDK 21) printed in the three places a class name is
#: read from, over 61 failing conversions — five reference ``.mpp`` cut short six ways and
#: corrupted four, OLE2 noise, a ``.ppt``, a starved heap, a broken class path, a missing input
#: (LODESTAR 2.5's census, 2026-12-02). Each must be nameable.
MEASURED_THROWN = (
    "java.io.FileNotFoundException",
    "java.io.IOException",
    "java.lang.ArrayIndexOutOfBoundsException",
    "java.lang.ClassCastException",
    "java.lang.ClassNotFoundException",
    "java.lang.IllegalArgumentException",
    "java.lang.IllegalStateException",
    "java.lang.IndexOutOfBoundsException",
    "java.lang.NoClassDefFoundError",
    "java.lang.OutOfMemoryError",
    "java.lang.RuntimeException",
    "java.util.NoSuchElementException",
    "org.apache.poi.hpsf.UnexpectedPropertySetTypeException",
    "org.mpxj.MPXJException",
)


def test_the_class_table_holds_every_class_the_real_converter_was_seen_to_throw() -> None:
    assert set(MEASURED_THROWN) <= mpp_bridge._NAMEABLE_CLASSES
    for package, names in mpp_bridge._NAMEABLE.items():
        assert re.fullmatch(r"[a-z]+(\.[a-z]+)*", package), package
        assert list(names) == sorted(set(names)), package  # sorted, each once
        assert all(re.fullmatch(r"[A-Z][A-Za-z0-9]*", name) for name in names), package
    assert len(mpp_bridge._NAMEABLE_CLASSES) == sum(map(len, mpp_bridge._NAMEABLE.values()))


_THROWABLE_PROBE = """\
public class ThrowableProbe {
    public static void main(String[] names) {
        ClassLoader loader = ThrowableProbe.class.getClassLoader();
        for (String name : names) {
            String verdict;
            try {
                Class<?> found = Class.forName(name, false, loader);
                verdict = Throwable.class.isAssignableFrom(found) ? "throwable" : "not-throwable";
            } catch (Throwable missing) {
                verdict = "missing";
            }
            System.out.println(verdict + " " + name);
        }
    }
}
"""


@needs_java
def test_every_class_a_message_may_name_is_a_throwable_the_converters_jvm_loads(
    tmp_path: Path,
) -> None:
    """An independent oracle for the table: the JVM itself, on the converter's own class path."""
    probe = tmp_path / "ThrowableProbe.java"
    probe.write_text(_THROWABLE_PROBE, encoding="utf-8")
    names = sorted(mpp_bridge._NAMEABLE_CLASSES)
    classpath = os.pathsep.join([str(VENDORED / "classes"), str(VENDORED / "lib" / "*")])
    done = _REAL_RUN(
        ["java", "-cp", classpath, str(probe), *names],
        cwd=tmp_path,
        stdin=subprocess.DEVNULL,
        capture_output=True,
        text=True,
        timeout=180,
        check=False,
    )
    assert done.returncode == 0, done.stderr
    verdicts = dict(reversed(line.split(" ", 1)) for line in done.stdout.splitlines())
    assert verdicts == dict.fromkeys(names, "throwable")


@fake_jvm
def test_a_broken_setup_names_the_folder_or_the_java_at_fault(
    machine: Machine, monkeypatch: pytest.MonkeyPatch
) -> None:
    java, home = machine.ready(monkeypatch, exit=1, payload=None, stderr=NO_JARS)
    with pytest.raises(BridgeError) as incomplete:
        mpp_bridge.convert(MPP, NAME)
    assert str(incomplete.value).startswith(
        f"The .mpp converter under {home} is incomplete: a part of it could not be loaded. Copy "
        "the whole mpxj folder (classes and lib) again. "
    )
    machine.java(java, exit=1, payload=None, stderr=CLASS_TOO_NEW)
    with pytest.raises(BridgeError) as too_new:
        mpp_bridge.convert(MPP, NAME)
    assert str(too_new.value).startswith(
        f"The .mpp converter under {home} needs a newer Java than the one at {java}. "
    )


@fake_jvm
def test_a_java_that_will_not_start_at_the_moment_of_converting_is_said(
    machine: Machine, monkeypatch: pytest.MonkeyPatch, spy: Spy
) -> None:
    java, _home = machine.ready(monkeypatch)

    def vanished(argv: list[str]) -> None:
        if "MpxjToMspdi" in argv:
            raise OSError(8, "Exec format error", argv[0])

    spy.before = vanished
    with pytest.raises(BridgeError) as failed:
        mpp_bridge.convert(MPP, NAME)
    assert str(failed.value).startswith(
        f"The .mpp converter could not be started: {java} did not run (Exec format error). "
    )
    assert machine.left() == []


# ── what is refused before anything is started ───────────────────────────────────────────────


@fake_jvm
@pytest.mark.parametrize(
    "data",
    [b"", XML, b"PK\x03\x04 a workbook", bytes.fromhex("d0cf11e0a1b11a"), b"\x00" + MPP],
    ids=["empty", "xml", "zip", "seven-of-the-eight-bytes", "shifted-by-one"],
)
def test_bytes_that_do_not_begin_as_a_mpp_never_reach_a_jvm(
    data: bytes, machine: Machine, monkeypatch: pytest.MonkeyPatch, spy: Spy
) -> None:
    """The converter's reader takes ANY format it knows (XML, archives, databases); the bridge
    is for native ``.mpp`` only, so nothing else is handed to it."""
    machine.ready(monkeypatch)
    with pytest.raises(BridgeError) as refused:
        mpp_bridge.convert(data, f"/home/someone/plans/{NAME}")
    assert str(refused.value) == (
        f"{NAME} is not a native MS Project file: it does not begin the way a .mpp does. If it "
        "is a schedule saved as XML, load it as a .xml file."
    )
    assert spy.calls == [] and machine.left() == []


@fake_jvm
def test_an_environment_that_would_move_the_jvms_temp_folder_is_refused(
    machine: Machine, monkeypatch: pytest.MonkeyPatch, spy: Spy
) -> None:
    """Measured on OpenJDK 21: ``_JAVA_OPTIONS`` is applied AFTER the command line, so a
    ``java.io.tmpdir`` there would put MPXJ's working copy outside the folder that is removed."""
    machine.ready(monkeypatch)
    monkeypatch.setenv("_JAVA_OPTIONS", "-Xms64m -Djava.io.tmpdir=/var/tmp")
    with pytest.raises(BridgeError, match=r"_JAVA_OPTIONS sets java\.io\.tmpdir"):
        mpp_bridge.convert(MPP, NAME)
    assert spy.converted() == [] and machine.left() == []
    monkeypatch.setenv("_JAVA_OPTIONS", "-Xms64m")  # any other option there is the operator's own
    assert mpp_bridge.convert(MPP, NAME) == XML


@pytest.mark.parametrize(
    ("name", "shown"),
    [
        ("Master IMS.mpp", "Master IMS.mpp"),
        ("C:\\Users\\Bob Smith\\Plans\\Master IMS.mpp", "Master IMS.mpp"),
        ("/home/bob/plans/Master IMS.mpp", "Master IMS.mpp"),
        ("a\nb\x00c\td.mpp", "a b c d.mpp"),
        ("", "the file"),
        ("plans/", "the file"),
        ("x" * 200 + ".mpp", "x" * 79 + "…"),
    ],
)
def test_a_message_carries_the_last_part_of_the_name_printable_and_short(
    name: str, shown: str, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # every convert() sweeps the temporary folder first: this one is the test's own
    monkeypatch.setattr(tempfile, "tempdir", str(tmp_path))
    with pytest.raises(BridgeError) as refused:
        mpp_bridge.convert(b"not a mpp", name)
    assert str(refused.value).startswith(f"{shown} is not a native MS Project file")


#: A file name built to break a message — in its LAST part, the part a message carries: bidi
#: overrides, zero-width and format characters, NUL, line and paragraph breaks, a terminal
#: escape, a no-break space, a tab, DEL, markup.
HOSTILE = (
    "C:\\Users\\someone\\plans/"
    "\u202egnp.\u202cplan\u200b\x00a\nb\rc\x1b[31md\u2028e\u2029f\u00a0g\th\x7fi<b onclick=x>.mpp"
)


@fake_jvm
@pytest.mark.parametrize(
    ("data", "spec"),
    [
        pytest.param(b"not a mpp", {}, id="not-a-mpp"),
        pytest.param(MPP, {"exit": 2, "payload": None}, id="unrecognised"),
        pytest.param(MPP, {"exit": 1, "payload": None, "stderr": CRASH}, id="crashed"),
        pytest.param(MPP, {"exit": 0, "payload": None}, id="wrote-nothing"),
        pytest.param(MPP, {"size": 64 * 1024 * 1024 + 1}, id="over-the-cap"),
        pytest.param(MPP, {"sleep": 30}, id="hung"),
    ],
)
def test_a_hostile_file_name_reaches_every_message_only_as_printable_text(
    data: bytes, spec: dict[str, Any], machine: Machine, monkeypatch: pytest.MonkeyPatch
) -> None:
    """V-11's kept half: whatever the name holds, a message carries it as printable text only —
    no control, format or separator character survives. (HTML-escaping it is the PAGE's work:
    ``<`` and ``>`` are printable and reach the message as typed.)"""
    monkeypatch.setattr(mpp_bridge, "CONVERT_TIMEOUT_S", 1.5)
    machine.ready(monkeypatch, **spec)
    with pytest.raises(BridgeError) as refused:
        mpp_bridge.convert(data, HOSTILE)
    message = str(refused.value)
    assert message.isprintable(), ascii(message)
    assert "gnp. plan a b c [31md e f g h i<b onclick=x>.mpp" in message, ascii(message)
    for word in ("Users", "someone", "plans", "\\"):
        assert word not in message
    assert machine.left() == []


@fake_jvm
@pytest.mark.parametrize("over", [1, 1024 * 1024 - 1, 1024 * 1024, 64 * 1024 * 1024])
def test_an_output_over_the_cap_is_said_in_bytes_that_read_as_more_than_the_cap(
    over: int, machine: Machine, monkeypatch: pytest.MonkeyPatch
) -> None:
    """V-11: the reader once said "The file is 64.0 MB" of a file one byte over 64 MB. The bridge's
    own refusal states the exact byte count, never a rounded size that reads as within the cap."""
    size = mpp_bridge.MAX_SCHEDULE_BYTES + over
    machine.ready(monkeypatch, size=size)  # a sparse file
    with pytest.raises(BridgeError) as refused:
        mpp_bridge.convert(MPP, NAME)
    said = re.match(
        rf"{re.escape(NAME)} converts to ([0-9,]+) bytes of XML, more than the 64 MB LODESTAR "
        r"reads as one schedule\. ",
        str(refused.value),
    )
    assert said is not None, str(refused.value)
    assert int(said.group(1).replace(",", "")) == size > mpp_bridge.MAX_SCHEDULE_BYTES
    assert machine.left() == []


# ── the size of what comes back ──────────────────────────────────────────────────────────────


def test_the_output_cap_is_the_schedule_readers() -> None:
    """One number, the reader's: a conversion is never accepted that the reader would refuse."""
    assert mpp_bridge.MAX_SCHEDULE_BYTES == schedule_read.MAX_SCHEDULE_BYTES == 64 * 1024 * 1024


@fake_jvm
def test_an_output_over_the_cap_is_refused_by_size_and_one_at_the_cap_is_read(
    machine: Machine, monkeypatch: pytest.MonkeyPatch
) -> None:
    java, _home = machine.ready(monkeypatch, size=64 * 1024 * 1024 + 1)  # a sparse file
    with pytest.raises(BridgeError) as refused:
        mpp_bridge.convert(MPP, NAME)
    assert str(refused.value).startswith(
        f"{NAME} converts to 67,108,865 bytes of XML, more than the 64 MB LODESTAR reads as one "
        "schedule. "
    )
    assert machine.left() == []
    monkeypatch.setattr(mpp_bridge, "MAX_SCHEDULE_BYTES", 4096)
    machine.java(java, size=4096)
    assert mpp_bridge.convert(MPP, NAME) == bytes(4096)
    machine.java(java, size=4097)
    with pytest.raises(BridgeError, match="converts to 4,097 bytes of XML"):
        mpp_bridge.convert(MPP, NAME)
    # B7: AT the cap is within it while the converter still runs too — the watch (G31) stops one
    # only PAST the cap: this one is looked at, AT the cap, for a second before it ends, and read
    machine.java(java, size=4096, linger=1.0)
    assert mpp_bridge.convert(MPP, NAME) == bytes(4096)
    assert machine.left() == []


@fake_jvm
def test_a_converter_past_the_cap_that_ends_before_the_next_look_is_judged_by_what_it_leaves(
    machine: Machine, monkeypatch: pytest.MonkeyPatch
) -> None:
    """B7's watch stops a converter that is past the cap at one look AND still running at the
    next. One that has written its output and ends before that next look is let finish and judged
    by the size it LEAVES — the exact count (V-11), not a lower bound — so a converter caught
    between its last write and its exit is never cut off and misreported. Made deterministic:
    looks a second apart, the output written half a second in, the converter gone 0.7 s later."""
    monkeypatch.setattr(mpp_bridge, "_WATCH_S", 1.0)
    monkeypatch.setattr(mpp_bridge, "MAX_SCHEDULE_BYTES", 4096)
    machine.ready(monkeypatch, sleep=0.5, size=4097, linger=0.7)
    with pytest.raises(BridgeError) as refused:
        mpp_bridge.convert(MPP, NAME)
    assert str(refused.value).startswith(
        f"{NAME} converts to 4,097 bytes of XML, more than the 0 MB LODESTAR reads as one "
        "schedule. "
    ), str(refused.value)
    assert machine.left() == []


#: How the watch's refusal begins: the size it SAW, a lower bound of what the file converts to.
_WATCHED = re.compile(
    rf"{re.escape(NAME)} converts to at least ([0-9,]+) bytes of XML, more than the 0 MB "
    r"LODESTAR reads as one schedule, so the converter was stopped\. Save the part of the "
    r"schedule the slide needs as a file of its own in MS Project and load that\."
)


@fake_jvm
@pytest.mark.parametrize(
    "spec",
    [
        pytest.param({"size": 4097, "linger": 30}, id="past-the-cap-then-still-running"),
        pytest.param({"payload": None, "grow": [1000, 0.05]}, id="still-writing"),
    ],
)
def test_a_converter_still_writing_past_the_cap_is_stopped_and_refused_by_size(
    spec: dict[str, Any], machine: Machine, monkeypatch: pytest.MonkeyPatch
) -> None:
    """G31 (B7): the output's size was read only AFTER the converter exited — one that wrote past
    ``MAX_SCHEDULE_BYTES`` and went on ran, and wrote, until its own end or the 180 s cap (map
    M2, S5). Now the output is watched while the converter runs — ``communicate()`` with a short
    timeout, on the calling thread, the output's size read between (G47 as amended, attack
    SK2-13: no thread is added, so no thread's traceback can quote the file) — and a converter
    past the cap and still running at the next look is stopped at once and refused by size: the
    size it was seen to reach, a lower bound, said as one. Its folder goes."""
    monkeypatch.setattr(mpp_bridge, "CONVERT_TIMEOUT_S", 8)
    monkeypatch.setattr(mpp_bridge, "MAX_SCHEDULE_BYTES", 4096)
    java, _home = machine.ready(monkeypatch, **spec)
    threads: list[str] = []
    real_start = threading.Thread.start

    def start(self: threading.Thread) -> None:
        threads.append(self.name)
        real_start(self)

    monkeypatch.setattr(threading.Thread, "start", start)
    began = time.monotonic()
    with pytest.raises(BridgeError) as refused:
        mpp_bridge.convert(MPP, NAME)
    took = time.monotonic() - began
    monkeypatch.setattr(threading.Thread, "start", real_start)
    said = _WATCHED.fullmatch(str(refused.value))
    assert said is not None, str(refused.value)
    seen_size = int(said.group(1).replace(",", ""))
    assert seen_size > 4096 and (seen_size == 4097 or "grow" in spec)
    assert took < 4, took  # stopped at once: not at its own end, nor at the 8 s cap
    assert threads == []  # watched on the calling thread
    (seen,) = conversions(java)
    assert _gone(seen["pid"]), "the converter outlived the watch"
    assert machine.left() == []


@fake_jvm
@pytest.mark.parametrize("removal", ["works", "fails"])
def test_a_converter_stopped_by_the_watch_leaves_its_folder_gone_or_named(
    removal: str, machine: Machine, monkeypatch: pytest.MonkeyPatch
) -> None:
    """After a watch-stop the conversion's folder — the input and the partial XML — is removed;
    or, when it cannot be, the refusal names it in ``_discard``'s sentence and the bridge
    remembers it, so ``stop()`` names it too (Quit's page, ``main()``'s last lines): never
    dropped unremembered."""
    monkeypatch.setattr(mpp_bridge, "CONVERT_TIMEOUT_S", 8)
    monkeypatch.setattr(mpp_bridge, "MAX_SCHEDULE_BYTES", 4096)
    java, _home = machine.ready(monkeypatch, payload=None, grow=[1000, 0.05])
    real_rmtree = shutil.rmtree
    if removal == "fails":
        _removals(monkeypatch, _locked)
    with pytest.raises(BridgeError) as refused:
        mpp_bridge.convert(MPP, NAME)
    said = str(refused.value)
    assert said.startswith(f"{NAME} converts to at least "), said
    (seen,) = conversions(java)
    private = Path(seen["argv"][-2]).parent
    if removal == "works":
        assert _WATCHED.fullmatch(said), said
        assert not private.exists() and machine.left() == [] and mpp_bridge.stop() == []
        return
    assert said.endswith(" " + _LEFT_BEHIND.format(folder=private, why="Permission denied"))
    assert private.is_dir() and (private / "input.mpp").is_file()
    assert mpp_bridge.stop() == [str(private)]
    real_rmtree(private)
    assert mpp_bridge.stop() == []


# ── the module itself: where it may run, what it may import ──────────────────────────────────


def test_the_module_is_python_3_10_and_imports_only_these_standard_modules() -> None:
    """LODESTAR's promise is Python 3.10 and nothing else. The syntax is checked against 3.10's
    grammar and the imports are an exact list — every standard one of them exists in 3.10, and
    the one module of LODESTAR's own is run under a real 3.10 by the archive test below."""
    tree = ast.parse(inspect.getsource(mpp_bridge), feature_version=(3, 10))
    imported: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            imported |= {alias.name for alias in node.names}
        elif isinstance(node, ast.ImportFrom):
            assert node.level == 0 and node.module
            imported.add(node.module)
    assert imported == {
        "__future__",
        "collections.abc",
        "contextlib",
        "dataclasses",
        "errno",  # the stage-A re-check (AV-02): "no ACL" told from "cannot read the ACL"
        # PIN MOVED BY NAME (lane CONV, R-139 D1 / P14): the converter's files are hashed
        "hashlib",
        "grp",  # POSIX only, imported where it is used: is a group the owner's own?
        "os",
        "pathlib",
        "pwd",  # POSIX only, likewise
        "re",
        "schedule_forensics.reports.schedule_read",  # LODESTAR's own reader, for its size cap
        "shutil",
        "signal",  # the stage-A re-check (AV-08): the converter's whole process group is killed
        "stat",  # the owner and mode bits of what would be run
        "struct",  # the stage-A re-check (AV-02): a POSIX ACL's entries, as the kernel keeps them
        "subprocess",
        # PIN MOVED BY NAME (lane CONV, R-139 D4 (b)): the console line naming the converter
        "sys",
        "tempfile",
        "threading",  # the table of live conversions stop() ends
        "time",
    }


def _own_imports(source: bytes) -> set[str]:
    """The ``schedule_forensics`` modules a source imports, as paths under ``src``."""
    found: set[str] = set()
    for node in ast.walk(ast.parse(source)):
        if isinstance(node, ast.Import):
            dotted = [alias.name for alias in node.names]
        elif isinstance(node, ast.ImportFrom) and node.level == 0 and node.module:
            dotted = [node.module, *(f"{node.module}.{alias.name}" for alias in node.names)]
        else:
            continue
        for name in dotted:
            path = name.replace(".", "/")
            if name.split(".")[0] != "schedule_forensics":
                continue
            if (SRC / f"{path}.py").is_file():
                found.add(f"{path}.py")
            elif (SRC / path / "__init__.py").is_file():
                found.add(f"{path}/__init__.py")
    return found


def _archive_members() -> dict[str, bytes]:
    """The bridge and everything of LODESTAR's own it needs, as archive members: the module
    under test from its live source, what it imports (and every package's ``__init__``) from
    ``src`` — found by following the imports, so the archive is whole whatever they become."""
    bridge = "schedule_forensics/lodestar/mpp_bridge.py"
    members = {bridge: inspect.getsource(mpp_bridge).encode("utf-8")}
    todo = [bridge]
    while todo:
        name = todo.pop()
        packages = {f"{p.as_posix()}/__init__.py" for p in Path(name).parents if p.name}
        for other in sorted((_own_imports(members[name]) | packages) - set(members)):
            members[other] = (SRC / other).read_bytes()
            todo.append(other)
    return members


def _interpreters() -> list[str]:
    """This interpreter, and a real Python 3.10 when the machine has one (CI does not)."""
    found = [sys.executable]
    oldest = shutil.which("python3.10")
    if oldest and os.path.realpath(oldest) != os.path.realpath(sys.executable):
        found.append(oldest)
    return found


@fake_jvm
@pytest.mark.parametrize("python", _interpreters(), ids=lambda path: Path(path).name)
def test_inside_an_archive_the_folders_beside_it_are_found_and_a_file_converts(
    python: str, machine: Machine
) -> None:
    """The real thing, not a patched path: the module packed into a zip, started the way the
    launchers start LODESTAR (``cd`` to the folder, then the archive's bare name), isolated
    from site-packages — ``__file__`` is then INSIDE the archive. And the stage-A attack's
    reproducer in its real form, on every interpreter: a ``tools/mpxj`` and ``tools/jre`` in the
    folders above an archive that is not in a checkout are never looked at, nothing there runs."""
    folder = machine.root / "Desk Top" / "lodestar"
    folder.mkdir(parents=True)
    with zipfile.ZipFile(folder / "LODESTAR.pyz", "w", zipfile.ZIP_STORED) as archive:
        for member, source in sorted(_archive_members().items()):
            archive.writestr(member, source)
        archive.writestr(
            "__main__.py",
            textwrap.dedent(
                """
                import json, os, sys
                from schedule_forensics.lodestar import mpp_bridge
                mpp_bridge._PIN = json.loads(os.environ["FAKE_PIN"])  # lane CONV: the fake's
                os.chdir("/")  # nothing below may depend on where the program was started
                cap = mpp_bridge.capability()
                out = {"java": cap.java, "mpxj": str(cap.mpxj), "reason": cap.reason}
                out["file"] = mpp_bridge.__file__
                out["foreign"] = sorted(
                    {name.split(".")[0] for name in sys.modules}
                    - set(sys.stdlib_module_names) - {"schedule_forensics", "__main__"}
                )
                if cap.available:
                    data = bytes.fromhex(sys.argv[1])
                    out["converted"] = mpp_bridge.convert(data, "plan.mpp").hex()
                print(json.dumps(out))
                """
            ),
        )

    def run(conversions: int) -> dict[str, Any]:
        env = {
            "PATH": str(machine.root / "empty path"),
            "TMPDIR": str(machine.systmp),
            "HOME": str(machine.root / "home"),
            "FAKE_PIN": json.dumps(FAKE_PIN),  # lane CONV: the archive pins Machine.mpxj's fake
        }
        done = _REAL_RUN(
            [python, "-I", "-S", "LODESTAR.pyz", MPP.hex()],
            cwd=folder,
            env=env,
            stdin=subprocess.DEVNULL,
            capture_output=True,
            timeout=120,
            check=False,
        )
        assert (done.returncode, done.stderr) == (0, b""), done.stderr.decode()
        # lane CONV (R-139 D4 (b)): a conversion prints ONE console line naming its converter
        # before the child's own report, which is the last line.
        # PIN TIGHTENED BY NAME (R-143 N2, CONV-V1): EXACTLY one such line per conversion the
        # child runs, naming the folder it reports and the fake class's hash — never "any number
        # of lines that start so". Was: ``assert all(line.startswith("Read with the .mpp
        # converter at ") for line in said)``.
        *said, report = done.stdout.decode().splitlines()
        result: dict[str, Any] = json.loads(report)
        own = hashlib.sha256(FAKE_CLASS).hexdigest()[:16]
        line = (
            f"Read with the .mpp converter at {result['mpxj']} (MpxjToMspdi.class sha256 "
            f"{own}…), the converter this LODESTAR was built with."
        )
        assert said == [line] * conversions, said
        return result

    nothing = run(0)
    assert nothing["file"] == str(
        folder / "LODESTAR.pyz" / "schedule_forensics" / "lodestar" / "mpp_bridge.py"
    )
    assert nothing["foreign"] == [] and nothing["mpxj"] == "None"
    assert nothing["reason"].startswith("The .mpp converter was not found: there is no mpxj folder")

    above = machine.mpxj(machine.root / "Desk Top" / "tools" / "mpxj")
    neighbour = machine.java(machine.root / "Desk Top" / "tools" / "jre" / "bin" / "java")
    machine.mpxj(machine.root / "tools" / "mpxj")  # and two folders up
    machine.java(machine.root / "tools" / "jre" / "bin" / "java")
    stranger = run(0)  # NOT a checkout of this repository: whoever put them there, nothing runs
    assert (stranger["mpxj"], stranger["java"]) == ("None", None)
    assert stranger["reason"].startswith("The .mpp converter was not found: there is no mpxj")
    assert calls(neighbour) == [] and calls(machine.root / "tools" / "jre" / "bin" / "java") == []

    builder = machine.root / "Desk Top" / "tools" / "lodestar" / "build_lodestar.py"
    builder.parent.mkdir(parents=True)
    builder.write_text("# the archive's builder\n", encoding="utf-8")
    found = run(1)  # a checkout: <repo>/lodestar/LODESTAR.pyz, so <repo>/tools/mpxj and tools/jre
    assert (found["mpxj"], found["java"]) == (str(above), str(neighbour))
    assert bytes.fromhex(found["converted"]) == XML

    own = machine.java(folder / "jre" / "jdk-21.0.4+7-jre" / "bin" / "java")
    found = run(1)  # a portable jre beside the ARCHIVE comes before the converter's neighbour
    assert (found["mpxj"], found["java"]) == (str(above), str(own))
    assert bytes.fromhex(found["converted"]) == XML

    beside = machine.mpxj(folder / "mpxj")
    found = run(1)  # a folder copied out: the mpxj beside the archive wins over the one above
    assert (found["mpxj"], found["java"]) == (str(beside), str(own))
    assert bytes.fromhex(found["converted"]) == XML
    assert machine.left() == []


#: A Python that deletes its own working folder and THEN becomes the program named — so that
#: the program's interpreter begins life in a folder that is already gone.
_START_IN_A_FOLDER_ALREADY_GONE = (
    "import os, sys; os.rmdir(os.getcwd()); "
    'os.execv(sys.executable, [sys.executable, "-I", "-S", *sys.argv[1:]])'
)


@posix_only
@pytest.mark.parametrize("python", _interpreters(), ids=lambda path: Path(path).name)
def test_started_by_a_relative_name_from_a_folder_already_gone_lodestar_says_so(
    python: str, machine: Machine
) -> None:
    """R10 where it began for LODESTAR itself (measured: the archive did not START — the
    module's import raised ``FileNotFoundError`` — where the release before it, 2.4.0, which
    carries no bridge, does). The real thing, on every interpreter: the module packed into a zip
    and started from a folder that is already gone. By its FULL name ``__file__`` is absolute
    and everything is read as before — the ``mpxj`` beside the archive is found, a pin is read.
    By a RELATIVE name Python keeps the name as given, the module cannot tell which folder it
    is in, and it says exactly that: it imports, looks beside itself for nothing, converts
    nothing, and still sweeps."""
    folder = machine.root / "Desk Top" / "lodestar"
    folder.mkdir(parents=True)
    beside = machine.mpxj(folder / "mpxj")
    with zipfile.ZipFile(folder / "LODESTAR.pyz", "w", zipfile.ZIP_STORED) as archive:
        for member, source in sorted(_archive_members().items()):
            archive.writestr(member, source)
        archive.writestr(
            "__main__.py",
            textwrap.dedent(
                """
                import json, os, sys
                from schedule_forensics.lodestar import mpp_bridge
                mpp_bridge._PIN = json.loads(os.environ["FAKE_PIN"])  # lane CONV: the fake's
                out = {"file": mpp_bridge.__file__}
                try:
                    out["working_folder"] = os.getcwd()
                except OSError as gone:
                    out["working_folder"] = type(gone).__name__
                cap = mpp_bridge.capability()
                out.update(java=cap.java, mpxj=str(cap.mpxj), reason=cap.reason)
                try:
                    mpp_bridge.convert(bytes.fromhex(sys.argv[1]), "plan.mpp")
                except mpp_bridge.BridgeError as refused:
                    out["convert"] = str(refused)
                out["swept"] = mpp_bridge.sweep()
                print(json.dumps(out))
                """
            ),
        )
    no_java = machine.root / "no java here"

    def run(name: str) -> dict[str, Any]:
        start = machine.root / "started here"
        start.mkdir()
        env = {
            "PATH": str(machine.root / "empty path"),
            "TMPDIR": str(machine.systmp),
            "HOME": str(machine.root / "home"),
            "FAKE_PIN": json.dumps(FAKE_PIN),  # lane CONV: the archive pins Machine.mpxj's fake
            "LODESTAR_JAVA": str(no_java),  # a pin: no Java of the real machine is looked for
        }
        done = _REAL_RUN(
            [python, "-I", "-S", "-c", _START_IN_A_FOLDER_ALREADY_GONE, name, MPP.hex()],
            cwd=start,
            env=env,
            stdin=subprocess.DEVNULL,
            capture_output=True,
            timeout=120,
            check=False,
        )
        assert not start.exists()
        assert (done.returncode, done.stderr) == (0, b""), done.stderr.decode()
        result: dict[str, Any] = json.loads(done.stdout)
        assert result["working_folder"] == "FileNotFoundError"  # the premise, seen in the child
        return result

    inside = Path("schedule_forensics") / "lodestar" / "mpp_bridge.py"
    full = run(str(folder / "LODESTAR.pyz"))
    assert full["file"] == str(folder / "LODESTAR.pyz" / inside)
    assert (full["mpxj"], full["java"]) == (str(beside), None)
    assert full["reason"].startswith(f"LODESTAR_JAVA points to {no_java}, which is not a Java")
    assert full["convert"] == full["reason"] and full["swept"] == []

    relative = os.path.join(os.pardir, "Desk Top", "lodestar", "LODESTAR.pyz")
    lost = run(relative)
    assert lost["file"] == os.path.join(relative, inside)  # Python kept the name as given
    assert (lost["mpxj"], lost["java"]) == ("None", None)
    assert lost["reason"] == (
        "The .mpp converter was not looked for: LODESTAR was started by a relative path from a "
        f"folder that cannot be read ({os.strerror(errno.ENOENT)}), so it cannot tell which "
        f"folder it is in — start LODESTAR again from a folder that exists. {_XML_WAY}"
    )
    assert lost["convert"] == lost["reason"] and lost["swept"] == []
    assert machine.left() == []


# ── the product's bridge as the oracle: the two may not drift apart ──────────────────────────


def test_the_install_folders_scanned_are_exactly_the_products() -> None:
    assert mpp_bridge._WINDOWS_JAVA_ROOTS == mpp_mpxj._WINDOWS_JAVA_ROOTS
    assert mpp_bridge._POSIX_JAVA_GLOBS == mpp_mpxj._POSIX_JAVA_GLOBS
    # two more lists live INSIDE the product's _find_java; they are read out of its source
    tree = ast.parse(textwrap.dedent(inspect.getsource(mpp_mpxj._find_java)))
    vendors = [
        node.right.value
        for node in ast.walk(tree)
        if isinstance(node, ast.BinOp)
        and isinstance(node.right, ast.Constant)
        and isinstance(node.left, ast.BinOp)
        and isinstance(node.left.right, ast.Constant)
        and node.left.right.value == "Programs"
    ]
    assert tuple(vendors) == mpp_bridge._USER_JAVA_VENDORS and len(vendors) == 3
    tuples = [
        tuple(element.value for element in node.elts if isinstance(element, ast.Constant))
        for node in ast.walk(tree)
        if isinstance(node, ast.Tuple)
    ]
    assert mpp_bridge._PORTABLE_JAVA_GLOBS in tuples
    assert ("java.exe", "java") in tuples  # the names tried under JAVA_HOME/bin, in that order
    for folder in ("jdk-21.0.4+7", "jdk-9.0.4", "zulu17.44.53-ca-jdk17.0.9-win_x64", "jre", ""):
        java = Path("root") / folder / "bin" / "java.exe"
        assert mpp_bridge._java_version_key(java) == mpp_mpxj._java_version_key(java), folder


def _lay_out(kind: str, root: Path, box: Machine, monkeypatch: pytest.MonkeyPatch) -> None:
    if kind == "SF_JAVA":
        monkeypatch.setenv("SF_JAVA", str(box.java(root / "pinned" / "java")))
    elif kind == "JAVA_HOME":
        box.java(root / "home" / "bin" / "java")
        box.java(root / "home" / "bin" / "java.exe")  # both names: the product tries .exe first
        monkeypatch.setenv("JAVA_HOME", str(root / "home"))
    elif kind == "PATH":
        box.java(root / "path" / "java")
        monkeypatch.setenv("PATH", str(root / "path"))
    elif kind == "portable":
        box.java(root / "tools" / "jre" / "bin" / "java")
        box.java(root / "tools" / "jre" / "jdk-21.0.11+10-jre" / "bin" / "java.exe")
    elif kind == "user-scope":
        monkeypatch.setenv("LOCALAPPDATA", str(root / "local"))
        for vendor, version in (
            ("Eclipse Adoptium", "17.0.9"),
            ("Microsoft", "21.0.4"),
            ("Java", "9"),
        ):
            box.java(root / "local" / "Programs" / vendor / f"jdk-{version}" / "bin" / "java.exe")
    elif kind == "machine-wide":
        for version in ("jdk-9.0.4", "jdk-21.0.4+7", "jdk-17.0.2"):
            box.java(root / "Program Files" / "Java" / version / "bin" / "java.exe")
    else:
        for version in ("java-17-openjdk-amd64", "java-21-openjdk-amd64"):
            box.java(root / "posix" / "usr" / "lib" / "jvm" / version / "bin" / "java")


@fake_jvm
@pytest.mark.parametrize(
    "kind", ["SF_JAVA", "JAVA_HOME", "PATH", "portable", "user-scope", "machine-wide", "posix"]
)
def test_in_the_same_layout_both_bridges_find_the_same_java(
    kind: str, machine: Machine, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The product's discovery is the oracle: every java here answers 21, so the first one the
    product finds is also the first one fit to use. LODESTAR sits in a checkout, where both
    bridges' portable Java is the checkout's ``tools/jre``."""
    root = machine.as_checkout(monkeypatch)
    machine.mpxj(root / "tools" / "mpxj")
    monkeypatch.setattr(mpp_mpxj, "_WINDOWS_JAVA_ROOTS", mpp_bridge._WINDOWS_JAVA_ROOTS)
    monkeypatch.setattr(mpp_mpxj, "_portable_jre_dir", lambda: root / "tools" / "jre")
    under_root = (root / "posix").relative_to(root.anchor).as_posix()
    monkeypatch.setattr(
        mpp_mpxj,
        "_POSIX_JAVA_GLOBS",
        tuple(f"{under_root}/{g}" for g in mpp_bridge._POSIX_JAVA_GLOBS),
    )
    assert mpp_mpxj._find_java() is None and not mpp_bridge.capability().available
    _lay_out(kind, root, machine, monkeypatch)
    found = mpp_mpxj._find_java()
    assert found is not None and Path(found).is_file()
    assert mpp_bridge.capability().java == found


# ── one real conversion ──────────────────────────────────────────────────────────────────────

_NS = "{http://schemas.microsoft.com/project}"


def _facts(mspdi: bytes) -> tuple[dict[int, tuple[str | None, ...]], set[tuple[int, int]]]:
    """Each task's name, start and finish by Unique ID, and every (predecessor, successor)."""
    root = ET.fromstring(mspdi)
    assert root.tag == f"{_NS}Project"
    tasks: dict[int, tuple[str | None, ...]] = {}
    links: set[tuple[int, int]] = set()
    for task in root.iterfind(f"{_NS}Tasks/{_NS}Task"):
        uid = int(task.findtext(f"{_NS}UID", ""))
        assert uid not in tasks
        tasks[uid] = tuple(task.findtext(f"{_NS}{tag}") for tag in ("Name", "Start", "Finish"))
        for link in task.iterfind(f"{_NS}PredecessorLink"):
            links.add((int(link.findtext(f"{_NS}PredecessorUID", "")), uid))
    return tasks, links


@needs_java
@needs_mpp
def test_a_real_mpp_converts_to_the_schedule_the_committed_golden_holds(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, spy: Spy
) -> None:
    """``Project5.mpp`` through the vendored converter and a real JVM, against the committed
    MSPDI of the same save (``PROVENANCE.json``: blob 2903781a): the same 145 tasks by Unique
    ID with the same names, starts and finishes, and the same 177 links."""
    for var in (*PINS[:2], *PINS[3:]):  # every pin but JAVA_HOME, which is how CI names its JDK
        monkeypatch.delenv(var, raising=False)
    systmp = tmp_path / "systmp"
    systmp.mkdir()
    monkeypatch.setattr(tempfile, "tempdir", str(systmp))
    converted = mpp_bridge.convert(PROJECT5.read_bytes(), "Project5.mpp")
    tasks, links = _facts(converted)
    assert (len(tasks), len(links)) == (145, 177)
    assert tasks[67] == ("Pour roof slab", "2027-03-30T08:00:00", "2027-04-02T17:00:00")
    assert (tasks, links) == _facts(GOLDEN5.read_bytes())
    ((argv, _kwargs),) = spy.converted()
    assert argv[argv.index("-cp") + 1] == (
        f"{VENDORED / 'classes'}{os.pathsep}{VENDORED / 'lib'}{os.sep}*"
    )
    private = Path(argv[-2]).parent
    assert f"-Djava.io.tmpdir={private}" in argv and private.parent == systmp
    assert list(systmp.iterdir()) == []  # the real JVM's working copy went with the folder


@needs_java
@needs_mpp
def test_a_real_refusal_leaves_no_copy_of_the_file_in_the_jvms_own_temp_folder(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Why the JVM's temporary folder is pointed INTO the private one. Measured on the vendored
    MPXJ 16.2.0: it copies its input to ``java.io.tmpdir`` (``mpxj<digits>.dat``) and, when it
    does not recognise the file, exits leaving that copy behind — by default in the system temp
    folder, which no cleanup of ours reaches. Here the JVM's DEFAULT is a folder we can watch
    (``JAVA_TOOL_OPTIONS`` sets it, the command line overrides it), and a cut-off ``Project5.mpp``
    is refused for real: nothing may be left in either folder."""
    for var in (*PINS[:2], *PINS[3:]):
        monkeypatch.delenv(var, raising=False)
    systmp, jvmtmp = tmp_path / "systmp", tmp_path / "jvmtmp"
    systmp.mkdir()
    jvmtmp.mkdir()
    monkeypatch.setattr(tempfile, "tempdir", str(systmp))
    inherited = os.environ.get("JAVA_TOOL_OPTIONS", "")
    monkeypatch.setenv("JAVA_TOOL_OPTIONS", f"{inherited} -Djava.io.tmpdir={jvmtmp}".strip())
    with pytest.raises(BridgeError) as refused:
        mpp_bridge.convert(PROJECT5.read_bytes()[:100_000], "Project5.mpp")
    assert str(refused.value).startswith(
        "The .mpp converter did not recognise Project5.mpp as an MS Project schedule"
    )
    assert list(jvmtmp.iterdir()) == [] and list(systmp.iterdir()) == []


def _asked_in_folders_of_their_own(spy: Spy, box: Machine) -> list[str]:
    """For a REAL java, which keeps no record of its own: each ``java -version`` was started in a
    private folder of the temporary folder, named as a conversion's is, and that folder is gone."""
    folders = [kwargs.get("cwd") for argv, kwargs in spy.calls if argv[1:] == ["-version"]]
    for folder in folders:
        assert folder is not None and Path(folder).parent == box.systmp
        assert mpp_bridge._TMP_NAME.fullmatch(Path(folder).name) and not os.path.lexists(folder)
    assert folders and len(set(folders)) == len(folders)
    return folders


@needs_java
@needs_mpp
@posix_only
def test_a_real_java_named_by_a_full_path_converts_when_the_working_folder_is_gone(
    machine: Machine, monkeypatch: pytest.MonkeyPatch, spy: Spy
) -> None:
    """F1 on a REAL JVM. The version question was started with no ``cwd=``, in LODESTAR's own
    working folder — and a JVM does not start from a folder that is gone ("Could not determine
    current working directory", exit 1: measured, OpenJDK 21) — so a CORRECT full-path pin was
    refused as a Java "whose version could not be read … Correct or remove that setting". Now
    the question is asked in a private folder of its own: the Java answers, and ``Project5.mpp``
    converts to the committed golden with the working folder gone."""
    assert _REAL_JAVA is not None
    java = os.path.realpath(_REAL_JAVA)
    monkeypatch.setenv("LODESTAR_JAVA", java)
    monkeypatch.setenv("LODESTAR_MPXJ", str(VENDORED))
    monkeypatch.setattr(mpp_bridge, "_PIN", _SHIPPED_PIN)  # lane CONV: the REAL converter here
    with _working_folder_gone(machine):
        assert mpp_bridge.capability() == Capability(True, java, VENDORED, "")
        converted = mpp_bridge.convert(PROJECT5.read_bytes(), "Project5.mpp")
    assert _facts(converted) == _facts(GOLDEN5.read_bytes())
    assert spy.asked() == [java, java] and len(_asked_in_folders_of_their_own(spy, machine)) == 2
    assert machine.left() == []


@needs_java
def test_a_real_java_is_asked_its_version_in_a_folder_of_its_own_never_the_working_folder(
    machine: Machine, monkeypatch: pytest.MonkeyPatch, spy: Spy
) -> None:
    """F1's other half, on a REAL JVM: a JVM LOOKS in its working folder when it starts — with a
    ``.hotspotrc`` there it says so ("… .hotspotrc file is present but has been ignored":
    measured, OpenJDK 21) — and the folder LODESTAR runs in is the operator's, whatever it
    holds. The version question is asked in a private folder of its own, so the JVM it starts
    never reads the operator's. The control first: the same JVM in that working folder does."""
    assert _REAL_JAVA is not None
    java = os.path.realpath(_REAL_JAVA)
    rc = machine.cwd / ".hotspotrc"
    rc.write_text("+UnlockDiagnosticVMOptions\n", encoding="utf-8")
    there = _REAL_RUN(
        [java, "-version"],
        stdin=subprocess.DEVNULL,
        capture_output=True,
        timeout=120,
        check=False,
        cwd=machine.cwd,
    )
    if b".hotspotrc" not in there.stderr + there.stdout:
        pytest.skip("this JVM does not say that it saw a .hotspotrc: no witness here")
    spy.calls.clear()  # the spy saw the control start too (run's own Popen): no question of ours
    home = machine.mpxj(machine.app / "mpxj")
    monkeypatch.setenv("LODESTAR_JAVA", java)
    assert mpp_bridge.capability() == Capability(True, java, home, "")
    (answer,) = spy.answers
    assert answer.returncode == 0 and b".hotspotrc" not in answer.stderr + answer.stdout
    assert len(_asked_in_folders_of_their_own(spy, machine)) == 1
    rc.unlink()
    assert machine.left() == []
