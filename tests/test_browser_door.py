"""ADR-0561, option (a) — no planted program runs when POLARIS or Marco opens the browser.

The operator's decision of 2026-12-30: both programs clean their OWN ``PATH`` once, at startup. The
standard library's ``webbrowser`` looks its browsers up by bare name, so every shape of ``PATH``
that names the working folder handed it whatever was planted there. Measured on ``main`` @
``d20db743``: one start of POLARIS with ``PATH=.:/usr/bin:/bin`` ran up to FIVE planted programs
(``xdg-settings``, ``xdg-open``, ``gio``, ``firefox``, ``x-www-browser``).

**The programs are STARTED here, in a process of their own, in a folder full of planted programs**
— ``main()`` itself, up to the page being opened, with only the server replaced. Each stand-in
appends a line to a log when it RUNS, so "ran" and "never ran" are observed, never inferred, and the
right programs (in an absolute folder) log too: a fix that opened nothing would be red.

The platform is a BRANCH, never a skip (CI runs this module on Linux, Windows and macOS, and a skip
fails that step):

* **Linux** — what ``webbrowser`` runs: ``xdg-settings`` (always, with a display), ``xdg-open`` …
* **macOS** — ``osascript``, by bare name on older patch releases of Python (3.10.20 and 3.13.12
  do, 3.11.18 names ``/usr/bin/osascript``: read in their sources).
* **Windows** — the working folder is searched BEFORE ``PATH``, so a clean ``PATH`` closes nothing
  there: POLARIS hands the address to Windows' own opener and to nothing else, as Marco does. The
  opener is made to fail, which is when ``webbrowser`` went on to a planted ``firefox.exe``.

The wider door, same decision: the installed start lines ran ``python -c``, which puts the working
folder FIRST on ``sys.path`` — a planted ``webbrowser.py`` ran before any code of ours. ``-P``.
"""

from __future__ import annotations

import json
import os
import re
import shlex
import shutil
import subprocess
import sys
import textwrap
import time
from pathlib import Path
from types import SimpleNamespace

import pytest

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
ARCHIVE = ROOT / "marco" / "Marco.pyz"
SEP = os.pathsep
WINDOWS = sys.platform == "win32"
MACOS = sys.platform == "darwin"

#: Everything ``webbrowser`` can reach by name on this platform, planted in the working folder.
PLANTED = (
    ("firefox", "chrome", "opera", "mozilla", "seamonkey", "MicrosoftEdge")
    if WINDOWS
    else (
        *("osascript", "xdg-settings", "xdg-open", "gio", "firefox", "x-www-browser"),
        *("www-browser", "sensible-browser", "google-chrome", "gvfs-open", "kde-open"),
        *("links", "elinks", "lynx", "w3m", "sh"),
    )
)

_EXE = """using System; using System.IO;
public static class Stand { public static int Main(string[] a) {
  string me = Path.GetFileNameWithoutExtension(Environment.GetCommandLineArgs()[0]);
  File.AppendAllText(Environment.GetEnvironmentVariable("DOOR_PLANTED"),
    me + "|" + String.Join(" ", a) + "|\\n"); return 0; } }
"""


def _script(path: Path, log: Path, says: str = "") -> None:
    """A POSIX stand-in: it logs its name, its arguments and the ``PATH`` it was handed."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        f"#!/bin/sh\necho \"{path.name}|$*|$PATH\" >> '{log}'\n{says}", encoding="utf-8"
    )
    path.chmod(0o755)


@pytest.fixture(scope="session")
def stand_in_exe(tmp_path_factory: pytest.TempPathFactory) -> Path | None:
    """Windows runs no script by a bare name, so its stand-in is a real program, compiled by
    Windows' own PowerShell (as ``test_lodestar_py310.py`` makes its fake Pythons)."""
    if not WINDOWS:
        return None
    folder = tmp_path_factory.mktemp("exe")
    (folder / "stand.cs").write_text(_EXE, encoding="utf-8")
    env = {k: v for k, v in os.environ.items() if k.upper() != "PSMODULEPATH"}
    shell = Path(os.environ["SYSTEMROOT"]) / "System32/WindowsPowerShell/v1.0/powershell.exe"
    got = subprocess.run(
        [str(shell), "-NoProfile", "-NonInteractive", "-Command",
         f"Add-Type -TypeDefinition (Get-Content -Raw '{folder / 'stand.cs'}') "
         f"-OutputAssembly '{folder / 'stand.exe'}' -OutputType ConsoleApplication"],
        env=env, capture_output=True, text=True, timeout=120, check=False,
    )  # fmt: skip
    assert (folder / "stand.exe").is_file(), (got.stdout, got.stderr)
    return folder / "stand.exe"


@pytest.fixture
def street(tmp_path: Path, stand_in_exe: Path | None) -> SimpleNamespace:
    """The working folder ``work`` (and ``work/rel``) holds every planted program; the absolute
    folder ``real`` holds the right ones; each side logs to a file of its own."""
    work, real, home = tmp_path / "work", tmp_path / "real", tmp_path / "home"
    planted_log, real_log = tmp_path / "planted.log", tmp_path / "real.log"
    told = tmp_path / "told.log"  # what the right ``osascript`` was handed on its standard input
    # every folder a relative entry of :data:`SHAPES` reaches: ``.``, ``rel``, ``bin``, ``..``, and
    # the ``~`` that no program expands
    reached = (work / "rel", work / "bin", work / "~" / "bin", work, tmp_path)
    for folder in (*reached, real, home / "Desktop"):
        folder.mkdir(parents=True, exist_ok=True)
    for folder in reached:
        for name in PLANTED:
            if stand_in_exe is not None:
                shutil.copy(stand_in_exe, folder / f"{name}.exe")
            else:
                _script(folder / name, planted_log)
    if not WINDOWS:
        for name in ("osascript",) if MACOS else ("xdg-settings", "xdg-open"):
            # ``osascript`` is TOLD the address: read it, or Python writes into a closed pipe
            # (by full path: the clean ``PATH`` holds no ``cat``)
            _script(real / name, real_log, says=f"/bin/cat >> '{told}'\n" if MACOS else "")
    return SimpleNamespace(
        tmp=tmp_path,
        work=work,
        real=real,
        home=home,
        planted=planted_log,
        right=real_log,
        told=told,
    )


def _lines(log: Path) -> list[list[str]]:
    return [ln.split("|") for ln in log.read_text("utf-8").splitlines()] if log.exists() else []


def _start(street: SimpleNamespace, driver: str, path: str, python: str, code: Path) -> dict:
    """Run ``driver`` from the working folder with this ``PATH``; what it saw, as it printed it."""
    file = street.tmp / "driver" / "drive.py"  # its folder, not the working one, leads sys.path
    file.parent.mkdir(exist_ok=True)
    file.write_text(textwrap.dedent(_COMMON) + textwrap.dedent(driver), encoding="utf-8")
    gone = ("BROWSER", "WAYLAND_DISPLAY", "PYTHONSAFEPATH", "XDG_DATA_HOME", "XDG_CONFIG_HOME")
    env = {k: v for k, v in os.environ.items() if k.upper() not in (*gone, "PATH")}
    env |= {
        "PATH": path,
        "PYTHONPATH": str(code),
        "PYTHONDONTWRITEBYTECODE": "1",
        "PYTHONIOENCODING": "utf-8",
        "DOOR_PLANTED": str(street.planted),
        "DOOR_DEFAULT": str(street.real),
        "HOME": str(street.home),
        "TERM": "xterm",
    }
    if not (WINDOWS or MACOS):
        env["DISPLAY"] = ":97"  # no such display: enough for ``webbrowser`` to look for a browser
    got = subprocess.run(
        [python, str(file)], cwd=street.work, env=env, stdin=subprocess.DEVNULL,
        capture_output=True, text=True, encoding="utf-8", timeout=120, check=False,
    )  # fmt: skip
    assert got.returncode == 0, (got.stdout[-2000:], got.stderr[-4000:])
    said, _, report = got.stdout.rpartition("@@SEEN@@")  # the driver's own words are not the tool's
    seen: dict = json.loads(report)
    assert Path(seen["module"]).as_posix().startswith(code.as_posix()), seen["module"]
    seen["said"] = said + got.stderr
    return seen


_COMMON = """
import json, os, sys
seen = {"opened": []}

def failing_opener(url, *_a):
    seen["opened"].append(url)
    raise OSError("no program is registered for http")

if sys.platform == "win32":
    os.startfile = failing_opener

def report(module):
    import inspect, webbrowser
    seen["module"], seen["path"] = module.__file__, os.environ.get("PATH")
    seen["osascript_in_full"] = '"/usr/bin/osascript"' in inspect.getsource(webbrowser)
    print("@@SEEN@@" + json.dumps(seen))
"""

#: POLARIS as its icon starts it. The server waits until the page has been opened.
_POLARIS = """
import threading
from schedule_forensics import launcher, program_lookup
from schedule_forensics.importers import mpp_mpxj

program_lookup._default_path = lambda: os.environ["DOOR_DEFAULT"]
opened = threading.Event()
start_thread = threading.Thread.start

def first_thread(self):
    seen.setdefault("path_at_first_thread", os.environ.get("PATH"))
    start_thread(self)

threading.Thread.start = first_thread

class Now(threading.Timer):
    def __init__(self, _delay, open_page, args=()):
        def run():
            try:
                open_page(*args)
            finally:
                opened.set()
        super().__init__(0, run)

def serve(*_a, **_k):
    seen["in_time"] = opened.wait(60)

launcher.main(port=48123, serve=serve, manage_ollama=False, claim=None, timer=Now)
seen["passed_over"] = mpp_mpxj._passed_over()
report(launcher)
"""

#: Marco as its archive starts it, up to the page being opened.
_MARCO = """
from schedule_forensics.lodestar import __main__ as start, mpp_bridge

mpp_bridge._default_path = lambda: os.environ["DOOR_DEFAULT"]
sweep = mpp_bridge.sweep

def first_step():
    seen["path_at_first_step"] = os.environ.get("PATH")
    return sweep()

class Server:
    server_port = 47999
    def serve_forever(self, poll_interval=0.5): pass
    def server_close(self): pass

mpp_bridge.sweep = first_step
start.serve = lambda port: Server()
linux = sys.platform not in ("win32", "darwin")
sys.argv[0] = os.environ["DOOR_ARCHIVE"]
start.main(["--shortcut"] if linux else ["--no-shortcut"])
seen["passed_over"] = mpp_bridge._passed_over()
report(start)
"""


#: Every shape of ``PATH`` that names the working folder, beside the folder of the right programs
#: (``{r}``) — and the two that name no absolute folder at all, where the system's own default
#: search path stands in (the drivers put ``real`` there, so no program of this machine runs).
SHAPES = {
    "dot-first": ".{s}{r}",
    "empty-first": "{s}{r}",
    "empty-middle": "{r}{s}{s}{r}",
    "empty-last": "{r}{s}",
    "relative-first": "rel{s}{r}",
    "only-relative": ".{s}rel",
    "tilde-parent-dot-slash": "~/bin{s}..{s}./bin{s}{r}",
    "path-empty": "",
}


def _path(shape: str, street: SimpleNamespace) -> str:
    return SHAPES[shape].format(s=SEP, r=street.real)


def _absolute_only(path: str | None) -> bool:
    return bool(path) and all(Path(f).is_absolute() for f in str(path).split(SEP))


def _opened_by_the_right_program(street: SimpleNamespace, seen: dict) -> None:
    """The page was opened by the program that should open it, handed a clean ``PATH``."""
    if WINDOWS:
        assert [u.rsplit("/", 1)[1] for u in seen["opened"]] == ["launch"], seen["opened"]
        assert "/launch" in seen["said"]  # it failed (it was made to): the address is told
        return
    name = "osascript" if MACOS else "xdg-open"
    deadline = time.monotonic() + 10
    while not (ran := [ln for ln in _lines(street.right) if ln[0] == name]):
        if MACOS and seen["osascript_in_full"]:
            return  # this Python names /usr/bin/osascript in full: no lookup to follow
        assert time.monotonic() < deadline, _lines(street.right)
        time.sleep(0.05)
    asked = street.told.read_text("utf-8") if MACOS else ran[0][1]
    assert asked.rstrip().rstrip('"').endswith("/launch"), (asked, ran)
    assert all(_absolute_only(ln[2]) for ln in ran), ran


@pytest.mark.parametrize("shape", sorted(SHAPES))
def test_polaris_opens_the_page_and_runs_nothing_planted(
    street: SimpleNamespace, shape: str
) -> None:
    seen = _start(street, _POLARIS, _path(shape, street), sys.executable, SRC)
    assert _lines(street.planted) == []
    assert seen["in_time"]
    _opened_by_the_right_program(street, seen)
    assert _absolute_only(seen["path_at_first_thread"]), seen
    assert _absolute_only(seen["path"]), seen


def _marcos() -> list[tuple[str, Path]]:
    """Marco from ``src`` and from the shipped archive — on the 3.10 its README promises too,
    where CI names one."""
    named = os.environ.get("LODESTAR_PYTHON310", "").strip()
    here = [(sys.executable, SRC), (sys.executable, ARCHIVE)]
    return [*here, (named, ARCHIVE)] if named else here


@pytest.mark.parametrize("shape", sorted(SHAPES))
@pytest.mark.parametrize("python,code", _marcos(), ids=lambda v: Path(str(v)).stem)
def test_marco_opens_the_page_and_runs_nothing_planted(
    street: SimpleNamespace,
    monkeypatch: pytest.MonkeyPatch,
    shape: str,
    python: str,
    code: Path,
) -> None:
    """On Linux the Desktop shortcut is written too: ``gio`` is the ``#!/usr/bin/env sh`` wrapper of
    ADR-0561's review, which ran a ``sh`` planted in the working folder through the ``PATH`` that
    ``shortcut.py`` handed on ("At the landing", the corner left open for a LODESTAR release)."""
    archive = street.tmp / "Marco.pyz"
    shutil.copy(ARCHIVE, archive)
    monkeypatch.setenv("DOOR_ARCHIVE", str(archive))
    if not (WINDOWS or MACOS):
        gio = street.real / "gio"
        gio.write_text(
            f"#!/usr/bin/env sh\necho \"gio|$*|$PATH\" >> '{street.right}'\n", encoding="utf-8"
        )
        gio.chmod(0o755)
        (street.real / "sh").symlink_to("/bin/sh")
    seen = _start(street, _MARCO, _path(shape, street), python, code)
    assert _lines(street.planted) == []
    _opened_by_the_right_program(street, seen)
    assert _absolute_only(seen["path_at_first_step"]), seen
    if not (WINDOWS or MACOS):
        assert "gio" in [ln[0] for ln in _lines(street.right)], seen["said"]


@pytest.mark.parametrize(
    "driver,code",
    [(_POLARIS, SRC), (_MARCO, SRC), (_MARCO, ARCHIVE)],
    ids=["polaris", "marco", "archive"],
)
@pytest.mark.parametrize(
    "written,named", [("rel{s}.{s}{r}", ["PATH (rel, .)"]), ("", [])], ids=["relative", "empty"]
)
def test_the_folders_passed_over_are_still_named_after_the_clean_up(
    street: SimpleNamespace,
    monkeypatch: pytest.MonkeyPatch,
    driver: str,
    code: Path,
    written: str,
    named: list[str],
) -> None:
    """ADR-0562's notice ("Passed over: PATH (rel, .)") reads ``PATH`` when a schedule is loaded,
    long after the clean-up: it must name what the operator wrote, not what is left of it. An
    empty ``PATH`` names no folder, so there is none to name — though a cleaned one stands there."""
    shutil.copy(ARCHIVE, street.tmp / "Marco.pyz")
    monkeypatch.setenv("DOOR_ARCHIVE", str(street.tmp / "Marco.pyz"))
    for setting in ("JAVA_HOME", "LOCALAPPDATA"):
        monkeypatch.delenv(setting, raising=False)
    seen = _start(street, driver, written.format(s=SEP, r=street.real), sys.executable, code)
    assert seen["passed_over"] == named


# ── the clean-up itself, and its memory (both programs' own copy of the one rule) ─────────────────


def _copies() -> list:
    from schedule_forensics import program_lookup
    from schedule_forensics.lodestar import mpp_bridge

    return [program_lookup, mpp_bridge]


@pytest.mark.parametrize("copy", [0, 1], ids=["polaris", "marco"])
def test_the_clean_up_keeps_the_absolute_folders_in_order_and_never_writes_an_empty_path(
    copy: int, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    module = _copies()[copy]
    a, b, d = (str(tmp_path / x) for x in "abd")
    monkeypatch.setattr(module, "_default_path", lambda: d)
    for written, cleaned in {
        f"{a}{SEP}{b}": f"{a}{SEP}{b}",
        f".{SEP}{b}{SEP}rel{SEP}{SEP}{a}{SEP}": f"{b}{SEP}{a}",
        f".{SEP}rel": d,
        f"~/bin{SEP}{a}": a,  # no program expands ``~``: to one that is run it is a relative folder
        f"..{SEP}{a}{SEP}./bin": a,
        "": d,
        None: d,
    }.items():
        if written is None:
            monkeypatch.delenv("PATH", raising=False)
        else:
            monkeypatch.setenv("PATH", written)
        module.clean_own_path()
        assert os.environ["PATH"] == cleaned, written
        assert module.path_as_written() == written


@pytest.mark.parametrize("copy", [0, 1], ids=["polaris", "marco"])
def test_the_memory_outlives_a_second_clean_up_and_never_goes_stale(
    copy: int, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    module, a, b = _copies()[copy], str(tmp_path / "a"), str(tmp_path / "b")
    monkeypatch.setenv("PATH", f".{SEP}{a}")
    module.clean_own_path()
    module.clean_own_path()  # a second start in one process: nothing to clean, nothing forgotten
    assert module.path_as_written() == f".{SEP}{a}"
    monkeypatch.setenv("PATH", f"rel{SEP}{b}")  # changed since: what it says now is what it says
    assert module.path_as_written() == f"rel{SEP}{b}"


@pytest.mark.parametrize("copy", [0, 1], ids=["polaris", "marco"])
def test_with_no_absolute_folder_left_windows_gets_its_own_system_folders(
    copy: int, monkeypatch: pytest.MonkeyPatch
) -> None:
    """``os.defpath`` there is ``.;C:\\bin``: the working folder, and a folder that any signed-in
    user of a default Windows may create (``mpp_mpxj``'s own premise)."""
    module = _copies()[copy]
    monkeypatch.setattr(module, "_WINDOWS", True)
    absolute = "_full" if copy else "absolute_here"
    monkeypatch.setattr(module, absolute, lambda p: re.match(r"[A-Za-z]:\\", str(p)) is not None)
    for root, windows in ((r"D:\Win", r"D:\Win"), ("rel", r"C:\Windows"), ("", r"C:\Windows")):
        monkeypatch.setenv("SYSTEMROOT", root)
        assert module._default_path() == os.path.join(windows, "System32") + SEP + windows


# ── POLARIS on Windows: the opener, and what the person sees when it fails ────────────────────────


def test_the_default_opener_is_the_one_main_uses(monkeypatch: pytest.MonkeyPatch) -> None:
    """Every other test hands ``main()`` a browser of its own, so nothing ran the default: a name
    shared with ``main()``'s ``open_browser`` flag would have opened nothing, unseen."""
    from schedule_forensics import launcher

    asked: list[str] = []
    monkeypatch.setattr(launcher, "_open_page", lambda url: asked.append(url) or True)

    class Now:
        def __init__(self, _delay: float, fn: object, args: tuple[str, ...] = ()) -> None:
            self.fn, self.args = fn, args

        def start(self) -> None:
            self.fn(*self.args)  # type: ignore[operator]

    launcher.main(
        port=48124, serve=lambda *a, **k: None, manage_ollama=False, claim=None, timer=Now
    )
    assert asked == ["http://127.0.0.1:48124/launch"]


@pytest.mark.parametrize("console", [True, False], ids=["console", "icon"])
def test_on_windows_a_failed_open_tells_the_address_and_tries_no_other_browser(
    console: bool, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """The desktop icon has no console: a page that did not open left nothing on the screen, and a
    server that no browser ever reached does not stop itself."""
    from schedule_forensics import __main__ as bootstrap
    from schedule_forensics import launcher

    boxes: list[str] = []
    monkeypatch.setattr(launcher.sys, "platform", "win32")
    monkeypatch.setattr(launcher.sys, "__stderr__", sys.stderr if console else None)
    monkeypatch.setattr(bootstrap, "_message_box", lambda body, **_k: boxes.append(body))

    def fails(_url: str) -> None:
        raise OSError("no program is registered for http")

    monkeypatch.setattr(launcher.os, "startfile", fails, raising=False)
    monkeypatch.setattr(
        launcher.webbrowser, "open", lambda *_a, **_k: pytest.fail("another browser was tried")
    )
    assert launcher._open_page("http://127.0.0.1:1/launch") is False
    said = capsys.readouterr().out
    assert ("http://127.0.0.1:1/launch" in said) is console
    assert [("http://127.0.0.1:1/launch" in b) for b in boxes] == ([] if console else [True])


@pytest.mark.parametrize("error,flags", [(False, 0x10040), (True, 0x10010)])
def test_the_message_box_shows_the_text_under_the_tools_name(
    error: bool, flags: int, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The box is all a person who started the tool by its icon gets to see, and every other test
    replaces it: a box that never opened, or showed its title as its text, was seen by none."""
    import ctypes

    from schedule_forensics import __main__ as bootstrap

    shown: list[tuple[object, ...]] = []
    user32 = SimpleNamespace(MessageBoxW=lambda *a: shown.append(a))
    monkeypatch.setattr(ctypes, "windll", SimpleNamespace(user32=user32), raising=False)
    monkeypatch.setattr(bootstrap.sys, "platform", "win32")
    bootstrap._message_box("the address", error=error)
    assert shown == [(None, "the address", "Schedule Forensics", flags)]
    monkeypatch.setattr(bootstrap.sys, "platform", "linux")
    bootstrap._message_box("the address", error=error)
    assert len(shown) == 1


# ── the start lines: the working folder is not the first place Python imports from ────────────────


def _start_lines() -> dict[str, list[str]]:
    """The arguments every shipped start line hands Python, by where it is written."""
    files = [ROOT / "tools" / "installer" / f"template.{e}" for e in ("ps1", "sh", "command")]
    files += [ROOT / "packaging" / "schedule-forensics.bat"]
    files += sorted((ROOT / "packaging" / "windows").glob("*.*s*"))
    found: dict[str, list[str]] = {}
    for file in files:
        text = file.read_text(encoding="utf-8")
        # a PowerShell help block (<# … #>) describes the line; it starts nothing
        text = re.sub(r"<#.*?#>", lambda m: "\n" * m.group().count("\n"), text, flags=re.S)
        for number, line in enumerate(text.splitlines(), 1):
            if line.lstrip().startswith(("#", "REM", "'", "Write-Host")):
                continue
            plain = line.replace('`"', "'").replace("$AppPort", "1").replace("$APP_PORT", "1")
            got = re.search(
                r"((?:-P )?-c [\"'](?:from schedule_forensics\.launcher [^\"']+)[\"']"
                r"|(?:-P )?-m schedule_forensics\b(?!\.))",
                plain,
            )
            if got:
                found[f"{file.name}:{number}"] = shlex.split(got.group(1))
    return found


def test_every_start_line_is_found() -> None:
    names = sorted(where.split(":")[0] for where in _start_lines())
    assert names == sorted(
        ["template.ps1"] * 2
        + ["template.sh"]
        + ["template.command"] * 2
        + ["schedule-forensics.bat", "Install-Desktop-Shortcut.ps1", "Schedule Forensics.vbs"]
    )


@pytest.mark.parametrize("where", sorted(_start_lines()))
def test_a_start_line_imports_nothing_from_the_working_folder(where: str, tmp_path: Path) -> None:
    """Run, not read: the line's own arguments, from a folder holding a planted ``webbrowser.py``
    (``launcher.py`` imports it before any code of ours can clean anything). A stand-in package
    says which one was loaded, so no server starts here."""
    work, package, log = tmp_path / "work", tmp_path / "lib/schedule_forensics", tmp_path / "log"
    work.mkdir()
    package.mkdir(parents=True)
    (work / "webbrowser.py").write_text("PLANTED = True\n", encoding="utf-8")
    tell = (
        "import webbrowser\n"
        "def main(port=0):\n"
        f"    open({str(log)!r}, 'w').write(str(getattr(webbrowser, 'PLANTED', False)))\n"
    )
    (package / "__init__.py").write_text("", encoding="utf-8")
    (package / "launcher.py").write_text(tell, encoding="utf-8")
    (package / "__main__.py").write_text(
        "from schedule_forensics.launcher import main\nmain()\n", encoding="utf-8"
    )
    env = {k: v for k, v in os.environ.items() if k.upper() != "PYTHONSAFEPATH"}
    env["PYTHONPATH"] = str(package.parent)
    got = subprocess.run(
        [sys.executable, *_start_lines()[where]], cwd=work, env=env, stdin=subprocess.DEVNULL,
        capture_output=True, text=True, timeout=60, check=False,
    )  # fmt: skip
    assert got.returncode == 0, got.stderr
    assert log.read_text(encoding="utf-8") == "False", "the planted webbrowser.py was imported"
