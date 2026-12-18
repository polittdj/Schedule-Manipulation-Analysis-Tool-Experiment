"""LODESTAR 2.5's intake: what a file dropped on a list slot IS, told by its bytes (G31, G46).

Every kind is sniffed under a WRONG file name — the name decides nothing. The OLE2 kinds are
judged on hand-built compound files (a small writer below, independent of the reader under test)
and on every tracked ``.mpp``: the ProgID is read through the mini-stream, where a raw byte search
misses it in four of them. No test here starts a Java: the converter is replaced wherever a
``.mpp`` would reach it, and a file that must NOT reach it is checked by the replacement being
never called and nothing written to the temporary folder.
"""

from __future__ import annotations

import builtins
import codecs
import io
import os
import struct
import tempfile
from collections.abc import Callable
from pathlib import Path
from typing import Any

import pytest

from schedule_forensics.lodestar import intake, mpp_bridge
from schedule_forensics.reports.schedule_read import ScheduleError, read_mspdi
from schedule_forensics.reports.tableset import Table, TableSet
from schedule_forensics.reports.xlsx import render_xlsx
from schedule_forensics.web import onepager_actions as actions

ROOT = Path(__file__).resolve().parents[2]
MSPDI = ROOT / "tests" / "fixtures" / "test_projects" / "TP1_Library_Progressed.xml"
SMALL_MPP = ROOT / "00_REFERENCE_INTAKE" / "mpp" / "Jacked Up Schedule 1.mpp"
#: The tracked native schedules (the reviser's census, 2026-12-04: 29, every one MPP14).
TRACKED_MPP = sorted(p for p in (ROOT / "00_REFERENCE_INTAKE").rglob("*") if p.suffix == ".mpp")
NO_ENTRY, END, FREE, FAT_MARK = 0xFFFFFFFF, 0xFFFFFFFE, 0xFFFFFFFF, 0xFFFFFFFD
#: The file formats MPXJ 16.2.0's ``MPPReader`` maps to a reader, TYPED here: read with
#: ``javap -c -p -constants`` from the vendored ``tools/mpxj/lib/mpxj-16.2.0.jar``
#: (``org/mpxj/mpp/MPPReader.class``: the eleven ``FILE_CLASS_MAP.put`` calls of its static
#: initializer; its one read is an EXACT ``Map.get`` of ``CompObj.getFileFormat()``, a miss
#: being MPXJException "Invalid file format"), by B8-verify and again by B8fix, 2026-12-04 —
#: an oracle independent of ``intake.READABLE_PROGIDS``, never derived from it.
MPXJ_FORMATS: tuple[bytes, ...] = (
    b"MSProject.MPP8",
    b"MSProject.MPT8",
    b"MSProject.MPP9",
    b"MSProject.MPT9",
    b"MSProject.GLOBAL9",
    b"MSProject.MPP12",
    b"MSProject.MPT12",
    b"MSProject.GLOBAL12",
    b"MSProject.MPP14",
    b"MSProject.MPT14",
    b"MSProject.GLOBAL14",
)
#: The reader's own refusal of a byte-order mark (``schedule_read.read_mspdi``), TYPED.
READER_MARK = (
    "The file begins with a UTF-16 or UTF-32 byte-order mark; an MS Project XML file is read as "
    "UTF-8, so save it as UTF-8."
)


# ── a minimal compound-file (MS-CFB v3) writer: the oracle's own, never the reader's ──────────


def compobj(fmt: bytes, app: bytes = b"Microsoft.Project 16.0", prog: bytes = b"X.Y") -> bytes:
    """A CompObj stream as Office writes one: a 28-byte header, then three length-prefixed
    strings, each ending in NUL — the user type, the file format, the program id."""
    out = bytearray(b"\x01\x00\xfe\xff\x03\x0a\x00\x00" + b"\xff" * 4 + b"\x00" * 16)
    for text in (app, fmt, prog):
        out += struct.pack("<i", len(text) + 1) + text + b"\x00"
    return bytes(out + b"\x00" * 12)


def cfb(streams: dict[str, bytes], *, loop: bool = False) -> bytes:
    """A compound file whose ROOT holds ``streams`` (names in order): a stream under 4,096 bytes
    in the mini-stream (64-byte sectors, chained through the mini-FAT), any other in 512-byte
    sectors. ``loop``: the last entry's right sibling points back at the first (a crafted tree)."""
    ss, ms = 512, 64
    sectors: list[bytes] = []
    fat: list[int] = []

    def alloc(blob: bytes) -> int:
        count = max(1, -(-len(blob) // ss))
        first = len(sectors)
        for j in range(count):
            sectors.append(blob[j * ss : (j + 1) * ss].ljust(ss, b"\x00"))
            fat.append(first + j + 1 if j < count - 1 else END)
        return first

    # the small streams' 64-byte sectors are dealt out in turn, one each round, so a stream of
    # more than one sector is NOT consecutive in the mini-stream: only its mini-FAT chain finds it
    small = {n: d for n, d in streams.items() if len(d) < 4096}
    chunks = {
        n: [d[j : j + ms].ljust(ms, b"\x00") for j in range(0, len(d), ms)]
        for n, d in small.items()
    }
    order: list[tuple[str, int]] = []
    for j in range(max((len(c) for c in chunks.values()), default=0)):
        order += [(n, j) for n, c in chunks.items() if j < len(c)]
    at = {key: i for i, key in enumerate(order)}
    starts: dict[str, int] = {n: at[(n, 0)] if c else END for n, c in chunks.items()}
    minifat = [at.get((n, j + 1), END) for n, j in order]
    mini = bytearray(b"".join(chunks[n][j] for n, j in order))
    for name, data in streams.items():
        if len(data) >= 4096:
            starts[name] = alloc(data)
    mini_start = alloc(bytes(mini)) if mini else END
    minifat_start = alloc(struct.pack(f"<{len(minifat)}I", *minifat)) if minifat else END

    def entry(name: str, kind: int, child: int, right: int, start: int, size: int) -> bytes:
        raw = name.encode("utf-16-le") + b"\x00\x00"
        head = raw.ljust(64, b"\x00") + struct.pack("<HBB", len(raw), kind, 1)
        links = struct.pack("<III", NO_ENTRY, right, child)
        return head + links + b"\x00" * 36 + struct.pack("<IQ", start, size)

    names = list(streams)
    rows = [entry("Root Entry", 5, 1 if names else NO_ENTRY, NO_ENTRY, mini_start, len(mini))]
    for i, name in enumerate(names, start=1):
        right = i + 1 if i < len(names) else (1 if loop else NO_ENTRY)
        rows.append(entry(name, 2, NO_ENTRY, right, starts[name], len(streams[name])))
    while len(rows) % 4:
        rows.append(b"\x00" * 64 + struct.pack("<HBB", 0, 0, 0) + b"\xff" * 12 + b"\x00" * 48)
    dir_start = alloc(b"".join(rows))
    n_fat = 1
    while (len(sectors) + n_fat) > n_fat * (ss // 4):
        n_fat += 1
    fat_at = list(range(len(sectors), len(sectors) + n_fat))
    fat += [FAT_MARK] * n_fat
    fat += [FREE] * (n_fat * (ss // 4) - len(fat))
    for k in range(n_fat):
        sectors.append(struct.pack(f"<{ss // 4}I", *fat[k * (ss // 4) : (k + 1) * (ss // 4)]))
    head = bytes.fromhex("d0cf11e0a1b11ae1") + b"\x00" * 16
    head += struct.pack("<HHHHH", 0x3E, 3, 0xFFFE, 9, 6) + b"\x00" * 6
    fields = (0, n_fat, dir_start, 0, 4096, minifat_start, 1 if minifat else 0, END, 0)
    head += struct.pack("<9I", *fields)
    head += struct.pack("<109I", *(fat_at + [FREE] * (109 - n_fat)))
    return head + b"".join(sectors)


def workbook() -> bytes:
    head = ("Swimlane Name", "Unique ID", "Task", "Start", "Finish", "Complete")
    rows = (("Lane", 1, "Task", "6/1/2027", "6/2/2027", ""),)
    return render_xlsx(TableSet("One-Pager list", (Table("One-Pager list", head, rows),)))


def wide(text: str, order: str) -> bytes:
    """``text`` as UTF-16 in ``order`` with NO byte-order mark."""
    return text.encode("utf-16-le" if order == "le" else "utf-16-be")


def accented_mspdi() -> str:
    """The TP1 fixture with ONE task name accented ("… Café"), as text."""
    text = MSPDI.read_text(encoding="utf-8")
    name = "TP1 - Riverside Community Library"
    assert f"<Name>{name}</Name>" in text
    return text.replace(f"<Name>{name}</Name>", f"<Name>{name} Café</Name>", 1)


def sentence(template: str, name: str) -> str:
    return template.format(shown=intake.shown(name))


@pytest.fixture
def no_converter(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> list[str]:
    """The converter replaced by a recorder that fails if called, and the temporary folder
    pointed at an empty one of the test's own — so "never converted, nothing written" is seen."""
    calls: list[str] = []

    def refuse(data: bytes, name: str) -> bytes:
        calls.append(name)
        raise AssertionError("the converter was called")

    monkeypatch.setattr(mpp_bridge, "convert", refuse)
    monkeypatch.setattr(tempfile, "tempdir", str(tmp_path))
    return calls


# ── the kinds ─────────────────────────────────────────────────────────────────────────────────


def word_file() -> bytes:
    """A .doc-shaped compound file: Word's CompObj and its two streams."""
    word = compobj(b"MSWordDoc", b"Microsoft Word 97-2003 Document", b"Word.Document.8")
    return cfb({"\x01CompObj": word, "WordDocument": b"w" * 900, "1Table": b"t" * 300})


def locked_file() -> bytes:
    """A password-protected Office file: an OLE2 holding the encrypted package."""
    return cfb({"EncryptedInfo": b"x" * 80, "EncryptedPackage": b"y" * 200})


def utf8_marked() -> bytes:
    return b"\xef\xbb\xbf\r\n " + MSPDI.read_bytes()


#: id -> (the bytes, a WRONG name, the kind, the refusal's template or None)
KINDS: dict[str, tuple[Callable[[], bytes], str, str, str | None]] = {
    "xlsx": (workbook, "schedule.mpp", intake.WORKBOOK, None),
    "pdf": (lambda: b"%PDF-1.7\n%\xe2\xe3\xcf\xd3\n", "list.xlsx", intake.WORKBOOK, None),
    "mpp": (SMALL_MPP.read_bytes, "list.xlsx", intake.MPP, None),
    "xml": (MSPDI.read_bytes, "list.xlsx", intake.XML, None),
    "xml-utf8-mark": (utf8_marked, "a.mpp", intake.XML, None),
    "xml-utf16-mark": (lambda: b"\xff\xfe" + wide("<Project/>", "le"), "a.xlsx", intake.XML, None),
    # the big-endian mark too (B8fix: with it dropped from the sniff, every test still passed)
    "xml-utf16-be-mark": (
        lambda: b"\xfe\xff" + wide("<Project/>", "be"),
        "a.xlsx",
        intake.XML,
        None,
    ),
    "xml-utf32-mark": (lambda: b"\x00\x00\xfe\xff\x00\x00\x00<", "a.xlsx", intake.XML, None),
    "utf16-no-mark": (
        lambda: wide("<Project/>", "le"),
        "a.xml",
        intake.REFUSED,
        intake._WIDE_NO_MARK,
    ),
    "old-excel": (
        lambda: cfb({"Workbook": b"\x09\x08" * 40}),
        "a.mpp",
        intake.REFUSED,
        intake._OLD_EXCEL,
    ),
    "excel-95": (
        lambda: cfb({"Book": b"\x09\x08" * 40}),
        "a.xlsx",
        intake.REFUSED,
        intake._OLD_EXCEL,
    ),
    "password": (locked_file, "a.xlsx", intake.REFUSED, intake._LOCKED),
    "doc": (word_file, "a.mpp", intake.REFUSED, intake._NOT_A_PROJECT),
    "ole2-damaged": (
        lambda: SMALL_MPP.read_bytes()[:1536],
        "a.mpp",
        intake.REFUSED,
        intake._DAMAGED,
    ),
    "text": (lambda: b"this is not a workbook", "a.xml", intake.REFUSED, intake._NONE_OF_THEM),
    "empty": (lambda: b"", "a.xlsx", intake.REFUSED, intake._NONE_OF_THEM),
}


@pytest.mark.parametrize("kind", list(KINDS))
def test_the_kind_is_told_by_the_bytes_never_the_name(kind: str, no_converter: list[str]) -> None:
    make, wrong, expected, template = KINDS[kind]
    got = intake.sniff(make(), f"folder/{wrong}")
    assert got.kind == expected, (kind, got)
    if template is None:
        assert got.refusal == ""
    else:
        assert got.refusal == sentence(template, wrong)
        assert wrong in got.refusal  # by name — the file's name, as the converter cuts it
    assert no_converter == []  # sniffing converts nothing


def test_a_schedule_kind_is_read_whatever_its_name(monkeypatch: pytest.MonkeyPatch) -> None:
    """XML under an .xlsx name is read; a .mpp under an .xml name goes to the converter, and what
    the converter writes is read; the converter's and the reader's refusals pass unchanged."""
    xml = MSPDI.read_bytes()
    got = intake.take(xml, "C:\\lists\\plan.xlsx")
    assert got.kind == intake.XML and got.refusal == ""
    assert got.schedule is not None and len(got.schedule.tasks) == 28
    calls: list[tuple[int, str]] = []

    def convert(data: bytes, name: str) -> bytes:
        calls.append((len(data), name))
        return xml

    monkeypatch.setattr(mpp_bridge, "convert", convert)
    mpp = SMALL_MPP.read_bytes()
    got = intake.take(mpp, "plan.xml")
    assert calls == [(len(mpp), "plan.xml")]
    assert got.kind == intake.MPP and got.schedule is not None and len(got.schedule.tasks) == 28

    def refuses(data: bytes, name: str) -> bytes:
        raise mpp_bridge.BridgeError("The converter's own sentence.")

    monkeypatch.setattr(mpp_bridge, "convert", refuses)
    assert intake.take(mpp, "plan.mpp") == intake.Intake(
        intake.MPP, None, "The converter's own sentence."
    )
    marked = intake.take(b"\xff\xfe" + wide("<Project/>", "le"), "a.xml")
    assert marked.kind == intake.XML and marked.schedule is None
    assert marked.refusal.startswith("The file begins with a UTF-16 or UTF-32 byte-order mark")


def test_an_xml_schedule_is_read_in_memory_and_never_written(
    no_converter: list[str], tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Law 1 (D7): an XML schedule is read from the uploaded bytes in memory — nothing is opened
    for writing (``open``, ``io.open``, ``os.open``), nothing lands in the temporary folder, and
    the converter is never called."""
    writes: list[str] = []
    real_open, real_io_open, real_os_open = builtins.open, io.open, os.open

    def watched(opener: Callable[..., Any]) -> Callable[..., Any]:
        def opening(file: Any, mode: str = "r", *args: Any, **kwargs: Any) -> Any:
            if any(flag in str(mode) for flag in "wax+"):
                writes.append(str(mode))
            return opener(file, mode, *args, **kwargs)

        return opening

    def os_opening(path: Any, flags: int, mode: int = 0o777, *, dir_fd: int | None = None) -> int:
        if flags & (os.O_WRONLY | os.O_RDWR | os.O_CREAT):
            writes.append(f"os.open {flags:#o}")
        return real_os_open(path, flags, mode, dir_fd=dir_fd)

    monkeypatch.setattr(builtins, "open", watched(real_open))
    monkeypatch.setattr(io, "open", watched(real_io_open))
    monkeypatch.setattr(os, "open", os_opening)
    got = intake.take(MSPDI.read_bytes(), "plan.xml")
    assert got.schedule is not None and len(got.schedule.tasks) == 28
    assert writes == [] and list(tmp_path.iterdir()) == [] and no_converter == []


# ── UTF-16 with no mark (G46 a) ───────────────────────────────────────────────────────────────


@pytest.mark.parametrize("order", ["le", "be"])
def test_utf_16_with_no_mark_is_refused_by_name_never_read(
    order: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    data = wide(accented_mspdi(), order)
    # why the sniff must refuse it: the reader alone cannot say what it is. PIN MOVED BY NAME
    # (E-08-F2, lead rulings R-89 / R-177): the reader no longer READS it and garbles the
    # accented name — it refuses the bytes as not UTF-8, which is true but does not name UTF-16;
    # the sniff below still refuses it FIRST, by its own sentence. The old lines, kept:
    #   garbled = read_mspdi(data)
    #   assert len(garbled.tasks) == 28
    #   assert not any(t.name.endswith("Café") for t in garbled.tasks)
    with pytest.raises(ScheduleError) as alone:
        read_mspdi(data)
    assert str(alone.value) == (
        "The file's bytes are not UTF-8 text, so its letters cannot be read as written; an MS "
        "Project XML file is read as UTF-8 only. Save it as XML again from MS Project, which "
        "writes UTF-8."
    )
    read: list[int] = []
    monkeypatch.setattr(intake, "read_mspdi", lambda *a: read.append(1))
    name = "Projets/Café — révisé.xml"
    got = intake.take(data, name)
    assert got == intake.Intake(intake.REFUSED, None, sentence(intake._WIDE_NO_MARK, name))
    assert "Café — révisé.xml" in got.refusal and read == []
    # white space before it, in either width, is no way past the sniff
    assert intake.sniff(wide("  \r\n" + "<Project/>", order), name).kind == intake.REFUSED


# ── the OLE2 kinds (G46 e) ────────────────────────────────────────────────────────────────────


def test_an_old_excel_file_and_a_password_protected_one_are_named(no_converter: list[str]) -> None:
    excel = compobj(b"Biff8", b"Microsoft Excel 2003")
    for streams, template in (
        ({"\x01CompObj": excel, "Workbook": b"b" * 700}, intake._OLD_EXCEL),
        ({"WORKBOOK": b"b" * 5000}, intake._OLD_EXCEL),  # a big stream, its name in capitals
        ({"Book": b"b" * 90}, intake._OLD_EXCEL),
        ({"\x06DataSpaces": b"d" * 70, "EncryptedPackage": b"e" * 6000}, intake._LOCKED),
    ):
        got = intake.take(cfb(streams), "Budget 2027.xlsx")
        assert got == intake.Intake(intake.REFUSED, None, sentence(template, "Budget 2027.xlsx"))
    # a directory that cannot be followed is refused by name — never an exception
    whole = cfb({"\x01CompObj": compobj(b"MSProject.MPP14"), "Props": b"p" * 300})
    assert intake.sniff(whole, "x.mpp").kind == intake.MPP  # the control: whole, it reads
    for broken in (whole[:600], whole[:-512], cfb({"A": b"a", "B": b"b"}, loop=True), whole[:512]):
        got = intake.take(broken, "x.mpp")
        assert got == intake.Intake(intake.REFUSED, None, sentence(intake._DAMAGED, "x.mpp"))
    assert no_converter == []


def test_a_pdf_on_a_list_slot_still_points_at_restore() -> None:
    """The sniff knows ``%PDF-`` and sends it down today's path, whose answer is the pointer to
    "Restore a slide" (G46 b) — never the sentence for a file of no kind."""
    data = b"%PDF-1.7\n%\xe2\xe3\xcf\xd3\n1 0 obj\n<< /Type /Catalog >>\nendobj\n"
    assert intake.sniff(data, "list.xlsx").kind == intake.WORKBOOK
    said = actions.read_list(data, "list.xlsx", max_bytes=20 * 1024 * 1024)
    assert (
        said == "That is a PDF, not a list — drop it on “Restore a slide” to bring its slide back."
    )


def test_an_ole2_file_goes_to_the_bridge_only_when_its_compobj_names_a_progid_mpxj_reads(
    no_converter: list[str], tmp_path: Path
) -> None:
    original = SMALL_MPP.read_bytes()
    assert original.count(b"MSProject.MPP14") == 1
    refused = {
        "doc": word_file(),
        "MPP15": original.replace(b"MSProject.MPP14", b"MSProject.MPP15"),
        "Word": original.replace(b"MSProject.MPP14", b"Word.Document.8"),
        "MPP14 lower": original.replace(b"MSProject.MPP14", b"msproject.mpp14"),
        "Project 4.0": cfb({"\x01CompObj": compobj(b"MSProject.MPP14", b"Microsoft Project 4.0")}),
        "no CompObj": cfb({"Props": b"p" * 100}),
        "CompObj a storage": cfb({"\x01CompObX": compobj(b"MSProject.MPP14")}),
        "cut CompObj": cfb({"\x01CompObj": compobj(b"MSProject.MPP14")[:40]}),
    }
    for label, data in refused.items():
        got = intake.take(data, "Schedule.mpp")
        assert got == intake.Intake(
            intake.REFUSED, None, sentence(intake._NOT_A_PROJECT, "Schedule.mpp")
        ), label
    assert no_converter == [] and list(tmp_path.iterdir()) == []  # never converted, nothing written
    # each format MPXJ's reader maps goes on, in a small CompObj and in a big one alike — the
    # formats TYPED above, never the set under test (re-derived 2026-12-04, stage B8fix:
    # iterating ``intake.READABLE_PROGIDS`` could not see a format missing from it)
    for fmt in MPXJ_FORMATS:
        small = cfb({"\x01CompObj": compobj(fmt), "Props": b"p" * 100})
        big = cfb({"\x01CompObj": compobj(fmt) + b"\x00" * 5000})
        assert intake.sniff(small).kind == intake.sniff(big).kind == intake.MPP, fmt
    assert intake.sniff(original).kind == intake.MPP
    # the CompObj's two mini-sectors are not consecutive here (another small stream's lies between):
    # the format string straddles them, so only the mini-FAT's chain reads it whole
    dealt = cfb({"\x01CompObj": compobj(b"MSProject.MPP14"), "Props": b"p" * 200})
    assert dealt.count(b"MSProject.MPP14") == 0 and intake.sniff(dealt).kind == intake.MPP
    with pytest.raises(AssertionError, match="the converter was called"):
        intake.take(original, "Schedule.mpp")  # the control: the unaltered file does reach it
    assert no_converter == ["Schedule.mpp"]


def test_the_progid_is_read_through_the_mini_stream_on_every_tracked_mpp() -> None:
    assert len(TRACKED_MPP) == 29, [p.name for p in TRACKED_MPP]
    raw = 0
    for path in TRACKED_MPP:
        data = path.read_bytes()
        names, stream = intake._Compound(data).root_streams()
        assert "\x01CompObj" in names, path.name
        assert stream is not None and intake.file_format(stream) == b"MSProject.MPP14", path.name
        assert intake.sniff(data, path.name) == intake.Sniffed(intake.MPP), path.name
        raw += b"MSProject.MPP14" in data
    # the twin a raw byte search would be: the ProgID straddles two mini-sectors in four files
    assert raw == 25


# ── the formats MPXJ reads, and a byte-order mark in either order (stage B8fix, 2026-12-04) ────


@pytest.mark.parametrize("fmt", MPXJ_FORMATS, ids=[f.decode() for f in MPXJ_FORMATS])
def test_each_format_mpxjs_reader_maps_goes_to_the_converter(
    fmt: bytes, no_converter: list[str]
) -> None:
    """G46 e: every format MPXJ's ``MPPReader`` maps — typed, see :data:`MPXJ_FORMATS` — sniffs as
    a native schedule, in a small CompObj (the mini-stream) and in a big one (the FAT). B8-verify:
    with ``MSProject.MPP12`` (Project 2007) dropped from the set, every test passed — the only
    loop over formats iterated the set under test."""
    small = cfb({"\x01CompObj": compobj(fmt), "Props": b"p" * 100})
    big = cfb({"\x01CompObj": compobj(fmt) + b"\x00" * 5000})
    for data in (small, big):
        assert intake.sniff(data, "plan.mpp") == intake.Sniffed(intake.MPP), fmt
    assert no_converter == []


def test_the_formats_sent_to_the_converter_are_exactly_those_mpxj_reads(
    no_converter: list[str],
) -> None:
    """A format MPXJ does not map is refused HERE, by name — nothing written, no Java (G46 e) —
    so the set is exactly MPXJ's: none missing (its files refused as "not a project"), none added
    (a file written to disk and a JVM started for MPXJ to refuse). Its neighbours are refused."""
    assert frozenset(MPXJ_FORMATS) == intake.READABLE_PROGIDS
    for near in (
        b"MSProject.MPP4",
        b"MSProject.MPP10",
        b"MSProject.MPP11",
        b"MSProject.MPP13",
        b"MSProject.MPP15",
        b"MSProject.MPT15",
        b"MSProject.GLOBAL8",
        b"MSProject.GLOBAL15",
        b"MSProject.MPP",
        b"MSProject.MPP14 ",
        b"MSProject.Project.9",
    ):
        data = cfb({"\x01CompObj": compobj(near), "Props": b"p" * 100})
        refused = intake.Sniffed(intake.REFUSED, sentence(intake._NOT_A_PROJECT, "plan.mpp"))
        assert intake.sniff(data, "plan.mpp") == refused, near
    assert no_converter == []


@pytest.mark.parametrize("order", ["le", "be"])
def test_a_utf_16_mspdi_with_its_mark_is_xml_and_the_reader_names_the_mark(
    order: str, no_converter: list[str]
) -> None:
    """G31: a UTF-16 (or UTF-32) byte-order MARK sends the file to the reader, which refuses it by
    its own sentence — save it as UTF-8 — in EITHER byte order: a real MSPDI, an accented name in
    it, under a wrong file name. The marks are the standard library's, not the module's. (B8fix:
    with the big-endian mark dropped from the sniff, a big-endian file was refused as a file of
    no kind, and every test passed.)"""
    mark = codecs.BOM_UTF16_LE if order == "le" else codecs.BOM_UTF16_BE
    data = mark + wide(accented_mspdi(), order)
    assert intake.sniff(data, "Plan.xlsx") == intake.Sniffed(intake.XML)
    assert intake.take(data, "Plan.xlsx") == intake.Intake(intake.XML, None, READER_MARK)
    assert no_converter == []
