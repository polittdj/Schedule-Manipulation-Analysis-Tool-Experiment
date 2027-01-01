"""Native MS Project ``.mpp`` ingestion via the vendored MPXJ runner.

Native ``.mpp`` is a binary OLE format with no pure-Python reader, so this importer
shells out to the vendored MPXJ converter (``tools/mpxj``): a tiny Java program,
``MpxjToMspdi <input> <output>``, reads the ``.mpp`` with MPXJ's universal reader and
writes **MSPDI XML**, which the pure-Python :func:`parse_mspdi_text` (M3) then parses
into the model. The JVM runs **out-of-process** (no in-process JPype), keeping the
Python side clean and the conversion deterministic per input.

Everything runs locally — a ``java -cp`` subprocess on a local file, no network — so
Law 1 (data sovereignty) holds. A missing JRE, a missing runner, an unreadable file, or an
MPXJ failure all raise :class:`ImporterError`.

**Where the converter is looked for (ADR-0550).** ``SF_MPXJ_HOME`` if set; otherwise only the
documented layouts — a repository checkout's ``tools/mpxj``, or ``tools/mpxj`` beside the
installer's ``venv`` (ADR-0193). Never an arbitrary enclosing folder: a converter is a program
run as the operator with the schedule in hand, and a folder any user may create (``C:\\tools`` on
default Windows, ``/tmp/tools``) must not be able to supply one. On POSIX a converter that another
user could change is refused by name — judged as the kernel decides who may write (owner, mode,
the owner's user-private group, POSIX access-control lists), at the REAL path of every file the
JVM may load (``classes`` and everything under it, every ``*.jar`` of ``lib`` in any case) and of
every folder above each — and so is the Java runtime that runs it (the program at its real path
with every folder above it; that real path is what runs, so a link changed after the judgment cannot
change the program), as LODESTAR's bridge judges its own (ADR-0550's amendment, C5).

**One path each, judged and run.** :func:`probe_mpp_capability` reads the converter folder and the
Java ONCE — absolute, as written (a ``..`` is not read through the link before it, as LODESTAR's
bridge reads it) — and those strings are what is judged and what every argv carries, so a change
of working folder changes neither. The Java is resolved to its REAL path before it is judged, and
that real path is what runs: a link repointed after the judgment cannot change the program. The
converter's class path keeps the folder's links as written — the kernel follows them when the JVM
starts — so every link met on the way is judged (C6): only the operator or root could repoint one.
Refused by name: a converter folder whose path holds ``os.pathsep`` (Java's class path would split
it, the part before it an entry never judged), a converter whose ``lib`` holds no ``.jar`` file (the
class path would load whatever appears there later), an ``SF_JAVA`` that is not a file — a pin is
the answer, never passed over for another Java — and a relative pin whose working folder cannot be
read (gone: it names nothing that can be judged). Each was measured before: unjudged code running
(D6, D7, D8, D9, D15), a silent fallback (D3), an ``OSError`` escaping ``parse_mpp`` (R10).

**Where a Java is looked for (ADR-0556).** Only in folders named by an ABSOLUTE path on the platform
this runs on. ``JAVA_HOME``, each folder of ``PATH`` (on POSIX — on Windows the standard library's
own ``PATH`` lookup is kept, and only an answer that is not absolute is refused), the portable
``tools/jre``, the ``LOCALAPPDATA`` folders and the machine-wide install folders all pass one gate
(:func:`_absolute_here`); anything else would be read from the folder the tool was started in — a
downloads folder, an extracted archive. Measured before: on POSIX each of the seven Windows install
folders is ONE relative file name (a backslash is no separator there), and a ``java.exe`` planted
under a folder so named was found, judged as the operator's own and RUN at the conversion; a
relative ``JAVA_HOME``, ``LOCALAPPDATA`` or folder of ``PATH`` did the same. A relative setting is
passed over like a ``JAVA_HOME`` that holds no Java, and named when no Java is found. A PIN
(``SF_JAVA``, ``SF_MPXJ_HOME``) is not a search: the operator names it, and it is read once, as
written.

**Where the JVM writes (ADR-0550).** MPXJ copies its input into ``java.io.tmpdir`` and leaves that
copy behind when it refuses a file or is killed (measured: a byte-for-byte copy of the schedule in
the system temp folder). Every JVM therefore gets a private directory as ``java.io.tmpdir`` and as
its working directory (where a crashing JVM writes its log), and the directory is removed when the
conversion (one-shot) or the ingest (batch) ends. ``_JAVA_OPTIONS`` outranks the command line, so
one that sets ``java.io.tmpdir`` turns native ``.mpp`` conversion off rather than defeat this.
"""

from __future__ import annotations

import contextlib
import contextvars
import errno
import logging
import os
import queue
import re
import shutil
import stat
import struct
import subprocess  # nosec B404  # used only to run the vendored MPXJ converter (no shell)
import tempfile
import threading
from collections.abc import Iterator
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path

from schedule_forensics.importers.msp_views import parse_views_json_text
from schedule_forensics.importers.mspdi import decode_mspdi_bytes, parse_mspdi_text
from schedule_forensics.model import Schedule
from schedule_forensics.model.source_values import ImporterError
from schedule_forensics.program_lookup import path_as_written

logger = logging.getLogger("schedule_forensics.importers.mpp_mpxj")

#: Hard cap on the MPXJ conversion (seconds) so a hung JVM can't stall the tool.
_CONVERT_TIMEOUT_S = 300

#: Cap on the persistent-JVM boot (seconds): classpath load + reader thread reaching READY.
_STARTUP_TIMEOUT_S = 60

#: Every server status line carries this prefix, so stray JVM/MPXJ logging on stdout (e.g. a Log4j
#: "could not find a logging provider" line) is ignored and never mis-read as a conversion status.
_MPXJ_TAG = "@@SF@@ "

#: Windows-only ``CREATE_NO_WINDOW`` (0 / no-op on POSIX). The desktop app runs **windowless**
#: (``pythonw.exe``, no console); spawning a console child (``java.exe``) from it would flash a
#: console window and — with an inherited/invalid console stdin handle — can **hang** the
#: conversion (the operator saw ``.mpp`` loads "spin forever"). Pairing this with
#: ``stdin=subprocess.DEVNULL`` makes the JVM headless and un-blockable on stdin.
_NO_WINDOW = getattr(subprocess, "CREATE_NO_WINDOW", 0)

#: Standard Windows JDK/JRE install roots — Windows installers often do NOT update PATH,
#: and a desktop shortcut won't see PATH changes until the next login anyway, so we look
#: in the well-known places ourselves (each contains versioned dirs like ``jdk-21.0.4+7``).
_WINDOWS_JAVA_ROOTS = (
    Path(r"C:\Program Files\Eclipse Adoptium"),
    Path(r"C:\Program Files\Microsoft"),
    Path(r"C:\Program Files\Java"),
    Path(r"C:\Program Files\Amazon Corretto"),
    Path(r"C:\Program Files\Zulu"),
    Path(r"C:\Program Files (x86)\Eclipse Adoptium"),
    Path(r"C:\Program Files (x86)\Java"),
)

#: Standard POSIX JVM locations (Linux distro packages, macOS bundles).
_POSIX_JAVA_GLOBS = (
    "usr/lib/jvm/*/bin/java",
    "Library/Java/JavaVirtualMachines/*/Contents/Home/bin/java",
)


#: Where the POSIX scans start. Absolute on POSIX only: on Windows ``/`` is the root of whatever
#: drive the working folder is on, so there it is never looked in (ADR-0556).
_POSIX_ROOT = Path("/")

#: Windows, where the std-lib's own program lookup differs (:func:`_java_on_path`).
_WINDOWS = os.name == "nt"


def _absolute_here(place: str | os.PathLike[str]) -> bool:
    """Whether ``place`` is an ABSOLUTE path on the platform this runs on (ADR-0556) — the only
    kind of folder the Java lookup looks in (on Windows, ``PATH``'s own lookup aside:
    :func:`_java_on_path`). Anything else is read from the folder the tool was
    started in, which is no place to take a program from: a download or an extracted archive
    fills it. That is every one of :data:`_WINDOWS_JAVA_ROOTS` on POSIX — a backslash is no
    separator there, so ``C:\\Program Files\\Java`` is ONE relative file name (measured: a
    ``java.exe`` planted under a folder so named, in the working folder, was found, judged as the
    operator's own and RUN with the schedule in hand) — and a relative ``JAVA_HOME``,
    ``LOCALAPPDATA`` or folder of ``PATH`` anywhere; on Windows it is :data:`_POSIX_ROOT` too, and
    any path with no drive. Pure: the file system is never asked."""
    return Path(place).is_absolute()


def _java_on_path() -> str | None:
    """``java`` from ``PATH`` — looked for only in the folders ``PATH`` names by an absolute path
    (ADR-0556). A relative folder, ``.`` and an EMPTY entry (which POSIX reads as the working
    folder) are never asked: measured, each handed the lookup a ``java`` planted in the folder
    the tool was started in, ahead of the real one. Each absolute folder is asked for its own
    ``java`` directly, in ``PATH``'s order, so a relative folder before it hides nothing. An unset
    ``PATH`` is the system's default one, read as ``shutil.which`` reads it (its source, 3.11
    and 3.13): ``os.confstr("CS_PATH")`` first, ``os.defpath`` where the system has none.

    On Windows the lookup is left as it was — it reads ``PATHEXT``, and asking a folder directly
    does that differently from one Python version to the next — and there the std-lib looks in
    the working folder BEFORE ``PATH`` (read in its source, and executed on Windows Server 2025
    with 3.11 and 3.13: ADR-0556). So an answer that is not an absolute path is never used: nothing
    is run from the working folder, though on Windows it is still looked in, and a ``java`` there
    hides ``PATH``'s own from this step (the install folders are still scanned)."""
    if _WINDOWS:
        found = shutil.which("java")
        return found if found and _absolute_here(found) else None
    path = os.environ.get("PATH")
    if path is None:
        try:
            path = os.confstr("CS_PATH")
        except (AttributeError, ValueError):
            path = os.defpath
    for folder in (path or "").split(os.pathsep):
        if _absolute_here(folder):
            found = shutil.which(os.path.join(folder, "java"))
            if found:
                return found
    return None


def _java_version_key(java_path: Path) -> tuple[int, ...]:
    """Sort key from the install dir name (e.g. ``jdk-21.0.4+7`` → (21, 0, 4, 7))."""
    install_dir = java_path.parent.parent  # <install>/bin/java -> <install>
    numbers = re.findall(r"\d+", install_dir.name)
    return tuple(int(n) for n in numbers) or (0,)


def _portable_jre_dir() -> Path:
    """The repo-local drop-in JRE folder (``tools/jre``) — for machines without admin rights.

    Extracting a portable JRE zip (e.g. Adoptium's ``OpenJDK21U-jre_*_windows_*.zip``) into
    this folder needs no installer and no elevation; the tool finds it with no configuration.
    """
    return Path(__file__).resolve().parents[3] / "tools" / "jre"


def _find_java() -> str | None:
    """Locate a ``java`` executable — explicit pins first, then progressively wider scans.

    Order: ``SF_JAVA`` → ``JAVA_HOME`` → PATH → the repo's portable ``tools/jre`` drop-in →
    user-scope installs (``%LOCALAPPDATA%\\Programs``, no admin) → machine-wide install
    folders. The folder scans rescue the common Windows cases where Java exists but is not
    on PATH (installers often skip it; locked-down machines can't install at all). Newest
    version wins among scanned candidates.

    Every folder searched passes :func:`_absolute_here` first (ADR-0556): one that is not an
    absolute path on this platform — a Windows install folder on POSIX, the POSIX root on Windows,
    a relative ``JAVA_HOME``, ``LOCALAPPDATA`` or (on POSIX) folder of ``PATH`` — is never looked
    in, and on Windows an answer of ``PATH``'s own lookup that is not absolute is refused: nothing
    is ever taken from the folder the tool happens to be started in.

    ``SF_JAVA``, when set, IS the answer: it is returned whether or not it is a file, and
    :func:`probe_mpp_capability` refuses it by name when it is not — a pin is never passed over
    for another Java, which would change the program that runs without a word (measured: an
    ``SF_JAVA`` that was not a file fell through to ``JAVA_HOME``). Paths are returned as found;
    the probe reads each one once, as written.
    """
    explicit = os.environ.get("SF_JAVA")
    if explicit:
        return explicit
    java_home = os.environ.get("JAVA_HOME")
    if java_home and _absolute_here(java_home):
        for name in ("java.exe", "java"):
            candidate = Path(java_home) / "bin" / name
            if candidate.is_file():
                return str(candidate)
    on_path = _java_on_path()
    if on_path:
        return on_path
    # repo-local portable JRE: tools/jre/bin/java or tools/jre/<extracted-dir>/bin/java
    portable = _portable_jre_dir()
    portable_hits = [
        p
        for pattern in ("bin/java.exe", "bin/java", "*/bin/java.exe", "*/bin/java")
        if _absolute_here(portable)
        for p in portable.glob(pattern)
        if p.is_file()
    ]
    if portable_hits:
        return str(max(portable_hits, key=_java_version_key))
    candidates: list[Path] = []
    local_appdata = os.environ.get("LOCALAPPDATA")
    user_roots = (
        (
            Path(local_appdata) / "Programs" / "Eclipse Adoptium",
            Path(local_appdata) / "Programs" / "Microsoft",
            Path(local_appdata) / "Programs" / "Java",
        )
        if local_appdata
        else ()
    )
    for root in (*user_roots, *_WINDOWS_JAVA_ROOTS):
        if _absolute_here(root) and root.is_dir():
            candidates.extend(p for p in root.glob("*/bin/java.exe") if p.is_file())
    if _absolute_here(_POSIX_ROOT):
        for pattern in _POSIX_JAVA_GLOBS:
            candidates.extend(p for p in _POSIX_ROOT.glob(pattern) if p.is_file())
    if candidates:
        return str(max(candidates, key=_java_version_key))
    return None


def _installer_root(here: Path) -> Path | None:
    """``<root>`` when this module runs from the installer's ``<root>/venv`` (ADR-0193), else None.

    The installers create ``<root>/venv`` with ``python -m venv`` and copy the converter to
    ``<root>/tools/mpxj``; the module then sits at ``venv/Lib/site-packages/…`` (Windows) or
    ``venv/lib/pythonX.Y/site-packages/…`` (POSIX). Recognised by that shape and the venv's own
    ``pyvenv.cfg`` — never by searching. A filesystem root is never the install root: the
    installers never put one there, and on default Windows any signed-in user may create a folder
    at ``C:\\`` (the brief's premise; UNVERIFIED here — no Windows host).
    """
    site = here.parents[2]
    if site.name != "site-packages":
        return None
    if site.parent.name == "Lib":  # Windows: venv\Lib\site-packages
        venv = site.parent.parent
    elif site.parent.name.startswith("python") and site.parent.parent.name in ("lib", "lib64"):
        venv = site.parent.parent.parent  # POSIX: venv/lib/pythonX.Y/site-packages
    else:
        return None
    if venv.name != "venv" or not (venv / "pyvenv.cfg").is_file():
        return None
    root = venv.parent
    return None if root.parent == root else root


def _documented_homes(here: Path) -> list[Path]:
    """The places the converter may legitimately live, given where this module is (ADR-0550).

    1. A repository checkout (or an editable install of one, which is how CI runs):
       ``<repo>/src/schedule_forensics/importers/`` → ``<repo>/tools/mpxj``, recognised by the
       checkout's ``pyproject.toml``.
    2. The installer's layout (ADR-0193): ``<root>/tools/mpxj`` beside ``<root>/venv``.

    Nothing else — this list replaced a walk up EVERY enclosing folder, which handed the JVM
    whatever ``tools/mpxj`` sat highest when the real converter was missing (measured: a planted
    ``MpxjToMspdi.class`` ran, as the operator, with the schedule's path as its argument).
    """
    homes: list[Path] = []
    if here.parents[2].name == "src" and (here.parents[3] / "pyproject.toml").is_file():
        homes.append(here.parents[3] / "tools" / "mpxj")
    root = _installer_root(here)
    if root is not None:
        homes.append(root / "tools" / "mpxj")
    return homes


def _mpxj_home() -> Path:
    """The converter folder: ``$SF_MPXJ_HOME``, else the first documented place that holds one.

    When no documented place holds one, the first documented place is returned (the installer's
    ``<root>/tools/mpxj`` in a deployed venv), so the not-found error names where it belongs; in a
    layout that is neither a checkout nor the installer's, the historical repo default is named.
    Only a pinned or documented converter is ever USED — :func:`probe_mpp_capability` checks.

    Always absolute. A pin is made so ONCE, here, as written — ``<link>/..`` is not read through
    the link, as LODESTAR's bridge reads it — and that one folder is checked, judged and given to
    the JVM. Before, the pin was kept as given: its existence and its judgment read ``l/..``
    through the link while the class path read it as written (a folder judged, another run —
    measured, D8), and a RELATIVE pin was resolved again at every command build, so a change of
    working folder ran a tree never judged (measured, D15).
    """
    env = os.environ.get("SF_MPXJ_HOME")
    if env:
        return Path(os.path.abspath(env))
    here = Path(__file__).resolve()
    homes = _documented_homes(here)
    for home in homes:
        if (home / "classes" / "MpxjToMspdi.class").is_file():
            return home
    # src/schedule_forensics/importers/mpp_mpxj.py -> parents[3] == repo root.
    return homes[0] if homes else here.parents[3] / "tools" / "mpxj"


def _is_used_where_found(home: Path) -> bool:
    """A converter is used only where the operator put it: pinned, or at a documented place."""
    return bool(os.environ.get("SF_MPXJ_HOME")) or home in _documented_homes(
        Path(__file__).resolve()
    )


#: The two POSIX ACLs Linux keeps as extended attributes (ADR-0550's amendment): a place's own, and
#: — a folder's only — the DEFAULT one it hands to everything made in it later.
_ACCESS_ACL = "system.posix_acl_access"
_DEFAULT_ACL = "system.posix_acl_default"
#: An ACL entry's tags (``linux/posix_acl_xattr.h``) and the write permission.
_ACL_USER_OBJ, _ACL_USER, _ACL_GROUP_OBJ, _ACL_GROUP, _ACL_MASK, _ACL_OTHER = 1, 2, 4, 8, 16, 32
_ACL_TAGS = frozenset({_ACL_USER_OBJ, _ACL_USER, _ACL_GROUP_OBJ, _ACL_GROUP, _ACL_MASK, _ACL_OTHER})
_ACL_WRITE = 2
#: What ``getxattr`` answers when there is no ACL, or the file system keeps none (each name looked
#: up: the module must import on every platform).
_NO_ACL = frozenset(
    getattr(errno, name) for name in ("ENODATA", "ENOTSUP", "EOPNOTSUPP") if hasattr(errno, name)
)


def _private_group(gid: int, uid: int) -> bool:
    """A user-private group (one per user, as ``USERGROUPS_ENAB`` and a ``002`` umask make): the
    user's primary group, named for the user, listing no other member — and the primary group of
    NO OTHER account. A primary group is listed in no member list (``useradd -g op eve`` puts eve
    in op's group without a word in ``/etc/group``), so the password database is read whole (the
    review finding on 741, ADR-0550's amendment). Writing granted to that group is writing granted
    to no one else — the relaxation Debian makes to OpenSSH's own ``StrictModes`` check. Unknown
    names are not vouched for; a directory service that does not enumerate its accounts (SSSD's
    default) is not seen (UNVERIFIED)."""
    import grp  # POSIX-only std-lib modules: imported here, so Windows never needs them
    import pwd

    try:
        user = pwd.getpwuid(uid)
        group = grp.getgrgid(gid)
        accounts = pwd.getpwall()
    except (KeyError, OSError):
        return False
    return (
        user.pw_gid == gid
        and group.gr_name == user.pw_name
        and set(group.gr_mem) <= {user.pw_name}
        and all(account.pw_uid == uid for account in accounts if account.pw_gid == gid)
    )


def _acl(place: Path, attribute: str) -> list[tuple[int, int, int]]:
    """The entries ``(tag, permissions, id)`` of one POSIX ACL of ``place``, as Linux keeps it (an
    extended attribute: version 2, then 8-byte entries, little-endian); ``[]`` when there is none,
    or this platform reads none (macOS ACLs are not read: UNVERIFIED). Raises ``OSError`` when it
    cannot be read or is no such ACL — a place that cannot be vouched for."""
    getxattr = getattr(os, "getxattr", None)  # Linux only
    if getxattr is None:
        return []
    try:
        data = getxattr(place, attribute, follow_symlinks=False)
    except OSError as exc:
        if exc.errno in _NO_ACL:
            return []
        raise
    if len(data) < 4 or (len(data) - 4) % 8 or struct.unpack_from("<I", data)[0] != 2:
        raise OSError(errno.EINVAL, f"{attribute} is not a POSIX ACL")
    entries = [struct.unpack_from("<HHI", data, at) for at in range(4, len(data), 8)]
    if any(tag not in _ACL_TAGS for tag, _bits, _who in entries):
        raise OSError(errno.EINVAL, f"{attribute} is not a POSIX ACL")
    return entries


def _acl_lets_others_write(
    entries: list[tuple[int, int, int]], st: os.stat_result, uid: int
) -> bool:
    """Whether an ACL gives write — through its mask, as the kernel applies it — to anyone but
    ``uid`` and root: a named user, a group (named, or the owning one) that is not ``uid``'s own
    private group, or everyone else. An entry that may only read, or whose write the mask takes
    away, gives none."""
    mask = next((bits for tag, bits, _who in entries if tag == _ACL_MASK), 7)
    for tag, bits, who in entries:
        if tag in (_ACL_USER, _ACL_GROUP_OBJ, _ACL_GROUP):
            bits &= mask
        if not bits & _ACL_WRITE:
            continue
        if tag == _ACL_USER and who not in (uid, 0):
            return True
        if tag == _ACL_GROUP_OBJ and not _private_group(st.st_gid, uid):
            return True
        if tag == _ACL_GROUP and not _private_group(who, uid):
            return True
        if tag == _ACL_OTHER:
            return True
    return False


def _others_can_write(place: Path, st: os.stat_result, uid: int, *, sticky_protects: bool) -> bool:
    """Whether a user other than ``uid`` (or root) could change the file or folder ``place`` —
    which ``st`` describes — as the kernel decides it: its owner always can; then the world, a
    group that is not ``uid``'s own private group, or an entry of its ACL; and, a folder, its
    DEFAULT ACL would let them write what is made in it later. With an ACL the mode's group bits
    are its MASK, so the entries say who may write. A sticky folder (``/tmp``) lets others add
    entries but not replace the ones they do not own, so above the converter it protects what is
    below it (whose own owner is checked in turn); in the converter's own folders it does not — an
    added jar is on the class path (``lib/*``) and an added class shadows MPXJ's. An ACL that
    cannot be read vouches for nothing."""
    if st.st_uid not in (0, uid):
        return True
    if sticky_protects and stat.S_ISDIR(st.st_mode) and st.st_mode & stat.S_ISVTX:
        return False
    if st.st_mode & stat.S_IWOTH:
        return True
    try:
        access = _acl(place, _ACCESS_ACL)
        default = _acl(place, _DEFAULT_ACL) if stat.S_ISDIR(st.st_mode) else []
    except OSError:
        return True
    if access:
        if _acl_lets_others_write(access, st, uid):
            return True
    elif st.st_mode & stat.S_IWGRP and not _private_group(st.st_gid, uid):
        return True
    return _acl_lets_others_write(default, st, uid)


def _mode_of(path: Path) -> str:
    """``drwxrwxrwx``-style permissions for a refusal message, or ``unreadable``."""
    try:
        return stat.filemode(os.stat(path).st_mode)
    except OSError:
        return "unreadable"


def _everything_under(folder: Path) -> list[Path]:
    """Every folder and file under ``folder`` (not ``folder`` itself), a link followed where it
    leads, as the JVM follows it — each real folder entered once, so a link that loops ends the
    walk there. Raises ``OSError`` when a folder's entries cannot be listed: what is in it cannot
    be vouched for."""
    found: list[Path] = []
    entered: set[str] = set()
    pending = [folder]
    while pending:
        current = pending.pop()
        real = os.path.realpath(current)
        if real in entered or not os.path.isdir(real):
            continue
        entered.add(real)
        for name in sorted(os.listdir(real)):  # an OSError here is the caller's: nothing vouched
            child = current / name
            found.append(child)
            pending.append(child)
    return found


def _loaded_from(home: Path) -> list[Path]:
    """Everything the JVM may load code from in a converter folder, as ``-cp classes:lib/*`` reads
    it: ``classes`` and every folder and file under it, ``lib``, and every entry of ``lib`` whose
    name ends in ``.jar`` in ANY case — on Linux ``lib/*`` takes ``.jar`` and ``.JAR``, and a
    FOLDER so named as a folder of classes (both measured, JDK 21) — with everything under it. A
    jar's own manifest ``Class-Path`` is not followed (the vendored jars carry none). Raises
    ``OSError`` when a folder of it cannot be listed."""
    lib = home / "lib"
    loaded = [home / "classes", *_everything_under(home / "classes")]
    if os.path.isdir(lib):
        loaded.append(lib)
        for name in sorted(os.listdir(lib)):
            if name.lower().endswith(".jar"):
                loaded += [lib / name, *_everything_under(lib / name)]
    return loaded


def _holds_a_jar(lib: Path) -> bool:
    """Whether ``lib`` is a folder holding at least one ``.jar`` FILE (its name ending ``.jar`` in
    any case, as :func:`_loaded_from` reads it) — what every complete converter has, and what
    LODESTAR's bridge requires. The class path names ``lib/*`` whatever ``lib`` is when the JVM
    starts, while a ``lib`` that is not a folder when it is judged — a link to nothing yet — is
    left out of the judgment; a folder that appeared there later was loaded unjudged (measured,
    D7). Raises ``OSError`` when ``lib`` cannot be listed."""
    return os.path.isdir(lib) and any(
        name.lower().endswith(".jar") and os.path.isfile(lib / name) for name in os.listdir(lib)
    )


def _changeable_by_others(home: Path) -> Path | None:
    """POSIX: the first place another user could change — the converter folder, anything the JVM
    may load from it (:func:`_loaded_from`), or a folder above any of them (which would let them
    swap it out) — each judged at its REAL path, a link followed to what it names, as the JVM
    follows it. ``None`` when there is none, and always off POSIX: there the mode bits do not say
    who may write, and Windows ACLs are not read (UNVERIFIED on Windows; the documented layouts
    are the defence there). A place that cannot be examined is returned (it cannot be vouched
    for); a folder of the class path that cannot be LISTED raises ``OSError`` for the caller to
    name. ADR-0550's amendment: this is the judgment LODESTAR's bridge makes (pull request 738)."""
    if os.name != "posix":
        return None
    return _first_changeable((home, *_loaded_from(home)))


#: The most links followed while resolving one path — the kernel's own limit (``MAXSYMLINKS``).
_MAX_LINKS = 40


def _links_on_the_way(path: Path) -> list[Path]:
    """Every symbolic link met while resolving ``path`` as the kernel does — component by component,
    each link's target resolved in its turn — in the order met. Each sits in a folder whose writer
    could replace it and so change what ``path`` names, whatever its final real path is (ADR-0550's
    amendment, C6: ``lib/a.jar -> /srv/l/a.jar``, ``/srv`` world-writable, ``l`` a link to the
    operator's own folder). Raises ``OSError`` past :data:`_MAX_LINKS` links (a loop)."""
    links: list[Path] = []
    pending = list(Path(os.path.abspath(path)).parts)
    resolved = Path(pending.pop(0))  # the root
    while pending:
        part = pending.pop(0)
        if part == "..":
            resolved = resolved.parent  # physical: every link before it is already expanded
            continue
        here = resolved / part
        if not os.path.islink(here):
            resolved = here
            continue
        links.append(here)
        if len(links) > _MAX_LINKS:
            raise OSError(errno.ELOOP, "too many levels of symbolic links", str(path))
        target = Path(os.readlink(here))
        if target.is_absolute():
            resolved = Path(target.parts[0])
            pending[:0] = list(target.parts[1:])
        else:
            pending[:0] = list(target.parts)
    return links


def _first_changeable(targets: tuple[Path, ...]) -> Path | None:
    """POSIX: the first place another user could change among ``targets`` — every link met on the
    way to each (its owner, then its folder with every folder above it, C6), then the target at its
    REAL path (a link followed to what it names) and every folder above that — or ``None``. A place
    that cannot be examined is returned: it cannot be vouched for."""
    uid = os.geteuid()
    judged: set[tuple[str, bool]] = set()
    for target in targets:
        try:
            links = _links_on_the_way(target)
        except OSError:
            return Path(os.path.abspath(target))  # a loop: what it names cannot be vouched for
        for link in links:
            try:
                owner = os.lstat(link).st_uid
            except OSError:
                return link
            if owner not in (0, uid):  # its owner may replace it — in a sticky folder too
                return link
            for place in (link.parent, *link.parent.parents):  # a link's own mode means nothing
                if (str(place), True) in judged:
                    continue
                judged.add((str(place), True))
                try:
                    st = os.lstat(place)
                except OSError:
                    return place
                if _others_can_write(place, st, uid, sticky_protects=True):
                    return place
        real = Path(os.path.realpath(target))
        for place, above in ((real, False), *((up, True) for up in real.parents)):
            if (str(place), above) in judged:
                continue
            judged.add((str(place), above))
            try:
                st = os.lstat(place)
            except OSError:
                return place  # a place that cannot be examined cannot be vouched for
            if _others_can_write(place, st, uid, sticky_protects=above):
                return place
    return None


def _java_changeable_by_others(named: str, real: str) -> Path | None:
    """POSIX: the first place another user could change in the Java runtime the probe will run —
    every link met on the way to ``named`` (the path the lookup found, made absolute as written:
    whoever could repoint one of them would choose which program ``real`` is — C6), then
    ``real``, the program's REAL path, resolved BEFORE this judgment and the very string that runs,
    with every folder above it (ADR-0550's amendment, C5: the program that runs with the schedule
    in hand is judged as the converter is, and as LODESTAR's bridge judges its own Java, ruling
    G16 — which judges ``real`` alone; the product judges the links to it too, refusing more).
    ``None`` when there is none, and always off POSIX."""
    if os.name != "posix":
        return None
    return _first_changeable((Path(named), Path(real)))


# --- the .mpp capability probe (ADR-0293) -------------------------------------------------------
#
# "Can THIS machine ingest a native .mpp?" is a property of the machine, not of the file — the
# answer is the same for every file in an ingest. It used to be re-derived per file, and only
# AFTER the caller had already written the file's bytes to a temp path, so a folder of .mpp on a
# machine with no JRE wrote (and immediately discarded) every megabyte before failing on each one.
# The probe answers it ONCE per ingest, ahead of the I/O, without changing what any caller reports.

#: The JRE-missing message, verbatim (it is what the operator sees, and it names the exact fix).
_NO_JAVA_REASON = (
    "Java runtime not found (checked SF_JAVA, JAVA_HOME, PATH, tools/jre, and the "
    "standard install folders) — native .mpp needs a JRE/JDK 17+. No admin rights? "
    "Extract a portable JDK/JRE zip (adoptium.net or aka.ms/download-jdk) into "
    "%LOCALAPPDATA%\\Programs\\Microsoft (scanned automatically) or the tool's "
    "tools/jre folder and restart — no PATH change needed. Otherwise install with "
    "'winget install EclipseAdoptium.Temurin.21.JRE', or set JAVA_HOME."
)


def _passed_over() -> list[str]:
    """The settings of the Java lookup that name a folder by a path that is NOT absolute on this
    platform, each as written (ADR-0556): ``JAVA_HOME``, folders of ``PATH`` (an empty entry means
    the working folder), ``LOCALAPPDATA``. The lookup passed each over: none is looked in, except
    that on Windows the standard library's own lookup still looks in the working folder first —
    a Java found there is not used (:func:`_java_on_path`). ``PATH`` is read as the operator wrote
    it: the tool cleans its own at startup, which leaves nothing to name (ADR-0561)."""
    named: list[str] = []
    java_home = os.environ.get("JAVA_HOME")
    if java_home and not _absolute_here(java_home):
        named.append(f"JAVA_HOME ({java_home})")
    path = path_as_written()
    folders = dict.fromkeys(
        folder or "an empty entry"
        for folder in (path or "").split(os.pathsep)
        if not _absolute_here(folder)
    )
    if path and folders:
        named.append(f"PATH ({', '.join(folders)})")
    local_appdata = os.environ.get("LOCALAPPDATA")
    if local_appdata and not _absolute_here(local_appdata):
        named.append(f"LOCALAPPDATA ({local_appdata})")
    return named


def _no_java_reason() -> str:
    """:data:`_NO_JAVA_REASON`, verbatim — followed, when a setting was passed over because it
    names a folder by a relative path (:func:`_passed_over`), by which, and the one thing to
    do. Without it the text would say ``JAVA_HOME`` and ``PATH`` were checked when a folder they
    name was, by design, passed over (ADR-0556)."""
    passed_over = _passed_over()
    if not passed_over:
        return _NO_JAVA_REASON
    return (
        f"{_NO_JAVA_REASON} Passed over: {'; '.join(passed_over)} — each names a folder by a "
        "path that is not a full path on this system, which would be read from whatever folder "
        "the tool was started in. Give the full path."
    )


@dataclass(frozen=True)
class MppCapability:
    """Whether native ``.mpp`` ingestion works here, and — when it doesn't — the reason to show.

    ``reason`` is empty exactly when the capability is available, and otherwise carries the same
    operator-facing text the conversion path has always raised, so a caller can fail early with an
    identical message instead of discovering the problem after the work is done.

    When it is available, ``mpxj_home`` and ``java`` are the ONE path each that
    :func:`probe_mpp_capability` judged — absolute, and for the Java its real path on POSIX — and
    every argv is built from them as they are: the product never resolves them again (the kernel
    follows the converter folder's links, each one judged, when the JVM starts).
    """

    mpxj_home: Path
    java: str | None
    reason: str

    @property
    def available(self) -> bool:
        return not self.reason


#: ADR-0550: ``_JAVA_OPTIONS`` is read AFTER the command line (measured on OpenJDK 21:
#: ``JAVA_TOOL_OPTIONS`` and ``JDK_JAVA_OPTIONS`` lose to ``-Djava.io.tmpdir``, ``_JAVA_OPTIONS``
#: beats it), so a ``java.io.tmpdir`` there would put MPXJ's copy of the schedule back outside the
#: private folder. Refused rather than silently defeated.
_JAVA_OPTIONS_TMPDIR_REASON = (
    "native .mpp conversion is off: the _JAVA_OPTIONS environment variable sets java.io.tmpdir, "
    "which outranks the private folder this tool gives the converter, so a working copy of the "
    "schedule would be written — and on a refused file left — outside it. Remove java.io.tmpdir "
    "from _JAVA_OPTIONS and start the tool again."
)


def _relative_pin_reason(subject: str, written: str, variable: str, exc: OSError) -> str:
    """Why a path named relative to the working folder is not used when that folder cannot be read
    — deleted under the running tool, ``os.getcwd()`` fails (measured, R10: the ``OSError``
    escaped ``parse_mpp`` and the upload row said only "[Errno 2]"): it names nothing that can be
    judged. ``subject`` is how the refusal opens (the converter's, or the Java's)."""
    return (
        f"{subject} at {written} is not used: it is named relative to the working folder, which "
        f"cannot be read ({exc.strerror or type(exc).__name__}), so it cannot be judged. Set "
        f"{variable} to an absolute path."
    )


def _not_a_file_reason(named: str) -> str:
    """Why the Java the lookup named is not used when ``named`` is no file: an ``SF_JAVA`` that
    is not a file is refused by name, never passed over for another Java (D3). Any other path
    gets here when, read as written, it is no file — a ``..`` after a link, which the probe does
    not read through the link, or a file gone since the lookup. (A file that is no program is not
    caught here: it fails to start, and the conversion says so.)"""
    if os.environ.get("SF_JAVA"):
        return (
            f"the Java runtime at {named} is not used: it is not a file. SF_JAVA names it, and the "
            "Java SF_JAVA names is the one used — never passed over for another — so set SF_JAVA "
            "to the java program itself, or remove it."
        )
    return (
        f"the Java runtime at {named} is not used: it is not a file (a path is read as written, "
        "so a '..' after a link is not read through the link). Set SF_JAVA to the java program "
        "to use."
    )


def probe_mpp_capability() -> MppCapability:
    """Locate the vendored MPXJ runner and a JRE, once.

    The runner is checked **before** the JRE, preserving the order the conversion path has always
    reported: a deployment missing ``tools/mpxj`` names that, not a JRE it never got far enough to
    need. ADR-0550 adds two runner refusals (a converter outside the documented layouts; on POSIX
    one another user could change) and one JRE-environment refusal (``_JAVA_OPTIONS`` naming
    ``java.io.tmpdir``), each in the same order: runner first. Its amendment (C5) adds a Java
    another user could change, refused by name; on POSIX the capability carries the Java's REAL
    path, so what runs is what was judged.

    One path each: the converter folder is absolute (a pin made so once, as written,
    :func:`_mpxj_home`), and the Java the lookup found is read once, as written, and resolved to
    its REAL path BEFORE it is judged — the strings judged are the strings every argv carries.
    Refused by name before the judgment: a relative pin whose working folder cannot be read, a
    converter folder whose path holds ``os.pathsep`` and one whose ``lib`` holds no ``.jar`` file;
    before the Java's, an ``SF_JAVA`` that is not a file.
    """
    try:
        home = _mpxj_home()
    except OSError as exc:  # a RELATIVE pin, and a working folder that is gone (R10, measured)
        written = os.environ.get("SF_MPXJ_HOME", "")  # only a pin is read against that folder
        return MppCapability(
            mpxj_home=Path(written),
            java=None,
            reason=_relative_pin_reason("MPXJ runner", written, "SF_MPXJ_HOME", exc),
        )
    if not (home / "classes" / "MpxjToMspdi.class").is_file():
        return MppCapability(
            mpxj_home=home,
            java=None,
            reason=(
                f"MPXJ runner not found under {home} — run tools/mpxj/setup.sh or set SF_MPXJ_HOME"
            ),
        )
    if not _is_used_where_found(home):
        return MppCapability(
            mpxj_home=home,
            java=None,
            reason=(
                f"MPXJ runner at {home} is not used: it is neither a repository checkout's "
                "tools/mpxj nor tools/mpxj beside the installer's venv, and a converter is a "
                "program run with the schedule in hand. If it is yours, set SF_MPXJ_HOME to it."
            ),
        )
    if os.pathsep in str(home):  # Java would split the class path there (D6, measured)
        return MppCapability(
            mpxj_home=home,
            java=None,
            reason=(
                f"MPXJ runner at {home} is not used: Java's class path cannot name a folder whose "
                f"path contains {os.pathsep!r} — the JVM would split it there, and the part before "
                "it, never judged, would be searched for code too. Move the converter, or set "
                f"SF_MPXJ_HOME to a folder whose path has no {os.pathsep!r}."
            ),
        )
    lib = home / "lib"
    try:
        complete = _holds_a_jar(lib)
        changeable = _changeable_by_others(home) if complete else None
    except OSError as exc:  # a folder of the class path whose entries cannot be listed
        unread = exc.filename or home
        return MppCapability(
            mpxj_home=home,
            java=None,
            reason=(
                f"MPXJ runner at {home} is not used: {unread} cannot be read "
                f"({exc.strerror or type(exc).__name__}), so what is in it cannot be vouched for. "
                "Make it readable by you or set SF_MPXJ_HOME to a converter that is."
            ),
        )
    if not complete:  # the class path would load whatever appears at lib later (D7, measured)
        return MppCapability(
            mpxj_home=home,
            java=None,
            reason=(
                f"MPXJ runner at {home} is not used: it is incomplete — {lib} is not a folder "
                "holding a .jar file, and the class path would load whatever is there when the "
                "JVM starts. Run tools/mpxj/setup.sh or set SF_MPXJ_HOME to a complete converter."
            ),
        )
    if changeable is not None:
        mode = _mode_of(changeable)
        return MppCapability(
            mpxj_home=home,
            java=None,
            reason=(
                f"MPXJ runner at {home} is not used: {changeable} ({mode}) can be changed by "
                "another user, who could then run their own program on the schedule. Make it "
                "yours and writable by you alone (chown; chmod go-w; setfacl -b where an "
                "access-control list grants others write) or set SF_MPXJ_HOME to a converter "
                "that is."
            ),
        )
    java = _find_java()
    if java is None:
        return MppCapability(mpxj_home=home, java=None, reason=_no_java_reason())
    try:
        named = os.path.abspath(java)  # read once, as written: no '..' is left to follow a link
    except OSError as exc:  # a relative path, and a working folder that is gone (R10, measured)
        return MppCapability(
            mpxj_home=home,
            java=None,
            reason=_relative_pin_reason("the Java runtime", java, "SF_JAVA", exc),
        )
    if not os.path.isfile(named):  # an SF_JAVA that is not a file: refused, never passed over
        return MppCapability(mpxj_home=home, java=None, reason=_not_a_file_reason(named))
    # the REAL path FIRST (D9, measured): this string is judged and is the program that runs, so
    # a link repointed after the judgment changes nothing
    real = os.path.realpath(named) if os.name == "posix" else named
    changeable = _java_changeable_by_others(named, real)
    if changeable is not None:
        mode = _mode_of(changeable)
        return MppCapability(
            mpxj_home=home,
            java=None,
            reason=(
                f"the Java runtime at {named} is not used: {changeable} ({mode}) can be changed by "
                "another user, who could then run their own program on the schedule. Make it "
                "yours and writable by you alone (chown; chmod go-w; setfacl -b where an "
                "access-control list grants others write) or set SF_JAVA to a Java that is."
            ),
        )
    if "java.io.tmpdir" in os.environ.get("_JAVA_OPTIONS", ""):
        return MppCapability(mpxj_home=home, java=None, reason=_JAVA_OPTIONS_TMPDIR_REASON)
    return MppCapability(mpxj_home=home, java=real, reason="")


def mpp_capability() -> MppCapability:
    """The capability for the ingest in progress: probed once per :func:`mpxj_batch_session`.

    Scoping the memo to the batch session is what makes it safe to cache at all — a machine that
    gains (or loses) a JRE between two uploads is re-probed on the next one, so there is no stale
    process-wide answer to invalidate. Outside a session the probe simply runs fresh; it costs
    milliseconds (measured on Linux: a median of 4 to 7 ms with the checkout's converter and a
    JDK 21), and the win it buys is the *work it skips*, not its own speed.
    """
    batch = _active_batch.get()
    return batch.capability() if batch is not None else probe_mpp_capability()


def _classpath(mpxj_home: Path) -> str:
    """``<home>/classes`` + ``<home>/lib/*`` from the capability's folder AS IT IS — absolute, and
    the folder :func:`probe_mpp_capability` judged — never resolved again here: it was, at every
    command build, and a relative ``SF_MPXJ_HOME`` then named whatever the working folder of the
    moment held (measured, D15). The JVM runs in its private directory, so it must be absolute."""
    home = str(mpxj_home)
    return os.pathsep.join([os.path.join(home, "classes"), os.path.join(home, "lib", "*")])


def _build_command(
    cap: MppCapability, input_path: Path, output_path: Path, work_dir: Path
) -> list[str]:
    """``java -Djava.io.tmpdir=<work> -cp <classes>:<lib/*> MpxjToMspdi <in> <out>``.

    Every path is absolute, because the JVM's working directory is ``work_dir`` (ADR-0550) — a
    relative one would resolve inside it. The Java and the class path are the capability's own
    strings, absolute and exactly what was judged; the input, the output and ``work_dir`` are made
    absolute here."""
    if cap.java is None:  # pragma: no cover — callers gate on `cap.available` first
        raise ImporterError(cap.reason or _NO_JAVA_REASON)
    return [
        cap.java,
        f"-Djava.io.tmpdir={os.path.abspath(work_dir)}",  # MPXJ's own copy of the input lands here
        "-cp",
        _classpath(cap.mpxj_home),
        "MpxjToMspdi",
        os.path.abspath(input_path),
        os.path.abspath(output_path),
    ]


# --- persistent batch JVM (v4 Feature 2 scale) --------------------------------------------------
#
# A fresh `java` process per .mpp costs ~1s of JVM boot each; a folder of thousands would pay that
# thousands of times. A batch SESSION starts ONE heap-capped JVM (`MpxjToMspdi --server`) and reuses
# it for every .mpp converted inside the session (an ingest), reading "<in>\t<out>" requests and
# tagged status replies over stdin/stdout — still fully OUT of the Python process (no JPype). It is
# an OPTIMISATION ONLY: if the JVM can't start or dies mid-batch, conversion falls back
# transparently to the per-file one-shot path, and the parsed result is identical either way.


class _ServerDown(Exception):
    """The persistent MPXJ JVM is unavailable (never started, timed out, or exited). Internal —
    it triggers a transparent fallback to per-file conversion and is never shown to the operator."""


class _MpxjServer:
    """A long-lived ``MpxjToMspdi --server`` JVM. A daemon reader thread pumps tagged status lines
    into a queue so :meth:`convert` can wait with a timeout (a hung JVM can never block forever).

    ADR-0550: the JVM owns a private directory for the whole session — its ``java.io.tmpdir``
    (where MPXJ copies each input, and leaves the copy when it refuses one) and its working
    directory — removed by :meth:`close` once the JVM has exited. The pipe is bytes: replies are
    decoded as UTF-8 with replacement, so one undecodable byte of library noise can no longer kill
    the reader thread (measured: it did, and the session fell back to one JVM per file), while a
    request whose path UTF-8 cannot carry still fails to encode and falls back as before."""

    def __init__(self, java: str, mpxj_home: Path) -> None:
        self._work = tempfile.TemporaryDirectory(prefix="sf-mpxj-jvm-")
        work = Path(self._work.name)
        try:
            self._proc = subprocess.Popen(  # nosec B603  # fixed argv, shell=False, validated paths
                _server_argv(java, mpxj_home, work),
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=subprocess.DEVNULL,  # JVM/Log4j noise is irrelevant; status comes on stdout
                creationflags=_NO_WINDOW,  # Windows: no console window (0 on POSIX)
                cwd=work,  # a crashing JVM writes its log into its working directory
            )
        except BaseException:
            self._discard_work()
            raise
        self._lock = threading.Lock()
        self._replies: queue.Queue[str | None] = queue.Queue()
        self._reader = threading.Thread(target=self._read_loop, daemon=True)
        self._reader.start()
        if self._await_reply(_STARTUP_TIMEOUT_S) != "READY":
            self.close()
            raise _ServerDown("MPXJ server did not report ready")

    def _read_loop(self) -> None:
        stdout = self._proc.stdout  # never None (constructed with stdout=PIPE), but guard anyway
        try:
            if stdout is not None:
                for raw in stdout:
                    line = raw.decode("utf-8", "replace")  # noise may be in any encoding
                    if line.startswith(_MPXJ_TAG):  # ignore any untagged JVM/library stdout noise
                        self._replies.put(line[len(_MPXJ_TAG) :].strip())
        finally:
            self._replies.put(None)  # stream closed → an EOF sentinel unblocks any waiter

    def _await_reply(self, timeout: float) -> str | None:
        try:
            return self._replies.get(timeout=timeout)
        except queue.Empty:
            return None

    def convert(self, input_path: Path, output_path: Path) -> None:
        """Convert one file through the shared JVM. Raises :class:`_ServerDown` on infrastructure
        trouble (dead/timed-out JVM → the caller falls back) and :class:`ImporterError` on a genuine
        per-file failure (an unreadable file → surfaced, no pointless fallback)."""
        with self._lock:
            if self._proc.poll() is not None or self._proc.stdin is None:
                raise _ServerDown("MPXJ server has exited")
            # absolute: the JVM runs in its private directory. Strict UTF-8 (the server reads its
            # requests as UTF-8): a path it cannot carry is a ValueError → the one-shot fallback.
            request = f"{os.path.abspath(input_path)}\t{os.path.abspath(output_path)}\n"
            try:
                self._proc.stdin.write(request.encode("utf-8"))
                self._proc.stdin.flush()
            except (OSError, ValueError) as exc:
                raise _ServerDown(f"MPXJ server write failed: {exc}") from exc
            reply = self._await_reply(_CONVERT_TIMEOUT_S)
            if reply is None:
                self.close()
                raise _ServerDown("MPXJ server timed out or closed")
            if reply == "OK":
                return
            if reply.startswith("ERR"):
                raise ImporterError(
                    f"MPXJ could not convert {input_path.name}: {reply[3:].strip(' :')}"
                )
            self.close()
            raise _ServerDown(f"MPXJ server protocol error: {reply!r}")

    def close(self) -> None:
        proc = self._proc
        try:
            if proc.poll() is None and proc.stdin is not None:
                with contextlib.suppress(OSError, ValueError):
                    proc.stdin.write(b"__QUIT__\n")
                    proc.stdin.flush()
                try:
                    proc.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    proc.kill()
                    # the private directory can only go once the JVM has let go of its files
                    with contextlib.suppress(subprocess.TimeoutExpired):
                        proc.wait(timeout=5)
        except Exception:  # cleanup must never raise
            with contextlib.suppress(Exception):
                proc.kill()
        finally:
            self._discard_work()

    def _discard_work(self) -> None:
        """Remove the private directory (and any copy MPXJ left in it). Never raises — this runs
        while an ingest is closing — but a directory that survives is logged, not kept quiet."""
        try:
            self._work.cleanup()
        except OSError:
            logger.warning(
                "an MPXJ working folder could not be removed after the batch; it may hold a copy "
                "of a schedule (it is in the system temp folder, named sf-mpxj-jvm-*)"
            )


def _server_argv(java: str, mpxj_home: Path, work_dir: Path) -> list[str]:
    """``java -Xmx<cap> -Djava.io.tmpdir=<work> -cp <classes>:<lib/*> MpxjToMspdi --server`` —
    heap capped (``SF_MPXJ_XMX``, default 1g; a real .mpp of ~10 MB converts comfortably under it)
    so the batch JVM can't run away; every path absolute (the JVM runs in ``work_dir``) — ``java``
    and ``mpxj_home`` are the capability's own, judged, and used as they are."""
    xmx = os.environ.get("SF_MPXJ_XMX", "1g")
    return [
        java,
        f"-Xmx{xmx}",
        f"-Djava.io.tmpdir={os.path.abspath(work_dir)}",  # MPXJ's copy of each input lands here
        "-cp",
        _classpath(mpxj_home),
        "MpxjToMspdi",
        "--server",
    ]


def _try_start_server(cap: MppCapability) -> _MpxjServer | None:
    """Start the batch JVM, or return ``None`` (→ per-file fallback). ``SF_MPXJ_NO_SERVER`` forces
    the fallback (an escape hatch, and how the one-shot tests stay one-shot)."""
    if os.environ.get("SF_MPXJ_NO_SERVER"):
        return None
    if cap.java is None:
        return None
    try:
        return _MpxjServer(cap.java, cap.mpxj_home)
    except (OSError, ValueError, _ServerDown):
        return None


class _LazyBatch:
    """Starts the JVM on the FIRST .mpp actually converted in a session (so a text-only ingest never
    spawns Java), then reuses it. A start failure is remembered so we don't retry per file.

    The session also owns the ingest's :class:`MppCapability` (ADR-0293): the JRE/runner lookup is
    the same answer for every file, so it is probed on first demand and reused for the rest.
    """

    def __init__(self) -> None:
        self._server: _MpxjServer | None = None
        self._tried = False
        self._capability: MppCapability | None = None

    def capability(self) -> MppCapability:
        if self._capability is None:
            self._capability = probe_mpp_capability()
        return self._capability

    def convert(self, input_path: Path, output_path: Path) -> None:
        if self._server is None:
            if self._tried:
                raise _ServerDown("MPXJ server unavailable")
            self._tried = True
            self._server = _try_start_server(self.capability())
            if self._server is None:
                raise _ServerDown("MPXJ server could not start")
        self._server.convert(input_path, output_path)

    def close(self) -> None:
        if self._server is not None:
            self._server.close()
            self._server = None


#: The batch session active on the current call stack, if any (set by :func:`mpxj_batch_session`).
_active_batch: contextvars.ContextVar[_LazyBatch | None] = contextvars.ContextVar(
    "sf_mpxj_batch", default=None
)


@contextmanager
def mpxj_batch_session() -> Iterator[None]:
    """Convert every ``.mpp`` parsed inside this block through ONE heap-capped, out-of-process JVM
    (v4 Feature 2) instead of a fresh ``java`` process per file — one JVM boot for a whole folder
    ingest, not thousands. Transparently falls back to per-file conversion if the persistent JVM
    can't start or dies mid-batch; the parsed result is identical either way. Re-entrant and
    thread-scoped via a ContextVar (the JVM is closed when the block exits)."""
    batch = _LazyBatch()
    token = _active_batch.set(batch)
    try:
        yield
    finally:
        _active_batch.reset(token)
        batch.close()


def _convert_one_shot(
    input_path: Path, output_path: Path, cap: MppCapability, work_dir: Path
) -> None:
    """Convert one file with a fresh ``java`` subprocess (the default path + the batch fallback).

    ``work_dir`` is the caller's private directory: the JVM's ``java.io.tmpdir`` and working
    directory (ADR-0550), removed with everything MPXJ left in it when the caller's block ends.
    Output is decoded with replacement — a byte the locale's codec rejects is a ``?`` in the
    message, never a ``UnicodeDecodeError`` past this function (measured: one was, before)."""
    command = _build_command(cap, input_path, output_path, work_dir)
    try:
        result = subprocess.run(  # nosec B603  # fixed argv, shell=False, validated paths
            command,
            stdin=subprocess.DEVNULL,  # no inherited console stdin (windowless desktop)
            capture_output=True,
            text=True,
            errors="replace",
            timeout=_CONVERT_TIMEOUT_S,
            check=False,
            creationflags=_NO_WINDOW,  # Windows: no console window (0 on POSIX)
            cwd=work_dir,  # a crashing JVM writes its log into its working directory
        )
    except subprocess.TimeoutExpired as exc:  # it started: say so, never "failed to start"
        raise ImporterError(
            f"MPXJ did not finish converting {input_path.name} within {_CONVERT_TIMEOUT_S} seconds "
            "and was stopped"
        ) from exc
    except (OSError, subprocess.SubprocessError) as exc:
        raise ImporterError(f"MPXJ runner failed to start: {exc}") from exc
    if result.returncode != 0:
        detail = result.stderr.strip().splitlines()[-1] if result.stderr.strip() else ""
        raise ImporterError(
            f"MPXJ could not convert {input_path.name} (exit {result.returncode}): {detail}"
        )
    if not output_path.is_file():
        raise ImporterError(f"MPXJ produced no output for {input_path.name}")


def _convert(input_path: Path, output_path: Path, cap: MppCapability, work_dir: Path) -> None:
    """Convert ``input_path`` to MSPDI at ``output_path`` — via the active batch JVM when one is set
    (falling back to a one-shot subprocess on any server trouble), else a one-shot subprocess
    working in ``work_dir`` (the batch JVM has a private directory of its own)."""
    batch = _active_batch.get()
    if batch is not None:
        try:
            batch.convert(input_path, output_path)
        except _ServerDown:
            pass  # infrastructure trouble → fall back to a fresh per-file subprocess
        else:
            if output_path.is_file():
                return
            # server reported OK but produced nothing → treat as trouble, fall back
    _convert_one_shot(input_path, output_path, cap, work_dir)


def mspdi_of_mpp(data: bytes, shown: str) -> bytes:
    """The MS Project XML of a native ``.mpp`` handed over as bytes, by the converter and the Java
    :func:`parse_mpp` uses, for the One-Pager pages (ADR-0612): a file the Import page opens, they
    open too. ``data`` and what it is converted to stand in ONE private folder (0700) that is
    removed when this returns, whatever happened; the file's own name is never part of a path.
    Raises :class:`ImporterError`, whose sentence names the file as ``shown``."""
    cap = probe_mpp_capability()
    if not cap.available:
        raise ImporterError(cap.reason)
    with tempfile.TemporaryDirectory(prefix="sf-mpxj-") as tmp:
        work_dir = Path(tmp)
        given, made = work_dir / "input.mpp", work_dir / "converted.xml"
        given.write_bytes(data)
        try:
            _convert_one_shot(given, made, cap, work_dir)
        except ImporterError as exc:
            raise ImporterError(str(exc).replace(given.name, shown)) from exc
        return made.read_bytes()


def parse_mpp(path: str | os.PathLike[str]) -> Schedule:
    """Parse a native MS Project ``.mpp`` (or ``.mpt``) into a :class:`Schedule`.

    Converts via the vendored MPXJ runner to MSPDI, then through the M3 MSPDI
    importer. The original file name (not the temp MSPDI) is recorded as
    ``source_file`` for citations. Raises :class:`ImporterError` on any failure.
    """
    file_path = Path(os.fspath(path))
    if not file_path.is_file():
        raise ImporterError(f"cannot read .mpp file: {file_path}")

    # ADR-0293: one probe answers "runner present? JRE present?" for the whole ingest, before any
    # temp directory is created. The messages are the ones this path has always raised.
    cap = mpp_capability()
    if not cap.available:
        raise ImporterError(cap.reason)

    with tempfile.TemporaryDirectory(prefix="sf-mpxj-") as tmp:
        work_dir = Path(tmp)  # private (0700): MPXJ's copy of the input and the output, all removed
        output_path = work_dir / "converted.xml"
        # via the active batch JVM if a session is open (a big folder ingest), else a one-shot
        # subprocess — same result either way (see `_convert` / `mpxj_batch_session`).
        _convert(file_path, output_path, cap, work_dir)
        # the converter writes UTF-8; its output is decoded by the importer's one decoder,
        # strictly, like a file opened or uploaded (ADR-0558)
        mspdi_text = decode_mspdi_bytes(output_path.read_bytes())
        # The converter also writes the saved VIEWS (filters/groups — feature #10) to a
        # sidecar, since MSPDI XML cannot carry them. Absent = an older converter → no views.
        sidecar = Path(str(output_path) + ".views.json")
        views_text = sidecar.read_text(encoding="utf-8") if sidecar.is_file() else None

    schedule = parse_mspdi_text(mspdi_text, source_file=file_path.name)
    if views_text is not None:
        saved_filters, saved_groups = parse_views_json_text(views_text)
        if saved_filters or saved_groups:
            schedule = schedule.model_copy(
                update={"saved_filters": saved_filters, "saved_groups": saved_groups}
            )
    return schedule
