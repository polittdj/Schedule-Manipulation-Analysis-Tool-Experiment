"""ADR-0556: the Java lookup never looks in a search root that is not an absolute path on the
platform it runs on.

The seven Windows install folders the lookup scans are written with backslashes. On POSIX a
backslash is no separator, so each of them is ONE relative file name there, and ``is_dir()`` and
``glob()`` read it from the folder the tool was started in — a downloads folder, an extracted
archive. The class beside the case: ``JAVA_HOME``, a folder of ``PATH`` and ``LOCALAPPDATA``, when
relative (or written in their Windows form on POSIX), were read from that folder too.

Measured on ``main`` @ bb33bd23 before any fix, each root planted one by one in a fresh process:
the planted program was found, judged (the operator's own file in the operator's own folder — the
judgment has nothing to refuse) and RUN at the conversion with the schedule's path in hand; never
at the probe, which asks no version. A planted ``jdk-999`` outranked the machine's real JDKs,
because the newest NAME wins. ``strace`` counted 15 of the lookup's 37 file calls on relative names.

Every test here names how it was seen red. The oracles are independent of the code under test: a
stand-in program that writes a file when it RUNS; what the standard library asks the kernel about
(``os.stat`` and its kin, watched — with a control proving the watch sees a lookup that must
happen); and ``pathlib``'s own Windows and POSIX flavours for what "absolute" means on each.
"""

from __future__ import annotations

import os
from collections.abc import Callable
from pathlib import Path, PurePosixPath, PureWindowsPath
from typing import Any

import pytest

from schedule_forensics.importers import ImporterError, mpp_mpxj, parse_mpp

posix_only = pytest.mark.skipif(os.name != "posix", reason="a POSIX stand-in program")

#: Stands for the one absolute folder of ``PATH`` in the cases below (it holds nothing).
_NOTHING = "{an absolute folder that holds nothing}"


def _program(path: Path, ran: Path | None = None) -> Path:
    """A stand-in ``java`` in 0755 folders. Given ``ran``, it appends its arguments there when it
    RUNS, and fails (exit 3) so that nothing downstream mistakes it for a conversion."""
    path.parent.mkdir(parents=True, exist_ok=True)
    body = f"printf '%s\\n' \"$*\" >> '{ran}'\nexit 3\n" if ran else "exit 0\n"
    path.write_text(f"#!/bin/sh\n{body}", encoding="utf-8")
    path.chmod(0o755)
    return path


def _folders_0755(top: Path) -> None:
    """Every folder under ``top`` 0755 and no file group- or world-writable, so no judgment here
    depends on the suite's umask (a review found the converter's files were left to it)."""
    for path in top.rglob("*"):
        if path.is_symlink():
            continue
        path.chmod(0o755 if path.is_dir() else path.stat().st_mode & 0o7755)


@pytest.fixture
def machine(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """A machine with NO Java anywhere, and the tool started in ``<T>/started-in`` (returned).

    A checkout with its converter (so the probe gets as far as the Java), no pin, no
    ``JAVA_HOME``, no ``LOCALAPPDATA``, a ``PATH`` of one absolute folder that holds nothing, no
    portable ``jre``, and none of this host's own ``/usr/lib/jvm``. The seven install folders are
    the module's own, untouched: they are what is under test."""
    for name in ("SF_JAVA", "JAVA_HOME", "LOCALAPPDATA", "SF_MPXJ_HOME", "_JAVA_OPTIONS"):
        monkeypatch.delenv(name, raising=False)
    converter = tmp_path / "repo" / "tools" / "mpxj"
    (converter / "classes").mkdir(parents=True)
    (converter / "classes" / "MpxjToMspdi.class").write_bytes(b"\xca\xfe\xba\xbe")
    (converter / "lib").mkdir()
    (converter / "lib" / "mpxj.jar").write_bytes(b"PK\x05\x06" + b"\x00" * 18)
    (tmp_path / "repo" / "pyproject.toml").write_text("[project]\nname = 'x'\n", encoding="utf-8")
    importers = tmp_path / "repo" / "src" / "schedule_forensics" / "importers"
    importers.mkdir(parents=True)
    monkeypatch.setattr(mpp_mpxj, "__file__", str(importers / "mpp_mpxj.py"))
    (tmp_path / "nothing-on-the-path").mkdir()
    monkeypatch.setenv("PATH", str(tmp_path / "nothing-on-the-path"))
    monkeypatch.setattr(mpp_mpxj, "_POSIX_JAVA_GLOBS", ())
    started_in = tmp_path / "started-in"
    started_in.mkdir()
    _folders_0755(tmp_path)
    monkeypatch.chdir(started_in)
    return started_in


# --- 1. the class, root by root ---------------------------------------------------------------

#: Every root that was read from the working folder: what the environment says, and where a
#: program is planted (relative to the folder the tool was started in).
_PLANTED: dict[str, tuple[dict[str, str], str]] = {
    **{
        f"install folder {number} of {len(mpp_mpxj._WINDOWS_JAVA_ROOTS)}": (
            {},
            f"{root}/jdk-999/bin/java.exe",
        )
        for number, root in enumerate(mpp_mpxj._WINDOWS_JAVA_ROOTS, 1)
    },
    "LOCALAPPDATA, Eclipse Adoptium": (
        {"LOCALAPPDATA": "appdata"},
        "appdata/Programs/Eclipse Adoptium/jdk-999/bin/java.exe",
    ),
    "LOCALAPPDATA, Microsoft": (
        {"LOCALAPPDATA": "appdata"},
        "appdata/Programs/Microsoft/jdk-999/bin/java.exe",
    ),
    "LOCALAPPDATA, Java": (
        {"LOCALAPPDATA": "appdata"},
        "appdata/Programs/Java/jdk-999/bin/java.exe",
    ),
    "LOCALAPPDATA in its Windows form": (
        {"LOCALAPPDATA": r"C:\Users\op\AppData\Local"},
        r"C:\Users\op\AppData\Local/Programs/Microsoft/jdk-999/bin/java.exe",
    ),
    "JAVA_HOME, bin/java": ({"JAVA_HOME": "jdk"}, "jdk/bin/java"),
    "JAVA_HOME, bin/java.exe": ({"JAVA_HOME": "jdk"}, "jdk/bin/java.exe"),
    "JAVA_HOME in its Windows form": (
        {"JAVA_HOME": r"C:\Program Files\Java\jdk-21"},
        r"C:\Program Files\Java\jdk-21/bin/java",
    ),
    "JAVA_HOME, the folder itself": ({"JAVA_HOME": "."}, "bin/java"),
    "PATH, the folder itself": ({"PATH": "."}, "java"),
    "PATH, an empty entry first": ({"PATH": f"{os.pathsep}{_NOTHING}"}, "java"),
    "PATH, an empty entry last": ({"PATH": f"{_NOTHING}{os.pathsep}"}, "java"),
    "PATH, a relative folder": ({"PATH": f"{_NOTHING}{os.pathsep}bin"}, "bin/java"),
    # on POSIX the drive's colon splits it: two relative folders, "C" and "\jdk\bin"
    "PATH in its Windows form": ({"PATH": r"C:\jdk\bin"}, "C/java"),
}


def _set(env: dict[str, str], nothing: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    for name, value in env.items():
        monkeypatch.setenv(name, value.replace(_NOTHING, str(nothing)))


def test_the_class_counts_every_install_folder() -> None:
    """The census is built from the module's own tuple, so a folder added there is planted here
    too; this holds the count the ADR states. Seen red with a folder removed from the tuple."""
    assert len(mpp_mpxj._WINDOWS_JAVA_ROOTS) == 7
    assert sum(name.startswith("install folder") for name in _PLANTED) == 7
    assert len(_PLANTED) == 20


@posix_only
@pytest.mark.parametrize("case", list(_PLANTED))
def test_a_java_under_a_root_that_is_not_absolute_is_never_found(
    case: str, machine: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The class, root by root: a program planted in the folder the tool was started in, under
    each name the lookup read from there — the seven install folders, the three ``LOCALAPPDATA``
    folders (and that setting in its Windows form), ``JAVA_HOME`` four ways, a folder of ``PATH``
    five ways. The plant is real and is reachable from here (the control); the lookup answers
    that there is no Java, and the probe says so in the words it has always used. Seen red on
    ``main`` @ bb33bd23, all 20: the planted program was the lookup's answer, relative, and the
    capability carried it."""
    env, planted = _PLANTED[case]
    _set(env, tmp_path / "nothing-on-the-path", monkeypatch)
    _program(machine / planted)
    assert os.path.isfile(planted) and os.access(planted, os.X_OK)  # read from the working folder
    assert mpp_mpxj._find_java() is None
    cap = mpp_mpxj.probe_mpp_capability()
    assert not cap.available and cap.java is None
    assert cap.reason.startswith(mpp_mpxj._NO_JAVA_REASON)


@posix_only
def test_a_portable_jre_folder_that_is_not_absolute_is_never_looked_in(
    machine: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The portable ``tools/jre`` is found from where the module is, which is absolute today
    (measured on 3.11 and 3.13: ``__file__`` is absolute even through a relative ``sys.path``
    entry). The rule is for every root, whatever its source: were this one ever relative, it
    would not be looked in either. Seen red on ``main``: ``jre/bin/java``, from the working
    folder."""
    monkeypatch.setattr(mpp_mpxj, "_portable_jre_dir", lambda: Path("jre"))
    _program(machine / "jre" / "bin" / "java")
    assert mpp_mpxj._find_java() is None


@posix_only
def test_a_planted_newer_java_never_outranks_the_machines_own(
    machine: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Among scanned folders the newest NAME wins, so a planted ``jdk-999`` beat the machine's
    real ``java-21-openjdk-amd64`` (measured on ``main``, against this host's own
    ``/usr/lib/jvm``). The machine's own is the answer, and what the capability carries. Seen red
    on ``main``: the planted ``jdk-999``."""
    real = _program(tmp_path / "usr" / "lib" / "jvm" / "java-21-openjdk-amd64" / "bin" / "java")
    _folders_0755(tmp_path)
    under_root = (tmp_path / "usr").relative_to(tmp_path.anchor).as_posix()
    monkeypatch.setattr(mpp_mpxj, "_POSIX_JAVA_GLOBS", (f"{under_root}/lib/jvm/*/bin/java",))
    _program(machine / r"C:\Program Files\Java" / "jdk-999" / "bin" / "java.exe")
    assert mpp_mpxj._find_java() == str(real)
    cap = mpp_mpxj.probe_mpp_capability()
    assert cap.available and cap.java == os.path.realpath(real)


# --- 2. end to end: nothing in the working folder is ever RUN ---------------------------------


@posix_only
@pytest.mark.parametrize("batch", [False, True], ids=["one-shot", "batch"])
@pytest.mark.parametrize("root", ["an install folder", "PATH"])
def test_a_program_in_the_folder_the_tool_was_started_in_is_never_run(
    root: str, batch: bool, machine: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """End to end, through ``parse_mpp``: the stand-in records every run of itself. It never
    runs; the operator is told there is no Java. Seen red on ``main`` @ bb33bd23 on all four: it
    RAN — once on the one-shot path, twice in a batch (started as the server, then as the
    per-file fallback) — the per-file run's arguments carrying the schedule's own path."""
    ran = tmp_path / "ran.txt"
    if root == "PATH":
        monkeypatch.setenv("PATH", ".")
        _program(machine / "java", ran)
    else:
        _program(machine / r"C:\Program Files\Java" / "jdk-999" / "bin" / "java.exe", ran)
    monkeypatch.setenv("SF_MPXJ_NO_SERVER", "" if batch else "1")
    schedule = tmp_path / "the operator's schedule.mpp"
    schedule.write_bytes(b"\xd0\xcf\x11\xe0 a schedule's bytes")
    with pytest.raises(ImporterError) as refused:
        if batch:
            with mpp_mpxj.mpxj_batch_session():
                parse_mpp(schedule)
        else:
            parse_mpp(schedule)
    assert not ran.exists(), f"a program from the working folder RAN: {ran.read_text()}"
    assert str(refused.value).startswith(mpp_mpxj._NO_JAVA_REASON)


# --- 3. the kernel is never asked about a relative name ---------------------------------------

#: How the standard library asks the kernel about a path (``pathlib``, ``shutil.which``,
#: ``os.path``), looked up on ``os`` at the moment of the call — except ``pathlib``'s glob on
#: Python 3.13, which took ``os.scandir`` / ``os.lstat`` at import: a root that is ONLY globbed
#: (``tools/jre``, the POSIX scans) is not seen here on 3.13, and is held by its own tests.
_ASKS = ("stat", "lstat", "access", "scandir", "listdir")


def _asked_about(action: Callable[[], Any]) -> list[str]:
    """Every path ``action`` asks the kernel about through ``os``, in order."""
    asked: list[str] = []

    def watching(real: Callable[..., Any]) -> Callable[..., Any]:
        def ask(path: Any, *args: Any, **kwargs: Any) -> Any:
            asked.append(os.fspath(path))
            return real(path, *args, **kwargs)

        return ask

    with pytest.MonkeyPatch.context() as patch:
        for name in _ASKS:
            patch.setattr(os, name, watching(getattr(os, name)))
        action()
    return asked


@posix_only
def test_the_lookup_asks_the_kernel_about_no_relative_name(
    machine: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Not found is not the whole rule: a root that is not absolute is not LOOKED IN. Every
    setting is relative at once, in an EMPTY working folder, and nothing the lookup asks the
    kernel about may be a relative name. The control: ``PATH``'s one absolute folder was asked
    for its ``java``, so the watch sees the lookup. Seen red on ``main`` @ bb33bd23: 15 relative
    names — 2 under ``JAVA_HOME``, 3 for ``PATH``, 3 under ``LOCALAPPDATA``, the 7 install
    folders — the same 15 ``strace`` counted for the same environment."""
    nothing = tmp_path / "nothing-on-the-path"
    monkeypatch.setenv("JAVA_HOME", "jdk")
    monkeypatch.setenv("LOCALAPPDATA", "appdata")
    monkeypatch.setenv("PATH", os.pathsep.join(["bin", str(nothing), "", "."]))
    asked = _asked_about(mpp_mpxj._find_java)
    assert str(nothing / "java") in asked
    assert [path for path in asked if not os.path.isabs(path)] == []


# --- 4. the twins: an absolute root is searched as before -------------------------------------


@posix_only
def test_an_absolute_folder_of_path_is_searched_past_the_relative_ones(
    machine: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """``PATH`` holds ``.``, an empty entry and then the folder of a real Java; the working
    folder holds a ``java`` too. The real one is the answer: the relative folders before it are
    not asked, and hide nothing. Seen red on ``main``: ``./java``, the working folder's."""
    real = _program(tmp_path / "jdk" / "bin" / "java")
    _folders_0755(tmp_path)
    _program(machine / "java")
    monkeypatch.setenv("PATH", os.pathsep.join([".", "", str(real.parent)]))
    assert mpp_mpxj._find_java() == str(real)
    cap = mpp_mpxj.probe_mpp_capability()
    assert cap.available and cap.java == os.path.realpath(real)


_SETTINGS = [
    "JAVA_HOME",
    "LOCALAPPDATA",
    "an install folder",
    "PATH unset",
    "PATH unset, no CS_PATH",
]


@posix_only
@pytest.mark.parametrize("setting", _SETTINGS)
def test_a_root_named_by_an_absolute_path_is_still_looked_in(
    setting: str, machine: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The gate passes what it should: the same folders, named by a full path, hold the Java
    that is found — and an unset ``PATH`` is the system's default one, read as the standard
    library reads it: ``os.confstr("CS_PATH")`` first, ``os.defpath`` when the system has none
    (``shutil.which``'s own order, read in its source on 3.11 and 3.13). Green on ``main``;
    seen red with the gate refusing everything, and with ``os.defpath`` read first."""
    if setting == "JAVA_HOME":
        java = _program(tmp_path / "jdk" / "bin" / "java")
        monkeypatch.setenv("JAVA_HOME", str(tmp_path / "jdk"))
    elif setting == "LOCALAPPDATA":
        java = _program(
            tmp_path / "local" / "Programs" / "Microsoft" / "jdk-21" / "bin" / "java.exe"
        )
        monkeypatch.setenv("LOCALAPPDATA", str(tmp_path / "local"))
    elif setting == "an install folder":
        java = _program(tmp_path / "Program Files" / "Java" / "jdk-21" / "bin" / "java.exe")
        roots = (tmp_path / "Program Files" / "Java",)
        monkeypatch.setattr(mpp_mpxj, "_WINDOWS_JAVA_ROOTS", roots)
    else:
        java = _program(tmp_path / "default" / "java")
        decoy = _program(tmp_path / "not-the-default" / "java")
        monkeypatch.delenv("PATH")
        has_cs_path = setting == "PATH unset"

        def confstr(name: str | int) -> str | None:
            if name == "CS_PATH" and has_cs_path:
                return str(java.parent)
            raise ValueError("unrecognized configuration name")

        monkeypatch.setattr(os, "confstr", confstr)
        monkeypatch.setattr(os, "defpath", str((decoy if has_cs_path else java).parent))
    assert mpp_mpxj._find_java() == str(java)


@posix_only
def test_path_is_searched_in_its_order_past_an_absolute_folder_with_no_java(
    machine: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Two absolute folders after one that holds nothing: the first of them answers — the walk
    carries on past a folder with no ``java`` and keeps ``PATH``'s order. And a ``PATH`` set but
    EMPTY names no setting in the reason: as in the standard library, it is no folder at all.
    Red on ``main`` only at its last line (``_passed_over`` is not there; its ``PATH`` half held);
    seen red with the walk stopping at its first absolute folder, with the folders walked
    backwards, and with the reason naming an empty ``PATH``."""
    first = _program(tmp_path / "first" / "java")
    second = _program(tmp_path / "second" / "java")
    folders = [str(tmp_path / "nothing-on-the-path"), str(first.parent), str(second.parent)]
    monkeypatch.setenv("PATH", os.pathsep.join(folders))
    assert mpp_mpxj._find_java() == str(first)
    monkeypatch.setenv("PATH", "")
    assert mpp_mpxj._passed_over() == []


# --- 5. what the operator is told ---------------------------------------------------------------


@posix_only
def test_the_reason_names_every_setting_that_was_passed_over(
    machine: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A setting passed over is passed over like a ``JAVA_HOME`` that holds no Java — and when no
    Java is found, the reason must not say ``JAVA_HOME`` and ``PATH`` were checked and leave it
    there: it names each setting as written, and the one thing to do. The twin: with nothing
    relative, the reason is the old one, verbatim. Seen red on ``main`` (the old text alone,
    while three settings were read from the working folder)."""
    nothing = tmp_path / "nothing-on-the-path"
    assert mpp_mpxj.probe_mpp_capability().reason == mpp_mpxj._NO_JAVA_REASON  # the twin
    monkeypatch.setenv("JAVA_HOME", "jdk")
    monkeypatch.setenv("LOCALAPPDATA", "appdata")
    monkeypatch.setenv("PATH", os.pathsep.join(["bin", str(nothing), "", ".", "bin"]))
    cap = mpp_mpxj.probe_mpp_capability()
    assert not cap.available and cap.java is None
    assert cap.reason == (
        f"{mpp_mpxj._NO_JAVA_REASON} Passed over: JAVA_HOME (jdk); PATH (bin, an empty entry, "
        ".); LOCALAPPDATA (appdata) — each names a folder by a path that is not a full path on "
        "this system, which would be read from whatever folder the tool was started in. Give "
        "the full path."
    )


# --- 6. the other platform ----------------------------------------------------------------------


def test_each_platforms_folders_are_absolute_on_that_platform_only() -> None:
    """Which roots are looked in where, by ``pathlib``'s own two flavours (pure paths: this needs
    no Windows host). The seven install folders are absolute on Windows and not on POSIX; the
    root of the POSIX scans is absolute on POSIX and not on Windows, where ``/`` is the root of
    whatever drive the working folder is on. So each platform scans its own folders and no
    other's — and a folder mistyped without its drive would be scanned nowhere, which this
    catches. Seen red with one install folder written without its drive."""
    for root in mpp_mpxj._WINDOWS_JAVA_ROOTS:
        assert PureWindowsPath(str(root)).is_absolute(), root
        assert not PurePosixPath(str(root)).is_absolute(), root
    assert str(mpp_mpxj._POSIX_ROOT) == os.sep  # the scans start at the root, as before
    assert PurePosixPath("/").is_absolute() and not PureWindowsPath("/").is_absolute()
    assert mpp_mpxj._absolute_here(Path.cwd()) and not mpp_mpxj._absolute_here("")
    assert not mpp_mpxj._absolute_here(".") and not mpp_mpxj._absolute_here("jdk")


def test_on_windows_an_answer_from_the_working_folder_is_never_used(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """SIMULATED here: the stand-in lookup answers as Windows' does. On Windows the standard
    library's lookup looks in the working folder BEFORE ``PATH`` (read in its source, Python
    3.11.18 and 3.13.18; executed since by ``tools/java_lookup_census.py`` on windows-latest, 3.11.9
    and 3.13.17: ``shutil.which("java")`` answered ``.\\java.EXE``), and the product leaves that
    lookup as it is there. What the product adds is the rule on its answer: one that is not an
    absolute path is never used. The stand-in lookup answers as Windows' would, first from the
    working folder, then from a folder of ``PATH``. ``main`` has no such seam to be red on; seen
    red with the rule on the answer removed, here and in java-lookup-windows.yml's mutation step."""
    monkeypatch.setattr(mpp_mpxj, "_WINDOWS", True)
    asked: list[str] = []

    def from_the_working_folder(name: str) -> str:
        asked.append(name)
        return os.path.join(os.curdir, "java.EXE")

    monkeypatch.setattr(mpp_mpxj.shutil, "which", from_the_working_folder)
    assert mpp_mpxj._java_on_path() is None
    assert asked == ["java"]  # Windows' own lookup, unchanged: one question, by the bare name
    on_path = str(tmp_path / "jdk" / "bin" / "java.EXE")
    monkeypatch.setattr(mpp_mpxj.shutil, "which", lambda _name: on_path)
    assert mpp_mpxj._java_on_path() == on_path


def test_on_windows_the_posix_scans_start_nowhere(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """On Windows ``/`` names no drive: it is the root of whatever drive the tool was started from
    (a USB stick, a share), so the POSIX scans would walk a folder the operator never named. The
    scan's root is stood in by a root that names NO DRIVE, under which the stand-in is planted.

    On POSIX (SIMULATED): ``tmp_path`` is that root, and ``pathlib``'s Windows flavour stands in
    for the platform's judgment; the control: this platform's own judgment scans it. On Windows
    (EXECUTED): ``tmp_path`` written without its drive is that root (``\\Users\\...``, the
    class ``/`` belongs to); the control: with nothing gating the scan, Windows reads it from the
    working folder's drive and reaches the plant; then the platform's own judgment refuses it, and
    ``/`` itself. Seen red: on POSIX with the gate on the POSIX scans removed; on windows-latest
    (3.11, 3.13, 2026-12-04) in this test's first form, which took ``tmp_path`` for a root with no
    drive there (it is ``C:\\...``); the Windows form with the gate removed, in
    ``java-lookup-windows.yml``'s mutation step."""
    planted = _program(tmp_path / "usr" / "lib" / "jvm" / "jdk-999" / "bin" / "java")
    monkeypatch.delenv("SF_JAVA", raising=False)
    monkeypatch.delenv("JAVA_HOME", raising=False)
    monkeypatch.delenv("LOCALAPPDATA", raising=False)
    monkeypatch.setenv("PATH", "")
    monkeypatch.setattr(mpp_mpxj, "_portable_jre_dir", lambda: tmp_path / "no-jre-here")
    monkeypatch.setattr(mpp_mpxj, "_WINDOWS_JAVA_ROOTS", ())
    monkeypatch.setattr(mpp_mpxj, "_POSIX_JAVA_GLOBS", ("usr/lib/jvm/*/bin/java",))
    if os.name == "nt":
        monkeypatch.chdir(tmp_path)  # the working folder's drive is the plant's
        root = Path(str(tmp_path)[len(tmp_path.drive) :])
        assert root.root and not root.drive  # rooted, with no drive: the class `/` belongs to
        monkeypatch.setattr(mpp_mpxj, "_POSIX_ROOT", root)
        judgment = mpp_mpxj._absolute_here
        monkeypatch.setattr(mpp_mpxj, "_absolute_here", lambda _place: True)
        found = mpp_mpxj._find_java()  # the control: ungated, the working drive is read
        assert found is not None
        assert os.path.normcase(os.path.abspath(found)) == os.path.normcase(str(planted))
        monkeypatch.setattr(mpp_mpxj, "_absolute_here", judgment)
        assert not mpp_mpxj._absolute_here(root)
        assert not mpp_mpxj._absolute_here(Path("/"))  # and `/` itself, on this platform
        assert mpp_mpxj._find_java() is None
        return
    monkeypatch.setattr(mpp_mpxj, "_POSIX_ROOT", tmp_path)
    assert mpp_mpxj._find_java() == str(planted)  # the control: this platform scans it
    windows = PureWindowsPath(str(tmp_path))
    assert not windows.is_absolute()  # no drive: on Windows this root names no place

    def absolute_on_windows(place: str | os.PathLike[str]) -> bool:
        return PureWindowsPath(os.fspath(place)).is_absolute()

    monkeypatch.setattr(mpp_mpxj, "_absolute_here", absolute_on_windows)
    assert mpp_mpxj._find_java() is None
