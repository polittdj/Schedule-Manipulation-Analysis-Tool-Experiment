"""Where the tool takes a program from: only a folder named by an ABSOLUTE path (ADR-0561).

Every program the tool's own code runs by name — ``ollama``, ``nvidia-smi``, ``pkill``,
``sysctl``, ``vm_stat``, ``taskkill``, ``powershell``, and LODESTAR's ``py``, ``pwsh`` and ``gio`` —
is found here. (The Java converter's lookup is ADR-0556's own, in ``importers/mpp_mpxj.py``; the
standard library's ``webbrowser`` keeps its own lookup — ADR-0561, "Deliberately NOT done".)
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

Python 3.10-compatible on purpose: LODESTAR (``lodestar/LODESTAR.pyz``) carries this module and
promises 3.10 (ADR-0548).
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
    ``os.confstr("CS_PATH")``, else ``os.defpath``."""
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


def absolute_path_env(extra: Mapping[str, str] | None = None) -> dict[str, str]:
    """The environment for a program the tool starts: the tool's own, with ``extra`` on top, and
    ``PATH`` holding only the folders it names by an absolute path, in order — so the started
    program's own lookups (a ``#!/usr/bin/env sh`` wrapper's ``sh``) never reach the working
    folder either. With no absolute folder in ``PATH`` (or no ``PATH``), the system's default
    search path's absolute folders stand in; an empty ``PATH`` is never handed on (``subprocess``
    and ``execvp`` read it as the working folder)."""
    env = dict(os.environ)  # on Windows its keys are upper-case already: "PATH" is the one
    env.update(extra or {})
    folders = [f for f in env.get("PATH", "").split(os.pathsep) if f and absolute_here(f)]
    if not folders:
        folders = [f for f in _default_path().split(os.pathsep) if f and absolute_here(f)]
    if folders:
        env["PATH"] = os.pathsep.join(folders)
    else:
        env.pop("PATH", None)
    return env
