"""Where the tool takes a program from: only a folder named by an ABSOLUTE path (ADR-0561).

Every program POLARIS's own code runs by name — ``ollama``, ``nvidia-smi``, ``pkill``,
``sysctl``, ``vm_stat``, ``taskkill``, ``powershell`` — is found here. (The Java converter's lookup
is ADR-0556's own, in ``importers/mpp_mpxj.py``; LODESTAR's ``py``, ``pwsh``, ``gio`` and
``xdg-open`` are found by the same rule in ``lodestar/mpp_bridge.py``. The standard library's
``webbrowser`` keeps its own lookup, by bare name: :func:`clean_own_path` is what keeps it out of
the working folder — ADR-0561, "The operator's decision of 2026-12-30".)
The standard library's lookups read the folder the tool was started in: on POSIX ``shutil.which``
and ``subprocess`` both walk ``PATH`` as written, so a ``.``, an EMPTY entry (POSIX reads it as the
working folder) or a relative folder hands them a program planted in whatever folder the tool was
started from — a download folder, an extracted archive; and ``subprocess`` reads ``PATH=""`` itself
as the working folder. Measured on ``main`` @ ``5b907599`` (ADR-0561): a stand-in ``ollama``,
``nvidia-smi``, ``pkill``, ``sysctl``, ``vm_stat`` and ``gio`` planted in the working folder were
each found and RUN by the tool's own code wherever ``PATH`` named the working folder before any
folder holding the real program, and the planted ``nvidia-smi``'s GPU name reached the system
read-out.

The rule is ADR-0556's (the product's Java lookup), written once for every other program:

* :func:`absolute_here` — ``Path(place).is_absolute()`` in the running platform's own flavour; pure,
  the file system is never asked.
* **POSIX** (:func:`find_program`): ``PATH`` is walked here, and only its absolute folders are
  asked, each for its own program (``shutil.which(os.path.join(folder, name))``), in ``PATH``'s
  order — a relative folder before an absolute one hides nothing. An unset ``PATH`` is read as
  ``shutil.which`` reads it (its source, Python 3.11 and 3.13): ``os.confstr("CS_PATH")`` first,
  ``os.defpath`` where the system has none. ``PATH=""`` finds nothing, as there.
* **Windows**: the standard library's lookup is kept (it reads ``PATHEXT``, and asking a folder
  directly does that differently from one Python version to the next), and an answer that is not
  an absolute path is never used. There the standard library LOOKS in the working folder before
  ``PATH``, and stops at the first answer — so a program of that name in the working folder, or in
  a folder ``PATH`` names by a relative path, is not run, but it hides the real one from the lookup.
  For Windows' own ``taskkill`` and ``powershell`` (which a bare name used to reach through
  ``CreateProcess``'s search of the system folder), ``%SystemRoot%\\System32`` is asked next, when
  ``SystemRoot`` is absolute. UNVERIFIED by execution — no Windows host; simulated by the tests.

What the rule does NOT judge: a folder ``PATH`` names by an absolute path is trusted, whatever it
is — including the working folder itself, named in full. The rule is about where a NAME is read
from, not who owns the folder.

The programs the tool starts inherit its environment, so :func:`absolute_path_env` hands them a
``PATH`` holding only its absolute folders: measured, a real ``gio`` that was a ``#!/usr/bin/env
sh`` wrapper made ``env`` run a ``sh`` planted in the working folder when the tool's own ``PATH``
began with ``.``.

Since 2026-12-30 POLARIS also cleans its OWN ``PATH`` once, at startup (:func:`clean_own_path`), so
that every library it calls follows the rule too. What the operator wrote is remembered
(:func:`path_as_written`): the upload page names the folders passed over, and that reads ``PATH``
long after the clean-up.
"""

from __future__ import annotations

import os
import shutil
from collections.abc import Mapping
from pathlib import Path

#: Windows, where the standard library's own program lookup is kept (:func:`find_program`).
_WINDOWS = os.name == "nt"

#: Windows' own programs the tool runs, under ``%SystemRoot%\System32`` — asked when the standard
#: library's answer is unusable, as ``CreateProcess`` asked the system folder for a bare name.
_WINDOWS_SYSTEM_PROGRAMS: dict[str, tuple[str, ...]] = {
    "taskkill": ("taskkill.exe",),
    "powershell": ("WindowsPowerShell", "v1.0", "powershell.exe"),
}


def absolute_here(place: str | os.PathLike[str]) -> bool:
    """Whether ``place`` is an ABSOLUTE path on the platform this runs on — the only kind of
    folder (or answer) a program is taken from. Anything else is read from the folder the tool
    was started in. Pure: the file system is never asked."""
    return Path(place).is_absolute()


def _default_path() -> str:
    """The system's default search path, as ``shutil.which`` reads it for an unset ``PATH``:
    ``os.confstr("CS_PATH")``, else ``os.defpath``. On Windows, Windows' own two folders:
    ``os.defpath`` there is ``.;C:\\bin`` — the working folder, and a folder that any signed-in user
    of a default Windows may create."""
    if _WINDOWS:
        root = os.environ.get("SYSTEMROOT") or ""
        root = root if absolute_here(root) else r"C:\Windows"
        return os.pathsep.join((os.path.join(root, "System32"), root))
    try:
        path = os.confstr("CS_PATH")
    except (AttributeError, ValueError):
        path = os.defpath
    return path or ""


def _search_path() -> str:
    """``PATH`` as ``shutil.which`` reads it: the environment's own, else the system's default.
    ``PATH=""`` stays empty: it names no folder."""
    path = os.environ.get("PATH")
    return _default_path() if path is None else path


def _windows_system_program(name: str) -> str | None:
    """``name`` under ``%SystemRoot%\\System32``, for the programs Windows itself ships."""
    parts = _WINDOWS_SYSTEM_PROGRAMS.get(name)
    root = os.environ.get("SYSTEMROOT")  # Windows reads its environment without case
    if parts is None or not root or not absolute_here(root):
        return None
    candidate = os.path.join(root, "System32", *parts)
    return candidate if os.path.isfile(candidate) else None


def find_program(name: str) -> str | None:
    """The program ``name`` from a folder ``PATH`` names by an absolute path, else ``None``.

    On POSIX each absolute folder of ``PATH`` is asked for its own ``name``, in ``PATH``'s
    order; ``.``, an empty entry and a relative folder are never asked. On Windows the standard
    library's lookup answers, and an answer that is not an absolute path is refused; Windows' own
    ``taskkill`` / ``powershell`` are then looked for in ``%SystemRoot%\\System32``."""
    if _WINDOWS:
        found = shutil.which(name)
        if found and absolute_here(found):
            return found
        return _windows_system_program(name)
    for folder in _search_path().split(os.pathsep):
        if absolute_here(folder):
            found = shutil.which(os.path.join(folder, name))
            if found:
                return found
    return None


def require_program(name: str) -> str:
    """:func:`find_program`, for a caller that runs the program at once: the path, or
    ``FileNotFoundError`` — what ``subprocess`` raised when it could not find a bare name, so a
    caller's handling of a missing program is unchanged."""
    found = find_program(name)
    if found is None:
        raise FileNotFoundError(
            f"{name}: not found in any folder PATH names by a full path (ADR-0561)"
        )
    return found


def _absolute_folders(path: str) -> list[str]:
    """The folders ``path`` names by an absolute path, in its order."""
    return [f for f in path.split(os.pathsep) if f and absolute_here(f)]


#: ``PATH`` as it was written (``None``: not set), and what :func:`clean_own_path` made of it.
_path_written: tuple[str | None, str] | None = None


def clean_own_path() -> None:
    """Rewrite this process's own ``PATH`` to the folders it names by an absolute path, in order.

    Called once, first thing in ``launcher.main()`` — before any thread, and before the standard
    library's ``webbrowser`` looks a browser up by bare name (measured on ``main`` @ ``d20db743``:
    with ``PATH=.:/usr/bin:/bin`` one start ran five planted programs). ``PATH`` is never left
    empty: ``subprocess`` and the shell read ``""`` as the working folder. With no absolute folder
    in it, or no ``PATH``, the system's default search path stands in — so a program there, the
    system's own Java included, is found where ``PATH=""`` found none."""
    global _path_written
    written = os.environ.get("PATH")
    folders = (
        _absolute_folders(written or "")
        or _absolute_folders(_default_path())
        or _absolute_folders(os.defpath)
    )
    cleaned = os.pathsep.join(folders)
    if cleaned != written:  # else nothing to clean — and what an earlier call cleaned is kept
        os.environ["PATH"] = cleaned
        _path_written = (written, cleaned)


def path_as_written() -> str | None:
    """``PATH`` as it was before :func:`clean_own_path` — while ``PATH`` is still what that made of
    it; changed since, it is ``PATH`` itself. For a notice that names what was passed over."""
    now = os.environ.get("PATH")
    return _path_written[0] if _path_written is not None and now == _path_written[1] else now


def absolute_path_env(extra: Mapping[str, str] | None = None) -> dict[str, str]:
    """The environment for a program the tool starts: the tool's own, with ``extra`` on top, and
    ``PATH`` holding only the folders it names by an absolute path, in order — so the started
    program's own lookups (a ``#!/usr/bin/env sh`` wrapper's ``sh``) never reach the working
    folder either. With no absolute folder in ``PATH`` (or no ``PATH``), the system's default
    search path's absolute folders stand in; an empty ``PATH`` is never handed on (``subprocess``
    and ``execvp`` read it as the working folder)."""
    env = dict(os.environ)  # on Windows its keys are upper-case already: "PATH" is the one
    env.update(extra or {})
    folders = _absolute_folders(env.get("PATH", "")) or _absolute_folders(_default_path())
    if folders:
        env["PATH"] = os.pathsep.join(folders)
    else:
        env.pop("PATH", None)
    return env
