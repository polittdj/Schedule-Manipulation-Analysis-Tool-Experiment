"""The lines between the swimlanes (LODESTAR 2.9, R-A193-4 and 16), on every slide of a deck.

The operator said yes on 2026-12-23 to a thin grey line between every two swimlanes, and under the
last one only when it is White. The layout says where they stand and every painter draws them from
there. Judged here from the swimlanes' own edges and the data-date caption's ink, never from the
rule itself; read back out of the PowerPoint and the PDF of decks of several slides. What the pages
paint is held by ``tests/lodestar/test_lodestar_lane_grounds_browser.py`` and
``tests/web/test_onepager_page_space_browser.py``, the files' colour and reach by
``test_onepager_lane_grounds.py``.

No test uses ``as_2_8_1`` but the one that holds the helper itself: this module is a partner of the
byte pins that do.
"""

from __future__ import annotations

import io
import json
import re
import zipfile
from collections.abc import Callable, Iterator
from itertools import pairwise
from typing import Any

import pytest

from reports import deck_population as pop
from reports.test_onepager_band_tints import BAND, NAME_BLOCK, _tint
from reports.test_onepager_lane_grounds import (
    PICKED,
    RULE,
    _export,
    _hexed,
    _pdf_ops,
    _pptx_shapes,
)
from schedule_forensics.reports import onepager as op
from schedule_forensics.reports import onepager_compare as oc
from schedule_forensics.reports import pdf, pptx
from schedule_forensics.web.onepager import onepager_deck
from schedule_forensics.web.onepager_compare import onepager_compare_deck

#: The PDF's page height in points, a line's width, and how far under the last swimlane's band the
#: ink of the data-date caption begins: its baseline is 5.5 under, its tallest glyph (the slash)
#: 0.737 of its 6 pt.
PAGE_H, WIDTH, CAPTION_INK = 540.0, 0.6, 5.5 - 0.737 * 6


def _deck(case: Any, white: bool) -> Any:
    """A case's deck, as it comes or with the last swimlane of every slide White."""
    st, today = pop.session(case), pop.today(case)
    seam = onepager_compare_deck if case.kind == "compare" else onepager_deck
    deck = seam(st, today)
    if deck is None or not white:
        return deck
    last = {op.colour_key(page.lanes[-1].name) for page in deck.pages}
    st.onepager_lane_grounds = tuple(sorted((key, "White") for key in last))
    return seam(st, today)


def _decks(step: int) -> Iterator[tuple[str, Any]]:
    """Every ``step``-th case's deck; every other one of them with its last swimlane White."""
    for n, case in enumerate(pop.deck_cases()[::step]):
        deck = _deck(case, bool(n % 2))
        if deck is not None:
            yield case.ident, deck


def _json(lay: Any) -> dict[str, Any]:
    to = oc.compare_layout_json if isinstance(lay, oc.CompareLayout) else op.layout_json
    return dict(json.loads(json.dumps(to(lay))))


def _problems(slide: dict[str, Any]) -> list[str]:
    """What is wrong with one slide's lines, from its JSON alone."""
    lanes, got = slide["lanes"], slide.get("dividers")
    want = [[i, (a["y1"] + b["y0"]) / 2] for i, (a, b) in enumerate(pairwise(lanes))]
    white = lanes[-1].get("ground") == "White"
    out = [] if got is None or got else ["an empty key"]
    got = got or []
    between = [d for d in got if d[0] < len(lanes) - 1]
    if [i for i, _y in between] != [i for i, _y in want]:
        out.append(f"lines under {[i for i, _y in between]} of {len(lanes)} swimlanes")
    elif [y for _i, y in between] != pytest.approx([y for _i, y in want], abs=1e-6):
        out.append("a line off the middle of its gap")
    under = [y for i, y in got if i == len(lanes) - 1]
    if len(under) != white:
        out.append(f"{len(under)} under a last swimlane that is {'' if white else 'not '}White")
    for y in under:
        if y - WIDTH / 2 < lanes[-1]["y1"]:
            out.append("the last line is on its swimlane")
        if y + WIDTH / 2 > lanes[-1]["y1"] + CAPTION_INK:
            out.append("the last line cuts the data-date caption")
    return out


def test_every_slide_of_a_deck_has_a_line_between_every_two_swimlanes() -> None:
    seen = {"slides": 0, "lines": 0, "white last": 0, "later slides": 0, "one swimlane": 0}
    for ident, deck in _decks(7):
        for k, lay in enumerate(deck.pages):
            slide = _json(lay)
            assert _problems(slide) == [], (ident, k)
            seen["slides"] += 1
            seen["lines"] += len(slide.get("dividers", []))
            seen["white last"] += slide["lanes"][-1].get("ground") == "White"
            seen["later slides"] += k > 0
            seen["one swimlane"] += "dividers" not in slide
    assert min(seen.values()) >= 5 and seen["lines"] > 300, seen


@pytest.mark.parametrize(
    ("rule", "named"),
    [
        # 2.8.1's: White over White, and a White last at the middle of a gap that is not there
        (lambda ls: [(i, ln.y1 + 1) for i, ln in enumerate(ls) if ln.ground == "White"],
         {"lines under", "the last line cuts the data-date caption"}),
        (lambda ls: [(i, ln.y1 + 1) for i, ln in enumerate(ls[:-1])], {"0 under a last"}),
        (lambda ls: [(i, ln.y1 + 0.5) for i, ln in enumerate(ls)],
         {"a line off the middle of its gap", "1 under a last"}),
    ],
    ids=["2.8.1's rule", "no line under a White last", "one under every last"],
)  # fmt: skip
def test_mutation_another_rule_for_the_lines_is_named(
    rule: Callable[[Any], Any], named: set[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    for module in (op, oc):
        monkeypatch.setattr(module, "lane_dividers", rule)
    got = {p for _id, deck in _decks(60) for lay in deck.pages for p in _problems(_json(lay))}
    assert {n for n in named if any(p.startswith(n) for p in got)} == named, got


def _file_lines(deck: Any) -> tuple[list[list[float]], list[float]]:
    """The heights of the lines in a deck's PowerPoint, slide by slide, and in its PDF, all its
    pages one after the other."""
    compare = isinstance(deck.pages[0], oc.CompareLayout)
    write = pptx.render_onepager_compare_deck_pptx if compare else pptx.render_onepager_deck_pptx
    draw = pdf.render_onepager_compare_deck_pdf if compare else pdf.render_onepager_deck_pdf
    slides = []
    with zipfile.ZipFile(io.BytesIO(write(deck, marking="CUI", source="s"))) as z:
        for k in range(len(deck.pages)):
            xml = z.read(f"ppt/slides/slide{k + 1}.xml").decode("utf-8")
            tops = re.findall(r'name="Lane divider: .*?<a:off x="\d+" y="(\d+)"/>', xml, re.S)
            slides.append([int(y) / 12700 for y in tops])
    ruled = [
        PAGE_H - float(y)
        for rgb, y in re.findall(
            r"q ([\d.]+ [\d.]+ [\d.]+) RG 0\.60? w [\d.]+ ([\d.]+) m [\d.]+ \2 l S Q",
            _pdf_ops(draw(deck, marking="CUI", source="s")),
        )
        if _hexed(rgb) == RULE
    ]
    return slides, ruled


@pytest.mark.parametrize("kind", ["timeline", "compare"])
def test_the_files_draw_each_slides_own_lines(kind: str) -> None:
    """A deck of several slides whose lines differ: each slide has its own, the last swimlanes
    White."""
    case = next(
        c
        for c in pop.deck_cases()
        if (c.kind == "compare") is (kind == "compare")
        and (d := _deck(c, False)) is not None
        and len(d.pages) > 1
        and len(d.pages[-1].lanes) > 2
        and d.pages[-1].dividers != d.pages[0].dividers
    )
    deck = _deck(case, True)
    want = []
    for lay in deck.pages:
        assert lay.lanes[-1].ground == "White"
        want.append([(a.y1 + b.y0) / 2 for a, b in pairwise(lay.lanes)] + [lay.lanes[-1].y1 + 0.5])
    slides, ruled = _file_lines(deck)
    assert len(want) > 1 and [len(s) for s in slides] == [len(w) for w in want], case.ident
    for got, there in zip(slides, want, strict=True):
        assert got == pytest.approx(there, abs=0.01), case.ident
    assert ruled == pytest.approx([y for w in want for y in w], abs=0.02), case.ident


def test_the_line_is_seen_on_every_background() -> None:
    """At least 3:1 on White, on Grey, on the year's shades and on every tint of every swimlane."""
    grounds = {*pptx.LANE_GROUND.values(), *pptx._YEAR_SHADE}
    grounds |= {_tint(hue, keep) for hue in pptx.LANE_PALETTE for keep in (BAND, NAME_BLOCK, 0.1)}
    assert len(grounds) > 30
    assert min(pptx.contrast_ratio(pptx.LANE_DIVIDER, g) for g in grounds) >= 3.6
    assert pptx.contrast_ratio("C9D1DC", "FFFFFF") < 1.6  # 2.8.1's, which could not be seen


@pytest.mark.parametrize("kind", ["timeline", "compare"])
def test_the_old_rules_put_back_draw_2_8_1s_lines_and_say_none(
    kind: str, old_rules: Callable[..., None]
) -> None:
    """The helper itself (``tests/conftest.py``): White over White and a White last, each a point
    under its swimlane, in 2.8.1's grey — and no word of them in the slide's JSON."""
    old = {"timeline": [0, 6, 7], "compare": [1, 2]}[kind]
    with pytest.MonkeyPatch.context() as patched:
        old_rules(patched.setattr)
        data, lay = _export(kind, "pptx", PICKED[kind])
        assert "dividers" not in _json(lay)
        rules = [s for s in _pptx_shapes(data) if s[0].startswith("Lane divider: ")]
    assert [s[0] for s in rules] == [f"Lane divider: {lay.lanes[i].name}" for i in old]
    assert {s[1] for s in rules} == {"C9D1DC"}
    assert [s[2][1] / 12700 for s in rules] == pytest.approx(
        [lay.lanes[i].y1 + 1 for i in old], abs=0.01
    )
    assert "dividers" in _json(_export(kind, "pptx", PICKED[kind])[1])  # and today's says them
