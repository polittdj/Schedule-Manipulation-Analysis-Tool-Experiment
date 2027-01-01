"""What a file dropped on a LODESTAR list slot IS — told by its first bytes, never by its name.

LODESTAR 2.5's list slots take an Excel list (``.xlsx``), a native MS Project schedule (``.mpp``)
and MS Project's XML (``.xml``). POLARIS²'s One-Pager pages take Excel lists only, and the shared
readers they and LODESTAR call stay Excel-only (CONTRACT G11), so the dispatch is LODESTAR's alone:
this module, which only LODESTAR's server imports (G31).

**The kinds** (:func:`sniff`), from the first bytes:

* ``PK\\x03\\x04`` — a zip: today's ``.xlsx`` path (an export LODESTAR wrote is a zip too, and
  that path already points it at "Restore a slide").
* ``%PDF-`` — today's path as well, which tells a PDF dropped on a list slot where it belongs
  (G46 b).
* the OLE2 magic — a compound Office file, whose DIRECTORY is read here from the bytes with
  ``struct`` (never written to disk; a directory that cannot be read is refused, never an
  exception): a ``Workbook`` or ``Book`` stream is an old Excel file (``.xls``) and an
  ``EncryptedPackage`` a password-protected one, each refused by name; any other goes to the
  ``.mpp`` converter ONLY when its root ``\\x01CompObj`` stream — read through the mini-stream
  and the mini-FAT, where a small stream lives — names a file format MPXJ's ``MPPReader`` reads,
  exactly as that reader parses it (:data:`READABLE_PROGIDS`); anything else is refused by name
  with nothing written to disk and no Java started (G46 e: "any other goes to the converter" once
  wrote a Word file to disk as ``input.mpp`` and started a JVM before MPXJ refused it).
* a first non-space ``<`` in UTF-8 (a UTF-8 mark allowed), or a UTF-16 / UTF-32 byte-order MARK —
  MS Project XML, read by :func:`~schedule_forensics.reports.schedule_read.read_mspdi`, which reads
  it or refuses it by its own sentence (a mark, a document type, a root that is not ``Project``).
* ``<\\0`` or ``\\0<`` with NO mark — UTF-16 written without its mark — is refused HERE, by name
  (G46 a), before the reader is asked. Since R-177 (E-08-F2) the reader alone would refuse it too,
  by its own sentence, wherever a letter outside ASCII makes the bytes not UTF-8 (the reader decodes
  strictly and no longer garbles a letter without a word; the product's importer still does — a
  product defect, reported, not fixed in this unit); an all-ASCII file of this kind the reader
  alone would still read, its names right, when it declares UTF-8 or no encoding — one that
  declares UTF-16, as a UTF-16 writer does, the reader alone refuses by its own sentence.
* anything else, the empty file included — one sentence naming ``.xlsx``, ``.mpp`` and ``.xml``.

**Reading** (:func:`read`) a schedule kind: a ``.mpp`` through
:func:`~schedule_forensics.lodestar.mpp_bridge.convert` (its own lock, its private folder and its
refusals), then the reader. The bridge's and the reader's refusals pass through unchanged; a
schedule holding a date no slide can draw — a task's start or finish, or its status date — is
refused here (R-110 N3). This module's own sentences carry nothing of the file but its name, cut as
the bridge cuts it. Nothing
here keeps a copy of the bytes or writes anything to disk; the document's digest is the caller's
(``web.lodestar_schedule.digest`` over the UPLOADED bytes: G36).

Standard library and three LODESTAR modules only, Python 3.10, so ``LODESTAR.pyz`` carries it.
"""

from __future__ import annotations

import struct
from dataclasses import dataclass, replace

from schedule_forensics.lodestar import mpp_bridge
from schedule_forensics.reports.onepager import OUTSIDE_DRAWN, can_draw
from schedule_forensics.reports.schedule_read import Schedule, ScheduleError, read_mspdi

#: The kinds :func:`sniff` tells apart. A WORKBOOK goes down today's Excel path (a zip, or a PDF
#: that path points at "Restore a slide"); MPP and XML are schedules; REFUSED carries its sentence.
WORKBOOK = "workbook"
MPP = "mpp"
XML = "xml"
REFUSED = "refused"
#: The file formats the vendored MPXJ 16.2.0's ``MPPReader`` maps to a reader
#: (``FILE_CLASS_MAP``: read from ``tools/mpxj/lib/mpxj-16.2.0.jar``). It looks the format up
#: EXACTLY, so this set is matched exactly; a file of any other format MPXJ refuses.
READABLE_PROGIDS: frozenset[bytes] = frozenset(
    {
        b"MSProject.MPP8",
        b"MSProject.MPP9",
        b"MSProject.MPP12",
        b"MSProject.MPP14",
        b"MSProject.MPT8",
        b"MSProject.MPT9",
        b"MSProject.MPT12",
        b"MSProject.MPT14",
        b"MSProject.GLOBAL9",
        b"MSProject.GLOBAL12",
        b"MSProject.GLOBAL14",
    }
)

_ZIP = b"PK\x03\x04"
_PDF = b"%PDF-"
_OLE2 = bytes.fromhex("d0cf11e0a1b11ae1")
#: UTF-16 (either order) and UTF-32 (either order: the little-endian one begins as UTF-16's).
_WIDE_MARKS = (b"\xff\xfe", b"\xfe\xff", b"\x00\x00\xfe\xff")
_UTF8_MARK = b"\xef\xbb\xbf"
#: How far into the file the first ``<`` is looked for, past white space (and NULs: see sniff).
_SNIFF_WINDOW = 4096
#: Stream names the directory is asked for, compared as the compound-file format compares them
#: (without regard to case) — except CompObj, which MPXJ asks for by its exact name.
_OLD_EXCEL_STREAMS = frozenset({"workbook", "book"})
_ENCRYPTED = "encryptedpackage"
_COMPOBJ = "\x01CompObj"
#: MPXJ's CompObj reader: an application name of this exact text means the format MPP4, which no
#: reader of its map takes.
_PROJECT_4 = b"Microsoft Project 4.0"
#: The most of a CompObj stream read: its three strings sit in its first hundred bytes or so.
_COMPOBJ_READ = 4096
#: Sector numbers at and above this one are marks (end of chain, free, a FAT or DIFAT sector).
_MAX_SECTOR = 0xFFFFFFFA
_NO_ENTRY = 0xFFFFFFFF
_ROOT, _STREAM = 5, 2

_NONE_OF_THEM = (
    "{shown} was not loaded: a list slot takes an Excel list (.xlsx), a native MS Project "
    "schedule (.mpp) or MS Project's XML (.xml), and this file is none of them."
)
_WIDE_NO_MARK = (
    "{shown} was not loaded: it is XML written as UTF-16 with no byte-order mark, which Marco "
    "does not read rather than show its accented letters wrongly. Save the schedule as XML again "
    "in MS Project (File > Save As > XML Format), which writes UTF-8, and load that file."
)
_OLD_EXCEL = (
    "{shown} was not loaded: it is an old Excel file (.xls). Open it in Excel, save it as an "
    "Excel Workbook (.xlsx) and load that."
)
_LOCKED = (
    "{shown} was not loaded: it is a password-protected Office file, which Marco cannot open. "
    "Save a copy without the password and load that."
)
_NOT_A_PROJECT = (
    "{shown} was not loaded: it is an Office compound file (as a .doc, .ppt or .msg is), not a "
    "native MS Project schedule the .mpp converter reads. Load the schedule's .mpp, or its XML "
    "(in MS Project: File > Save As > XML Format)."
)
_DAMAGED = (
    "{shown} was not loaded: it begins as an Office compound file (.mpp, .xls, .doc) does, but "
    "its directory cannot be read, so the file is damaged or cut short. Save it again and load "
    "the new copy."
)


@dataclass(frozen=True)
class Sniffed:
    """What :func:`sniff` told: the kind, and for :data:`REFUSED` the sentence that says why."""

    kind: str
    refusal: str = ""


@dataclass(frozen=True)
class Intake:
    """What :func:`take` made of a file: its kind, and for a schedule the ``Schedule`` read — or,
    whatever the kind, the refusal sentence (``""`` when there is none)."""

    kind: str
    schedule: Schedule | None = None
    refusal: str = ""


def shown(name: str | None) -> str:
    """The file's name as a sentence carries it — cut exactly as the converter's refusals cut it
    (its last path part, printable, at most 80 characters; ``"the file"`` for none)."""
    return mpp_bridge._shown(name or "")


def sniff(data: bytes, name: str | None = None) -> Sniffed:
    """The kind of ``data``, by its first bytes — ``name`` is only for the refusal's sentence.
    Cheap: nothing is converted or parsed; an OLE2 file's directory alone is read."""
    if data.startswith((_ZIP, _PDF)):
        return Sniffed(WORKBOOK)
    if data.startswith(_OLE2):
        return _compound(data, name)
    if data.startswith(_WIDE_MARKS):
        return Sniffed(XML)  # the reader refuses a byte-order mark by its own sentence
    start = len(_UTF8_MARK) if data.startswith(_UTF8_MARK) else 0
    window = data[start : start + _SNIFF_WINDOW]
    # NULs are skipped with the white space so that UTF-16 with no mark (" \0<\0", "\0<") is told
    # apart from UTF-8 XML however it begins
    rest = window.lstrip(b" \t\r\n\x00")
    if rest.startswith(b"<"):
        skipped = window[: len(window) - len(rest)]
        if b"\x00" in skipped or rest[1:2] == b"\x00":
            return Sniffed(REFUSED, _WIDE_NO_MARK.format(shown=shown(name)))
        return Sniffed(XML)
    return Sniffed(REFUSED, _NONE_OF_THEM.format(shown=shown(name)))


def read(data: bytes, name: str | None, sniffed: Sniffed) -> Schedule | str:
    """The schedule of a file :func:`sniff` called :data:`MPP` or :data:`XML`, or the refusal
    sentence — the converter's or the reader's, unchanged, or this module's for a schedule holding
    a date no slide can draw (:func:`~schedule_forensics.reports.onepager.can_draw`, R-110 N3).
    A ``.mpp`` is converted (a Java
    process: up to the converter's own timeout); the XML is read in memory and never written.
    A ``.mpp``'s schedule carries the converter that read it (``Schedule.converted_by``: its
    folder and its class's SHA-256, for the page alone) when the bridge says which ran."""
    used: mpp_bridge.Converter | None = None
    if sniffed.kind == MPP:
        try:
            xml, used = mpp_bridge.convert_named(data, name or "")
        except mpp_bridge.BridgeError as refusal:
            return str(refusal)
    elif sniffed.kind == XML:
        xml = data
    else:
        raise ValueError(f"not a schedule kind: {sniffed.kind}")
    schedule = schedule_of(xml, name)
    if used is None or isinstance(schedule, str):
        return schedule
    # the converter that read it, for the page alone (lane CONV, R-139 D3-D4)
    return replace(schedule, converted_by=(used.path, used.sha256))


def schedule_of(xml: bytes, name: str | None) -> Schedule | str:
    """The schedule of MS Project XML, whoever converted it, or the refusal sentence — the
    reader's, or this module's for a date no slide can draw."""
    try:
        schedule = read_mspdi(xml, shown(name))
    except ScheduleError as refusal:
        return str(refusal)
    status = schedule.status_date
    if any(
        not can_draw(when.date())
        for task in schedule.tasks
        for when in (task.start, task.finish)
        if when is not None
    ) or (status is not None and not can_draw(status.date())):
        # R-110 N3: a date no slide can draw never reaches the page (MS Project writes none) — a
        # task's dates, and the status date, which lane DD draws as the data date (ATTACK-R A-2)
        return f"{shown(name)} was not loaded: it holds a date no slide can draw — {OUTSIDE_DRAWN}."
    return schedule


def take(data: bytes, name: str | None) -> Intake:
    """:func:`sniff`, then for a schedule :func:`read` — the whole intake of one file."""
    sniffed = sniff(data, name)
    if sniffed.kind in (WORKBOOK, REFUSED):
        return Intake(sniffed.kind, refusal=sniffed.refusal)
    got = read(data, name, sniffed)
    if isinstance(got, str):
        return Intake(sniffed.kind, refusal=got)
    return Intake(sniffed.kind, schedule=got)


# --- the compound file's directory ------------------------------------------------------------


class _Unreadable(Exception):
    """The compound file's header, FAT or directory cannot be followed."""


def _compound(data: bytes, name: str | None) -> Sniffed:
    try:
        names, compobj = _Compound(data).root_streams()
    except (_Unreadable, struct.error):
        return Sniffed(REFUSED, _DAMAGED.format(shown=shown(name)))
    folded = {n.casefold() for n in names}
    if folded & _OLD_EXCEL_STREAMS:
        return Sniffed(REFUSED, _OLD_EXCEL.format(shown=shown(name)))
    if _ENCRYPTED in folded:
        return Sniffed(REFUSED, _LOCKED.format(shown=shown(name)))
    if compobj is not None and file_format(compobj) in READABLE_PROGIDS:
        return Sniffed(MPP)
    return Sniffed(REFUSED, _NOT_A_PROJECT.format(shown=shown(name)))


def file_format(compobj: bytes) -> bytes | None:
    """The file format a CompObj stream names, parsed as MPXJ's own ``CompObj`` parses it: skip
    28 bytes; a little-endian length and the application name (its last byte dropped); unless
    that name is "Microsoft Project 4.0" (format MPP4), a second length and the FORMAT, its last
    byte dropped. ``None`` when the stream holds none."""
    if len(compobj) < 32:
        return None
    (size,) = struct.unpack_from("<i", compobj, 28)
    at = 32 + size
    if size < 1 or at > len(compobj):
        return None
    if compobj[32 : at - 1] == _PROJECT_4:
        return b"MSProject.MPP4"
    if at + 4 > len(compobj):
        return None
    (size,) = struct.unpack_from("<i", compobj, at)
    if size < 1 or at + 4 + size > len(compobj):
        return None
    return compobj[at + 4 : at + 4 + size - 1]


class _Compound:
    """Just enough of the compound-file format (MS-CFB) to list the root storage's entries and
    read the start of one small stream — every sector number bounds-checked, every chain
    followed at most once round, so a crafted directory is refused, never looped on."""

    def __init__(self, data: bytes) -> None:
        if len(data) < 512:
            raise _Unreadable
        (order,) = struct.unpack_from("<H", data, 28)
        shift, mini_shift = struct.unpack_from("<HH", data, 30)
        if order != 0xFFFE or shift not in (9, 12) or mini_shift != 6:
            raise _Unreadable
        self.data = data
        self.size: int = 1 << shift
        self.mini: int = 1 << mini_shift
        self.count = max(0, (len(data) - self.size + self.size - 1) // self.size)
        n_fat, self.first_dir = struct.unpack_from("<II", data, 44)
        self.cutoff, self.first_minifat = struct.unpack_from("<II", data, 56)
        first_difat, n_difat = struct.unpack_from("<II", data, 68)
        per = self.size // 4
        fat = [s for s in struct.unpack_from("<109I", data, 76)[:n_fat] if s < _MAX_SECTOR]
        sector, steps = first_difat, 0
        while len(fat) < n_fat and sector < _MAX_SECTOR:
            steps += 1
            if steps > max(n_difat, 1) + 1 or steps > self.count:
                raise _Unreadable
            values = struct.unpack_from(f"<{per}I", data, self._at(sector))
            fat.extend(s for s in values[:-1] if s < _MAX_SECTOR)
            sector = values[-1]
        self.fat = fat[:n_fat]
        for sector in self.fat:
            self._at(sector)

    def _at(self, sector: int) -> int:
        """Where ``sector`` begins — a sector the file holds whole, or :class:`_Unreadable`."""
        offset = (sector + 1) * self.size
        if sector >= _MAX_SECTOR or offset + self.size > len(self.data):
            raise _Unreadable
        return offset

    def _next(self, sector: int) -> int:
        per = self.size // 4
        if sector // per >= len(self.fat):
            raise _Unreadable
        (value,) = struct.unpack_from(
            "<I", self.data, self._at(self.fat[sector // per]) + 4 * (sector % per)
        )
        return int(value)

    def _chain(self, start: int) -> list[int]:
        """The sectors of the chain that starts at ``start``; a loop or a stray number is
        :class:`_Unreadable`."""
        out: list[int] = []
        seen: set[int] = set()
        sector = start
        while sector < _MAX_SECTOR:
            if sector in seen or len(out) >= self.count:
                raise _Unreadable
            self._at(sector)
            seen.add(sector)
            out.append(sector)
            sector = self._next(sector)
        return out

    def root_streams(self) -> tuple[list[str], bytes | None]:
        """The names of the root storage's entries, and the first bytes of its CompObj stream
        (``None`` when it has none)."""
        chain = self._chain(self.first_dir)
        per = self.size // 128
        total = len(chain) * per

        def entry(index: int) -> bytes:
            if index >= total:
                raise _Unreadable
            start = self._at(chain[index // per]) + 128 * (index % per)
            return self.data[start : start + 128]

        root = entry(0)
        if root[66] != _ROOT:
            raise _Unreadable
        names: list[str] = []
        compobj: bytes | None = None
        seen: set[int] = set()
        todo = [struct.unpack_from("<I", root, 76)[0]]
        while todo:
            index = todo.pop()
            if index == _NO_ENTRY:
                continue
            if index in seen or index == 0:
                raise _Unreadable
            seen.add(index)
            raw = entry(index)
            left, right = struct.unpack_from("<II", raw, 68)
            todo += [left, right]
            length = struct.unpack_from("<H", raw, 64)[0]
            if not (2 <= length <= 64 and length % 2 == 0):
                continue
            name = raw[: length - 2].decode("utf-16-le", "replace")
            names.append(name)
            if name == _COMPOBJ and raw[66] == _STREAM and compobj is None:
                start, size = struct.unpack_from("<II", raw, 116)
                compobj = self._stream(
                    root, start, min(size, _COMPOBJ_READ), small=size < self.cutoff
                )
        return names, compobj

    def _stream(self, root: bytes, start: int, size: int, *, small: bool) -> bytes:
        """The first ``size`` bytes of a stream: a small one through the mini-FAT and the
        mini-stream (the root entry's own chain), any other through the FAT."""
        out = bytearray()
        if not small:
            for sector in self._chain(start):
                offset = self._at(sector)
                out += self.data[offset : offset + self.size]
                if len(out) >= size:
                    break
            return bytes(out[:size])
        minifat = self._chain(self.first_minifat) if self.first_minifat < _MAX_SECTOR else []
        ministream = self._chain(struct.unpack_from("<I", root, 116)[0])
        per = self.size // 4
        seen: set[int] = set()
        sector = start
        while sector < _MAX_SECTOR and len(out) < size:
            if sector in seen:
                raise _Unreadable
            seen.add(sector)
            where = sector * self.mini
            if where // self.size >= len(ministream):
                raise _Unreadable
            offset = self._at(ministream[where // self.size]) + where % self.size
            out += self.data[offset : offset + self.mini]
            if sector // per >= len(minifat):
                raise _Unreadable
            at = self._at(minifat[sector // per]) + 4 * (sector % per)
            sector = struct.unpack_from("<I", self.data, at)[0]
        return bytes(out[:size])
