"""``read_xlsx_numbered``: each row carries the row NUMBER Excel shows, not its position.

ADR-0524.

Excel omits a blank row that carries no formatting from ``<sheetData>`` — measured: 18 of the 51
Excel-authored workbooks committed under ``00_REFERENCE_INTAKE`` skip row numbers, and 8 keep
FORMATTED empty rows. A reader that counts ``<row>`` elements therefore mis-numbers every row
after the first unformatted spacer, and the One-Pager's problems, notes and ▦ DATA "row" columns
send the operator to the wrong line. ECMA-376 also makes ``r=`` OPTIONAL on rows and cells (a
missing one is the previous + 1), and 47 committed non-Excel workbooks write it only after a gap;
``read_xlsx`` puts every r-less cell in column A, which would drop a completion value into the
swimlane column. ``read_xlsx`` itself is left byte-for-byte as it was (the SRA importers read
through it); the numbered reader is the One-Pager's.

Red-first (2026-09-22): written before ``read_xlsx_numbered`` existed and observed to fail at
import.
"""

from __future__ import annotations

import io
import re
import xml.etree.ElementTree as ET
import zipfile
from collections.abc import Callable

import pytest

from reports.xml_part_attacks import (
    EXPANDED,
    FORMS,
    SPELLED,
    UNUSABLE_ENCODINGS,
    SpyBuilder,
    declaration,
    dtd,
    laughs_dtd,
    spy_on_tree_builders,
)
from schedule_forensics.reports import xlsx_read
from schedule_forensics.reports.xlsx_read import XlsxError, read_xlsx, read_xlsx_numbered
from web.onepager_twin import TWIN_ROWS, twin_xlsx

_MAIN = "http://schemas.openxmlformats.org/spreadsheetml/2006/main"


def _book(sheet_data: str, shared: tuple[str, ...] = ()) -> bytes:
    """One sheet whose ``<sheetData>`` body is exactly ``sheet_data``."""
    sst = "".join(f"<si><t>{s}</t></si>" for s in shared)
    parts = {
        "xl/workbook.xml": (
            f'<workbook xmlns="{_MAIN}" xmlns:r="http://schemas.openxmlformats.org/'
            'officeDocument/2006/relationships"><sheets><sheet name="List" sheetId="1" '
            'r:id="rId1"/></sheets></workbook>'
        ),
        "xl/_rels/workbook.xml.rels": (
            '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
            '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/'
            'relationships/worksheet" Target="worksheets/sheet1.xml"/></Relationships>'
        ),
        "xl/sharedStrings.xml": f'<sst xmlns="{_MAIN}">{sst}</sst>',
        "xl/worksheets/sheet1.xml": (
            f'<worksheet xmlns="{_MAIN}"><sheetData>{sheet_data}</sheetData></worksheet>'
        ),
    }
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as zf:
        for name, body in parts.items():
            zf.writestr(name, body)
    return buf.getvalue()


def _is(text: str) -> str:
    return f"<is><t>{text}</t></is>"


def test_an_omitted_spacer_row_keeps_every_later_row_on_its_excel_number() -> None:
    """The twin in Excel's own shape: the spacer rows are simply absent."""
    numbered = read_xlsx_numbered(twin_xlsx(TWIN_ROWS, omit_blank=True))["Sheet1"]
    by_task = {cells[1]: n for n, cells in numbered if len(cells) > 1}
    # TWIN_ROWS: row 1 header, row 2 spacer, row 3 Boots 1, ... row 25 "MET ATP for Hot-Fire"
    assert by_task["Boots 1"] == 3 and by_task["CDR"] == 7
    assert by_task["MET ATP for Hot-Fire"] == len(TWIN_ROWS) == 25
    # the default twin (every spacer written as an empty <row>) numbers the same rows the same
    padded = read_xlsx_numbered(twin_xlsx(TWIN_ROWS))["Sheet1"]
    assert {cells[1]: n for n, cells in padded if len(cells) > 1} == by_task


def test_a_formatted_empty_row_is_counted_once_not_twice() -> None:
    data = (
        f'<row r="1"><c r="A1" t="inlineStr">{_is("Lane")}</c></row>'
        '<row r="2" ht="15.75" customHeight="1"/>'  # present, formatted, no cells
        f'<row r="5"><c r="A5" t="inlineStr">{_is("Later")}</c></row>'
    )
    assert read_xlsx_numbered(_book(data))["List"] == [(1, ["Lane"]), (2, []), (5, ["Later"])]


def test_an_r_less_row_is_the_previous_row_plus_one_and_an_r_less_cell_the_next_column() -> None:
    """ECMA-376: both ``r=`` attributes are optional. A producer that writes them only after a gap
    must still land a fourth-column value in column D — never on top of the swimlane in A."""
    data = (
        f'<row r="2"><c r="A2" t="inlineStr">{_is("Dallas")}</c>'
        f'<c t="inlineStr">{_is("CDR")}</c><c><v>46662</v></c>'
        f'<c t="inlineStr">{_is("Complete")}</c></row>'
        f'<row><c t="inlineStr">{_is("Dallas")}</c><c r="C3"><v>46670</v></c>'
        f'<c t="inlineStr">{_is("In Progress")}</c></row>'
    )
    got = read_xlsx_numbered(_book(data))["List"]
    assert got == [
        (2, ["Dallas", "CDR", "46662", "Complete"]),
        (3, ["Dallas", "", "46670", "In Progress"]),
    ]
    # the whole-twin case: no r= anywhere, rows and columns implied by order
    rless = read_xlsx_numbered(twin_xlsx(TWIN_ROWS, rless=True))["Sheet1"]
    assert [n for n, _c in rless] == list(range(1, len(TWIN_ROWS) + 1))
    assert rless[2] == (3, ["Flight Manifests", "Boots 1", "46565"])


def test_rows_out_of_order_or_an_unreadable_reference_are_refused_by_name() -> None:
    backwards = (
        f'<row r="5"><c r="A5" t="inlineStr">{_is("x")}</c></row>'
        f'<row r="3"><c r="A3" t="inlineStr">{_is("y")}</c></row>'
    )
    with pytest.raises(XlsxError, match="row 3"):
        read_xlsx_numbered(_book(backwards))
    bad_ref = f'<row r="1"><c r="$A$1" t="inlineStr">{_is("x")}</c></row>'
    # R-185 N3 moved this pin: the old words echoed the file's own reference into the toast —
    #   with pytest.raises(XlsxError, match=r"\$A\$1"):
    # — and the refusal now names WHERE in fixed words (default words, the operator's to change)
    with pytest.raises(XlsxError, match=r"^a cell reference that cannot be read is on row 1$"):
        read_xlsx_numbered(_book(bad_ref))


def test_the_plain_reader_is_unchanged_for_its_other_callers() -> None:
    """``read_xlsx`` keeps counting as it always did — the SRA importers read through it and the
    change is the One-Pager's alone (a whole-corpus digest was compared before and after)."""
    data = (
        f'<row r="1"><c r="A1" t="inlineStr">{_is("Lane")}</c></row>'
        f'<row r="5"><c r="A5" t="inlineStr">{_is("Later")}</c></row>'
    )
    assert read_xlsx(_book(data))["List"] == [["Lane"], ["Later"]]
    plain = read_xlsx(twin_xlsx(TWIN_ROWS, omit_blank=True))["Sheet1"]
    numbered = read_xlsx_numbered(twin_xlsx(TWIN_ROWS, omit_blank=True))["Sheet1"]
    assert plain == [cells for _n, cells in numbered]  # same cells, only the numbers differ


@pytest.mark.parametrize("reader", [read_xlsx, read_xlsx_numbered], ids=["plain", "numbered"])
def test_both_readers_share_one_decompression_budget(
    reader: object, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The zip-bomb defense (ADR-0247/0250) covers the numbered reader too: it must read through
    the SAME budgeted helper, not a copy that a monkeypatched cap would miss."""
    blob = _book("", shared=("A" * 5_000,))
    monkeypatch.setattr(xlsx_read, "_MAX_XLSX_DECOMPRESSED_BYTES", 2_000)
    with pytest.raises(XlsxError, match=r"size cap|zip bomb"):
        reader(blob)  # type: ignore[operator]


@pytest.mark.parametrize("reader", [read_xlsx, read_xlsx_numbered], ids=["plain", "numbered"])
def test_both_readers_refuse_a_dtd_bearing_part(reader: object) -> None:
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as zf:
        zf.writestr(
            "xl/workbook.xml",
            '<?xml version="1.0"?><!DOCTYPE workbook [<!ENTITY x "y">]>'
            f'<workbook xmlns="{_MAIN}"><sheets/></workbook>',
        )
    with pytest.raises(XlsxError, match="DTD"):
        reader(buf.getvalue())  # type: ignore[operator]


# ── the DTD guard is the PARSER's, in every encoding it reads (ADR-0552) ───────────────────────
#
# Red first, 2026-12-02, ``main`` @ 78685917: every UTF-16 form of the DTD part was READ — its
# entity became the sheet's name — while both UTF-8 forms were refused; the CDATA and comment
# parts were refused for a keyword that declared nothing; the three unusable encodings escaped
# both readers as a raw ``LookupError`` / ``ValueError`` (which the SRA routes do not catch).

_READERS = pytest.mark.parametrize(
    "reader", [read_xlsx, read_xlsx_numbered], ids=["plain", "numbered"]
)
_REL = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
_ROW = f'<row r="1"><c r="A1" t="inlineStr">{_is("x")}</c></row>'


def _workbook(sheet_name: str, doctype: str = "") -> str:
    """An ``xl/workbook.xml`` body (no XML declaration) naming one sheet, as ``_book`` lays out."""
    return (
        f'{doctype}<workbook xmlns="{_MAIN}" xmlns:r="{_REL}"><sheets>'
        f'<sheet name="{sheet_name}" sheetId="1" r:id="rId1"/></sheets></workbook>'
    )


def _with_part(blob: bytes, name: str, data: bytes) -> bytes:
    """The package ``blob`` with member ``name`` replaced by ``data`` — bytes, as a drop hands
    them (``writestr`` of a ``str`` would re-encode the part as UTF-8)."""
    buf = io.BytesIO()
    with (
        zipfile.ZipFile(io.BytesIO(blob)) as src,
        zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as dst,
    ):
        for member in src.namelist():
            dst.writestr(member, data if member == name else src.read(member))
    return buf.getvalue()


@_READERS
@pytest.mark.parametrize("form", list(FORMS))
def test_a_dtd_part_is_refused_by_name_in_every_encoding_expat_reads(
    reader: Callable[[bytes], object], form: str
) -> None:
    blob = _with_part(
        _book(_ROW), "xl/workbook.xml", FORMS[form](_workbook("&e;", dtd("workbook")))
    )
    with pytest.raises(XlsxError, match=r"^xlsx part with a DTD or entity declaration is rejected"):
        reader(blob)


@_READERS
@pytest.mark.parametrize("form", list(FORMS))
def test_the_same_part_without_a_declaration_is_read_in_every_encoding(
    reader: Callable[[bytes], object], form: str
) -> None:
    """The twin of the refusal: a UTF-16 workbook part is still READ, and reads exactly as its
    UTF-8 form does — the guard refuses a document type, never an encoding."""
    as_utf8 = reader(_with_part(_book(_ROW), "xl/workbook.xml", _workbook("Plain").encode()))
    got = reader(_with_part(_book(_ROW), "xl/workbook.xml", FORMS[form](_workbook("Plain"))))
    assert got == as_utf8
    assert list(got) == ["Plain"]  # type: ignore[call-overload]


@_READERS
@pytest.mark.parametrize("where", ["cdata in a cell", "comment in the workbook"])
def test_a_cdata_section_or_comment_that_only_spells_the_keywords_is_read(
    reader: Callable[[bytes], dict[str, list[object]]], where: str
) -> None:
    if where == "cdata in a cell":
        sheet = (
            f'<row r="1"><c r="A1" t="inlineStr"><is><t><![CDATA[{SPELLED}]]></t></is></c></row>'
        )
        blob = _book(sheet)
        expected = SPELLED
    else:
        commented = _workbook("List").replace("<sheets>", f"<!-- {SPELLED} --><sheets>")
        blob = _with_part(_book(_ROW), "xl/workbook.xml", commented.encode())
        expected = "x"
    (row,) = reader(blob)["List"]
    cells = row[1] if isinstance(row, tuple) else row
    assert cells == [expected]


@pytest.mark.parametrize("form", list(FORMS))
def test_a_billion_laughs_part_is_refused_before_anything_reaches_the_tree_builder(
    form: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The refusal fires at the document type's START, before its first declaration: the
    builder the reader made for the part saw no call at all — no element, no text."""
    built: list[SpyBuilder] = []
    monkeypatch.setattr(ET, "TreeBuilder", spy_on_tree_builders(built))
    part = FORMS[form](f'{laughs_dtd("sst")}<sst xmlns="{_MAIN}"><si><t>&lol9;</t></si></sst>')
    with pytest.raises(XlsxError, match=r"^xlsx part with a DTD or entity declaration is rejected"):
        xlsx_read._parse_xml(part)
    assert len(built) <= 1
    assert [spy.calls for spy in built if spy.calls] == []


@_READERS
@pytest.mark.parametrize("encoding", UNUSABLE_ENCODINGS)
def test_a_part_in_an_encoding_expat_cannot_use_is_refused_by_name(
    reader: Callable[[bytes], object], encoding: str
) -> None:
    """Not a raw ``LookupError`` / ``ValueError``: both SRA import routes catch ``XlsxError``
    alone, so before ADR-0552 a 200-byte workbook declaring one of these was a server error."""
    part = (declaration(encoding) + _workbook("Plain")).encode()
    with pytest.raises(XlsxError, match=r"^malformed xlsx XML part: "):
        reader(_with_part(_book(_ROW), "xl/workbook.xml", part))


def test_mutation_without_the_doctype_hook_a_utf16_dtd_part_is_read_and_expanded(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """The hook IS the guard: with ``_refuse_doctype`` a no-op, the UTF-16 DTD part above is read
    and its entity becomes the sheet's name — so the refusal test goes red by name without it.
    (``monkeypatch`` fails on a missing name, so a renamed hook cannot leave this twin vacuous.)"""
    monkeypatch.setattr(xlsx_read, "_refuse_doctype", lambda *_args: None)
    part = FORMS["utf-16-le with BOM"](_workbook("&e;", dtd("workbook")))
    assert list(read_xlsx(_with_part(_book(_ROW), "xl/workbook.xml", part))) == [EXPANDED]


# ── R-185 F1: one row bound, with or without r= (R12-FIX2) ─────────────────────────────────────


@pytest.mark.parametrize("max_columns", [None, 13], ids=["every column", "the restore door's 13"])
def test_f1_a_row_counted_on_past_excel_s_last_row_is_refused_like_a_named_one(
    max_columns: int | None,
) -> None:
    """A ``<row>`` with no ``r=`` is the previous row plus one (ECMA-376), and that count is held
    to Excel's last row exactly as a given ``r=`` is. Before (R12-RV1 F1, R-185) only a given
    ``r=`` was bounded: rows counted on ran past 1,048,576 — the restore door took a record the
    PowerPoint door refuses, and the workbook export then wrote past Excel's last row."""
    cell = f'<c t="inlineStr">{_is("x")}</c>'
    with pytest.raises(XlsxError) as refused:
        read_xlsx_numbered(_book(f'<row r="1048576">{cell}</row><row>{cell}</row>'), max_columns)
    # R12-RV2 X1 moved this pin: the old words wrote the row two ways in one sentence —
    #   assert str(refused.value) == "a row past Excel's last row (1,048,576) follows row 1048576"
    # — and now write every row number as Excel's last row is (default words, the operator's)
    assert str(refused.value) == "the row after row 1,048,576 is past Excel's last row (1,048,576)"
    # the edge: counted on TO Excel's last row is a row of a sheet, and is read
    edge = read_xlsx_numbered(_book(f'<row r="1048575">{cell}</row><row>{cell}</row>'), max_columns)
    assert [n for n, _cells in edge["List"]] == [1_048_575, 1_048_576]
    # ...and a given r= past it keeps its refusal, in the same words
    with pytest.raises(XlsxError) as named:
        read_xlsx_numbered(_book(f'<row r="1">{cell}</row><row r="1048577">{cell}</row>'))
    # R12-RV2 X1 moved this pin with the one above (the same sentence, the row named first) —
    #   assert str(named.value) == "a row past Excel's last row (1,048,576) follows row 1"
    assert str(named.value) == "the row after row 1 is past Excel's last row (1,048,576)"


# ── R12-RV3 TEETH-2 (R-192): the reader's own cell budget, pinned to the cell ───────────────────


@pytest.mark.parametrize("reader", [read_xlsx, read_xlsx_numbered], ids=["plain", "numbered"])
def test_r2_the_padded_cell_budget_is_20_000_000_and_a_sheet_over_it_by_one_cell_is_refused(
    reader: Callable[[bytes], object], monkeypatch: pytest.MonkeyPatch
) -> None:
    """A workbook of exactly the budget's cells is read and one cell more is refused — at BOTH
    readers' comparison, and the budget itself is the typed 20,000,000 (not 20,000,001: the
    mutant ``+ 1`` on either line passed 150 tests). The budget is judged by the cells a row is
    PADDED to (its last cell's column + 1), summed over the rows; the real budget would need a
    20-million-cell workbook, so the comparison runs under a budget of 6 and the constant is
    read as it stands."""
    assert xlsx_read.MAX_PADDED_CELLS == 20_000_000
    assert xlsx_read._MAX_PADDED_CELLS == 20_000_000
    monkeypatch.setattr(xlsx_read, "_MAX_PADDED_CELLS", 6)

    def row(number: int, width: int) -> str:
        cells = "".join(
            f'<c r="{"ABCDEFG"[i]}{number}" t="inlineStr">{_is("x")}</c>' for i in range(width)
        )
        return f'<row r="{number}">{cells}</row>'

    at_budget = _book(row(1, 2) + row(2, 2) + row(3, 2))  # 6 padded cells: AT the budget
    assert reader(at_budget)["List"]  # type: ignore[index]
    with pytest.raises(XlsxError) as refused:
        reader(_book(row(1, 2) + row(2, 2) + row(3, 2) + row(4, 1)))  # 7: one cell over
    assert str(refused.value) == "sheet is too large to read (cell budget exceeded)"


# ── R-185 N3: a refusal's words are fixed — never the file's text (R12-FIX2) ───────────────────

#: A string no reader would write; each case below puts it where the old words echoed it.
_SENTINEL = "ZZSENTINEL"


def _encoded_book(encoding: str) -> bytes:
    part = (declaration(encoding) + _workbook("Plain")).encode()
    return _with_part(
        _book(f'<row r="1"><c r="A1" t="inlineStr">{_is("x")}</c></row>'), "xl/workbook.xml", part
    )


_ECHOES = {
    # (the workbook, the fixed words it is refused in)
    "a row number that is a word": (
        lambda: _book(
            f'<row r="2"><c t="inlineStr">{_is("a")}</c></row>'
            f'<row r="{_SENTINEL}"><c t="inlineStr">{_is("b")}</c></row>'
        ),
        # R12-RV2 X1 moved this pin (same refusal, the row named first) —
        #   "a row number that cannot be read follows row 2",
        "the row after row 2 has a row number that cannot be read",
    ),
    "a row number past the last row": (
        lambda: _book(f'<row r="98765432101"><c t="inlineStr">{_is("a")}</c></row>'),
        # R12-RV2 X1 moved this pin: a sheet has no row 0, and the old words named it —
        #   "a row past Excel's last row (1,048,576) follows row 0",
        "the sheet's first row is past Excel's last row (1,048,576)",
    ),
    "a cell reference that cannot be read": (
        lambda: _book(
            f'<row r="3"><c r="{_SENTINEL.lower()}-1" t="inlineStr">{_is("a")}</c></row>'
        ),
        "a cell reference that cannot be read is on row 3",
    ),
    "a cell reference of more than three letters": (
        lambda: _book(f'<row r="1"><c r="{_SENTINEL}1" t="inlineStr">{_is("a")}</c></row>'),
        "a cell reference is past Excel's last column (XFD)",
    ),
    "a cell reference of three letters past XFD": (
        lambda: _book(f'<row r="1"><c r="ZZZ98765432101" t="inlineStr">{_is("a")}</c></row>'),
        "a cell reference is past Excel's last column (XFD)",
    ),
    "a part declaring an encoding no codec has": (
        lambda: _encoded_book(_SENTINEL),
        "malformed xlsx XML part: it declares an encoding this reader cannot use",
    ),
    "a part declaring a codec that is no text encoding": (
        lambda: _encoded_book("rot13"),
        "malformed xlsx XML part: it declares an encoding this reader cannot use",
    ),
}


@pytest.mark.parametrize("case", list(_ECHOES))
def test_n3_a_refusal_is_said_in_fixed_words_never_the_file_s_text(case: str) -> None:
    """The restore toast, the list slot and the risks slot each show ``Could not read that file:
    <these words>`` (R12-RV1 N3, R-185): before, each case here put the file's own string in them
    (``r='ZZSENTINEL'``, ``'ZZSENTINEL1'``, ``unknown encoding: ZZSENTINEL``, ``'rot13' is not a
    text encoding``, ``r='98765432101'``). A row number the reader COUNTED may stay."""
    build, words = _ECHOES[case]
    with pytest.raises(XlsxError) as refused:
        read_xlsx_numbered(build())
    said = str(refused.value)
    assert said == words
    for echoed in (_SENTINEL, _SENTINEL.lower(), "rot13", "98765432101"):
        assert echoed not in said, echoed


def test_n3_the_plain_reader_names_no_cell_reference_either() -> None:
    """``read_xlsx`` (the SRA importers' reader) shares ``_col_index``, and its routes show the
    same ``Could not read that file: …``."""
    with pytest.raises(XlsxError) as refused:
        read_xlsx(_book(f'<row r="1"><c r="{_SENTINEL}1" t="inlineStr">{_is("a")}</c></row>'))
    assert str(refused.value) == "a cell reference is past Excel's last column (XFD)"


# ── R12-RV2 X1: the row words name no row 0, call no read number unreadable, write one format ───

_C = f'<c t="inlineStr">{_is("x")}</c>'

#: (the sheet's rows, the fixed words) — every row-placing refusal of ``_row_number`` and
#: ``_ref_column``, at the sheet's first row and after a row of four or more digits.
_X1 = {
    "a first row whose number cannot be read": (
        f'<row r="Q">{_C}</row>',
        "the sheet's first row has a row number that cannot be read",
    ),
    "a row number that cannot be read after row 12,345": (
        f'<row r="12345">{_C}</row><row r="Q">{_C}</row>',
        "the row after row 12,345 has a row number that cannot be read",
    ),
    "a first row past Excel's last row": (
        f'<row r="1048577">{_C}</row>',
        "the sheet's first row is past Excel's last row (1,048,576)",
    ),
    "a first row numbered 0": (
        f'<row r="0">{_C}</row>',
        "the sheet's first row is numbered 0, and Excel's rows start at 1",
    ),
    "a row numbered 000 after row 2,000": (
        f'<row r="2000">{_C}</row><row r="000">{_C}</row>',
        "the row after row 2,000 is numbered 0, and Excel's rows start at 1",
    ),
    "rows out of order past 1,000": (
        f'<row r="12000">{_C}</row><row r="5000">{_C}</row>',
        "rows out of order: row 5,000 follows row 12,000",
    ),
    # R12-V2 T-E (R-189): a REPEATED row number — every out-of-order witness ran backwards, so
    # ``number < previous`` (X7: a row read twice) passed every test of the reader
    "a row number repeated past 1,000": (
        f'<row r="7000">{_C}</row><row r="7000">{_C}</row>',
        "rows out of order: row 7,000 follows row 7,000",
    ),
    "a row with no r= after a row, then that row's number again": (
        f'<row r="7">{_C}</row><row>{_C}</row><row r="8">{_C}</row>',
        "rows out of order: row 8 follows row 8",
    ),
    "a cell reference that cannot be read on row 70,000": (
        f'<row r="70000"><c r="a-1" t="inlineStr">{_is("x")}</c></row>',
        "a cell reference that cannot be read is on row 70,000",
    ),
}


@pytest.mark.parametrize("case", list(_X1))
def test_x1_the_row_words_name_no_row_0_and_write_one_number_format(case: str) -> None:
    """R12-RV2 X1: the old words said "follows row 0" of a sheet's first row (a sheet has no row
    0), called a row numbered 0 — a number the reader READ — one that "cannot be read", and wrote
    "row 1048576" beside "(1,048,576)". Each refusal now names the first row as the first row,
    says 0 is 0, and writes every number as Excel's last row is. Default words, the operator's."""
    rows, words = _X1[case]
    with pytest.raises(XlsxError) as refused:
        read_xlsx_numbered(_book(rows), 13)
    said = str(refused.value)
    assert said == words
    assert not re.search(r"\brow 0\b", said), said
    assert not re.search(r"\d{4}", said), said
    if "numbered 0" in said:
        assert "cannot be read" not in said, said
