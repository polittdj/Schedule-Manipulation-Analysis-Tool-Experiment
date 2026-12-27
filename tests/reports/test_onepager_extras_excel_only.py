"""LODESTAR 2.7, build 2, item 10 — an added field goes to the EXCEL export only.

The operator (NEXT-BUILD-REQUEST.md, 2026-12-18): "I want to be able to add fields to the export
file in Excel but not have them show in PowerPoint or .pdf exports." Until 2.7 a selected extra
field's value followed each bar's label on the slide — the PowerPoint, the PDF and the page's
preview, which paint ONE layout. Now no painted byte carries it: not a slide's text (``a:t``), a
shape's alt text (``descr``), the speaker notes, nor a PDF page's content stream. It stays where
it was: the Excel export's items table (a column per field, headed by its label), the DATA drawer,
and the slide's RECORD inside every carrier — the PowerPoint's custom XML part and the PDF's
attachment — so a restore still gives the fields back (record format 4 is unchanged).

The LAW 1 half is kept beside it: a field NOT selected reaches no byte of any of the three exports,
record and workbook included.

Seen red first: on the tree before item 10 (``abc21c37``) the selected value stood in
``ppt/slides/slide1.xml`` and in a PDF page stream on both slides (4 ids red), and in the preview's
layout (2 ids red); the Excel and the unselected ids pass there too (the pins of what stays).
"""

from __future__ import annotations

import io
import json
import re
import zipfile
import zlib

import pytest

from reports.test_session_payload_schedule import (
    FLAG,
    LANE,
    PHASE,
    TODAY,
    Session,
    _at,
    _doc,
    _export,
    _layers,
    _mspdi,
    _spellings,
    _task,
    _where,
)
from schedule_forensics.reports import onepager as op
from schedule_forensics.reports import onepager_compare as oc
from schedule_forensics.reports import schedule_read as sr
from schedule_forensics.reports.xlsx_read import read_xlsx_numbered
from schedule_forensics.web import lodestar_schedule as ls
from schedule_forensics.web.onepager import onepager_deck
from schedule_forensics.web.onepager_compare import onepager_compare_deck

#: The selected field's values: one sentinel per task, so a hit names its task.
SEL = "ZQXSELECTED"
SELECTED = sr.FieldMapping(lane=LANE, include=FLAG, extras=(PHASE,))
UNSELECTED = sr.FieldMapping(lane=LANE, include=FLAG)


def _plan() -> bytes:
    """Two activities and a milestone, each carrying its own Phase (Text2) sentinel."""
    return _mspdi(
        _task(1, _at(2), _at(6, 17), name="Design", phase=f"{SEL}1")
        + _task(2, _at(9), _at(13, 17), name="Build", phase=f"{SEL}2")
        + _task(
            3,
            _at(16, 17),
            _at(16, 17),
            "<Milestone>1</Milestone>",
            name="Ship",
            lane="Lane B",
            phase=f"{SEL}3",
        )
    )


def _session(slide: str, mapping: sr.FieldMapping) -> Session:
    data = _plan()
    if slide == "timeline":
        return Session(onepager=_doc(data, mapping), onepager_title="T", onepager_today=TODAY)
    prior = ls.adopt(_doc(data, mapping, "prior.xml"), None)
    current = ls.adopt(_doc(data, mapping, "current.xml"), prior)
    return Session(
        onepager_prior=prior,
        onepager_current=current,
        onepager_compare_title="P",
        onepager_today=TODAY,
    )


def _sentinels() -> list[str]:
    return [f"{SEL}{n}" for n in (1, 2, 3)]


def _pdf_objects(data: bytes) -> list[tuple[bytes, bytes]]:
    """``(dictionary, stream)`` of every PDF object that has a stream — the stream inflated where
    it is Flate-coded — each object read between its own ``obj`` and ``endobj``."""
    out = []
    for chunk in data.split(b"endobj"):
        found = re.search(rb"\d+ 0 obj\s*(<<.*?)stream\r?\n(.*?)\r?\nendstream", chunk, re.S)
        if found is None:
            continue
        try:
            out.append((found.group(1), zlib.decompress(found.group(2))))
        except zlib.error:
            out.append((found.group(1), found.group(2)))
    return out


@pytest.mark.parametrize("slide", ["timeline", "compare"])
def test_a_selected_extra_reaches_no_painted_byte_of_the_powerpoint(slide: str) -> None:
    """Every ZIP member that holds a selected value is the custom XML part (the record): no slide
    (its ``a:t`` text and its shapes' ``descr`` alt text), no speaker notes, no other part. The
    record DOES hold each value — the grep can see one where it is."""
    data = _export(_session(slide, SELECTED), slide, "pptx")
    with zipfile.ZipFile(io.BytesIO(data)) as zf:
        slides = [n for n in zf.namelist() if n.startswith("ppt/slides/slide")]
    assert slides
    for value in _sentinels():
        held = {w for w in _where(data, value) if w.startswith("zip:")}
        assert held == {"zip:customXml/item1.xml"}, (value, held)


@pytest.mark.parametrize("slide", ["timeline", "compare"])
def test_a_selected_extra_reaches_no_painted_byte_of_the_pdf(slide: str) -> None:
    """Every PDF stream (as written and inflated) that holds a selected value is the record's
    EmbeddedFile: no page's content stream. The attachment DOES hold each value."""
    data = _export(_session(slide, SELECTED), slide, "pdf")
    objects = _pdf_objects(data)
    pages = [body for head, body in objects if b"/Type /EmbeddedFile " not in head]
    records = [body for head, body in objects if b"/Type /EmbeddedFile " in head]
    assert pages and len(records) == 1
    record = json.loads(records[0])
    assert record
    for value in _sentinels():
        forms = _spellings(value)
        assert not any(f in body for body in pages for f in forms), value
        assert any(f in records[0] for f in forms), value


@pytest.mark.parametrize("slide", ["timeline", "compare"])
def test_a_selected_extra_is_a_column_of_the_excel_items_table(slide: str) -> None:
    """The Excel export's items table carries the field as a column headed by its label, each
    task's value on its own row (Compare: the CURRENT side's column)."""
    data = _export(_session(slide, SELECTED), slide, "xlsx")
    sheets = read_xlsx_numbered(data, max_columns=40)
    want = "One-Pager items" if slide == "timeline" else "Compared items"
    (name,) = [n for n in sheets if n.startswith(want)]
    rows = [list(cells) for _n, cells in sheets[name]]
    head = rows[0]
    heading = "Phase (Text2)" if slide == "timeline" else "Current Phase (Text2)"
    assert heading in head, head
    col, item = head.index(heading), head.index("Item")
    got = {row[item]: row[col] for row in rows[1:] if len(row) > col}
    assert got == {"Design": f"{SEL}1", "Build": f"{SEL}2", "Ship": f"{SEL}3"}


@pytest.mark.parametrize("slide", ["timeline", "compare"])
def test_a_selected_extra_reaches_no_label_of_the_preview(slide: str) -> None:
    """The page's preview paints the layout the exports paint: no placed item's label, lines or
    name — nor anything else of the deck's JSON — carries a selected value."""
    st = _session(slide, SELECTED)
    deck = (
        onepager_deck(st, TODAY, TODAY)
        if slide == "timeline"
        else onepager_compare_deck(st, TODAY, TODAY)
    )
    assert deck is not None and deck.pages
    for page in deck.pages:
        assert page.items
        shown = op.layout_json(page) if slide == "timeline" else oc.compare_layout_json(page)
        text = json.dumps(shown, default=str)
        for value in _sentinels():
            assert value not in text, value


@pytest.mark.parametrize("kind", ["pptx", "pdf", "xlsx"])
@pytest.mark.parametrize("slide", ["timeline", "compare"])
def test_an_unselected_field_reaches_no_byte_of_any_export(slide: str, kind: str) -> None:
    """LAW 1, kept: the same file with Phase NOT selected — no layer of any export holds a value
    of it, the record and the workbook included."""
    data = _export(_session(slide, UNSELECTED), slide, kind)
    for value in _sentinels():
        forms = _spellings(value)
        assert {name for name, layer in _layers(data) if any(f in layer for f in forms)} == set()
