"""Minimal, std-lib-only ``.xlsx`` reader — the import side of the round-trip templates (ADR-0211).

The tool exports fill-in Excel templates (:mod:`schedule_forensics.reports.xlsx`) for the SRA risk
register and the per-task Best/Worst-Case durations + Risk Ranking Factors; the operator fills them
in Excel and re-imports. Excel rewrites the file using a **shared-strings** table (unlike our
inline-string writer), so this reader handles every common cell encoding: shared strings
(``t="s"``),
inline strings (``t="inlineStr"``), formula strings (``t="str"``), booleans (``t="b"``), and bare
numbers. Std-lib only (``zipfile``, ``xml.parsers.expat`` + ``xml.etree``) — Law 1 (no third-party
parser in the runtime).

``read_xlsx(data)`` returns ``{sheet_name: [[cell, …], …]}`` with every cell a **string** (numbers
kept verbatim as written, gaps filled with ``""`` by column so a row's columns line up). The caller
maps header names to columns and coerces — the reader never guesses types or fabricates a value.

``read_xlsx_numbered(data)`` returns the same cells with each row's **Excel row number** beside it
(ADR-0524): ``{sheet_name: [(row_number, [cell, …]), …]}``. Excel leaves an unformatted blank row
OUT of ``<sheetData>`` (18 of the 51 Excel-authored workbooks under ``00_REFERENCE_INTAKE`` skip
row numbers), so a row's position in the list is not the row the operator sees; the number comes
from ``<row r=>``. ECMA-376 makes ``r=`` optional on rows and cells alike — a missing one is the
previous row or column plus one — and a present one that cannot be read, or rows that run
backwards, are refused by name rather than guessed; so is a row past Excel's last row, whether its
``r=`` names it or it is counted on from the row before (R-185 F1). ``read_xlsx`` is unchanged (the
SRA importers read through it); both readers share one decompression budget and one hardened XML
parser. A refusal's words are fixed: no text of the file is in them, only a row number the reader
counted or read as a number (R-185 N3).
"""

from __future__ import annotations

import io
import re
import xml.etree.ElementTree as ET  # nosec B405  # builds the tree only; _parse_xml parses (expat)
import zipfile
from collections.abc import Callable
from typing import NoReturn, TypeVar
from xml.parsers import expat

_MAIN = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
_REL = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}"
_PKG_REL = "{http://schemas.openxmlformats.org/package/2006/relationships}"

#: A1-style cell reference → (column-letters, row). The letters give the 0-based column index so a
#: sparse row (Excel omits empty cells) still lands each value under the right header.
_CELL_RE = re.compile(r"^([A-Z]+)(\d+)$")


class XlsxError(ValueError):
    """The uploaded file is not a readable .xlsx workbook."""


#: Cap on the TOTAL decompressed bytes read from one workbook (every part summed). An ``.xlsx`` is a
#: ZIP, and std-lib ``zipfile`` decompresses a member fully on ``read()`` with no bound — so a small
#: upload can inflate to gigabytes (a "zip bomb") and exhaust RAM. This caps the DECOMPRESSED total
#: (parity with the web layer's 500 MB compressed per-file upload cap); a real SRA round-trip
#: template decompresses to well under a megabyte, so this never rejects a legitimate file.
_MAX_XLSX_DECOMPRESSED_BYTES = 500 * 1024 * 1024
#: Excel's own grid (XFD = column 16,384; row 1,048,576). A reference past it is not a real cell,
#: and every row is padded out to its widest cell — so a 773-byte sheet whose one cell sat in
#: column ``ZZZZZZZ`` asked this reader for a billions-wide row: a MemoryError from an upload the
#: decompression budget never saw, because the XML is tiny (ADR-0539's red team, measured).
#: (Also the width bound of a LODESTAR record's list rows — ``session_payload._check_rows``,
#: ATTACK-R A-3, lead ruling R-177 Q15: one source.)
LAST_COLUMN = 16_384
_MAX_COLUMNS = LAST_COLUMN
#: Excel's last row: no sheet has a row past it (also the record's row-number bound, R-110 H1).
LAST_ROW = 1_048_576
_MAX_ROWS = LAST_ROW
#: ...and the padded grid as a whole: 30,000 Excel-valid rows each reaching column XFD is a 148 KB
#: upload and ~490 million cells. Twenty million padded cells is far past any real workbook. A
#: record's restore sheet is held to the same budget, counted as the export pads it (A-3, Q15).
MAX_PADDED_CELLS = 20_000_000
_MAX_PADDED_CELLS = MAX_PADDED_CELLS


def _refuse_doctype(*_args: object) -> NoReturn:
    """expat's ``StartDoctypeDeclHandler``. A DTD, and every entity declaration, can only live
    inside a document type, and expat calls this at that type's START — after it has decoded
    the part, whatever its encoding, and before it reads one declaration. Raising here stops the
    parse at that byte (measured on Python 3.10 to 3.13, ADR-0552)."""
    raise XlsxError("xlsx part with a DTD or entity declaration is rejected (XXE defense)")


def _parse_xml(data: bytes) -> ET.Element:
    """Parse one XML part of the workbook, hardened against XXE: a part carrying a document type
    is refused by the PARSER (:func:`_refuse_doctype`), and a part expat cannot read — malformed,
    or declaring an encoding it cannot use — is :class:`XlsxError`, never a raw ``ParseError``,
    ``LookupError`` or ``ValueError`` (the last two escaped every caller before ADR-0552).

    Not a byte test: ``b"<!DOCTYPE" in data`` passed every UTF-16 part (each letter sits beside a
    NUL byte, and expat decodes UTF-16 by itself) and refused a CDATA section or a comment that
    only spelled the word (ADR-0552). expat drives ElementTree's C ``TreeBuilder`` and
    :func:`_clark_names` spells the names as ElementTree's own parser does, so the tree is the
    one ``ET.fromstring`` built (``tests/reports/test_xml_part_parser_corpus.py``)."""
    builder = ET.TreeBuilder()
    parser = expat.ParserCreate(None, "}")
    parser.buffer_text = True
    parser.StartDoctypeDeclHandler = _refuse_doctype
    parser.StartElementHandler = builder.start
    parser.EndElementHandler = builder.end
    parser.CharacterDataHandler = builder.data
    try:
        parser.Parse(data, True)
    except XlsxError:
        raise  # the document type's refusal — never relabelled "malformed" by the clause below
    except expat.ExpatError as exc:
        # expat's own words ("<its error string>: line N, column M") carry no byte of the part
        raise XlsxError(f"malformed xlsx XML part: {exc}") from exc
    except (LookupError, ValueError) as exc:
        # ...but a codec's words name the encoding the PART declared ("unknown encoding: <it>"),
        # so they are not shown (R-185 N3; default words, the operator's to change)
        raise XlsxError(
            "malformed xlsx XML part: it declares an encoding this reader cannot use"
        ) from exc
    return _clark_names(builder.close())


def _clark_names(root: ET.Element) -> ET.Element:
    """Every tag and attribute name expat reported as ``uri}local``, spelled ``{uri}local`` — the
    rule ElementTree's own parser applies: ``{`` goes before a name that carries the separator."""
    spelled: dict[str, str] = {}
    for el in root.iter():
        tag = el.tag
        try:
            el.tag = spelled[tag]
        except KeyError:
            el.tag = spelled[tag] = "{" + tag if "}" in tag else tag
        for key, _value in el.items():  # an Element's attributes (iterating it yields children)
            if "}" in key:
                el.attrib = {("{" + k if "}" in k else k): v for k, v in el.items()}
                break
    return root


# The reader's refusals from here on name what is wrong — and, where they can, the row (a number
# the reader counted, or read as a number; never a row 0, which no sheet has; every number with
# thousands separators, as 1,048,576 is written) — never the file's own text, which the restore
# toast and the list and risks slots show (R-185 N3, R12-RV2 X1). Default words, the operator's
# to change.
_PAST_LAST_COLUMN = "a cell reference is past Excel's last column (XFD)"


def _col_index(ref: str) -> int:
    """0-based column index from an A1-style cell ref (``A`` -> 0, ``AA`` -> 26)."""
    m = _CELL_RE.match(ref)
    if not m:
        return 0
    letters = m.group(1)
    if len(letters) > 3:
        raise XlsxError(_PAST_LAST_COLUMN)
    idx = 0
    for ch in letters:
        idx = idx * 26 + (ord(ch) - ord("A") + 1)
    if idx > _MAX_COLUMNS:
        raise XlsxError(_PAST_LAST_COLUMN)
    return idx - 1


def _si_text(si: ET.Element) -> str:
    """Full text of one shared-string ``<si>`` — concatenating every ``<t>`` (rich-text runs)."""
    return "".join(t.text or "" for t in si.iter(f"{_MAIN}t"))


def _cell_text(cell: ET.Element, shared: list[str], booleans_as_text: bool = False) -> str:
    """One ``<c>`` cell as a string, honoring its ``t`` type. A boolean (``t="b"`` — a typed TRUE
    or FALSE, or an Excel checkbox) is its stored ``1`` / ``0`` unless ``booleans_as_text`` asks
    for the word Excel SHOWS in the cell (``TRUE`` / ``FALSE``)."""
    ctype = cell.get("t")
    if booleans_as_text and ctype == "b":
        v = cell.find(f"{_MAIN}v")
        raw = ((v.text or "") if v is not None else "").strip()
        return {"1": "TRUE", "0": "FALSE"}.get(raw, raw)
    if ctype == "inlineStr":
        is_el = cell.find(f"{_MAIN}is")
        return _si_text(is_el) if is_el is not None else ""
    if ctype == "s":  # shared string: <v> is the index
        v = cell.find(f"{_MAIN}v")
        idx_text = (v.text or "").strip() if v is not None else ""
        if not idx_text:
            return ""
        try:
            return shared[int(idx_text)]
        except (ValueError, IndexError):
            return ""
    # str (formula result), b (bool), n / None (number) — the literal <v> text
    v = cell.find(f"{_MAIN}v")
    return (v.text or "") if v is not None else ""


_Row = TypeVar("_Row")


def read_xlsx(data: bytes) -> dict[str, list[list[str]]]:
    """Parse an ``.xlsx`` file's bytes into ``{sheet_name: rows}`` (every cell a string).

    Raises :class:`XlsxError` if the bytes are not a valid xlsx (bad zip / missing workbook).
    """
    return _read_workbook(data, _read_sheet)


def read_xlsx_numbered(
    data: bytes, max_columns: int | None = None, *, booleans_as_text: bool = False
) -> dict[str, list[tuple[int, list[str]]]]:
    """Parse an ``.xlsx`` into ``{sheet_name: [(excel_row_number, cells), …]}`` — the cells
    :func:`read_xlsx` returns, each row with the number Excel shows for it (see the module doc).

    ``max_columns`` keeps only the first N columns of every row (the One-Pager reads A to E, so
    it asks for no more: a cell far to the right can then never widen a row).
    ``booleans_as_text`` reads a boolean cell as the ``TRUE`` / ``FALSE`` Excel shows rather than
    its stored ``1`` / ``0`` (the One-Pager's completion column: a typed TRUE is "done").

    Raises :class:`XlsxError` as :func:`read_xlsx` does, and also for a row or cell reference that
    cannot be read or rows that are not in ascending order, and for a row past Excel's last row
    (named by ``r=`` or counted on without it, R-185 F1).
    """

    def read(root: ET.Element, shared: list[str]) -> list[tuple[int, list[str]]]:
        return _read_sheet_numbered(root, shared, max_columns, booleans_as_text)

    return _read_workbook(data, read)


def _read_workbook(
    data: bytes, read_sheet: Callable[[ET.Element, list[str]], list[_Row]]
) -> dict[str, list[_Row]]:
    """Open the package once — the shared decompression budget, the hardened XML parser, the
    shared strings, the sheet relationships — and hand every sheet to ``read_sheet``."""
    try:
        zf = zipfile.ZipFile(io.BytesIO(data))
    except zipfile.BadZipFile as exc:
        raise XlsxError("not a valid .xlsx file (bad zip)") from exc

    # Zip-bomb defense: decompress every member through one shared byte budget. ``zf.open(name)``
    # streams, so reading ``remaining + 1`` bounds memory REGARDLESS of the member's declared size
    # (a lying header can't inflate RAM), and the running total caps the whole workbook.
    remaining = _MAX_XLSX_DECOMPRESSED_BYTES

    def _read(name: str) -> bytes:
        nonlocal remaining
        with zf.open(name) as fh:
            chunk = fh.read(remaining + 1)
        if len(chunk) > remaining:
            raise XlsxError("xlsx decompresses past the size cap (possible zip bomb)")
        remaining -= len(chunk)
        return chunk

    names = set(zf.namelist())
    if "xl/workbook.xml" not in names:
        raise XlsxError("not a valid .xlsx workbook (no xl/workbook.xml)")

    # shared strings (optional)
    shared: list[str] = []
    if "xl/sharedStrings.xml" in names:
        sst = _parse_xml(_read("xl/sharedStrings.xml"))
        shared = [_si_text(si) for si in sst.findall(f"{_MAIN}si")]

    # rId -> worksheet part path
    rel_target: dict[str, str] = {}
    if "xl/_rels/workbook.xml.rels" in names:
        rels = _parse_xml(_read("xl/_rels/workbook.xml.rels"))
        for rel in rels.findall(f"{_PKG_REL}Relationship"):
            rid, target = rel.get("Id"), rel.get("Target")
            if rid and target:
                rel_target[rid] = target.lstrip("/")

    def _resolve(target: str) -> str:
        # workbook rels are relative to xl/ ; normalize a leading "worksheets/…" or "/xl/…"
        if target.startswith("xl/"):
            return target
        return f"xl/{target}"

    wb = _parse_xml(_read("xl/workbook.xml"))
    out: dict[str, list[_Row]] = {}
    sheets = wb.find(f"{_MAIN}sheets")
    for sheet in [] if sheets is None else list(sheets):
        name = sheet.get("name") or f"Sheet{len(out) + 1}"
        rid = sheet.get(f"{_REL}id")
        target = rel_target.get(rid or "", "")
        path = _resolve(target) if target else ""
        if path not in names:
            out[name] = []
            continue
        out[name] = read_sheet(_parse_xml(_read(path)), shared)
    return out


def _read_sheet(root: ET.Element, shared: list[str]) -> list[list[str]]:
    rows: list[list[str]] = []
    data = root.find(f"{_MAIN}sheetData")
    if data is None:
        return rows
    padded = 0
    for row in data.findall(f"{_MAIN}row"):
        cells: dict[int, str] = {}
        for c in row.findall(f"{_MAIN}c"):
            ref = c.get("r") or ""
            cells[_col_index(ref)] = _cell_text(c, shared)
        width = (max(cells) + 1) if cells else 0
        padded += width
        if padded > _MAX_PADDED_CELLS:
            raise XlsxError("sheet is too large to read (cell budget exceeded)")
        rows.append([cells.get(i, "") for i in range(width)])
    return rows


def _read_sheet_numbered(
    root: ET.Element,
    shared: list[str],
    max_columns: int | None = None,
    booleans_as_text: bool = False,
) -> list[tuple[int, list[str]]]:
    """Every ``<row>`` with its Excel row number; each cell in the column its ``r=`` names, or the
    column after the previous cell's when ``r=`` is absent (ECMA-376 — never column A). With
    ``max_columns`` a cell at or past that column is dropped before any row is padded."""
    rows: list[tuple[int, list[str]]] = []
    data = root.find(f"{_MAIN}sheetData")
    if data is None:
        return rows
    previous = 0
    padded = 0
    for row in data.findall(f"{_MAIN}row"):
        number = _row_number(row.get("r"), previous)
        previous = number
        cells: dict[int, str] = {}
        column = -1
        for c in row.findall(f"{_MAIN}c"):
            ref = c.get("r")
            column = column + 1 if not ref else _ref_column(ref, number)
            if max_columns is not None and column >= max_columns:
                continue
            cells[column] = _cell_text(c, shared, booleans_as_text)
        width = (max(cells) + 1) if cells else 0
        padded += width
        if padded > _MAX_PADDED_CELLS:
            raise XlsxError("sheet is too large to read (cell budget exceeded)")
        rows.append((number, [cells.get(i, "") for i in range(width)]))
    return rows


def _which_row(previous: int) -> str:
    """The row a refusal is about, by where it sits: a sheet has no row 0, so the row before the
    first is never named (R12-RV2 X1). Every row number in the reader's words is written as
    Excel's last row is, with thousands separators — one number format (``,`` is locale-free)."""
    return "the sheet's first row" if previous == 0 else f"the row after row {previous:,}"


def _row_number(ref: str | None, previous: int) -> int:
    if not ref:
        number = previous + 1
    else:
        if not ref.isdecimal():  # not ``isdigit``: it takes "²", which ``int`` does not
            raise XlsxError(f"{_which_row(previous)} has a row number that cannot be read")
        number = int(ref)
        if number < 1:
            # read, and 0: a number, not an unreadable one (R12-RV2 X1)
            raise XlsxError(f"{_which_row(previous)} is numbered 0, and Excel's rows start at 1")
    # R-185 F1: one bound for every row — a row with no ``r=`` is the previous row plus one, and
    # that count is held to Excel's last row exactly as a given ``r=`` is (empty rows add no
    # padded cells, so before this a workbook of empty rows numbered its last row past it)
    if number > _MAX_ROWS:
        raise XlsxError(f"{_which_row(previous)} is past Excel's last row (1,048,576)")
    if number <= previous:
        raise XlsxError(f"rows out of order: row {number:,} follows row {previous:,}")
    return number


def _ref_column(ref: str, row: int) -> int:
    if not _CELL_RE.match(ref):
        raise XlsxError(f"a cell reference that cannot be read is on row {row:,}")
    return _col_index(ref)
