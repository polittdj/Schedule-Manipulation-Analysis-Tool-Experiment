"""Every program LODESTAR looks up on ``PATH`` is found by the Java bridge's ONE ``PATH`` rule —
never a relative or empty entry, so the working folder is never searched unless ``PATH`` names it
by its full path (LODESTAR 2.5, stage E's fix round, lane S: E-08-F1, LAW 1, confirmed by two
verifiers; the words corrected by LS-V2-X1 / R-110 — a FULL entry is the user's own choice).

E-08-F1: the first run's shortcut looked ``gio`` (and on Windows ``py``, ``powershell``) up with a
bare ``shutil.which``, and every start opened the browser through ``webbrowser.open``, which runs
``xdg-settings`` and ``xdg-open`` by a BARE name: with ``.`` or an empty entry in ``PATH``, a
program planted in the folder LODESTAR was started from RAN (measured: ``./gio set …``,
``./xdg-settings get default-web-browser``, ``./xdg-open http://127.0.0.1:…/launch``). Each case
plants programs that leave a mark, puts ``.`` (or an empty entry) FIRST on ``PATH``, and checks the
mark is never written; the controls put a program in a FULL folder and see it found — and the
opener started with a ``PATH`` that holds no working-folder entry. A relative-NAMED folder of
``PATH`` (``rel``, which POSIX reads inside the working folder) is planted too: the rule never
asks it, and the opener's own ``PATH`` drops it (LS-V1-T1 / T2: mutants that took it survived
every test). An opener that cannot be executed is "no browser", never a traceback (LS-V1-T3). On
Windows LODESTAR calls ``os.startfile`` itself and a failure is "no browser" — never
``webbrowser``'s fallback to ``firefox`` and the others by a BARE name (LS-V1-N1, R-98); macOS
keeps ``osascript`` through ``webbrowser.open``. Both are simulated here (no such host):
UNVERIFIED by execution.
"""

from __future__ import annotations

import os
import stat
import sys
import time
import webbrowser
from pathlib import Path

import pytest

from schedule_forensics.lodestar import __main__ as start
from schedule_forensics.lodestar import mpp_bridge, shortcut

URL = "http://127.0.0.1:1/launch"
TOOLS = ("gio", "py", "powershell", "pwsh", "xdg-open", "xdg-settings", "x-www-browser")


class _Sys:
    """The ``sys`` a module under test sees, with another ``platform`` — the real ``sys`` is never
    patched (``shutil.which`` reads ``sys.platform`` too, and would take its Windows body)."""

    def __init__(self, platform: str) -> None:
        self.platform = platform

    def __getattr__(self, name: str) -> object:
        return getattr(sys, name)


def _plant(folder: Path, name: str, mark: Path) -> None:
    """An executable ``name`` that appends its name, its argv and its ``PATH`` to ``mark``."""
    tool = folder / name
    tool.write_text(
        f'#!/bin/sh\nprintf "%s|%s|%s\\n" "{name}" "$*" "$PATH" >> "{mark}"\n', encoding="utf-8"
    )
    tool.chmod(tool.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)


def _marks(mark: Path, wait: float = 0.0) -> list[str]:
    deadline = time.monotonic() + wait
    while True:
        lines = mark.read_text(encoding="utf-8").splitlines() if mark.exists() else []
        if lines or time.monotonic() >= deadline:
            return lines
        time.sleep(0.05)


@pytest.fixture
def planted(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """A working folder holding every tool — and its relative-NAMED folder ``rel`` holding every
    tool too — entered; the mark file beside it."""
    work = tmp_path / "work"
    (work / "rel").mkdir(parents=True)
    mark = tmp_path / "MARK"
    for name in TOOLS:
        _plant(work, name, mark)
        _plant(work / "rel", name, mark)
    monkeypatch.chdir(work)
    monkeypatch.setenv("DISPLAY", ":99")
    return mark


pytestmark = pytest.mark.skipif(os.name != "posix", reason="planted shell programs: POSIX only")

#: ``{full}`` is a FULL folder that exists and holds NO tool (:func:`_path`): the tests must not depend
#: on what this machine's ``/usr/bin`` holds — CI's runner HAS a real ``pwsh`` and ``xdg-open`` there,
#: so ``.:/usr/bin:/bin`` found them by the rule (rightly: a full entry) and six asserts that meant
#: "the PLANTED one is never taken" read "nothing is found" instead (CI #2234, 2026-12-11; reproduced
#: here by giving the machine a ``pwsh`` and an ``xdg-open`` in ``/usr/bin``). What the planted
#: programs prove is unchanged: ``_marks`` is still empty on every case.
_PATHS = {
    "dot-first": ".:{full}",
    "empty-first": ":{full}",
    "dot-last": "/nowhere:.",
    # a folder named by a RELATIVE path: POSIX reads it in the working folder (LS-V1-T1)
    "relative-named-first": "rel:{full}",
}


def _path(name: str, planted: Path) -> str:
    """The case's ``PATH``, its full folder an EMPTY one beside the planted working folder."""
    full = planted.parent / "full-and-empty"
    full.mkdir(exist_ok=True)
    return _PATHS[name].replace("{full}", str(full))


@pytest.mark.parametrize("path", list(_PATHS))
def test_the_shortcut_never_runs_a_gio_from_the_working_folder(
    planted: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, path: str
) -> None:
    monkeypatch.setenv("PATH", _path(path, planted))
    desktop = tmp_path / "Desktop"
    desktop.mkdir()
    png = tmp_path / "x.png"
    png.write_bytes(b"")
    entry = shortcut.write_linux(desktop, tmp_path / "LODESTAR.pyz", sys.executable, [], png)
    assert entry.is_file()
    assert _marks(planted) == []


@pytest.mark.parametrize("path", list(_PATHS))
def test_the_windows_tools_are_never_taken_from_the_working_folder(
    planted: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, path: str
) -> None:
    """``py`` (the shortcut's target) and ``powershell`` / ``pwsh`` (its writer), looked up as on
    Windows — by the rule's POSIX body here, the planted ones on ``PATH`` — are never taken."""
    monkeypatch.setenv("PATH", _path(path, planted))
    monkeypatch.setattr(shortcut, "sys", _Sys("win32"))
    assert shortcut._interpreter() == (sys.executable, [])
    with pytest.raises(OSError, match="PowerShell was not found"):
        shortcut.write_windows(tmp_path, tmp_path / "LODESTAR.pyz", "x", [], tmp_path / "i.ico")
    assert _marks(planted) == []


@pytest.mark.parametrize("path", list(_PATHS))
def test_the_browser_opener_never_runs_a_program_from_the_working_folder(
    planted: Path, monkeypatch: pytest.MonkeyPatch, path: str
) -> None:
    """No ``xdg-open`` in a FULL folder of ``PATH``: nothing is run, and the caller is told."""
    monkeypatch.setenv("PATH", _path(path, planted))
    monkeypatch.setattr(start, "sys", _Sys("linux"))
    assert start.open_browser(URL) is False
    assert _marks(planted, wait=1.0) == []


def test_main_says_the_address_when_no_browser_was_opened(
    planted: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setenv("PATH", ".:/nowhere")
    monkeypatch.setattr(start, "sys", _Sys("linux"))
    srv = start.serve(0)
    srv.server_close()

    class _Once:
        server_port = srv.server_port

        def serve_forever(self, poll_interval: float = 0.5) -> None:
            raise KeyboardInterrupt

        def server_close(self) -> None:
            return None

    monkeypatch.setattr(start, "serve", lambda _port: _Once())
    assert start.main(["--no-shortcut", "--port", "0"]) == 0
    said = capsys.readouterr().out
    assert f"No browser was opened: open http://127.0.0.1:{srv.server_port}/launch" in said
    assert _marks(planted, wait=1.0) == []


def test_a_tool_in_a_full_folder_is_found_and_the_opener_gets_no_working_folder_on_path(
    planted: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The CONTROL: the same tools in a FULL folder of ``PATH`` — behind ``.`` and an empty entry
    — are found and run; the opener's own ``PATH`` holds no ``.`` and no empty entry."""
    tools = tmp_path / "bin"
    tools.mkdir()
    real = tmp_path / "REAL"
    for name in ("gio", "xdg-open"):
        _plant(tools, name, real)
    monkeypatch.setenv("PATH", f".::{tools}:/usr/bin:/bin")
    monkeypatch.setattr(start, "sys", _Sys("linux"))
    assert mpp_bridge._program_on_path("gio") == str(tools / "gio")
    assert start.open_browser(URL) is True
    (line,) = _marks(real, wait=5.0)
    name, argv, child_path = line.split("|")
    assert (name, argv) == ("xdg-open", URL)
    assert child_path.split(os.pathsep) == [str(tools), "/usr/bin", "/bin"]
    assert _marks(planted) == []


def test_the_opener_gets_no_relative_named_folder_on_its_path(
    planted: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """LS-V1-T2 (LAW 1): an opener in a FULL folder BEHIND a relative-named one is found, and its
    own ``PATH`` holds no relative entry — a script opener (``xdg-open`` is one) that looks a tool
    up by a bare name never reaches ``rel/gio``."""
    tools = tmp_path / "bin"
    tools.mkdir()
    real = tmp_path / "REAL"
    _plant(tools, "xdg-open", real)
    monkeypatch.setenv("PATH", f"rel:{tools}:rel/sub:/usr/bin:/bin")
    monkeypatch.setattr(start, "sys", _Sys("linux"))
    assert start.open_browser(URL) is True
    (line,) = _marks(real, wait=5.0)
    name, argv, child_path = line.split("|")
    assert (name, argv) == ("xdg-open", URL)
    assert child_path.split(os.pathsep) == [str(tools), "/usr/bin", "/bin"]
    assert _marks(planted) == []


def test_an_opener_that_cannot_be_executed_is_no_browser_not_a_traceback(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """LS-V1-T3: an ``xdg-open`` in a full folder whose bytes are no program (the kernel refuses
    it: ``OSError``, exec format error) — ``open_browser`` answers ``False`` (the caller then
    prints the address); start-up never ends in a traceback."""
    tools = tmp_path / "bin"
    tools.mkdir()
    broken = tools / "xdg-open"
    broken.write_bytes(b"\x00\x01 not a program")
    broken.chmod(0o755)
    monkeypatch.setenv("PATH", f"{tools}:/nowhere")
    monkeypatch.setattr(start, "sys", _Sys("linux"))
    assert mpp_bridge._program_on_path("xdg-open") == str(broken)
    assert start.open_browser(URL) is False


def test_macos_keeps_the_standard_librarys_own_way(monkeypatch: pytest.MonkeyPatch) -> None:
    """READ, not run (no such host): macOS opens with ``osascript`` through ``webbrowser.open``
    — kept as it was. (Its Windows twin moved, R-98: see the two tests below.)"""
    asked: list[str] = []
    monkeypatch.setattr(start, "sys", _Sys("darwin"))
    monkeypatch.setattr(webbrowser, "open", lambda url, *a, **k: asked.append(url) or True)
    assert start.open_browser(URL) is True and asked == [URL]


@pytest.mark.parametrize("handler", ["opens", "fails"])
def test_windows_opens_with_os_startfile_itself_and_never_the_bare_name_fallback(
    monkeypatch: pytest.MonkeyPatch, handler: str
) -> None:
    """LS-V1-N1 (R-98), SIMULATED (no Windows host: UNVERIFIED there): on ``win32`` LODESTAR calls
    ``os.startfile(url)`` itself — what the standard library's Windows way does — and when it
    fails the answer is ``False`` (the console then prints the address). ``webbrowser`` is never
    asked: its next step would start ``firefox`` and the others by a BARE name."""
    started: list[str] = []
    asked: list[str] = []

    def startfile(target: str) -> None:
        started.append(target)
        if handler == "fails":
            raise OSError(22, "No application is associated with the specified file")

    monkeypatch.setattr(start, "sys", _Sys("win32"))
    monkeypatch.setattr(start.os, "startfile", startfile, raising=False)
    monkeypatch.setattr(webbrowser, "open", lambda url, *a, **k: asked.append(url) or True)
    assert start.open_browser(URL) is (handler == "opens")
    assert started == [URL]
    assert asked == []


# ── the rule's WINDOWS branch, simulated (LS-V2-T1 / T6: no test ran it for py / powershell) ──


class _WindowsWhich:
    """``shutil`` as the rule's Windows branch sees it: ``which(name)`` answers from ``answers``
    (what Windows' own lookup would give — it looks in the working folder FIRST, so a planted
    ``py.EXE`` there is answered by a name that is no full path) and records every name asked."""

    def __init__(self, answers: dict[str, str]) -> None:
        self.answers = answers
        self.asked: list[str] = []

    def which(self, name: str) -> str | None:
        self.asked.append(name)
        return self.answers.get(name)


_WINDOWS_TOOLS = ("py", "powershell", "pwsh", "java")


@pytest.mark.parametrize("program", _WINDOWS_TOOLS)
def test_on_windows_each_program_is_asked_for_by_its_own_name(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, program: str
) -> None:
    """LS-V2-T6 (M1, LAW 1): the Windows branch asks the lookup for THE program named — a branch
    still wired to ``java`` answered ``java.EXE`` for ``py`` and ``powershell``, and the shortcut
    would have started Java. Each program is found at its own full path. SIMULATED (no Windows
    host): the standard library's own lookup stands behind ``which`` there; UNVERIFIED by
    execution."""
    full = {name: str(tmp_path / "full" / f"{name}.EXE") for name in _WINDOWS_TOOLS}
    which = _WindowsWhich(full)
    monkeypatch.setattr(mpp_bridge, "_WINDOWS", True)
    monkeypatch.setattr(mpp_bridge, "shutil", which)
    assert mpp_bridge._program_on_path(program) == full[program]
    assert which.asked == [program]


#: What Windows' lookup answers for a program planted in the WORKING folder: no full path.
_RELATIVE_ANSWERS = {"dot-slash": "./{}.EXE", "bare": "{}.EXE", "dot-backslash": ".\\{}.EXE"}


@pytest.mark.parametrize("answer", list(_RELATIVE_ANSWERS))
@pytest.mark.parametrize("program", _WINDOWS_TOOLS)
def test_on_windows_an_answer_that_is_no_full_path_is_never_taken_for_any_program(
    monkeypatch: pytest.MonkeyPatch, program: str, answer: str
) -> None:
    """LS-V2-T1 (M2, LAW 1): the planted-tool case on Windows — the lookup answers a program in the
    working folder by a name that is no full path; the rule takes it for NO program (a branch
    that took it for every program but ``java`` survived every test: E-08-F1 on Windows).
    SIMULATED; UNVERIFIED on Windows."""
    which = _WindowsWhich({name: _RELATIVE_ANSWERS[answer].format(name) for name in _WINDOWS_TOOLS})
    monkeypatch.setattr(mpp_bridge, "_WINDOWS", True)
    monkeypatch.setattr(mpp_bridge, "shutil", which)
    assert mpp_bridge._program_on_path(program) is None


@pytest.mark.parametrize("answer", list(_RELATIVE_ANSWERS))
def test_on_windows_the_shortcut_never_takes_a_planted_py_or_powershell(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, answer: str
) -> None:
    """The same through the shortcut's own two look-ups (its target ``py``, its writer
    ``powershell`` / ``pwsh``): a planted one is never taken — the running interpreter is the
    target and the writer is "not found". SIMULATED; UNVERIFIED on Windows."""
    which = _WindowsWhich({name: _RELATIVE_ANSWERS[answer].format(name) for name in _WINDOWS_TOOLS})
    monkeypatch.setattr(shortcut, "sys", _Sys("win32"))
    monkeypatch.setattr(mpp_bridge, "_WINDOWS", True)
    monkeypatch.setattr(mpp_bridge, "shutil", which)
    assert shortcut._interpreter() == (sys.executable, [])
    with pytest.raises(OSError, match="PowerShell was not found"):
        shortcut.write_windows(tmp_path, tmp_path / "LODESTAR.pyz", "x", [], tmp_path / "i.ico")
    assert which.asked == ["py", "powershell", "pwsh"]


def test_on_windows_the_shortcut_targets_the_full_path_py(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The control: ``py`` at a full path is the shortcut's target (``py -3``), by that path."""
    full = str(tmp_path / "full" / "py.EXE")
    monkeypatch.setattr(shortcut, "sys", _Sys("win32"))
    monkeypatch.setattr(mpp_bridge, "_WINDOWS", True)
    monkeypatch.setattr(mpp_bridge, "shutil", _WindowsWhich({"py": full, "java": "/x/java.EXE"}))
    assert shortcut._interpreter() == (full, ["-3"])


# ── the opener's PATH: EVERY entry a full path (LS-V2-T5: one relative name was sampled) ──────

#: Relative ``PATH`` entries of every shape — none is named ``rel`` (the fixture's folder), so a
#: rule keyed to one name cannot pass (the verifier's M14 dropped only ``.``, ``''`` and ``rel…``).
_RELATIVE_ENTRIES = ("bin", "tools/x", "..", "./sub", "~", "work/../bin", " ", "rel", ".", "")


def test_the_openers_path_holds_only_full_entries_whatever_relative_ones_path_has(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """LS-V2-T5 (M14, LAW 1): every relative entry, of any name, is dropped from the opener's
    ``PATH``; every full entry is kept, in order."""
    full = [str(tmp_path / "a"), "/usr/bin", "/bin"]
    mixed = [_RELATIVE_ENTRIES[0], full[0], *_RELATIVE_ENTRIES[1:], full[1], full[2]]
    monkeypatch.setenv("PATH", os.pathsep.join(mixed))
    got = start._full_path_env()["PATH"].split(os.pathsep)
    assert got == full
    assert all(Path(entry).is_absolute() for entry in got)


def test_the_real_opener_is_started_with_only_full_entries_on_its_path(
    planted: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The same as the opener SEES it: a full-folder ``xdg-open`` started behind every relative
    shape prints the ``PATH`` it was given — full entries only."""
    tools = tmp_path / "bin"
    tools.mkdir()
    real = tmp_path / "REAL"
    _plant(tools, "xdg-open", real)
    entries = [*_RELATIVE_ENTRIES[:5], str(tools), *_RELATIVE_ENTRIES[5:], "/usr/bin", "/bin"]
    monkeypatch.setenv("PATH", os.pathsep.join(entries))
    monkeypatch.setattr(start, "sys", _Sys("linux"))
    assert start.open_browser(URL) is True
    (line,) = _marks(real, wait=5.0)
    _name, _argv, child_path = line.split("|")
    assert child_path.split(os.pathsep) == [str(tools), "/usr/bin", "/bin"]
    assert _marks(planted) == []
