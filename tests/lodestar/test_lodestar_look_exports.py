"""The one look of the % complete in the PowerPoint and the PDF (LODESTAR 2.10, R-A196-1 to 3): the
finished part, its mark, the letters over it and the number, the same in all ten swimlane colours,
read back from the files (``percent_look``) on the ten-colour decks of ``look_kit`` and the eleven
real ones of ``percent_kit``. Each guard has a ``test_mutation_*`` twin that breaks the painter in
memory and is red by name."""

from __future__ import annotations

import inspect
import re
from collections.abc import Callable
from dataclasses import replace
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


def test_the_short_parts_are_shorter_than_two_marks() -> None:
    """In each of the ten colours a finished run under 1 pt, one between 1 and 2 pt that ends inside
    a whole bar and one inside a split bar, on a first piece and on a later one."""
    _page, deck, _want = _deck("short parts, timeline")
    items = [(p, lay.lanes[p.lane].color) for lay in deck.pages for p in lay.items]
    for color in range(10):
        mine = [p for p, c in items if c == color]
        wide = {p.name.rsplit(" ", 1)[0]: pp.finished_runs(p)[-1] for p in mine}
        size = {name: round(b - a, 3) for name, (a, b) in wide.items()}
        assert len(size) == 6 and all(0.5 < w < 3 for w in size.values()), size
        assert sum(w < 2 for w in size.values()) >= 4, size
        later = next(p for p in mine if p.name.startswith("A day after"))
        assert len(later.shaded) == 2 and later.mark is not None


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
    #: how far it may reach into the last point of the finished part, in points, and the most of it
    #: that may lie on that part
    last: float
    part: float
    #: whether its bar has an end mark
    marked: bool


@cache
def _sweep(
    page: str, kind: str, every: int = 1
) -> tuple[tuple[str, ...], tuple[Seen, ...], frozenset[str]]:
    """The end of the finished part moved through a start date, a name and a finish date in steps of
    a tenth of each letter (``every``: every n-th of them), in all ten colours: what is wrong, the
    letters at the ends, and the colours that have an end mark somewhere. A bar is swept through ONE
    of its texts, the first of a swimlane through the start date, the second through the name, the
    third through the finish."""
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
    drawn: set[str] = set()
    for step in range(0, max(map(len, stops)), every):
        moved = lk.swept(deck, lambda n, k=step: stops[n][min(k, len(stops[n]) - 1)])
        bars = [b for b in _bars(_file(page, moved, kind), kind) if b.letters]
        said += [s for s in look.problems(bars, (), near=NEAR[kind]) if "count: " not in s]
        drawn |= {bar.hue for bar in bars if bar.mark}
        for bar in bars:
            for x in (x for x in bar.letters if x.ch != " "):
                end = bar.done[-1][1]
                if not x.x0 < end or not x.x1 > end - 1:
                    continue
                wide = x.places[0][1] - x.places[0][0]
                last = look._share(min(x.places)[0], max(x.places)[1], [(end - 1, end)])
                part = max(look._share(*q, bar.done) for q in x.places) / wide
                seen.append(Seen(bar.hue, x.of, x.inks[0][2], last, part, bool(bar.mark)))
    return tuple(said), tuple(seen), frozenset(drawn)


TEXTS = ("Start date", "Label", "Finish date")


def _items(deck: Any) -> list[Any]:
    return [p for lay in deck.pages for p in lay.items]


@pytest.mark.parametrize("kind", KINDS)
@pytest.mark.parametrize("page", ["timeline", "compare"])
def test_no_letter_is_lost_wherever_the_finished_part_ends(page: str, kind: str) -> None:
    """R-A196-10, in all ten colours, under a name, a start date and a finish date: a letter with a
    tenth of it on the finished part is white, one beyond the part has its bar's own ink, and the
    end mark is missing where a letter would stand on it, or a white one within half a point of it,
    and nowhere else. The same by the pixels
    of the letters: ``test_lodestar_letter_ink.py``."""
    said, seen, _drawn = _sweep(page, kind)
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
def test_no_letter_stands_on_an_end_mark_and_every_other_end_has_one(page: str, kind: str) -> None:
    """R-A196-10, both counted: a letter that reaches into the last point of a finished part leaves
    that part without a mark, in every colour and under every text; and in every colour it is drawn
    somewhere. A letter whose cell touches a mark that is drawn is dark, just beyond it, in Orange,
    Gold or Teal: a white one keeps half a point off (R-A196-13).

    lead note: WAS ``test_a_thin_letter_on_the_end_mark_is_dark_in_every_colour``: a letter with
    half of itself on the white mark had a dark ink (R-A196-6). A "1" had less than half of its box
    there and all of its stem, so 11/6/25 read as 1/6/25. No letter has a third ink any more."""
    _said, seen, drawn = _sweep(page, kind)
    assert not [x for x in seen if x.marked and x.last > 0.07]
    left_out = {(x.hue, x.text) for x in seen if x.last > 0.07}
    assert left_out == {(hue, text) for hue in pp.LANE_PALETTE for text in TEXTS}
    assert {x.ink for x in seen} == {"FFFFFF", "000000"}
    # lead note: WAS a mark beside a letter's cell in all ten colours, more than 30 of them; in
    # seven that letter is white, and melted into it (R-A196-13)
    assert drawn == set(pp.LANE_PALETTE)
    assert {(x.hue, x.ink) for x in seen if x.marked} == {(hue, "000000") for hue in DARK}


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


# ── a name written right to left ──────────────────────────────────────────────────────────────

LTR = "\u200e"


def _labels(data: bytes) -> list[tuple[str, list[list[look.Bit]]]]:
    """``(a label's item, its lines as runs)`` of every label of a PowerPoint, as written."""
    out = []
    for slide in split_paint.slides(data):
        for shape in slide.iter(f"{split_paint.P}sp"):
            cnv = shape.find(f".//{split_paint.P}cNvPr")
            name = "" if cnv is None else cnv.get("name", "")
            if name.startswith("Label: "):
                lines = [look._bits(p) for p in shape.iter(f"{split_paint.A}p")]
                out.append((name.removeprefix("Label: "), lines))
    return out


def test_after_a_name_written_right_to_left_the_number_stands_between_two_marks() -> None:
    """R-A196-8, in the PowerPoint: Arabic, Hebrew, mixed, an Arabic digit; inside, beside, before
    the bar and wrapped. The text without the marks is the layout's own, and the number's run is the
    bare number. The Latin name of the same deck is as it was."""
    _page, deck, want = _deck("right to left, timeline")
    held = {p.name: p for p in _items(deck)}
    assert {bool(p.inside) for p in held.values()} == {True, False}
    assert {p.label_anchor for p in held.values()} == {"start", "end"}
    assert any(p.lines and len(p.lines) > 1 and not p.name.isascii() for p in held.values())
    got = _labels(_file("timeline", deck, "pptx"))
    assert len(got) == len(want) == 70
    for name, lines in got:
        p = held[name]
        said = ["".join(b.text for b in line) for line in lines]
        assert [s.replace(LTR, "") for s in said] == list(p.lines or [p.label])
        assert "".join(said).count(LTR) == (0 if name.isascii() else 2), name
        (runs,) = [[b.text for b in line] for line in lines if any(b.ground for b in line)]
        at = runs.index("33%")
        if not name.isascii():
            assert runs[at - 1] == runs[at + 1] == LTR, name


def test_no_other_text_of_a_powerpoint_holds_such_a_mark() -> None:
    """Every deck but that one, whole: slides, notes, record, alt texts; and that one outside its
    labels, which is where a restore reads the names."""
    for name in (*TEN, *pk.DECKS):
        page, deck, _want = _deck(name)
        for slide in split_paint.slides(_file(page, deck, "pptx")):
            for shape in slide.iter(f"{split_paint.P}sp"):
                for el in shape.iter():
                    texts = [el.text or "", *el.attrib.values()]
                    label = name.startswith("right to left") and el.tag == f"{split_paint.A}t"
                    assert label or not any(LTR in text for text in texts), name


@pytest.mark.parametrize("name", ["\u0645", "a \u05e1 b", "\u0663", "\ufefb", "\u07ca x"])
def test_one_letter_written_right_to_left_is_enough(name: str) -> None:
    tag = pp.number_bit("7%", 6.0)
    line = [pp.Bit(f"{name} ", "0", False), tag, pp.Bit(" +3", "1", True)]
    mark = pp.Bit(LTR, "0", False)
    assert pp.number_set_apart(line, name) == [line[0], mark, tag, mark, line[2]]
    assert pp.number_set_apart(line[:1], name) == line[:1]  # a line without the number
    # a number alone on its line: the marks have no ground of their own
    assert [(b.text, b.ground, b.size) for b in pp.number_set_apart([tag], name)] == [
        (LTR, "", 0.0),
        ("7%", "FFFFFF", tag.size),
        (LTR, "", 0.0),
    ]


def test_every_other_name_leaves_the_line_as_it_is() -> None:
    line = [pp.Bit("x ", "0", False), pp.number_bit("7%", 6.0)]
    for name in (
        "Build 58%",
        "\u00c9cran",
        "\u8bbe\u8ba1",
        "\u0416",
        "\U0001f680",
        "",
        "(a) - 1/2",
    ):
        assert pp.number_set_apart(line, name) == line


def test_the_pdf_keeps_the_number_whole_after_such_a_name() -> None:
    """What it did before, held: the PDF's faces have no such letters, so each is a "?"; everything
    is set from the left and the number is one tag after the name."""
    page, deck, want = _deck("right to left, timeline")
    bars = _bars(_file(page, deck, "pdf"), "pdf")
    assert [t.text for b in bars if b.name != look.LEGEND for t in b.tags] == list(want)
    assert LTR.encode() not in _file(page, deck, "pdf")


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
    assert pp.over_finished(line, None, [], "000000") == line


def test_each_letter_is_cut_where_it_stands_on_every_finished_run() -> None:
    """BY HAND, each letter's ink 5 pt wide from x = 0: the finished runs 0..12 (it ends in the
    third letter) and 26..41 (from the blank to the ninth), so white is 1-3 and 7-9, which is read
    on both grounds; an edge that only touches a letter's is not on it. A blank goes with the letter
    before it, so a run is not cut for one."""
    line = [pp.Bit("abcde fghij", "000000", True)]
    places = [[[(5.0 * i, 5.0 * i + 5.0)] for i in range(11)]]
    got = pp.over_finished(line, places, [(0.0, 12.0), (26.0, 41.0)], "000000")
    assert [(b.text, b.color) for b in got] == [
        ("abc", "FFFFFF"),
        ("de ", "000000"),
        ("fgh", "FFFFFF"),
        ("ij", "000000"),
    ]
    assert all(b.bold for b in got)
    over = pp.over_finished(line, places, [(0.0, 15.0)], "000000")
    assert [b.text for b in over] == ["abc", "de fghij"]


@pytest.mark.parametrize(
    ("done", "want"),
    [
        ([(0, 20)], "FFFFFF"),  # all of it on the finished part
        ([(-9, 5)], "FFFFFF"),  # half of it
        ([(-9, 1)], "FFFFFF"),  # a tenth of its box: up to a quarter of its ink
        ([(-9, 0.4)], "FFFFFF"),
        ([(-9, 0.2)], "000000"),
        ([(-9, 0)], "000000"),  # only touching it
        ([(9.6, 20)], "FFFFFF"),  # from its right, on a split bar's next piece
        ([(9.8, 20)], "000000"),
        ([(-9, 0.2), (9.8, 20)], "FFFFFF"),  # the two together
    ],
)
def test_a_letter_with_a_tenth_of_it_on_the_finished_part_is_white(done: Any, want: str) -> None:
    """BY HAND: one letter, its ink box 10 pt wide from x = 0, on a bar whose own ink is black
    (R-A196-10). On one whose own ink is white it is white everywhere.

    lead note: WAS nineteen cases of a letter on three grounds, the mark one of them, and seven of
    the dark ink on it (R-A196-6 and 9). No mark is drawn under a letter any more, so what is left
    of the rule is this one share."""
    for ink, wanted in (("000000", want), ("FFFFFF", "FFFFFF")):
        got = pp.over_finished([pp.Bit("a", ink, True)], [[[(0.0, 10.0)]]], done, ink)
        assert [b.color for b in got] == [wanted]


@pytest.mark.parametrize("file", ["Carlito-Bold", "LiberationSans-Bold"])
def test_the_share_that_turns_a_letter_white_is_never_a_tenth_of_its_ink(file: str) -> None:
    """Why the share of the BOX is so small: of every letter of both faces, drawn from the font
    file, no more than a tenth of the ink lies in that much of the box, from its left or its right.
    A tenth of the box holds a quarter of an "L"."""
    font = {f.stem: f for f in (CARLITO, LIBERATION)}[file]
    try:
        from PIL import Image, ImageDraw, ImageFont
    except ImportError:
        pytest.skip("Pillow is not installed: nothing here draws a font's letters")
    if not font.exists():
        pytest.skip(f"{font.name} is not installed")
    face, most = ImageFont.truetype(str(font), 400), {}
    for ch in map(chr, range(0x21, 0x7F)):
        page = Image.new("L", (700, 700))
        ImageDraw.Draw(page).text((100, 100), ch, font=face, fill=255)
        ink = page.crop(page.getbbox())
        every = sum(ink.histogram()[128:])
        for share in (pp._ON_PART, 0.1):
            wide = max(1, int(share * ink.width))
            for side in ((0, 0, wide, ink.height), (ink.width - wide, 0, ink.width, ink.height)):
                part = sum(ink.crop(side).histogram()[128:]) / every
                most[share] = max(most.get(share, 0.0), part)
    assert most[pp._ON_PART] < 0.1 and most[0.1] > 0.2, most


#: The hues whose own ink is white.
WHITE = ("2E5C9A", "3A7D44", "7B3F9E", "A0334F", "556B2F", "4A6FA5", "8C6D46")


@pytest.mark.parametrize("kind", KINDS)
@pytest.mark.parametrize("page", ["timeline", "compare"])
def test_the_seven_white_inked_colours_choose_letter_for_letter_alike(page: str, kind: str) -> None:
    """The same slides with every swimlane in one colour, the end of the finished part moved through
    every text: each letter's ink in Green, Steel and Brown is the one it has in Blue, and it is
    white (R-A196-10; until then a letter on the end mark was dark)."""
    assert {ink for _ch, _x, ink in _choices(page, kind, WHITE[0], 3)} == {"FFFFFF"}
    assert all(
        _choices(page, kind, hue, 3) == _choices(page, kind, WHITE[0], 3) for hue in WHITE[1:]
    )


@cache
def _choices(page: str, kind: str, hue: str, every: int) -> tuple[tuple[str, float, str], ...]:
    state = lk.timeline(lk.SWEPT) if page == "timeline" else lk.compare(lk.SWEPT)
    deck, color = kit.deck_of(state, page), pp.LANE_PALETTE.index(hue)
    pages = [replace(q, lanes=[replace(n, color=color) for n in q.lanes]) for q in deck.pages]
    deck = replace(deck, pages=type(deck.pages)(pages))
    first = [b for b in _bars(_file(page, deck, kind), kind) if b.letters]
    out: list[tuple[str, float, str]] = []
    for step in range(0, 100, every):
        ends = [
            b.letters[0].x0 + (b.letters[-1].x1 - b.letters[0].x0) * (step + n / 30) / 100
            for n, b in enumerate(first)
        ]
        moved = lk.swept(deck, lambda n, at=ends: at[n])
        bars = [b for b in _bars(_file(page, moved, kind), kind) if b.letters]
        assert {b.hue for b in bars} == {hue}
        out += [(x.ch, x.x0, x.inks[0][2]) for b in bars for x in b.letters]
    return tuple(out)


def test_a_letter_that_may_stand_in_two_places_is_judged_by_its_worse_one() -> None:
    """BY HAND, a letter 10 pt wide on a bar whose own ink is black: white where one of its places
    lies on the finished part, whichever it is, and black where none does.

    lead note: WAS three cases of the better of two inks on three grounds (R-A196-6)."""
    for spots, want in (
        ([(9.0, 19.0), (12.0, 22.0)], "FFFFFF"),
        ([(10.0, 20.0), (12.0, 22.0)], "000000"),
    ):
        for places in (spots, spots[::-1]):
            line = [pp.Bit("a", "000000", True)]
            got = pp.over_finished(line, [[places]], [(0.0, 10.0)], "000000")
            assert got[0].color == want, (spots, places)


@pytest.mark.parametrize("name", [*TEN, "his 18 tasks"])
@pytest.mark.parametrize("kind", KINDS)
def test_the_mark_is_left_out_exactly_where_a_letter_would_stand_on_it(
    name: str, kind: str
) -> None:
    """From the files of the decks as they are, both counted: ``percent_look`` works out by itself
    where each letter stands (``crossed``, ``bare``), and the painter's own rule says the same. A
    finished bar and one with no finished part have no mark.

    lead note: WAS ``test_the_mark_a_text_is_judged_on_is_the_mark_that_is_painted``: a mark
    wherever the finished part stops short."""
    page, deck, _want = _deck(name)
    bars = [b for b in _bars(_file(page, deck, kind), kind) if b.name != look.LEGEND]
    assert [s for b in bars for s in look._ends(b, b.name)] == []
    setter = pp._calibri_places if kind == "pptx" else pdf_mod._letter_places
    painted = {b.name: b.mark for b in bars if b.mark}
    whole = {p.name for p in _items(deck) if p.x0 is not None and pp.finished_mark(p)}
    told = {
        p.name: pp.end_mark(lay, p, setter)
        for lay in deck.pages
        for p in lay.items
        if p.x0 is not None
    }
    assert set(painted) == {who for who, mark in told.items() if mark} <= whole
    for who, mark in painted.items():
        assert mark == [pytest.approx(told[who], abs=0.02)], who
    assert (len(painted), len(whole) - len(painted)) == MARKS[name][kind]


#: ``deck -> file -> (end marks drawn, left out)``, counted by ``percent_look``'s own reading. The
#: two files' faces differ: a name in the PowerPoint may stand in more places than one.
#: lead note: WAS (45, 6) on the first deck in both files. "Both dates inside" begins less than half
#: a point after the finished part and is white in seven colours, and in Rose an "n" of the PDF ends
#: less than a tenth before the mark (R-A196-13)
MARKS = {
    "ten colours, timeline": {"pptx": (38, 13), "pdf": (37, 14)},
    "ten colours, compare": {"pptx": (38, 13), "pdf": (38, 13)},
    "split bars, timeline": {"pptx": (0, 20), "pdf": (10, 10)},
    "short parts, timeline": {"pptx": (50, 10), "pdf": (50, 10)},
    "right to left, timeline": {"pptx": (13, 3), "pdf": (14, 2)},
    # lead note (2026-12-28, ADR-0598): WAS (5, 0) in both; his two summaries in progress have an
    # end mark each, and in the PDF a letter of 5570's name stands on it
    "his 18 tasks": {"pptx": (7, 0), "pdf": (6, 1)},
}


def _placed_at(*at: tuple[float, float]) -> pp.Setter:
    """A face whose letters all stand at ``at``."""
    return lambda line, pt, x, w, align: [[list(at) for _ch in bit.text] for bit in line]


def _one_bar(hue: str = WHITE[0], **change: Any) -> tuple[Any, Any]:
    """The first bar of the ten colours with a name inside and no date, finished to x = 200; its
    swimlane painted in ``hue``."""
    _page, deck, _want = _deck("ten colours, timeline")
    lay = deck.pages[0]
    color = pp.LANE_PALETTE.index(hue)
    lay = replace(lay, lanes=[replace(lane, color=color) for lane in lay.lanes])
    p = next(p for p in lay.items if p.inside and p.percent_label and p.progress_x is not None)
    bare = {"start_label": "", "finish_label": "", "x0": 100.0, "x1": 300.0, "progress_x": 200.0}
    return lay, replace(p, **{**bare, **change})


@pytest.mark.parametrize(
    ("at", "white", "dark"),
    [
        # before the mark a letter lies on the finished part: it is white in every colour
        ([(190.0, 198.5)], True, True),
        ([(190.0, 198.51)], False, False),
        ([(190.0, 199.0)], False, False),
        ([(190.0, 199.04)], False, False),
        ([(190.0, 199.06)], False, False),
        ([(199.4, 199.6)], False, False),
        # beyond it, it is in its bar's own ink: a dark one may touch the mark, a white one not
        ([(199.94, 210.0)], False, False),
        ([(199.96, 210.0)], False, True),
        ([(200.49, 210.0)], False, True),
        ([(200.5, 210.0)], True, True),
        # so thin that what of it touches the mark turns it white
        ([(199.96, 200.96)], False, False),
        ([(199.96, 200.96), (200.1, 201.1)], False, False),  # at one of its places
        ([(190.0, 198.0), (201.0, 209.0)], False, False),  # it may stand anywhere between the two
        ([(201.0, 209.0), (190.0, 198.0)], False, False),
        ([(190.0, 196.0), (192.0, 198.0)], True, True),
        ([(190.0, 196.0), (192.6, 198.6)], False, False),
        ([(200.4, 209.0), (202.0, 211.0)], False, True),
    ],
)
def test_a_letter_that_reaches_into_the_mark_takes_it_away(
    at: Any, white: bool, dark: bool
) -> None:
    """BY HAND: the mark is 199 to 200, and every letter of the bar's name stands at ``at``, in the
    seven colours whose own ink is ``white`` and in the three whose own is ``dark``: more than 0.05
    pt of a letter in it leaves it out (R-A196-10), and so does a white letter less than half a
    point from it, on either side (R-A196-13).

    lead note: WAS nine cases alike in every colour, drawn beside a white letter that touched it
    (190 to 199, 199.04 and, on white-inked bars, from 199.96): R-A196-13, the lead, 2026-12-26."""
    assert {*WHITE, *DARK} == set(pp.LANE_PALETTE)
    for hue in pp.LANE_PALETTE:
        lay, p = _one_bar(hue)
        drawn = dark if hue in DARK else white
        assert pp.end_mark(lay, p, _placed_at(*at)) == ((199.0, 200.0) if drawn else None), hue


def test_a_slide_laid_out_without_dates_at_its_bars_is_white_inside_every_bar() -> None:
    """BY HAND: there every text inside a bar is white, in Orange too (``inside_ink``), so a letter
    that touches the mark takes it away."""
    lay, p = _one_bar(ORANGE)
    at = _placed_at((200.2, 210.0))
    assert pp.end_mark(lay, p, at) == (199.0, 200.0)
    assert pp.end_mark(replace(lay, date_runs=False), p, at) is None


def test_what_takes_the_mark_away_is_a_letter_inside_the_bar() -> None:
    """BY HAND. The number's tag does not, nor a blank, nor a text beside the bar, nor one of a
    known width elsewhere; a date does, and a run after a compared bar's name; a text that cannot be
    placed does with its whole cell. A bar finished to its end has no mark at all."""
    lay, p = _one_bar()
    on, off = (199.2, 199.8), (120.0, 130.0)

    def only(chars: str, tags: bool = False) -> pp.Setter:
        return lambda line, pt, x, w, align: [
            [[on if (ch in chars and bool(b.ground) == tags) else off] for ch in b.text]
            for b in line
        ]

    assert pp.end_mark(lay, p, only("0123456789%", tags=True)) == (199.0, 200.0)
    assert pp.end_mark(lay, p, only(" ")) == (199.0, 200.0)
    assert pp.end_mark(lay, p, only(p.name[0])) is None
    assert pp.end_mark(lay, replace(p, inside=False), only(p.name[0])) == (199.0, 200.0)
    dates = {"start_label": "~", "start_x": 1.0, "start_w": 9.0}
    for inside in (True, False):
        dated = replace(p, **dates, start_anchor="start", start_inside=inside)
        assert (pp.end_mark(lay, dated, only("~")) is None) == inside
        dated = replace(p, finish_label="~", finish_x=1.0, finish_w=9.0, finish_inside=inside)
        assert (pp.end_mark(lay, dated, only("~")) is None) == inside
    assert pp.end_mark(lay, replace(p, progress_x=p.x1), _placed_at(on)) is None

    def unknown(line: Any, pt: float, x: float, w: float, align: str) -> None:
        return None

    # lead note: WAS up to 0.05 pt into the mark. Such a text is white as a whole, so its cell ends
    # half a point off, in every colour (R-A196-13)
    for hue in (WHITE[0], ORANGE):
        lay, p = _one_bar(hue)
        for x, wide, drawn in ((150, 48.5, 1), (150, 48.6, 0), (200.5, 49, 1), (200.4, 49, 0)):
            cell = replace(p, label_x=float(x), label_w=float(wide))
            assert pp.end_mark(lay, cell, unknown) == ((199.0, 200.0) if drawn else None), hue
    _page, deck, _want = _deck("ten colours, compare")
    lay = deck.pages[0]
    p = next(p for p in lay.items if p.inside and p.x0 is not None)
    p = replace(p, start_label="", finish_label="", x0=100.0, x1=300.0, progress_x=200.0)
    for run in ("delta", "slack"):
        assert pp.end_mark(lay, p, only("~")) == (199.0, 200.0)
        assert pp.end_mark(lay, replace(p, **{run: "+3~"}), only("~")) is None


def test_a_line_is_placed_from_the_end_it_is_aligned_to_each_run_at_its_own_size() -> None:
    """BY HAND from the font's advances: digits 0.507 em, a blank 0.226, no pair of digits kerned.
    "11 " at 10 pt, a "1" at 5 pt, " 1" at 10: 5.07 + 5.07 + 2.26, 2.535, 2.26 + 5.07 = 22.265."""
    line = [pp.Bit("11 ", "0", True), pp.Bit("1", "0", True, 5.0, "F"), pp.Bit(" 1", "0", True)]
    want = [[0.0, 5.07, 10.14], [12.4], [14.935, 17.195]]
    # lead note: a place is the letter's INK now (R-A196-6), WAS its cell with 0.25 pt of doubt: a
    # "1" stands 0.067 em from its cell's left and 0.038 from its right, a blank has no air
    air = [[0.67, 0.67, 0.0], [0.335], [0.0, 0.67]]
    # lead note: every place is 1.5 % of its way from that end further in or out now (LibreOffice
    # rounds the type size and the widths, R-A196-10), WAS at the font's own widths both times
    for align in ("l", "r"):
        places = pp._calibri_places(line, 10.0, 100.0, 50.0, align)
        assert places is not None
        for end, k in ((0, 0.985), (1, 1.015)):  # kerned and tightest, not kerned and widest
            x = 100.0 if align == "l" else 150.0 - 22.265 * k
            got = [[spots[end][0] - x for spots in run] for run in places]
            inked = [
                [(a + b) * k for a, b in zip(*two, strict=True)]
                for two in zip(want, air, strict=True)
            ]
            assert got == [pytest.approx(run, abs=1e-6) for run in inked], align
            assert places[-1][-1][end][1] == pytest.approx(x + (22.265 - 0.38) * k)


def test_a_kerned_line_has_two_places_a_letter_from_the_end_it_is_aligned_to(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """BY HAND, "AV" at 10 pt: A 0.606 em (air 0.002 and 0), V 0.591 (no air), the pair -0.051. From
    the left the A has one place and the V two; from the right the V has one and the A two."""
    monkeypatch.setattr(pp, "_DRIFT", 0.0)  # that share is the test above's
    line = [pp.Bit("AV", "0", True)]
    a, v = pp._calibri_places(line, 10.0, 0.0, 50.0, "l")[0]  # type: ignore[index]
    assert a == [pytest.approx((0.02, 6.06))] * 2
    assert v == [pytest.approx((5.55, 11.46)), pytest.approx((6.06, 11.97))]
    a, v = pp._calibri_places(line, 10.0, 0.0, 50.0, "r")[0]  # type: ignore[index]
    assert v == [pytest.approx((44.09, 50.0))] * 2
    assert a == [pytest.approx((38.56, 44.6)), pytest.approx((38.05, 44.09))]


def test_the_pdfs_letters_have_one_place_squeezed_with_their_line() -> None:
    """BY HAND in Helvetica-Bold at 10 pt: "l" 0.278 em (air 0.070 and 0.071), "1" 0.556 (0.063 and
    0.028): 8.34 pt; in a cell of 4.17 pt all of it is half as wide."""
    line = [pp.Bit("l1", "0", True)]
    for wide, k in ((50.0, 1.0), (4.17, 0.5)):
        ((one, two),) = pdf_mod._letter_places(line, 10.0, 100.0, wide, "l")
        assert one == [pytest.approx((100 + 0.7 * k, 100 + 2.07 * k))]
        assert two == [pytest.approx((100 + 3.41 * k, 100 + 8.06 * k))]


def test_a_name_whose_letters_cannot_be_placed_is_white_as_a_whole() -> None:
    """Arabic, Chinese, an emoji: Calibri's advances say nothing of them. White is 3.25:1 at least
    on every bar; the bar's own black would be 1.2:1 over the finished part."""
    for name in ("\u0645\u0631\u062d\u0628\u0627", "\u8bbe\u8ba1", "Go \U0001f680"):
        line = [pp.Bit(f"{name} ", "000000", True), pp.number_bit("58%", 6.0)]
        places = pp._calibri_places(line, 6.0, 10.0, 80.0, "l")
        assert places is None
        got = pp.over_finished(line, places, [(0.0, 12.0)], "000000")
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
    # lead note: the names written right to left are left out: no table here has their letters, and
    # a text that holds one is not placed at all (R-A196-8); WAS every deck, before that one was
    decks = [_deck(name)[1] for name in (*TEN, *pk.DECKS) if not name.startswith("right to left")]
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
            # lead note: WAS without the font's ligatures: LibreOffice sets them, and the letter
            # after one stands further left (R-A196-10)
            moved = font.getlength(q) - font.getlength(q, features=["-kern", "-liga"])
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


def _source(owner: Any, name: str, old: str, new: str) -> Callable[[pytest.MonkeyPatch], None]:
    """A function of a painter written anew, ``old`` turned into ``new``, wherever it is asked."""
    real = getattr(owner, name)
    held: dict[str, Any] = {}

    def go(m: pytest.MonkeyPatch) -> None:
        text = inspect.getsource(real)
        assert text.count(old) == 1, (name, old)
        # "<...>" is no file: under a bare name the coverage report of CI looked for one and failed
        exec(compile(text.replace(old, new), f"<{name}>", "exec"), vars(owner), held)
        for module in (pp, pdf_mod):
            if getattr(module, name, None) is real:
                m.setattr(module, name, held[name])

    return go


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
    "no finished run known to the letters": (_patch_both("finished_runs", lambda p: []), "faint"),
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


@pytest.mark.parametrize(("what", "value"), [("NUMBER_H", 0.5), ("NUMBER_H", 1.6)])
def test_mutation_a_ground_of_another_height_is_named(
    what: str, value: float, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The PDF's own box: at half its height the digits stand half on the bar, dark on dark."""
    monkeypatch.setattr(pdf_mod, what, value)
    assert "count" in look.rules(_wrong("ten colours, timeline", "pdf"))


@pytest.mark.parametrize("up", [0.35, 1.2])
def test_mutation_a_ground_that_is_not_about_its_digits_is_named(
    up: float, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(pdf_mod, "NUMBER_UP", up)
    assert "count" in look.rules(_wrong("ten colours, timeline", "pdf"))


def test_mutation_a_glow_left_on_the_tag_is_named(monkeypatch: pytest.MonkeyPatch) -> None:
    real = pp._run
    monkeypatch.setattr(
        pp, "_run", lambda t, s, c, b, glow=False, on="": real(t, s, c, b, glow or bool(on), on)
    )
    said = [s for s in _wrong("ten colours, timeline", "pptx") if s.endswith("glows")]
    assert len(said) > 50


#: ``what of R-A196-7 is broken -> (how, the exports it breaks, the rule)``.
ENDS: dict[str, tuple[Callable[[pytest.MonkeyPatch], None], tuple[str, ...], str]] = {
    "the mark a whole point on every run": (
        _source(pp, "finished_mark", "max(mark[0], (a + b) / 2), b", "max(mark[0], a), b"),
        KINDS,
        "mark",
    ),
    "the mark half of every run": (
        _source(pp, "finished_mark", "max(mark[0], (a + b) / 2), b", "(a + b) / 2, b"),
        KINDS,
        "mark",
    ),
    "a split bar's mark as its layout has it": (
        _source(
            pp,
            "finished_mark",
            "    mark = p.mark\n",
            "    mark = p.mark\n    if mark: return mark\n",
        ),
        KINDS,
        "mark",
    ),
    "the bar's white edge over a short part": (
        lambda m: m.setattr(pdf_mod, "_done_edge", lambda run, mark: "FFFFFF"),
        ("pdf",),
        "hidden",
    ),
}


@pytest.mark.parametrize(
    ("what", "kind"), [(what, kind) for what, (_h, kinds, _r) in ENDS.items() for kind in kinds]
)
def test_mutation_an_end_mark_that_hides_the_finished_part_is_named(
    what: str, kind: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    how, _kinds, rule = ENDS[what]
    how(monkeypatch)
    said = _wrong("short parts, timeline", kind)
    assert rule in look.rules(said)
    if "split" not in what:  # in every one of the ten colours
        assert {hue for hue in pp.LANE_PALETTE for s in said if f"on {hue}" in s} == set(
            pp.LANE_PALETTE
        )


def _name_over_it() -> Any:
    """The bars done for a day or two, each name inside its bar moved to the bar's very start: the
    layout leaves room there, so no text of a real slide stands on so short a part."""
    deck = _deck("short parts, timeline")[1]
    pages = [
        replace(q, items=[replace(p, label_x=p.x0) if p.inside else p for p in q.items])
        for q in deck.pages
    ]
    assert sum(bool(p.inside) for q in pages for p in q.items) > 20
    return replace(deck, pages=type(deck.pages)(pages))


@pytest.mark.parametrize("kind", KINDS)
def test_a_text_over_a_short_part_leaves_its_narrow_mark_out(kind: str) -> None:
    """lead note: WAS that the text is judged on the narrow mark (R-A196-6); it takes it away."""
    bars = _bars(_file("timeline", _name_over_it(), kind), kind)
    assert look.problems(bars, _deck("short parts, timeline")[2], near=NEAR[kind]) == []
    assert 10 < sum(bool(b.mark) for b in bars) < 50


def test_a_finished_part_with_room_keeps_its_white_edge() -> None:
    """BY HAND: a run of 3 pt with a mark of 1 shows 1.75 of 3 inside the edge, one of 2.4 shows
    1.15 of 2.4; a run the mark does not close is no short part."""
    assert pdf_mod._done_edge((0.0, 3.0), (2.0, 3.0)) == "FFFFFF"
    assert pdf_mod._done_edge((0.0, 2.4), (1.4, 2.4)) is None
    assert pdf_mod._done_edge((0.0, 1.0), (4.0, 5.0)) == "FFFFFF"
    assert pdf_mod._done_edge((0.0, 1.0), None) == "FFFFFF"


_real_places, _real_edges = pp._calibri_places, om.calibri_bold_edges


def _end(old: str, new: str) -> Callable[[pytest.MonkeyPatch], None]:
    return _source(pp, "end_mark", old, new)


#: ``what of R-A196-10 and 13 is broken -> (how, the exports it breaks, the rule)``.
#: lead note: WAS the parts of R-A196-6 and 9 (the mark no ground, every ink read everywhere, the
#: dark ink read on every bar); those that are parts of R-A196-10 too stand here as they were.
RULE: dict[str, tuple[Callable[[pytest.MonkeyPatch], None], tuple[str, ...], str]] = {
    "the mark drawn whatever stands there": (
        _patch_both("end_mark", lambda lay, p, places: pp.finished_mark(p)),
        KINDS,
        "crossed",
    ),
    "no mark at all": (_patch_both("end_mark", lambda lay, p, places: None), KINDS, "bare"),
    "the dates do not count": (_end("        if inside\n", "        if False\n"), KINDS, "crossed"),
    "the names do not count": (_end("    if p.inside:", "    if False:"), KINDS, "crossed"),
    "a blank counts as a letter": (_end("if not ch.isspace()", "if True"), KINDS, "bare"),
    "a mark left out where a letter is near it": (_patch_both("_ON_MARK", -0.5), KINDS, "bare"),
    "the last place of a letter alone": (
        _end("(min(at)[0], max(at)[1], light)", "(*max(at), light)"),
        ("pptx",),
        "crossed",
    ),
    # R-A196-13
    "a white letter as near the mark as a dark one": (
        _patch_both("_OFF_MARK", 0.05),
        KINDS,
        "crossed",
    ),
    "a white letter kept a whole point off": (_patch_both("_OFF_MARK", 1.0), KINDS, "bare"),
    "a white letter near it after the mark alone": (
        _end("b + off > mark[0]", "b - _ON_MARK > mark[0]"),
        KINDS,
        "crossed",
    ),
    "a white letter near it before the mark alone": (
        _end("a - off < mark[1]", "a + _ON_MARK < mark[1]"),
        KINDS,
        "crossed",
    ),
    "a dark letter kept off it like a white one": (
        _end("light = white or", "light = True or"),
        KINDS,
        "bare",
    ),
    "a third of a letter on the finished part": (_patch_both("_ON_PART", 0.33), KINDS, "faint"),
    "white on the bar beyond the finished part": (
        _inked(
            lambda line, places, done, ink: [
                b if b.ground or not done else b._replace(color="FFFFFF")
                for b in _real_over(line, places, done, ink)
            ]
        ),
        KINDS,
        "stray",
    ),
    "a letter's side air is ink": (
        lambda m: m.setattr(om, "side_air", lambda ch, face: (0.0, 0.0)),
        KINDS,
        "bare",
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
        "crossed",
    ),
    "every letter where the font puts it": (_patch_both("_DRIFT", 0.0), ("pptx",), "crossed"),
    # the two of verifier 5 (the finish date alone, its label as it is): alive on 3e8ff90.
    # lead note: WAS "faint", these two and the last: the letters are taken as further left than
    # they stand, so white goes too far, and white is right on both grounds now (R-A196-10)
    "a finish date's letters placed from the left in the PowerPoint": (
        _source(pp, "_dates", "x, w, align)\n            line", 'x, w, "l")\n            line'),
        ("pptx",),
        "stray",
    ),
    "a finish date's letters placed from the left in the PDF": (
        _source(
            pdf_mod, "_dates", "x, w, align)\n            line", 'x, w, "stray")\n            line'
        ),
        ("pdf",),
        "stray",
    ),
    # ``_NEAR`` until R-A196-6: a letter that near the finished part was white
    "a letter 2.5 pt beyond the finished part taken as on it": (
        _inked(
            lambda line, places, done, ink: _real_over(
                line, places, [(a, b + 2.5) for a, b in done], ink
            )
        ),
        KINDS,
        "stray",
    ),
    "a finish date placed from the left": (
        lambda m: m.setattr(
            pp,
            "_calibri_places",
            lambda line, pt, x, w, _align: _real_places(line, pt, x, w, "l"),
        ),
        ("pptx",),
        "crossed",
    ),
}


@pytest.mark.parametrize(
    ("what", "kind"), [(what, kind) for what, (_h, kinds, _r) in RULE.items() for kind in kinds]
)
def test_mutation_a_rule_for_a_letters_ink_that_is_not_the_one_is_named(
    what: str, kind: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Each part of R-A196-10 and 13 broken in the painter, named on every third step of the sweep.

    lead note: WAS every seventh. White letters keep half a point off now, so a mark is drawn at
    fewer of the steps, and two parts were named on none of them. "Half a point of a letter on the
    mark" went to the case by hand below: what may reach that far is a dark letter alone, with less
    than a thirtieth of itself, and no step of this sweep has one (R-A196-13)."""
    how, _kinds, rule = RULE[what]
    how(monkeypatch)
    assert rule in look.rules(_sweep.__wrapped__("timeline", kind, 3)[0])


def test_mutation_a_dark_letter_half_a_point_into_the_mark_is_drawn_over(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """A dark "m" of 14 pt may reach 0.3 pt into the mark and stay dark: the case by hand
    (:func:`test_a_letter_that_reaches_into_the_mark_takes_it_away`) is what holds it back."""
    lay, p = _one_bar(ORANGE)
    at = _placed_at((199.94, 210.0))
    assert pp.end_mark(lay, p, at) is None
    monkeypatch.setattr(pp, "_ON_MARK", 0.5)
    assert pp.end_mark(lay, p, at) == (199.0, 200.0)
