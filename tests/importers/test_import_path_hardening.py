"""ADR-0550: the schedule import path, hardened — four defects found by LODESTAR 2.4's attack
agents (pull request 738) and reproduced red on ``main`` before any fix.

1. **The DTD/entity check is also a parser callback.** The callers decode a file's bytes as
   UTF-8, so a UTF-16 document with no byte-order mark hid ``<!DOCTYPE`` between NULs from the
   keyword search while expat (which sniffs the first two bytes for UTF-16 even when Python hands
   it a ``str``) read the declaration and expanded its entity into the schedule's title. The
   keyword search stays in front: hardening refuses more, never less.
2. **The converter is looked for only where the operator put it** — ``SF_MPXJ_HOME``, a checkout's
   ``tools/mpxj``, or ``tools/mpxj`` beside the installer's ``venv`` — never in any enclosing
   folder; on POSIX one another user could change is refused by name.
3. **The JVM writes only into a private directory.** MPXJ copies its input into
   ``java.io.tmpdir`` and leaves the copy when it refuses a file or is killed; that was the system
   temp folder. ``_JAVA_OPTIONS`` (which outranks the command line) setting it turns ``.mpp`` off.
4. **The JVM's output is decoded with replacement**, so an undecodable byte is a ``?`` in a
   message, not a ``UnicodeDecodeError`` past ``parse_mpp`` or a dead batch reader thread; and a
   converter that overruns is said to have overrun, not to have "failed to start".
5. **One path, judged and run** (section 2e): the converter folder and the Java are each read
   ONCE — absolute, as written — and that one path is judged and is what the JVM is given; a path
   Java's class path would split, a ``lib`` that holds no jar, an ``SF_JAVA`` that is not a file,
   and a relative pin whose working folder is gone are refused by name (D3, D6, D7, D8, D9, D15,
   R10 — each measured end to end first).
6. **The Java's installation, judged** (section 2f): the program's folder and the ``lib`` and
   ``conf`` the JVM loads its libraries, its VM and its configuration from — not only the program
   and the folders above it (SEC-F1/R11, measured with the launcher's own ``LD_DEBUG``).

Every test here names how it was seen red. The oracles are independent of the code under test:
``ET.fromstring`` (the parser the product used before) for the tree, a fake JVM that does what the
real one was MEASURED doing (strace: ``/tmp/mpxj<digits>.dat``, a byte copy, kept on refusal), and
the real JVM itself where one is present.
"""

from __future__ import annotations

import errno
import json
import os
import shutil
import stat
import struct
import sys
import tempfile
import xml.etree.ElementTree as ET  # nosec B405  # the oracle: the parser the product used before
from pathlib import Path
from typing import Any

import pytest

from schedule_forensics.importers import ImporterError, mpp_mpxj, mspdi, parse_mpp
from schedule_forensics.importers.mspdi import parse_mspdi, parse_mspdi_text
from schedule_forensics.web.app import _parse_upload

REPO = Path(__file__).resolve().parents[2]
HARD_FILE = REPO / "00_REFERENCE_INTAKE" / "mpp" / "Hard_File.mpp"
NS = 'xmlns="http://schemas.microsoft.com/project"'

posix_only = pytest.mark.skipif(os.name != "posix", reason="a POSIX fake JVM / POSIX mode bits")
needs_java = pytest.mark.skipif(shutil.which("java") is None, reason="no Java runtime here")
needs_hard_file = pytest.mark.skipif(not HARD_FILE.is_file(), reason="reference .mpp absent")


# --- 1. the XML guard -------------------------------------------------------------------------

_ENTITY_TEXT = "EXPANDED BY THE ENTITY"
_DTD_DOCUMENT = (
    '<?xml version="1.0"?>'
    f'<!DOCTYPE Project [<!ENTITY e "{_ENTITY_TEXT}">]>'
    f"<Project {NS}><Title>&e;</Title><StartDate>2026-03-02T08:00:00</StartDate>"
    "<Tasks><Task><UID>1</UID><Name>A</Name></Task></Tasks></Project>"
)
_PLAIN_DOCUMENT = _DTD_DOCUMENT.replace(
    f'<!DOCTYPE Project [<!ENTITY e "{_ENTITY_TEXT}">]>', ""
).replace("&e;", "Plain")

#: The four encodings a document is READ in today (decoded as UTF-8, re-sniffed by expat) …
_READ_ENCODINGS = {
    "UTF-8": lambda text: text.encode("utf-8"),
    "UTF-8 with a byte-order mark": lambda text: b"\xef\xbb\xbf" + text.encode("utf-8"),
    "UTF-16 little-endian, no mark": lambda text: text.encode("utf-16-le"),
    "UTF-16 big-endian, no mark": lambda text: text.encode("utf-16-be"),
}
#: … and two it is refused in as malformed, before and after ADR-0550 (the decode turns the mark
#: into two U+FFFD; reading UTF-16 WITH a mark is an open item of the ADR, not changed here).
_ALL_ENCODINGS = {
    **_READ_ENCODINGS,
    "UTF-16 little-endian with a mark": lambda text: b"\xff\xfe" + text.encode("utf-16-le"),
    "UTF-16 big-endian with a mark": lambda text: b"\xfe\xff" + text.encode("utf-16-be"),
}


def _route_text(data: bytes, _tmp: Path) -> Any:
    return parse_mspdi_text(data.decode("utf-8-sig", errors="replace"))


def _route_file(data: bytes, tmp: Path) -> Any:
    path = tmp / "schedule.xml"
    path.write_bytes(data)
    return parse_mspdi(path)


def _route_upload(data: bytes, _tmp: Path) -> Any:
    return _parse_upload("schedule.xml", data)


#: every way MSPDI bytes reach the parser: the text API, a file opened, a file uploaded
_ROUTES = {"text": _route_text, "file": _route_file, "upload": _route_upload}


@pytest.mark.parametrize("route", list(_ROUTES))
@pytest.mark.parametrize("encoding", list(_READ_ENCODINGS))
def test_a_declaration_is_refused_by_name_whatever_the_encoding(
    encoding: str, route: str, tmp_path: Path
) -> None:
    """The headline defect. Seen red on ``main`` @ 78685917: both UTF-16 no-mark encodings, on
    all three routes, returned a schedule titled 'EXPANDED BY THE ENTITY'. Also red with the
    parser callback removed (the six UTF-16 cases are read again)."""
    data = _READ_ENCODINGS[encoding](_DTD_DOCUMENT)
    with pytest.raises(ImporterError, match="DTD or entity declaration"):
        _ROUTES[route](data, tmp_path)


@pytest.mark.parametrize("encoding", list(_ALL_ENCODINGS))
def test_the_entitys_text_never_reaches_a_schedule(encoding: str, tmp_path: Path) -> None:
    """Whatever the encoding, the declared entity's text is never part of anything read — the
    two marked UTF-16 forms are refused as malformed (unchanged), the rest by name. Seen red on
    ``main`` for the two no-mark forms."""
    data = _ALL_ENCODINGS[encoding](_DTD_DOCUMENT)
    for route in _ROUTES.values():
        with pytest.raises(ImporterError):
            route(data, tmp_path)


@pytest.mark.parametrize("route", list(_ROUTES))
@pytest.mark.parametrize("encoding", list(_READ_ENCODINGS))
def test_a_plain_document_is_read_in_every_encoding_it_was_read_in(
    encoding: str, route: str, tmp_path: Path
) -> None:
    """The guard is not "refuse UTF-16": the same document without a declaration is read exactly
    as before in all four encodings. Seen red with a fix that refuses a NUL in the text."""
    schedule = _ROUTES[route](_READ_ENCODINGS[encoding](_PLAIN_DOCUMENT), tmp_path)
    assert (schedule.project_title, [t.unique_id for t in schedule.tasks]) == ("Plain", [1])


_DECLARATION_FORMS = {
    "external subset (SYSTEM)": '<!DOCTYPE Project SYSTEM "http://example.invalid/project.dtd">',
    "external subset (PUBLIC)": '<!DOCTYPE Project PUBLIC "-//X//Y" "project.dtd">',
    "bare document type": "<!DOCTYPE Project>",
    "after a comment and a processing instruction": "<!-- c --><?t d?><!DOCTYPE Project>",
    "an element declaration only": "<!DOCTYPE Project [<!ELEMENT Project ANY>]>",
    "a parameter entity": '<!DOCTYPE Project [<!ENTITY % p "x">]>',
}


@pytest.mark.parametrize("form", list(_DECLARATION_FORMS))
@pytest.mark.parametrize("encoding", ["UTF-8", "UTF-16 little-endian, no mark"])
def test_every_form_of_document_type_is_refused(form: str, encoding: str) -> None:
    """Every document type is refused, not only one with an internal subset. Seen red on
    ``main``: all six forms in UTF-16 were read (ElementTree never fetches an external subset)."""
    document = (
        f'<?xml version="1.0"?>{_DECLARATION_FORMS[form]}'
        f"<Project {NS}><StartDate>2026-03-02T08:00:00</StartDate></Project>"
    )
    text = _READ_ENCODINGS[encoding](document).decode("utf-8-sig", errors="replace")
    with pytest.raises(ImporterError, match="DTD or entity declaration"):
        parse_mspdi_text(text)


def _bomb(depth: int = 9) -> str:
    """Billion laughs: ``depth`` levels of ten — a billion expansions of a three-letter word."""
    levels = "".join(f'<!ENTITY l{i} "{f"&l{i - 1};" * 10}">' for i in range(1, depth + 1))
    return (
        f'<?xml version="1.0"?><!DOCTYPE Project [<!ENTITY l0 "lol">{levels}]>'
        f"<Project {NS}><Title>&l{depth};</Title></Project>"
    )


@pytest.mark.parametrize("encoding", ["UTF-8", "UTF-16 little-endian, no mark"])
def test_a_bomb_is_refused_at_the_declaration_before_anything_is_built(
    encoding: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The refusal is the document-type callback's, which stops expat at once: no element and no
    character reaches the tree builder, and the bomb is refused whatever expat's own limits are.
    Seen red on ``main`` (UTF-16): refused only by expat's amplification limit, as 'malformed',
    after ~147 ms of expansion. Seen red with the callback removed (the same)."""
    seen: list[str] = []

    class Watching(ET.TreeBuilder):
        def start(self, tag: Any, attrs: Any) -> ET.Element:
            seen.append(tag)
            return super().start(tag, attrs)

        def data(self, data: str) -> None:
            seen.append(data)
            super().data(data)

    monkeypatch.setattr(mspdi.ET, "TreeBuilder", Watching)
    text = _READ_ENCODINGS[encoding](_bomb()).decode("utf-8-sig", errors="replace")
    with pytest.raises(ImporterError, match="DTD or entity declaration"):
        parse_mspdi_text(text)
    assert seen == []


@pytest.mark.parametrize(
    "spelled",
    [
        "<!-- <!ENTITY e 'x'> --><StartDate>2026-03-02T08:00:00</StartDate>",
        "<StartDate>2026-03-02T08:00:00</StartDate><Title><![CDATA[<!DOCTYPE x>]]></Title>",
    ],
    ids=["in a comment", "in a CDATA section"],
)
def test_a_declaration_keyword_anywhere_in_the_text_is_still_refused(spelled: str) -> None:
    """The keyword test stays in FRONT of the callback: a document that merely spells a
    declaration is refused, as it always was — hardening refuses more, never less — and as
    LODESTAR's reader refuses it (pull request #738, ruling G14: it reads exactly what this
    importer reads). Green on ``main``; seen red with the keyword test removed (the document is
    then read, the comment dropped and the CDATA kept as the title)."""
    with pytest.raises(ImporterError, match="DTD or entity declaration"):
        parse_mspdi_text(f"<Project {NS}>{spelled}</Project>")


@pytest.mark.parametrize(
    ("document", "message"),
    [
        ("<Project><Tasks></Project>", "mismatched tag: line 1, column 18"),
        ("", "no element found: line 1, column 0"),
        ("<Project>&nbsp;</Project>", "undefined entity: line 1, column 9"),
        ("<Project/><Project/>", "junk after document element: line 1, column 10"),
    ],
)
def test_a_malformed_document_keeps_its_message(document: str, message: str) -> None:
    """Law 2 holds for the words too: expat's message, with ElementTree's line and column, behind
    the same prefix as before. Green on ``main`` as on the fix; seen red with the prefix dropped
    or the column counted from 1."""
    with pytest.raises(ImporterError) as caught:
        parse_mspdi_text(document)
    assert str(caught.value) == f"malformed MSPDI XML: {message}"


def test_a_text_no_encoder_accepts_is_refused_not_crashed() -> None:
    """``parse_mspdi_text`` promises :class:`ImporterError` for any malformed input. Seen red on
    ``main``: an unpaired surrogate escaped as ``UnicodeEncodeError``."""
    with pytest.raises(ImporterError, match="malformed MSPDI XML"):
        parse_mspdi_text(f"<Project {NS}><Title>\ud800</Title></Project>")


def _signature(root: ET.Element) -> list[tuple[str, tuple[tuple[str, str], ...], Any, Any]]:
    out = []
    for element in root.iter():
        tag = element.tag.split("}", 1)[1] if "}" in element.tag else element.tag
        out.append((tag, tuple(sorted(element.attrib.items())), element.text, element.tail))
    return out


_TRACKED_XML = sorted(
    p for top in ("tests/fixtures", "00_REFERENCE_INTAKE") for p in (REPO / top).rglob("*.xml")
)


def test_the_tree_is_the_one_elementtree_built_on_every_tracked_xml() -> None:
    """Law 2 for the parse itself: on every XML document in the repository, the guarded parser
    builds, element for element (tag, attributes, text, tail), the tree ``ET.fromstring`` built
    from the same decoded text. Seen red with the namespace separator removed (``xmlns`` then
    arrives as an attribute). ``buffer_text`` off is an EQUIVALENT mutant — the builder joins a
    text run either way — and survives this test by design: it buys speed, not a different tree."""
    assert len(_TRACKED_XML) >= 30, "the corpus moved; re-count what this test compares"
    for path in _TRACKED_XML:
        text = path.read_bytes().decode("utf-8-sig", errors="replace")
        oracle = ET.fromstring(text)  # nosec B314  # a tracked, non-CUI fixture
        assert _signature(mspdi._parse_document(text)) == _signature(oracle), path.name


# --- 2. where the converter is looked for -----------------------------------------------------


def _converter(folder: Path) -> Path:
    """A converter folder as the installer lays one out: classes/MpxjToMspdi.class and a jar."""
    (folder / "classes").mkdir(parents=True)
    (folder / "classes" / "MpxjToMspdi.class").write_bytes(b"\xca\xfe\xba\xbe")
    (folder / "lib").mkdir()
    (folder / "lib" / "mpxj.jar").write_bytes(b"PK\x05\x06" + b"\x00" * 18)
    return folder


def _tidy(top: Path) -> None:
    """Folders 0755, files 0644, under ``top`` — so no fixture's permissions depend on the
    umask the suite runs under (a ``002`` umask would make every folder group-writable)."""
    for path in top.rglob("*"):
        path.chmod(0o755 if path.is_dir() else 0o644)


def _module_in(site: Path) -> str:
    """Where ``mpp_mpxj.py`` sits under a ``site-packages`` (or a checkout's ``src``)."""
    importers = site / "schedule_forensics" / "importers"
    importers.mkdir(parents=True)
    return str(importers / "mpp_mpxj.py")


def _windows_venv(root: Path) -> Path:
    (root / "venv").mkdir(parents=True)
    (root / "venv" / "pyvenv.cfg").write_text("home = C:\\Python313\n", encoding="utf-8")
    return root / "venv" / "Lib" / "site-packages"


def _posix_venv(root: Path) -> Path:
    (root / "venv").mkdir(parents=True)
    (root / "venv" / "pyvenv.cfg").write_text("home = /usr/bin\n", encoding="utf-8")
    return root / "venv" / "lib" / "python3.13" / "site-packages"


def _checkout(root: Path) -> Path:
    root.mkdir(parents=True)
    (root / "pyproject.toml").write_text("[project]\nname = 'x'\n", encoding="utf-8")
    return root / "src"


_LAYOUTS = {"Windows venv": _windows_venv, "POSIX venv": _posix_venv, "checkout": _checkout}


@pytest.fixture
def java_found(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    """The lookup finds a stand-in ``java`` (a real file the probe judges and never runs — since
    ADR-0550's amendment a Java is judged like the converter, so a bare string that names nothing
    on this machine could not be vouched for)."""
    monkeypatch.delenv("SF_MPXJ_HOME", raising=False)
    monkeypatch.delenv("_JAVA_OPTIONS", raising=False)
    java = tmp_path / "standin-jre" / "bin" / "java"
    java.parent.mkdir(parents=True)
    java.write_text("#!/bin/sh\nexit 0\n", encoding="utf-8")
    java.chmod(0o755)
    monkeypatch.setattr(mpp_mpxj, "_find_java", lambda: str(java))


@pytest.mark.parametrize("layout", list(_LAYOUTS))
def test_a_converter_planted_above_the_install_is_never_used(
    layout: str, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, java_found: None
) -> None:
    """With the real converter missing, a ``tools/mpxj`` several folders above the install (the
    ``C:\\tools\\mpxj`` any Windows user may create) is not found and nothing is available. Seen red
    on ``main`` in all three layouts: ``_mpxj_home()`` returned the planted folder, the capability
    said available, and a compiled ``MpxjToMspdi.class`` there RAN with the schedule's path."""
    planted = _converter(tmp_path / "tools" / "mpxj")
    site = _LAYOUTS[layout](tmp_path / "Users" / "op" / "ScheduleForensics")
    monkeypatch.setattr(mpp_mpxj, "__file__", _module_in(site))
    assert mpp_mpxj._mpxj_home() != planted
    cap = mpp_mpxj.probe_mpp_capability()
    assert not cap.available and cap.mpxj_home != planted
    assert cap.reason.startswith("MPXJ runner not found under ")


@pytest.mark.parametrize("layout", list(_LAYOUTS))
def test_the_documented_place_is_found_and_used(
    layout: str, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, java_found: None
) -> None:
    """The installer's ``<root>/tools/mpxj`` beside ``<root>/venv`` (ADR-0193) and a checkout's
    ``tools/mpxj`` are found with no configuration — what the installers print must agree with
    this. Green on ``main`` (the walk found them too); seen red with the venv depth miscounted."""
    root = tmp_path / "Users" / "op" / "ScheduleForensics"
    site = _LAYOUTS[layout](root)
    home = _converter(root / "tools" / "mpxj")
    monkeypatch.setattr(mpp_mpxj, "__file__", _module_in(site))
    _tidy(tmp_path)
    assert mpp_mpxj._mpxj_home() == home
    cap = mpp_mpxj.probe_mpp_capability()
    assert cap.available and cap.mpxj_home == home


def test_the_installers_place_is_named_when_the_converter_is_missing(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, java_found: None
) -> None:
    """A deployed install with no converter names where the installer puts it — not
    ``venv\\Lib\\tools\\mpxj``, the confusing path ADR-0193's operator was shown. Seen red on
    ``main`` (it named the folder inside the venv)."""
    root = tmp_path / "ScheduleForensics"
    monkeypatch.setattr(mpp_mpxj, "__file__", _module_in(_windows_venv(root)))
    cap = mpp_mpxj.probe_mpp_capability()
    assert cap.reason.startswith(f"MPXJ runner not found under {root / 'tools' / 'mpxj'} ")


def test_outside_the_documented_layouts_a_found_converter_is_refused_by_name(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, java_found: None
) -> None:
    """A package unpacked into a plain folder (``pip install --target C:\\x``) is neither layout;
    the not-found fallback it names, ``<parent>/tools/mpxj``, is exactly the plantable place, so a
    converter there is refused by name rather than run. Seen red on ``main`` (available) and with
    the documented-place check removed from the probe (available)."""
    planted = _converter(tmp_path / "tools" / "mpxj")
    monkeypatch.setattr(mpp_mpxj, "__file__", _module_in(tmp_path / "x"))
    _tidy(tmp_path)
    cap = mpp_mpxj.probe_mpp_capability()
    assert not cap.available
    assert cap.reason.startswith(f"MPXJ runner at {planted} is not used: it is neither")
    monkeypatch.setenv("SF_MPXJ_HOME", str(planted))  # the operator's own pin is honoured
    assert mpp_mpxj.probe_mpp_capability().available


def test_a_filesystem_root_is_never_the_install_root(monkeypatch: pytest.MonkeyPatch) -> None:
    """A venv at a drive root (``C:\\venv``) would make ``C:\\tools\\mpxj`` the installer's place;
    the installers never install there, so it is not one. Seen red with the root rule removed."""
    real_is_file = Path.is_file
    monkeypatch.setattr(Path, "is_file", lambda p: p.name == "pyvenv.cfg" or real_is_file(p))
    at_root = Path("/venv/lib/python3.13/site-packages/schedule_forensics/importers/m.py")
    assert mpp_mpxj._installer_root(at_root) is None
    below = Path("/home/op/SF/venv/lib/python3.13/site-packages/schedule_forensics/importers/m.py")
    assert mpp_mpxj._installer_root(below) == Path("/home/op/SF")


@pytest.fixture
def checkout_converter(tmp_path: Path, monkeypatch: pytest.MonkeyPatch, java_found: None) -> Path:
    """A checkout under ``tmp_path`` (mode 0700 from pytest) with its converter, in use."""
    root = tmp_path / "repo"
    site = _checkout(root)
    home = _converter(root / "tools" / "mpxj")
    monkeypatch.setattr(mpp_mpxj, "__file__", _module_in(site))
    _tidy(tmp_path)
    assert mpp_mpxj.probe_mpp_capability().available  # the control: nothing loose yet
    return home


@posix_only
@pytest.mark.parametrize(
    ("loose", "expected"),
    [
        (lambda h: h / "lib", "lib"),  # an added jar is on the class path
        (lambda h: h / "classes", "classes"),  # an added class shadows MPXJ's
        (lambda h: h / "classes" / "MpxjToMspdi.class", "MpxjToMspdi.class"),
        (lambda h: h / "lib" / "mpxj.jar", "mpxj.jar"),
        (lambda h: h.parent, "tools"),  # whoever can write here can swap mpxj out
    ],
)
def test_a_converter_another_user_can_change_is_refused_by_name(
    loose: Any, expected: str, checkout_converter: Path
) -> None:
    """POSIX: one world-writable part — a converter folder, a file the JVM loads, a folder above —
    and the converter is refused, the reason naming that part. Seen red on ``main`` (available
    in all five)."""
    target = loose(checkout_converter)
    target.chmod(target.stat().st_mode | stat.S_IWOTH)
    cap = mpp_mpxj.probe_mpp_capability()
    assert not cap.available
    assert f"{expected} (" in cap.reason and "can be changed by another user" in cap.reason


@posix_only
def test_a_sticky_folder_above_protects_what_is_below_it(checkout_converter: Path) -> None:
    """``/tmp``-style (world-writable, sticky) ABOVE the converter is fine — others cannot replace
    what they do not own — but inside the converter it is not (they could ADD a jar). Seen red
    with the sticky exception dropped (the first half refused) or extended to the converter's own
    folders (the second half available)."""
    tools = checkout_converter.parent
    tools.chmod(0o1777)
    assert mpp_mpxj.probe_mpp_capability().available
    (checkout_converter / "lib").chmod(0o1777)
    assert not mpp_mpxj.probe_mpp_capability().available


@posix_only
def test_a_converter_owned_by_another_user_is_refused(
    checkout_converter: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Its owner can always change it, whatever the mode bits say. As root the converter is given
    to another uid; as anyone else the process is told it is someone else (a root-owned file is
    trusted by design, so that trick cannot work as root). Seen red on ``main`` (available)."""
    me = os.geteuid()
    if me == 0:
        os.chown(checkout_converter, 4242, -1)
    else:
        monkeypatch.setattr(mpp_mpxj.os, "geteuid", lambda: me + 4242)
    cap = mpp_mpxj.probe_mpp_capability()
    assert not cap.available and "can be changed by another user" in cap.reason
    assert f"{checkout_converter} (" in cap.reason  # the converter folder itself, by name


@posix_only
@pytest.mark.parametrize("private", [True, False])
def test_group_write_is_trusted_only_for_the_users_own_group(
    private: bool, checkout_converter: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A ``002`` umask with a user-private group makes every folder group-writable by a group of
    one: trusted. Any other group: refused. Seen red on ``main`` for the shared group (available)
    and with the user-private-group exception removed (the user's own group refused)."""
    monkeypatch.setattr(mpp_mpxj, "_private_group", lambda _gid, _uid: private, raising=False)
    lib = checkout_converter / "lib"
    lib.chmod(lib.stat().st_mode | stat.S_IWGRP)
    assert mpp_mpxj.probe_mpp_capability().available is private


@posix_only
@pytest.mark.parametrize(
    ("user", "group", "others", "expected"),
    [
        (("op", 1000), ("op", []), [], True),  # the user's own primary group, nobody else in it
        (("op", 1000), ("op", ["op"]), [], True),
        (("op", 1000), ("op", []), [("op-alias", 1000, 1000)], True),  # the same account again
        (("op", 1000), ("users", []), [], False),  # primary, but a shared group (SUSE's default)
        (("op", 1000), ("op", ["eve"]), [], False),  # named for the user, but eve is in it
        (("op", 1001), ("op", []), [], False),  # not the user's primary group
        # eve's PRIMARY group is op's (``useradd -g op eve``): a primary group is listed in no
        # member list, so only the password database says so — the review finding on 741
        (("op", 1000), ("op", []), [("eve", 2002, 1000)], False),
    ],
)
def test_the_private_group_rule(
    user: tuple[str, int],
    group: tuple[str, list[str]],
    others: list[tuple[str, int, int]],
    expected: bool,
    monkeypatch: Any,
) -> None:
    """The user-private-group test itself, against fixed passwd/group entries — the WHOLE password
    database is fixed too, so no account of the machine running the suite decides a case. Seen red
    with any one of its four conditions dropped; the last case was seen red on ``469e0b95`` (True:
    an account whose primary group this is may write whatever the group may write)."""
    import grp
    import pwd

    def account(name: str, uid: int, gid: int) -> Any:
        return type("pw", (), {"pw_name": name, "pw_uid": uid, "pw_gid": gid})

    pw = account(user[0], 1000, user[1])
    gr = type("gr", (), {"gr_name": group[0], "gr_mem": group[1]})
    monkeypatch.setattr(pwd, "getpwuid", lambda _uid: pw)
    monkeypatch.setattr(pwd, "getpwall", lambda: [pw, *(account(*other) for other in others)])
    monkeypatch.setattr(grp, "getgrgid", lambda _gid: gr)
    assert mpp_mpxj._private_group(1000, 1000) is expected

    def missing(_n: int) -> Any:
        raise KeyError(_n)

    monkeypatch.setattr(grp, "getgrgid", missing)
    assert mpp_mpxj._private_group(1000, 1000) is False  # an unknown group is not vouched for


# --- 2b. who else can change it — as the kernel decides, not as the mode bits look ------------
#
# ADR-0550's amendment (2026-12-02): the audit of 741 found four ways another account could change
# what the JVM loads while the check above said nobody could. Each was proven with the kernel
# first (a second uid really did change the file, or replace it) and is refused by LODESTAR's
# bridge (pull request 738), whose judgment the product now shares.

_NO_ID = 0xFFFFFFFF
_USER_OBJ, _USER, _GROUP_OBJ, _GROUP, _MASK, _OTHER = 1, 2, 4, 8, 16, 32


def _acl_blob(*entries: tuple[int, int, int]) -> bytes:
    """A POSIX ACL as Linux keeps it in ``system.posix_acl_*``: version 2, then 8-byte entries."""
    return struct.pack("<I", 2) + b"".join(struct.pack("<HHI", *entry) for entry in entries)


def _as_private_group(monkeypatch: pytest.MonkeyPatch, gid: int, *, sharer: bool = False) -> None:
    """The password and group databases of a ``002``-umask Linux user: the running account ``op``
    (this process's effective uid) whose primary group ``gid`` is named ``op`` and lists nobody —
    and, with ``sharer``, an account ``eve`` whose PRIMARY group is that same group."""
    import grp
    import pwd

    me = os.geteuid()
    op = type("pw", (), {"pw_name": "op", "pw_uid": me, "pw_gid": gid})
    eve = type("pw", (), {"pw_name": "eve", "pw_uid": me + 4242, "pw_gid": gid})
    group = type("gr", (), {"gr_name": "op", "gr_mem": []})

    def by_uid(uid: int) -> Any:
        if uid == me:
            return op
        raise KeyError(uid)

    def by_gid(wanted: int) -> Any:
        if wanted == gid:
            return group
        raise KeyError(wanted)

    monkeypatch.setattr(pwd, "getpwuid", by_uid)
    monkeypatch.setattr(pwd, "getpwall", lambda: [op, eve] if sharer else [op])
    monkeypatch.setattr(grp, "getgrgid", by_gid)


@posix_only
@pytest.mark.parametrize("sharer", [False, True], ids=["the user's own", "also eve's primary"])
def test_a_group_that_is_another_accounts_primary_group_is_not_private(
    sharer: bool, checkout_converter: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """``lib`` group-writable by the operator's own private group: trusted — unless another
    account has that group as its PRIMARY group, which no member list shows; that account can
    then add a jar to the class path (proven with the kernel: a uid whose primary gid was the
    group opened such a 0664 file for writing). The review finding on 741, end to end. Seen red
    on ``469e0b95`` (available with eve)."""
    lib = checkout_converter / "lib"
    lib.chmod(lib.stat().st_mode | stat.S_IWGRP)
    _as_private_group(monkeypatch, lib.stat().st_gid, sharer=sharer)
    cap = mpp_mpxj.probe_mpp_capability()
    assert cap.available is not sharer
    if sharer:
        assert f"{lib} (" in cap.reason and "can be changed by another user" in cap.reason


@pytest.mark.skipif(
    os.name != "posix" or not hasattr(os, "setxattr"), reason="POSIX ACLs as Linux keeps them"
)
@pytest.mark.parametrize(
    ("their_bits", "mask", "available"),
    [(6, 6, False), (4, 6, True), (6, 4, True)],
    ids=["another user may write", "another user may only read", "the mask takes write away"],
)
def test_an_access_control_list_that_lets_another_user_write_is_refused(
    their_bits: int,
    mask: int,
    available: bool,
    checkout_converter: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """A REAL access-control list on the class the JVM runs, naming another uid. With an ACL the
    mode's group bits ARE the mask, so the file reads ``rw-rw-r--`` with the operator's own
    private group — the bits alone say nobody else — while the kernel lets that uid write it
    (proven: it opened such a file for writing). The twins: read-only for them, or write taken
    away by the mask. Seen red on ``469e0b95`` (available: the ACL was never read)."""
    target = checkout_converter / "classes" / "MpxjToMspdi.class"
    entries = [
        (_USER_OBJ, 6, _NO_ID),
        (_USER, their_bits, os.geteuid() + 4242),
        (_GROUP_OBJ, 4, _NO_ID),
        (_MASK, mask, _NO_ID),
        (_OTHER, 4, _NO_ID),
    ]
    try:
        os.setxattr(target, "system.posix_acl_access", _acl_blob(*entries))
    except OSError as exc:  # pragma: no cover — a file system without ACLs (the fake test runs)
        pytest.skip(f"no POSIX ACL on this file system: {exc.strerror}")
    _as_private_group(monkeypatch, target.stat().st_gid)
    cap = mpp_mpxj.probe_mpp_capability()
    assert cap.available is available
    if not available:
        assert f"{target} (" in cap.reason


_THEIRS, _OWN = "another account's id", "the operator's private group"


@posix_only
@pytest.mark.parametrize(
    ("attribute", "entries", "available"),
    [
        pytest.param(
            "system.posix_acl_access",
            [(_USER_OBJ, 7, _NO_ID), (_USER, 7, _THEIRS), (_GROUP_OBJ, 5, _NO_ID),
             (_MASK, 7, _NO_ID), (_OTHER, 5, _NO_ID)],
            False, id="a named user may write",
        ),
        pytest.param(
            "system.posix_acl_access",
            [(_USER_OBJ, 7, _NO_ID), (_GROUP_OBJ, 5, _NO_ID), (_GROUP, 7, _THEIRS),
             (_MASK, 7, _NO_ID), (_OTHER, 5, _NO_ID)],
            False, id="a named group that is not the operator's may write",
        ),
        pytest.param(
            "system.posix_acl_access",
            [(_USER_OBJ, 7, _NO_ID), (_GROUP_OBJ, 5, _NO_ID), (_GROUP, 7, _OWN),
             (_MASK, 7, _NO_ID), (_OTHER, 5, _NO_ID)],
            True, id="the operator's own private group may write",
        ),
        pytest.param(
            "system.posix_acl_access",
            [(_USER_OBJ, 7, _NO_ID), (_USER, 7, _THEIRS), (_GROUP_OBJ, 5, _NO_ID),
             (_MASK, 5, _NO_ID), (_OTHER, 5, _NO_ID)],
            True, id="the mask takes a named user's write away",
        ),
        pytest.param(
            "system.posix_acl_default",
            [(_USER_OBJ, 7, _NO_ID), (_USER, 7, _THEIRS), (_GROUP_OBJ, 5, _NO_ID),
             (_MASK, 7, _NO_ID), (_OTHER, 5, _NO_ID)],
            False, id="a default ACL hands write to what is made in the folder later",
        ),
        pytest.param(
            "system.posix_acl_default",
            [(_USER_OBJ, 7, _NO_ID), (_USER, 5, _THEIRS), (_GROUP_OBJ, 5, _NO_ID),
             (_MASK, 7, _NO_ID), (_OTHER, 5, _NO_ID)],
            True, id="a default ACL that hands them only read",
        ),
    ],
)  # fmt: skip
def test_every_kind_of_acl_entry_is_judged(
    attribute: str,
    entries: list[tuple[int, int, Any]],
    available: bool,
    checkout_converter: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Each kind of entry, read through a fake ``getxattr`` (so it runs on every POSIX file system,
    the real-ACL test above aside): a named user or a named group other than the operator's own
    private group that may write — through the mask — is refused, and so is a folder's DEFAULT
    ACL that would hand them write to what is made in it later. The twins stay trusted. Seen red
    on ``469e0b95`` (available in every case)."""
    lib = checkout_converter / "lib"
    gid = lib.stat().st_gid
    _as_private_group(monkeypatch, gid)
    ids = {_THEIRS: os.geteuid() + 4242, _OWN: gid}
    blob = _acl_blob(*((tag, bits, ids.get(who, who)) for tag, bits, who in entries))

    def getxattr(path: Any, name: str, *, follow_symlinks: bool = True) -> bytes:
        if Path(path) == lib and name == attribute:
            return blob
        raise OSError(errno.ENODATA, "No data available")

    monkeypatch.setattr(mpp_mpxj.os, "getxattr", getxattr, raising=False)
    cap = mpp_mpxj.probe_mpp_capability()
    assert cap.available is available
    if not available:
        assert f"{lib} (" in cap.reason


@posix_only
@pytest.mark.parametrize("answer", ["unreadable", "not an ACL"])
def test_an_acl_that_cannot_be_read_vouches_for_nothing(
    answer: str, checkout_converter: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """An ACL the kernel will not show, or bytes that are no POSIX ACL, cannot say nobody else may
    write: refused, by name. Seen red on ``469e0b95`` (available: no ACL was ever read)."""
    lib = checkout_converter / "lib"

    def getxattr(path: Any, name: str, *, follow_symlinks: bool = True) -> bytes:
        if Path(path) == lib and name == "system.posix_acl_access":
            if answer == "unreadable":
                raise OSError(errno.EACCES, "Permission denied")
            return b"\x01\x00\x00\x00garbage!"
        raise OSError(errno.ENODATA, "No data available")

    monkeypatch.setattr(mpp_mpxj.os, "getxattr", getxattr, raising=False)
    cap = mpp_mpxj.probe_mpp_capability()
    assert not cap.available and f"{lib} (" in cap.reason


@posix_only
@pytest.mark.parametrize(
    ("mode", "available"),
    [(0o777, False), (0o755, True), (0o1777, True)],
    ids=["world-writable", "the operator's own", "sticky"],
)
def test_a_linked_file_is_judged_where_it_really_is(
    mode: int, available: bool, checkout_converter: Path, tmp_path: Path
) -> None:
    """The class the JVM loads is a symbolic link to a file the operator owns (0644) in a folder
    elsewhere. The JVM loads the TARGET, so whoever can change the target's folder can swap the
    class (proven with the kernel: another uid replaced such a target by a rename). Judged at its
    real path with every folder above it: a world-writable folder there is refused by name; the
    operator's own folder, or a sticky one (others cannot replace what they do not own), is not.
    Seen red on ``469e0b95`` (available: a link was judged by its target's own mode alone)."""
    elsewhere = tmp_path / "elsewhere"
    elsewhere.mkdir()
    real = elsewhere / "MpxjToMspdi.class"
    real.write_bytes(b"\xca\xfe\xba\xbe")
    real.chmod(0o644)
    link = checkout_converter / "classes" / "MpxjToMspdi.class"
    link.unlink()
    link.symlink_to(real)
    elsewhere.chmod(mode)
    cap = mpp_mpxj.probe_mpp_capability()
    assert cap.available is available
    if not available:
        assert f"{elsewhere} (" in cap.reason


@posix_only
@pytest.mark.parametrize(
    ("loaded", "named"),
    [
        # Linux's ``lib/*`` takes ``.JAR`` as well as ``.jar`` (measured, JDK 21)
        (lambda home: home / "lib" / "extra.JAR", "extra.JAR"),
        # ``classes`` is a folder of classes, all of it: a class there shadows MPXJ's own
        (lambda home: home / "classes" / "org" / "Helper.class", "Helper.class"),
        # a FOLDER named ``*.jar`` in ``lib`` is a folder of classes too (measured, JDK 21)
        (lambda home: home / "lib" / "unpacked.jar" / "Evil.class", "Evil.class"),
    ],
    ids=["an upper-case jar", "a class under classes", "a folder named as a jar"],
)
def test_every_file_the_jvm_may_load_is_judged(
    loaded: Any, named: str, checkout_converter: Path
) -> None:
    """The judgment covers what ``-cp classes:lib/*`` may load — every file under ``classes``,
    and every entry of ``lib`` whose name ends in ``.jar`` in any case, a folder included — not
    only ``MpxjToMspdi.class`` and the lower-case ``*.jar`` files. The twin: the same file,
    writable by the operator alone, is fine. Seen red on ``469e0b95`` (available, 0666)."""
    target = loaded(checkout_converter)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(b"PK\x05\x06")
    _tidy(checkout_converter)
    assert mpp_mpxj.probe_mpp_capability().available  # the twin
    target.chmod(0o666)
    cap = mpp_mpxj.probe_mpp_capability()
    assert not cap.available
    assert f"{target} (" in cap.reason and "can be changed by another user" in cap.reason


@posix_only
def test_a_folder_whose_entries_cannot_be_listed_vouches_for_nothing(
    checkout_converter: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """What is in a folder of the class path that cannot be listed cannot be vouched for: refused,
    naming the folder and saying why (not that another user can change it). Seen red on
    ``469e0b95`` (available: the folder was never listed)."""
    hidden = checkout_converter / "classes" / "org"
    hidden.mkdir()
    listdir = os.listdir

    def refusing(path: Any = ".") -> list[str]:
        if Path(path) == hidden.resolve():
            raise PermissionError(errno.EACCES, "Permission denied", str(path))
        return listdir(path)

    monkeypatch.setattr(mpp_mpxj.os, "listdir", refusing)
    cap = mpp_mpxj.probe_mpp_capability()
    assert not cap.available
    assert f"{hidden.resolve()} cannot be read" in cap.reason
    assert "can be changed by another user" not in cap.reason


# --- 2c. the Java runtime, judged as the converter is (ADR-0550's amendment, C5) ---------------

#: The lookup as the module defines it — the fixtures above replace it with a stand-in, and these
#: tests need its real order (``SF_JAVA`` first).
_FIND_JAVA = mpp_mpxj._find_java


def _a_java(folder: Path) -> Path:
    """A stand-in ``java`` (the probe judges it, never runs it): 0755, in 0755 folders."""
    folder.mkdir(parents=True, exist_ok=True)
    java = folder / "java"
    java.write_text("#!/bin/sh\nexit 0\n", encoding="utf-8")
    java.chmod(0o755)
    folder.chmod(0o755)
    return java


@posix_only
@pytest.mark.parametrize(
    ("loosen", "named"),
    [
        (lambda java: java.chmod(0o777), "java"),
        (lambda java: java.parent.chmod(0o777), "bin"),
        (lambda java: java.parent.parent.chmod(0o777), "jdk"),
    ],
    ids=["the program", "its folder", "a folder above"],
)
def test_a_java_runtime_another_user_can_change_is_never_run(
    loosen: Any,
    named: str,
    checkout_converter: Path,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """C5: the program that runs with the schedule in hand is judged as the converter is — at its
    REAL path, with every folder above it — and refused by name when another user could change it
    (measured on ``e6bf2078``: a ``java`` owned by another account, named by ``SF_JAVA``, was used).
    ``SF_JAVA`` is the answer: refused, never passed over for another Java. The twin: the same Java,
    writable by the operator alone, is used. Seen red on ``e6bf2078`` (available: never judged)."""
    monkeypatch.setattr(mpp_mpxj, "_find_java", _FIND_JAVA)
    jdk = tmp_path / "jdk"
    jdk.mkdir()
    jdk.chmod(0o755)
    java = _a_java(jdk / "bin")
    monkeypatch.setenv("SF_JAVA", str(java))
    assert mpp_mpxj.probe_mpp_capability().available  # the twin
    loosen(java)
    cap = mpp_mpxj.probe_mpp_capability()
    assert not cap.available and cap.java is None
    place = {"java": java, "bin": java.parent, "jdk": jdk}[named]
    assert f"{place} (" in cap.reason and "can be changed by another user" in cap.reason
    assert "SF_JAVA" in cap.reason


@posix_only
@pytest.mark.parametrize(
    ("mode", "available"),
    [(0o777, False), (0o755, True)],
    ids=["world-writable", "the operator's own"],
)
def test_a_linked_java_is_judged_and_run_where_it_really_is(
    mode: int,
    available: bool,
    checkout_converter: Path,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """C5: ``SF_JAVA`` names a link; the program it leads to is in a folder elsewhere. Judged at
    its REAL path with every folder above it — and, when used, the REAL path is what runs, so a link
    changed after the judgment cannot change the program (LODESTAR's bridge runs its real path too).
    Seen red on ``e6bf2078``: available with the folder world-writable, and the LINK in the argv."""
    monkeypatch.setattr(mpp_mpxj, "_find_java", _FIND_JAVA)
    real = _a_java(tmp_path / "elsewhere")
    link = tmp_path / "pinned" / "java"
    link.parent.mkdir()
    link.symlink_to(real)
    real.parent.chmod(mode)
    monkeypatch.setenv("SF_JAVA", str(link))
    cap = mpp_mpxj.probe_mpp_capability()
    assert cap.available is available
    if available:
        assert cap.java == os.path.realpath(real)
        argv = mpp_mpxj._build_command(cap, Path("in.mpp"), Path("out.xml"), Path("work"))
        assert argv[0] == os.path.realpath(real)
    else:
        assert f"{real.parent} (" in cap.reason and "can be changed by another user" in cap.reason


# --- 2d. every link on the way, judged (ADR-0550's amendment, C6) ------------------------------


def _through_a_link(tmp_path: Path, mode: int) -> tuple[Path, Path]:
    """``<T>/safe`` (the operator's, 0755) holds the jar; ``<T>/srv`` holds a LINK ``l`` to it, and
    ``srv`` gets ``mode``. Returns ``(srv, the path through it)``: ``<T>/srv/l/extra.jar``."""
    safe = tmp_path / "safe"
    safe.mkdir()
    (safe / "extra.jar").write_bytes(b"PK\x05\x06")
    srv = tmp_path / "srv"
    srv.mkdir()
    (srv / "l").symlink_to(safe)
    safe.chmod(0o755)
    srv.chmod(mode)
    return srv, srv / "l" / "extra.jar"


@posix_only
@pytest.mark.parametrize(
    ("mode", "available"),
    [(0o777, False), (0o755, True), (0o1777, True)],
    ids=["world-writable", "the operator's own", "sticky"],
)
def test_a_jar_reached_through_a_link_in_another_users_folder_is_refused(
    mode: int, available: bool, checkout_converter: Path, tmp_path: Path
) -> None:
    """C6: ``lib/extra.jar`` is a link to ``<T>/srv/l/extra.jar``, where ``l`` is ITSELF a link kept
    in ``<T>/srv``. The real path (in the operator's own folder) is safe, but whoever can write
    ``<T>/srv`` can swap ``l`` and so the jar the JVM opens (proven with the kernel: another uid
    replaced such a link). Every link met on the way is judged — its folder with every folder above
    it. The twins: the operator's own folder, or a sticky one holding the operator's link. Seen red
    on ``f0d8a2bf`` (available: the folder of the link in between was never judged)."""
    srv, through = _through_a_link(tmp_path, mode)
    (checkout_converter / "lib" / "extra.jar").symlink_to(through)
    cap = mpp_mpxj.probe_mpp_capability()
    assert cap.available is available
    if not available:
        assert f"{srv} (" in cap.reason and "can be changed by another user" in cap.reason


@posix_only
@pytest.mark.parametrize(("mode", "available"), [(0o777, False), (0o755, True)])
def test_a_pinned_converter_reached_through_a_link_is_judged_on_the_way(
    mode: int, available: bool, checkout_converter: Path, tmp_path: Path, monkeypatch: Any
) -> None:
    """C6: ``SF_MPXJ_HOME`` names a link to the converter, kept in a folder of its own. The class
    path is built from the PINNED path, so the folder holding that link decides what the JVM loads:
    judged, refused by name when another user can write it. Seen red on ``f0d8a2bf``."""
    pins = tmp_path / "pins"
    pins.mkdir()
    (pins / "mpxj").symlink_to(checkout_converter)
    pins.chmod(mode)
    monkeypatch.setenv("SF_MPXJ_HOME", str(pins / "mpxj"))
    cap = mpp_mpxj.probe_mpp_capability()
    assert cap.available is available
    if not available:
        assert f"{pins} (" in cap.reason


@pytest.mark.skipif(
    os.name != "posix" or os.geteuid() != 0, reason="giving a link to another uid needs root"
)
def test_a_link_another_user_owns_is_refused_even_in_a_sticky_folder(
    checkout_converter: Path, tmp_path: Path
) -> None:
    """C6: in a sticky folder the OWNER of an entry may replace it — so a link there that another
    user owns is theirs to repoint. Refused by name; the twin (the same link, the operator's) is
    the sticky case of the first C6 test. Seen red on ``f0d8a2bf``."""
    _srv, through = _through_a_link(tmp_path, 0o1777)
    os.lchown(through.parent, 4242, -1)  # <T>/srv/l, the link in between
    (checkout_converter / "lib" / "extra.jar").symlink_to(through)
    cap = mpp_mpxj.probe_mpp_capability()
    assert not cap.available and f"{through.parent} (" in cap.reason


@posix_only
def test_links_are_followed_as_the_kernel_follows_them(tmp_path: Path) -> None:
    """The walk behind C6, against a chain whose answer is known by construction: a RELATIVE link
    (``a/l1 -> ../b/l2``), an ABSOLUTE one (``b/l2 -> <T>/c/l3``), a relative one through ``..``
    (``c/l3 -> ../d/../safe``) — met in that order, each once; and the kernel's own resolution
    (``realpath``) lands where the chain says. A walk that resolved a relative target from the wrong
    folder would miss ``b/l2`` and ``c/l3``. Seen red on ``f0d8a2bf`` (no such walk)."""
    for name in ("a", "b", "c", "d", "safe"):
        (tmp_path / name).mkdir()
    (tmp_path / "safe" / "x.jar").write_bytes(b"PK")
    (tmp_path / "a" / "l1").symlink_to("../b/l2")
    (tmp_path / "b" / "l2").symlink_to(tmp_path / "c" / "l3")
    (tmp_path / "c" / "l3").symlink_to("../d/../safe")
    path = tmp_path / "a" / "l1" / "x.jar"
    assert os.path.realpath(path) == os.path.realpath(tmp_path / "safe" / "x.jar")
    real = Path(os.path.realpath(tmp_path))
    assert mpp_mpxj._links_on_the_way(path) == [
        real / "a" / "l1",
        real / "b" / "l2",
        real / "c" / "l3",
    ]


# --- 2e. one path, judged and run (D3, D6, D7, D8, D9, D15) ------------------------------------
#
# Each hole below was measured END TO END on ``b5c6aae5`` before a line changed — the real JVM, the
# real converter, the reference ``.mpp``: what the judgment judged was recorded, and what the JVM
# loaded (its own class-load log) or ran (a planted program writing a file) was read back. In each
# the product ran something it never judged. LODESTAR's bridge (pull request 738) refuses, or judges
# and runs one path, in every case; its design is the one ported.


@pytest.mark.parametrize("where", ["pinned", "a checkout"])
def test_a_converter_whose_path_holds_the_class_path_separator_is_refused(
    where: str, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, java_found: None
) -> None:
    """D6: Java splits its class path on ``os.pathsep``, so ``<T>/odd:dir/mpxj/classes`` reaches the
    JVM as ``<T>/odd`` and ``dir/mpxj/classes`` — ``<T>/odd`` an entry of its own, never judged
    (measured on ``b5c6aae5``: a ``MpxjToMspdi.class`` planted in ``<T>/odd`` RAN with the
    schedule's path). Refused by name before anything is judged, pinned or found in a checkout.
    Seen red on ``b5c6aae5`` (available in both)."""
    parent = tmp_path / f"odd{os.pathsep}dir"
    (tmp_path / "odd").mkdir()  # what the JVM would read as a class-path entry of its own
    if where == "pinned":
        home = _converter(parent / "mpxj")
        monkeypatch.setenv("SF_MPXJ_HOME", str(home))
    else:
        root = parent / "repo"
        site = _checkout(root)
        home = _converter(root / "tools" / "mpxj")
        monkeypatch.setattr(mpp_mpxj, "__file__", _module_in(site))
    _tidy(tmp_path)
    cap = mpp_mpxj.probe_mpp_capability()
    assert not cap.available and cap.java is None
    assert cap.reason.startswith(f"MPXJ runner at {home} is not used: ")
    assert f"contains {os.pathsep!r}" in cap.reason


@pytest.mark.parametrize(
    "lib",
    [
        pytest.param("a link to nothing", marks=posix_only),
        "missing",
        "empty",
        "only a folder named as a jar",
    ],
)
def test_a_converter_whose_lib_holds_no_jar_file_is_refused_as_incomplete(
    lib: str, checkout_converter: Path, tmp_path: Path
) -> None:
    """D7: the class path names ``lib/*`` whatever ``lib`` is when the JVM starts, but a ``lib``
    that was not a folder at the probe was left out of the judgment — so a folder that appeared at
    a dangling link's target LATER was loaded unjudged (measured on ``b5c6aae5``: in one ingest the
    JVM loaded MPXJ from a world-writable folder made after the probe, and converted). A converter
    is complete when ``lib`` is a folder holding at least one ``.jar`` FILE, as LODESTAR's bridge
    requires; otherwise it is refused by name. The twin: the link, once it leads to a folder
    holding a jar, is used — and judged there. Seen red on ``b5c6aae5`` (available in all four)."""
    folder = checkout_converter / "lib"
    shutil.rmtree(folder)
    later = tmp_path / "later"
    if lib == "a link to nothing":
        folder.symlink_to(later)
    elif lib == "empty":
        folder.mkdir()
    elif lib == "only a folder named as a jar":
        (folder / "unpacked.jar").mkdir(parents=True)
    cap = mpp_mpxj.probe_mpp_capability()
    assert not cap.available and cap.java is None
    incomplete = f"MPXJ runner at {checkout_converter} is not used: it is incomplete"
    assert cap.reason.startswith(incomplete)
    assert f"{folder} " in cap.reason
    if lib == "a link to nothing":
        later.mkdir()
        (later / "mpxj.jar").write_bytes(b"PK\x05\x06")
        assert mpp_mpxj.probe_mpp_capability().available
        later.chmod(0o777)
        cap = mpp_mpxj.probe_mpp_capability()
        assert not cap.available and f"{later} (" in cap.reason


@posix_only
@pytest.mark.parametrize(
    ("mode", "available"),
    [(0o777, False), (0o755, True)],
    ids=["another user can add a jar", "the operator's own"],
)
def test_a_pinned_converter_through_a_link_and_dotdot_is_judged_where_it_runs(
    mode: int, available: bool, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, java_found: None
) -> None:
    """D8: ``SF_MPXJ_HOME=<T>/t/l/../m``, ``<T>/t/l`` a link to ``<T>/s/sub``. The kernel reads it
    through the link (``<T>/s/m``), ``os.path.abspath`` as written (``<T>/t/m``): the product
    checked and judged the first and built the class path from the second (measured on
    ``b5c6aae5``: ``s/m`` judged, ``t/m`` never; the JVM loaded MPXJ from ``t/m``, its ``lib``
    world-writable).
    The pin is made absolute ONCE, as LODESTAR's bridge makes it — ``<T>/t/m`` — and that one folder
    is judged and is the class path. Seen red on ``b5c6aae5``: available with ``t/m/lib``
    world-writable, and ``<T>/t/l/../m`` in the capability."""
    (tmp_path / "s" / "sub").mkdir(parents=True)
    _converter(tmp_path / "s" / "m")  # what the kernel's reading names
    written = _converter(tmp_path / "t" / "m")  # the path as written: what the JVM is given
    (tmp_path / "t" / "l").symlink_to(tmp_path / "s" / "sub")
    _tidy(tmp_path)
    (written / "lib").chmod(mode)
    monkeypatch.setenv("SF_MPXJ_HOME", f"{tmp_path}/t/l/../m")
    cap = mpp_mpxj.probe_mpp_capability()
    assert (cap.available, cap.mpxj_home) == (available, written)
    if available:
        assert mpp_mpxj._classpath(cap.mpxj_home).split(os.pathsep) == [
            str(written / "classes"),
            str(written / "lib" / "*"),
        ]
    else:
        lib = written / "lib"
        assert f"{lib} (" in cap.reason and "can be changed by another user" in cap.reason


def test_a_relative_pin_is_made_absolute_once_where_it_is_judged(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, java_found: None
) -> None:
    """D15: a RELATIVE ``SF_MPXJ_HOME`` stayed relative in the capability and was resolved again at
    every command build, so a change of working folder between the probe and the JVM's start ran a
    tree never judged (measured on ``b5c6aae5``: in one ingest, a ``MpxjToMspdi.class`` planted in
    the second folder's ``conv`` RAN). The probe makes the pin absolute once; both argv builders
    give the JVM that folder. Seen red on ``b5c6aae5`` (``conv`` in the capability, the second
    folder's on the class path)."""
    _converter(tmp_path / "A" / "conv")
    _converter(tmp_path / "B" / "conv")
    _tidy(tmp_path)
    monkeypatch.setenv("SF_MPXJ_HOME", "conv")
    monkeypatch.chdir(tmp_path / "A")
    judged = Path(os.getcwd()) / "conv"
    cap = mpp_mpxj.probe_mpp_capability()
    assert cap.available and cap.mpxj_home == judged
    monkeypatch.chdir(tmp_path / "B")
    expected = [str(judged / "classes"), str(judged / "lib" / "*")]
    for argv in (
        mpp_mpxj._build_command(cap, Path("in.mpp"), Path("out.xml"), Path("work")),
        mpp_mpxj._server_argv(str(cap.java), cap.mpxj_home, Path("work")),
    ):
        assert argv[argv.index("-cp") + 1].split(os.pathsep) == expected


@pytest.mark.parametrize("pin", ["a path to nothing", "a folder"])
def test_an_sf_java_that_names_no_program_is_refused_by_name_never_passed_over(
    pin: str, checkout_converter: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """D3: an ``SF_JAVA`` that is set but is not a file was passed over in silence and the lookup
    went on to ``JAVA_HOME`` — which Java runs changed without a word, which ADR-0550 says it never
    does (measured on ``b5c6aae5``: ``JAVA_HOME``'s Java in the capability). The pin is the answer:
    refused by name, no other Java tried, as LODESTAR's bridge refuses it. The twin: with
    ``SF_JAVA`` removed, ``JAVA_HOME``'s Java is used. Seen red on ``b5c6aae5`` (available)."""
    monkeypatch.setattr(mpp_mpxj, "_find_java", _FIND_JAVA)
    jdk = tmp_path / "jdk"
    _a_java(jdk / "bin")
    jdk.chmod(0o755)
    monkeypatch.setenv("JAVA_HOME", str(jdk))  # a Java the lookup would otherwise go on to
    named = tmp_path / ("no-such-java" if pin == "a path to nothing" else "not-a-java")
    if pin == "a folder":
        named.mkdir()
    monkeypatch.setenv("SF_JAVA", str(named))
    cap = mpp_mpxj.probe_mpp_capability()
    assert not cap.available and cap.java is None
    assert cap.reason.startswith(f"the Java runtime at {named} is not used: it is not a file")
    assert "SF_JAVA" in cap.reason
    monkeypatch.delenv("SF_JAVA")
    assert mpp_mpxj.probe_mpp_capability().available  # the twin


@posix_only
@pytest.mark.parametrize("route", ["SF_JAVA", "JAVA_HOME", "PATH"])
def test_a_java_named_through_a_link_and_dotdot_is_never_the_one_behind_the_link(
    route: str, checkout_converter: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """D9: a Java named through ``<link>/..`` — ``<T>/t/l/../m``, ``<T>/t/l`` a link to
    ``<T>/s/sub`` in a folder anyone may write. The judgment's walk read the path as written
    (``abspath`` drops ``l/..``) and never met the link, while the program judged and run was the
    kernel's reading, THROUGH it — and that was resolved again at the END of the probe (measured
    on ``b5c6aae5``: ``<T>/t`` never judged; the link repointed right after the judgment, and an
    unjudged program RAN). The path is now read once, as written — as LODESTAR's bridge reads it —
    so the link is never consulted; ``<T>/t/m`` holds no Java, so nothing is used. Seen red on
    ``b5c6aae5`` (available on all three routes: the Java behind the link)."""
    monkeypatch.setattr(mpp_mpxj, "_find_java", _FIND_JAVA)
    for name in ("SF_JAVA", "JAVA_HOME", "LOCALAPPDATA"):
        monkeypatch.delenv(name, raising=False)
    monkeypatch.setenv("PATH", str(tmp_path / "nothing-on-the-path"))
    monkeypatch.setattr(mpp_mpxj, "_portable_jre_dir", lambda: tmp_path / "no-jre-here")
    monkeypatch.setattr(mpp_mpxj, "_WINDOWS_JAVA_ROOTS", ())
    monkeypatch.setattr(mpp_mpxj, "_POSIX_JAVA_GLOBS", ())
    _a_java(tmp_path / "s" / "m" / "bin")  # the Java the kernel's reading reaches
    (tmp_path / "s" / "sub").mkdir()
    (tmp_path / "t").mkdir()
    (tmp_path / "t" / "l").symlink_to(tmp_path / "s" / "sub")
    (tmp_path / "t").chmod(0o777)  # anyone may repoint l
    via = f"{tmp_path}/t/l/../m"
    if route == "SF_JAVA":
        monkeypatch.setenv("SF_JAVA", f"{via}/bin/java")
    elif route == "JAVA_HOME":
        monkeypatch.setenv("JAVA_HOME", via)
    else:
        monkeypatch.setenv("PATH", f"{via}/bin")
    cap = mpp_mpxj.probe_mpp_capability()
    assert not cap.available and cap.java is None
    assert cap.reason.startswith(
        f"the Java runtime at {tmp_path}/t/m/bin/java is not used: it is not a file"
    )


@posix_only
def test_the_java_that_runs_is_the_real_path_judged_not_one_resolved_after(
    checkout_converter: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """D9: the Java's REAL path is resolved FIRST; that string is judged and is what the capability
    carries, so a link repointed after the judgment cannot change the program. ``SF_JAVA`` names
    ``<T>/p/java``, ``<T>/p`` a link to ``<T>/s/bin``; the moment the judgment returns, the link is
    repointed at ``<T>/e/bin`` (what anyone who could change it would do — the judgment's caller
    cannot tell who did). Seen red on ``b5c6aae5``: the capability carried ``<T>/e/bin/java``,
    resolved after the judgment (end to end: that program RAN)."""
    monkeypatch.setattr(mpp_mpxj, "_find_java", _FIND_JAVA)
    judged_java = _a_java(tmp_path / "s" / "bin")
    swapped_in = _a_java(tmp_path / "e" / "bin")
    link = tmp_path / "p"
    link.symlink_to(judged_java.parent)
    monkeypatch.setenv("SF_JAVA", str(link / "java"))
    judge = mpp_mpxj._java_changeable_by_others
    judged: list[str] = []

    def judge_then_repoint(*args: Any) -> Any:
        verdict = judge(*args)
        judged.append(os.path.realpath(args[-1]))
        link.unlink()
        link.symlink_to(swapped_in.parent)
        return verdict

    monkeypatch.setattr(mpp_mpxj, "_java_changeable_by_others", judge_then_repoint)
    cap = mpp_mpxj.probe_mpp_capability()
    assert judged == [os.path.realpath(judged_java)]
    assert cap.available and cap.java == judged[0]
    argv = mpp_mpxj._build_command(cap, Path("in.mpp"), Path("out.xml"), Path("work"))
    assert argv[0] == judged[0]


@posix_only
@pytest.mark.parametrize(
    ("mode", "available"),
    [(0o777, False), (0o755, True), (0o1777, True)],
    ids=["world-writable", "the operator's own", "sticky"],
)
def test_a_java_reached_through_a_link_in_another_users_folder_is_still_refused(
    mode: int,
    available: bool,
    checkout_converter: Path,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """C6, kept for the Java beside D9: ``SF_JAVA`` names ``<T>/srv/l/java``, ``l`` a link kept in
    ``<T>/srv`` to the operator's own folder. What runs is the real path, judged (D9) — but whoever
    can write ``<T>/srv`` chooses which program that real path IS, so every link met on the way is
    judged too, its folder with every folder above it, as for the converter. (LODESTAR's bridge
    judges the real path alone; here the product refuses more, never less.) The twins: the
    operator's own folder, or a sticky one holding the operator's link. Green on ``b5c6aae5``;
    seen red with the links on the way to the Java left out of the judgment."""
    monkeypatch.setattr(mpp_mpxj, "_find_java", _FIND_JAVA)
    safe = _a_java(tmp_path / "safe")
    srv = tmp_path / "srv"
    srv.mkdir()
    (srv / "l").symlink_to(safe.parent)
    srv.chmod(mode)
    monkeypatch.setenv("SF_JAVA", str(srv / "l" / "java"))
    cap = mpp_mpxj.probe_mpp_capability()
    assert cap.available is available
    if available:
        assert cap.java == os.path.realpath(safe)
    else:
        assert f"{srv} (" in cap.reason and "can be changed by another user" in cap.reason


@pytest.mark.skipif(os.name != "posix", reason="Windows cannot remove a working folder in use")
@pytest.mark.parametrize("pin", ["SF_MPXJ_HOME", "SF_JAVA"])
def test_a_relative_pin_whose_working_folder_is_gone_is_refused_by_name(
    pin: str, checkout_converter: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A relative pin is read against the working folder, and that folder can be gone (deleted
    under the running tool): reading the pin as written then fails in ``os.getcwd()``. That
    ``FileNotFoundError`` escaped the probe, ``parse_mpp`` and the upload route — the importer's
    contract is ``ImporterError`` for every failure, and the row the operator reads said only
    "[Errno 2] No such file or directory", no path, no reason (measured on the one-path fix, R10).
    Refused by name: the pin as written, and why. Seen red on the one-path fix
    (``FileNotFoundError``, both pins); on ``b5c6aae5`` ``SF_MPXJ_HOME`` was refused as "not
    found" and ``SF_JAVA`` was passed over for ``JAVA_HOME``'s Java (D3)."""
    monkeypatch.setattr(mpp_mpxj, "_find_java", _FIND_JAVA)
    written = "conv" if pin == "SF_MPXJ_HOME" else "bin/java"
    monkeypatch.setenv(pin, written)
    plan = tmp_path / "plan.mpp"
    plan.write_bytes(b"\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1")
    gone = tmp_path / "gone"
    gone.mkdir()
    monkeypatch.chdir(gone)
    gone.rmdir()
    cap = mpp_mpxj.probe_mpp_capability()
    with pytest.raises(ImporterError) as parsed:
        parse_mpp(plan)
    with pytest.raises(ImporterError) as uploaded:
        _parse_upload("plan.mpp", plan.read_bytes())
    monkeypatch.chdir(tmp_path)
    subject = "MPXJ runner" if pin == "SF_MPXJ_HOME" else "the Java runtime"
    assert not cap.available and cap.java is None
    assert cap.reason.startswith(f"{subject} at {written} is not used: ")
    assert "working folder" in cap.reason and pin in cap.reason
    assert str(parsed.value) == str(uploaded.value) == cap.reason


# --- 2f. the Java's installation, judged — what the JVM loads beside the program ----------------
#
# The judgment of the Java covered the PROGRAM and the folders above it; the launcher loads its own
# library from its folder and from ``lib`` beside it, and the VM, its natives, its class image and
# its configuration come from there too (measured on this host's JDK 21, a copy of it laid out as a
# runner's: ``lib`` world-writable, the program judged safe, available; ``LD_DEBUG`` read the
# launcher's ``libjli.so`` and the VM's ``libjvm.so`` out of that ``lib``). The same in LODESTAR's
# bridge (it judges the real path alone, G16).


def _a_jdk(home: Path, *, marker: str = "jvm.cfg") -> Path:
    """A stand-in Java 9+ installation (the probe judges it, never runs it): ``bin/java``; in
    ``lib`` the launcher's library, the ``marker`` the launcher reads to choose the VM, the VM and
    the class image; ``conf`` — folders 0755, files 0644, the program 0755."""
    java = _a_java(home / "bin")
    for name, data in (
        (f"lib/{marker}", b"-server KNOWN\n"),
        ("lib/libjli.so", b"\x7fELF"),
        ("lib/server/libjvm.so", b"\x7fELF"),
        ("lib/modules", b"JIMAGE"),
        ("conf/security/java.security", b"security.provider.1=SUN\n"),
    ):
        (home / name).parent.mkdir(parents=True, exist_ok=True)
        (home / name).write_bytes(data)
    _tidy(home)
    home.chmod(0o755)
    java.chmod(0o755)
    return java


@posix_only
@pytest.mark.parametrize(
    ("place", "mode"),
    [
        (("lib",), 0o777),
        (("lib", "libjli.so"), 0o666),
        (("lib", "server"), 0o777),
        (("lib", "server", "libjvm.so"), 0o666),
        (("lib", "modules"), 0o666),
        (("conf", "security", "java.security"), 0o666),
        (("bin",), 0o1777),
    ],
    ids=[
        "the folder beside it",
        "the launcher's library",
        "the VM's folder",
        "the VM",
        "the class image",
        "the configuration",
        "its own folder, sticky",
    ],
)
def test_every_place_the_java_loads_code_or_configuration_from_is_judged(
    place: tuple[str, ...],
    mode: int,
    checkout_converter: Path,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """SEC-F1/R11: whoever can change what the JVM loads runs their code with the schedule in
    hand, so the Java's installation is judged as the converter is. The loader looks for the
    launcher's library in the program's OWN folder first, then in ``lib`` beside it (``RPATH
    $ORIGIN:$ORIGIN/../lib``; a ``libjli.so`` ADDED to ``bin`` was the one loaded — so a sticky
    bit there protects nothing); the VM, its class image and ``conf`` come from ``lib`` and
    ``conf`` (a PKCS#11 provider named in ``conf/security/java.security`` made the REAL converter
    load a library of its choosing). The twin: the same installation, the operator's alone. Seen
    red on the one-path fix and on ``b5c6aae5`` (available in all seven: only the program and the
    folders above it were judged)."""
    monkeypatch.setattr(mpp_mpxj, "_find_java", _FIND_JAVA)
    home = tmp_path / "jdk"
    java = _a_jdk(home)
    monkeypatch.setenv("SF_JAVA", str(java))
    assert mpp_mpxj.probe_mpp_capability().available  # the twin
    loose = home.joinpath(*place)
    loose.chmod(mode)
    cap = mpp_mpxj.probe_mpp_capability()
    assert not cap.available and cap.java is None
    assert cap.reason.startswith(f"the Java runtime at {java} is not used: {loose} (")
    assert "can be changed by another user" in cap.reason


@posix_only
def test_debians_marker_makes_an_installation_too(
    checkout_converter: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Debian's launcher reads ``lib/jvm.cfg-default`` when ``lib/jvm.cfg`` is missing (measured:
    a JDK 21 copy without ``jvm.cfg`` started, ``strace`` showing ``jvm.cfg-default`` read), so
    either marker makes ``lib`` an installation's, walked whole. Seen red with only ``jvm.cfg``
    recognised (available: the VM writable by anyone, never judged)."""
    monkeypatch.setattr(mpp_mpxj, "_find_java", _FIND_JAVA)
    home = tmp_path / "jdk"
    java = _a_jdk(home, marker="jvm.cfg-default")
    monkeypatch.setenv("SF_JAVA", str(java))
    assert mpp_mpxj.probe_mpp_capability().available  # the twin
    loose = home / "lib" / "server" / "libjvm.so"
    loose.chmod(0o666)
    cap = mpp_mpxj.probe_mpp_capability()
    assert not cap.available and f"{loose} (" in cap.reason


@posix_only
@pytest.mark.parametrize(
    ("mode", "available"),
    [(0o755, True), (0o1777, False)],
    ids=["no one else can make it", "anyone may make it"],
)
def test_a_link_to_nothing_in_the_installation_is_judged_where_it_would_be_made(
    mode: int,
    available: bool,
    checkout_converter: Path,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """A stock Debian/Ubuntu JDK ships links to nothing in ``lib`` (``libatk-wrapper.so`` to an
    optional package's library, ``src.zip`` to the sources — measured on this host's JDK 21):
    judged strictly, every such JDK would be refused. A link to nothing is judged where its target
    would be MADE — the deepest folder on the way that exists, which another user must not be able
    to add to (a sticky bit does not stop an addition), and every folder above it. Seen red: [anyone
    may make it] on the one-path fix and ``b5c6aae5`` (available: nothing in ``lib`` was judged);
    [no one else can make it] with a link to nothing judged strictly (refused, the missing target
    named)."""
    monkeypatch.setattr(mpp_mpxj, "_find_java", _FIND_JAVA)
    home = tmp_path / "jdk"
    java = _a_jdk(home)
    drop = tmp_path / "drop"
    drop.mkdir()
    drop.chmod(mode)
    (home / "lib" / "libatk-wrapper.so").symlink_to(drop / "jni" / "libatk-wrapper.so")
    monkeypatch.setenv("SF_JAVA", str(java))
    cap = mpp_mpxj.probe_mpp_capability()
    assert cap.available is available
    if not available:
        assert f"{drop} (" in cap.reason and "can be changed by another user" in cap.reason


@posix_only
def test_the_home_the_vm_takes_from_its_own_library_is_judged_too(
    checkout_converter: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The VM takes its home (``java.home``) from the REAL path of its own library, and reads its
    configuration and its class image there (measured: with ``lib/server`` a link into another
    JDK, the JVM read THAT JDK's ``java.security``). So the home of every VM library under ``lib``
    is judged beside the launcher's. Seen red on the one-path fix and ``b5c6aae5`` (available)."""
    monkeypatch.setattr(mpp_mpxj, "_find_java", _FIND_JAVA)
    home = tmp_path / "jdk"
    java = _a_jdk(home)
    other = tmp_path / "other"
    _a_jdk(other)
    shutil.rmtree(home / "lib" / "server")
    (home / "lib" / "server").symlink_to(other / "lib" / "server")
    monkeypatch.setenv("SF_JAVA", str(java))
    assert mpp_mpxj.probe_mpp_capability().available  # the twin
    loose = other / "conf" / "security" / "java.security"
    loose.chmod(0o666)
    cap = mpp_mpxj.probe_mpp_capability()
    assert not cap.available and f"{loose} (" in cap.reason


@posix_only
@pytest.mark.parametrize(
    "case", ["the lib beside it, writable", "no lib, and anyone may make one", "a file in that lib"]
)
def test_outside_a_java_installation_its_folder_and_the_lib_beside_it_are_judged(
    case: str, checkout_converter: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A program in no Java 9+ installation — macOS's ``/usr/bin/java`` is a stub that hands over
    to a JDK it picks (ADR-0550's open item) — has no marker in the ``lib`` beside it. The loader
    still searches the program's folder and that ``lib``, so both are judged (``lib`` where it
    would be made, when there is none); everything IN that ``lib`` is not (on macOS that is
    ``/usr/lib``) — the third case pins that bound, a stated limit. Seen red on the one-path fix
    and ``b5c6aae5`` (the first two available), and the third with every ``lib`` walked whole."""
    monkeypatch.setattr(mpp_mpxj, "_find_java", _FIND_JAVA)
    prefix = tmp_path / "usr"
    java = _a_java(prefix / "bin")
    prefix.chmod(0o755)
    if case == "the lib beside it, writable":
        loose = prefix / "lib"
        loose.mkdir(mode=0o755)
        loose.chmod(0o777)
    elif case == "no lib, and anyone may make one":
        loose = prefix
        loose.chmod(0o1777)
    else:
        (prefix / "lib").mkdir(mode=0o755)
        (prefix / "lib" / "libsomething.dylib").write_bytes(b"\xcf\xfa\xed\xfe")
        (prefix / "lib" / "libsomething.dylib").chmod(0o666)
    monkeypatch.setenv("SF_JAVA", str(java))
    cap = mpp_mpxj.probe_mpp_capability()
    if case == "a file in that lib":
        assert cap.available and cap.java == os.path.realpath(java)
    else:
        assert not cap.available and f"{loose} (" in cap.reason


@posix_only
def test_a_folder_of_the_installation_that_cannot_be_listed_vouches_for_nothing(
    checkout_converter: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """What is in a folder of the Java's installation that cannot be listed cannot be vouched for:
    refused, naming the folder and saying why — the converter's rule. Seen red on the one-path fix
    and ``b5c6aae5`` (available: the folder was never listed)."""
    monkeypatch.setattr(mpp_mpxj, "_find_java", _FIND_JAVA)
    home = tmp_path / "jdk"
    java = _a_jdk(home)
    hidden = (home / "lib" / "server").resolve()
    listdir = os.listdir

    def refusing(path: Any = ".") -> list[str]:
        if Path(path) == hidden:
            raise PermissionError(errno.EACCES, "Permission denied", str(path))
        return listdir(path)

    monkeypatch.setenv("SF_JAVA", str(java))
    monkeypatch.setattr(mpp_mpxj.os, "listdir", refusing)
    cap = mpp_mpxj.probe_mpp_capability()
    assert not cap.available and cap.java is None
    assert cap.reason.startswith(f"the Java runtime at {java} is not used: {hidden} cannot be read")
    assert "can be changed by another user" not in cap.reason


# --- 3 + 4. the JVM: where it writes, what it says --------------------------------------------

#: A fake JVM that does what the vendored MPXJ was MEASURED doing (strace, ADR-0550): it copies its
#: input to ``<java.io.tmpdir>/mpxj<digits>.dat`` and keeps the copy when it refuses the file.
#: Without a ``-Djava.io.tmpdir`` it uses FAKE_JVM_DEFAULT_TMP — the system temp folder's stand-in.
_FAKE_JVM = r"""
import json, os, sys, time
args = sys.argv[1:]
mode = os.environ.get("FAKE_JVM_MODE", "ok")
flag = [a.split("=", 1)[1] for a in args if a.startswith("-Djava.io.tmpdir=")]
tmpdir = flag[-1] if flag else os.environ["FAKE_JVM_DEFAULT_TMP"]
with open(os.environ["FAKE_JVM_RECORD"], "a", encoding="utf-8") as record:
    record.write(json.dumps({"argv": args, "cwd": os.getcwd(), "tmpdir": tmpdir}) + "\n")
MSPDI = (b'<Project xmlns="http://schemas.microsoft.com/project">'
         b"<StartDate>2025-01-06T08:00:00</StartDate>"
         b"<Tasks><Task><UID>1</UID><Name>Solo</Name></Task></Tasks></Project>")
def copy_input(path):
    with open(path, "rb") as src, open(os.path.join(tmpdir, "mpxj4242.dat"), "wb") as dat:
        dat.write(src.read())
if args[-1] == "--server":
    out = sys.stdout.buffer
    if mode == "dead":
        sys.exit(1)
    if mode == "noise":
        out.write(b"log4j: caf\x81\xff noise a library printed\n"); out.flush()
    out.write(b"@@SF@@ READY\n"); out.flush()
    for line in sys.stdin.buffer:
        line = line.decode("utf-8").rstrip("\n")
        if line == "__QUIT__":
            break
        source, target = line.split("\t")
        copy_input(source)
        if mode == "refuse":
            out.write(b"@@SF@@ ERR MPXJ could not recognize the file\n"); out.flush()
            continue
        os.remove(os.path.join(tmpdir, "mpxj4242.dat"))
        with open(target, "wb") as fh:
            fh.write(MSPDI)
        out.write(b"@@SF@@ OK\n"); out.flush()
    sys.exit(0)
source, target = args[-2], args[-1]
if mode == "undecodable":
    sys.stderr.buffer.write(b"Exception in thread main: caf\x81\xff\n"); sys.exit(2)
copy_input(source)
if mode == "sleep":
    time.sleep(60)  # killed here: after the copy, as MPXJ was when the time limit struck
if mode == "refuse":
    sys.stderr.buffer.write(b"MPXJ could not recognize the file\n"); sys.exit(2)
os.remove(os.path.join(tmpdir, "mpxj4242.dat"))
with open(target, "wb") as fh:
    fh.write(MSPDI)
"""


class FakeJvm:
    """Installs the fake JVM as ``java`` and reports what each run of it saw."""

    def __init__(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        self.default_tmp = tmp_path / "system-temp"  # where the JVM writes when not told
        self.default_tmp.mkdir()
        self.python_temp = tmp_path / "python-temp"  # where Python's own temp dirs go
        self.python_temp.mkdir()
        self.record = tmp_path / "runs.jsonl"
        java = tmp_path / "jdk" / "bin" / "java"
        java.parent.mkdir(parents=True)
        java.write_text(f"#!{sys.executable}\n{_FAKE_JVM}", encoding="utf-8")
        java.chmod(0o755)
        monkeypatch.setenv("SF_JAVA", str(java))
        monkeypatch.setenv("FAKE_JVM_DEFAULT_TMP", str(self.default_tmp))
        monkeypatch.setenv("FAKE_JVM_RECORD", str(self.record))
        monkeypatch.delenv("SF_MPXJ_HOME", raising=False)  # the checkout's own converter
        monkeypatch.delenv("_JAVA_OPTIONS", raising=False)
        monkeypatch.setattr(tempfile, "tempdir", str(self.python_temp))
        # Every TemporaryDirectory the product makes is KEPT ALIVE here, so its finalizer cannot
        # run when the product drops it: a directory removed only because CPython's refcounting
        # freed the object would otherwise pass for one the product removed (measured: two
        # mutants that took the removal out survived until this was added).
        self.kept: list[Any] = []
        made = tempfile.TemporaryDirectory

        def keeping(*args: Any, **kwargs: Any) -> Any:
            directory = made(*args, **kwargs)
            self.kept.append(directory)
            return directory

        monkeypatch.setattr(tempfile, "TemporaryDirectory", keeping)
        self.sample = tmp_path / "operator's schedule.mpp"
        self.sample.write_bytes(b"\xd0\xcf\x11\xe0 a schedule's bytes")

    def runs(self) -> list[dict[str, Any]]:
        lines = self.record.read_text(encoding="utf-8").splitlines()
        return [json.loads(line) for line in lines]

    def leftovers(self) -> list[str]:
        """Everything left in the system temp's stand-in AND under Python's temp root."""
        return sorted(
            str(p.relative_to(p.parents[1]))
            for root in (self.default_tmp, self.python_temp)
            for p in root.rglob("*")
        )


@pytest.fixture
def fake_jvm(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> FakeJvm:
    return FakeJvm(tmp_path, monkeypatch)


@posix_only
@pytest.mark.parametrize("batch", [False, True], ids=["one-shot", "batch"])
def test_a_refused_file_leaves_no_copy_of_the_schedule(
    batch: bool, fake_jvm: FakeJvm, monkeypatch: pytest.MonkeyPatch
) -> None:
    """MPXJ keeps its working copy when it refuses a file (measured). Now the copy is made in the
    JVM's private directory, which is removed: nothing is left anywhere. Seen red on ``main``:
    the copy stayed in the system temp folder, on both paths."""
    monkeypatch.setenv("FAKE_JVM_MODE", "refuse")
    monkeypatch.setenv("SF_MPXJ_NO_SERVER", "" if batch else "1")
    with pytest.raises(ImporterError, match="could not"):
        if batch:
            with mpp_mpxj.mpxj_batch_session():
                parse_mpp(fake_jvm.sample)
        else:
            parse_mpp(fake_jvm.sample)
    assert fake_jvm.leftovers() == []
    (run,) = fake_jvm.runs()
    same = os.path.realpath(run["tmpdir"]) == os.path.realpath(run["cwd"])
    assert same, "the JVM's temp and working directories are one"
    assert Path(run["tmpdir"]).parent == fake_jvm.python_temp  # a fresh private directory
    assert Path(run["tmpdir"]).name.startswith("sf-mpxj-jvm-" if batch else "sf-mpxj-")


@posix_only
@pytest.mark.parametrize("batch", [False, True], ids=["one-shot", "batch"])
def test_every_path_the_jvm_is_given_is_absolute(
    batch: bool, fake_jvm: FakeJvm, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The JVM runs in its private directory, so a relative input path, ``SF_JAVA`` or
    ``SF_MPXJ_HOME`` would resolve THERE. All three are given relative here, and the file must
    convert through the path under test (a batch whose request failed would fall back to a
    one-shot JVM silently — so exactly one JVM may run). Seen red on ``main`` (the input path
    passed as given) and with any one of the four ``abspath`` calls removed."""
    monkeypatch.setenv("SF_MPXJ_NO_SERVER", "" if batch else "1")
    here = fake_jvm.sample.parent
    monkeypatch.chdir(here)
    monkeypatch.setenv("SF_JAVA", os.path.relpath(os.environ["SF_JAVA"], here))
    monkeypatch.setenv("SF_MPXJ_HOME", os.path.relpath(REPO / "tools" / "mpxj", here))
    if batch:
        with mpp_mpxj.mpxj_batch_session():
            assert parse_mpp(fake_jvm.sample.name).task_by_id(1).name == "Solo"
    else:
        assert parse_mpp(fake_jvm.sample.name).task_by_id(1).name == "Solo"
    (run,) = fake_jvm.runs()
    argv = run["argv"]
    assert (argv[-1] == "--server") is batch
    assert os.path.isabs(argv[argv.index("-cp") + 1].split(os.pathsep)[0])
    if not batch:
        assert all(os.path.isabs(a) for a in argv[-2:])


@posix_only
def test_the_batch_jvms_directory_goes_with_the_session(
    fake_jvm: FakeJvm, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The persistent JVM's private directory lives exactly as long as the ingest: present while
    it converts, removed when the session closes. Seen red on ``main`` (no such directory; the
    JVM wrote to the system temp folder)."""
    monkeypatch.delenv("SF_MPXJ_NO_SERVER", raising=False)
    with mpp_mpxj.mpxj_batch_session():
        assert parse_mpp(fake_jvm.sample).task_by_id(1).name == "Solo"
        (run,) = fake_jvm.runs()
        assert Path(run["tmpdir"]).is_dir()
    assert not Path(run["tmpdir"]).exists()
    assert fake_jvm.leftovers() == []


def test_java_options_that_move_the_tmpdir_turn_mpp_off(
    monkeypatch: pytest.MonkeyPatch, java_found: None
) -> None:
    """``_JAVA_OPTIONS`` outranks the command line (measured, and pinned by the next test), so a
    ``java.io.tmpdir`` there would defeat the private directory — refused, by name, before any
    temp byte is written. ``JAVA_TOOL_OPTIONS`` does not outrank it and changes nothing. Seen red
    on ``main`` (available) and with the check removed."""
    monkeypatch.setenv("JAVA_TOOL_OPTIONS", "-Djava.io.tmpdir=/elsewhere")
    assert mpp_mpxj.probe_mpp_capability().available
    monkeypatch.setenv("_JAVA_OPTIONS", "-Xmx2g -Djava.io.tmpdir=/elsewhere")
    cap = mpp_mpxj.probe_mpp_capability()
    assert not cap.available and cap.reason == mpp_mpxj._JAVA_OPTIONS_TMPDIR_REASON
    assert "_JAVA_OPTIONS" in cap.reason


@needs_java
@pytest.mark.parametrize(
    ("variable", "wins"),
    [("_JAVA_OPTIONS", "/FROM_ENV"), ("JAVA_TOOL_OPTIONS", "/CMD"), ("JDK_JAVA_OPTIONS", "/CMD")],
)
def test_which_option_source_outranks_the_command_line(
    variable: str, wins: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The premise of the two refusals above, measured on the real JVM: only ``_JAVA_OPTIONS``
    beats ``-Djava.io.tmpdir`` on the command line. If a JVM ever changes this, this test — not
    the refusal — is what goes red."""
    import subprocess

    for name in ("_JAVA_OPTIONS", "JAVA_TOOL_OPTIONS", "JDK_JAVA_OPTIONS"):
        monkeypatch.delenv(name, raising=False)
    monkeypatch.setenv(variable, "-Djava.io.tmpdir=/FROM_ENV")
    shown = subprocess.run(  # nosec B603 B607  # a fixed argv against the test host's own java
        ["java", "-Djava.io.tmpdir=/CMD", "-XshowSettings:properties", "-version"],
        stdin=subprocess.DEVNULL,
        capture_output=True,
        text=True,
        errors="replace",
        timeout=60,
        check=False,
        creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
    ).stderr
    (line,) = [x for x in shown.splitlines() if "java.io.tmpdir =" in x]
    assert line.split("=", 1)[1].strip() == wins


@needs_java
@needs_hard_file
@pytest.mark.parametrize("batch", [False, True], ids=["one-shot", "batch"])
def test_the_real_converter_leaves_no_copy_of_a_refused_schedule(
    batch: bool, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The fake above is a model; this is the real thing. A truncated reference ``.mpp`` makes the
    vendored MPXJ refuse the file after copying it; ``JAVA_TOOL_OPTIONS`` points the JVM's DEFAULT
    temp folder at a watched folder (the command line outranks it). Seen red on ``main``: a
    byte-for-byte copy of the refused file stayed in the watched folder, one-shot and batch."""
    watched, python_temp = tmp_path / "jvm-default-temp", tmp_path / "python-temp"
    watched.mkdir()
    python_temp.mkdir()
    refused = tmp_path / "truncated.mpp"
    refused.write_bytes(HARD_FILE.read_bytes()[: HARD_FILE.stat().st_size // 3])
    options = os.environ.get("JAVA_TOOL_OPTIONS", "")
    monkeypatch.setenv("JAVA_TOOL_OPTIONS", f"{options} -Djava.io.tmpdir={watched}".strip())
    if "java.io.tmpdir" in os.environ.get("_JAVA_OPTIONS", ""):
        pytest.skip("this host's _JAVA_OPTIONS moves java.io.tmpdir itself (.mpp is off here)")
    monkeypatch.delenv("SF_MPXJ_HOME", raising=False)
    monkeypatch.setenv("SF_MPXJ_NO_SERVER", "" if batch else "1")
    monkeypatch.setattr(tempfile, "tempdir", str(python_temp))
    with pytest.raises(ImporterError, match="could not"):
        if batch:
            with mpp_mpxj.mpxj_batch_session():
                parse_mpp(refused)
        else:
            parse_mpp(refused)
    assert sorted(watched.iterdir()) == [] and sorted(python_temp.iterdir()) == []


@posix_only
def test_undecodable_converter_output_is_an_importer_error(
    fake_jvm: FakeJvm, monkeypatch: pytest.MonkeyPatch
) -> None:
    """``parse_mpp`` promises :class:`ImporterError`. Seen red on ``main``: a byte the locale's
    codec rejects in the JVM's stderr escaped as ``UnicodeDecodeError``."""
    monkeypatch.setenv("FAKE_JVM_MODE", "undecodable")
    monkeypatch.setenv("SF_MPXJ_NO_SERVER", "1")
    with pytest.raises(ImporterError, match=r"exit 2\): Exception in thread main: caf"):
        parse_mpp(fake_jvm.sample)


@posix_only
def test_undecodable_noise_does_not_stop_the_batch_jvm(
    fake_jvm: FakeJvm, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A library's stray stdout in another encoding is skipped like any untagged line. Seen red
    on ``main``: the reader thread died on it, READY was never seen, and every file of the ingest
    paid for a JVM of its own."""
    monkeypatch.setenv("FAKE_JVM_MODE", "noise")
    monkeypatch.delenv("SF_MPXJ_NO_SERVER", raising=False)
    server = mpp_mpxj._try_start_server(mpp_mpxj.probe_mpp_capability())
    assert server is not None
    server.close()


@posix_only
def test_a_batch_jvm_that_cannot_be_spawned_leaves_no_directory(
    fake_jvm: FakeJvm, monkeypatch: pytest.MonkeyPatch
) -> None:
    """``java`` that is not executable: the spawn itself fails, the session falls back, and the
    private directory made for the JVM is removed on that path too. Seen red with the removal
    taken out of the spawn's failure path."""
    os.chmod(os.environ["SF_JAVA"], 0o644)
    monkeypatch.delenv("SF_MPXJ_NO_SERVER", raising=False)
    assert mpp_mpxj._try_start_server(mpp_mpxj.probe_mpp_capability()) is None
    assert fake_jvm.leftovers() == []


@posix_only
def test_a_batch_jvm_that_never_starts_leaves_no_directory(
    fake_jvm: FakeJvm, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A JVM that dies before READY falls back to one JVM per file, and the private directory
    made for it goes too. Green on ``main`` (it made none); seen red with the directory's removal
    taken out of ``close``."""
    monkeypatch.setenv("FAKE_JVM_MODE", "dead")
    monkeypatch.delenv("SF_MPXJ_NO_SERVER", raising=False)
    assert mpp_mpxj._try_start_server(mpp_mpxj.probe_mpp_capability()) is None
    assert fake_jvm.leftovers() == []


@posix_only
def test_a_converter_that_overruns_is_said_to_have_overrun(
    fake_jvm: FakeJvm, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Stopped at the time limit, the converter is said to have overrun — it started — and the
    copy it had made by then goes with its private directory (measured on the real JVM: a timeout
    kill after the copy left it in the system temp folder). Seen red on ``main``: 'MPXJ runner
    failed to start: Command [...] timed out', the whole argv quoted, and the copy left behind."""
    monkeypatch.setenv("FAKE_JVM_MODE", "sleep")
    monkeypatch.setenv("SF_MPXJ_NO_SERVER", "1")
    monkeypatch.setattr(mpp_mpxj, "_CONVERT_TIMEOUT_S", 0.5)
    with pytest.raises(ImporterError) as caught:
        parse_mpp(fake_jvm.sample)
    assert str(caught.value) == (
        f"MPXJ did not finish converting {fake_jvm.sample.name} within 0.5 seconds and was stopped"
    )
    assert fake_jvm.leftovers() == []
