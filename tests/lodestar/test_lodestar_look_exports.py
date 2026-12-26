"""The one look of the % complete in the PowerPoint and the PDF (LODESTAR 2.10, R-A196-1 to 3): the
finished part, its mark, the letters over it and the number, the same in all ten swimlane colours,
read back from the files (``percent_look``) on the ten-colour decks of ``look_kit`` and the eleven
real ones of ``percent_kit``. Each guard has a ``test_mutation_*`` twin that breaks the painter in
memory and is red by name."""

from __future__ import annotations

import re
from collections.abc import Callable
from functools import cache
from pathlib import Path
from typing import Any, NamedTuple

import look_kit as lk
import percent_kit as pk
import pytest
import timescale_kit as kit

from reports import percent_look as look
from reports import split_paint
from schedule_forensics.reports import onepager as op
from schedule_forensics.reports import onepager_metrics as om
from schedule_forensics.reports import pdf as pdf_mod
from schedule_forensics.reports import pptx as pp

KINDS = ("pptx", "pdf")
TEN = tuple(lk.MAKERS)
#: How far a letter may stand from where the plain advances put it. LibreOffice kerns the runs of a
#: PowerPoint (measured, 2026-12-26: up to 1.4 % of a long name), a PDF is set by them exactly.
NEAR = {"pptx": 2.5, "pdf": 0.1}


@cache
def _deck(name: str) -> tuple[str, Any, tuple[str, ...]]:
    """``(page, the deck, every number the file says it must show)``."""
    if name in TEN:
        page = name.rsplit(" ", 1)[1]
        make, want = lk.MAKERS[name]
        deck = kit.deck_of(make(), page)
    else:
        page, deck, want = pk.DECKS[name].page, pk.deck_of(name), pk.DECKS[name].want
    return page, deck, tuple(d.number for d in want() if d.number)


def _file(page: str, deck: Any, kind: str) -> bytes:
    render: dict[tuple[str, str], Callable[..., bytes]] = {
        ("timeline", "pptx"): pp.render_onepager_deck_pptx,
        ("compare", "pptx"): pp.render_onepager_compare_deck_pptx,
        ("timeline", "pdf"): pdf_mod.render_onepager_deck_pdf,
        ("compare", "pdf"): pdf_mod.render_onepager_compare_deck_pdf,
    }
    return render[page, kind](deck, marking="CUI TEST", source="ten.xml")


def _bars(data: bytes, kind: str) -> list[look.Bar]:
    if kind == "pptx":
        return [bar for slide in split_paint.slides(data) for bar in look.from_pptx(slide)]
    return [bar for page in split_paint.pages(data) for bar in look.from_pdf(page)]


def _wrong(name: str, kind: str) -> list[str]:
    page, deck, want = _deck(name)
    return look.problems(_bars(_file(page, deck, kind), kind), want, near=NEAR[kind])


@pytest.mark.parametrize("kind", KINDS)
@pytest.mark.parametrize("name", [*TEN, *pk.DECKS])
def test_every_finished_part_every_letter_and_every_number_is_the_one_look(
    name: str, kind: str
) -> None:
    """Red on the tree before: 61 parts, 15 marks and 61 numbers on the ten colours alone."""
    assert _wrong(name, kind) == []


@pytest.mark.parametrize("page", ["timeline", "compare"])
def test_the_ten_colour_deck_holds_what_can_go_wrong(page: str) -> None:
    """The deck's own teeth: in each of the ten colours, on the three backgrounds, a name (on
    Compare a start date) that the finished part ends inside, a complete bar, a split one, a
    summary with a number and no finished part, a name that holds a number; dates inside at both
    ends; a wrapped name with its number."""
    _page, deck, want = _deck(f"ten colours, {page}")
    items = [(p, lay.lanes[p.lane]) for lay in deck.pages for p in lay.items]
    assert {lane.ground for _p, lane in items} == {"", "White", "Grey"}
    assert {lane.color for _p, lane in items} == set(range(10)) and len(want) == 61
    for color in range(10):
        mine = [p for p, lane in items if lane.color == color]
        cells = [
            (p, x, x + w)
            for p in mine
            for x, w, inside in (
                (p.label_x, p.label_w, p.inside),
                (p.start_x, p.start_w, p.start_inside),
            )
            if inside
        ]
        ends = [p for p, a, b in cells if p.progress_x and a < p.progress_x < b]
        dates = [p for p in mine if p.start_inside and p.finish_inside]
        assert ends and dates and any(p.progress_x == p.x1 for p in mine), color
        assert any(p.pieces and p.shaded and p.mark for p in mine), color
        assert any(p.percent_label == "35%" and p.progress_x is None for p in mine), color
        assert any("58%" in p.name and p.percent_label == "43%" for p in mine), color
    assert any(p.lines and p.percent_label == "44%" and len(p.lines) > 1 for p, _lane in items)


def test_the_split_bars_are_finished_under_their_names() -> None:
    """In each of the ten colours: a name over the mark of a split bar, and a name on a finished
    piece that is not the first."""
    _page, deck, want = _deck("split bars, timeline")
    items = [p for lay in deck.pages for p in lay.items if p.pieces and p.inside]
    ends = [(p, p.label_x, p.label_x + p.label_w) for p in items]
    assert len(want) == 20
    assert sum(p.mark is not None and a < p.mark[0] and p.mark[1] < b for p, a, b in ends) >= 10
    assert (
        sum(p.pieces[1][0] < a < p.shaded[-1][1] and len(p.shaded) > 1 for p, a, _b in ends) == 10
    )


@pytest.mark.parametrize("kind", KINDS)
def test_a_driving_slack_run_and_a_delta_inside_a_bar_follow_the_rule_too(
    kind: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The runs after a name that stands inside its bar: the shipped slide writes no delta there
    (``LABEL_VARIANCE``), so both are put on the bars of the ten colours by hand, long enough that
    the finished part ends in the name of some and in the runs of others."""
    _page, deck, want = _deck("ten colours, timeline")
    seen: list[str] = []

    def dressed(p: Any, lines: Any, runs: Any, ink: str, pt: float) -> Any:
        extra = [("+30 cal d", "B3261E"), ("DS 4.00 d (was 2.00, +2.00)", ink)] if p.inside else []
        seen.extend("x" for _ in extra)
        return real(p, lines, [*runs, *extra], ink, pt)

    real = pp.label_bits
    monkeypatch.setattr(pp, "label_bits", dressed)
    monkeypatch.setattr(pdf_mod, "label_bits", dressed)
    bars = _bars(_file("timeline", deck, kind), kind)
    said = [s for s in look.problems(bars, want, near=NEAR[kind]) if "35%" not in s]
    assert len(seen) > 60
    # a bar with no finished part keeps its delta's own colour, as every slide before 2.10 did
    held = {b.name for b in bars if b.done}
    assert [s for s in said if any(repr(n[:40]) in s for n in held)] == []


# ── the end of the finished part under every letter ───────────────────────────────────────────

#: What a bar's texts are written in beyond the finished part, TYPED: black on these three.
DARK = {"C55A11": "Orange", "B8860B": "Gold", "1F8A8A": "Teal"}


class Seen(NamedTuple):
    """A letter whose cell reaches into the last point of a finished part."""

    hue: str
    text: str
    ink: str
    #: the least of its ink that lies on the mark, wherever it may stand, and the most of it that
    #: lies on the finished part and the mark
    mark: float
    part: float


@cache
def _sweep(page: str, kind: str, every: int = 1) -> tuple[tuple[str, ...], tuple[Seen, ...]]:
    """The end of the finished part moved through a start date, a name and a finish date in steps of
    a tenth of each letter (``every``: every n-th of them), in all ten colours: what is wrong, and
    the letters at the ends. A bar is swept through ONE of its texts, the first of a swimlane
    through the start date, the second through the name, the third through the finish."""
    state = lk.timeline(lk.SWEPT) if page == "timeline" else lk.compare(lk.SWEPT)
    deck = kit.deck_of(state, page)
    assert sum(len(lay.items) for lay in deck.pages) == 30
    assert all(p.inside and p.start_inside and p.finish_inside for p in _items(deck))
    stops = []
    for n, bar in enumerate(b for b in _bars(_file(page, deck, kind), kind) if b.letters):
        mine = [x for x in bar.letters if x.of == TEXTS[n % 3]]
        ends = [x.x0 + (x.x1 - x.x0) * tenth / 10 for x in mine for tenth in range(10)]
        stops.append([*ends, *(mine[-1].x1 + 0.3 * k for k in range(8))])
    said: list[str] = []
    seen: list[Seen] = []
    for step in range(0, max(map(len, stops)), every):
        moved = lk.swept(deck, lambda n, k=step: stops[n][min(k, len(stops[n]) - 1)])
        bars = [b for b in _bars(_file(page, moved, kind), kind) if b.letters]
        said += [s for s in look.problems(bars, (), near=NEAR[kind]) if "count: " not in s]
        for bar in bars:
            for x in (x for x in bar.letters if x.ch != " "):
                end = bar.done[-1][1]
                if not x.x0 < end or not x.x1 > end - 1:
                    continue
                wide = x.places[0][1] - x.places[0][0]
                mark = min(look._share(*q, bar.mark) for q in x.places) / wide
                part = max(look._share(*q, bar.done) for q in x.places) / wide
                seen.append(Seen(bar.hue, x.of, x.inks[0][2], mark, part))
    return tuple(said), tuple(seen)


TEXTS = ("Start date", "Label", "Finish date")


def _items(deck: Any) -> list[Any]:
    return [p for lay in deck.pages for p in lay.items]


@pytest.mark.parametrize("kind", KINDS)
@pytest.mark.parametrize("page", ["timeline", "compare"])
def test_no_letter_is_lost_wherever_the_finished_part_ends(page: str, kind: str) -> None:
    """R-A196-6, in all ten colours, under a name, a start date and a finish date: every letter has
    the ink that leaves most of it readable on the finished part, on the mark and on the bar, and
    none beyond the mark has another ink than its bar's own."""
    said, seen = _sweep(page, kind)
    assert {(x.hue, x.text) for x in seen} == {
        (hue, text) for hue in pp.LANE_PALETTE for text in TEXTS
    }
    assert said == ()


@pytest.mark.parametrize("kind", KINDS)
@pytest.mark.parametrize("page", ["timeline", "compare"])
def test_a_letter_whose_side_air_alone_meets_the_finished_part_keeps_the_bars_ink(
    page: str, kind: str
) -> None:
    """The lead saw it in Orange, Gold and Teal: "Both dates inside" began right after the finished
    part, its "B" white and the rest black."""
    met = {(x.hue, x.text, x.ink) for x in _sweep(page, kind)[1] if x.part == 0}
    want = {
        (hue, text, "000000" if hue in DARK else "FFFFFF")
        for hue in pp.LANE_PALETTE
        for text in TEXTS
    }
    assert met == want


@pytest.mark.parametrize("kind", KINDS)
@pytest.mark.parametrize("page", ["timeline", "compare"])
def test_a_thin_letter_on_the_end_mark_is_dark_in_every_colour(page: str, kind: str) -> None:
    """The lead saw "modu e": white on the white mark. A letter with half of itself or more on the
    mark at every place it may stand has a dark ink: the bar's black, or the finished part's."""
    on = {(x.hue, x.ink) for x in _sweep(page, kind)[1] if x.mark > 0.52}
    assert on == {(hue, "000000" if hue in DARK else look.DONE) for hue in pp.LANE_PALETTE}


# ── where the number stands ───────────────────────────────────────────────────────────────────


@pytest.mark.parametrize(
    ("name", "number", "lines", "at"),
    [
        ("Build", "58%", ["Build 58%"], (0, 6)),
        ("Build", "58%", ["Build 58% (1/2/27 \u2013 3/4/27)"], (0, 6)),
        ("Build", "", ["Build"], None),
        # a name that holds the number, or ends with it: the tied one, never the first
        ("58% of 58%", "58%", ["58% of 58% 58%"], (0, 11)),
        ("Reach 58%", "58%", ["Reach", "58% 58%"], (1, 4)),
        ("Reach 58%", "58%", ["Reach 58%"], None),  # a label without it: a name is no number
        # blanks a wrapped label loses, a word broken in two, a letter kept with the number
        ("A  B\tC ", "7%", ["A B", "C 7%"], (1, 2)),
        ("Unbreakable", "7%", ["Unbrea", "kabl", "e 7%"], (2, 2)),
        ("  ", "7%", ["7%"], (0, 0)),
        ("Zwei\u00a0Teile", "99.5%", ["Zwei\u00a0Teile 99.5%"], (0, 11)),
    ],
)
def test_the_number_is_found_by_its_place_never_by_its_digits(
    name: str, number: str, lines: list[str], at: tuple[int, int] | None
) -> None:
    assert op.number_at(name, number, lines) == at


def test_every_number_of_every_deck_is_found_where_its_name_ends() -> None:
    found = 0
    for deck in (_deck(n)[1] for n in [*TEN, *pk.DECKS]):
        for p in (p for lay in deck.pages for p in lay.items if p.percent_label):
            lines = p.lines or [p.label]
            at = op.number_at(p.name, p.percent_label, lines)
            assert at is not None, p.name
            before = "".join([*lines[: at[0]], lines[at[0]][: at[1]]])
            assert "".join(before.split()) == "".join(p.name.split())
            found += 1
    assert found > 200


# ── the size, the runs, the places ────────────────────────────────────────────────────────────


@pytest.mark.parametrize(
    ("of", "size"), [(14.0, 11.9), (6.0, 5.1), (5.5, 5.0), (5.0, 5.0), (4.0, 4.0)]
)
def test_the_number_is_85_percent_and_never_under_the_smallest_label(
    of: float, size: float
) -> None:
    """R-A196-3; 4 pt is the smallest label of a slide laid out before 5 was."""
    bit = pp.number_bit("58%", of)
    assert (round(bit.size, 9), bit.bold, bit.color, bit.ground) == (size, True, "1A1A1A", "FFFFFF")


#: Two bars of the palette: on the first black can be read (4.84:1) and so can white, on the second
#: white alone (the finished part's colour is 2.5:1 there).
ORANGE, PURPLE = "C55A11", "7B3F9E"


def test_a_bar_with_no_finished_part_is_written_as_before() -> None:
    """The runs of an inside text are given back as they are, delta's colour and all."""
    line = [pp.Bit("Name", "FFFFFF", True), pp.Bit(" +3 cal d", "B3261E", True)]
    assert pp.over_finished(line, None, pp.Grounds([], None, ORANGE), "000000") == line


def test_each_letter_is_cut_where_it_stands_on_every_finished_run() -> None:
    """BY HAND, each letter's ink 5 pt wide from x = 0: the finished runs 0..12 (it ends in the
    third letter) and 26..41 (from the blank to the ninth), so white is 1-3 and 7-9, which is read
    on both grounds; an edge that only touches a letter's is not on it. A blank goes with the letter
    before it, so a run is not cut for one."""
    line = [pp.Bit("abcde fghij", "000000", True)]
    places = [[[(5.0 * i, 5.0 * i + 5.0)] for i in range(11)]]
    done = [(0.0, 12.0), (26.0, 41.0)]
    got = pp.over_finished(line, places, pp.Grounds(done, None, ORANGE), "000000")
    assert [(b.text, b.color) for b in got] == [
        ("abc", "FFFFFF"),
        ("de ", "000000"),
        ("fgh", "FFFFFF"),
        ("ij", "000000"),
    ]
    assert all(b.bold for b in got)
    over = pp.over_finished(line, places, pp.Grounds([(0.0, 15.0)], None, ORANGE), "000000")
    assert [b.text for b in over] == ["abc", "de fghij"]


@pytest.mark.parametrize(
    ("hue", "ink", "done", "mark", "want"),
    [
        # all on the finished part; all on the mark
        (ORANGE, "000000", (0, 20), None, "FFFFFF"),
        (PURPLE, "FFFFFF", (0, 20), None, "FFFFFF"),
        (ORANGE, "000000", (0, 10), (0, 10), "000000"),
        (PURPLE, "FFFFFF", (0, 10), (0, 10), "1A1A1A"),
        # 4 on the part and 6 on the mark; then 6 and 4
        (ORANGE, "000000", (0, 10), (4, 10), "000000"),
        (PURPLE, "FFFFFF", (0, 10), (4, 10), "1A1A1A"),
        (ORANGE, "000000", (0, 10), (6, 10), "FFFFFF"),
        (PURPLE, "FFFFFF", (0, 10), (6, 10), "FFFFFF"),
        # 5 and 5: a tie, so the bar's own ink
        (ORANGE, "000000", (0, 10), (5, 10), "000000"),
        (PURPLE, "FFFFFF", (0, 10), (5, 10), "FFFFFF"),
        # on the mark and the bar: black is read on both of Orange's, the finished part's colour not
        # on Purple, so it needs the larger share there
        (ORANGE, "000000", (-9, 1), (0, 1), "000000"),
        (PURPLE, "FFFFFF", (-9, 5), (0, 5), "FFFFFF"),
        (PURPLE, "FFFFFF", (-9, 6), (0, 6), "1A1A1A"),
        # 3 on the part, 1 on the mark, 6 on the bar: white is read on 9 of 10, black on 7
        (ORANGE, "000000", (0, 4), (3, 4), "FFFFFF"),
        (PURPLE, "FFFFFF", (0, 4), (3, 4), "FFFFFF"),
        # 1 on the part, 2 on the mark, 7 on the bar: 8 and 9
        (ORANGE, "000000", (0, 3), (1, 3), "000000"),
        # beyond the mark, and only touching it
        (ORANGE, "000000", (-9, 0), (-1, 0), "000000"),
        (PURPLE, "FFFFFF", (-9, 0), (-1, 0), "FFFFFF"),
    ],
)
def test_a_letter_on_two_or_three_grounds_takes_the_ink_that_leaves_most_of_it(
    hue: str, ink: str, done: Any, mark: Any, want: str
) -> None:
    """BY HAND: one letter, its ink 10 pt wide from x = 0 (R-A196-6)."""
    line = [pp.Bit("a", ink, True)]
    got = pp.over_finished(line, [[[(0.0, 10.0)]]], pp.Grounds([done], mark, hue), ink)
    assert [b.color for b in got] == [want]


def test_a_letter_that_may_stand_in_two_places_is_judged_by_its_worse_one() -> None:
    """BY HAND, a letter 10 pt wide on Orange. (1) All on the finished part, or 4 on it and 6 on the
    mark: white is read on 10 or 4, black on none or 6: white. (2) 2 on the part and 8 on the mark,
    or all on the mark: white 2 or none, black 8 or 10: black. (3) All on the part, or 4 on the mark
    and 6 on the bar: white 10 or 6, black none or 10: white, though each has a place where all of
    it is read."""
    for spots, done, mark, want in (
        ([(0.0, 10.0), (6.0, 16.0)], (0.0, 16.0), (10.0, 16.0), "FFFFFF"),
        ([(9.0, 19.0), (11.0, 21.0)], (0.0, 21.0), (11.0, 21.0), "000000"),
        ([(0.0, 10.0), (14.0, 24.0)], (0.0, 18.0), (14.0, 18.0), "FFFFFF"),
    ):
        on = pp.Grounds([done], mark, ORANGE)
        for places in (spots, spots[::-1]):
            got = pp.over_finished([pp.Bit("a", "000000", True)], [[places]], on, "000000")
            assert got[0].color == want, (spots, places)


def test_the_mark_a_text_is_judged_on_is_the_mark_that_is_painted() -> None:
    """The bars of the decks: the last 1 pt of a part that stops short, the layout's own on a split
    bar, none on a finished bar or one with no finished part; and each is in the file."""
    for name in (*TEN, "his 18 tasks"):
        page, deck, _want = _deck(name)
        for kind in KINDS:
            painted = {b.name: b.mark for b in _bars(_file(page, deck, kind), kind) if b.mark}
            told = {p.name: pp.finished_mark(p) for p in _items(deck) if p.x0 is not None}
            told = {who: mark for who, mark in told.items() if mark is not None}
            assert set(painted) == set(told), (name, kind)
            for who, mark in told.items():
                assert painted[who] == [pytest.approx(mark, abs=0.02)], (name, who)


def test_a_line_is_placed_from_the_end_it_is_aligned_to_each_run_at_its_own_size() -> None:
    """BY HAND from the font's advances: digits 0.507 em, a blank 0.226, no pair of digits kerned.
    "11 " at 10 pt, a "1" at 5 pt, " 1" at 10: 5.07 + 5.07 + 2.26, 2.535, 2.26 + 5.07 = 22.265."""
    line = [pp.Bit("11 ", "0", True), pp.Bit("1", "0", True, 5.0, "F"), pp.Bit(" 1", "0", True)]
    want = [[0.0, 5.07, 10.14], [12.4], [14.935, 17.195]]
    # lead note: a place is the letter's INK now (R-A196-6), WAS its cell with 0.25 pt of doubt: a
    # "1" stands 0.067 em from its cell's left and 0.038 from its right, a blank has no air
    air = [[0.67, 0.67, 0.0], [0.335], [0.0, 0.67]]
    for right, x in ((False, 100.0), (True, 100.0 + 50.0 - 22.265)):
        places = pp._calibri_places(line, 10.0, 100.0, 50.0, right)
        assert places is not None
        for end in (0, 1):  # kerned, and not
            got = [[spots[end][0] - x for spots in run] for run in places]
            inked = [
                [a + b for a, b in zip(*two, strict=True)] for two in zip(want, air, strict=True)
            ]
            assert got == [pytest.approx(run, abs=1e-6) for run in inked], right
            assert places[-1][-1][end][1] == pytest.approx(x + 22.265 - 0.38)


def test_a_kerned_line_has_two_places_a_letter_from_the_end_it_is_aligned_to() -> None:
    """BY HAND, "AV" at 10 pt: A 0.606 em (air 0.002 and 0), V 0.591 (no air), the pair -0.051. From
    the left the A has one place and the V two; from the right the V has one and the A two."""
    line = [pp.Bit("AV", "0", True)]
    a, v = pp._calibri_places(line, 10.0, 0.0, 50.0, False)[0]  # type: ignore[index]
    assert a == [pytest.approx((0.02, 6.06))] * 2
    assert v == [pytest.approx((5.55, 11.46)), pytest.approx((6.06, 11.97))]
    a, v = pp._calibri_places(line, 10.0, 0.0, 50.0, True)[0]  # type: ignore[index]
    assert v == [pytest.approx((44.09, 50.0))] * 2
    assert a == [pytest.approx((38.56, 44.6)), pytest.approx((38.05, 44.09))]


def test_the_pdfs_letters_have_one_place_squeezed_with_their_line() -> None:
    """BY HAND in Helvetica-Bold at 10 pt: "l" 0.278 em (air 0.070 and 0.071), "1" 0.556 (0.063 and
    0.028): 8.34 pt; in a cell of 4.17 pt all of it is half as wide."""
    line = [pp.Bit("l1", "0", True)]
    for wide, k in ((50.0, 1.0), (4.17, 0.5)):
        ((one, two),) = pdf_mod._letter_places(line, 100.0, wide, 10.0, "l")
        assert one == [pytest.approx((100 + 0.7 * k, 100 + 2.07 * k))]
        assert two == [pytest.approx((100 + 3.41 * k, 100 + 8.06 * k))]


def test_a_name_whose_letters_cannot_be_placed_is_white_as_a_whole() -> None:
    """Arabic, Chinese, an emoji: Calibri's advances say nothing of them. White is 3.25:1 at least
    on every bar; the bar's own black would be 1.2:1 over the finished part."""
    for name in ("\u0645\u0631\u062d\u0628\u0627", "\u8bbe\u8ba1", "Go \U0001f680"):
        line = [pp.Bit(f"{name} ", "000000", True), pp.number_bit("58%", 6.0)]
        places = pp._calibri_places(line, 6.0, 10.0, 80.0, False)
        assert places is None
        on = pp.Grounds([(0.0, 12.0)], (11.0, 12.0), ORANGE)
        got = pp.over_finished(line, places, on, "000000")
        assert "".join(b.text for b in got) == f"{name} 58%"
        assert {b.color for b in got[:-1]} == {"FFFFFF"} and got[-1] == line[-1]


def test_an_accented_name_is_placed_like_its_plain_one() -> None:
    assert om.calibri_bold_edges("Écran à côté") == om.calibri_bold_edges("Ecran a cote")
    assert om.calibri_bold_edges("a\u0301") is None  # a mark on its own is no letter with a width
    assert om.calibri_bold_edges("") == [(0.0, 0.0)]


CARLITO = Path("/usr/share/fonts/truetype/crosextra/Carlito-Bold.ttf")


def test_the_programs_calibri_bold_is_the_font_files() -> None:
    """The advances the PowerPoint's letters are placed by, against the table this suite typed from
    the font file with its own reader; and against the file itself where it is installed."""
    table = tuple(round(1000 * om.calibri_bold_edges(chr(c))[1][1]) for c in range(0x20, 0x7F))  # type: ignore[index]
    assert table == look.CARLITO_BOLD
    if CARLITO.exists():
        assert look.font_advances(CARLITO) == look.CARLITO_BOLD


LIBERATION = Path("/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf")


@pytest.mark.parametrize(
    ("face", "typed", "file"),
    [
        (om.CALIBRI_BOLD, look.CARLITO_BOLD_AIR, CARLITO),
        (om.HELVETICA_BOLD, look.HELVETICA_BOLD_AIR, LIBERATION),
    ],
)
def test_the_air_beside_a_letter_is_the_font_files(face: str, typed: Any, file: Path) -> None:
    """What of a cell is no ink, for both exports: against the table this suite typed from the
    outlines, and against the file itself where it is installed. A blank has none."""
    air = [tuple(round(1000 * v) for v in om.side_air(chr(c), face)) for c in range(0x20, 0x7F)]
    assert tuple(air) == typed and air[0] == (0, 0)
    if file.exists():
        assert look.font_air(file) == typed
    assert om.side_air("\u00c9", face) == om.side_air("E", face)
    assert om.side_air("\u8bbe", face) == (0.07, 0.07)


def test_the_kerning_the_oracle_knows_is_all_the_decks_need() -> None:
    """Every pair the decks and the sweep write inside a bar: the oracle's typed kerning is the
    program's, and the font file's own where a shaping engine and the font are installed."""
    pairs = set()
    decks = [_deck(name)[1] for name in (*TEN, *pk.DECKS)]
    decks += [kit.deck_of(lk.timeline(lk.SWEPT), "timeline")]
    for p in (p for deck in decks for p in _items(deck)):
        texts = [*((p.lines or [p.label]) if p.inside else [])]
        texts += [p.start_label] * p.start_inside + [p.finish_label] * p.finish_inside
        pairs |= {text[i : i + 2] for text in texts for i in range(len(text) - 1)}
    assert len(pairs) > 500 and max(map(max, pairs)) < "\x7f"
    assert {q: om._KERN_CALIBRI[q] for q in pairs if q in om._KERN_CALIBRI} == {
        q: k for q, k in look.KERN_CARLITO.items() if q in pairs
    }
    try:
        from PIL import ImageFont, features
    except ImportError:
        return
    if CARLITO.exists() and features.check("raqm"):
        font = ImageFont.truetype(str(CARLITO), 2048)
        for q in pairs:
            kerned = font.getlength(q, features=["-liga"])
            moved = kerned - font.getlength(q, features=["-kern", "-liga"])
            assert round(moved * 1000 / 2048) == look.KERN_CARLITO.get(q, 0), q


def test_kerning_makes_a_letters_place_a_span_never_a_point() -> None:
    """``AVAVAV``: each letter's left edge may lie up to its pairs' tightening further left, and no
    letter's lies outside the span of the plain advances and the kerned ones."""
    edges = om.calibri_bold_edges("AVAV")
    assert edges is not None
    plain = [0.0, 0.606, 1.197, 1.803, 2.394]
    assert [round(b, 3) for _a, b in edges] == plain
    assert all(a <= b for a, b in edges) and edges[3][0] < plain[3] - 0.1
    wide = om.calibri_bold_edges("(j")  # a pair this face WIDENS
    # lead note: WAS ``wide[1][1]``: an edge is (kerned, not kerned) now, the two real places a
    # letter is judged at (R-A196-6), and no more (lowest, highest)
    assert wide is not None and wide[1][0] > 0.312 == wide[1][1]


# ── the mutants ───────────────────────────────────────────────────────────────────────────────


def _patch_both(name: str, value: Any) -> Callable[[pytest.MonkeyPatch], None]:
    def go(m: pytest.MonkeyPatch) -> None:
        m.setattr(pp, name, value)
        if hasattr(pdf_mod, name):
            m.setattr(pdf_mod, name, value)

    return go


def _run_xml(old: str, new: str) -> Callable[[pytest.MonkeyPatch], None]:
    real = pp._run

    def go(m: pytest.MonkeyPatch) -> None:
        m.setattr(pp, "_run", lambda *a, **k: re.sub(old, new, real(*a, **k)))

    return go


def _number(**change: Any) -> Callable[[pytest.MonkeyPatch], None]:
    real = pp.number_bit
    return _patch_both("number_bit", lambda text, pt: real(text, pt)._replace(**change))


def _inked(over: Callable[..., Any]) -> Callable[[pytest.MonkeyPatch], None]:
    return _patch_both("over_finished", over)


_real_over = pp.over_finished
#: ``what is broken -> (how, the rule it breaks)``, in both exports.
BROKEN: dict[str, tuple[Callable[[pytest.MonkeyPatch], None], str]] = {
    "a part in another colour": (_patch_both("DONE_PART", "2A2A2A"), "part"),
    "a mark in the bar's ink": (_patch_both("DONE_OPPOSITE", "000000"), "mark"),
    "the bar's ink over the finished part": (
        _inked(lambda line, places, done, ink: list(line)),
        "faint",
    ),
    "white on the whole bar": (
        _inked(lambda line, places, done, ink: _real_over(line, None, done, ink)),
        "low",
    ),
    "the letters read from the end": (
        _inked(
            lambda line, places, done, ink: _real_over(
                line, places and [run[::-1] for run in places], done, ink
            )
        ),
        "faint",
    ),
    "one finished run of a split bar": (_patch_both("finished_runs", lambda p: []), "faint"),
    "a number in the name's ink": (_number(color="000000"), "number"),
    "a number without its ground": (_number(ground=""), "count"),
    "a number as large as the name": (_number(size=6.0), "number"),
    "a number that is not bold": (_number(bold=False), "number"),
}


@pytest.mark.parametrize("kind", KINDS)
@pytest.mark.parametrize("what", list(BROKEN))
def test_mutation_a_look_that_is_not_the_one_is_named(
    what: str, kind: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    how, rule = BROKEN[what]
    how(monkeypatch)
    assert rule in look.rules(_wrong("ten colours, timeline", kind))


def test_mutation_a_highlight_where_powerpoint_refuses_it_is_named(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """``CT_TextCharacterProperties`` is a sequence: after ``latin`` the file must be repaired."""
    _run_xml(r"(<a:highlight>.*?</a:highlight>)(<a:latin[^>]*/>)", r"\2\1")(monkeypatch)
    with pytest.raises(AssertionError, match="PowerPoint refuses"):
        _wrong("ten colours, timeline", "pptx")


def test_mutation_a_tag_that_reaches_the_letters_beside_it_is_named(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(pdf_mod, "NUMBER_PAD", 0.4)
    assert "close" in look.rules(_wrong("ten colours, timeline", "pdf"))


def _without_the_mark(p: Any, hue: str) -> pp.Grounds:
    return pp.Grounds(pp.finished_runs(p), None, hue)


_real_places, _real_edges = pp._calibri_places, om.calibri_bold_edges
#: ``what of R-A196-6 is broken -> (how, the exports it breaks, the rule)``.
RULE: dict[str, tuple[Callable[[pytest.MonkeyPatch], None], tuple[str, ...], str]] = {
    "the mark is no ground": (_patch_both("bar_grounds", _without_the_mark), KINDS, "faint"),
    "every ink can be read everywhere": (_patch_both("_READABLE", 1.0), KINDS, "faint"),
    "white on the bar beyond the mark": (
        _inked(
            lambda line, places, on, ink: [
                b if b.ground or not on.done else b._replace(color="FFFFFF")
                for b in _real_over(line, places, on, ink)
            ]
        ),
        KINDS,
        "stray",
    ),
    "a letter's side air is ink": (
        lambda m: m.setattr(om, "side_air", lambda ch, face: (0.0, 0.0)),
        KINDS,
        "stray",
    ),
    # lead note: WAS ``test_mutation_kerning_left_out_of_a_letters_place_is_named``, a line of A and
    # V whose first letters turned white one letter further on. A letter has two places now, not one
    # wide one (R-A196-6), so it is judged on the deck, by the guard itself, and at either place
    "kerning left out of a letter's place": (
        lambda m: m.setattr(om, "_KERN_CALIBRI", {}),
        ("pptx",),
        "faint",
    ),
    "kerning taken for certain": (
        lambda m: m.setattr(
            om, "calibri_bold_edges", lambda text: [(a, a) for a, _b in _real_edges(text) or []]
        ),
        ("pptx",),
        "faint",
    ),
    "a finish date placed from the left": (
        lambda m: m.setattr(
            pp,
            "_calibri_places",
            lambda line, pt, x, w, _right: _real_places(line, pt, x, w, False),
        ),
        ("pptx",),
        "faint",
    ),
}


@pytest.mark.parametrize(
    ("what", "kind"), [(what, kind) for what, (_h, kinds, _r) in RULE.items() for kind in kinds]
)
def test_mutation_a_rule_for_a_letters_ink_that_is_not_the_one_is_named(
    what: str, kind: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Each part of R-A196-6 broken in the painter, and named on every seventh step of the sweep."""
    how, _kinds, rule = RULE[what]
    how(monkeypatch)
    assert rule in look.rules(_sweep.__wrapped__("timeline", kind, 7)[0])
