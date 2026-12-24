"""LODESTAR 2.5, lane CONV (lead rulings R-132 … R-139): only the ``.mpp`` converter LODESTAR was
built with is ever run, and the page and the console NAME the converter that read a file.

THE HOLE (R-135, the operator's machine): a TEST build handed over with no ``mpxj`` folder beside
it found an installed Polaris²'s converter — the July 2026 ``MpxjToMspdi.class``, which writes NO
``TimephasedData`` — and ran it. Every task then looked "silent" to the reader, and C' shaded the
four stopped bars of the operator's schedule across their stops WITHOUT a notice. Nothing said
which converter ran.

The oracles, none of them the module's output:

* the tracked ``tools/mpxj`` itself, hashed HERE with ``hashlib`` (the lockstep: the pin must be
  what the repository ships, file for file);
* ``hashlib`` on each converter folder a test builds (a refusal must name ITS class's hash);
* the committed twin's conversion (``tests/fixtures/golden/ssi_uid152``) with every
  ``TimephasedData`` element deleted IN TEST CODE — what a July converter writes (measured by
  CONV-D / CONV-A: the July XML equals the new one minus those elements, 29 of 29 files) — and
  the four bars the operator showed stopped (6997, 5541, 5540, 5543).

A fake ``java`` (a script; ``LODESTAR_JAVA`` points to it) answers ``-version`` and "converts" by
copying a payload — so which converter FOLDER the bridge chose is the thing under test, and a
log beside the fake says whether anything ran. Red first on #738's head daee665 (before the
pin), each test; each mutant of the builder's notes red by name.
"""

from __future__ import annotations

import gzip
import hashlib
import html
import io
import json
import ntpath
import os
import re
import shutil
import subprocess
import sys
import zipfile
import zlib
from collections.abc import Iterator
from pathlib import Path

import pytest
from schedule_page import Server, map_slot, schedule

from schedule_forensics.lodestar import __main__ as start
from schedule_forensics.lodestar import mpp_bridge
from schedule_forensics.web.lodestar_schedule import MAX_HELD

REPO = Path(__file__).resolve().parents[2]
#: The ``src`` folder the module under test was imported from (a mutant's copy, when one is run).
UNDER_TEST = Path(mpp_bridge.__file__).resolve().parents[2]
VENDORED = REPO / "tools" / "mpxj"
#: The committed twin of the operator's schedule, and its conversion by the vendored converter.
TWIN_MPP = REPO / "00_REFERENCE_INTAKE" / "mpp" / "Large_Test_File.mpp"
TWIN_XML = REPO / "tests" / "fixtures" / "golden" / "ssi_uid152" / "Large_Test_File.mspdi.xml.gz"
PROJECT5 = REPO / "00_REFERENCE_INTAKE" / "mpp" / "Project5.mpp"
#: The operator's fields on the twin: swimlane Text29, include Flag18 (SPL-V2's mapping).
TWIN_LANE, TWIN_FLAG = "ext:188744015", "ext:188743979"
#: The four bars the operator showed stopped (MS Project's screenshot, R-77 / R-80).
STOPPED = (6997, 5541, 5540, 5543)
FIX = "Keep the mpxj folder that came with LODESTAR beside LODESTAR.pyz."
BUILT_WITH = "the converter this LODESTAR was built with"
#: The one other way the bridge offers whenever no .mpp can be converted (its words, written out).
XML_WAY = (
    "Or load the schedule with none of this: in MS Project choose File > Save As > XML Format "
    "and load that .xml file, which needs nothing but Python."
)
#: Bytes that are no file of the pinned converter (an empty zip).
FAKE_OTHER_JAR = b"PK\x05\x06" + bytes(18)
PINS = ("LODESTAR_MPXJ", "SF_MPXJ_HOME", "LODESTAR_JAVA", "SF_JAVA", "JAVA_HOME", "LOCALAPPDATA")
#: The interpreter of the archive's floor (CI's ``lodestar-py310`` job names it).
PY310 = os.environ.get("LODESTAR_PYTHON310") or shutil.which("python3.10")
_REAL_JAVA = shutil.which("java")

needs_java = pytest.mark.skipif(_REAL_JAVA is None, reason="no Java runtime here")
fake_jvm = pytest.mark.skipif(
    os.name == "nt" or " " in sys.executable,
    reason="the fake java is a POSIX script started by its #! line",
)
posix_only = pytest.mark.skipif(os.name == "nt", reason="POSIX names are case-sensitive")

_FAKE_JAVA = """\
#!{python} -IS
import json, os, shutil, sys
me = os.path.realpath(__file__)
with open(me + ".log", "a") as fh:
    fh.write(json.dumps(sys.argv[1:]) + "\\n")
args = sys.argv[1:]
if args == ["-version"]:
    sys.stderr.write('openjdk version "21.0.4" 2024-07-16\\n')
    sys.exit(0)
at = args.index("MpxjToMspdi")
shutil.copyfile(json.load(open(me + ".json"))["payload"], args[at + 2])
"""


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def tracked_pin(folder: Path) -> dict[str, str]:
    """Every file the JVM loads from a converter folder as ``-cp classes:lib/*`` reads it —
    each file under ``classes``, each ``lib`` entry named ``.jar`` in any case — by its path in
    the folder, and its SHA-256: computed HERE, independently of the module."""
    out: dict[str, str] = {}
    for top, _dirs, files in os.walk(folder / "classes"):
        for name in files:
            path = Path(top) / name
            out[path.relative_to(folder).as_posix()] = sha(path)
    for entry in sorted((folder / "lib").iterdir()):
        if entry.name.lower().endswith(".jar"):
            out[f"lib/{entry.name}"] = sha(entry)
    return out


def ours(where: Path) -> Path:
    """A byte-for-byte copy of the vendored converter (its classes and its jars)."""
    where.mkdir(parents=True)
    shutil.copytree(VENDORED / "classes", where / "classes")
    shutil.copytree(VENDORED / "lib", where / "lib")
    return where


def july_like(where: Path, mark: bytes = b"\x00") -> Path:
    """Our converter with ANOTHER class file — the July converters differ from ours in the class
    alone (their 24 jars are ours: CONV-D, M2). ``mark`` makes two of them differ."""
    ours(where)
    klass = where / "classes" / "MpxjToMspdi.class"
    klass.write_bytes(klass.read_bytes() + mark)
    return where


def stripped_twin() -> bytes:
    """The twin's conversion as a July converter writes it: every ``TimephasedData`` gone."""
    xml = gzip.decompress(TWIN_XML.read_bytes())
    return re.sub(rb"\s*<TimephasedData>.*?</TimephasedData>", b"", xml, flags=re.S)


class Box:
    """A machine of our own: LODESTAR.pyz in ``app``, a home folder (Polaris²'s install root is
    under it), nothing of the host's converters or Javas visible, a fake java pinned."""

    def __init__(self, root: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        self.root = root
        self.app = root / "app"
        self.home = root / "home"
        self.install = self.home / ".local" / "share" / "ScheduleForensics" / "tools" / "mpxj"
        for var in (*PINS, "_JAVA_OPTIONS", "JAVA_TOOL_OPTIONS", "JDK_JAVA_OPTIONS"):
            monkeypatch.delenv(var, raising=False)
        (root / "empty path").mkdir()
        monkeypatch.setenv("PATH", str(root / "empty path"))
        monkeypatch.setenv("HOME", str(self.home))
        self.app.mkdir()
        (self.app / "LODESTAR.pyz").write_bytes(b"PK\x05\x06" + bytes(18))
        inside = self.app / "LODESTAR.pyz" / "schedule_forensics" / "lodestar" / "mpp_bridge.py"
        monkeypatch.setattr(mpp_bridge, "_HERE", inside)
        self.java = root / "java" / "bin" / "java"
        self.java.parent.mkdir(parents=True)
        self.java.write_text(_FAKE_JAVA.format(python=sys.executable), encoding="utf-8")
        self.java.chmod(0o755)
        self.payload(b"<Project/>")
        monkeypatch.setenv("LODESTAR_JAVA", str(self.java))

    def payload(self, xml: bytes) -> None:
        """What the fake converter writes."""
        target = self.root / "payload.xml"
        target.write_bytes(xml)
        Path(f"{self.java}.json").write_text(json.dumps({"payload": str(target)}), "utf-8")

    def ran(self) -> list[str]:
        """The class path of every conversion the fake java was started for."""
        log = Path(f"{self.java}.log")
        calls = [json.loads(line) for line in log.read_text().splitlines()] if log.exists() else []
        return [c[c.index("-cp") + 1] for c in calls if "MpxjToMspdi" in c]


@pytest.fixture
def box(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Box:
    return Box(tmp_path, monkeypatch)


# --- T3: the lockstep ----------------------------------------------------------------------------


def test_the_pin_is_the_tracked_converter_file_for_file() -> None:
    """D5: the pin is what ``tools/mpxj`` ships — the same 25 names, the same bytes — and its
    one-name digest is the SHA-256 of its ``path\\0sha256\\n`` lines in path order. A converter
    rebuilt, a jar added or swapped in the repository without the pin moving goes red here."""
    tracked = tracked_pin(VENDORED)
    assert len(tracked) == 25 and "classes/MpxjToMspdi.class" in tracked
    assert dict(mpp_bridge._PIN) == tracked
    lines = "".join(sorted(f"{path}\0{digest}\n" for path, digest in tracked.items()))
    assert hashlib.sha256(lines.encode()).hexdigest() == mpp_bridge.PIN_DIGEST


# --- T1, T7, T8, T10: the search ----------------------------------------------------------------


@fake_jvm
def test_the_operators_case_an_install_roots_other_converter_is_refused_by_name(box: Box) -> None:
    """T1 — R-135: nothing beside LODESTAR, an installed Polaris²'s converter whose class is not
    ours in the install root. Refused BEFORE anything runs, the sentence naming that folder, ITS
    class's hash and the one fix. (On daee665: available, and the next .mpp ran it.)"""
    other = july_like(box.install)
    cap = mpp_bridge.capability()
    assert not cap.available, cap
    assert str(other) in cap.reason and sha(other / "classes" / "MpxjToMspdi.class")[:16] in (
        cap.reason
    )
    assert FIX in cap.reason and "Passed over" in cap.reason
    with pytest.raises(mpp_bridge.BridgeError):
        mpp_bridge.convert(TWIN_MPP.read_bytes()[:4096], "plan.mpp")
    assert box.ran() == []  # nothing was run
    assert other.is_dir() and sha(other / "classes" / "MpxjToMspdi.class")  # left as it was


@fake_jvm
def test_a_pinned_converter_that_is_not_ours_is_refused_and_nothing_else_is_tried(
    box: Box, monkeypatch: pytest.MonkeyPatch
) -> None:
    """T7 — a pin is the answer (R-139 Q2): LODESTAR_MPXJ at another converter is refused by
    name, saying what differs, though OUR converter stands beside LODESTAR; at a byte-identical
    copy it is used, and named by its class's hash."""
    ours(box.app / "mpxj")
    other = july_like(box.root / "pinned")
    monkeypatch.setenv("LODESTAR_MPXJ", str(other))
    cap = mpp_bridge.capability()
    assert not cap.available
    assert "LODESTAR_MPXJ" in cap.reason and str(other) in cap.reason
    assert "classes/MpxjToMspdi.class differs" in cap.reason
    assert str(box.app / "mpxj") not in cap.reason
    copy = ours(box.root / "copy")
    monkeypatch.setenv("LODESTAR_MPXJ", str(copy))
    cap = mpp_bridge.capability()
    assert (cap.available, cap.mpxj) == (True, copy)
    assert cap.fingerprint == sha(VENDORED / "classes" / "MpxjToMspdi.class")


@fake_jvm
def test_another_converter_is_passed_over_and_ours_later_in_the_order_is_used(box: Box) -> None:
    """T8 — a converter that is not ours beside LODESTAR is passed over (never run) and ours in
    the install root is used; with no ours anywhere, every one passed over is named."""
    beside = july_like(box.app / "mpxj", b"\x01")
    mine = ours(box.install)
    cap = mpp_bridge.capability()
    assert (cap.available, cap.mpxj) == (True, mine)
    assert cap.fingerprint == sha(VENDORED / "classes" / "MpxjToMspdi.class")
    shutil.rmtree(mine)
    july_like(box.install, b"\x02")
    cap = mpp_bridge.capability()
    assert not cap.available
    for folder in (beside, box.install):
        assert f"{folder} (its MpxjToMspdi.class sha256 " in cap.reason
        assert sha(folder / "classes" / "MpxjToMspdi.class")[:16] in cap.reason
    assert box.ran() == []


@fake_jvm
def test_an_earlier_incomplete_converter_still_stops_the_search(box: Box) -> None:
    """T10 — R-139 Q3b (L5): every refusal of a found folder OTHER than "not ours" still stops
    the search with today's sentence, even when ours waits later in the order (a LOUD
    over-refusal, named in the README; the order is a decision, not an accident)."""
    incomplete = box.app / "mpxj"
    (incomplete / "classes").mkdir(parents=True)
    shutil.copy(VENDORED / "classes" / "MpxjToMspdi.class", incomplete / "classes")
    (incomplete / "lib").mkdir()
    ours(box.install)
    cap = mpp_bridge.capability()
    assert not cap.available
    assert f"The .mpp converter at {incomplete} is incomplete" in cap.reason


@fake_jvm
def test_a_refusal_that_stops_the_search_names_the_converters_passed_over_before_it(
    box: Box,
) -> None:
    """R-146 TEXT-1 (CONV-V2's C1): a converter that is not ours BESIDE LODESTAR is passed over,
    then a folder later in the order STOPS the search (here: its lib holds no jar). The final
    refusal names the passed-over one too — its path and its class's hash, computed here — as
    the module's docstrings say; before, it named only the stopping folder, and its advice
    ("keep the whole mpxj folder beside LODESTAR.pyz") pointed at a folder already there without
    saying it was passed over. The console's start line is that same sentence."""
    beside = july_like(box.app / "mpxj")
    digest = sha(beside / "classes" / "MpxjToMspdi.class")
    incomplete = box.install
    (incomplete / "classes").mkdir(parents=True)
    shutil.copy(VENDORED / "classes" / "MpxjToMspdi.class", incomplete / "classes")
    (incomplete / "lib").mkdir()
    said = (
        f"The .mpp converter at {incomplete} is incomplete: its lib folder holds no .jar file. "
        f"Passed over before it, not {BUILT_WITH}: {beside} (its MpxjToMspdi.class sha256 "
        f"{digest[:16]}…)."
    )
    cap = mpp_bridge.capability()
    assert not cap.available
    assert cap.reason.startswith(f"{said} "), cap.reason
    assert mpp_bridge.converter_at_start() == said
    with pytest.raises(mpp_bridge.BridgeError) as refused:
        mpp_bridge.convert(TWIN_MPP.read_bytes()[:4096], "plan.mpp")
    assert str(refused.value) == cap.reason
    assert box.ran() == []


@fake_jvm
def test_a_refusal_that_stops_the_search_names_every_converter_passed_over(box: Box) -> None:
    """R-147 (CONV-RV2's X1): TWO converters that are not ours are passed over before a folder
    that STOPS the search — the final refusal names BOTH (path and class hash), not only the
    first: a list cut to one would hide where the other stale converter sits."""
    first = july_like(box.app / "mpxj")
    second = july_like(box.app / "tools" / "mpxj")
    incomplete = box.install
    (incomplete / "classes").mkdir(parents=True)
    shutil.copy(VENDORED / "classes" / "MpxjToMspdi.class", incomplete / "classes")
    (incomplete / "lib").mkdir()
    cap = mpp_bridge.capability()
    assert not cap.available
    assert f"The .mpp converter at {incomplete} is incomplete" in cap.reason, cap.reason
    for passed in (first, second):
        digest = sha(passed / "classes" / "MpxjToMspdi.class")
        assert f"{passed} (its MpxjToMspdi.class sha256 {digest[:16]}…)" in cap.reason, cap.reason
    assert box.ran() == []


# --- T6: what "the same files" means ------------------------------------------------------------


def _extra_jar(home: Path) -> str:
    shutil.copy(home / "lib" / "txw2-3.0.2.jar", home / "lib" / "extra-1.0.jar")
    return "lib/extra-1.0.jar is extra"


def _extra_class(home: Path) -> str:
    (home / "classes" / "org").mkdir()
    (home / "classes" / "org" / "Hack.class").write_bytes(bytes.fromhex("cafebabe0000003d"))
    return "classes/org/Hack.class is extra"


def _swapped_jar(home: Path) -> str:
    shutil.copy(home / "lib" / "txw2-3.0.2.jar", home / "lib" / "jsoup-1.22.1.jar")
    return "lib/jsoup-1.22.1.jar differs"


def _missing_jar(home: Path) -> str:
    (home / "lib" / "jsoup-1.22.1.jar").unlink()
    return "lib/jsoup-1.22.1.jar is missing"


def _upper_jar(home: Path) -> str:
    (home / "lib" / "jsoup-1.22.1.jar").rename(home / "lib" / "jsoup-1.22.1.JAR")
    return "lib/jsoup-1.22.1.JAR is extra"


def _folder_jar(home: Path) -> str:
    (home / "lib" / "evil.jar" / "org").mkdir(parents=True)
    (home / "lib" / "evil.jar" / "org" / "E.class").write_bytes(b"\xca\xfe")
    return "lib/evil.jar/ is extra"


def _hidden_jar(home: Path) -> str:
    # R-146 TEETH-1 (CONV-V2's W14c): Java's ``lib/*`` loads a HIDDEN jar too (measured by
    # CONV-V2, JDK 21: "HIDDEN JAR LOADED"), so a hidden name is a file the pin does not have
    shutil.copy(home / "lib" / "txw2-3.0.2.jar", home / "lib" / ".extra-1.0.jar")
    return "lib/.extra-1.0.jar is extra"


def _resource_in_classes(home: Path) -> str:
    # R-146 TEETH-2 (CONV-V2's W24): a file under ``classes`` that is not a ``.class`` is on the
    # class path all the same (a service registration Java reads) — every file there is judged
    services = home / "classes" / "META-INF" / "services"
    services.mkdir(parents=True)
    (services / "java.nio.file.spi.FileSystemProvider").write_text("org.Hack\n", encoding="utf-8")
    return "classes/META-INF/services/java.nio.file.spi.FileSystemProvider is extra"


def _resource_in_a_package(home: Path) -> str:
    # R-147 (CONV-RV2's X3): a resource in a PACKAGE under ``classes`` — the JVM reads
    # org/mpxj/mspdi/schema/jaxb.properties on every conversion, and it chooses the JAXB factory
    # that writes the MSPDI XML; a check that judged only META-INF resources let it through
    package = home / "classes" / "org" / "mpxj" / "mspdi" / "schema"
    package.mkdir(parents=True)
    (package / "jaxb.properties").write_text(
        "jakarta.xml.bind.JAXBContextFactory=org.Hack\n", encoding="utf-8"
    )
    return "classes/org/mpxj/mspdi/schema/jaxb.properties is extra"


CHANGES = {
    "an extra jar": _extra_jar,
    "an extra class file": _extra_class,
    "a swapped jar": _swapped_jar,
    "a missing jar": _missing_jar,
    "a jar named .JAR": pytest.param(_upper_jar, marks=posix_only),
    "a folder named as a jar": _folder_jar,
    "a hidden jar": _hidden_jar,
    "a resource in classes": _resource_in_classes,
    "a resource in a package": _resource_in_a_package,
}


@fake_jvm
@pytest.mark.parametrize("change", list(CHANGES.values()), ids=list(CHANGES))
def test_a_converter_that_is_ours_but_for_one_file_is_not_ours(
    box: Box, monkeypatch: pytest.MonkeyPatch, change: object
) -> None:
    """T6 — every file the JVM loads is judged: an extra jar or class, a swapped or missing jar,
    a ``.JAR`` (the JVM loads it on POSIX: another name), a folder named as a jar, a hidden jar
    and a resource under ``classes`` (R-146: each reached the identity unjudged on a mutant that
    every other test let pass). Pinned, the refusal names the difference; unpinned, the folder
    is passed over, never run."""
    assert callable(change)
    pinned = ours(box.root / "pinned")
    said = change(pinned)
    monkeypatch.setenv("LODESTAR_MPXJ", str(pinned))
    cap = mpp_bridge.capability()
    assert not cap.available and said in cap.reason, cap.reason
    monkeypatch.delenv("LODESTAR_MPXJ")
    change(ours(box.install))
    cap = mpp_bridge.capability()
    assert not cap.available and f"Passed over: {box.install} (" in cap.reason
    assert box.ran() == []


@fake_jvm
def test_on_windows_a_jar_is_one_name_in_any_case(
    box: Box, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Windows reads ``MPXJ-16.2.0.JAR`` and ``mpxj-16.2.0.jar`` as ONE file: the names are
    compared under the platform's case rule (``os.path.normcase``; Windows' simulated here with
    ``ntpath.normcase`` — UNVERIFIED on a Windows host), so the same bytes under a re-cased name
    are ours there — and not on POSIX, where the JVM would load both spellings as two."""
    copy = ours(box.root / "copy")
    (copy / "lib" / "mpxj-16.2.0.jar").rename(copy / "lib" / "MPXJ-16.2.0.JAR")
    monkeypatch.setenv("LODESTAR_MPXJ", str(copy))
    if os.name != "nt":
        assert not mpp_bridge.capability().available
    monkeypatch.setattr(os.path, "normcase", ntpath.normcase)
    cap = mpp_bridge.capability()
    assert (cap.available, cap.mpxj) == (True, copy), cap.reason


@fake_jvm
@pytest.mark.parametrize("other_bytes_under", ["MPXJ-16.2.0.JAR", "mpxj-16.2.0.jar"])
def test_two_spellings_of_one_name_under_the_case_rule_are_not_ours(
    box: Box, monkeypatch: pytest.MonkeyPatch, other_bytes_under: str
) -> None:
    """R-143 F1 (CONV-V1's probe): a case-sensitive folder (NTFS made so, a share) can hold
    ``mpxj-16.2.0.jar`` AND ``MPXJ-16.2.0.JAR`` — one name under Windows' case rule (simulated
    with ``ntpath.normcase``; UNVERIFIED on a Windows host), two files for Java's ``lib/*``. Only
    one of the two can be the pinned file, so the folder is NOT ours whichever spelling holds the
    other bytes: pinned, refused naming both spellings; unpinned, passed over, never run.
    (On the builder's tree the other bytes under the UPPER name were never hashed: "judged
    OURS".)"""
    pinned = ours(box.root / "pinned")
    lower = pinned / "lib" / "mpxj-16.2.0.jar"
    upper = pinned / "lib" / "MPXJ-16.2.0.JAR"
    shutil.copy(lower, upper)
    (pinned / "lib" / other_bytes_under).write_bytes(FAKE_OTHER_JAR)
    monkeypatch.setattr(os.path, "normcase", ntpath.normcase)
    monkeypatch.setenv("LODESTAR_MPXJ", str(pinned))
    cap = mpp_bridge.capability()
    assert not cap.available, cap
    # PIN MOVED BY NAME (R-146, CONV-RV1's NOTE-a): the sentence called OUR correctly spelled jar
    # "extra" (sorted() puts the upper-case spelling first) — it now names both spellings alike,
    # as one difference, whichever holds the other bytes. Was:
    # ``"lib/mpxj-16.2.0.jar is extra, a second spelling of lib/MPXJ-16.2.0.JAR" in cap.reason``.
    assert (
        "(lib/MPXJ-16.2.0.JAR and lib/mpxj-16.2.0.jar are spellings of one name)" in cap.reason
    ), cap.reason
    assert "is extra" not in cap.reason
    monkeypatch.delenv("LODESTAR_MPXJ")
    box.install.parent.mkdir(parents=True)
    pinned.rename(box.install)
    cap = mpp_bridge.capability()
    assert not cap.available and f"Passed over: {box.install} (" in cap.reason, cap.reason
    assert box.ran() == []


def tracked_names(folder: Path) -> list[str]:
    """The names :func:`tracked_pin` hashes, without hashing them (read at collection)."""
    names = [
        (Path(top) / name).relative_to(folder).as_posix()
        for top, _dirs, files in os.walk(folder / "classes")
        for name in files
    ]
    names += [
        f"lib/{e.name}" for e in (folder / "lib").iterdir() if e.name.lower().endswith(".jar")
    ]
    return sorted(names)


@fake_jvm
@pytest.mark.parametrize("name", tracked_names(VENDORED))
def test_each_pinned_file_with_other_bytes_makes_the_folder_not_ours(
    box: Box, monkeypatch: pytest.MonkeyPatch, name: str
) -> None:
    """R-143 F2 (CONV-V1's V1b: the MPXJ jar left unhashed survived every test) — EACH of the
    pinned converter's files in turn, its name kept and one byte added: pinned, refused naming
    that file; unpinned in the install root, passed over and never run. The list of names is
    the tracked ``tools/mpxj`` read here, not the module's pin."""
    assert len(tracked_names(VENDORED)) == 25
    pinned = ours(box.root / "pinned")
    (pinned / name).write_bytes((pinned / name).read_bytes() + b"\x00")
    monkeypatch.setenv("LODESTAR_MPXJ", str(pinned))
    cap = mpp_bridge.capability()
    assert not cap.available and f"({name} differs)" in cap.reason, cap.reason
    monkeypatch.delenv("LODESTAR_MPXJ")
    box.install.parent.mkdir(parents=True)
    pinned.rename(box.install)
    cap = mpp_bridge.capability()
    assert not cap.available and f"Passed over: {box.install} (" in cap.reason, cap.reason
    assert box.ran() == []


# --- T2, T4, T11: through the real routes -------------------------------------------------------


def _members(blob: bytes) -> bytes:
    """Every byte an export carries: a package's members, or a PDF with its streams inflated."""
    if blob[:2] == b"PK":
        with zipfile.ZipFile(io.BytesIO(blob)) as z:
            return b"\n".join(z.read(name) for name in z.namelist())
    out = [blob]
    for raw in re.findall(rb"stream\r?\n(.*?)\r?\nendstream", blob, re.S):
        try:
            out.append(zlib.decompress(raw))
        except zlib.error:
            out.append(raw)
    return b"\n".join(out)


def _json_blocks(markup: str) -> str:
    return "\n".join(re.findall(r'<script type="application/json"[^>]*>(.*?)</script>', markup))


@pytest.fixture
def live() -> Iterator[Server]:
    s = Server.start()
    try:
        yield s
    finally:
        s.close()


def _done_parts(s: Server) -> dict[int, float | None]:
    doc = s.state.onepager
    assert doc is not None
    return {int(it.uid): it.done_part for it in doc.items if int(it.uid) in STOPPED}


@fake_jvm
def test_the_hole_a_july_converter_in_the_install_root_draws_nothing(
    box: Box, live: Server
) -> None:
    """T2 — the operator's case through the real upload route: an installed converter that is
    not ours "converts" the twin as a July converter does (no work records). On daee665 the page
    drew the four stopped bars SHADED with no notice; now the .mpp is refused by name and
    nothing is drawn or run."""
    july_like(box.install)
    box.payload(stripped_twin())
    live.drop("Large_Test_File.mpp", TWIN_MPP.read_bytes())
    drawn = live.state.onepager
    if drawn is not None:  # say what the hole drew before failing
        map_slot(live, "list", lane=TWIN_LANE, include=TWIN_FLAG)
        pytest.fail(f"a July-like converter was run: done parts {_done_parts(live)}")
    said = html.unescape(live.page("timeline").text)
    assert f"Passed over: {box.install} (" in said and FIX in said
    assert box.ran() == []


@fake_jvm
def test_the_page_names_the_converter_and_nothing_that_leaves_it_does(
    box: Box, live: Server
) -> None:
    """T4 — ours beside LODESTAR reads the twin: the four bars carry where their work stopped, and
    the file card names the converter — its folder and its class's hash. No export (PPTX, PDF,
    Excel: every member, every PDF stream inflated), no record and no JSON block of the page
    carries the folder or the hash (LAW 1: a path can hold the account's name)."""
    mine = ours(box.app / "mpxj")
    box.payload(gzip.decompress(TWIN_XML.read_bytes()))
    live.drop("Large_Test_File.mpp", TWIN_MPP.read_bytes())
    map_slot(live, "list", lane=TWIN_LANE, include=TWIN_FLAG)
    assert box.ran() == [f"{mine / 'classes'}{os.pathsep}{mine / 'lib' / '*'}"]
    # the right converter's reading. lead note: until LODESTAR 2.9 it showed as four bars with no
    # done part; a July converter's file has no work records, so no pieces, and the same shares
    doc = live.state.onepager
    assert doc is not None
    pieces = {int(it.uid): len(it.pieces) for it in doc.items if int(it.uid) in STOPPED}
    assert pieces == {6997: 2, 5541: 3, 5540: 3, 5543: 2}
    assert all(part is not None for part in _done_parts(live).values())
    markup = live.page("timeline").text
    digest = sha(VENDORED / "classes" / "MpxjToMspdi.class")
    named = (
        f"Read with the .mpp converter at {mine} (MpxjToMspdi.class sha256 {digest[:16]}…), "
        f"{BUILT_WITH}."
    )
    assert html.escape(named, quote=False) in markup or named in html.unescape(markup)
    assert str(mine) not in _json_blocks(markup) and digest[:16] not in _json_blocks(markup)
    for fmt in ("pptx", "pdf", "xlsx"):
        text = _members(live.export(fmt, "timeline"))
        assert b"6997" in text or b"Activity" in text, fmt  # the grep sees the export's words
        for leak in (str(box.root), str(mine), digest[:16], "MpxjToMspdi"):
            assert leak.encode() not in text, (fmt, leak)


@fake_jvm
def test_after_a_restore_or_a_let_go_the_card_names_no_converter(box: Box, live: Server) -> None:
    """T11 — the page says only what the schedule it HOLDS says: a deck restored (no schedule
    held) and a document whose schedule the memory bound (eight since 2.7) let go name no
    converter."""
    ours(box.app / "mpxj")
    box.payload(schedule(variant=9))
    live.drop("plan.mpp", TWIN_MPP.read_bytes())
    map_slot(live, "list")
    assert "Read with the .mpp converter" in html.unescape(live.page("timeline").text)
    deck = live.export("pptx", "timeline")
    live.press("/onepager/clear", {})
    live.drop("export.pptx", deck, kind="restore")
    back = live.state.onepager
    assert back is not None and back.schedule is None
    assert "Read with the .mpp converter" not in html.unescape(live.page("timeline").text)
    live.press("/onepager/clear", {})
    live.drop("plan.mpp", TWIN_MPP.read_bytes())
    # MOVED BY NAME (LODESTAR 2.7, item 9, A188): the bound keeps EIGHT; nine is one past it
    for n in range(1, MAX_HELD + 2):
        live.drop(f"plan{n}.xml", schedule(variant=n))
    for _ in range(2 * MAX_HELD + 4):
        doc = live.state.onepager
        if doc is not None and doc.source == "plan.mpp":
            break
        live.undo("timeline")
    doc = live.state.onepager
    assert doc is not None and doc.source == "plan.mpp" and doc.schedule is None, doc
    assert "Read with the .mpp converter" not in html.unescape(live.page("timeline").text)


@fake_jvm
def test_a_compare_slot_names_its_converter_and_the_json_block_does_not(
    box: Box, live: Server
) -> None:
    """T11 (Compare) — the CURRENT slot's line names the converter that read its .mpp; the PRIOR
    (an .xml) names none; the comparison's JSON block (``compare_json``) carries neither the
    folder nor the hash."""
    mine = ours(box.app / "mpxj")
    box.payload(schedule(variant=7))
    live.drop("March.xml", schedule(variant=6), "prior")
    live.drop("April.mpp", TWIN_MPP.read_bytes(), "current")
    map_slot(live, "prior")
    map_slot(live, "current")
    markup = live.page("compare").text
    infos = [
        html.unescape(x) for x in re.findall(r"<div class=ls-slot-info[^>]*>(.*?)</div>", markup)
    ]
    assert len(infos) == 2 and "Read with" not in infos[0], infos
    assert f"Read with the .mpp converter at {mine} " in infos[1], infos
    blocks = _json_blocks(markup)
    assert blocks and str(mine) not in blocks
    assert sha(VENDORED / "classes" / "MpxjToMspdi.class")[:16] not in blocks


# --- T5: the console -----------------------------------------------------------------------------


@fake_jvm
def test_the_console_names_the_converter_of_each_conversion_and_never_the_file(
    box: Box, capsys: pytest.CaptureFixture[str]
) -> None:
    """T5 — one line per conversion, naming the converter (folder, class hash), never the file;
    and :func:`convert_named` hands the same converter to the intake."""
    mine = ours(box.app / "mpxj")
    capsys.readouterr()
    xml, used = mpp_bridge.convert_named(TWIN_MPP.read_bytes(), "Top Secret Program.mpp")
    assert xml == b"<Project/>"
    digest = sha(VENDORED / "classes" / "MpxjToMspdi.class")
    assert used == mpp_bridge.Converter(str(mine), digest)
    out = capsys.readouterr().out
    assert out.splitlines() == [
        f"Read with the .mpp converter at {mine} (MpxjToMspdi.class sha256 {digest[:16]}…), "
        f"{BUILT_WITH}."
    ]
    assert "Top Secret" not in out


@fake_jvm
@pytest.mark.parametrize("which", ["ours", "none", "another"])
def test_the_console_says_at_start_which_converter_would_run(
    box: Box,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    which: str,
) -> None:
    """T5 (start) — LODESTAR's real ``main()`` says, under its banner, the converter a .mpp
    WOULD be converted with (no Java asked), or why none would be."""
    if which == "ours":
        found = ours(box.install)
    elif which == "another":
        found = july_like(box.install)

    class _Once:
        server_port = 1

        def serve_forever(self, poll_interval: float = 0.5) -> None:
            raise KeyboardInterrupt

        def server_close(self) -> None:
            return None

    monkeypatch.setattr(start, "serve", lambda _port: _Once())
    monkeypatch.setattr(start.mpp_bridge, "sweep", lambda: [])
    assert start.main(["--no-browser", "--no-shortcut"]) == 0
    lines = capsys.readouterr().out.splitlines()
    said = [line for line in lines if ".mpp converter" in line]
    assert len(said) == 1, lines
    if which == "ours":
        digest = sha(VENDORED / "classes" / "MpxjToMspdi.class")
        assert said[0] == (
            f"The .mpp converter is {found} (MpxjToMspdi.class sha256 {digest[:16]}…), "
            f"{BUILT_WITH}."
        )
    # PINS MOVED BY NAME (R-143 X1, CONV-V1): the start line said "No .mpp converter will be used:
    # The .mpp converter was not …" — a stutter. It is now the refusal's own sentence, once.
    # Was: ``said[0].startswith("No .mpp converter will be used: ") and f"{found} (" in said[0]``
    # and ``said[0].startswith("No .mpp converter will be used: The .mpp converter was not")``.
    elif which == "another":
        digest = sha(found / "classes" / "MpxjToMspdi.class")
        assert said[0] == (
            "The .mpp converter was not used: LODESTAR converts a .mpp only with "
            f"{BUILT_WITH}, and the converters found are not it, so none was run. Passed over: "
            f"{found} (its MpxjToMspdi.class sha256 {digest[:16]}…). {FIX}"
        )
    else:
        assert said[0] == (
            "The .mpp converter was not found: there is no mpxj folder beside LODESTAR (the "
            "folder that holds classes/MpxjToMspdi.class and lib)."
        )
    assert box.ran() == [] and not Path(f"{box.java}.log").exists()  # no Java asked


@fake_jvm
def test_the_passed_over_refusal_names_one_fix_and_never_invites_a_pin(box: Box) -> None:
    """R-143 X1 (CONV-V1): when the converters found are not ours, the refusal gives ONE fix —
    keep the mpxj folder that came with LODESTAR beside LODESTAR.pyz — and not, beside it, the
    old general advice that invites setting LODESTAR_MPXJ (a pin at a converter that is not ours
    is refused anyway); then the one other way, the .xml. The words pinned whole."""
    other = july_like(box.install)
    digest = sha(other / "classes" / "MpxjToMspdi.class")
    cap = mpp_bridge.capability()
    assert cap.reason == (
        "The .mpp converter was not used: LODESTAR converts a .mpp only with "
        f"{BUILT_WITH}, and the converters found are not it, so none was run. Passed over: "
        f"{other} (its MpxjToMspdi.class sha256 {digest[:16]}…). {FIX} {XML_WAY}"
    )
    with pytest.raises(mpp_bridge.BridgeError) as refused:
        mpp_bridge.convert(TWIN_MPP.read_bytes()[:4096], "plan.mpp")
    assert str(refused.value) == cap.reason
    assert box.ran() == []


def test_the_start_line_of_a_lodestar_that_cannot_tell_where_it_is_says_it_once(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """R-143 X1: started from a folder already gone (``_HERE`` unknown) the start line is the
    refusal's own sentence, not "No .mpp converter: The .mpp converter was not looked for: …"."""
    monkeypatch.setattr(mpp_bridge, "_HERE", None)
    said = mpp_bridge.converter_at_start()
    assert said.startswith("The .mpp converter was not looked for: LODESTAR was started by a ")
    assert said.count(".mpp converter") == 1, said


def _console_that_cannot_show_an_ellipsis(monkeypatch: pytest.MonkeyPatch) -> io.TextIOWrapper:
    """A console on Windows' old code page 437 (a redirected ``cmd``): no "…", no "—", no "·"."""
    out = io.TextIOWrapper(io.BytesIO(), encoding="cp437")
    monkeypatch.setattr(sys, "stdout", out)
    return out


def _shown(out: io.TextIOWrapper) -> str:
    out.flush()
    return out.buffer.getvalue().decode("cp437")


def test_a_conversion_line_on_a_console_that_cannot_show_an_ellipsis_is_still_said(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """R-146 W44 (CONV-V2): the line that names the converter of a conversion (D4 (b)) is said
    on a console that cannot encode "…" — with "..." — never lost. (With the fallback removed,
    the encoding error was swallowed with the line: NOTHING was printed, and no test saw it.)"""
    out = _console_that_cannot_show_an_ellipsis(monkeypatch)
    digest = sha(VENDORED / "classes" / "MpxjToMspdi.class")
    mpp_bridge._console(mpp_bridge.Converter("/opt/lodestar/mpxj", digest).said())
    assert _shown(out) == (
        f"Read with the .mpp converter at /opt/lodestar/mpxj (MpxjToMspdi.class sha256 "
        f"{digest[:16]}...), {BUILT_WITH}.\n"
    )


@fake_jvm
def test_the_start_line_on_a_console_that_cannot_show_an_ellipsis_says_three_dots(
    box: Box, monkeypatch: pytest.MonkeyPatch
) -> None:
    """R-146 (CONV-V2's E1 / E2): LODESTAR's start line, said through ``__main__._say`` on a
    cp437 console, shows the converter's hash cut with "...", not "?" (``_say``'s fallback
    mapped only "—" and "·"); the banner's own two marks still become "-"."""
    found = ours(box.install)
    digest = sha(VENDORED / "classes" / "MpxjToMspdi.class")
    out = _console_that_cannot_show_an_ellipsis(monkeypatch)
    start._say(mpp_bridge.converter_at_start())
    start._say("a — b · c")
    assert _shown(out) == (
        f"The .mpp converter is {found} (MpxjToMspdi.class sha256 {digest[:16]}...), "
        f"{BUILT_WITH}.\na - b - c\n"
    )


# --- T9: the pin on the archive's floor ---------------------------------------------------------

_ON_310 = r"""
import json, os, shutil, sys, tempfile
from pathlib import Path
sys.path.insert(0, sys.argv[1])
from schedule_forensics.lodestar import mpp_bridge as b
vend = Path(sys.argv[2])
own, diff = b._identity(vend, b._loaded_from(vend))
copy = Path(tempfile.mkdtemp()) / "mpxj"
shutil.copytree(vend / "classes", copy / "classes")
shutil.copytree(vend / "lib", copy / "lib")
shutil.copy(copy / "lib" / "txw2-3.0.2.jar", copy / "lib" / "jsoup-1.22.1.jar")
_own2, diff2 = b._identity(copy, b._loaded_from(copy))
print(json.dumps([sys.version_info[:2], own, diff, diff2]))
"""


@pytest.mark.skipif(PY310 is None, reason="no Python 3.10 here (CI's lodestar-py310 job has one)")
def test_the_pin_is_judged_alike_on_the_archives_floor_python_3_10() -> None:
    """T9 — the pin's code runs on 3.10 (no ``hashlib.file_digest``, a 3.11 API): ours is
    ours, a swapped jar is named."""
    assert PY310 is not None
    done = subprocess.run(
        [PY310, "-I", "-c", _ON_310, str(UNDER_TEST), str(VENDORED)],
        capture_output=True,
        text=True,
        timeout=120,
        check=False,
    )
    assert done.returncode == 0, done.stderr[-2000:]
    version, own, diff, diff2 = json.loads(done.stdout)
    assert version == [3, 10]
    assert own == sha(VENDORED / "classes" / "MpxjToMspdi.class") and diff == []
    assert diff2 == ["lib/jsoup-1.22.1.jar differs"]


# --- T12: Java options from the environment (a named limit, measured loud) ----------------------


@needs_java
def test_a_java_option_that_loads_another_class_fails_loudly_never_silently(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """T12 — CONV-A's P3: ``-Xbootclasspath/a`` in JAVA_TOOL_OPTIONS makes the JVM load a class
    the pin never hashed (a named limit: the README says LODESTAR checks the files, not what such
    an option tells Java). What it must never be is a SILENT success: the conversion is refused
    by name. The real vendored converter (this checkout's), the real Java, Project5.mpp. (The
    same on #738's head before the pin: a limit pinned so that no change makes it silent.)"""
    other = tmp_path / "other"
    other.mkdir()
    (other / "MpxjToMspdi.class").write_bytes(bytes.fromhex("cafebabe0000003d") + bytes(8))
    for var in PINS:
        monkeypatch.delenv(var, raising=False)
    monkeypatch.setenv("LODESTAR_MPXJ", str(VENDORED))
    monkeypatch.setenv("JAVA_TOOL_OPTIONS", f"-Xbootclasspath/a:{other}")
    assert mpp_bridge.capability().mpxj == VENDORED
    # PIN TIGHTENED BY NAME (R-143 N4, CONV-V1: no mutant was red here): the refusal is the one a
    # converter that EXITED non-zero gets — not "finished but wrote nothing", which the mutant
    # "a non-zero exit taken as success" gives and the old ``match=r"The \.mpp converter"`` let
    # pass. Was: ``match=r"The \.mpp converter"``.
    with pytest.raises(
        mpp_bridge.BridgeError,
        match=r"^The \.mpp converter stopped on Project5\.mpp \(exit [1-9][0-9]*, "
        r"java\.lang\.ClassFormatError\)\. ",
    ):
        mpp_bridge.convert(PROJECT5.read_bytes(), "Project5.mpp")
