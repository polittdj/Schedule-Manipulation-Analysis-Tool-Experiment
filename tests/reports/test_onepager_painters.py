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
    # row PITCH under the shape (wrapped.y + lay.row_h, 45 pt here, 50 until LODESTAR 2.9); now
    # just under the ink of its row — 25.84 pt: half the 27.2-pt bar, 3 pt, the halo and rise of
    # the 14-pt label. The
    # mutant still paints it on the SHAPE's row, 25.84 pt above where the layout says
    # lead note: was ``> 50``: one task a row since LODESTAR 2.9, so the rows are lower
    assert wrapped.label_y == _pt(wrapped.y + 25.84) and lay.row_h > 40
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
    from schedule_forensics.web.lodestar_desk import LodestarState

    st = LodestarState()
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

    # lead note: the PDF writer's own name was patched too until LODESTAR 2.10, when both exports
    # came to paint the timeline by one function (``pptx.timeline_rows``): one patch reaches both
    assert pdf_mod.timeline_rows is pp.timeline_rows
    monkeypatch.setattr(pp, "year_label_box", old_rule)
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


# ── a bar's two date runs (LODESTAR 2.4, D1; the operator's ruling of 2026-12-01) ─────────────
# "The start day for a task should always be to the left and the finish to the right of the bar,
# or inside the bar extents if necessary": the layout places each run (``start_*`` / ``finish_*``,
# ``onepager.ADDED_2_4``) and both exporters paint it THERE — and the browser proofs read each
# run back by the class its painter gives it (``page_space_painters``' role maps).


def _dom_texts(lay: Any, classes: dict[str, str]) -> list[dict[str, Any]]:
    """The oracle's model texts of the label and date-run roles as a browser painter would hand
    them to ``page_space_painters.dom_scene``: each with the class its painter gives it
    (``classes``, by role) — a date run ALSO carrying the label's class (a painter styling a run
    as a label) — and its model box as the measured one."""
    from reports import page_space_oracle as oracle

    out = []
    for b in oracle.scene(lay).texts:
        if b.role not in classes:
            continue
        base = b.y1 - oracle.DESCENT * b.pt
        cls = [classes[b.role]] if b.role == "label" else [classes["label"], classes[b.role]]
        out.append(
            {
                "cls": cls,
                "group": [],
                "text": b.text,
                "x0": b.x0,
                "x1": b.x1,
                "y": base,
                "pt": b.pt,
                "squeezed": False,
                "nat": b.x1 - b.x0,
                "rotated": False,
                "box": [b.x0, b.y0, b.x1, b.y1],
                "face": "",
                "weight": "",
                "shown": True,
            }
        )
    return out


#: The class each browser painter gives a bar's two date runs (and its label), by painter: what
#: ``page_space_painters`` reads them back by. Stated here, not read off the map under test.
_DOM_CLASSES = {
    "LODESTAR_ROLES": {
        "label": "lss-label",
        "start-date": "lss-start-date",
        "finish-date": "lss-finish-date",
    },
    "POLARIS_ROLES": {
        "label": "op-label",
        "start-date": "op-start-date",
        "finish-date": "op-finish-date",
    },
}


@pytest.mark.parametrize("kind", ["compare", "timeline"])
@pytest.mark.parametrize("roles", list(_DOM_CLASSES), ids=["lodestar", "polaris"])
def test_the_dom_role_maps_read_a_bars_date_runs_by_their_own_classes(
    kind: str, roles: str
) -> None:
    """The five painters' proofs read what each painter drew by ``(role, n)``. A browser
    painter's date run is read by its OWN class — ``lss-start-date`` / ``lss-finish-date``
    (LODESTAR), ``op-start-date`` / ``op-finish-date`` (the two Polaris² pages) — listed BEFORE
    the label's class in the map, so a run that also carries the label's class takes the run's
    role and its ordinal, never a label's (the oracle stage's finding F3b)."""
    from reports import page_space_oracle as oracle

    lay = _subject(kind, "operator")
    texts = _dom_texts(lay, _DOM_CLASSES[roles])
    # the slide draws runs: two bars or more
    assert sum(1 for t in texts if len(t["cls"]) == 2) >= 4
    got = painters.dom_scene(lay, texts, getattr(painters, roles))
    assert [s for s in got.problems if any(r in s for r in ("label", *oracle.DATE_ROLES))] == []
    want = {(b.role, b.n) for b in oracle.scene(lay).texts if b.role in _DOM_CLASSES[roles]}
    assert set(got.placed) == want and {r for r, _n in want} >= set(oracle.DATE_ROLES)


# ── the date runs in the two exports ──────────────────────────────────────────────────────────

#: The print palette's label ink, white and black — the three inks a text set INSIDE a bar may
#: take (G9; G19 adds black, the darkest ink of a light slide, and the print slide is light).
_LABEL_INK, _WHITE, _DARKEST = "1C2330", "FFFFFF", "000000"


def _luminance(hex6: str) -> float:
    """WCAG 2's relative luminance of an sRGB colour (typed from the definition, not imported)."""

    def channel(c: int) -> float:
        v = c / 255.0
        return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4

    r, g, b = (channel(int(hex6[i : i + 2], 16)) for i in (0, 2, 4))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def _ratio(a: str, b: str) -> float:
    """WCAG 2's contrast ratio of two colours, the lighter's over the darker's."""
    la, lb = sorted((_luminance(a), _luminance(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


def _inside_ink(fill: str) -> str:
    """G19, as this test reads it: of white, the label ink and black, the one with the HIGHEST
    contrast ratio against the bar's fill (on a tie the earlier — white first, 2.2's ink)."""
    best = _WHITE
    for ink in (_LABEL_INK, _DARKEST):
        if _ratio(ink, fill) > _ratio(best, fill):
            best = ink
    return best


def _runs_of(lay: Any) -> list[tuple[Any, str, str, float, str, float, bool]]:
    """Every date run the layout places, in painter order (the items', start before finish):
    ``(item, "Start" | "Finish", text, x, anchor, width, inside)``."""
    out = []
    for p in lay.items:
        for which in ("start", "finish"):
            text = getattr(p, f"{which}_label")
            if text:
                out.append(
                    (
                        p,
                        which.capitalize(),
                        text,
                        getattr(p, f"{which}_x"),
                        getattr(p, f"{which}_anchor"),
                        getattr(p, f"{which}_w"),
                        getattr(p, f"{which}_inside"),
                    )
                )
    return out


def _hue(lay: Any, p: Any) -> str:
    return pp.LANE_PALETTE[lay.lanes[p.lane].color % len(pp.LANE_PALETTE)]


def _deck_runs(data: bytes) -> list[ET.Element]:
    """The deck's date-run text boxes in slide order."""
    return [
        el
        for el in _slide(data).iter(f"{_P}sp")
        if _name(el).startswith(("Start date: ", "Finish date: "))
    ]


def _pdf_runs(stream: bytes) -> list[tuple[str, list[bytes]]]:
    """The PDF's date-run blocks in paint order: ``(mark, the block's operator lines)``."""
    out = []
    for chunk in stream.split(b"\n% ")[1:]:
        head, _, body = chunk.partition(b"\n")
        name = head.decode("utf-8", "replace")
        if name.startswith(("Start date: ", "Finish date: ")):
            out.append((name, [ln for ln in body.split(b"\n") if ln]))
    return out


def _rejoin(mark: str, lines: list[bytes]) -> bytes:
    """One block of :func:`_pdf_runs` as the stream had it, for :func:`_block` to read."""
    return b"% " + mark.encode("utf-8") + b"\n" + b"\n".join(lines)


def _fill_of(line: bytes) -> str:
    """The fill colour a PDF text line is set in (its first ``r g b rg``), as hex."""
    m = re.search(rb"([\d.]+) ([\d.]+) ([\d.]+) rg", line)
    assert m is not None, line[:80]
    return "".join(f"{round(float(v) * 255):02X}" for v in m.groups())


def _run_problems(lay: Any) -> list[str]:
    """Where either export does not paint a date run as the layout placed it: in its CELL (the
    width the layout reserved, ending at its x when it is end-anchored, beginning there when it
    is start-anchored), centred on its bar's row, at the label's size — OUTSIDE its bar in the
    label ink, regular, with the label's halo; INSIDE it in G9's contrast ink, bold, no halo.
    ``[]``: every run of the slide, in order, once."""
    runs = _runs_of(lay)
    out: list[str] = []
    pt = lay.label_pt
    deck = _deck_runs(_deck(lay))
    pdf = _pdf_runs(_stream(_pdf(lay)))
    if len(deck) != len(runs) or len(pdf) != len(runs):
        return [f"{len(runs)} run(s) placed, {len(deck)} in the deck, {len(pdf)} in the PDF"]
    for (p, which, text, x, anchor, w, inside), el, (mark, lines) in zip(
        runs, deck, pdf, strict=True
    ):
        who = f"{which} date of {p.name!r}"
        ink = _inside_ink(_hue(lay, p)) if inside else _LABEL_INK
        want_x = x - w if anchor == "end" else x
        # ── the deck: a text box that IS the run's cell ──
        bx, by, bw, bh = _box(el)
        rpr = el.find(f".//{_A}rPr")
        assert rpr is not None
        fill = rpr.find(f"{_A}solidFill/{_A}srgbClr")
        said = {
            "name": _name(el) == f"{which} date: {p.name}",
            "text": _paras(el) == [text],
            "cell": (bx, bw) == (_pt(want_x), _pt(w)),
            "row": by + bh / 2 == _pt(p.y) and bh == _pt(max(lay.row_h, 1.2 * pt)),
            "size": _size(el) == _pt(pt, 0.006),
            "align": el.find(f".//{_A}pPr").get("algn") == ("r" if anchor == "end" else "l"),
            "ink": fill is not None and fill.get("val") == ink,
            "bold": (rpr.get("b") == "1") == inside,
            "halo": (rpr.find(f"{_A}effectLst/{_A}glow") is not None) != inside,
        }
        out += [f"deck: the {who}: {k}" for k, ok in said.items() if not ok]
        # ── the PDF: the run's line set from the run's x, on the row's baseline ──
        shown = [ln for ln in lines if b" Tj" in ln and b" 1 Tr " not in ln]
        haloed = [ln for ln in lines if b" 1 Tr " in ln]
        ((got, px, base, size, squeezed),) = _block(_rejoin(mark, lines), mark)
        face = f"/F{2 if inside else 1} "
        ends = px + pdf_mod.text_width(text, pt, inside)
        said = {
            "name": mark == f"{which} date: {p.name}",
            "text": got == text and len(shown) == 1,
            "x": (ends if anchor == "end" else px) == _pt(x, 0.002),
            "row": base == _pt(p.y + 0.36 * pt),
            "size": size == _pt(pt) and not squeezed,
            "ink": _fill_of(shown[0]) == ink,
            "face": face.encode() in shown[0],
            "halo": bool(haloed) != inside,
        }
        out += [f"pdf: the {who}: {k}" for k, ok in said.items() if not ok]
    return out


@pytest.mark.parametrize("subject", list(SUBJECTS))
@pytest.mark.parametrize("kind", ["compare", "timeline"])
def test_both_exporters_paint_each_date_run_in_the_cell_the_layout_reserved(
    kind: str, subject: str
) -> None:
    lay = _subject(kind, subject)
    assert _runs_of(lay), "the subject places date runs"
    assert _run_problems(lay) == []


def test_the_subjects_paint_every_kind_of_date_run() -> None:
    """Pinned, so the test above keeps exercising each branch: a start and a finish run beside
    the bar and inside it, on both slides, and an inside run on a hue whose ink is black (G19:
    the orange, the amber and the teal) as well as one in white."""
    seen = Counter()
    for kind in ("compare", "timeline"):
        for subject in SUBJECTS:
            lay = _subject(kind, subject)
            for p, which, _t, _x, anchor, _w, inside in _runs_of(lay):
                seen[(kind, which, anchor, inside)] += 1
                seen[("ink", _inside_ink(_hue(lay, p)) if inside else "")] += 1
    for kind in ("compare", "timeline"):
        for key in (("Start", "end", False), ("Finish", "start", False)):
            assert seen[(kind, *key)] >= 2, (kind, key)
        assert seen[(kind, "Start", "start", True)] + seen[(kind, "Finish", "end", True)] >= 2
    assert seen[("compare", "Start", "start", True)] and seen[("compare", "Finish", "end", True)]
    assert seen[("ink", _DARKEST)] >= 1 and seen[("ink", _WHITE)] >= 1


def test_an_inside_text_takes_the_highest_contrast_of_three_inks_on_every_hue() -> None:
    """G19 (LODESTAR 2.4): a text set INSIDE a bar is in whichever of white, the slide's label
    ink and black has the HIGHEST WCAG 2 contrast ratio against the bar's fill — for every hue of
    the print palette both exporters share: black on the orange, the amber and the teal, white on
    the other seven. (2.2 set white on every hue: 3.25:1 on the amber; G9's two inks left the
    orange at 4.34 and the teal at 4.15.) RENAMED from ``..._higher_contrast_of_the_label_ink_
    and_white_...`` with G19's third ink."""
    assert len(pp.LANE_PALETTE) == 10
    for hue in pp.LANE_PALETTE:
        assert pp.contrast_ink(hue) == _inside_ink(hue), hue
    assert {hue for hue in pp.LANE_PALETTE if _inside_ink(hue) == _DARKEST} == {
        "C55A11",
        "B8860B",
        "1F8A8A",
    }
    assert {hue for hue in pp.LANE_PALETTE if _inside_ink(hue) == _LABEL_INK} == set()
    assert _ratio(_DARKEST, "B8860B") == pytest.approx(6.453, abs=0.001)
    assert _ratio(_DARKEST, "C55A11") == pytest.approx(4.845, abs=0.001)
    assert _ratio(_DARKEST, "1F8A8A") == pytest.approx(5.061, abs=0.001)


def _short_print_hues() -> dict[str, float]:
    """Every print hue whose inside ink (the exporters' own :func:`pp.contrast_ink`) stays under
    4.5:1 against it, with that ratio (three decimals) — ``{}``: none."""
    return {
        hue: round(_ratio(pp.contrast_ink(hue), hue), 3)
        for hue in pp.LANE_PALETTE
        if _ratio(pp.contrast_ink(hue), hue) < 4.5
    }


def test_every_print_hue_reaches_4_5_to_1_with_its_inside_ink() -> None:
    """G19: "a hue on which no candidate reaches 4.5:1 fails a test by name". The ink the
    exporters set inside a bar of each print hue reaches 4.5:1 or better — the lowest, white on
    the brown 8C6D46, 4.78:1 — and a hue that does not is NAMED here with its ratio. REPLACES
    ``test_two_print_hues_reach_4_5_to_1_with_neither_ink_and_are_named_here`` (the shortfall G9's
    two inks left, which G19 closes)."""
    assert _short_print_hues() == {}
    assert min(_ratio(pp.contrast_ink(hue), hue) for hue in pp.LANE_PALETTE) == pytest.approx(
        4.783, abs=0.001
    )


def test_mutation_without_black_two_print_hues_fall_short_and_are_named(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """MUTATION: G9's two inks — the darkest ink taken back to the label ink, in memory. The same
    check names the two print hues on which neither then reaches 4.5:1, by hue and ratio: the
    orange C55A11 (white 4.335) and the teal 1F8A8A (white 4.15)."""
    monkeypatch.setattr(pp, "_DARKEST", pp._INK)
    assert _short_print_hues() == {"C55A11": 4.335, "1F8A8A": 4.15}


@pytest.mark.parametrize("kind", ["compare", "timeline"])
def test_every_date_run_of_the_population_is_painted_once_where_the_layout_put_it(
    kind: str,
) -> None:
    """Every slide of the seeded population (the dates at the bar, both slides): each date run
    the layout places is in the deck and in the PDF, once, in order, with its text, in its cell
    (the deck's box; the PDF's line ending at an end-anchored run's x, beginning at a
    start-anchored one's). 12,158 bars draw runs on the 648 slides (stage D1's count)."""
    cases = pop.compare_cases() if kind == "compare" else pop.timeline_cases()
    held: list[str] = []
    counted = 0
    for i in range(len(cases)):
        lay = _lay(kind, i)
        runs = _runs_of(lay)
        counted += len(runs)
        deck = _deck_runs(_deck(lay))
        pdf = _pdf_runs(_stream(_pdf(lay)))
        if len(deck) != len(runs) or len(pdf) != len(runs):
            held.append(f"{kind}-{i}: {len(runs)} placed, {len(deck)} deck, {len(pdf)} pdf")
            continue
        for (p, which, text, x, anchor, w, inside), el, (mark, lines) in zip(
            runs, deck, pdf, strict=True
        ):
            bx, _by, bw, _bh = _box(el)
            ((got, px, _b, _s, _q),) = _block(_rejoin(mark, lines), mark)
            ends = px + pdf_mod.text_width(text, lay.label_pt, inside)
            if (
                _paras(el) != [text]
                or (bx, bw) != (_pt(x - w if anchor == "end" else x), _pt(w))
                or got != text
                or (ends if anchor == "end" else px) != _pt(x, 0.002)
            ):
                held.append(f"{kind}-{i}: the {which} date of {p.name!r}")
    # lead note: 12,168 and 12,148 until LODESTAR 2.9 — a bar with no room for its dates has none
    assert counted == {"timeline": 12_118, "compare": 11_932}[kind], counted
    assert held == [], f"{len(held)} slide(s) or run(s) not painted as placed, e.g. {held[:5]}"


def test_mutation_a_run_set_from_its_x_whatever_its_anchor_is_named(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """MUTATION: both exporters begin every run at its x, as if every run were start-anchored —
    a start date beside its bar would then run INTO the bar. The same check names each such
    run in both files, and no start-anchored one."""
    real = pp.date_run_blocks

    def rightward(lay: Any, p: Any) -> Any:
        return [
            (which, text, "l", x + (w if align == "r" else 0.0), y, w, h, inside)
            for which, text, align, x, y, w, h, inside in real(lay, p)
        ]

    monkeypatch.setattr(pp, "date_run_blocks", rightward)
    monkeypatch.setattr(pdf_mod, "date_run_blocks", rightward)
    lay = _subject("timeline", "operator")
    said = _run_problems(lay)
    ends = [(p.name, w) for p, w, _t, _x, anchor, _w, _i in _runs_of(lay) if anchor == "end"]
    assert ends and {f"deck: the {w} date of {n!r}: cell" for n, w in ends} <= set(said)
    assert {f"pdf: the {w} date of {n!r}: x" for n, w in ends} <= set(said)
    assert not [line for line in said if "Finish date" in line]  # those are start-anchored here


def test_mutation_white_inside_every_bar_is_named_on_the_hues_that_take_black(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """MUTATION: an inside run in white on every hue, as 2.2 set an inside label (3.25:1 on the
    amber). The same check names exactly the runs inside a bar whose ink is black (G19: the
    amber, the orange and the teal), in both files. RENAMED from ``..._on_the_amber_hue`` (G9's
    one non-white hue) with G19."""
    monkeypatch.setattr(pp, "inside_ink", lambda lay, hue: _WHITE)
    monkeypatch.setattr(pdf_mod, "inside_ink", lambda lay, hue: _WHITE)
    lay = _subject("compare", "dense")
    black = [
        (p.name, which, _hue(lay, p))
        for p, which, _t, _x, _a, _w, inside in _runs_of(lay)
        if inside and _inside_ink(_hue(lay, p)) == _DARKEST
    ]
    assert len(black) >= 3 and "B8860B" in {hue for _n, _w, hue in black}
    want = {f"{f}: the {w} date of {n!r}: ink" for n, w, _h in black for f in ("deck", "pdf")}
    assert set(_run_problems(lay)) == want


def test_mutation_an_inside_run_set_as_an_outside_one_is_named(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """MUTATION: a run inside its bar set regular and haloed, as a run beside it is — the face
    the layout did not reserve for it, and a white halo over the bar's own colour. lead note: a
    date is painted by ``text_runs`` since LODESTAR 2.10 (WAS ``text``): over a finished part its
    letters have an ink of their own."""

    def outside(real: Any) -> Any:
        def text_runs(
            self: Any, x: float, y: float, w: float, h: float, runs: Any, pt: float, **kw: Any
        ) -> None:
            if str(kw.get("name", "")).startswith(("Start date: ", "Finish date: ")):
                kw.update(glow=True)
                runs = [run._replace(bold=False) for run in runs]
            real(self, x, y, w, h, runs, pt, **kw)

        return text_runs

    monkeypatch.setattr(pp._Slide, "text_runs", outside(pp._Slide.text_runs))
    monkeypatch.setattr(pdf_mod._Page, "text_runs", outside(pdf_mod._Page.text_runs))
    lay = _subject("compare", "long-lanes")
    inside = [(p.name, w) for p, w, _t, _x, _a, _w, i in _runs_of(lay) if i]
    assert len(inside) == 3
    said = set(_run_problems(lay))
    for name, which in inside:
        who = f"the {which} date of {name!r}"
        assert {f"deck: {who}: bold", f"deck: {who}: halo", f"pdf: {who}: halo"} <= said
        assert f"pdf: {who}: face" in said or f"pdf: {who}: x" in said
    assert all("date of" in line for line in said)


#: Each subject's deck and PDF with the dates in the label (the switch off): sha256 (first 16
#: hex). WHAT THEY WERE: the files the PRISTINE checkout (main @ 78685917, LODESTAR 2.2.1 — before
#: the dates at the bar) wrote for the same population case with this module's ``MARKING`` and
#: ``SOURCE`` — an oracle this tree did not produce. WHAT THEY ARE NOW: LODESTAR 2.6 RE-PINNED
#: all eight to this tree's own bytes, so NONE is main's any more (the name ``_MAIN_BYTES`` is
#: kept). What moved was proven BY CLASS, not by a fresh oracle: the 2.6 build-1 integrator's
#: class diff (ADR-0577) dumped every PPTX/PDF/XLSX the pin modules write on origin/main eefc4d65
#: and on the build-1 tree (2,695 pairs), and every changed byte is a CUI marking strip (6 -> 9
#: pt, the bottom one 1 pt up — builder B), a CHANGE SUMMARY box's text (each task named once,
#: start before finish — builder A, the operator's request of 2026-12-18), or an appended file
#: column / start-first Change-log cell. The values each step replaced:
#: main's (still written by origin/main 4dc85376 on 2026-12-19): compare operator
#: ("e7978a06febcc5ac", "ddcfcdad2dc61d10"), long-lanes ("108ee7264e319f3b", "3812c4595a813828"),
#: dense ("d77160f84be258c2", "271710b44bda8d55"); builder A's (the summary boxes alone — 0 of
#: 648 seeded slides differ with ``summaries`` taken off): operator ("5437a935196c5de0",
#: "46e5e7406d4a79ae"), long-lanes ("6ee0588207760aef", "05dc7d2468e25044"), dense
#: ("5f142f9907adc03a", "2122d8964d832213"); "wrapped" and every Timeline subject were main's
#: until the marking strips moved them.
_MAIN_BYTES = {
    ("compare", "operator"): ("9fa33748f3d49c1b", "ba03ed7e93f2de9d"),
    ("compare", "long-lanes"): ("6c5fad16b462597f", "67941f22b83dae9c"),
    ("compare", "dense"): ("1a6a87d37d3cd912", "db94d41d5ca7b484"),
    ("compare", "wrapped"): ("ce185fba743c7691", "65a83b7961213555"),
    ("timeline", "operator"): ("f7e1edaf22a4078f", "4ecc7c74e090d704"),
    ("timeline", "long-lanes"): ("fa13310a28eef1ed", "bf77e8fb91c78088"),
    ("timeline", "dense"): ("e32adebb9b3cd80f", "86eb7eccd61a5798"),
    ("timeline", "wrapped"): ("d2f5c8f55dbec819", "d8ec5044bc549f27"),
}


@pytest.mark.usefixtures("tints_of_2_7", "as_2_8_1")
@pytest.mark.parametrize("subject", list(SUBJECTS))
@pytest.mark.parametrize("kind", ["compare", "timeline"])
def test_with_the_dates_in_the_label_both_exports_are_mains_bytes(
    kind: str, subject: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    """THE SWITCH OFF (``onepager.DATE_RUNS = False``): the layout writes both dates into the
    label, as 2.2 did, and both exporters write the pinned bytes — byte for byte. (Proven MAIN's
    for the whole seeded population — 648 slides, each as a deck, a deck with its record, a PDF
    and a PDF with its payload — against the pristine checkout in the build's notes; these
    sixteen files were its pins. LODESTAR 2.6 re-pinned them to this tree's bytes, what moved
    proven by class: see :data:`_MAIN_BYTES`.) With the dates at the bar, every one of them
    differs: the pin can fail."""
    import hashlib

    cases = pop.compare_cases() if kind == "compare" else pop.timeline_cases()
    case = cases[SUBJECTS[subject][0 if kind == "compare" else 1]]
    for at_the_bar in (False, True):
        monkeypatch.setattr(op, "DATE_RUNS", at_the_bar)
        lay = pop.build(case)[0]  # a fresh session: its layout is laid out under the switch
        got = tuple(hashlib.sha256(f(lay)).hexdigest()[:16] for f in (_deck, _pdf))
        if at_the_bar:
            assert _runs_of(lay) and got[0] != _MAIN_BYTES[(kind, subject)][0]
            assert got[1] != _MAIN_BYTES[(kind, subject)][1]
        else:
            assert not _runs_of(lay) and got == _MAIN_BYTES[(kind, subject)]


def _iso_from_mdy(text: str) -> str:
    """A run's ``m/d/yy`` as the ISO date it states (this century's year)."""
    month, day, year = (int(part) for part in text.split("/"))
    return dt.date(2000 + year, month, day).isoformat()


def _iso_of(lay: Any, p: Any) -> tuple[str, str]:
    """The ISO dates a bar's two runs state: a Timeline item's own; a compared row's CURRENT
    ones — its PRIOR ones for a row the slide draws only where it was (REMOVED)."""
    if isinstance(lay, oc.CompareLayout):
        if p.current_finish is None:
            return p.prior_start, p.prior_finish
        return p.current_start, p.current_finish
    return p.start, p.finish


@pytest.mark.parametrize("subject", ["operator", "dense"])
@pytest.mark.parametrize("kind", ["compare", "timeline"])
def test_a_bars_record_keeps_both_its_dates_when_they_are_runs(kind: str, subject: str) -> None:
    """The deck's fallback record (the item shapes' alt text, ADR-0544) is written from the
    item's DATES, never from its label: a bar whose dates are runs of their own (its label the
    name alone) still records both, and the deck reads back with them."""
    from schedule_forensics.reports.pptx_read import read_pptx

    lay = _subject(kind, subject)
    data = _deck(lay, settings={"page": kind})
    records = _records(data)
    dated = [p for p in lay.items if p.start_label]
    assert dated and all(p.label == p.name for p in dated)
    for p in dated:
        start, finish = _iso_of(lay, p)
        assert (start, finish) == (_iso_from_mdy(p.start_label), _iso_from_mdy(p.finish_label))
        mine = [r for r in records if r["name"] == p.name and r["key"] == p.key]
        assert any(r["start"] == start and r["finish"] == finish for r in mine), (p.name, mine)
    back = read_pptx(data)
    assert back.problem == "" and len(back.items) == len(records)
    assert {(r["name"], r["start"], r["finish"]) for r in back.items} >= {
        (p.name, *_iso_of(lay, p)) for p in dated
    }


def test_mutation_a_record_written_from_the_label_loses_the_dates_and_is_named(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """MUTATION: records that take an item's dates from its LABEL — which, with the dates at
    the bar, carries none: the same check names the first bar whose record lost them."""
    real = pp._item_descr

    def from_label(carrying: bool, **fields: Any) -> str:
        fields.update(start=None, finish=None)
        return real(carrying, **fields)

    monkeypatch.setattr(pp, "_item_descr", from_label)
    with pytest.raises(AssertionError, match="Uncrewed Lander Campaign"):
        test_a_bars_record_keeps_both_its_dates_when_they_are_runs("timeline", "operator")


@pytest.mark.parametrize(
    "kind,switch", [("timeline", "dates-at-the-bar"), ("compare", "switch-off")]
)
def test_a_name_inside_its_bar_is_set_in_the_bars_inside_ink(
    kind: str, switch: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    """G9 (LODESTAR 2.4): "inside a bar EVERY text is set in that bar's contrast colour" — the
    item's NAME set inside its bar too, as the browser painters set it (``--bar-ink``): with
    the dates at the bar G19's ink (black on the amber, the orange and the teal, white on the
    other hues); with the switch off, white on every hue, as main set it (2.2's 3.25:1 on the
    amber). Each case holds an inside name on the amber hue — one the rule moves: the Timeline's
    long-swimlane slide, and compare-008 (lead note: compare-002, the long-swimlane one, holds none
    on that hue since LODESTAR 2.9)."""
    at_the_bar = switch == "dates-at-the-bar"
    monkeypatch.setattr(op, "DATE_RUNS", at_the_bar)
    cases = pop.compare_cases() if kind == "compare" else pop.timeline_cases()
    lay = pop.build(cases[8 if kind == "compare" else SUBJECTS["long-lanes"][1]])[0]
    names = Counter(p.name for p in lay.items)
    inside = [p for p in lay.items if p.inside and names[p.name] == 1 and not p.lines]
    assert "B8860B" in {_hue(lay, p) for p in inside}
    deck, stream = _deck(lay), _stream(_pdf(lay))
    for p in inside:
        want = _inside_ink(_hue(lay, p)) if at_the_bar else _WHITE
        rpr = _one(deck, f"Label: {p.name}").find(f".//{_A}rPr")
        assert rpr is not None and rpr.get("b") == "1"
        fill = rpr.find(f"{_A}solidFill/{_A}srgbClr")
        assert fill is not None and fill.get("val") == want, (p.name, _hue(lay, p))
        (lines,) = [lines for mark, lines in _pdf_blocks(stream) if mark == f"Label: {p.name}"]
        shown = [ln for ln in lines if b" Tj" in ln and b" 1 Tr " not in ln]
        assert [_fill_of(ln) for ln in shown] == [want], (p.name, _hue(lay, p))
        assert b"/F2 " in shown[0] and not [ln for ln in lines if b" 1 Tr " in ln]


#: The print hues whose inside ink is black (G19), as a pattern an assertion message is matched by.
_BLACK_HUES = r"'(B8860B|C55A11|1F8A8A)'"


def _pdf_blocks(stream: bytes) -> list[tuple[str, list[bytes]]]:
    """Every marked block of a PDF page's stream: ``(mark, its operator lines)``."""
    out = []
    for chunk in stream.split(b"\n% ")[1:]:
        head, _, body = chunk.partition(b"\n")
        out.append((head.decode("utf-8", "replace"), [ln for ln in body.split(b"\n") if ln]))
    return out


def test_mutation_white_inside_every_bar_names_the_amber_name_too(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """MUTATION, both ways: a name inside its bar left white, as 2.2 set it, with the dates at
    the bar; and the contrast ink set with the switch OFF (main's slide no longer main's). The
    same check names a name on a hue whose G19 ink is black each time (the amber, the orange or
    the teal — with G9's two inks it was the amber alone)."""
    with monkeypatch.context() as m:
        m.setattr(pp, "inside_ink", lambda lay, hue: _WHITE)
        m.setattr(pdf_mod, "inside_ink", lambda lay, hue: _WHITE)
        with pytest.raises(AssertionError, match=_BLACK_HUES):
            test_a_name_inside_its_bar_is_set_in_the_bars_inside_ink(
                "timeline", "dates-at-the-bar", m
            )
    with monkeypatch.context() as m:  # the contrast ink whatever the slide's switch (G20 broken)
        m.setattr(pp, "inside_ink", lambda lay, hue: pp.contrast_ink(hue))
        m.setattr(pdf_mod, "inside_ink", lambda lay, hue: pp.contrast_ink(hue))
        with pytest.raises(AssertionError, match=_BLACK_HUES):
            test_a_name_inside_its_bar_is_set_in_the_bars_inside_ink("compare", "switch-off", m)


#: Population slides that set a text inside a bar on a hue whose G19 ink is black with the switch
#: either way (probed 2026-12-02: the Compare long-swimlane pair, 2 such texts on and 3 off; the
#: Timeline list 4, 10 and 6 — the Timeline long-swimlane list has none with the switch off).
_BOTH_WAYS = {"compare": 2, "timeline": 4}


@pytest.mark.parametrize("kind", ["compare", "timeline"])
def test_the_exports_take_the_switch_from_the_layout_they_paint(
    kind: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    """G20: the switch is the SLIDE's — read from the layout being painted (``date_runs``, set
    when it was laid out), never from the module's switch at paint time, as the browser painters
    read it. A slide laid out with the dates at the bar keeps G19's inks inside its bars when the
    switch is turned off before it is painted; one laid out with the switch off keeps white
    (main's) when the switch is turned back on. Judged on every text inside a bar of a slide of
    :data:`_BOTH_WAYS` — names and date runs — in the deck and the PDF."""
    cases = pop.compare_cases() if kind == "compare" else pop.timeline_cases()
    case = cases[_BOTH_WAYS[kind]]
    for laid_out in (True, False):
        monkeypatch.setattr(op, "DATE_RUNS", laid_out)
        lay = pop.build(case)[0]
        assert lay.date_runs is laid_out
        monkeypatch.setattr(op, "DATE_RUNS", not laid_out)  # turned the other way to paint
        inks = _inside_inks(lay)
        black = {k for k, (hue, _deck_ink, _pdf_ink) in inks.items() if _inside_ink(hue) != _WHITE}
        assert black, "the slide sets a text inside a bar whose G19 ink is not white"
        for key, (hue, deck_ink, pdf_ink) in inks.items():
            want = _inside_ink(hue) if laid_out else _WHITE
            assert (deck_ink, pdf_ink) == (want, want), (laid_out, key, hue)


def _inside_inks(lay: Any) -> dict[str, tuple[str, str, str]]:
    """Every text the two exports set INSIDE a bar — an item's name (its ``Label: `` box) or a
    date run — by its box name: ``(the bar's hue, the deck's ink, the PDF's ink)``."""
    names = Counter(p.name for p in lay.items)
    want: dict[str, str] = {}
    for p in lay.items:
        if names[p.name] != 1:
            continue
        if p.inside and not p.lines:
            want[f"Label: {p.name}"] = _hue(lay, p)
        for which in ("start", "finish"):
            if getattr(p, f"{which}_label") and getattr(p, f"{which}_inside"):
                want[f"{which.capitalize()} date: {p.name}"] = _hue(lay, p)
    deck, blocks = _deck(lay), dict(_pdf_blocks(_stream(_pdf(lay))))
    out = {}
    for key, hue in want.items():
        rpr = _one(deck, key).find(f".//{_A}rPr")
        fill = None if rpr is None else rpr.find(f"{_A}solidFill/{_A}srgbClr")
        shown = [ln for ln in blocks[key] if b" Tj" in ln and b" 1 Tr " not in ln]
        out[key] = (hue, "" if fill is None else str(fill.get("val")), _fill_of(shown[0]))
    return out
