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
from typing import Any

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


def test_a_bar_with_no_finished_part_is_written_as_before() -> None:
    """The runs of an inside text are given back as they are, delta's colour and all."""
    line = [pp.Bit("Name", "FFFFFF", True), pp.Bit(" +3 cal d", "B3261E", True)]
    assert pp.over_finished(line, None, [], "000000") == line


def test_each_letter_is_cut_where_it_stands_on_every_finished_run() -> None:
    """BY HAND, each letter 5 pt wide from x = 0: the finished runs 0..12 (it ends in the third
    letter) and 26..41 (from the blank to the ninth), so white is 1-3 and 7-9; an edge
    that only touches a letter's is not on it. A blank goes with the letter before
    it, so a run is not cut for one."""
    line = [pp.Bit("abcde fghij", "000000", True)]
    places = [[(5.0 * i, 5.0 * i + 5.0) for i in range(11)]]
    done = [(0.0, 12.0), (26.0, 41.0)]
    got = pp.over_finished(line, places, done, "000000")
    assert [(b.text, b.color) for b in got] == [
        ("abc", "FFFFFF"),
        ("de ", "000000"),
        ("fgh", "FFFFFF"),
        ("ij", "000000"),
    ]
    assert all(b.bold for b in got)
    over = pp.over_finished(line, places, [(0.0, 15.0)], "000000")
    assert [b.text for b in over] == ["abc", "de fghij"]


def test_a_line_is_placed_from_the_end_it_is_aligned_to_each_run_at_its_own_size() -> None:
    """BY HAND from the font's advances: digits 0.507 em, a blank 0.226, no pair of digits kerned.
    "11 " at 10 pt, a "1" at 5 pt, " 1" at 10: 5.07 + 5.07 + 2.26, 2.535, 2.26 + 5.07 = 22.265."""
    line = [pp.Bit("11 ", "0", True), pp.Bit("1", "0", True, 5.0, "F"), pp.Bit(" 1", "0", True)]
    want = [[0.0, 5.07, 10.14], [12.4], [14.935, 17.195]]
    for right, x in ((False, 100.0), (True, 100.0 + 50.0 - 22.265)):
        places = pp._calibri_places(line, 10.0, 100.0, 50.0, right)
        assert places is not None
        got = [[(a + pp._NEAR - x) for a, _b in run] for run in places]
        assert got == [pytest.approx(run, abs=1e-6) for run in want], right
        assert places[-1][-1][1] - pp._NEAR == pytest.approx(x + 22.265)


def test_a_name_whose_letters_cannot_be_placed_is_white_as_a_whole() -> None:
    """Arabic, Chinese, an emoji: Calibri's advances say nothing of them. White is 3.25:1 at least
    on every bar; the bar's own black would be 1.2:1 over the finished part."""
    for name in ("\u0645\u0631\u062d\u0628\u0627", "\u8bbe\u8ba1", "Go \U0001f680"):
        line = [pp.Bit(f"{name} ", "000000", True), pp.number_bit("58%", 6.0)]
        places = pp._calibri_places(line, 6.0, 10.0, 80.0, False)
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


def test_kerning_makes_a_letters_place_a_span_never_a_point() -> None:
    """``AVAVAV``: each letter's left edge may lie up to its pairs' tightening further left, and no
    letter's lies outside the span of the plain advances and the kerned ones."""
    edges = om.calibri_bold_edges("AVAV")
    assert edges is not None
    plain = [0.0, 0.606, 1.197, 1.803, 2.394]
    assert [round(b, 3) for _a, b in edges] == plain
    assert all(a <= b for a, b in edges) and edges[3][0] < plain[3] - 0.1
    wide = om.calibri_bold_edges("(j")  # a pair this face WIDENS
    assert wide is not None and wide[1][1] > 0.312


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


def test_mutation_kerning_left_out_of_a_letters_place_is_named(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Placed by the plain advances alone, a letter the finished part ends in would stay in the
    bar's ink where the program kerns it back over the part."""
    line = [pp.Bit("AVAVAVAVAVAV", "000000", True)]
    done = [(0.0, 36.0)]
    first = pp.over_finished(line, pp._calibri_places(line, 6.0, 0.0, 60.0, False), done, "000000")
    monkeypatch.setattr(om, "_KERN_CALIBRI", {})
    plain = pp.over_finished(line, pp._calibri_places(line, 6.0, 0.0, 60.0, False), done, "000000")
    assert len(first[0].text) > len(plain[0].text)
