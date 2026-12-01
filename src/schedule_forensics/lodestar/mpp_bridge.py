"""Native MS Project ``.mpp`` for LODESTAR: the std-lib bridge to the vendored MPXJ converter.

A ``.mpp`` is a binary OLE2 document that no Python reads. Polaris² turns one into MSPDI XML with
a small Java program (``tools/mpxj``: ``MpxjToMspdi <input> <output>``) through
``importers/mpp_mpxj.py`` — a module LODESTAR cannot carry, because its import chain needs
pydantic and LODESTAR runs on Python 3.10+ with nothing but the standard library. This is that
module's std-lib sibling: find the converter, find a Java that can run it, convert one file's
bytes, and say in the operator's words why not when it cannot. What comes back is MSPDI XML as
bytes; reading it is ``reports.schedule_read``'s work, not this module's.

**Finding the converter** (:func:`capability` checks it BEFORE Java, the product's order — a
folder that lacks it names that, not a Java it never needed): ``LODESTAR_MPXJ``, then
``SF_MPXJ_HOME`` — a pin that is set is the answer, used or refused by name, never passed over,
because WHICH converter runs decides what the schedule says — then ``mpxj`` and ``tools/mpxj``
beside ``LODESTAR.pyz``, then ``tools/mpxj`` in every folder above (a repository checkout, or a
Polaris² install, ADR-0193). The converter is ``classes/MpxjToMspdi.class`` plus the jars of
``lib``.

**Finding Java**, in this order: ``LODESTAR_JAVA``, ``SF_JAVA`` (the program, or the Java folder
that holds ``bin/java``), ``JAVA_HOME``, ``PATH``, a portable ``jre`` folder beside
``LODESTAR.pyz`` or beside the converter (``tools/jre``), then the install folders the product
scans, newest first. The product stops at the first one it finds and never asks its version; the
converter class is Java-17 bytecode, so here every candidate is ASKED (``java -version``) and the
first that answers 17 or newer is used. An older Java early in the order therefore does not hide
a usable one later, and when none qualifies the sentence names the first one found and what it
answered.

**Converting** (:func:`convert`) keeps every copy of the schedule in ONE directory that only
this user can read and that is removed on every path — success, a refusal, a timeout, an
exception. The input is written there under a fixed name, so the operator's file name is never
a path on disk or an argument of a process. The JVM's own temporary folder is pointed there too:
MPXJ writes a working copy of its input into ``java.io.tmpdir`` and LEAVES it behind when it
refuses a file or is stopped (measured on the vendored 16.2.0 — in the system temp folder, were
it not redirected); and the JVM's working directory is that folder, which is where a crashing
JVM drops its logs. One fresh process per file: a fixed argument list, no shell, standard input
closed, no console window on Windows, a heap cap and a hard timeout.

**Law 1.** Nothing here opens a socket, and nothing is logged. A message names what failed and
what to do; it may carry a path, an exit code, a size and the CLASS of a Java exception, and of
an exception's message only the fixed phrases MPXJ itself defines — never free text from the
JVM, which can quote the file.

Windows and macOS are written by reading (no such host builds this): UNVERIFIED there. Linux is
run for real, fake JVM and real, by ``tests/lodestar/test_lodestar_mpp_bridge.py``.
"""

from __future__ import annotations

import os
import re
import shutil
import subprocess  # nosec B404  # only `java -version` and the vendored converter (no shell)
import tempfile
import time
from collections.abc import Iterator
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path

# The largest MSPDI document LODESTAR reads as one schedule is the READER's number: a conversion
# that writes more is refused here, by size, before its bytes are read into memory.
from schedule_forensics.reports.schedule_read import MAX_SCHEDULE_BYTES

#: The Java the vendored converter needs: ``tools/mpxj/classes/MpxjToMspdi.class`` is class-file
#: version 61. The bridge's tests read that file and hold this number to it.
MIN_JAVA = 17
#: Hard cap on one conversion, in seconds: a hung JVM is stopped, never waited for.
CONVERT_TIMEOUT_S = 180
#: Hard cap on one ``java -version``, in seconds.
VERSION_TIMEOUT_S = 20
#: The converter's heap cap, in MB. The largest reference ``.mpp`` (9.7 MB, 2,126 tasks)
#: converts under 128; without a cap a JVM may take a quarter of the machine's memory.
HEAP_MB = 512

#: Windows-only ``CREATE_NO_WINDOW`` (0 on POSIX): LODESTAR's Desktop shortcut may run without a
#: console, and a console child would flash a window and can hang on an inherited stdin handle.
_NO_WINDOW = getattr(subprocess, "CREATE_NO_WINDOW", 0)

#: How every OLE2 compound document — every ``.mpp`` MS Project 98 or later saves — begins.
_OLE2 = bytes.fromhex("d0cf11e0a1b11ae1")
_TMP_PREFIX = "lodestar-mpp-"
_INPUT_NAME = "input.mpp"
_OUTPUT_NAME = "converted.xml"
#: Removing the private directory is tried this many times, this many seconds apart (growing):
#: on Windows a scanner can hold a just-written file for a moment.
_DISCARD_TRIES = 4
_DISCARD_WAIT_S = 0.25

# The four tuples below are the product's own (``importers/mpp_mpxj.py``), which this module
# cannot import; ``test_lodestar_mpp_bridge.py`` holds each equal to the product's.
_WINDOWS_JAVA_ROOTS = (
    Path(r"C:\Program Files\Eclipse Adoptium"),
    Path(r"C:\Program Files\Microsoft"),
    Path(r"C:\Program Files\Java"),
    Path(r"C:\Program Files\Amazon Corretto"),
    Path(r"C:\Program Files\Zulu"),
    Path(r"C:\Program Files (x86)\Eclipse Adoptium"),
    Path(r"C:\Program Files (x86)\Java"),
)
#: User-scope installs, no admin rights needed: ``%LOCALAPPDATA%\Programs\<vendor>``.
_USER_JAVA_VENDORS = ("Eclipse Adoptium", "Microsoft", "Java")
_POSIX_JAVA_GLOBS = (
    "usr/lib/jvm/*/bin/java",
    "Library/Java/JavaVirtualMachines/*/Contents/Home/bin/java",
)
#: A portable Java extracted into a ``jre`` folder: flat, or inside the zip's own top folder.
_PORTABLE_JAVA_GLOBS = ("bin/java.exe", "bin/java", "*/bin/java.exe", "*/bin/java")
_POSIX_ROOT = Path("/")

#: Where this module is, recorded ONCE. Inside ``LODESTAR.pyz`` a module's ``__file__`` is
#: ``<archive>/schedule_forensics/lodestar/mpp_bridge.py`` — absolute however LODESTAR is
#: started (measured on Python 3.10), but relative when an archive is put on ``sys.path`` by
#: hand, and a later change of working directory would then lose it.
_HERE = Path(__file__).resolve()

_XML_WAY = (
    "Or load the schedule with none of this: in MS Project choose File > Save As > XML Format "
    "and load that .xml file, which needs nothing but Python."
)
_JAVA_WAY = (
    f"Install Java {MIN_JAVA} or newer, or set LODESTAR_JAVA to its java program (no admin "
    f"rights? extract a portable Java {MIN_JAVA}+ zip into a folder named jre beside LODESTAR), "
    "and keep the mpxj folder beside LODESTAR."
)
_MPXJ_WAY = (
    "Keep the whole mpxj folder (classes and lib) beside LODESTAR.pyz, or set LODESTAR_MPXJ to "
    f"it; a native .mpp also needs Java {MIN_JAVA} or newer."
)
_RESAVE_WAY = (
    "Open the schedule in MS Project and save it again, or save it as XML (File > Save As > XML "
    "Format) and load that file."
)

#: Every message ``org.mpxj.MPXJException`` defines (MPXJ 16.2.0, read from the jar). They are
#: the library's own words, so one of them may be shown; any other exception text may not.
_MPXJ_PHRASES = frozenset(
    {
        "Maximum number of records of this type exist",
        "Invalid time unit",
        "Invalid file format",
        "Invalid record",
        "Error reading file",
        "Invalid outline level",
        "Invalid format",
        "Invalid task field name",
        "Invalid resource field name",
        "File is password protected",
        "File is password protected. Please enter password.",
    }
)
#: The class a JVM names where it reports a throwable: after ``Exception in thread "…"``, after
#: ``Caused by:``, or alone on an indented line (a launcher error). A stack frame (``\tat …``)
#: has no dotted name in that position, so it never matches.
_THROWN = re.compile(
    r'^(?:Exception in thread "[^"\n]*" |Caused by: |[ \t]+)'
    r"((?:[a-z_][\w$]*\.)+[A-Z][\w$]*)(?::[ \t]*([^\n]*))?$",
    re.MULTILINE,
)
#: The line of a ``java -version`` banner that states the version. Anchored at the line's start:
#: a JVM first echoes ``Picked up JAVA_TOOL_OPTIONS: …``, which carries digits of its own.
_VERSION_LINE = re.compile(r'^[ \t]*\S+ version "([^"\n]*)"', re.MULTILINE)


class BridgeError(ValueError):
    """A native ``.mpp`` could not be converted; the message says why and what to do."""


@dataclass(frozen=True)
class Capability:
    """Whether a native ``.mpp`` can be converted on this machine, and what would do it.

    ``java`` and ``mpxj`` are the program and the converter folder a conversion would use, each
    ``None`` unless it was found and is usable. ``reason`` is empty exactly when ``available``;
    otherwise it is a full sentence for the operator that names the fix.
    """

    available: bool
    java: str | None
    mpxj: Path | None
    reason: str

    def __post_init__(self) -> None:
        if self.available:
            sound = self.java is not None and self.mpxj is not None and not self.reason
        else:
            sound = bool(self.reason)
        if not sound:
            raise ValueError(
                "a Capability that is available names a java and a converter and carries no "
                "reason; one that is not must say why"
            )


def _archive_dir() -> Path | None:
    """The folder that holds ``LODESTAR.pyz``, or ``None`` when LODESTAR runs from source files
    (a checkout, an installed wheel). The archive is the first ancestor of this module that is
    a FILE — found, not counted, so it does not depend on how deep the module sits."""
    for parent in _HERE.parents:
        if os.path.isfile(parent):
            return parent.parent
    return None


def _find_mpxj() -> tuple[Path | None, str]:
    """``(the converter folder, "")``, or ``(None, why it cannot be used)``."""
    home: Path | None = None
    for var in ("LODESTAR_MPXJ", "SF_MPXJ_HOME"):
        pinned = os.environ.get(var)
        if pinned:
            home = Path(os.path.abspath(pinned))
            if not os.path.isfile(home / "classes" / "MpxjToMspdi.class"):
                return None, (
                    f"The .mpp converter was not found: {var} points to {home}, which does not "
                    "hold it (classes/MpxjToMspdi.class). Correct or remove that setting."
                )
            break
    if home is None:
        archive = _archive_dir()
        beside = [archive / "mpxj", archive / "tools" / "mpxj"] if archive else []
        above = archive.parents if archive else _HERE.parents
        for candidate in (*beside, *(base / "tools" / "mpxj" for base in above)):
            if os.path.isfile(candidate / "classes" / "MpxjToMspdi.class"):
                home = candidate
                break
    if home is None:
        return None, (
            "The .mpp converter was not found: there is no mpxj folder beside LODESTAR (the "
            "folder that holds classes/MpxjToMspdi.class and lib)."
        )
    if os.pathsep in str(home):  # the JVM would read the folder's path as two class-path entries
        return None, (
            f"The .mpp converter at {home} cannot be used: Java's class path cannot name a "
            f"folder whose path contains {os.pathsep!r}. Move the mpxj folder."
        )
    if not any(os.path.isfile(jar) for jar in (home / "lib").glob("*.jar")):
        return None, (
            f"The .mpp converter at {home} is incomplete: its lib folder holds no .jar file."
        )
    return home, ""


def _java_in(folder: Path) -> str | None:
    """The java program of a Java folder (``<folder>/bin/java``), when it is there."""
    for name in ("java.exe", "java"):
        candidate = folder / "bin" / name
        if os.path.isfile(candidate):
            return str(candidate)
    return None


def _java_version_key(java: Path) -> tuple[int, ...]:
    """Newest-first sort key from the install folder's name (``jdk-21.0.4+7`` → (21, 0, 4, 7));
    only an ORDER to ask in — what a Java is comes from asking it."""
    numbers = re.findall(r"\d+", java.parent.parent.name)
    return tuple(int(n) for n in numbers) or (0,)


def _newest_first(found: list[Path]) -> list[str]:
    return [str(java) for java in sorted(found, key=_java_version_key, reverse=True)]


def _java_candidates(mpxj: Path) -> Iterator[tuple[str, str]]:
    """Every place a Java may be, in the order they are asked: ``(program, "")``, or
    ``(what was named, the problem)`` for a pin that names no program at all. Lazy — the folder
    scans run only when everything before them failed."""
    for var in ("LODESTAR_JAVA", "SF_JAVA"):
        pinned = os.environ.get(var)
        if pinned:
            named = os.path.abspath(pinned)
            program = named if os.path.isfile(named) else _java_in(Path(named))
            if program is None:
                yield named, f"{var} points to {named}, which is not a Java program"
            else:
                yield program, ""
    java_home = os.environ.get("JAVA_HOME")
    if java_home:
        program = _java_in(Path(os.path.abspath(java_home)))
        if program is not None:
            yield program, ""
    on_path = shutil.which("java")
    if on_path:
        yield os.path.abspath(on_path), ""
    archive = _archive_dir()
    for folder in ([archive / "jre"] if archive else []) + [mpxj.parent / "jre"]:
        portable = [p for glob in _PORTABLE_JAVA_GLOBS for p in folder.glob(glob)]
        for program in _newest_first([p for p in portable if os.path.isfile(p)]):
            yield program, ""
    scanned: list[Path] = []
    local = os.environ.get("LOCALAPPDATA")
    user_roots = (
        [Path(local) / "Programs" / vendor for vendor in _USER_JAVA_VENDORS] if local else []
    )
    for root in (*user_roots, *_WINDOWS_JAVA_ROOTS):
        if os.path.isdir(root):
            scanned.extend(p for p in root.glob("*/bin/java.exe") if os.path.isfile(p))
    for glob in _POSIX_JAVA_GLOBS:
        scanned.extend(p for p in _POSIX_ROOT.glob(glob) if os.path.isfile(p))
    for program in _newest_first(scanned):
        yield program, ""


def _java_major(banner: str) -> int | None:
    """The major version a ``java -version`` banner states (``"1.8.0_292"`` is Java 8,
    ``"21.0.4"`` and ``"22-ea"`` are 21 and 22), or ``None`` when it states none."""
    line = _VERSION_LINE.search(banner)
    numbers = re.match(r"(\d+)(?:\.(\d+))?", line.group(1)) if line else None
    if numbers is None:
        return None
    first, second = int(numbers.group(1)), numbers.group(2)
    return int(second) if first == 1 and second is not None else first


def _ask_version(java: str) -> tuple[int | None, str]:
    """``(major, "")`` from ``<java> -version``, or ``(None, why it could not be read)``."""
    try:
        done = subprocess.run(  # nosec B603  # fixed argv, shell=False, a java found here
            [java, "-version"],
            stdin=subprocess.DEVNULL,
            capture_output=True,
            timeout=VERSION_TIMEOUT_S,
            check=False,
            creationflags=_NO_WINDOW,
        )
    except subprocess.TimeoutExpired:
        return None, f"it did not answer within {VERSION_TIMEOUT_S} seconds"
    except (OSError, subprocess.SubprocessError):
        return None, "it could not be started"
    # the banner is on stderr; some launchers use stdout
    major = _java_major((done.stderr + b"\n" + done.stdout).decode("utf-8", "replace"))
    return (major, "") if major is not None else (None, "it printed no version")


def capability() -> Capability:
    """Look for the converter, then for a Java that can run it — now, every time it is called
    (a Java installed while LODESTAR runs is found by the next call; nothing is remembered).
    One ``java -version`` per candidate asked, normally one. Never raises, prints nothing."""
    mpxj, missing = _find_mpxj()
    if mpxj is None:
        return Capability(False, None, None, f"{missing} {_MPXJ_WAY} {_XML_WAY}")
    first_problem = ""
    asked: set[str] = set()
    for java, problem in _java_candidates(mpxj):
        if not problem:
            real = os.path.realpath(java)
            if real in asked:  # JAVA_HOME, PATH and a scan often name one and the same program
                continue
            asked.add(real)
            major, unread = _ask_version(java)
            if major is not None and major >= MIN_JAVA:
                return Capability(True, java, mpxj, "")
            problem = (
                f"Java {major} was found at {java}"
                if major is not None
                else f"Java was found at {java}, but its version could not be read ({unread})"
            )
        first_problem = first_problem or problem
    found = first_problem or (
        "No Java runtime was found (checked LODESTAR_JAVA, SF_JAVA, JAVA_HOME, PATH, a jre "
        "folder beside LODESTAR and the standard install folders)"
    )
    reason = f"{found}; the .mpp converter needs Java {MIN_JAVA} or newer. {_JAVA_WAY} {_XML_WAY}"
    return Capability(False, None, mpxj, reason)


def _shown(name: str) -> str:
    """The operator's file name as a message may carry it: its last path part, printable, short."""
    base = re.split(r"[\\/]", name)[-1]
    clean = " ".join("".join(ch if ch.isprintable() else " " for ch in base).split())
    if len(clean) > 80:
        clean = clean[:79] + "…"
    return clean or "the file"


def _discard(holder: tempfile.TemporaryDirectory[str]) -> str:
    """Remove the private directory. ``""`` once it is gone; otherwise the sentence that names
    it — a copy of the schedule left on disk is said, never kept quiet."""
    why = ""
    for attempt in range(_DISCARD_TRIES):
        if attempt:
            time.sleep(_DISCARD_WAIT_S * attempt)
        try:
            holder.cleanup()
        except OSError as exc:
            why = exc.strerror or type(exc).__name__
        if not os.path.lexists(holder.name):
            return ""
    return (
        f"The temporary folder {holder.name} could not be removed ({why or 'it is still there'}); "
        "it holds a copy of the schedule — delete that folder by hand."
    )


@contextmanager
def _private_dir() -> Iterator[Path]:
    """A directory only this user can read, removed when the block ends on EVERY path."""
    try:
        holder = tempfile.TemporaryDirectory(prefix=_TMP_PREFIX)
    except OSError as exc:
        raise BridgeError(
            "The .mpp could not be converted: no temporary folder could be made "
            f"({exc.strerror or type(exc).__name__}). Check the disk and the TEMP folder, then "
            "load the file again."
        ) from exc
    try:
        yield Path(holder.name)
    except BridgeError as exc:
        left = _discard(holder)
        if left:
            raise BridgeError(f"{exc} {left}") from exc
        raise
    except BaseException:
        _discard(holder)
        raise
    left = _discard(holder)
    if left:
        raise BridgeError(left)


def _failure(code: int, stderr: str, shown: str, java: str, mpxj: Path) -> str:
    """The sentence for a converter that exited ``code`` — from its exit code and the CLASSES of
    what the JVM threw, never from an exception's free text (which can quote the file)."""
    thrown = [
        (found.group(1), (found.group(2) or "").strip()) for found in _THROWN.finditer(stderr)
    ]
    classes = {name.rsplit(".", 1)[-1] for name, _said in thrown}
    phrases = {said for name, said in thrown if name == "org.mpxj.MPXJException"} & _MPXJ_PHRASES
    if code == 2:  # the converter's own exit code: MPXJ's reader recognised no schedule format
        return (
            f"The .mpp converter did not recognise {shown} as an MS Project schedule (it may be "
            f"damaged, or saved in a form the converter cannot read). {_RESAVE_WAY}"
        )
    if any(said.startswith("File is password protected") for said in phrases):
        return (
            f"{shown} is password-protected, so the .mpp converter cannot open it. Save a copy "
            "without the password in MS Project, or save it as XML (File > Save As > XML "
            "Format), and load that file."
        )
    if "OutOfMemoryError" in classes:
        return (
            f"The .mpp converter ran out of memory on {shown} (it is limited to {HEAP_MB} MB). "
            "Save the schedule from MS Project as XML (File > Save As > XML Format) and load "
            "that file."
        )
    if "UnsupportedClassVersionError" in classes:
        return (
            f"The .mpp converter under {mpxj} needs a newer Java than the one at {java}. "
            f"Install the newest Java, or set LODESTAR_JAVA to a newer one. {_XML_WAY}"
        )
    if classes & {"NoClassDefFoundError", "ClassNotFoundException"}:
        return (
            f"The .mpp converter under {mpxj} is incomplete: a part of it could not be loaded. "
            f"Copy the whole mpxj folder (classes and lib) again. {_XML_WAY}"
        )
    detail = f"exit {code}"
    if thrown:
        name, said = thrown[-1]  # the last one reported is the deepest cause
        detail += f", {name}" + (f": {said}" if said in phrases else "")
    return f"The .mpp converter stopped on {shown} ({detail}). {_RESAVE_WAY}"


def _run_converter(java: str, mpxj: Path, tmp: Path, data: bytes, shown: str) -> bytes:
    """One fresh JVM: ``tmp/input.mpp`` → ``tmp/converted.xml``, returned as bytes."""
    source, output = tmp / _INPUT_NAME, tmp / _OUTPUT_NAME
    argv = [
        java,
        f"-Xmx{HEAP_MB}m",
        f"-Djava.io.tmpdir={tmp}",  # MPXJ's own working copy of the input lands here
        "-cp",
        os.pathsep.join([str(mpxj / "classes"), str(mpxj / "lib" / "*")]),
        "MpxjToMspdi",
        str(source),
        str(output),
    ]
    try:
        source.write_bytes(data)
    except OSError as exc:
        raise BridgeError(
            f"The .mpp could not be converted: {shown} could not be copied to a temporary "
            f"folder ({exc.strerror or type(exc).__name__}). Check the disk and the TEMP "
            "folder, then load the file again."
        ) from exc
    try:
        done = subprocess.run(  # nosec B603  # fixed argv, shell=False, validated paths
            argv,
            stdin=subprocess.DEVNULL,
            capture_output=True,
            timeout=CONVERT_TIMEOUT_S,
            check=False,
            creationflags=_NO_WINDOW,
            cwd=tmp,  # a crashing JVM writes its logs into its working directory
        )
    except subprocess.TimeoutExpired as exc:
        raise BridgeError(
            f"The .mpp converter did not finish {shown} within {CONVERT_TIMEOUT_S} seconds and "
            f"was stopped. {_RESAVE_WAY}"
        ) from exc
    except (OSError, subprocess.SubprocessError) as exc:
        raise BridgeError(
            f"The .mpp converter could not be started: {java} did not run "
            f"({getattr(exc, 'strerror', None) or type(exc).__name__}). {_XML_WAY}"
        ) from exc
    if done.returncode != 0:
        stderr = done.stderr.decode("utf-8", "replace").replace("\r", "")
        raise BridgeError(_failure(done.returncode, stderr, shown, java, mpxj))
    size = os.path.getsize(output) if os.path.isfile(output) else 0
    if size == 0:
        raise BridgeError(
            f"The .mpp converter finished but wrote nothing for {shown}. {_RESAVE_WAY}"
        )
    if size > MAX_SCHEDULE_BYTES:
        raise BridgeError(
            f"{shown} converts to {size:,} bytes of XML, more than the "
            f"{MAX_SCHEDULE_BYTES // (1024 * 1024)} MB LODESTAR reads as one schedule. Save the "
            "part of the schedule the slide needs as a file of its own in MS Project and load "
            "that."
        )
    try:
        return output.read_bytes()
    except OSError as exc:
        raise BridgeError(
            f"The converted schedule of {shown} could not be read back "
            f"({exc.strerror or type(exc).__name__}). Load the file again."
        ) from exc


def convert(data: bytes, name: str) -> bytes:
    """Native ``.mpp`` bytes → MSPDI XML bytes through the vendored converter.

    ``name`` is the operator's file name and is used in messages only (its last part); the file
    is written to disk under a fixed name. Raises :class:`BridgeError` — a sentence for the
    operator — when the bytes are not a ``.mpp``, when this machine cannot convert one
    (:func:`capability`'s reason), or when the conversion fails, overruns or writes nothing.
    """
    shown = _shown(name)
    if not data.startswith(_OLE2):
        raise BridgeError(
            f"{shown} is not a native MS Project file: it does not begin the way a .mpp does. "
            "If it is a schedule saved as XML, load it as a .xml file."
        )
    cap = capability()
    if not cap.available or cap.java is None or cap.mpxj is None:
        raise BridgeError(cap.reason)
    if "java.io.tmpdir" in os.environ.get("_JAVA_OPTIONS", ""):
        # measured: _JAVA_OPTIONS overrides the command line, so MPXJ's working copy of the
        # schedule would be written — and on a refusal left — outside the private directory
        raise BridgeError(
            "The .mpp converter was not started: the environment variable _JAVA_OPTIONS sets "
            "java.io.tmpdir, which would put a working copy of the schedule outside the "
            f"private folder LODESTAR removes. Remove that setting. {_XML_WAY}"
        )
    with _private_dir() as tmp:
        return _run_converter(cap.java, cap.mpxj, tmp, data, shown)
