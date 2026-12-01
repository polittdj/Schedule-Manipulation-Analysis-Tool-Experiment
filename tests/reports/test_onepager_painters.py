"""The two exporters paint what the layout says — and never need their backstop (ADR-0545).

``reports/pptx.py`` and ``reports/pdf.py`` paint the same :class:`Layout` the browser paints.
ADR-0545 gave that layout new things to say — the title and the subtitle as FITTED (size and
lines), a swimlane name on as many lines as it needs, a label on rows of its own (``lines``),
the spans where the data-date line would cross a label (``today_gaps``), the rows a slide could
not hold (``left_off``), a row's Unique ID and what a renamed task was called — and this module
reads the bytes each exporter wrote to see that it says them:

* the deck's Title / Subtitle / Lane name / Label shapes carry the layout's lines as
  paragraphs, in boxes that are the layout's cells and tall enough to keep the text centred;
* the PDF's blocks carry the same lines on the layout's baselines;
* the red line is drawn BETWEEN the gaps, in both;
* a risk's impact follows its label on the Compare slide whichever field carries it;
* the read-me names the status column the lists used and promises no variance run;
* the footer's source line is fitted beside the read-me, never run under it;
* rows left off are named in the deck's speaker notes and on a page after the PDF's slide —
  and a slide that leaves nothing off is the package / the one-page file it always was;
* a deck's item records carry the Unique ID (and, on Compare, the prior name and swimlane) —
  and none of the three keys for a list without the column.

And the PDF's ``Tz`` squeeze — its backstop — is needed by NO slide of the seeded population,
exported the way the program exports it: the layout sizes every cell for the PDF's faces. Each
load-bearing check has a ``test_mutation_*`` twin (in memory) that goes red by name.

The measured proofs (poppler's boxes of the PDF, LibreOffice's render of the deck) are in
``test_onepager_painters_render.py``; the three browser painters in the two
``*_page_space_browser.py`` modules.
"""

from __future__ import annotations

import datetime as dt
import io
import json
import re
import xml.etree.ElementTree as ET
import zipfile
import zlib
from collections import Counter
from dataclasses import replace
from functools import cache
from typing import Any

import pytest

from reports import page_space_painters as painters
from reports import page_space_population as pop
from schedule_forensics.reports import onepager as op
from schedule_forensics.reports import onepager_compare as oc
from schedule_forensics.reports import onepager_metrics as om
from schedule_forensics.reports import pdf as pdf_mod
from schedule_forensics.reports import pptx as pp
from schedule_forensics.reports.pdf import render_onepager_compare_pdf, render_onepager_pdf
from schedule_forensics.reports.pptx import render_onepager_compare_pptx, render_onepager_pptx
from schedule_forensics.web import onepager_actions as actions
from web.onepager_twin import twin_xlsx

_P = "{http://schemas.openxmlformats.org/presentationml/2006/main}"
_A = "{http://schemas.openxmlformats.org/drawingml/2006/main}"
_R = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}"
EMU = 12700
MARKING = "CUI"
GENERATOR = "LODESTAR 2.2.0"
SOURCE = "Source: probe.xlsx"
#: Subjects by their place in the seeded population: ``(Compare pair, Timeline list)``.
SUBJECTS = {"operator": (0, 0), "long-lanes": (2, 2), "dense": (5, 5), "wrapped": (51, 33)}
#: Slides that leave rows off (capacity): a Timeline list and a Compare pair.
LEFT_OFF = {"timeline": 6, "compare": 68}


@cache
def _lay(kind: str, index: int) -> Any:
    cases = pop.compare_cases() if kind == "compare" else pop.timeline_cases()
    return pop.build(cases[index])[0]


def _subject(kind: str, name: str) -> Any:
    return _lay(kind, SUBJECTS[name][0 if kind == "compare" else 1])


def _deck(lay: Any, **kw: Any) -> bytes:
    render = (
        render_onepager_compare_pptx if isinstance(lay, oc.CompareLayout) else render_onepager_pptx
    )
    return render(lay, marking=MARKING, source=kw.pop("source", SOURCE), **kw)


def _pdf(lay: Any, **kw: Any) -> bytes:
    render = (
        render_onepager_compare_pdf if isinstance(lay, oc.CompareLayout) else render_onepager_pdf
    )
    return render(lay, marking=MARKING, source=kw.pop("source", SOURCE), **kw)


# ── reading a deck ────────────────────────────────────────────────────────────────────────────


def _slide(data: bytes) -> ET.Element:
    with zipfile.ZipFile(io.BytesIO(data)) as zf:
        return ET.fromstring(zf.read("ppt/slides/slide1.xml"))


def _name(el: ET.Element) -> str:
    c = el.find(f".//{_P}cNvPr")
    return c.get("name", "") if c is not None else ""


def _named(data: bytes, name: str) -> list[ET.Element]:
    """Every shape or connector named ``name``, wherever it sits in the tree."""
    return [
        el
        for el in _slide(data).iter()
        if el.tag in (f"{_P}sp", f"{_P}cxnSp") and _name(el) == name
    ]


def _one(data: bytes, name: str) -> ET.Element:
    got = _named(data, name)
    assert len(got) == 1, (name, len(got))
    return got[0]


def _paras(el: ET.Element) -> list[str]:
    return ["".join(t.text or "" for t in p.iter(f"{_A}t")) for p in el.iter(f"{_A}p")]


def _box(el: ET.Element) -> tuple[float, float, float, float]:
    """A shape's ``(x, y, width, height)`` in points."""
    off, ext = el.find(f".//{_A}xfrm/{_A}off"), el.find(f".//{_A}xfrm/{_A}ext")
    assert off is not None and ext is not None
    return (
        int(off.get("x", 0)) / EMU,
        int(off.get("y", 0)) / EMU,
        int(ext.get("cx", 0)) / EMU,
        int(ext.get("cy", 0)) / EMU,
    )


def _sizes(el: ET.Element) -> set[float]:
    return {int(r.get("sz", "0")) / 100 for r in el.iter(f"{_A}rPr")}


def _size(el: ET.Element) -> float:
    """The ONE size every run of a text box is set at."""
    (size,) = _sizes(el)
    return size


def _pt(value: float, tol: float = 0.002) -> Any:
    """A length read back out of a file: a deck rounds to the EMU (1/12700 pt) and its sizes
    to a hundredth of a point, a content stream to three decimals."""
    return pytest.approx(value, abs=tol)


def _first_centre(el: ET.Element, lines: int, pt: float) -> float:
    """The centre line of a text box's FIRST line: the box is centred on its block, and its
    lines are the layout's 1.2 em apart."""
    _x, y, _w, h = _box(el)
    return y + h / 2 - (lines - 1) * 1.2 * pt / 2


# ── reading a PDF ─────────────────────────────────────────────────────────────────────────────


def _stream(data: bytes, obj: int = 4) -> bytes:
    """An object's content stream, inflated by the test — not by the module under test."""
    m = re.search(rb"\n%d 0 obj\n<< /Filter /FlateDecode /Length (\d+) >>\nstream\n" % obj, data)
    assert m, f"object {obj} is not a content stream where the writer says it puts one"
    return zlib.decompress(data[m.end() : m.end() + int(m.group(1))])


def _unlit(raw: bytes) -> str:
    """A PDF literal string's bytes as text: the escapes undone, WinAnsi decoded."""
    out = bytearray()
    i = 0
    while i < len(raw):
        if raw[i : i + 1] == b"\\":
            if raw[i + 1 : i + 4].isdigit():
                out.append(int(raw[i + 1 : i + 4], 8))
                i += 4
                continue
            out += raw[i + 1 : i + 2]
            i += 2
            continue
        out += raw[i : i + 1]
        i += 1
    return out.decode("cp1252")


_SHOW = re.compile(rb"\(((?:[^()\\]|\\.)*)\) Tj")
_PLACE = re.compile(rb"BT ([\d.]+) Tz 1 0 0 1 ([\d.\-]+) ([\d.\-]+) Tm")
_FONT = re.compile(rb"/F[123] ([\d.]+) Tf")


def _blocks(stream: bytes, name: str) -> list[list[tuple[str, float, float, float, bool]]]:
    """Every block the page painted under the mark ``% name``: its filled lines, each as
    ``(text, x, baseline in slide points, size, squeezed)``. A haloed line is painted twice
    (stroke, then fill): the stroke pass — ``1 Tr`` — is not a second line."""
    out = []
    chunks = stream.split(b"\n% ")
    for chunk in chunks:
        head, _, body = chunk.partition(b"\n")
        if head.removeprefix(b"% ").decode("utf-8", "replace") != name:
            continue
        lines = []
        for line in body.split(b"\n"):
            if b" Tj" not in line or b" 1 Tr " in line:
                continue
            place, font = _PLACE.search(line), _FONT.search(line)
            assert place is not None and font is not None, line[:80]
            text = "".join(_unlit(m) for m in _SHOW.findall(line))
            lines.append(
                (
                    text,
                    float(place.group(2)),
                    540.0 - float(place.group(3)),
                    float(font.group(1)),
                    line.endswith(b"% squeezed"),
                )
            )
        out.append(lines)
    return out


def _block(stream: bytes, name: str) -> list[tuple[str, float, float, float, bool]]:
    got = _blocks(stream, name)
    assert len(got) == 1, (name, len(got))
    return got[0]


# ── the title and the subtitle, as fitted ─────────────────────────────────────────────────────


def test_the_subjects_say_what_this_module_needs_them_to() -> None:
    """Pinned, so no test below passes on a slide that stopped exercising its branch."""
    dense = _subject("compare", "dense")
    assert len(dense.title_lines) == 2 and dense.title_pt < 15
    long_lanes = _subject("compare", "long-lanes")
    assert long_lanes.lane_col_x1 > 108 and max(len(ln.lines) for ln in long_lanes.lanes) >= 3
    for kind in ("compare", "timeline"):
        wrapped = _subject(kind, "wrapped")
        assert max(len(p.lines) for p in wrapped.items) == 2
        assert sum(1 for p in wrapped.items if p.inside) + 1 <= len(wrapped.items)
        assert _lay(kind, LEFT_OFF[kind]).left_off
    assert all(_subject("compare", s).today_gaps for s in SUBJECTS)


@pytest.mark.parametrize("kind", ["compare", "timeline"])
@pytest.mark.parametrize("subject", ["dense", "operator"])
def test_the_deck_sets_the_title_and_the_subtitle_as_the_layout_fitted_them(
    kind: str, subject: str
) -> None:
    lay = _subject(kind, subject)
    data = _deck(lay)
    right = lay.summary_x1 if kind == "compare" else lay.x1
    for name, lines, pt, y0 in (
        ("Title", lay.title_lines, lay.title_pt * 16 / 15, lay.title_y),
        ("Subtitle", lay.subtitle_lines, lay.sub_pt * 7.5 / 6.2, lay.sub_y),
    ):
        el = _one(data, name)
        assert _paras(el) == lines and " ".join(lines) == (
            lay.title if name == "Title" else lay.subtitle
        )
        assert _size(el) == _pt(pt, 0.006)
        x, _y, w, h = _box(el)
        # the box is the header's whole width (it was 760 pt), its lines at the layout's pitch
        assert (x, w) == (_pt(lay.lane_col_x0), _pt(right - lay.lane_col_x0))
        assert h == _pt(len(lines) * 1.2 * pt, 0.01)
        # line j's baseline is the layout's: y0 + j * 1.2 * size (a centred run sits 0.35 em low)
        assert _first_centre(el, len(lines), pt) + 0.35 * pt == _pt(y0, 0.01)


@pytest.mark.parametrize("kind", ["compare", "timeline"])
@pytest.mark.parametrize("subject", ["dense", "operator"])
def test_the_pdf_sets_the_title_and_the_subtitle_as_the_layout_fitted_them(
    kind: str, subject: str
) -> None:
    lay = _subject(kind, subject)
    stream = _stream(_pdf(lay))
    for name, lines, pt, y0 in (
        ("Title", lay.title_lines, lay.title_pt * 16 / 15, lay.title_y),
        ("Subtitle", lay.subtitle_lines, lay.sub_pt * 7.5 / 6.2, lay.sub_y),
    ):
        got = _block(stream, name)
        assert [text for text, *_rest in got] == [_as_pdf(line) for line in lines]
        for j, (_text, x, baseline, size, squeezed) in enumerate(got):
            assert not squeezed
            assert size == _pt(pt) and x == _pt(lay.lane_col_x0)
            # the PDF sets a baseline 0.36 em under its line's centre, the layout says 0.35
            assert baseline == _pt(y0 + j * 1.2 * pt + 0.01 * pt, 0.01)


def _as_pdf(text: str) -> str:
    """A string as the PDF's WinAnsi pieces read back: a Symbol glyph (an arrow, a real minus)
    is shown from the Symbol face by its own code, which this reader decodes as cp1252."""
    return "".join(
        bytes([pdf_mod._SYMBOL_CODES[ch]]).decode("cp1252") if ch in pdf_mod._SYMBOL_CODES else ch
        for ch in text
    )


# ── swimlane names: every line, in the name's cell ────────────────────────────────────────────


@pytest.mark.parametrize("kind", ["compare", "timeline"])
def test_both_exporters_set_every_line_of_every_swimlane_name_in_its_cell(kind: str) -> None:
    lay = _subject(kind, "long-lanes")
    data, stream = _deck(lay), _stream(_pdf(lay))
    cell = lay.lane_col_x1 - lay.lane_col_x0 - 8
    for lane in lay.lanes:
        el = _one(data, f"Lane name: {lane.name}")
        assert _paras(el) == lane.lines and " ".join(lane.lines) == lane.name
        x, y, w, h = _box(el)
        assert (x, w) == (_pt(lay.lane_col_x0 + 7), _pt(cell))
        # centred on the band — the band itself, which holds the name's lines at their pitch
        assert (y, h) == (_pt(lane.y0), _pt(lane.y1 - lane.y0))
        assert h >= len(lane.lines) * 1.2 * lane.name_pt - 1e-6
        got = _block(stream, f"Lane name: {lane.name}")
        assert [t for t, *_r in got] == lane.lines and not any(sq for *_r, sq in got)
        top = (lane.y0 + lane.y1) / 2 - (len(lane.lines) - 1) * 1.2 * lane.name_pt / 2
        for j, (_t, px, baseline, size, _sq) in enumerate(got):
            assert (px, size) == (
                _pt(lay.lane_col_x0 + 7),
                _pt(lane.name_pt),
            )
            assert baseline == _pt(top + (j * 1.2 + 0.36) * lane.name_pt)
            # ... and the line is inside the name's cell, in the PDF's own bold face
            assert pdf_mod.text_width(lane.lines[j], lane.name_pt, True) <= cell + 1e-6


def test_mutation_an_exporter_that_cuts_a_swimlane_name_to_two_lines_is_named(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """MUTATION: both exporters write a swimlane name as it was set before ADR-0545 — two lines
    at most, the second cut with an ellipsis. (The exporters themselves always wrote the lines
    they were given, so the check above passed before this stage too: this is its teeth.) The
    SAME check names the first swimlane whose name takes more than two lines."""
    lay = _subject("compare", "long-lanes")
    long = next(ln for ln in lay.lanes if len(ln.lines) > 2)

    def cut(real: Any) -> Any:
        def text(
            self: Any, x: Any, y: Any, w: Any, h: Any, lines: Any, *rest: Any, **kw: Any
        ) -> None:
            if str(kw.get("name", "")).startswith("Lane name: ") and len(lines) > 2:
                lines = [lines[0], lines[1][:-1] + "\u2026"]
            real(self, x, y, w, h, lines, *rest, **kw)

        return text

    monkeypatch.setattr(pp._Slide, "text", cut(pp._Slide.text))
    monkeypatch.setattr(pdf_mod._Page, "text", cut(pdf_mod._Page.text))
    with pytest.raises(AssertionError) as caught:
        test_both_exporters_set_every_line_of_every_swimlane_name_in_its_cell("compare")
    assert long.lines[2] in str(caught.value) and "\u2026" in str(caught.value)
    assert _paras(_one(_deck(lay), f"Lane name: {long.name}"))[1].endswith("\u2026")
    assert _block(_stream(_pdf(lay)), f"Lane name: {long.name}")[1][0].endswith("\u2026")


# ── item labels: one run, or the layout's own rows ────────────────────────────────────────────


@pytest.mark.parametrize("kind", ["compare", "timeline"])
def test_both_exporters_paint_a_wrapped_label_line_by_line_under_its_shape(kind: str) -> None:
    lay = _subject(kind, "wrapped")
    data, stream = _deck(lay), _stream(_pdf(lay))
    names = Counter(p.name for p in lay.items)
    seen = 0
    for p in lay.items:
        if names[p.name] != 1:
            continue
        lines = list(p.lines) or [p.label]
        own = bool(p.lines)
        seen += own
        el = _one(data, f"Label: {p.name}")
        assert _paras(el) == lines
        x, _y, w, _h = _box(el)
        assert w == _pt(p.label_w)  # the box IS the width the layout reserved
        first = p.y if p.label_y is None else p.label_y
        assert _first_centre(el, len(lines), lay.label_pt) == _pt(first)
        got = _block(stream, f"Label: {p.name}")
        assert [t for t, *_r in got] == lines and not any(sq for *_r, sq in got)
        for j, (_t, _px, baseline, size, _sq) in enumerate(got):
            assert size == _pt(lay.label_pt)
            want = first + (j * 1.2 + 0.36) * lay.label_pt
            assert baseline == _pt(want)
        if own or p.inside or p.label_anchor == "start":
            assert x == _pt(p.label_x) and got[0][1] == _pt(p.label_x)
            assert el.find(f".//{_A}pPr").get("algn") == "l"
        else:  # it runs LEFT of its anchor: its box ends there (short of a tag)
            tag = getattr(p, "badge_w", 0.0) + 2 if getattr(p, "badge", "") else 0.0
            assert x + w == _pt(p.label_x - tag) and el.find(f".//{_A}pPr").get("algn") == "r"
    assert seen >= 1


def test_mutation_an_exporter_that_paints_the_label_on_the_shapes_row_is_named(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """MUTATION: ``label_block`` as both exporters placed a label before — one run of ``label``
    on the item's own row, whatever ``lines`` / ``label_y`` say. The same checks name the
    wrapped label: one paragraph where the layout has two lines, on the wrong row."""
    lay = _subject("timeline", "wrapped")
    wrapped = next(p for p in lay.items if len(p.lines) == 2)

    def old(layout: Any, p: Any) -> Any:
        y = p.y - layout.row_h / 2
        return [p.label], "l", p.label_x, y, p.label_w, layout.row_h

    monkeypatch.setattr(pp, "label_block", old)
    monkeypatch.setattr(pdf_mod, "label_block", old)
    el = _one(_deck(lay), f"Label: {wrapped.name}")
    assert _paras(el) == [wrapped.label] != list(wrapped.lines)
    assert _first_centre(el, 1, lay.label_pt) == _pt(wrapped.y)
    # RE-DERIVED 2026-12-01 (ADR-0545, the lead's finding): the layout set the first line one
    # row PITCH under the shape (wrapped.y + lay.row_h, 50 pt here); now just under the ink of
    # its row — 25.84 pt: half the 27.2-pt bar, 3 pt, the halo and rise of the 14-pt label. The
    # mutant still paints it on the SHAPE's row, 25.84 pt above where the layout says
    assert wrapped.label_y == _pt(wrapped.y + 25.84) and lay.row_h > 50
    got = _block(_stream(_pdf(lay)), f"Label: {wrapped.name}")
    assert len(got) == 1 and got[0][4], got  # ... and the PDF has to squeeze the one run


# ── the data-date line: drawn between the gaps ────────────────────────────────────────────────


@pytest.mark.parametrize("subject", list(SUBJECTS))
@pytest.mark.parametrize("kind", ["compare", "timeline"])
def test_both_exporters_draw_the_red_line_between_the_layouts_gaps(kind: str, subject: str) -> None:
    lay = _subject(kind, subject)
    spans = painters.drawn_spans(lay)
    assert lay.today_x is not None and len(spans) == len(lay.today_gaps) + 1 >= 2
    data = _deck(lay)
    pieces = [el for el in _named(data, "Data date") if el.tag == f"{_P}cxnSp"]
    deck_spans = [(y, y + h) for _x, y, _w, h in map(_box, pieces)]
    assert painters.spans_problems(deck_spans, lay, tol=0.001) == []
    assert {round(_box(el)[0], 3) for el in pieces} == {round(lay.today_x, 3)}
    # ONE object on the slide: the pieces are the children of one group named "Data date"
    tree = _slide(data).find(f"{_P}cSld/{_P}spTree")
    assert tree is not None
    whole = [el for el in tree if _name(el) == "Data date"]
    assert len(whole) == 1 and whole[0].tag == f"{_P}grpSp"
    assert len([el for el in whole[0] if el.tag == f"{_P}cxnSp"]) == len(spans)
    strokes = re.findall(
        rb"% Data date\nq [^\n]*? ([\d.]+) ([\d.]+) m ([\d.]+) ([\d.]+) l S Q\n", _stream(_pdf(lay))
    )
    pdf_spans = [(540 - float(a), 540 - float(b)) for _x0, a, _x1, b in strokes]
    assert painters.spans_problems(pdf_spans, lay, tol=0.001) == []


def test_mutation_an_exporter_that_draws_the_whole_red_line_is_named(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """MUTATION: ``today_segments`` returns the whole line, as both exporters drew it."""
    lay = _subject("compare", "operator")

    def whole(layout: Any) -> list[tuple[float, float]]:
        return [(layout.year_y0, layout.lanes_y1)]

    monkeypatch.setattr(pp, "today_segments", whole)
    monkeypatch.setattr(pdf_mod, "today_segments", whole)
    want = f"1 piece(s) painted, the layout's gaps leave {len(lay.today_gaps) + 1}"
    pieces = [el for el in _named(_deck(lay), "Data date") if el.tag == f"{_P}cxnSp"]
    assert painters.spans_problems([(y, y + h) for _x, y, _w, h in map(_box, pieces)], lay) == [
        want
    ]
    assert _stream(_pdf(lay)).count(b"% Data date\n") == 1


def test_a_line_with_no_gap_is_one_connector_as_it_always_was() -> None:
    """A layout whose line crosses nothing (``today_gaps`` empty — a hand-built layout): ONE
    top-level connector named ``Data date`` from the year band to the last swimlane, no group."""
    lay = replace(_subject("timeline", "operator"), today_gaps=[])
    tree = _slide(_deck(lay)).find(f"{_P}cSld/{_P}spTree")
    assert tree is not None
    whole = [el for el in tree if _name(el) == "Data date"]
    assert len(whole) == 1 and whole[0].tag == f"{_P}cxnSp"
    _x, y, _w, h = _box(whole[0])
    assert (y, y + h) == (_pt(lay.year_y0), _pt(lay.lanes_y1))


# ── a risk's impact on the Compare slide ──────────────────────────────────────────────────────


def _risk_pair() -> Any:
    case = next(c for c in pop.compare_cases() if c.risks and "many-lanes" not in c.traits)
    lay, _ = pop.build(case)
    risks = [p for p in lay.items if p.kind == "risk" and p.impact]
    assert risks, case.ident
    return lay, risks[0]


def test_the_compare_deck_sets_a_risks_impact_from_either_field() -> None:
    """The layout carries a risk's impact in ``impact`` (and, for now, in ``delta`` too). The
    deck writer read ``delta`` alone; the PDF writer ``impact or delta``. With ``delta`` blank —
    where the Timeline's ``Placed`` already is — the deck must still set the impact."""
    lay, risk = _risk_pair()
    assert risk.delta == risk.impact  # today both carry it
    for blank in ("delta", "impact"):
        items = [replace(p, **{blank: ""}) if p.kind == "risk" else p for p in lay.items]
        one = replace(lay, items=items)
        el = _named(_deck(one), f"Label: {risk.name}")[0]
        assert "".join(_paras(el)).endswith(f" {risk.impact}"), (blank, _paras(el))
        got = _blocks(_stream(_pdf(one)), f"Label: {risk.name}")[0]
        assert got[-1][0].endswith(_as_pdf(f" {risk.impact}"))


# ── the read-me ───────────────────────────────────────────────────────────────────────────────


def _pair(header: tuple[str, ...], rows: list[tuple[object, ...]]) -> Any:
    from schedule_forensics.web.state import SessionState

    st = SessionState()
    sheet = twin_xlsx([header, *rows])
    actions.load_compare(st, "prior", "prior.xlsx", sheet, max_bytes=10**7)
    actions.load_compare(st, "current", "current.xlsx", sheet, max_bytes=10**7)
    return st


_WITH_ID = ("Swimlane Name", "Unique ID", "Task", "Start", "Finish", "Complete")
_NO_ID = ("Swimlane Name", "Task", "Start", "Finish", "Complete")


@pytest.mark.parametrize(
    "header,rows,letter",
    [
        (_WITH_ID, [("Flight", 7, "Review", "3/1/2027", "3/1/2027", "Complete")], "column F"),
        (_NO_ID, [("Flight", "Review", "3/1/2027", "3/1/2027", "Complete")], "column E"),
    ],
)
def test_the_compare_read_me_names_the_status_column_the_lists_used(
    header: tuple[str, ...], rows: list[tuple[object, ...]], letter: str
) -> None:
    """It said ``check = complete (col. D)`` whatever the sheet (column E was the status
    column since ADR-0539, F with a Unique-ID column), and promised a ``(±N cal d)`` run the
    labels no longer carry."""
    st = _pair(header, rows)
    today = dt.date(2027, 1, 1)
    want = (
        "Solid = current (unchanged: once) · ghost = prior · arrow = finish moved · "
        f"check = complete ({letter}) · red line = data date"
    )
    deck = actions.compare_pptx(st, today, MARKING, GENERATOR)
    page = actions.compare_pdf(st, today, MARKING, GENERATOR)
    assert not isinstance(deck, str) and not isinstance(page, str)
    assert _paras(_one(bytes(deck.content), "Read-me")) == [want]
    assert [t for t, *_r in _block(_stream(bytes(page.content)), "Read-me")] == [want]
    for text in (want,):
        assert "cal d" not in text and "col. D" not in text


def test_the_read_me_names_no_column_when_no_list_has_a_status_column() -> None:
    assert pp.compare_read_me("", False) == (
        "Solid = current (unchanged: once) · ghost = prior · arrow = finish moved · "
        "check = complete · red line = data date"
    )
    assert pp.compare_read_me("the status column", True).endswith(
        "check = complete (the status column) · red line = data date"
        " · triangles = risks (colour = probability)"
    )
    # the Timeline's is word for word what it was
    assert pp.timeline_read_me(False) == (
        "Timeline: months and years · bars = activities · diamonds = milestones · "
        "red line = data date"
    )


def test_both_exporters_say_the_same_read_me_on_a_slide_with_a_risk() -> None:
    """The PDF's read-me never gained the risk clause the deck's has had since ADR-0544."""
    lay, _risk = _risk_pair()
    clause = " · triangles = risks (colour = probability)"
    deck = _paras(_one(_deck(lay), "Read-me"))
    page = [t for t, *_r in _block(_stream(_pdf(lay)), "Read-me")]
    assert deck == page and deck[0].endswith(clause)


# ── the legend ────────────────────────────────────────────────────────────────────────────────


@pytest.mark.parametrize("kind", ["compare", "timeline"])
def test_a_legend_entrys_text_sits_on_the_layouts_baseline_in_its_own_cell(kind: str) -> None:
    lay = _subject(kind, "long-lanes")
    data, stream = _deck(lay), _stream(_pdf(lay))
    lp = lay.legend_pt
    assert len({e.y for e in lay.legend}) >= 2  # this legend takes more than one row
    for e in lay.legend:
        el = _named(data, f"Legend text: {e.label}")[0]
        x, y, w, h = _box(el)
        assert (x, w) == (_pt(e.x + 13), _pt(e.w - 13))
        assert y + h / 2 + 0.35 * lp == _pt(e.y)  # it sat ~1 pt high
        _text, px, baseline, size, squeezed = _blocks(stream, f"Legend text: {e.label}")[0][0]
        assert not squeezed and (px, size) == (
            _pt(e.x + 13),
            _pt(lp),
        )
        assert baseline == _pt(e.y + 0.01 * lp)


# ── the footer: the source line beside the read-me ────────────────────────────────────────────

_LONG_SOURCE = (
    "Prior: "
    + "Integrated_Avionics_Verification_" * 3
    + "prior.xlsx · Current: "
    + "Integrated_Avionics_Verification_" * 3
    + "current.xlsx · 87 rows · moves in calendar days · generated 2026-11-30 by "
    + GENERATOR
)


def _footer(data: bytes) -> tuple[list[str], float, tuple[float, float, float, float], float]:
    """A deck's footer: the source's paragraphs, its size, its box, and where the read-me's
    TEXT begins (right-aligned in its box, measured in Helvetica — wider than the deck's face)."""
    src, readme = _one(data, "Source"), _one(data, "Read-me")
    (size,) = _sizes(src)
    rx, _ry, rw, _rh = _box(readme)
    text = _paras(readme)[0]
    return _paras(src), size, _box(src), rx + rw - om.text_width(text, 5.5, om.HELVETICA)


@pytest.mark.parametrize("kind", ["compare", "timeline"])
def test_a_long_source_line_is_fitted_beside_the_read_me_never_under_it(kind: str) -> None:
    lay = _subject(kind, "operator")
    assert om.text_width(_LONG_SOURCE, 5.5, om.HELVETICA) > 700  # it does not fit at 5.5 pt
    lines, size, (x, y, w, h), readme_x0 = _footer(_deck(lay, source=_LONG_SOURCE))
    assert " ".join(lines) == _LONG_SOURCE  # nothing cut
    assert 3.5 <= size < 5.5
    for line in lines:  # every line ends before the read-me begins, in the wider face
        assert x + om.text_width(line, size, om.HELVETICA) <= readme_x0 - 7.99
    assert x + w <= readme_x0 - 7.99
    # between the legend's floor and the bottom marking strip, however many lines it took
    centre = y + h / 2
    top = centre - (len(lines) - 1) * 0.6 * size - 0.45 * size
    bottom = centre + (len(lines) - 1) * 0.6 * size + 0.55 * size
    assert top >= 522.5 and bottom <= 531.0, (lines, size, top, bottom)
    got = _block(_stream(_pdf(lay, source=_LONG_SOURCE)), "Source")
    assert [t for t, *_r in got] == lines and not any(sq for *_r, sq in got)
    assert all(s == _pt(size) for _t, _x, _b, s, _sq in got)


def test_a_short_source_line_is_where_and_what_it_always_was() -> None:
    lay = _subject("timeline", "operator")
    lines, size, (x, y, _w, h), _readme = _footer(_deck(lay))
    assert (lines, size) == ([SOURCE], 5.5)
    assert (x, y, h) == (
        _pt(lay.lane_col_x0),
        _pt(lay.h - 18),
        _pt(8),
    )


def test_mutation_a_source_line_in_its_old_fixed_box_runs_under_the_read_me(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """MUTATION: ``fit_footer`` as the footer was — the whole line at 5.5 pt in 500 pt — and the
    same measure finds the line's end past the read-me's start."""
    monkeypatch.setattr(pp, "fit_footer", lambda source, read_me, width: ([source], 5.5, 500.0))
    lay = _subject("compare", "operator")
    lines, size, (x, _y, _w, _h), readme_x0 = _footer(_deck(lay, source=_LONG_SOURCE))
    assert x + om.text_width(lines[0], size, om.HELVETICA) > readme_x0


# ── rows left off: the deck's notes, the PDF's page after the slide ───────────────────────────

_SIXTEEN = 16


def _parts(data: bytes) -> dict[str, bytes]:
    with zipfile.ZipFile(io.BytesIO(data)) as zf:
        return {n: zf.read(n) for n in zf.namelist()}


def _rel_targets(parts: dict[str, bytes], rels: str) -> dict[str, tuple[str, str]]:
    """``rId -> (kind, the part it resolves to)`` of one relationships part."""
    base = rels.replace("_rels/", "").removesuffix(".rels")
    folder = base.rsplit("/", 1)[0] if "/" in base else ""
    out = {}
    for rel in ET.fromstring(parts[rels]):
        target = rel.get("Target", "")
        path = [*folder.split("/"), *target.split("/")] if folder else target.split("/")
        resolved: list[str] = []
        for piece in path:
            if piece == "..":
                resolved.pop()
            elif piece:
                resolved.append(piece)
        out[rel.get("Id", "")] = (rel.get("Type", "").rsplit("/", 1)[-1], "/".join(resolved))
    return out


@pytest.mark.parametrize("kind", ["timeline", "compare"])
def test_rows_left_off_are_named_in_the_decks_speaker_notes(kind: str) -> None:
    lay = _lay(kind, LEFT_OFF[kind])
    rows = list(lay.left_off)
    assert len(rows) >= 5
    parts = _parts(_deck(lay))
    for part in (
        "ppt/notesSlides/notesSlide1.xml",
        "ppt/notesMasters/notesMaster1.xml",
        "ppt/theme/theme2.xml",
    ):
        ET.fromstring(parts[part])  # well-formed, or this raises
    notes = ET.fromstring(parts["ppt/notesSlides/notesSlide1.xml"])
    said = _paras(notes)
    assert said[1:] == rows  # every row left off, by name, one paragraph each
    assert said[0].startswith(f"{len(rows)} rows are left off this slide")
    # the notes body is a notes placeholder; the page shows the slide's picture above it
    kinds = [ph.get("type") for ph in notes.iter(f"{_P}ph")]
    assert kinds == ["sldImg", "body"]
    # every relationship resolves to a part of the package, and each end names the other
    for rels in [n for n in parts if n.endswith(".rels")]:
        for rid, (_what, target) in _rel_targets(parts, rels).items():
            assert target in parts, (rels, rid, target)
    slide = _rel_targets(parts, "ppt/slides/_rels/slide1.xml.rels")
    assert ("notesSlide", "ppt/notesSlides/notesSlide1.xml") in slide.values()
    back = _rel_targets(parts, "ppt/notesSlides/_rels/notesSlide1.xml.rels")
    assert set(back.values()) == {
        ("notesMaster", "ppt/notesMasters/notesMaster1.xml"),
        ("slide", "ppt/slides/slide1.xml"),
    }
    assert set(_rel_targets(parts, "ppt/notesMasters/_rels/notesMaster1.xml.rels").values()) == {
        ("theme", "ppt/theme/theme2.xml")
    }
    # the presentation lists the notes master, by the relationship that reaches it, in the
    # schema's place — after the slide masters, before the slides
    pres = ET.fromstring(parts["ppt/presentation.xml"])
    order = [child.tag.removeprefix(_P) for child in pres]
    assert order[:3] == ["sldMasterIdLst", "notesMasterIdLst", "sldIdLst"]
    rid = pres.find(f"{_P}notesMasterIdLst/{_P}notesMasterId").get(f"{_R}id")
    pres_rels = _rel_targets(parts, "ppt/_rels/presentation.xml.rels")
    assert pres_rels[rid] == ("notesMaster", "ppt/notesMasters/notesMaster1.xml")
    types = parts["[Content_Types].xml"].decode()
    for part, kind_ in (
        ("/ppt/notesSlides/notesSlide1.xml", "presentationml.notesSlide+xml"),
        ("/ppt/notesMasters/notesMaster1.xml", "presentationml.notesMaster+xml"),
        ("/ppt/theme/theme2.xml", "theme+xml"),
    ):
        assert (
            f'PartName="{part}" ContentType="application/vnd.openxmlformats-officedocument.{kind_}"'
            in types
        )


def test_a_deck_that_carries_its_record_and_its_notes_keeps_both_relationships() -> None:
    lay = _lay("timeline", LEFT_OFF["timeline"])
    payload = json.dumps({"lodestar": {"format": 1}}).encode()
    parts = _parts(_deck(lay, payload=payload, settings={"page": "timeline"}))
    assert len(parts) == _SIXTEEN + 3 + 5
    pres = ET.fromstring(parts["ppt/presentation.xml"])
    rid = pres.find(f"{_P}notesMasterIdLst/{_P}notesMasterId").get(f"{_R}id")
    rels = _rel_targets(parts, "ppt/_rels/presentation.xml.rels")
    assert rels[rid][0] == "notesMaster" and ("customXml", "customXml/item1.xml") in rels.values()
    from schedule_forensics.reports.pptx_read import read_pptx

    got = read_pptx(_deck(lay, payload=payload, settings={"page": "timeline"}))
    assert got.problem == "" and got.payload == payload and len(got.items) == len(lay.items)


@pytest.mark.parametrize("kind", ["timeline", "compare"])
def test_a_slide_that_leaves_nothing_off_is_the_package_and_the_one_page_file_it_was(
    kind: str,
) -> None:
    lay = _subject(kind, "operator")
    assert not lay.left_off
    parts = _parts(_deck(lay))
    assert len(parts) == _SIXTEEN and not [
        n for n in parts if "notes" in n.lower() or "theme2" in n
    ]
    assert b"notesMaster" not in parts["ppt/presentation.xml"]
    assert b"notesSlide" not in parts["ppt/slides/_rels/slide1.xml.rels"]
    page = _pdf(lay)
    assert b"/Type /Pages /Kids [3 0 R] /Count 1 >>" in page
    assert len(re.findall(rb"/Type /Page\b", page)) == 1


@pytest.mark.parametrize("kind", ["timeline", "compare"])
def test_rows_left_off_are_named_on_a_page_after_the_pdfs_slide(kind: str) -> None:
    lay = _lay(kind, LEFT_OFF[kind])
    rows = list(lay.left_off)
    payload = b'{"lodestar": {}}'
    for carried, first in ((None, 9), (payload, 11)):
        data = _pdf(lay, payload=carried)
        assert b"/Type /Pages /Kids [3 0 R %d 0 R] /Count 2 >>" % first in data
        annex = _stream(data, first + 1)
        text = [t for block in _blocks(annex, "Left off: row") for t, *_r in block]
        joined = " ".join(text)
        for n, row in enumerate(rows, start=1):
            assert _as_pdf(f"{n}. {row}") in joined, row
        assert text[0].startswith(f"{len(rows)} rows are left off this slide")
        # Law 1: every page carries the marking, top and bottom
        assert [t for t, *_r in _block(annex, "CUI marking (top)")] == [MARKING]
        assert [t for t, *_r in _block(annex, "CUI marking (bottom)")] == [MARKING]
        assert not any(sq for block in _blocks(annex, "Left off: row") for *_r, sq in block)
        if carried is not None:  # ... and the attachment still reads back
            from schedule_forensics.reports.pdf_read import read_pdf_payload

            assert read_pdf_payload(data) == payload


def test_many_rows_left_off_take_as_many_pages_as_they_need_each_row_once() -> None:
    lay = _lay("compare", LEFT_OFF["compare"])
    # RE-DERIVED 2026-12-01 (ADR-0545, V2's F4): eight copies, not six — this slide leaves 26
    # rows off where it left 35, since its legend gives up the swimlane chips before a row
    rows = [f"{row} #{i}" for i in range(8) for row in lay.left_off]
    assert len(rows) >= 200
    data = _pdf(replace(lay, left_off=rows))
    kids = re.search(rb"/Kids \[([^\]]*)\] /Count (\d+)", data)
    assert kids is not None
    pages = [int(n) for n in re.findall(rb"(\d+) 0 R", kids.group(1))]
    assert len(pages) == int(kids.group(2)) >= 5 and pages[0] == 3
    seen: list[str] = []
    for k, num in enumerate(pages[1:], start=1):
        stream = _stream(data, num + 1)
        head = _block(stream, "Left off: heading")[0][0]
        assert head == f"Rows left off the slide ({k} of {len(pages) - 1})"
        lines = [(t, b) for block in _blocks(stream, "Left off: row") for t, _x, b, _s, _q in block]
        assert all(34 <= b <= 531 for _t, b in lines)  # between the two marking strips
        seen += [t for t, _b in lines]
    joined = " ".join(seen)
    for n, row in enumerate(rows, start=1):
        assert joined.count(_as_pdf(f"{n}. {row}")) == 1, row


def test_mutation_an_exporter_that_drops_the_left_off_rows_is_named(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """MUTATION: ``left_off_text`` says nothing — the deck has no notes, the PDF one page."""
    monkeypatch.setattr(pp, "left_off_text", lambda lay: [])
    monkeypatch.setattr(pdf_mod, "left_off_text", lambda lay: [])
    lay = _lay("timeline", LEFT_OFF["timeline"])
    assert "ppt/notesSlides/notesSlide1.xml" not in _parts(_deck(lay))
    assert b"/Count 1 >>" in _pdf(lay)


# ── the alt-text record: the Unique ID, and what a renamed task was ───────────────────────────


def _records(data: bytes) -> list[dict[str, Any]]:
    out = []
    for el in _slide(data).iter(f"{_P}cNvPr"):
        descr = el.get("descr") or ""
        if descr.startswith(pp.ITEM_DESCR):
            out.append(json.loads(descr[len(pp.ITEM_DESCR) :]))
    return out


def test_a_decks_item_records_carry_the_unique_id_and_what_a_renamed_task_was() -> None:
    lay = next(
        lay
        for lay in (_lay("compare", i) for i in range(1, 40))
        if any(p.prior_name for p in lay.items) and any(p.prior_lane for p in lay.items)
    )
    records = _records(_deck(lay, settings={"page": "compare"}))
    by_side = Counter(r["side"] for r in records)
    assert by_side["prior"] >= 1 and by_side["current"] >= 1
    want = Counter()
    for p in lay.items:
        if p.kind == "risk":
            continue
        ids = (p.uid, p.prior_name, p.prior_lane)
        want[ids] += (p.ghost_x0 is not None and p.ghost_x1 is not None) + (
            p.x0 is not None and p.x1 is not None
        )
    got = Counter(
        (r.get("uid", ""), r.get("prior_name", ""), r.get("prior_lane", ""))
        for r in records
        if r.get("kind") != "risk"
    )
    assert got == want and any(uid for uid, _n, _l in got)
    assert any(name for _u, name, _l in got) and any(lane for _u, _n, lane in got)


def test_a_timeline_decks_item_records_carry_the_unique_id() -> None:
    lay = _subject("timeline", "operator")
    records = _records(_deck(lay, settings={"page": "timeline"}))
    assert sorted(r["uid"] for r in records) == sorted(p.uid for p in lay.items)
    assert all(r["uid"] for r in records) and len(records) == 6


def test_a_list_without_the_column_writes_none_of_the_three_keys() -> None:
    """Its deck's alt text is what LODESTAR 2.1 wrote: the keys appear only with a value."""
    items = [
        op.OnePagerItem("Flight", "Review", dt.date(2027, 3, 1), dt.date(2027, 3, 1), 2),
        op.OnePagerItem("Flight", "Build", dt.date(2027, 4, 1), dt.date(2027, 6, 1), 3),
    ]
    lay = op.build_layout(items, dt.date(2027, 1, 1), "T")
    doc = op.OnePagerDoc("a.xlsx", "Sheet1", tuple(items), (), ())
    both = oc.build_compare_layout(oc.compare_onepager_docs(doc, doc), dt.date(2027, 1, 1), "T")
    for deck in (_deck(lay, settings={}), _deck(both, settings={})):
        records = _records(deck)
        assert len(records) == 2
        for r in records:
            assert not {"uid", "prior_name", "prior_lane"} & set(r), r


# ── the backstop is a backstop: no slide of the population needs the PDF's squeeze ────────────


def _squeezed(data: bytes) -> list[str]:
    """The mark of every block of the slide's page that holds a squeezed line."""
    out, name = [], ""
    for line in _stream(data).split(b"\n"):
        if line.startswith(b"% "):
            name = line[2:].decode("utf-8", "replace")
        if line.endswith(b"% squeezed"):
            out.append(name)
    return out


@pytest.mark.parametrize("kind", ["timeline", "compare"])
def test_no_pdf_of_the_population_needs_the_squeeze(kind: str) -> None:
    """Every slide of the seeded population, exported the way the program exports it (its own
    source line, its own marking): not one line of the page is squeezed (``Tz``) to fit."""
    cases = pop.compare_cases() if kind == "compare" else pop.timeline_cases()
    export = actions.compare_pdf if kind == "compare" else actions.onepager_pdf
    held: list[str] = []
    lines = 0
    for case in cases:
        got = export(
            pop.session(case), case.today, "Controlled Unclassified Information", GENERATOR
        )
        assert not isinstance(got, str), (case.ident, got)
        data = bytes(got.content)
        lines += _stream(data).count(b" Tj")
        held += [f"{case.ident}: {name}" for name in _squeezed(data)]
    assert len(cases) == 324 and lines > 30_000, lines
    assert held == [], f"{len(held)} line(s) held only by the squeeze, e.g. {held[:6]}"


def test_mutation_a_tag_sized_for_the_monospace_face_alone_needs_the_squeeze(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """MUTATION: ``tag_width`` as it was — the tracked monospace width alone. On the operator's
    own pair (14-pt labels) the PDF's bold NEW and REMOVED no longer fit their boxes, and the
    same count names them."""

    def mono_only(badge: str, pt: float) -> float:
        return op.text_w(badge, pt, op.MONO_CHAR_W) + len(badge) * oc.BADGE_TRACK + 2 * oc.BADGE_PAD

    monkeypatch.setattr(oc, "tag_width", mono_only)
    lay, _ = pop.build(pop.compare_cases()[SUBJECTS["operator"][0]])
    names = _squeezed(_pdf(lay))
    assert sorted(n.split(" — ")[0] for n in names) == ["Tag text: NEW", "Tag text: REMOVED"]


def test_a_tags_box_holds_its_word_in_both_faces() -> None:
    """``tag_width`` is the WIDER of the tracked monospace width (LODESTAR) and the
    Helvetica-Bold width (the exporters, the Polaris² page), plus the pad. The bold face is the
    wider for NEW and REMOVED at every size; for DUPLICATE NAME the tracked monospace is the
    wider at a small size and the bold face at a large one — both terms bind."""
    wider = {}
    for badge in ("NEW", "REMOVED", "DUPLICATE NAME"):
        for pt in (3.4, 14.0):
            mono = len(badge) * (pt * 0.6 + oc.BADGE_TRACK)
            bold = pdf_mod.text_width(badge, pt, True)
            assert oc.tag_width(badge, pt) == pytest.approx(max(mono, bold) + 2 * oc.BADGE_PAD)
            wider[(badge, pt)] = "mono" if mono > bold else "bold"
    assert wider == {
        ("NEW", 3.4): "bold",
        ("NEW", 14.0): "bold",
        ("REMOVED", 3.4): "bold",
        ("REMOVED", 14.0): "bold",
        ("DUPLICATE NAME", 3.4): "mono",
        ("DUPLICATE NAME", 14.0): "bold",
    }


def test_mutation_an_inside_label_sized_for_the_regular_face_needs_the_squeeze() -> None:
    """MUTATION: a label INSIDE its bar reserved at the regular faces' width, as the layout
    reserved it before the painter stage measured the exporters' bold — the same count names
    the labels the PDF then has to squeeze."""
    lay = _subject("compare", "long-lanes")
    inside = [p for p in lay.items if p.inside]
    assert len(inside) >= 3 and _squeezed(_pdf(lay)) == []
    for p in inside:  # today the reserve holds the bold face
        assert p.label_w >= pdf_mod.text_width(p.label, lay.label_pt, True) - 1e-6
    short = [
        replace(p, label_w=op.label_width(p.label, lay.label_pt)) if p.inside else p
        for p in lay.items
    ]
    # ... the ones whose bold width passes the regular faces' (IBM Plex Sans 400 is a wide
    # face: it covers the bold Helvetica of some labels, never of all)
    wider = [
        p.name
        for p in inside
        if pdf_mod.text_width(p.label, lay.label_pt, True)
        > op.label_width(p.label, lay.label_pt) + 1e-6
    ]
    assert wider
    names = _squeezed(_pdf(replace(lay, items=short)))
    assert sorted(names) == sorted(f"Label: {name}" for name in wider)


# ── the year label where the LAYOUT put it; the legend's note where an export says things ─────
# (ADR-0545, review of 2026-12-01 — V2's F3 and F4)


def _midyear(kind: str) -> Any:
    """Three rows inside 2027 with the data date in the middle of the year: the layout moves
    the year label aside (``years[].label_x``), clear of the data-date marker."""
    D = dt.date
    items = [
        op.OnePagerItem("Ops", "Kickoff", D(2027, 1, 4), D(2027, 1, 4), 2),
        op.OnePagerItem("Ops", "Closeout", D(2027, 12, 28), D(2027, 12, 28), 3),
        op.OnePagerItem("Ops", "Mid work", D(2027, 5, 1), D(2027, 8, 1), 4),
    ]
    if kind == "timeline":
        return op.build_layout(items, D(2027, 7, 2), "T")
    doc = op.OnePagerDoc("list.xlsx", "S", tuple(op.keyed(items)), (), ())
    return oc.build_compare_layout(oc.compare_onepager_docs(doc, doc), D(2027, 7, 2), "T")


def _year_centres(lay: Any) -> tuple[float, float]:
    """Where the deck and the PDF centre the label of the slide's one year band."""
    (band,) = lay.years
    x, _y, w, _h = _box(_one(_deck(lay), f"Year {band.label}"))
    ((text, left, _base, size, _sq),) = _block(_stream(_pdf(lay)), f"Year {band.label}")
    assert (text, size) == (band.label, 8.0)
    return x + w / 2, left + pdf_mod.text_width(band.label, 8.0, True) / 2


@pytest.mark.parametrize("kind", ["timeline", "compare"])
def test_both_exporters_centre_a_year_label_where_the_layout_put_it(kind: str) -> None:
    lay = _midyear(kind)
    (band,) = lay.years
    middle = (band.x0 + band.x1) / 2
    assert band.label_x is not None and abs(band.label_x - middle) > 10  # it WAS moved
    assert abs(band.label_x - lay.today_x) == pytest.approx(15.0)
    deck, pdf = _year_centres(lay)
    assert deck == _pt(band.label_x) and pdf == _pt(band.label_x, 0.01)
    # a band the layout gives no label has none in either file
    bare = replace(lay, years=[replace(band, label_x=None)])
    assert _named(_deck(bare), f"Year {band.label}") == []
    assert _blocks(_stream(_pdf(bare)), f"Year {band.label}") == []
    # and a label the layout left in the middle is where it always was (the whole band's box)
    centred = replace(lay, years=[replace(band, label_x=middle)])
    assert _box(_one(_deck(centred), f"Year {band.label}"))[::2] == (
        _pt(band.x0),
        _pt(band.x1 - band.x0),
    )


@pytest.mark.parametrize("kind", ["timeline", "compare"])
def test_mutation_an_exporter_that_centres_the_year_in_its_band_is_named(
    kind: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    """MUTATION: both exporters place the year label by their old rule — the band's middle,
    in any band wider than 18 pt — whatever the layout says. The same measurement finds the
    label back under the data-date line."""

    def old_rule(band: Any) -> tuple[float, float] | None:
        return (band.x0, band.x1 - band.x0) if band.x1 - band.x0 > 18 else None

    monkeypatch.setattr(pp, "year_label_box", old_rule)
    monkeypatch.setattr(pdf_mod, "year_label_box", old_rule)
    lay = _midyear(kind)
    (band,) = lay.years
    deck, pdf = _year_centres(lay)
    middle = (band.x0 + band.x1) / 2
    assert deck == _pt(middle) and pdf == _pt(middle, 0.01)
    assert abs(deck - band.label_x) > 10 and abs(deck - lay.today_x) < 15.0


def _thirty_four_lanes(kind: str) -> Any:
    """34 swimlanes of two rows — in every second one the two overlap, so it needs both: the
    slide holds them all only because its legend gives up the swimlane colour chips (with them
    it draws 32), and says so (``legend_note``)."""
    start = dt.date(2027, 2, 1)

    def day(i: int, j: int) -> dt.date:
        return start + dt.timedelta(days=37 * i % 200 + (0 if i % 2 == 0 else 400) * j)

    items = [
        op.OnePagerItem(
            f"Lane {i:02d} Integration and Verification",
            f"Deliverable {i}.{j}",
            day(i, j),
            day(i, j) + dt.timedelta(days=30),
            2 * i + j + 2,
        )
        for i in range(34)
        for j in range(2)
    ]
    today = dt.date(2027, 9, 1)
    if kind == "timeline":
        return op.build_layout(items, today, "T")
    doc = op.OnePagerDoc("list.xlsx", "S", tuple(op.keyed(items)), (), ())
    return oc.build_compare_layout(oc.compare_onepager_docs(doc, doc), today, "T")


@pytest.mark.parametrize("kind", ["timeline", "compare"])
def test_a_legend_that_gave_up_its_chips_is_said_in_the_decks_notes_and_the_pdfs_text(
    kind: str,
) -> None:
    lay = _thirty_four_lanes(kind)
    assert len(lay.lanes) == 34 and lay.left_off == [] and lay.legend_note
    assert not [e for e in lay.legend if e.kind == "lane"]
    # the deck: a notes page whose one paragraph is the sentence
    parts = _parts(_deck(lay))
    assert _paras(ET.fromstring(parts["ppt/notesSlides/notesSlide1.xml"])) == [lay.legend_note]
    assert not _named(_deck(lay), "Legend: Lane 00 Integration and Verification")
    # the PDF: a page after the slide, under a heading of its own, the sentence whole
    data = _pdf(lay)
    assert b"/Type /Pages /Kids [3 0 R 9 0 R] /Count 2 >>" in data
    annex = _stream(data, 10)
    assert [t for t, *_r in _block(annex, "Left off: heading")] == ["About this slide"]
    said = " ".join(t for block in _blocks(annex, "Left off: row") for t, *_r in block)
    assert said == _as_pdf(lay.legend_note)
    assert [t for t, *_r in _block(annex, "CUI marking (top)")] == [MARKING]


def test_with_rows_left_off_the_sentence_closes_the_paragraph_that_counts_them() -> None:
    D = dt.date
    items = [
        op.OnePagerItem(
            f"Swimlane number {i:02d} with a long descriptive name",
            f"Item {i:02d}",
            D(2027, 1, 4),
            D(2027, 2, 4),
            i + 2,
        )
        for i in range(60)
    ]
    lay = op.build_layout(items, D(2027, 9, 1), "T")
    assert lay.left_off and lay.legend_note
    said = _paras(ET.fromstring(_parts(_deck(lay))["ppt/notesSlides/notesSlide1.xml"]))
    assert said[0].startswith(f"{len(lay.left_off)} rows are left off this slide")
    assert said[0].endswith(lay.legend_note) and said[1:] == lay.left_off
    annex = _stream(_pdf(lay), 10)
    assert [t for t, *_r in _block(annex, "Left off: heading")] == ["Rows left off the slide"]
    text = " ".join(t for block in _blocks(annex, "Left off: row") for t, *_r in block)
    assert _as_pdf(lay.legend_note) in text and _as_pdf(f"1. {lay.left_off[0]}") in text


def test_mutation_an_exporter_that_says_only_the_rows_drops_the_legends_note(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """MUTATION: ``left_off_text`` as it was — the rows, or nothing. A slide that drew every
    row by leaving the chips out then says so nowhere in either file."""

    def rows_only(lay: Any) -> list[str]:
        return (
            [f"{len(lay.left_off)} rows are left off this slide.", *lay.left_off]
            if lay.left_off
            else []
        )

    monkeypatch.setattr(pp, "left_off_text", rows_only)
    monkeypatch.setattr(pdf_mod, "left_off_text", rows_only)
    lay = _thirty_four_lanes("timeline")
    assert "ppt/notesSlides/notesSlide1.xml" not in _parts(_deck(lay))
    assert b"/Count 1 >>" in _pdf(lay)
