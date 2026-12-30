"""Native MS Project ``.mpp`` for LODESTAR: the std-lib bridge to the vendored MPXJ converter.

A ``.mpp`` is a binary OLE2 document that no Python reads. Polaris² turns one into MSPDI XML with
a small Java program (``tools/mpxj``: ``MpxjToMspdi <input> <output>``) through
``importers/mpp_mpxj.py`` — a module LODESTAR cannot carry, because its import chain needs
pydantic and LODESTAR runs on Python 3.10+ with nothing but the standard library. This is that
module's std-lib sibling: find the converter, find a Java that can run it, convert one file's
bytes, and say in the operator's words why not when it cannot. What comes back is MSPDI XML as
bytes; reading it is ``reports.schedule_read``'s work, not this module's.

**Where the converter and Java are looked for — only where the operator put them.** Nothing
here walks up through the folders above LODESTAR: an archive run from inside a folder other
people can write (``/tmp``, a shared drive) would otherwise run THEIR ``tools/mpxj`` or
``tools/jre`` (measured in LODESTAR 2.5's attack: ``capability()`` alone ran a planted
``java``). The converter (:func:`capability` checks it BEFORE Java, the product's order —
a folder that lacks it names that, not a Java it never needed): ``MARCO_MPXJ``, then
``SF_MPXJ_HOME`` — a pin that is set is the answer, used or refused by name, never passed over,
because WHICH converter runs decides what the schedule says — then ``mpxj`` and ``tools/mpxj``
beside ``LODESTAR.pyz``; then the repository checkout LODESTAR runs from, recognised by its exact
layout only (``<repo>/lodestar/LODESTAR.pyz``, or from source
``<repo>/src/schedule_forensics/lodestar/mpp_bridge.py``, with the archive's builder
``tools/lodestar/build_lodestar.py`` beside ``<repo>/tools/mpxj``); then Polaris²'s install
folders, as its installers name them. The converter is ``classes/MpxjToMspdi.class`` plus the
jars of ``lib``.

**Only the converter this LODESTAR was built with is run** (LODESTAR 2.5, lane CONV; lead rulings
R-132 … R-139). WHICH converter runs decides whether the work records are written: the July 2026
converters (``MpxjToMspdi.class`` of 42d92dc9 and older) write no ``TimephasedData``, so every task
read through one looks "silent" and a bar is shaded across a recorded stop with no notice
(measured on the operator's machine, R-135: an installed Polaris²'s converter was found and
used). So a converter folder is used only when the files the JVM loads from it
(:func:`_loaded_from`: ``classes/**`` and ``lib/*.jar``) are, name for name under the platform's
case rule and byte for byte by SHA-256, the 25 files of :data:`_PIN` — nothing missing, nothing
extra, nothing different. A PINNED folder that differs is refused by name (a pin is the
answer). An unpinned one that differs is PASSED OVER, never run, changed or removed, and the
search goes on; when none is used the refusal names each passed over (its path and its class's
SHA-256) and the one fix: keep the ``mpxj`` folder that came with LODESTAR beside
``LODESTAR.pyz``. Every OTHER refusal of a found folder (its path splits the class path, it
cannot be read, its ``lib`` holds no jar, another user can change it) still stops the search, as
before — and names, after its own sentence, each converter passed over before it. The converter
used is NAMED — its folder and its class's SHA-256 — on the console at start and after each
conversion, and on the page beside the file it read (:func:`convert_named`); never in an export or
a record. Stated limits: what Java options set in the environment (``JAVA_TOOL_OPTIONS``,
``JDK_JAVA_OPTIONS``, ``_JAVA_OPTIONS``) tell the JVM to load is not judged — the files are
checked, not what such an option makes Java run (every such route measured failed loudly: CONV-A);
the files are hashed before Java is asked its version and the JVM loads them after, a gap only this
user can use on POSIX (the ownership rule below) and that the places alone guard on Windows;
``.mpp`` formats older than MS Project 2010's (MPP14) are not measured (no committed file).

Java, in this order: ``MARCO_JAVA``, else ``SF_JAVA`` (the program, or the Java folder that
holds ``bin/java``) — a pin that is set is the answer: too old, unreadable or naming nothing, it
is refused by name and no other Java is tried; then ``JAVA_HOME``, ``PATH`` (walked folder by
folder: :func:`_java_on_path`), a portable ``jre`` folder beside ``LODESTAR.pyz`` or beside a
converter found in one of the places above (``tools/jre``), then the install folders the product
scans, newest first — each only where a FULL path on this platform names it (:func:`_full`; the
product's rule, ADR-0556, carried here by B7b). A relative ``JAVA_HOME``, a ``.``, empty or
relative folder of ``PATH`` and a relative ``LOCALAPPDATA`` each name a folder of the working
folder — a downloads folder, an extracted archive, whatever is there — and on POSIX so does each
Windows install folder (a relative name there), so none of them is looked in: a ``java`` planted
under each was RUN (measured — the install folders and ``LOCALAPPDATA`` in LODESTAR 2.5's attack,
``JAVA_HOME`` and ``PATH`` by the review of #746). Nor, on Windows, is ``/``, the root of the
working folder's drive (read, not run: no Windows host). A refusal names every setting so passed
over, as written, and the one thing to do: give the full path. On Windows the standard library's
own ``PATH`` lookup is kept, as the product keeps it; it looks in the working folder first, and
an answer of it that is no full path is never used (UNVERIFIED there by execution). The portable
``jre`` folders are full by construction — :data:`_HERE` is resolved, and so is every converter
folder. So the search runs nothing from the working folder, and on POSIX does not even look
there (on Windows ``PATH``'s own lookup still looks). What is used from there is only what a PIN
written as a relative path names — the operator's own statement, read as written (the product's
ADR-0553; ADR-0556 leaves its pins so too) — or what a FULL path that leads there names (the
working folder's own full path, ``/proc/self/cwd``): the operator's statement of a place, like any
full path. The product stops at the first Java it finds and never asks its version; the converter
class is Java-17 bytecode, so here every candidate is ASKED (``java -version``) — in a private
folder of its own, never the working folder (:func:`_ask_version`) — and the first that answers
17 or newer is used. An older Java later than the pins therefore does not hide a usable one after
it, and when none qualifies the sentence names the first one found and what it answered.

**A relative path, and no working folder left to read it from** (R10). A PIN may hold a
relative path: it is read as written, from the folder LODESTAR was started in (a relative
``JAVA_HOME``, folder of ``PATH`` or ``LOCALAPPDATA`` is never read at all, the working folder
there or not: above — it is passed over and named, so nothing of it is left to follow). When
that folder cannot be read — deleted under a running LODESTAR, ``os.getcwd()`` fails, and the
error once escaped :func:`capability` (measured) — nothing is guessed, and nothing is followed
unjudged though the kernel still follows ``..`` out of a deleted folder: a pin
(``MARCO_MPXJ``, ``SF_MPXJ_HOME``, ``MARCO_JAVA``, ``SF_JAVA``) is refused by name; and a
LODESTAR started by a relative path from a folder ALREADY gone, which cannot tell which folder it
is in, looks beside itself for nothing and says so. A pin's sentence carries the setting as it
was written, and the two things that work: write it as a full path, or start LODESTAR again from
a folder that exists. A full path is read as before, and the Java it names answers with the
working folder gone, because it is asked its version in a folder of its own — it did not while
it was asked in the working folder, where a JVM does not start ("Could not determine current
working directory": measured, OpenJDK 21).

**Nobody else's program is run** (POSIX). Before a converter is used or a Java is even asked its
version, its real path is judged — for a Java the program; for the converter everything the JVM
may load code from as ``-cp classes:lib/*`` reads it: the folder, ``classes`` and every folder
and file under it (a link followed where it leads), ``lib``, and every entry of ``lib`` named
``.jar`` in ANY case, a folder so named all the way down (Java's ``lib/*`` takes ``.jar``,
``.JAR``, hidden names and folders: measured, JDK 21). Each, and every folder above it, must be
changeable by no user but this one (or root): owned by them; not writable by the world; not by a
group unless it is the owner's own private group — named after the owner, its primary group,
the primary group of no other account in the password database, listing nobody else; and on
Linux not by any entry of its POSIX ACL (through the ACL's mask, as the kernel applies it), nor,
for a folder, by its DEFAULT ACL, which would hand that write to whatever is made in it later.
A sticky folder above (``/tmp``) keeps others from renaming what is not theirs, so the write it
grants others is allowed there. A place that fails — or whose ACL cannot be read — is refused by
name.

**Stated limitations of that rule** (for the ADR and the README to carry):

- The Java RUNTIME is not judged: only the java program and the folders above it. A JVM loads
  its own libraries (``lib/libjli.so``, ``lib/server/libjvm.so``, ``lib/modules``), its ``conf``
  files and whatever ``JAVA_TOOL_OPTIONS`` / ``JDK_JAVA_OPTIONS`` / ``_JAVA_OPTIONS`` name, from
  places this rule never looks at; a Java folder another user can change runs that user's code
  as the operator — ``java -version`` alone does (measured in the stage-A re-check: a planted
  ``libjli.so`` in a 0777 or ACL-writable ``jre/lib`` ran as root when :func:`capability` asked
  that Java its version). Keep Java, and a portable ``jre``, where only you can change it.
- On Windows nothing judges owners or ACLs: the places alone protect (UNVERIFIED — no Windows
  host builds this). One of those places is a checkout's ``<archive>\\..\\..\\tools``: a
  ``C:\\lodestar\\LODESTAR.pyz`` would take ``C:\\tools\\mpxj`` and ``C:\\tools\\jre``, and
  by default any signed-in user can create ``C:\\tools``. On Windows keep LODESTAR in a folder
  of your own profile.
- macOS ACLs, and an NFS mount's NFSv4 ACLs (``system.nfs4_acl``), are not read (UNVERIFIED);
  a directory service the system does not enumerate (SSSD's default) is not seen when a group's
  other members are looked for (UNVERIFIED); and a jar's own manifest ``Class-Path`` is not
  followed (none of the vendored jars carries one).

**Converting** (:func:`convert`) keeps every copy of the schedule in ONE directory that only
this user can read and that is removed on every path LODESTAR runs code on — success, a refusal,
a timeout, an exception, Ctrl+C, a termination signal — and an interruption that lands part-way
through that removal does not leave it half-done: it is finished first (:func:`_remove`). The
input is written there under a fixed name, so the operator's file name is never a path on disk
or an argument of a process. The JVM's own temporary folder is pointed there too: MPXJ writes a
working copy of its input into ``java.io.tmpdir`` and LEAVES it behind when it refuses a file or
is stopped (measured on the vendored 16.2.0 — in the system temp folder, were it not
redirected); and the JVM's working directory is that folder, which is where a crashing JVM drops
its logs. One fresh process per file: a fixed argument list, no shell, standard input closed, no
console window on Windows, a heap cap and a hard timeout — and at the head of a process group of
its own (POSIX: a session of its own; Windows: ``CREATE_NEW_PROCESS_GROUP``), so that a kill on
the timeout, on Ctrl+C or from :func:`stop` reaches every process it started: a ``java`` that is
a WRAPPER running the JVM as its child (a shim that does not exec) once held a conversion 20 s
past a 2 s cap, and its JVM ran on (measured, the stage-A re-check). No wait after a kill is
open-ended (:data:`_KILL_WAIT_S`). Not reached: a process that LEFT the converter's group
(``setsid``, a daemon) — the wait for it is bounded all the same — and, on Windows, any process
the converter started (only the converter itself is killed there: UNVERIFIED).

**One at a time, and watched** (G31). A conversion holds the bridge's own lock from before
anything is started for it — :func:`capability` is itself a JVM — to its end; a second asked
for meanwhile is refused by name at once, never queued with its input waiting on disk. The
converter's output is watched while it runs, on the calling thread (no thread is added): one
past :data:`MAX_SCHEDULE_BYTES` and still writing is stopped and refused by size — the size was
once read only after the converter exited, up to :data:`CONVERT_TIMEOUT_S` of writing later.

**When LODESTAR itself is stopped mid-conversion.** Every running conversion is listed in
this process; :func:`stop` — called by the server on Quit before it sends the stopped page, and
by LODESTAR's termination hook (``lodestar.__main__``) on every way out: Ctrl+C, SIGTERM, a
closed terminal's SIGHUP, and after Quit — kills each converter with every process it started
and removes each private folder before the process exits: the server's request threads are
daemons nobody waits for, so a conversion left to them would outlive LODESTAR (measured). A
folder that cannot be removed is never kept quiet: :func:`stop` returns it — and every folder a
conversion that had already ended could not remove, which is remembered until it is gone — and
the stopped page and the console name each one (:func:`left_behind`). A process killed OUTRIGHT
(SIGKILL, a closed Windows console, a power cut) runs no code at all: its private folder stays
until :func:`sweep` — run at LODESTAR's start and before every conversion — finds it older than
any conversion can live and removes it, and its converter runs on to its own end.

**Law 1.** Nothing here opens a socket, and nothing is logged: the one line it prints to the
console names the converter a conversion ran (its folder and its class's SHA-256), never the
file or anything in it. A message names what failed and
what to do; it may carry a path, an exit code, a size and the CLASS of a Java exception as a
fixed table spells it, and of an exception's message only the fixed phrases MPXJ itself defines —
never a word copied from the JVM, which can quote the file.

Windows and macOS are written by reading (no such host builds this): UNVERIFIED there. Linux is
run for real, fake JVM and real, by ``tests/lodestar/test_lodestar_mpp_bridge.py``.
"""

from __future__ import annotations

import errno
import hashlib
import os
import re
import shutil
import signal
import stat
import struct
import subprocess  # nosec B404  # only `java -version` and the vendored converter (no shell)
import sys
import tempfile
import threading
import time
from collections.abc import Iterator
from contextlib import contextmanager, suppress
from dataclasses import dataclass, field, replace
from pathlib import Path
from time import monotonic  # the clock every wait here is measured on, bound once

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
#: A private folder unchanged for this long (seconds) cannot belong to a conversion still running
#: — one is stopped at :data:`CONVERT_TIMEOUT_S`, and copying the file in and the XML out takes
#: seconds — so :func:`sweep` may remove it. The margin keeps a folder another LODESTAR is
#: converting in right now from ever looking abandoned.
SWEEP_AFTER_S = CONVERT_TIMEOUT_S + 120
#: How long :func:`stop` waits for the conversions it ended to remove their own folders.
STOP_WAIT_S = 10.0
#: How often (seconds) the converter's output is measured while the converter runs: one that is
#: past :data:`MAX_SCHEDULE_BYTES` at one look and still running at the next is stopped, so it
#: writes at most about two of these past the cap — never up to :data:`CONVERT_TIMEOUT_S`.
_WATCH_S = 0.25

#: Windows-only ``CREATE_NO_WINDOW`` (0 on POSIX): LODESTAR's Desktop shortcut may run without a
#: console, and a console child would flash a window and can hang on an inherited stdin handle.
_NO_WINDOW = getattr(subprocess, "CREATE_NO_WINDOW", 0)
#: Windows-only ``CREATE_NEW_PROCESS_GROUP`` (0 on POSIX, where the converter is started in a
#: session of its own instead — a process group of its own, and no terminal).
_NEW_GROUP = getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0)
#: Once a converter is killed, how long (seconds) LODESTAR waits for it — and for whatever it
#: started — to let go of its pipes and be reaped, before it stops waiting: no wait after a kill
#: is open-ended, whatever is still holding on.
_KILL_WAIT_S = 2.0
#: How many times a folder's removal that an interruption (Ctrl+C) cuts short is taken up again
#: before the interruption is let through.
_REMOVE_TRIES = 3

#: How every OLE2 compound document — every ``.mpp`` MS Project 98 or later saves — begins.
_OLE2 = bytes.fromhex("d0cf11e0a1b11ae1")
_TMP_PREFIX = "lodestar-mpp-"
#: EXACTLY the names ``tempfile`` gives a private folder (its prefix, then 8 of ``[a-z0-9_]``,
#: CPython 3.10-3.13): the only names :func:`sweep` ever removes.
_TMP_NAME = re.compile(r"lodestar-mpp-[a-z0-9_]{8}")
_INPUT_NAME = "input.mpp"
_OUTPUT_NAME = "converted.xml"
#: Removing the private directory is tried this many times, this many seconds apart (growing):
#: on Windows a scanner can hold a just-written file for a moment.
_DISCARD_TRIES = 4
_DISCARD_WAIT_S = 0.25

#: Each setting under the program's name first, then under its name until 2.10.1 (LODESTAR: a
#: computer already set up keeps working, ADR-0597), then Polaris²'s.
_MPXJ_PINS = ("MARCO_MPXJ", "LODESTAR_MPXJ", "SF_MPXJ_HOME")
_JAVA_PINS = ("MARCO_JAVA", "LODESTAR_JAVA", "SF_JAVA")

#: THE CONVERTER THIS LODESTAR WAS BUILT WITH: every file the JVM loads from a converter folder
#: (:func:`_loaded_from`), by its path in that folder, and its SHA-256. Provenance: the vendored
#: ``tools/mpxj`` — ``MpxjToMspdi.class`` as committed at 163d1942 (2026-09-15, the first that
#: writes ``TimephasedData``; ``javac --release 17`` of ``MpxjToMspdi.java`` against ``lib``
#: reproduces it byte for byte), and the 24 jars of MPXJ 16.2.0 and its dependencies (unchanged
#: since 52d84aee). A test recomputes these from the tracked ``tools/mpxj`` and requires them
#: equal, so the converter and this table move together or CI is red.
_PIN: dict[str, str] = {
    "classes/MpxjToMspdi.class": "db634566a65ad7e1bdd8f609bc45ca65bf902493e1c71c67b4ea9e81f11f14d7",
    "lib/SparseBitSet-1.3.jar": "f76b85adb0c00721ae267b7cfde4da7f71d3121cc2160c9fc00c0c89f8c53c8a",
    "lib/commons-codec-1.20.0.jar": (
        "6af66595f9f6a7bb58ce66518d6888d40b547c366d2262f06676eee19528ff66"
    ),
    "lib/commons-collections4-4.5.0.jar": (
        "00f93263c267be201b8ae521b44a7137271b16688435340bf629db1bac0a5845"
    ),
    "lib/commons-io-2.21.0.jar": "7d643a2afea8b058b762aa6fb90e5b256f6c729739f8b3784c3370ddc609e88d",
    "lib/commons-lang3-3.18.0.jar": (
        "4eeeae8d20c078abb64b015ec158add383ac581571cddc45c68f0c9ae0230720"
    ),
    "lib/commons-logging-1.2.jar": (
        "daddea1ea0be0f56978ab3006b8ac92834afeefbd9b7e4e6316fca57df0fa636"
    ),
    "lib/commons-math3-3.6.1.jar": (
        "1e56d7b058d28b65abd256b8458e3885b674c1d588fa43cd7d1cbb9c7ef2b308"
    ),
    "lib/istack-commons-runtime-4.0.1.jar": (
        "9f91115f449384886f572bd62c8812ee1004273d4b5c85cac65179ad4c16990f"
    ),
    "lib/jackcess-4.0.10.jar": "adf3f6f513c888f158862b00cf2db51ad6309732105e6de4bfd747670f60a033",
    "lib/jackson-annotations-2.21.jar": (
        "53ca085f4a150f703f49e1aabd935bd03b43e1ea3d55d135438292af22cef56b"
    ),
    "lib/jackson-core-2.21.1.jar": (
        "1edd5f2e49dca5f8e4519957c24b7b3050bd1c7ee883920da33cff031ff1f7c0"
    ),
    "lib/jackson-databind-2.21.1.jar": (
        "b011eb5202d9ec889e27f1dcbdf6c63f06a76e7a16c0a1b30c6048d556c9a28e"
    ),
    "lib/jakarta.activation-2.0.1.jar": (
        "b9e24b7dd6e07495562ea96531be3130c96dba4d78e1dfd88adbbdebf4332871"
    ),
    "lib/jakarta.xml.bind-api-3.0.1.jar": (
        "b8fb4bee3ff5b5c1ef77144d8411316018d7bbd41fcf1ede0646f7978546b867"
    ),
    "lib/jaxb-core-3.0.2.jar": "f9a360b939597643b2676e35fc497afb561d20e8a513128a5c0070366db11bbd",
    "lib/jaxb-runtime-3.0.2.jar": (
        "7b3a3784b9c6e343a8d38fc108602ba810177f03f2d8d1e7258b1cef7fd9d4c7"
    ),
    "lib/jgoodies-binding-2.13.0.jar": (
        "83c4db194424416f1698f2a290f8b09592738dfc5cf5ceb1cc3a5154d2ada256"
    ),
    "lib/jgoodies-common-1.8.1.jar": (
        "ddca10c16e1dc7a1b399c14580f0aae23014851e57d224cb96c260e6d649d2ad"
    ),
    "lib/jsoup-1.22.1.jar": "cfd3298d8720cddfb0545109ccc6ea0ef39eff7e9c40a10ad95c93a65f01c916",
    "lib/log4j-api-2.24.3.jar": "5b4a0a0cd0e751ded431c162442bdbdd53328d1f8bb2bae5fc1bbeee0f66d80f",
    "lib/mpxj-16.2.0.jar": "b73997d69823a80bb168a5b7b6923450a6897946b3916037d6d6ece782b540cd",
    "lib/poi-5.5.1.jar": "6c52e876ca75775a11b56e4b36a7541f682827f56406725fcd87560b792ee3d8",
    "lib/rtfparserkit-1.16.0.jar": (
        "aa13625c4a9fc0234caf5e13a6cc3f44ce0d34c5541bb4b1d8ecaf52cb031237"
    ),
    "lib/txw2-3.0.2.jar": "b4bcf94fb0a759456e2521724513baec94b78e93127544af162e3cff08d93343",
}
#: One name for the whole pinned converter: the SHA-256 of the pin's ``path\0sha256\n`` lines in
#: path order (the lockstep test recomputes it).
PIN_DIGEST = "6daad6a14adadccf28120e030fa67f7d011b806369f30f6f9959359731f749fb"
#: The converter class, by its path in a converter folder — the file a converter is NAMED by.
_CLASS = "classes/MpxjToMspdi.class"
#: How much of a file is read at a time while it is hashed (``hashlib.file_digest`` is 3.11+).
_HASH_CHUNK = 1 << 20
#: How many of a pinned converter's differences its refusal names (the count says the rest).
_DIFFERENCES_SHOWN = 3
_BUILT_WITH = "the converter this Marco was built with"
_KEEP_OURS = "Keep the mpxj folder that came with Marco beside Marco.pyz."
#: How the refusal begins when every converter found was passed over (it names its own fix).
_NONE_OURS = "The .mpp converter was not used: "

#: The two POSIX ACLs Linux keeps as extended attributes: a place's own, and — a folder's only —
#: the DEFAULT one it hands to everything made in it later.
_ACCESS_ACL = "system.posix_acl_access"
_DEFAULT_ACL = "system.posix_acl_default"
#: An ACL entry's tags (``linux/posix_acl_xattr.h``) and the write permission.
_ACL_USER_OBJ, _ACL_USER, _ACL_GROUP_OBJ, _ACL_GROUP, _ACL_MASK, _ACL_OTHER = 1, 2, 4, 8, 16, 32
_ACL_TAGS = frozenset({_ACL_USER_OBJ, _ACL_USER, _ACL_GROUP_OBJ, _ACL_GROUP, _ACL_MASK, _ACL_OTHER})
_ACL_WRITE = 2
#: What ``getxattr`` answers when there is no ACL, or the file system keeps none (each name
#: looked up: the module must import on every platform).
_NO_ACL = frozenset(
    getattr(errno, name) for name in ("ENODATA", "ENOTSUP", "EOPNOTSUPP") if hasattr(errno, name)
)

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
#: Windows, where ``PATH`` is left to the standard library's own lookup (:func:`_java_on_path`).
_WINDOWS = os.name == "nt"

#: Where Polaris²'s installers put the tool (``tools/installer/template.ps1``, ``template.sh``,
#: ``template.command``): the folder that holds ``tools/mpxj``, under these, by platform.
_INSTALL_FOLDER = "ScheduleForensics"
#: A file only a checkout of THIS repository carries: the archive's own builder.
_CHECKOUT_MARK = ("tools", "lodestar", "build_lodestar.py")

#: Where this module is, recorded ONCE — or ``None`` when that cannot be told. Inside
#: ``LODESTAR.pyz`` a module's ``__file__`` is
#: ``<archive>/schedule_forensics/lodestar/mpp_bridge.py`` — absolute when Python starts in a
#: folder that exists (measured on Python 3.10), but relative when an archive is put on
#: ``sys.path`` by hand, and a later change of working directory would then lose it. And relative
#: with NOTHING to read it against when LODESTAR is started by a relative path from a folder that
#: is already gone: Python keeps the name as given, ``resolve()`` raised ``FileNotFoundError``
#: here and LODESTAR did not start (R10: measured on Python 3.10 and 3.13). Then no folder beside
#: LODESTAR is a place (:func:`_archive`, :func:`_checkout`), and :func:`capability` says why in
#: the system's own words for it (:data:`_HERE_UNREAD`, empty while the place is known).
try:
    _HERE: Path | None = Path(__file__).resolve()
    _HERE_UNREAD = ""
except OSError as _unread:
    _HERE, _HERE_UNREAD = None, _unread.strerror or type(_unread).__name__

_NOWHERE = (
    "The .mpp converter was not looked for: Marco was started by a relative path from a "
    "folder that cannot be read ({why}), so it cannot tell which folder it is in — start "
    "Marco again from a folder that exists."
)
_XML_WAY = (
    "Or load the schedule with none of this: in MS Project choose File > Save As > XML Format "
    "and load that .xml file, which needs nothing but Python."
)
#: A Java is asked its version in a private folder of its own, as a .mpp is converted in one:
#: with none to be made, no Java can be asked — and no Java, no setting, is at fault.
_NO_ROOM = (
    "No temporary folder could be made ({why}): Java is asked its version in one, and a .mpp is "
    "converted in one. Check the disk and the TEMP folder."
)
_JAVA_WAY = (
    f"Install Java {MIN_JAVA} or newer, or set MARCO_JAVA to its java program (no admin "
    f"rights? extract a portable Java {MIN_JAVA}+ zip into a folder named jre beside Marco), "
    "and keep the mpxj folder beside Marco."
)
#: What a refusal of the unpinned Java search adds for every setting it passed over for naming a
#: folder by no full path (:func:`_passed_over`): the product's own words (ADR-0556's
#: ``_no_java_reason``), in LODESTAR's voice.
_PASSED_OVER = (
    "Passed over: {named} — each names a folder by a path that is not a full path on this "
    "system, which would be read from whatever folder Marco was started in. Give the full "
    "path."
)
_MPXJ_WAY = (
    "Keep the whole mpxj folder (classes and lib) beside Marco.pyz, or set MARCO_MPXJ to "
    f"it; a native .mpp also needs Java {MIN_JAVA} or newer."
)
_RESAVE_WAY = (
    "Open the schedule in MS Project and save it again, or save it as XML (File > Save As > XML "
    "Format) and load that file."
)
_PART_WAY = (
    "Save the part of the schedule the slide needs as a file of its own in MS Project and load "
    "that."
)
_OTHERS = "can be changed by another user of this computer"
_STOPPING = "Marco is stopping, so the .mpp was not converted."
_BUSY = (
    "{shown} was not converted: another .mpp is being converted right now, and Marco "
    "converts one at a time. Load it again once that one is done."
)
#: A private folder that could not be removed — said to the upload it belonged to, on the
#: stopped page and in the console on the way out (:func:`left_behind`).
_LEFT_BEHIND = (
    "The temporary folder {folder} could not be removed ({why}); it holds a copy of the "
    "schedule — delete that folder by hand."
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
#: The Java throwables a message may NAME, by package: what the vendored converter and the JDK
#: were measured to print when a conversion fails (61 failing conversions of truncated and
#: corrupted reference files, a non-project OLE2 file, a starved heap, a broken class path), the
#: launcher's own failures, and their near kin. Nothing else is ever named: a message that spans
#: lines can put ANY dotted word where a class name stands, and stderr can quote the schedule, so
#: a name reaches the operator only as THIS table spells it. The bridge's tests ask a real JVM
#: that every entry is a Throwable it can load.
_NAMEABLE: dict[str, tuple[str, ...]] = {
    "java.lang": (
        "AbstractMethodError",
        "ArithmeticException",
        "ArrayIndexOutOfBoundsException",
        "ArrayStoreException",
        "ClassCastException",
        "ClassFormatError",
        "ClassNotFoundException",
        "Error",
        "Exception",
        "ExceptionInInitializerError",
        "IllegalArgumentException",
        "IllegalStateException",
        "IncompatibleClassChangeError",
        "IndexOutOfBoundsException",
        "InternalError",
        "LinkageError",
        "NegativeArraySizeException",
        "NoClassDefFoundError",
        "NoSuchFieldError",
        "NoSuchMethodError",
        "NullPointerException",
        "NumberFormatException",
        "OutOfMemoryError",
        "RuntimeException",
        "SecurityException",
        "StackOverflowError",
        "StringIndexOutOfBoundsException",
        "UnsatisfiedLinkError",
        "UnsupportedClassVersionError",
        "UnsupportedOperationException",
        "VerifyError",
    ),
    "java.io": (
        "EOFException",
        "FileNotFoundException",
        "IOError",
        "IOException",
        "UTFDataFormatException",
        "UncheckedIOException",
        "UnsupportedEncodingException",
    ),
    "java.nio": ("BufferOverflowException", "BufferUnderflowException"),
    "java.nio.charset": (
        "CharacterCodingException",
        "MalformedInputException",
        "UnmappableCharacterException",
    ),
    "java.nio.file": ("AccessDeniedException", "FileSystemException", "NoSuchFileException"),
    "java.util": (
        "ConcurrentModificationException",
        "MissingResourceException",
        "NoSuchElementException",
    ),
    "java.util.zip": ("DataFormatException", "ZipException"),
    # (not ProjectCalendarException: in MPXJ that is a calendar's exception DAY, not a Throwable)
    "org.mpxj": ("MPXJException",),
    "org.apache.poi": (
        "EmptyFileException",
        "EncryptedDocumentException",
        "OldFileFormatException",
        "UnsupportedFileFormatException",
    ),
    "org.apache.poi.hpsf": (
        "HPSFException",
        "HPSFRuntimeException",
        "IllegalPropertySetDataException",
        "MissingSectionException",
        "NoPropertySetStreamException",
        "UnexpectedPropertySetTypeException",
    ),
    "org.apache.poi.poifs.filesystem": ("NotOLE2FileException", "OfficeXmlFileException"),
    "org.apache.poi.util": ("RecordFormatException",),
}
_NAMEABLE_CLASSES = frozenset(
    f"{package}.{name}" for package, names in _NAMEABLE.items() for name in names
)
#: The class a JVM names where it reports a throwable: after ``Exception in thread "…"``, after
#: ``Caused by:``, or alone on an indented line (a launcher error). A stack frame (``\tat …``)
#: has no dotted name in that position, so it never matches. What matches is only a CANDIDATE:
#: it is named when it is in :data:`_NAMEABLE_CLASSES`, never otherwise.
_THROWN = re.compile(
    r'^(?:Exception in thread "[^"\n]*" |Caused by: |[ \t]+)'
    r"((?:[a-z_][\w$]*\.)+[A-Z][\w$]*)(?::[ \t]*([^\n]*))?$",
    re.MULTILINE,
)
#: The line of a ``java -version`` banner that states the version. Anchored at the line's start:
#: a JVM first echoes ``Picked up JAVA_TOOL_OPTIONS: …``, which carries digits of its own.
_VERSION_LINE = re.compile(r'^[ \t]*\S+ version "([^"\n]*)"', re.MULTILINE)

#: The conversions THIS process is running: each private folder, and its converter once started.
#: A conversion adds and removes its own entry; :func:`stop` ends them all.
_LIVE: dict[str, subprocess.Popen[bytes] | None] = {}
_LIVE_CHANGED = threading.Condition()
#: Set by :func:`stop`: no conversion starts after it.
_STOPPED = threading.Event()
#: Each private folder a conversion (or :func:`stop`) could not remove, REMEMBERED until it is
#: gone — so that :func:`stop` can still name it once its conversion has ended (G47). Kept, as
#: :data:`_LIVE` is, under :data:`_LIVE_CHANGED`.
_LEFT: dict[str, None] = {}
#: Held by the ONE conversion that runs: a second is refused by name, never queued (G31).
_CONVERTING = threading.Lock()


class BridgeError(ValueError):
    """A native ``.mpp`` could not be converted; the message says why and what to do."""


@dataclass(frozen=True)
class Capability:
    """Whether a native ``.mpp`` can be converted on this machine, and what would do it.

    ``java`` and ``mpxj`` are the program and the converter folder a conversion would use, each
    ``None`` unless it was found and is usable. ``reason`` is empty exactly when ``available``;
    otherwise it is a full sentence for the operator that names the fix. ``fingerprint`` is the
    SHA-256 of the converter's class file when ``mpxj`` is the pinned converter (:data:`_PIN`),
    ``""`` otherwise; it names the converter and takes no part in comparing two capabilities.
    """

    available: bool
    java: str | None
    mpxj: Path | None
    reason: str
    fingerprint: str = field(default="", compare=False)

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


@dataclass(frozen=True)
class Converter:
    """The converter a ``.mpp`` was read with: its folder and its class file's SHA-256 (``""``
    when not known). A path and a hash — no schedule content — but a path can hold the account's
    name, so it is said on the console and the page only, never in an export or a record."""

    path: str
    sha256: str

    def said(self) -> str:
        """The sentence that names it (the page and the console say the same words)."""
        if not self.sha256:
            return f"Read with the .mpp converter at {self.path}."
        return (
            f"Read with the .mpp converter at {self.path} (MpxjToMspdi.class sha256 "
            f"{self.sha256[:16]}…), {_BUILT_WITH}."
        )


# ── is it this user's own? (POSIX) ───────────────────────────────────────────────────────────


def _owners_own_group(uid: int, gid: int) -> bool:
    """Whether group ``gid`` is the PRIVATE group of account ``uid``: named after it, its primary
    group, the primary group of no OTHER account, and listing nobody else — the per-user group
    most Linux systems give every account, under which a umask of 002 makes the owner's folders
    group-writable. A primary group is listed in no member list, so the password database is read
    whole for any other account that has it (``useradd -g alice bob``) — the database as the
    system enumerates it: a directory service that does not (SSSD's default) is not seen
    (UNVERIFIED)."""
    try:
        import grp  # POSIX only, like every caller of this function
        import pwd

        owner = pwd.getpwuid(uid)
        group = grp.getgrgid(gid)
        accounts = pwd.getpwall()
    except (ImportError, KeyError, OSError):  # an id with no name cannot be vouched for
        return False
    return (
        owner.pw_gid == gid
        and group.gr_name == owner.pw_name
        and set(group.gr_mem) <= {owner.pw_name}
        and all(account.pw_uid == uid for account in accounts if account.pw_gid == gid)
    )


def _acl(place: Path, attribute: str) -> list[tuple[int, int, int]]:
    """The entries ``(tag, permissions, id)`` of one POSIX ACL of ``place``, as Linux keeps it
    (an extended attribute: version 2, then 8-byte entries, little-endian); ``[]`` when there is
    none, or this platform reads none (macOS ACLs are not read: UNVERIFIED). Raises ``OSError``
    when it cannot be read or is no such ACL — a place that cannot be vouched for."""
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
    if any(tag not in _ACL_TAGS for tag, _perm, _who in entries):
        raise OSError(errno.EINVAL, f"{attribute} is not a POSIX ACL")
    return entries


def _acl_lets_others_write(
    entries: list[tuple[int, int, int]], st: os.stat_result, me: int
) -> bool:
    """Whether an ACL gives write — through its mask, as the kernel applies it — to anyone but
    ``me`` and root: a named user, a group (named, or the owning one) that is not the owner's
    own, or everyone else. A named entry that may only read, or whose write the mask takes away,
    gives none."""
    mask = next((perm for tag, perm, _who in entries if tag == _ACL_MASK), 7)
    for tag, perm, who in entries:
        if tag in (_ACL_USER, _ACL_GROUP_OBJ, _ACL_GROUP):
            perm &= mask
        if not perm & _ACL_WRITE:
            continue
        if tag == _ACL_USER and who not in (me, 0):
            return True
        if tag == _ACL_GROUP_OBJ and not _owners_own_group(st.st_uid, st.st_gid):
            return True
        if tag == _ACL_GROUP and not _owners_own_group(st.st_uid, who):
            return True
        if tag == _ACL_OTHER:
            return True
    return False


def _open_to_others(place: Path, st: os.stat_result, me: int, *, above: bool) -> bool:
    """Whether a user other than ``me`` (or root) can change this place: its owner is someone
    else, or the world, a group that is not the owner's own, or an entry of its ACL (Linux) may
    write it — or, a folder, its DEFAULT ACL would let them write what is made in it later. With
    an ACL the mode's group bits are its MASK, so the entries say who may write. For a folder
    ABOVE the place judged, the sticky bit keeps others from renaming what they do not own, so
    any write it grants others is allowed there. An ACL that cannot be read vouches for nothing."""
    if st.st_uid not in (me, 0):
        return True
    if above and st.st_mode & stat.S_ISVTX:
        return False
    if st.st_mode & stat.S_IWOTH:
        return True
    try:
        access = _acl(place, _ACCESS_ACL)
        default = _acl(place, _DEFAULT_ACL) if stat.S_ISDIR(st.st_mode) else []
    except OSError:
        return True
    if access:
        if _acl_lets_others_write(access, st, me):
            return True
    elif st.st_mode & stat.S_IWGRP and not _owners_own_group(st.st_uid, st.st_gid):
        return True
    return _acl_lets_others_write(default, st, me)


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


def _foreign_writer(*targets: Path) -> str:
    """``""`` when no user of this computer but this one (and root) can change any of ``targets``
    — each judged at its REAL path (a link is followed to what it names): the file or folder
    itself, then every folder above it. Otherwise the first place another user CAN change, which
    is named to the operator; a place that cannot be looked at is named too (it cannot be vouched
    for). POSIX only: Windows ACLs are not read, so there it is ``""`` (UNVERIFIED)."""
    if os.name == "nt":
        return ""
    me = os.geteuid()
    judged: set[tuple[str, bool]] = set()
    for target in targets:
        try:
            links = _links_on_the_way(target)
        except OSError:
            return os.path.abspath(target)  # a loop: what it names cannot be vouched for
        for link in links:  # C6 (session 2): every link met on the way — its owner, its folders
            try:
                owner = os.lstat(link).st_uid
            except OSError:
                return str(link)
            if owner not in (0, me):  # its owner may replace it — in a sticky folder too
                return str(link)
            for place in (link.parent, *link.parent.parents):  # a link's own mode means nothing
                if (str(place), True) in judged:
                    continue
                judged.add((str(place), True))
                try:
                    st = os.lstat(place)
                except OSError:
                    return str(place)
                if _open_to_others(place, st, me, above=True):
                    return str(place)
        real = Path(os.path.realpath(target))
        for place, above in ((real, False), *((up, True) for up in real.parents)):
            if (str(place), above) in judged:
                continue
            judged.add((str(place), above))
            try:
                st = os.lstat(place)
            except OSError:
                return str(place)
            if _open_to_others(place, st, me, above=above):
                return str(place)
    return ""


def _everything_under(folder: Path) -> list[Path]:
    """Every folder and file under ``folder`` (not ``folder`` itself), a link followed where it
    leads as the JVM follows it — each real folder entered once, so a link that loops ends the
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
        names = sorted(os.listdir(real))  # an OSError here is the caller's: nothing to vouch for
        for name in names:
            child = current / name
            found.append(child)
            pending.append(child)
    return found


def _loaded_from(home: Path) -> list[Path]:
    """Everything the JVM may load code from in a converter folder, as ``-cp classes:lib/*``
    reads it: ``classes`` and every folder and file under it, ``lib``, and every entry of ``lib``
    whose name ends in ``.jar`` in ANY case — on Linux ``lib/*`` takes ``.jar`` and ``.JAR``,
    hidden names too, and a FOLDER so named as a folder of classes (measured, JDK 21); Windows may
    match without regard to case, so every case is judged — a folder all the way down. A jar's own
    manifest ``Class-Path`` is not followed (the vendored jars carry none). Raises ``OSError``
    when a folder of it cannot be listed."""
    lib = home / "lib"
    jars = [lib / name for name in sorted(os.listdir(lib)) if name.lower().endswith(".jar")]
    loaded = [home / "classes", *_everything_under(home / "classes"), lib]
    for jar in jars:
        loaded += [jar, *_everything_under(jar)]
    return loaded


# ── finding the converter ────────────────────────────────────────────────────────────────────


def _unfollowed(named: str, exc: OSError) -> str:
    """Why a RELATIVE path was not followed (R10 — the product's ADR-0553, counted here beside
    it): the folder LODESTAR was started in cannot be read — deleted under it, ``os.getcwd()``
    fails, and with it every reading of a relative path (measured: the ``FileNotFoundError``
    escaped :func:`capability`). ``named`` says which PIN holds the path, AS IT WAS WRITTEN —
    less of a path than the refusals beside this one carry, and of the error only the system's
    own words for it are kept (a relative ``JAVA_HOME``, folder of ``PATH`` or ``LOCALAPPDATA``
    is never read at all, so it never comes here: :func:`_java_candidates`). Then the two things
    that work: the setting written as a full path — the Java a full path names answers with the
    working folder gone, being asked its version in a folder of its own (:func:`_ask_version`) —
    or a working folder that exists to read the relative path from."""
    why = exc.strerror or type(exc).__name__
    return (
        f"{named}, which is read from the folder Marco was started in, and that folder "
        f"cannot be read ({why}) — write it as a full path, or start Marco again from a "
        "folder that exists"
    )


def _archive() -> Path | None:
    """``LODESTAR.pyz`` itself, or ``None`` when LODESTAR runs from source files (a checkout, an
    installed wheel) or cannot tell where it is (:data:`_HERE`): the first ancestor of this module
    that is a FILE — found, not counted, so it does not depend on how deep the module sits."""
    if _HERE is None:
        return None
    for parent in _HERE.parents:
        if os.path.isfile(parent):
            return parent
    return None


def _archive_dir() -> Path | None:
    """The folder that holds ``LODESTAR.pyz``, or ``None`` when LODESTAR runs from source."""
    archive = _archive()
    return archive.parent if archive is not None else None


def _named(path: Path, *names: str) -> bool:
    """Whether ``path`` ends in exactly these names (the platform's own case rule)."""
    tail = (path.name, *(p.name for p in path.parents))[: len(names)]
    return [os.path.normcase(n) for n in tail] == [os.path.normcase(n) for n in reversed(names)]


def _checkout() -> Path | None:
    """The repository checkout LODESTAR runs from, recognised by its EXACT layout, or ``None``:
    the archive is ``<repo>/marco/Marco.pyz`` — or, from source, this module is
    ``<repo>/src/schedule_forensics/lodestar/mpp_bridge.py`` — and ``<repo>`` carries the
    archive's builder (``tools/lodestar/build_lodestar.py``). No other folder is ever looked at."""
    if _HERE is None:
        return None
    archive = _archive()
    if archive is not None:
        if not _named(archive, "marco", "Marco.pyz"):
            return None
        repo = archive.parents[1]
    elif _named(_HERE, "src", "schedule_forensics", "lodestar", "mpp_bridge.py"):
        repo = _HERE.parents[3]
    else:
        return None
    return repo if os.path.isfile(repo.joinpath(*_CHECKOUT_MARK)) else None


def _full(place: str | os.PathLike[str]) -> bool:
    """Whether ``place`` is a FULL path on THIS platform — pathlib's rule (on Windows a drive
    AND a root), never ``os.path.isabs``, which on Windows before Python 3.13 calls ``/`` and
    ``\\Users\\x`` absolute though Windows reads them on the working folder's drive. A root or a
    setting that is not one names a folder of the working folder, whatever is there (on POSIX
    each Windows install folder is one relative name; ``.`` and an empty entry of ``PATH`` are
    the working folder itself), so it is never looked in. The product's ``_absolute_here`` is
    the same rule (ADR-0556)."""
    return Path(place).is_absolute()


def _install_roots() -> list[Path]:
    """Polaris²'s install folders as its installers name them: ``%LOCALAPPDATA%\\ScheduleForensics``
    (``template.ps1``), ``~/.local/share/ScheduleForensics`` (``template.sh``) and
    ``~/Library/Application Support/ScheduleForensics`` (``template.command``). Full paths only
    (:func:`_full`) — a relative setting would mean the folder LODESTAR happens to be started in."""
    roots: list[Path] = []
    local = os.environ.get("LOCALAPPDATA")
    if local and _full(local):
        roots.append(Path(local) / _INSTALL_FOLDER)
    if os.name != "nt":
        home = os.path.expanduser("~")
        if _full(home):
            roots.append(Path(home) / ".local" / "share" / _INSTALL_FOLDER)
            roots.append(Path(home) / "Library" / "Application Support" / _INSTALL_FOLDER)
    return roots


def _converter_places() -> list[Path]:
    """Where an unpinned converter may be, in the order they are looked at — and nowhere else."""
    places: list[Path] = []
    folder = _archive_dir()
    if folder is not None:
        places += [folder / "mpxj", folder / "tools" / "mpxj"]
    repo = _checkout()
    if repo is not None:
        places.append(repo / "tools" / "mpxj")
    places += [root / "tools" / "mpxj" for root in _install_roots()]
    return places


def _mpxj_pinned() -> bool:
    return any(os.environ.get(var) for var in _MPXJ_PINS)


def _sha256(path: Path) -> str:
    """The SHA-256 of a file, read a chunk at a time (``hashlib.file_digest`` is Python 3.11+).
    Raises ``OSError`` when it cannot be read."""
    digest = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(_HASH_CHUNK), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _identity(home: Path, loaded: list[Path]) -> tuple[str, list[str]]:
    """``(the SHA-256 of the folder's class file, how its loaded files differ from the pin)`` —
    an empty list exactly when they are :data:`_PIN`: the same names under the platform's case
    rule (``os.path.normcase``: on Windows a name is one name in any case), nothing missing,
    nothing extra, each file's bytes the pinned ones. ``loaded`` is :func:`_loaded_from`'s list;
    a folder under ``classes`` holds nothing of its own (what is in it is listed), but a FOLDER
    named as a jar is an entry the pin does not have. Two files whose names are ONE name under
    the case rule (a case-sensitive folder on Windows can hold both) are two files to Java and
    one to the pin: they are a difference, so neither goes unhashed (lead ruling R-143 F1), and
    the sentence names every spelling alike, never calling one of them the extra one (R-146:
    which holds the pinned bytes is not judged). Raises ``OSError`` when a file cannot be read:
    what is in it cannot be vouched for."""
    lib = home / "lib"
    found: dict[str, Path] = {}
    spellings: dict[str, list[str]] = {}
    folders: list[str] = []
    for place in loaded:
        if place in (home / "classes", lib):
            continue
        name = place.relative_to(home).as_posix()
        if os.path.isdir(place):
            if place.parent == lib:  # a folder that lib/* reads as a jar: never the pinned file
                folders.append(name)
            continue
        key = os.path.normcase(name)
        found.setdefault(key, place)
        spellings.setdefault(key, []).append(name)
    pinned = {os.path.normcase(name): name for name in _PIN}
    differences = [f"{name}/ is extra" for name in folders]
    for key in sorted(spellings):
        *names, last = sorted(spellings[key])
        if names:  # every spelling named alike: which one holds the pinned bytes is not judged
            differences.append(f"{', '.join(names)} and {last} are spellings of one name")
    differences += [f"{pinned[key]} is missing" for key in sorted(pinned.keys() - found.keys())]
    differences += [
        f"{found[key].relative_to(home).as_posix()} is extra"
        for key in sorted(found.keys() - pinned.keys())
    ]
    own = _sha256(home / "classes" / "MpxjToMspdi.class")
    if not differences:  # the same names: now the same bytes
        for key in sorted(pinned):
            sha = own if pinned[key] == _CLASS else _sha256(found[key])
            if sha != _PIN[pinned[key]]:
                differences.append(f"{pinned[key]} differs")
    return own, differences


#: What :func:`_judge` makes of a found converter folder: run it, refuse it (the search stops
#: there, as every refusal of a found folder always did), or pass it over (not the pinned one).
_USE, _STOP, _PASS = "use", "stop", "pass"


def _judge(home: Path) -> tuple[str, str, str]:
    """``(verdict, sentence, its class file's SHA-256)`` for a converter folder that holds
    ``classes/MpxjToMspdi.class``: today's checks in today's order — each a refusal that STOPS
    the search with its own sentence — THEN its identity (:func:`_identity`): the pinned
    converter is used; any other is :data:`_PASS` with how it differs (the caller decides what a
    pin's difference means)."""
    if os.pathsep in str(home):  # the JVM would read the folder's path as two class-path entries
        return (
            _STOP,
            (
                f"The .mpp converter at {home} cannot be used: Java's class path cannot name a "
                f"folder whose path contains {os.pathsep!r}. Move the mpxj folder."
            ),
            "",
        )
    lib = home / "lib"
    try:
        loaded = _loaded_from(home) if os.path.isdir(lib) else []
    except OSError as exc:  # named, as every place that is refused is
        return _STOP, _unvouched(home, exc), ""
    jars = [p for p in loaded if p.parent == lib and p.name.lower().endswith(".jar")]
    if not any(os.path.isfile(jar) for jar in jars):
        return (
            _STOP,
            (f"The .mpp converter at {home} is incomplete: its lib folder holds no .jar file."),
            "",
        )
    # everything the JVM may load code from, each judged at its real path with every folder above
    writer = _foreign_writer(home, *loaded)
    if writer:
        return (
            _STOP,
            (
                f"The .mpp converter at {home} cannot be used: {writer} {_OTHERS}, so the "
                "converter is not run. Keep the mpxj folder where only you can change it."
            ),
            "",
        )
    try:
        own, differences = _identity(home, loaded)
    except OSError as exc:
        return _STOP, _unvouched(home, exc), ""
    if differences:
        shown = "; ".join(differences[:_DIFFERENCES_SHOWN])
        more = len(differences) - _DIFFERENCES_SHOWN
        return _PASS, shown + (f"; and {more} more" if more > 0 else ""), own
    return _USE, "", own


def _unvouched(home: Path, exc: OSError) -> str:
    unread = exc.filename or "a folder of it"
    return (
        f"The .mpp converter at {home} cannot be used: {unread} cannot be read "
        f"({exc.strerror or type(exc).__name__}), so what is in it cannot be vouched for. "
        "Keep the mpxj folder where only you can change it."
    )


def _find_converter() -> tuple[Path | None, str, str]:
    """``(the converter folder, "", its class file's SHA-256)``, or ``(None, why it cannot be
    used, "")``. The pins first — a pin that is set is the answer: a folder it names that is not
    the pinned converter (:data:`_PIN`) is refused by name and nothing else is tried — then
    :func:`_converter_places` in order: a folder that is not the pinned converter is PASSED OVER
    (only read, never run, changed or removed) and the next is looked at; every other refusal of
    a found folder stops the search, as it always did, its sentence followed by each folder
    passed over before it (R-146 TEXT-1). When nothing is used and something was passed over,
    the sentence names each (its path and its class's SHA-256) and the fix."""
    for var in _MPXJ_PINS:
        pinned = os.environ.get(var)
        if not pinned:
            continue
        try:
            home = Path(os.path.abspath(pinned))
        except OSError as exc:  # a RELATIVE pin, and no working folder to read it from (R10)
            unread = _unfollowed(f"{var} is set to a relative path ({pinned})", exc)
            return None, f"The .mpp converter was not looked for: {unread}.", ""
        if not os.path.isfile(home / "classes" / "MpxjToMspdi.class"):
            return (
                None,
                (
                    f"The .mpp converter was not found: {var} points to {home}, which does not "
                    "hold it (classes/MpxjToMspdi.class). Correct or remove that setting."
                ),
                "",
            )
        verdict, said, own = _judge(home)
        if verdict == _USE:
            return home, "", own
        if verdict == _PASS:  # a pin is the answer: never passed over (lead ruling R-139 Q2)
            return (
                None,
                (
                    f"The .mpp converter at {home}, which {var} points to, is not {_BUILT_WITH} "
                    f"({said}), so it is not run. Correct or remove that setting."
                ),
                "",
            )
        return None, said, ""
    passed: list[str] = []
    for candidate in _converter_places():
        if not os.path.isfile(candidate / "classes" / "MpxjToMspdi.class"):
            continue
        verdict, said, own = _judge(candidate)
        if verdict == _USE:
            return candidate, "", own
        if verdict == _STOP:  # the folders passed over before it are named too (R-146 TEXT-1)
            if passed:
                said += f" Passed over before it, not {_BUILT_WITH}: {'; '.join(passed)}."
            return None, said, ""
        passed.append(f"{candidate} (its MpxjToMspdi.class sha256 {own[:16]}…)")
    if passed:
        return (
            None,
            (
                f"{_NONE_OURS}Marco converts a .mpp only with {_BUILT_WITH}, and the "
                f"converters found are not it, so none was run. Passed over: "
                f"{'; '.join(passed)}. {_KEEP_OURS}"
            ),
            "",
        )
    return (
        None,
        (
            "The .mpp converter was not found: there is no mpxj folder beside Marco (the "
            "folder that holds classes/MpxjToMspdi.class and lib)."
        ),
        "",
    )


def _find_mpxj() -> tuple[Path | None, str]:
    """``(the converter folder, "")``, or ``(None, why it cannot be used)``
    (:func:`_find_converter`, without the fingerprint)."""
    home, why, _own = _find_converter()
    return home, why


def converter_at_start() -> str:
    """The console's line at start: the converter a ``.mpp`` WOULD be converted with — found and
    judged as :func:`capability` finds it, its files hashed, no Java asked — or why none would:
    the refusal's own sentence, said once (lead ruling R-143 X1)."""
    if _HERE is None:
        return _NOWHERE.format(why=_HERE_UNREAD)
    home, why, own = _find_converter()
    if home is None:
        return why
    return f"The .mpp converter is {home} (MpxjToMspdi.class sha256 {own[:16]}…), {_BUILT_WITH}."


# ── finding Java ─────────────────────────────────────────────────────────────────────────────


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


def _java_on_path() -> str | None:
    """``java`` from ``PATH`` — looked for only in the folders ``PATH`` names by a FULL path
    (:func:`_full`): the product's ``_java_on_path`` (ADR-0556), carried here by B7b. A relative
    folder, ``.`` and an EMPTY entry (which POSIX reads as the working folder) are never asked:
    each handed this bridge a ``java`` planted in the folder LODESTAR was started in, which was
    RUN — asked its version — and used (measured by the review of #746). Each full folder is
    asked for its own ``java`` directly, in ``PATH``'s order, so a relative folder before it
    hides nothing; the first found is the answer — ONE candidate, as ``shutil.which`` and the
    product give. An unset ``PATH`` is the system's default one, read as ``shutil.which`` reads
    it (its source, 3.10 and 3.13): ``os.confstr("CS_PATH")`` first, ``os.defpath`` where the
    system has none — and also where it knows the name but gives no value for it (``OSError``,
    which ``shutil.which`` lets escape: :func:`capability` never raises). ``PATH=""`` names no
    folder at all, as there.

    On Windows the standard library's own lookup is kept, as the product keeps it — it reads
    ``PATHEXT``, and asking a folder directly does that differently from one Python version to
    the next — and there it looks in the working folder BEFORE ``PATH`` (read in its source;
    UNVERIFIED by execution: no Windows host builds this). So an answer that is no full path is
    never used: nothing is run from the working folder, though there it is still looked in, and
    a ``java`` there hides ``PATH``'s own from this step (the places after it are still
    searched)."""
    return _program_on_path("java")


def _program_on_path(program: str) -> str | None:
    """``program`` from ``PATH`` by :func:`_java_on_path`'s rule — THE rule, one body for every
    program LODESTAR looks up on ``PATH`` itself (the shortcut's ``gio`` / ``py`` / ``powershell``,
    the Linux browser opener ``xdg-open``: E-08-F1, whose planted ``./gio`` and ``./xdg-open`` ran
    from the working folder): only folders ``PATH`` names by a FULL path are asked — so the working
    folder only where ``PATH`` names it by its full path; on Windows the standard library's lookup,
    and an answer that is no full path is never used. NOT found by it (LS-V2-X2): what the browser
    is opened with on Windows (``os.startfile``, the desktop's own handler for the address) and on
    macOS (``webbrowser``'s ``osascript``, by a BARE name through a shell up to Python 3.13.12 and
    3.14.3): there :func:`clean_own_path` is what keeps the working folder out."""
    if _WINDOWS:
        found = shutil.which(program)
        return found if found and _full(found) else None
    path = os.environ.get("PATH")
    for folder in (_default_path() if path is None else path).split(os.pathsep):
        if _full(folder):
            found = shutil.which(os.path.join(folder, program))
            if found:
                return found
    return None


def _default_path() -> str:
    """The system's default search path, as ``shutil.which`` reads it for an unset ``PATH``; on
    Windows, Windows' own two folders — ``os.defpath`` there is ``.;C:\\bin``: the working folder,
    and a folder that any signed-in user of a default Windows may create."""
    if _WINDOWS:
        root = os.environ.get("SYSTEMROOT") or ""
        root = root if _full(root) else r"C:\Windows"
        return os.pathsep.join((os.path.join(root, "System32"), root))
    try:
        path = os.confstr("CS_PATH")
    except (AttributeError, ValueError, OSError):
        path = os.defpath
    return path or ""


#: ``PATH`` as it was written (``None``: not set), and what :func:`clean_own_path` made of it.
_path_written: tuple[str | None, str] | None = None


def clean_own_path() -> None:
    """Rewrite Marco's own ``PATH`` to the folders it names by a FULL path, in order — once, first
    thing in ``main()``, before anything is started or looked up by name. Then what Marco starts
    (``gio``, PowerShell, Java, the browser's opener) and what the standard library runs by a bare
    name (macOS's ``osascript``) never reach the working folder. ``PATH`` is never left empty:
    ``subprocess`` and the shell read ``""`` as the working folder; with no full folder in it the
    system's default search path stands in. The product's rule, word for word
    (``program_lookup.clean_own_path``, ADR-0561): Marco's archive does not carry that module, and
    ``tests/test_browser_door.py`` holds the two to one answer."""
    global _path_written
    written = os.environ.get("PATH")
    for path in (written or "", _default_path(), os.defpath):
        folders = [folder for folder in path.split(os.pathsep) if folder and _full(folder)]
        if folders:
            break
    cleaned = os.pathsep.join(folders)
    if cleaned != written:  # else nothing to clean — and what an earlier call cleaned is kept
        os.environ["PATH"] = cleaned
        _path_written = (written, cleaned)


def path_as_written() -> str | None:
    """``PATH`` as it was before :func:`clean_own_path` — while ``PATH`` is still what that made of
    it; changed since, it is ``PATH`` itself. What :func:`_passed_over` names folders from."""
    now = os.environ.get("PATH")
    return _path_written[0] if _path_written is not None and now == _path_written[1] else now


def _passed_over() -> list[str]:
    """The settings of the Java search that name a folder by a path that is no FULL path on this
    platform (:func:`_full`), each as written — the product's ``_passed_over`` (ADR-0556):
    ``JAVA_HOME``, the folders of ``PATH`` (an empty entry means the working folder; each named
    once, in ``PATH``'s order), ``LOCALAPPDATA``. The search passed each over: none is looked in,
    except that on Windows the standard library's own ``PATH`` lookup still looks in a relative
    folder — a Java found there is not used (:func:`_java_on_path`). A ``PATH`` set but empty
    names no folder at all, as in the standard library. ``PATH`` is read as it was written: Marco
    cleans its own at startup, which leaves nothing to name (:func:`path_as_written`). Pure: the
    file system is never asked."""
    named: list[str] = []
    java_home = os.environ.get("JAVA_HOME")
    if java_home and not _full(java_home):
        named.append(f"JAVA_HOME ({java_home})")
    path = path_as_written()
    folders = dict.fromkeys(
        folder or "an empty entry" for folder in (path or "").split(os.pathsep) if not _full(folder)
    )
    if path and folders:
        named.append(f"PATH ({', '.join(folders)})")
    local = os.environ.get("LOCALAPPDATA")
    if local and not _full(local):
        named.append(f"LOCALAPPDATA ({local})")
    return named


def _java_candidates(mpxj: Path) -> Iterator[str]:
    """Every unpinned place a Java may be, in the order they are asked — each only where a FULL
    path on this platform names it (:func:`_full`): ``JAVA_HOME``; the folders of ``PATH``
    (:func:`_java_on_path`); a portable ``jre`` beside LODESTAR and beside a converter found in
    one of its places — full by construction (:data:`_HERE` is resolved, and so is every
    converter folder); the install folders. A setting that is no full path names a folder of the
    working folder, whatever is there, so it is passed over — never looked in, nothing there run,
    and so nothing left for R10 to follow when that folder is gone — and named by the refusal
    when no Java is used (:func:`_passed_over`). Lazy — the folder scans run only when
    everything before them failed."""
    java_home = os.environ.get("JAVA_HOME")
    if java_home and _full(java_home):  # a full path: abspath only normalises it, no folder read
        program = _java_in(Path(os.path.abspath(java_home)))
        if program is not None:
            yield program
    on_path = _java_on_path()
    if on_path:
        # a full path already, normalised LEXICALLY: a ".." after a link in a PATH folder then
        # names another file than the one PATH reached (E-08-T3, D-P1 — measured: that file may
        # not exist, and the refusal calls it one "another user can change")
        yield os.path.abspath(on_path)
    folders: list[Path] = []
    archive = _archive_dir()
    if archive is not None:
        folders.append(archive / "jre")
    if not _mpxj_pinned():  # a converter found in one of ITS places brings that place's jre
        folders.append(mpxj.parent / "jre")
    for folder in dict.fromkeys(folders):
        portable = [p for glob in _PORTABLE_JAVA_GLOBS for p in folder.glob(glob)]
        yield from _newest_first([p for p in portable if os.path.isfile(p)])
    scanned: list[Path] = []
    local = os.environ.get("LOCALAPPDATA")
    user_roots = (
        [Path(local) / "Programs" / vendor for vendor in _USER_JAVA_VENDORS] if local else []
    )
    # A root that is no full path on THIS platform is never looked in — no isdir, no glob,
    # nothing run: it names a folder of the working folder, whatever is there. On POSIX each
    # Windows install folder is one relative name, on Windows "/" is the root of the working
    # folder's drive, and a relative LOCALAPPDATA is relative anywhere (as _install_roots rules).
    for root in (*user_roots, *_WINDOWS_JAVA_ROOTS):
        if _full(root) and os.path.isdir(root):
            scanned.extend(p for p in root.glob("*/bin/java.exe") if os.path.isfile(p))
    if _full(_POSIX_ROOT):
        for glob in _POSIX_JAVA_GLOBS:
            scanned.extend(p for p in _POSIX_ROOT.glob(glob) if os.path.isfile(p))
    yield from _newest_first(scanned)


def _java_major(banner: str) -> int | None:
    """The major version a ``java -version`` banner states (``"1.8.0_292"`` is Java 8,
    ``"21.0.4"`` and ``"22-ea"`` are 21 and 22), or ``None`` when it states none."""
    line = _VERSION_LINE.search(banner)
    numbers = re.match(r"(\d+)(?:\.(\d+))?", line.group(1)) if line else None
    if numbers is None:
        return None
    first, second = int(numbers.group(1)), numbers.group(2)
    return int(second) if first == 1 and second is not None else first


def _put_away(folder: str) -> None:
    """Remove a version question's folder. ``java -version`` leaves it empty (measured, OpenJDK
    21), so one ``rmdir`` does; whatever a JVM was told to write there (a log a relative ``-Xlog``
    names) goes with it (:func:`_remove`). It never holds a copy of the schedule, and what cannot
    be removed — or what a LODESTAR stopped mid-question leaves — is :func:`sweep`'s: it bears
    the name a conversion's folder does."""
    try:
        os.rmdir(folder)
    except OSError:
        _remove(folder)


def _ask_version(java: str) -> tuple[int | None, str]:
    """``(major, "")`` from ``<java> -version``, or ``(None, why it could not be read)``.

    Asked in a private folder of its own, made as a conversion's is and removed afterwards —
    never the working folder: a JVM reads its working folder when it starts (a ``.hotspotrc``
    there is seen: measured, OpenJDK 21), and does not start at all when that folder is gone
    ("Could not determine current working directory"), which once refused a Java named by a
    CORRECT full path as one whose version could not be read. Raises :class:`BridgeError` when
    no such folder can be made — which is no Java's fault."""
    try:
        folder = tempfile.mkdtemp(prefix=_TMP_PREFIX)
    except OSError as exc:
        raise BridgeError(_NO_ROOM.format(why=exc.strerror or type(exc).__name__)) from exc
    try:
        done = subprocess.run(  # nosec B603  # fixed argv, shell=False, a java judged above
            [java, "-version"],
            stdin=subprocess.DEVNULL,
            capture_output=True,
            timeout=VERSION_TIMEOUT_S,
            check=False,
            creationflags=_NO_WINDOW,
            cwd=folder,
        )
    except subprocess.TimeoutExpired:
        return None, f"it did not answer within {VERSION_TIMEOUT_S} seconds"
    except (OSError, subprocess.SubprocessError):
        return None, "it could not be started"
    finally:
        _put_away(folder)
    # the banner is on stderr; some launchers use stdout
    major = _java_major((done.stderr + b"\n" + done.stdout).decode("utf-8", "replace"))
    return (major, "") if major is not None else (None, "it printed no version")


def _examine(real: str) -> tuple[int | None, str]:
    """What the Java at ``real`` (a real path) is: ``(its major version, "")``, or ``(None, why
    it was not used)``. One that another user can change is NOT RUN — not even asked its version,
    which would run it."""
    writer = _foreign_writer(Path(real))
    if writer:
        return None, f"{writer} {_OTHERS}, so it was not run"
    major, unread = _ask_version(real)
    if major is None:
        return None, f"its version could not be read ({unread})"
    return major, ""


def _pinned_java(var: str, pinned: str) -> tuple[str | None, str]:
    """``(the program, "")`` for a Java pin that may be used, else ``(None, why not)`` — the pin
    is the answer either way: no other Java is tried in its place."""
    try:
        named = os.path.abspath(pinned)
    except OSError as exc:  # a RELATIVE pin, and no working folder to read it from (R10)
        return None, _unfollowed(f"{var} is set to a relative path ({pinned})", exc)
    program = named if os.path.isfile(named) else _java_in(Path(named))
    if program is None:
        return None, f"{var} points to {named}, which is not a Java program"
    real = os.path.realpath(program)
    major, why = _examine(real)
    if major is None:
        return None, f"{var} points to {real}, but {why}"
    if major < MIN_JAVA:
        return None, f"{var} points to {real}, which is Java {major}"
    return real, ""


def capability() -> Capability:
    """Look for the converter, then for a Java that can run it — now, every time it is called
    (a Java installed while LODESTAR runs is found by the next call; nothing is remembered).
    One ``java -version`` per candidate asked, normally one, each in a private folder of its own.
    Never raises, prints nothing."""
    if _HERE is None:  # started by a relative path from a folder already gone (R10): see _HERE
        return Capability(False, None, None, f"{_NOWHERE.format(why=_HERE_UNREAD)} {_XML_WAY}")
    mpxj, missing, own = _find_converter()
    if mpxj is None:
        # the passed-over refusal already names its one fix (keep ours beside LODESTAR.pyz):
        # never, beside it, the general advice that invites a pin (lead ruling R-143 X1)
        way = "" if missing.startswith(_NONE_OURS) else f"{_MPXJ_WAY} "
        return Capability(False, None, None, f"{missing} {way}{_XML_WAY}")
    try:
        return replace(_java_for(mpxj), fingerprint=own)
    except BridgeError as unasked:  # no folder to ask a Java in (_ask_version): no Java's fault
        return Capability(False, None, mpxj, f"{unasked} {_XML_WAY}", own)


def _java_for(mpxj: Path) -> Capability:
    """:func:`capability`'s second half: the Java pins, then every unpinned candidate in order.
    When none of them is used, the refusal says the first one found and what was wrong with it
    (or that none was found), then names every setting the search passed over for naming a
    folder by no full path (:func:`_passed_over`) — on EVERY such refusal: the product names
    them only when it finds no Java, because it never asks a version; here a Java found but too
    old would otherwise hide the setting the operator meant. A pin's refusal names none: a pin
    is the answer, and nothing after it was consulted. Raises :class:`BridgeError` when no Java
    can be asked at all (:func:`_ask_version`)."""
    need = f"the .mpp converter needs Java {MIN_JAVA} or newer."
    for var in _JAVA_PINS:
        pinned = os.environ.get(var)
        if pinned:
            java, problem = _pinned_java(var, pinned)
            if java is not None:
                return Capability(True, java, mpxj, "")
            reason = f"{problem}; {need} Correct or remove that setting. {_JAVA_WAY} {_XML_WAY}"
            return Capability(False, None, mpxj, reason)
    first_problem = ""
    asked: set[str] = set()
    for java in _java_candidates(mpxj):
        real = os.path.realpath(java)
        if real in asked:  # JAVA_HOME, PATH and a scan often name one and the same program
            continue
        asked.add(real)
        major, why = _examine(real)
        if major is not None and major >= MIN_JAVA:
            return Capability(True, real, mpxj, "")
        problem = (
            f"Java {major} was found at {real}"
            if major is not None
            else f"Java was found at {real}, but {why}"
        )
        first_problem = first_problem or problem
    found = first_problem or (
        "No Java runtime was found (checked MARCO_JAVA, SF_JAVA, JAVA_HOME, PATH, a jre "
        "folder beside Marco and the standard install folders)"
    )
    passed = _passed_over()
    said = f" {_PASSED_OVER.format(named='; '.join(passed))}" if passed else ""
    return Capability(False, None, mpxj, f"{found}; {need}{said} {_JAVA_WAY} {_XML_WAY}")


# ── one conversion ───────────────────────────────────────────────────────────────────────────


def _shown(name: str) -> str:
    """The operator's file name as a message may carry it: its last path part, printable, short."""
    base = re.split(r"[\\/]", name)[-1]
    clean = " ".join("".join(ch if ch.isprintable() else " " for ch in base).split())
    if len(clean) > 80:
        clean = clean[:79] + "…"
    return clean or "the file"


def _remove(folder: str) -> None:
    """Remove ``folder`` and everything in it — never half: an interruption (Ctrl+C) that lands
    part-way through (``shutil.rmtree`` is many system calls) does not abandon the removal, which
    is taken up again and finished first; then the interruption goes on. (A few times at most: a
    removal interrupted again and again is left to the next :func:`sweep`.) What cannot be
    removed stays, silently, for the caller to look at: every folder removed here is named as
    :func:`sweep` takes one, so what stays is sweep's."""
    interrupted: BaseException | None = None
    for _attempt in range(_REMOVE_TRIES):
        try:
            shutil.rmtree(folder, ignore_errors=True)
        except OSError:
            break
        except BaseException as exc:  # KeyboardInterrupt and its kind: finish first
            interrupted = interrupted or exc
            continue
        break
    if interrupted is not None:
        raise interrupted


def left_behind(folder: str, why: str = "") -> str:
    """The sentence that names a private folder that could not be removed, and what to do: a copy
    of the schedule left on disk is said, never kept quiet — to the upload it belonged to
    (:func:`_discard`, with the system's reason), and on every way out LODESTAR takes, for each
    folder :func:`stop` returns (the stopped page, the console)."""
    return _LEFT_BEHIND.format(folder=folder, why=why or "it is still there")


def _discard(holder: tempfile.TemporaryDirectory[str]) -> str:
    """Remove the private directory. ``""`` once it is gone; otherwise the sentence that names
    it (:func:`left_behind`). An interruption that lands part-way does not leave it half-removed:
    ``TemporaryDirectory`` gives up its own safety net when its clean-up STARTS, so the removal
    is finished here (:func:`_remove`), then the interruption goes on."""
    why = ""
    try:
        for attempt in range(_DISCARD_TRIES):
            if attempt:
                time.sleep(_DISCARD_WAIT_S * attempt)
            try:
                holder.cleanup()
            except OSError as exc:
                why = exc.strerror or type(exc).__name__
            if not os.path.lexists(holder.name):
                return ""
    except BaseException:
        _remove(holder.name)
        raise
    return left_behind(holder.name, why)


@contextmanager
def _private_dir() -> Iterator[Path]:
    """A directory only this user can read, listed as live while the block runs and removed when
    it ends on EVERY path. One that could not be removed is told to the caller
    (:func:`_discard`'s sentence) AND remembered (:data:`_LEFT`) until it is gone, so that
    :func:`stop` names it too."""
    with _LIVE_CHANGED:
        if _STOPPED.is_set():
            raise BridgeError(_STOPPING)
        try:
            holder = tempfile.TemporaryDirectory(prefix=_TMP_PREFIX)
        except OSError as exc:
            raise BridgeError(
                "The .mpp could not be converted: no temporary folder could be made "
                f"({exc.strerror or type(exc).__name__}). Check the disk and the TEMP folder, "
                "then load the file again."
            ) from exc
        _LIVE[holder.name] = None
    try:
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
    finally:
        with _LIVE_CHANGED:
            _LIVE.pop(holder.name, None)
            if os.path.lexists(holder.name):  # its removal failed: no longer live, not forgotten
                _LEFT[holder.name] = None
            _LIVE_CHANGED.notify_all()


def _kill(proc: subprocess.Popen[bytes]) -> None:
    """Kill a converter and every process it started. On POSIX the converter heads a session —
    so a process group — of its own and the whole group is killed: a ``java`` that is a WRAPPER
    running the JVM as its child (a shim that does not exec) goes with that JVM. A process that
    LEFT the group (``setsid``, a daemon) is not reached. On Windows the converter itself is
    killed (``TerminateProcess``) and a process it started is not (UNVERIFIED)."""
    if os.name != "nt" and proc.returncode is None:  # not reaped: its group still bears its id
        with suppress(OSError):  # the group is gone already
            os.killpg(proc.pid, signal.SIGKILL)
    with suppress(OSError):  # it ended on its own meanwhile
        proc.kill()


def _let_go(proc: subprocess.Popen[bytes]) -> None:
    """After :func:`_kill`: reap the converter and read its pipes to their end — for at most
    :data:`_KILL_WAIT_S`, never longer, because a process that left its group can hold them open
    for as long as it lives. Then the pipes are closed (POSIX; on Windows the threads that read
    them hold them) and the converter itself is waited for, as briefly."""
    try:
        proc.communicate(timeout=_KILL_WAIT_S)
        return
    except (subprocess.TimeoutExpired, OSError, ValueError):  # still held, or closed already
        pass
    if os.name != "nt":
        for pipe in (proc.stdout, proc.stderr):
            if pipe is not None:
                with suppress(OSError):
                    pipe.close()
    with suppress(subprocess.TimeoutExpired):
        proc.wait(timeout=_KILL_WAIT_S)


class _Overrun(Exception):
    """The converter's output passed :data:`MAX_SCHEDULE_BYTES` while the converter was still
    running; ``size`` is what it was seen to reach — a lower bound of what it converts to."""

    def __init__(self, size: int) -> None:
        super().__init__(size)
        self.size = size


def _written(path: Path) -> int:
    """How many bytes are at ``path`` right now (0 while there is nothing there yet)."""
    try:
        return os.stat(path).st_size
    except OSError:
        return 0


def _converter(argv: list[str], tmp: Path) -> tuple[int, bytes]:
    """Start the converter in ``tmp`` and wait for it: ``(its exit code, its stderr)``. This is
    ``subprocess.run`` — a hard timeout, the process killed on ANY way out (the timeout, Ctrl+C,
    a termination signal raised as one) — with four things more: while it runs it is listed as
    live, so :func:`stop` can end it from another thread; it heads a process group of its own, so
    that a kill reaches every process it started (:func:`_kill`); no wait after a kill is
    open-ended (:func:`_let_go`) — ``subprocess.run`` waits for the pipes to close, which a
    wrapper's JVM held 20 s past a 2 s cap (measured, the stage-A re-check); and its output is
    WATCHED while it runs: the wait is ``communicate()`` with a short timeout (:data:`_WATCH_S`),
    in a loop, on THIS thread — no thread is added, so no thread's traceback can quote the file —
    the output's size read between, and a converter past :data:`MAX_SCHEDULE_BYTES` at one look
    and still running at the next is stopped and :class:`_Overrun` raised (one that has merely
    finished writing and is exiting is let finish, and is judged by the size it leaves)."""
    with _LIVE_CHANGED:
        if _STOPPED.is_set():
            raise BridgeError(_STOPPING)
        proc = subprocess.Popen(  # nosec B603  # fixed argv, shell=False, validated paths
            argv,
            stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            creationflags=_NO_WINDOW | _NEW_GROUP,
            start_new_session=True,  # POSIX: a process group (and no terminal) of its own
            cwd=tmp,  # a crashing JVM writes its logs into its working directory
        )
        _LIVE[str(tmp)] = proc
    output = tmp / _OUTPUT_NAME
    deadline = monotonic() + CONVERT_TIMEOUT_S
    past = 0  # the size seen past the cap at the last look (0 while within it)
    try:
        try:
            while True:
                try:
                    wait = max(0.0, min(_WATCH_S, deadline - monotonic()))
                    _out, err = proc.communicate(timeout=wait)
                    break
                except subprocess.TimeoutExpired:
                    if past:  # past the cap at the last look, and still running at this one
                        raise _Overrun(max(past, _written(output))) from None
                    if monotonic() >= deadline:
                        raise
                    size = _written(output)
                    past = size if size > MAX_SCHEDULE_BYTES else 0
        except BaseException:  # the timeout, the cap, Ctrl+C, anything: the JVM goes first
            _kill(proc)
            _let_go(proc)
            raise
    finally:
        with _LIVE_CHANGED:
            if str(tmp) in _LIVE:
                _LIVE[str(tmp)] = None
    return proc.returncode, err


def _failure(code: int, stderr: str, shown: str, java: str, mpxj: Path) -> str:
    """The sentence for a converter that exited ``code`` — from its exit code and the CLASSES of
    what the JVM threw as :data:`_NAMEABLE` spells them, never from the JVM's own text (which can
    quote the file, and can make any word look like a class name)."""
    thrown = [
        (found.group(1), (found.group(2) or "").strip())
        for found in _THROWN.finditer(stderr)
        if found.group(1) in _NAMEABLE_CLASSES
    ]
    classes = {name for name, _said in thrown}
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
    if "java.lang.OutOfMemoryError" in classes:
        return (
            f"The .mpp converter ran out of memory on {shown} (it is limited to {HEAP_MB} MB). "
            "Save the schedule from MS Project as XML (File > Save As > XML Format) and load "
            "that file."
        )
    if "java.lang.UnsupportedClassVersionError" in classes:
        return (
            f"The .mpp converter under {mpxj} needs a newer Java than the one at {java}. "
            f"Install the newest Java, or set MARCO_JAVA to a newer one. {_XML_WAY}"
        )
    if classes & {"java.lang.NoClassDefFoundError", "java.lang.ClassNotFoundException"}:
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
        code, stderr = _converter(argv, tmp)
    except _Overrun as over:
        raise BridgeError(
            f"{shown} converts to at least {over.size:,} bytes of XML, more than the "
            f"{MAX_SCHEDULE_BYTES // (1024 * 1024)} MB Marco reads as one schedule, so the "
            f"converter was stopped. {_PART_WAY}"
        ) from over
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
    if _STOPPED.is_set():  # stop() ended it — nothing is wrong with the file, and nothing to read
        raise BridgeError(_STOPPING)
    if code != 0:
        said = stderr.decode("utf-8", "replace").replace("\r", "")
        raise BridgeError(_failure(code, said, shown, java, mpxj))
    size = os.path.getsize(output) if os.path.isfile(output) else 0
    if size == 0:
        raise BridgeError(
            f"The .mpp converter finished but wrote nothing for {shown}. {_RESAVE_WAY}"
        )
    if size > MAX_SCHEDULE_BYTES:
        raise BridgeError(
            f"{shown} converts to {size:,} bytes of XML, more than the "
            f"{MAX_SCHEDULE_BYTES // (1024 * 1024)} MB Marco reads as one schedule. {_PART_WAY}"
        )
    try:
        return output.read_bytes()
    except OSError as exc:
        raise BridgeError(
            f"The converted schedule of {shown} could not be read back "
            f"({exc.strerror or type(exc).__name__}). Load the file again."
        ) from exc


#: The converter the last :func:`convert` on THIS thread ran — set there, taken by
#: :func:`convert_named` (one conversion runs at a time, each on its request's own thread).
_USED = threading.local()


def _console(text: str) -> None:
    """One line on the console LODESTAR runs in — a path and a hash, never schedule content —
    never failing on one that cannot show "…" or "—" (a redirected Windows code page), nor with
    no console at all (``pythonw``): ``lodestar.__main__``'s own rule for what it prints."""
    out = sys.stdout
    if out is None:
        return
    try:
        print(text, file=out, flush=True)
    except UnicodeEncodeError:
        plain = text.replace("…", "...").replace("—", "-")
        print(plain.encode("ascii", "replace").decode("ascii"), file=out, flush=True)
    except (OSError, ValueError):  # a console closed under LODESTAR: the line is not owed
        return


def convert_named(data: bytes, name: str) -> tuple[bytes, Converter | None]:
    """:func:`convert`, and the converter it ran (:class:`Converter`) — ``None`` when the
    conversion was done by something that does not say (a stand-in for :func:`convert`). It
    calls :func:`convert` by its name, so whatever stands in for it stands in here too."""
    _USED.converter = None
    try:
        xml = convert(data, name)
        used: Converter | None = getattr(_USED, "converter", None)
    finally:
        _USED.converter = None
    return xml, used


def convert(data: bytes, name: str) -> bytes:
    """Native ``.mpp`` bytes → MSPDI XML bytes through the vendored converter.

    ``name`` is the operator's file name and is used in messages only (its last part); the file
    is written to disk under a fixed name. Raises :class:`BridgeError` — a sentence for the
    operator — when the bytes are not a ``.mpp``, when this machine cannot convert one
    (:func:`capability`'s reason), or when the conversion fails, overruns or writes nothing.
    ONE conversion at a time (G31): the bridge's own lock is taken BEFORE anything is started —
    before :func:`capability` (itself a JVM) and the private folder — and a second conversion
    asked for meanwhile is refused by name at once, never queued with its input waiting on disk;
    once the lock is held, :func:`stop` is looked for again, so nothing starts after it.
    Every conversion first sweeps what a LODESTAR killed outright left behind (:func:`sweep`).
    """
    shown = _shown(name)
    if _STOPPED.is_set():
        raise BridgeError(_STOPPING)
    if not _CONVERTING.acquire(blocking=False):
        raise BridgeError(_BUSY.format(shown=shown))
    try:
        if _STOPPED.is_set():  # stop() came between the first look and the lock
            raise BridgeError(_STOPPING)
        sweep()
        if not data.startswith(_OLE2):
            raise BridgeError(
                f"{shown} is not a native MS Project file: it does not begin the way a .mpp "
                "does. If it is a schedule saved as XML, load it as a .xml file."
            )
        cap = capability()
        if not cap.available or cap.java is None or cap.mpxj is None:
            raise BridgeError(cap.reason)
        if "java.io.tmpdir" in os.environ.get("_JAVA_OPTIONS", ""):
            # measured: _JAVA_OPTIONS overrides the command line, so MPXJ's working copy of the
            # schedule would be written — and on a refusal left — outside the private directory
            raise BridgeError(
                "The .mpp converter was not started: the environment variable _JAVA_OPTIONS "
                "sets java.io.tmpdir, which would put a working copy of the schedule outside "
                f"the private folder Marco removes. Remove that setting. {_XML_WAY}"
            )
        with _private_dir() as tmp:
            xml = _run_converter(cap.java, cap.mpxj, tmp, data, shown)
        used = Converter(str(cap.mpxj), cap.fingerprint)
        _USED.converter = used
        _console(used.said())  # the console names it, one line per conversion (no file name)
        return xml
    finally:
        _CONVERTING.release()


# ── when LODESTAR stops ──────────────────────────────────────────────────────────────────────


def stop() -> list[str]:
    """End every conversion this process is running, now, and start no new one: each converter
    is killed with every process it started (:func:`_kill`), each private folder removed; and
    return every such folder STILL ON DISK, so that the way out can name it (G33, G47).
    LODESTAR calls it BEFORE the server is closed — the server on Quit, before it sends the
    stopped page; ``lodestar.__main__`` on every way out — because the request threads are
    daemons that nobody waits for, so a conversion left to its thread would outlive the process.
    Waits at most :data:`STOP_WAIT_S` for the conversions to remove their own folders; then every
    folder that was live when it began and is still on disk — its conversion not back in time, or
    its removal failed — and every folder an ENDED conversion could not remove (:data:`_LEFT`)
    is removed here, to the end (:func:`_remove`). What is still there after that is returned,
    each once, and remembered until it is gone (a later call names it again); a conversion it
    ended answers ``LODESTAR is stopping``. Raises nothing of its own; an interruption is let
    through once the removal under way is finished."""
    with _LIVE_CHANGED:
        _STOPPED.set()
        watched = list(_LIVE)
        running = [proc for proc in _LIVE.values() if proc is not None]
    for proc in running:
        _kill(proc)
    deadline = monotonic() + STOP_WAIT_S
    with _LIVE_CHANGED:
        while _LIVE:
            left = deadline - monotonic()
            if left <= 0:
                break
            _LIVE_CHANGED.wait(left)
        stranded = list(_LIVE)
        remembered = list(_LEFT)
    looked_at = list(dict.fromkeys([*stranded, *watched, *remembered]))
    for folder in looked_at:
        if os.path.lexists(folder):
            _remove(folder)
    still = [folder for folder in looked_at if os.path.lexists(folder)]
    with _LIVE_CHANGED:
        for folder in looked_at:
            if folder in still:
                _LEFT[folder] = None
            else:
                _LEFT.pop(folder, None)
    return still


def sweep(now: float | None = None) -> list[str]:
    """Remove the private folders a LODESTAR killed OUTRIGHT left behind (SIGKILL, a closed
    Windows console, a power cut — no code of it ran): in the temporary folder, each DIRECTORY
    named exactly as :func:`convert` names one, owned by this user (POSIX), and unchanged for
    :data:`SWEEP_AFTER_S` — longer than any conversion lives, so the folder of a conversion
    another LODESTAR is running right now is never touched. Nothing else is removed: not a file,
    not a link, not another user's folder, not a younger one, not one this process is using.
    Returns the folders removed. Raises nothing of its own — it runs at start-up and before every
    conversion — and an interruption (Ctrl+C at start-up) is let through only once the removal
    under way is finished (:func:`_remove`). ``now`` (seconds since the epoch) is the clock it
    judges age by. A remembered folder (:data:`_LEFT`) that is gone — swept here, or removed by
    hand — is forgotten."""
    clock = time.time() if now is None else now
    removed: list[str] = []
    try:
        entries = list(os.scandir(tempfile.gettempdir()))
    except OSError:
        entries = []
    me = None if os.name == "nt" else os.geteuid()
    for entry in entries:
        if not _TMP_NAME.fullmatch(entry.name):
            continue
        try:
            st = entry.stat(follow_symlinks=False)
        except OSError:
            continue
        reparse = getattr(st, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT
        if not stat.S_ISDIR(st.st_mode) or reparse:  # a file, a link or a junction: not ours
            continue
        if me is not None and st.st_uid != me:
            continue
        changed = st.st_mtime if os.name == "nt" else max(st.st_mtime, st.st_ctime)
        if clock - changed < SWEEP_AFTER_S:
            continue
        with _LIVE_CHANGED:
            if entry.path in _LIVE:
                continue
        _remove(entry.path)
        if not os.path.lexists(entry.path):
            removed.append(entry.path)
    with _LIVE_CHANGED:
        for folder in [folder for folder in _LEFT if not os.path.lexists(folder)]:
            del _LEFT[folder]
    return removed
