"""A swimlane's chosen background as the EXPORTS paint it (LODESTAR 2.8.1).

White is FFFFFF and Grey the neutral E2E2E2 the operator chose from the pictures (2026-12-22), on
the WHOLE swimlane — its band, its name block and, on Compare, its CHANGE SUMMARY box — while its
3-pt edge, its bars and its legend chip keep its colour, and every other swimlane its tint. Between
every two swimlanes, whatever their backgrounds, a grey line in the 2-pt gap (LODESTAR 2.9,
R-A193-4), and one under the last only when it is White, to the chart's right edge, on Compare to
the summary's. The values are TYPED here and read back out of
the files; ``deck_population``'s own cases, so the swimlanes are a schedule's.
"""

from __future__ import annotations

import html
import io
import re
import zipfile
import zlib
from typing import Any

import pytest

from reports import deck_population as pop
from reports.test_onepager_band_tints import BAND, CASES, NAME_BLOCK, _tint
from schedule_forensics.reports.pptx import LANE_PALETTE
from schedule_forensics.web import onepager_actions as actions
from schedule_forensics.web.onepager import onepager_deck
from schedule_forensics.web.onepager_compare import onepager_compare_deck

FILL = {"White": "FFFFFF", "Grey": "E2E2E2"}
SUMMARY = 0.10
#: The line between two swimlanes and its width. lead note: C9D1DC until LODESTAR 2.9, which was
#: 1.5:1 on white; the operator said yes to this grey on 2026-12-23.
RULE, RULE_PT = "5B6675", 0.6
EMU = 12700
#: Which background each swimlane takes, by its place: White meets White (0, 1), White meets a tint
#: (3), Grey meets Grey (4, 5), and — on the Timeline, whose case has eight — the last is White.
PICKED = {
    "timeline": {0: "White", 1: "White", 3: "White", 4: "Grey", 5: "Grey", 6: "White", 7: "White"},
    "compare": {0: "Grey", 1: "White", 2: "White"},
}
#: ...so the swimlanes with a line under them: every one, the last because it is White. lead note:
#: [0, 6, 7] and [1, 2] until LODESTAR 2.9, which ruled only White over White and a White last.
RULED = {"timeline": [0, 1, 2, 3, 4, 5, 6, 7], "compare": [0, 1, 2]}
#: How far under its swimlane a line stands: the middle of the 2-pt gap, and half a point under the
#: last (lower, it would cut the top of the data-date caption).
GAP_MIDDLE, UNDER_LAST = 1.0, 0.5


def _heights(lay: Any, ruled: list[int]) -> list[float]:
    last = len(lay.lanes) - 1
    return [lay.lanes[i].y1 + (UNDER_LAST if i == last else GAP_MIDDLE) for i in ruled]


def _export(page: str, kind: str, picked: dict[int, str]) -> tuple[bytes, Any]:
    case = next(c for c in pop.deck_cases() if c.ident == CASES[page])
    st, today = pop.session(case), pop.today(case)
    seam = onepager_deck if page == "timeline" else onepager_compare_deck
    names = [ln.name for ln in seam(st, today).pages[0].lanes]  # type: ignore[union-attr]
    from schedule_forensics.reports.onepager import colour_key

    st.onepager_lane_grounds = tuple(sorted((colour_key(names[i]), g) for i, g in picked.items()))
    deck = seam(st, today)
    assert deck is not None and len(deck.pages) == 1
    got = getattr(actions, f"{'onepager' if page == 'timeline' else 'compare'}_{kind}")(
        st, today, "CUI TEST", "GEN"
    )
    assert not isinstance(got, str), got
    return got.content, deck.pages[0]


def _hue(lay: Any, i: int) -> str:
    return LANE_PALETTE[lay.lanes[i].color]


def _pptx_shapes(data: bytes) -> list[tuple[str, str, tuple[int, ...]]]:
    """``(name, fill or line colour, (x, y, w, h) in EMU)`` of slide 1's shapes and lines."""
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        xml = z.read("ppt/slides/slide1.xml").decode("utf-8")
    out = []
    for shape in re.findall(r"<p:(?:sp|cxnSp)>.*?</p:(?:sp|cxnSp)>", xml, re.S):
        name = re.search(r'name="([^"]*)"', shape)
        colour = re.search(r'<a:srgbClr val="([0-9A-F]{6})"', shape)
        at = re.search(r'<a:off x="(-?\d+)" y="(-?\d+)"/><a:ext cx="(\d+)" cy="(\d+)"/>', shape)
        if name and colour and at:
            out.append(
                (html.unescape(name.group(1)), colour.group(1), tuple(int(v) for v in at.groups()))
            )
    return out


@pytest.mark.parametrize("page", ["timeline", "compare"])
def test_the_powerpoint_paints_the_whole_swimlane_in_its_background(page: str) -> None:
    data, lay = _export(page, "pptx", PICKED[page])
    shapes = _pptx_shapes(data)
    for prefix, keep in (("Lane: ", BAND), ("Lane label: ", NAME_BLOCK), ("Summary: ", SUMMARY)):
        got = [fill for name, fill, _at in shapes if name.startswith(prefix)]
        want = [
            FILL.get(PICKED[page].get(i, "")) or _tint(_hue(lay, i), keep)
            for i in range(len(lay.lanes))
        ]
        assert got == (want if page == "compare" or prefix != "Summary: " else []), prefix
    # the edge, the bars and the legend's chips keep the swimlane's colour
    hues = [_hue(lay, i) for i in range(len(lay.lanes))]
    assert [fill for name, fill, _at in shapes if name == "Lane edge"] == hues
    bars = {fill for name, fill, _at in shapes if name.startswith("Activity: ")}
    assert bars and bars <= set(hues) and not bars & set(FILL.values())


@pytest.mark.parametrize("page", ["timeline", "compare"])
def test_the_powerpoint_rules_off_every_swimlane(page: str) -> None:
    data, lay = _export(page, "pptx", PICKED[page])
    right = lay.x1 if page == "timeline" else lay.summary_x1
    rules = [s for s in _pptx_shapes(data) if s[0].startswith("Lane divider: ")]
    assert [s[0] for s in rules] == [f"Lane divider: {lay.lanes[i].name}" for i in RULED[page]]
    heights = _heights(lay, RULED[page])
    for (_name, colour, at), i, height in zip(rules, RULED[page], heights, strict=True):
        assert colour == RULE
        x, y, w, h = (v / EMU for v in at)
        # from the name column's left edge to the right one
        assert (x, x + w, h) == pytest.approx((lay.lane_col_x0, right, 0), abs=0.01)
        assert y == pytest.approx(height, abs=0.01)
        if i + 1 < len(lay.lanes):
            assert lay.lanes[i].y1 < y < lay.lanes[i + 1].y0


def _pdf_ops(data: bytes) -> str:
    ops = b""
    for body in re.findall(rb"stream\r?\n(.*?)\r?\nendstream", data, re.S):
        try:
            ops += zlib.decompress(body) + b"\n"
        except zlib.error:
            continue
    return ops.decode("latin-1")


def _hexed(triple: str) -> str:
    return "".join(f"{round(float(c) * 255):02X}" for c in triple.split())


def _rects(ops: str) -> list[tuple[str, float, float, float, float]]:
    """``(fill, x, y from the top, w, h)`` of every filled rectangle, in paint order."""
    found = re.findall(
        r"([\d.]+ [\d.]+ [\d.]+) rg\s+(-?[\d.]+) (-?[\d.]+) (-?[\d.]+) (-?[\d.]+) re\s+f", ops
    )
    out = []
    for rgb, x, y, w, h in found:
        x0, y0, w0, h0 = float(x), float(y), float(w), float(h)
        out.append((_hexed(rgb), x0, 540 - max(y0, y0 + h0), w0, abs(h0)))
    return out


@pytest.mark.parametrize("page", ["timeline", "compare"])
def test_the_pdf_paints_the_whole_swimlane_in_its_background_and_the_same_lines(
    page: str,
) -> None:
    data, lay = _export(page, "pdf", PICKED[page])
    ops = _pdf_ops(data)
    rects = _rects(ops)
    assert len(rects) > 3 * len(lay.lanes), "the reader sees no rectangles"

    def painted(x: float, w: float, lane: Any) -> list[str]:
        return [
            fill
            for fill, rx, ry, rw, rh in rects
            if (rx, ry, rw, rh) == pytest.approx((x, lane.y0, w, lane.y1 - lane.y0), abs=0.02)
        ]

    x0 = lay.lane_col_x0
    for i, ln in enumerate(lay.lanes):
        ground = FILL.get(PICKED[page].get(i, ""))
        hue = _hue(lay, i)
        assert painted(x0, lay.x1 - x0, ln) == [ground or _tint(hue, BAND)], ln.name
        assert painted(x0, lay.lane_col_x1 - x0, ln) == [ground or _tint(hue, NAME_BLOCK)], ln.name
        assert painted(x0, 3, ln) == [hue], ln.name
        if page == "compare":
            box = next(b for b in lay.summaries if b.lane == i)
            assert painted(box.x0, box.x1 - box.x0, ln) == [ground or _tint(hue, SUMMARY)], ln.name
    lines = [
        (float(a), 540 - float(y), float(b))
        for rgb, w, a, y, b in re.findall(
            r"q ([\d.]+ [\d.]+ [\d.]+) RG ([\d.]+) w (-?[\d.]+) (-?[\d.]+) m (-?[\d.]+) \4 l S Q",
            ops,
        )
        if (_hexed(rgb), float(w)) == (RULE, RULE_PT)
    ]
    right = lay.x1 if page == "timeline" else lay.summary_x1
    ruled = [y for a, y, b in lines if (a, b) == pytest.approx((x0, right), abs=0.02)]
    # nothing else on the slide is this line: the header's rule and the legend's are lighter
    assert ruled == pytest.approx(_heights(lay, RULED[page]), abs=0.02)


@pytest.mark.parametrize("page", ["timeline", "compare"])
def test_the_last_swimlane_has_a_line_under_it_only_when_it_is_white(page: str) -> None:
    """By default and with Grey everywhere every swimlane but the last has one: its own fill ends
    the last. lead note: until LODESTAR 2.9 neither slide had a line at all."""
    for picked in ({}, dict.fromkeys(range(max(PICKED[page]) + 1), "Grey")):
        data, lay = _export(page, "pptx", picked)
        rules = [s for s in _pptx_shapes(data) if s[0].startswith("Lane divider: ")]
        assert [s[0] for s in rules] == [f"Lane divider: {ln.name}" for ln in lay.lanes[:-1]]
        assert {s[1] for s in rules} == {RULE}, picked
        heights = _heights(lay, list(range(len(lay.lanes) - 1)))
        assert [s[2][1] / EMU for s in rules] == pytest.approx(heights, abs=0.01)
