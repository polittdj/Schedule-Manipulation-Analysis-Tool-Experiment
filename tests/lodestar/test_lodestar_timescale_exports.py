"""A chosen timeline READ BACK out of the PowerPoint and the PDF (LODESTAR 2.10), both slides.

Fifteen decks through real sessions (``timescale_kit``: the operator's 18 tasks and his long list
among them). From each file, by its own shapes and operators, never from the layout: every row is
there, in order, where the layout put it; every label is inside its own band by the second
calendar's rules; the rows stand behind the swimlanes; nothing else on the slide moved. LAW 1: the
marking's shapes are the same bytes with a choice and without one, under both markings.

And the seams: each of the four cached layouts is laid out again when the choice changes, the page
says what was left out, its headline gives months, and the exports' foot names the rows."""

from __future__ import annotations

import re
import xml.etree.ElementTree as ET
import zlib
from functools import cache
from typing import Any

import pytest
import test_lodestar_hand_items as hand
import timescale_kit as kit
from test_lodestar_lane_colours import GEN

from reports import page_space_painters as painters
from reports import timescale_oracle as cal
from reports.test_onepager_deck_exports import _parts, _pdf_objects, _slides
from schedule_forensics.reports import onepager_metrics as om
from schedule_forensics.reports import onepager_tiers as ot
from schedule_forensics.reports import pptx as pp
from schedule_forensics.web import lodestar_studio
from schedule_forensics.web import onepager_actions as oa
from schedule_forensics.web.htmlkit import CUI_MARKING, UNCLASSIFIED_MARKING
from schedule_forensics.web.onepager import onepager_deck, onepager_layout
from schedule_forensics.web.onepager_compare import onepager_compare_deck, onepager_compare_layout

NAMES = list(kit.DECKS)
_P = "{http://schemas.openxmlformats.org/presentationml/2006/main}"
SHADE = pp._YEAR_SHADE[1]
SHADE_RG = " ".join(f"{int(SHADE[i : i + 2], 16) / 255:.3f}".rstrip("0") for i in (0, 2, 4))


@cache
def _file(name: str, kind: str, marking: str = CUI_MARKING, *, chosen: bool = True) -> bytes:
    page = kit.DECKS[name][0]
    st = kit.built(name)[0] if chosen else kit.usual(name)
    act = {
        ("timeline", "pptx"): oa.onepager_pptx,
        ("timeline", "pdf"): oa.onepager_pdf,
        ("compare", "pptx"): oa.compare_pptx,
        ("compare", "pdf"): oa.compare_pdf,
    }[(page, kind)]
    got = act(st, kit.TODAY, marking, GEN, kit.TODAY)
    assert not isinstance(got, str), got
    return bytes(got.content)


def _pdf_streams(data: bytes) -> list[str]:
    """Each page's content stream, in page order."""
    objs = _pdf_objects(data)
    tree = re.search(rb"/Kids \[([^\]]*)\]", objs[2])
    assert tree is not None
    out = []
    for kid in re.findall(rb"(\d+) 0 R", tree.group(1)):
        content = re.search(rb"/Contents (\d+) 0 R", objs[int(kid)])
        assert content is not None
        body = objs[int(content.group(1))]
        start = body.index(b"stream\n") + 7
        out.append(zlib.decompressobj().decompress(body[start:]).decode("latin-1"))
    return out


def _slides_of(name: str, kind: str) -> list[list[painters.RowInk]]:
    """The rows of each slide (or page) of the file, as read back."""
    if kind == "pptx":
        return [painters.pptx_rows(s, SHADE) for s in _slides(_file(name, kind))]
    return [painters.pdf_rows(s, SHADE_RG) for s in _pdf_streams(_file(name, kind))]


def _boxes(rows: list[painters.RowInk], layout: Any) -> dict[str, cal.Rect]:
    """Every label read back as its ink box, by the band the layout says it names."""
    out = {}
    for i, (t, row) in enumerate(zip(layout.tiers, rows, strict=True)):
        named = [j for j, b in enumerate(t.bands) if b.label_x is not None]
        for j, (text, at, base, pt, bold) in zip(named, row.labels, strict=True):
            w = om.text_width(text, pt, om.HELVETICA_BOLD if bold else om.HELVETICA)
            left = at if t.anchor == "start" else at - w / 2
            out[f"tier:{i}:{j}"] = (left, base - 0.8 * pt, left + w, base + 0.2 * pt)
    return out


@pytest.mark.parametrize("kind", ["pptx", "pdf"])
@pytest.mark.parametrize("name", NAMES)
def test_every_row_reads_back_where_the_layout_put_it(name: str, kind: str) -> None:
    _st, _plain, deck = kit.built(name)
    slides = _slides_of(name, kind)
    assert len(slides) >= len(deck.pages)  # a PDF may end with a page of link names
    for layout, rows in zip(deck.pages, slides, strict=False):
        assert painters.rows_problems(rows, layout, export=True) == []
        assert cal.tier_faults(layout, _boxes(rows, layout)) == []
    assert all(rows == [] for rows in slides[len(deck.pages) :])


def test_the_two_exports_say_the_same_words() -> None:
    for name in NAMES:
        deck, pdf = (
            [[[lb[0] for lb in r.labels] for r in rows] for rows in _slides_of(name, kind) if rows]
            for kind in ("pptx", "pdf")
        )
        assert deck == pdf and deck[0][0], name


@pytest.mark.parametrize("kind", ["pptx", "pdf"])
def test_the_half_year_at_the_data_date_is_named_in_both_exports(kind: str) -> None:
    """R-A195-27, typed: "H1" between "H2 FY26" and "H2 FY27", and its two quarters under it. And
    R-A195-34: the first half year, cut to December 2017 to March 2018, is an "H1" too."""
    halves, quarters = _slides_of("the long list, half years at the data date", kind)[0]
    said = [lb[0] for lb in halves.labels]
    # lead note: the cut one had no name before R-A195-34, so there was one "H1" and it was the
    # first; the one at the data date is the last
    assert said[:2] == ["H1", "H2 FY18"]
    at = len(said) - 1 - said[::-1].index("H1")
    assert said[at - 2 : at + 3] == ["H1 FY26", "H2 FY26", "H1", "H2 FY27", "H1 FY28"]
    assert said.count("H1") == 2 and [lb[0] for lb in quarters.labels].count("Q1") == 11


def _named(slide: ET.Element) -> list[tuple[str, str]]:
    """Every shape's name and its XML without its number."""
    out = []
    for sp in slide.iter():
        if sp.tag in (f"{_P}sp", f"{_P}cxnSp"):
            nv = next(sp.iter(f"{_P}cNvPr"))
            xml = ET.tostring(sp, encoding="unicode")
            out.append((nv.get("name", ""), xml.replace(f'id="{nv.get("id")}"', "", 1)))
    return out


#: The shapes a choice may change: the timeline's own, the data-date line broken at its labels, and
#: the foot that names its rows (and the source line, which is fitted beside that), CHANGE SUMMARY's
#: heading, which stands in the bottom row, and the Title, whose record says the choice.
_MAY = re.compile(r"(Timescale |Year |Month |Today|Data date|Read-me|Source|Summary h|Title$).*")


@pytest.mark.parametrize("name", NAMES)
def test_nothing_else_on_a_slide_moves_and_the_rows_stand_behind_the_swimlanes(name: str) -> None:
    plain, chosen = (
        [_named(s) for s in _slides(_file(name, "pptx", chosen=c))] for c in (False, True)
    )
    assert len(plain) == len(chosen)
    for before, after in zip(plain, chosen, strict=True):
        assert [x for x in before if not _MAY.fullmatch(x[0])] == [
            x for x in after if not _MAY.fullmatch(x[0])
        ]
        names = [n for n, _x in after]
        assert not [n for n in names if n.startswith(("Year ", "Month "))]
        rows = [i for i, n in enumerate(names) if n.startswith("Timescale ")]
        assert rows and max(rows) < min(i for i, n in enumerate(names) if n.startswith("Lane"))
    pages = _pdf_streams(_file(name, "pdf"))
    for page in pages[: len(chosen)]:
        assert page.rindex("% Timescale ") < page.index("% Lane: ")
        assert "% Year " not in page and "% Month " not in page


@pytest.mark.parametrize("name", ["operator's 18 tasks", "the long pair", "the example list"])
def test_the_exports_dot_the_lowest_row_and_shade_down_the_swimlanes(name: str) -> None:
    """Verifier 2's three living mutants of the exports. The lowest row's strokes are dotted and no
    other's are; they stand under the top row's solid ones; and the top row's shading runs from
    its own top down to the foot of the swimlanes, as the years' does on the usual timeline."""
    _st, _plain, deck = kit.built(name)
    units = [t.unit for t in deck.pages[0].tiers]
    slides = [_named(s) for s in _slides(_file(name, "pptx"))]
    pages = _pdf_streams(_file(name, "pdf"))
    for layout, shapes, page in zip(deck.pages, slides, pages, strict=False):
        height = layout.lanes_y1 - layout.tiers[0].y0
        drawn = [("pptx", n, "sysDot" in x, x) for n, x in shapes]
        drawn += [
            ("pdf", ops.split("\n")[0], bool(re.search(r"\[[\d. ]+\] 0 d", ops)), ops)
            for ops in page.split("% ")[1:]
        ]
        for kind in ("pptx", "pdf"):
            mine = [(n, dotted, body) for k, n, dotted, body in drawn if k == kind]
            for i, unit in enumerate(units):
                strokes = [d for n, d, _b in mine if n == f"Timescale {unit} line"]
                assert strokes and set(strokes) == {i == len(units) - 1}, (kind, unit)
            order = [n for n, _d, _b in mine]
            top, low = (f"Timescale {u} line" for u in (units[0], units[-1]))
            assert max(i for i, n in enumerate(order) if n == low) < order.index(top), kind
            for n, _d, body in mine:
                if n == f"Timescale {units[0]} band":
                    if kind == "pptx":
                        found = re.search(r'cy="(\d+)"', body)
                        assert found is not None
                        got = int(found.group(1)) / 12700
                    else:
                        got = abs(float(re.findall(r"(-?[\d.]+) re", body)[0]))
                    assert got == pytest.approx(height, abs=0.02), (kind, body)


# ── LAW 1 ─────────────────────────────────────────────────────────────────────────────────────


@pytest.mark.parametrize("marking", [CUI_MARKING, UNCLASSIFIED_MARKING], ids=["cui", "unmarked"])
@pytest.mark.parametrize(
    "name", ["the long list", "the long pair", "operator's 18, three months by day"]
)
def test_the_markings_shapes_are_the_same_bytes_with_a_choice_and_without(
    name: str, marking: str
) -> None:
    """Every slide's two strips, cut out of the file's own bytes: PowerPoint and PDF."""
    decks = [_parts(_file(name, "pptx", marking, chosen=c)) for c in (False, True)]
    slides = [n for n in decks[0] if re.fullmatch(r"ppt/slides/slide\d+\.xml", n)]
    assert len(slides) == len(kit.built(name)[2].pages)
    strip = re.compile(rb'<p:sp><p:nvSpPr><p:cNvPr id="\d+" name="CUI marking.*?</p:sp>', re.S)
    for part in slides:
        plain, chosen = (strip.findall(d[part]) for d in decks)
        assert plain == chosen and len(plain) == 2
        assert all(marking.encode() in s for s in plain)
    streams = [_pdf_streams(_file(name, "pdf", marking, chosen=c)) for c in (False, True)]
    for plain_page, chosen_page in zip(*streams, strict=True):
        cut = [re.findall(r"% CUI marking.*?(?=\n% )", s, re.S) for s in (plain_page, chosen_page)]
        assert cut[0] == cut[1] and len(cut[0]) == 2


# ── the words ─────────────────────────────────────────────────────────────────────────────────

#: What the exported slide's foot says, typed.
FOOT = {
    "operator's 18 tasks": "Timeline: fiscal years (October to September), quarters and months · "
    "bars = activities · diamonds = milestones",
    "the long list": "Timeline: fiscal years (October to September) and quarters · "
    "bars = activities · diamonds = milestones",
    "the long pair, one row": "Timeline: half years of the fiscal year (October to September) · "
    "Solid = current (unchanged: once)",
    "operator's pair, two months by day": "Timeline: months, weeks and days · "
    "Solid = current (unchanged: once)",
}


@pytest.mark.parametrize("name", FOOT)
def test_the_exported_foot_names_the_rows_drawn(name: str) -> None:
    for slide in _slides(_file(name, "pptx")):
        (foot,) = [x for n, x in _named(slide) if n == "Read-me"]
        assert FOOT[name] in foot
    page = _pdf_streams(_file(name, "pdf"))[0]
    line = page[page.index("% Read-me") :].split("ET")[0]
    line = line.replace("\\(", "[").replace("\\)", "]").replace("\\267", "·")
    words = "".join(re.findall(r"\((.*?)\) Tj", line))
    assert FOOT[name].replace("(", "[").replace(")", "]") in words


def test_the_foot_of_the_usual_timeline_is_what_it_was() -> None:
    assert pp.timeline_read_me(False) == (
        "Timeline: months and years · bars = activities · diamonds = milestones · "
        "red line = data date"
    )
    assert pp.compare_read_me("", False).startswith("Solid = current")


def test_change_summary_stands_in_the_bottom_row() -> None:
    for name in ("operator's pair", "the example pair", "the long pair, one row"):
        _st, _plain, deck = kit.built(name)
        low = deck.pages[0].tiers[-1]
        (box,) = [x for n, x in _named(_slides(_file(name, "pptx"))[0]) if n == "Summary header"]
        off, ext = re.search(r'y="(\d+)"', box), re.search(r'cy="(\d+)"', box)
        assert off is not None and ext is not None
        top, height = int(off.group(1)) / 12700, int(ext.group(1)) / 12700
        assert (top, top + height) == pytest.approx((low.y0, low.y1), abs=0.01)


def test_the_page_gives_months_and_says_what_is_left_out() -> None:
    """The headline of a slide with rows of its own says its months, never a year that may not be
    on it; a choice that draws nothing leaves the usual headline. What does not fit is in the
    page's notes, in the words the box will use."""
    st, _plain, deck = kit.built("the long list")
    view = str(lodestar_studio.studio_state(st, st.history, "timeline", kit.TODAY, kit.TODAY))
    assert "December 2017 to April 2029" in view
    # lead note: by unit since the box, which says it under its row (a list before)
    ((unit, note),) = ot.timescale_notes(deck.pages[0], st.onepager_timescale).items()
    assert unit == "months"
    assert note.startswith("Timeline: months are not shown. This slide covers 11 years and 5")
    assert note in view.replace("\\'", "'")
    small = hand.example()
    hand.act(small, "timescale", row1="days:long", row2="", row3="")
    view = str(lodestar_studio.studio_state(small, small.history, "timeline", kit.TODAY, kit.TODAY))
    assert "2026 to 2028" in view and "days are not shown, so the usual timeline is drawn" in view


# ── the seams ─────────────────────────────────────────────────────────────────────────────────


@pytest.mark.parametrize("page", ["timeline", "compare"])
def test_each_cached_layout_is_laid_out_again_for_a_new_choice(page: str) -> None:
    """The four layouts a slide is served from, each by its own cache key: the choice shows in the
    next read, its removal too, and the OTHER slide's choice never does."""
    readers: tuple[Any, ...] = (
        (onepager_layout, onepager_deck)
        if page == "timeline"
        else (onepager_compare_layout, onepager_compare_deck)
    )
    other = "compare" if page == "timeline" else "timeline"
    st = hand.example()
    hand.act(st, "example", "compare")

    def units(read: Any) -> list[str]:
        got = read(st, kit.TODAY)
        return [t.unit for t in getattr(got, "pages", (got,))[0].tiers]

    assert [units(r) for r in readers] == [[], []]
    hand.act(st, "timescale", other, **kit.ONE)
    assert [units(r) for r in readers] == [[], []]
    hand.act(st, "timescale", page, **kit.FYQM)
    assert [units(r) for r in readers] == [["years", "quarters", "months"]] * 2
    hand.act(st, "timescale", page, row3="")
    assert [units(r) for r in readers] == [["years", "quarters"]] * 2
    hand.act(st, "timescale", page, action="default")
    assert [units(r) for r in readers] == [[], []]
