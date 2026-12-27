"""LODESTAR 2.8, item 11, as Chromium PAINTS it: the page's swimlane colours ARE the exports'.

Premise P5 of plan A190 fell: the page painted colour ``c`` as one of six ``--viz`` hues, the
PowerPoint and the PDF as ``LANE_PALETTE[c]`` of ten. Here the product's own painter paints a
Timeline (the progress pair's CURRENT schedule: finished parts and the progress key) and a
Compare slide (the example pair: summary boxes and ghosts), one swimlane's colour CHOSEN on each
(Rose, 6), and every shape that carries a swimlane hue — band, name block, edge, bar, diamond,
ghost, summary box, legend chip, the progress key — is read back as the page resolves it: in
Bright and in print it is the exporters' ``LANE_PALETTE`` entry of its swimlane's ``color``
exactly. The oracle is the exporters' palette (``reports.pptx``), never the sheet or the script
under test. The mutation twin paints the six-hue mapping back in (the served script rewritten in
memory) and the same check goes red by name.
"""

from __future__ import annotations

import json
from collections.abc import Iterator
from typing import Any

import pytest
from test_lodestar_progress_browser import _PAINT, APART, TODAY, _mspdi, _pair, _served, _tasks

from schedule_forensics.lodestar.server import LodestarState
from schedule_forensics.reports import onepager as op
from schedule_forensics.reports.onepager import layout_json
from schedule_forensics.reports.onepager_compare import compare_layout_json
from schedule_forensics.reports.pptx import LANE_PALETTE
from schedule_forensics.web import lodestar_actions as la
from schedule_forensics.web.onepager_compare import onepager_compare_deck
from web.browser_chrome import chrome_kwargs

_SLIDE_JS = "lodestar_slide.js"
ROSE = 6

#: Every painted shape that names a swimlane token: its kind, its index among its kind, the
#: token's N, whether it is a ``-done`` tone, and its resolved colour (``fill``; a ghost's
#: ``stroke``).
_SHAPES = r"""() => {
  const svg = document.querySelector('#lsSlide svg');
  const lane = v => /^var\(--lane-(\d+)(-done)?\)$/.exec(v || '');
  const css = getComputedStyle, out = [];
  const add = (kind, at, r, attr) => { const m = lane(r.getAttribute(attr));
    out.push({kind: kind, at: at, n: m ? +m[1] : null, done: !!(m && m[2]),
      ink: attr === 'stroke' ? css(r).stroke : css(r).fill}); };
  const tinted = (g, sel, kind, i) => g.querySelectorAll(sel).forEach(r => {
    if (lane(r.getAttribute('fill'))) add(kind, i, r, 'fill'); });
  svg.querySelectorAll('g.lss-lane').forEach((g, i) => tinted(g, 'rect', 'lane', i));
  svg.querySelectorAll('g.lss-summary rect.lss-sum-bg')
    .forEach((r, i) => add('summary', i, r, 'fill'));
  svg.querySelectorAll('g.lss-item').forEach((g, i) => {
    tinted(g, '.lss-glyph', 'item', i);
    g.querySelectorAll('.lss-ghost').forEach(r => add('ghost', i, r, 'stroke'));
  });
  svg.querySelectorAll('g.lss-legend rect').forEach(r => {
    if (lane(r.getAttribute('fill'))) add('legend', -1, r, 'fill'); });
  return out;
}"""


@pytest.fixture(scope="module")
def browser() -> Iterator[Any]:
    pytest.importorskip("playwright", reason="playwright not installed (runtime stays stdlib-only)")
    from playwright.sync_api import sync_playwright

    pw = sync_playwright().start()
    b = pw.chromium.launch(**chrome_kwargs())
    yield b
    b.close()
    pw.stop()


def _rgb(hexa: str) -> str:
    return f"rgb({int(hexa[0:2], 16)}, {int(hexa[2:4], 16)}, {int(hexa[4:6], 16)})"


def _slides() -> dict[str, dict[str, Any]]:
    """The Timeline of the progress pair's CURRENT schedule with Rose chosen for its second
    swimlane, and the example pair's Compare slide with Rose chosen for Dallas — as the JSON the
    painter receives."""
    data = _mspdi(_tasks(), defs=APART)
    _prior, current = _pair(data, data, 4, show=True)
    lanes = list(dict.fromkeys(it.lane for it in current.items))
    assert len(lanes) >= 2, lanes
    timeline = op.build_layout(
        list(current.items), TODAY, "pair", lane_colours={op.colour_key(lanes[1]): ROSE}
    )
    st = LodestarState()
    la.perform(st, st.history, "example", {"page": "compare"}, max_bytes=1 << 22)
    la.perform(
        st,
        st.history,
        "colours",
        {"page": "compare", "lane1": "Dallas", "colour1": "Rose"},
        max_bytes=1 << 22,
    )
    deck = onepager_compare_deck(st, TODAY)
    assert deck is not None and len(deck.pages) == 1
    out = {
        "timeline": json.loads(json.dumps(layout_json(timeline))),
        "compare": json.loads(json.dumps(compare_layout_json(deck.pages[0]))),
    }
    for L in out.values():
        assert ROSE in {ln["color"] for ln in L["lanes"]}, "the chosen colour is in the layout"
    return out


def problems(L: dict[str, Any], shapes: list[dict[str, Any]]) -> list[str]:
    """Every shape whose token is not its swimlane's colour, or whose resolved colour is not the
    exporters' entry of that colour (a ``-done`` tone is the tokens test's to judge)."""
    out: list[str] = []
    lanes = L["lanes"]
    for s in shapes:
        if s["n"] is None:
            out.append(f"{s['kind']} {s['at']}: no swimlane token")
            continue
        want = None
        if s["kind"] == "lane":
            want = lanes[s["at"]]["color"]
        elif s["kind"] in ("item", "ghost"):
            want = lanes[L["items"][s["at"]]["lane"]]["color"]
        elif s["kind"] == "summary":
            want = lanes[L["summaries"][s["at"]]["lane"]]["color"]
        if want is not None and s["n"] != want % 10 + 1:
            out.append(f"{s['kind']} {s['at']}: --lane-{s['n']}, its swimlane is colour {want}")
        if not s["done"] and s["ink"] != _rgb(LANE_PALETTE[s["n"] - 1]):
            out.append(f"{s['kind']} {s['at']}: {s['ink']}, not LANE_PALETTE[{s['n'] - 1}]")
    return out


@pytest.mark.parametrize("media", ["screen", "print"])
@pytest.mark.parametrize("slide", ["timeline", "compare"])
def test_every_swimlane_shape_is_painted_in_the_exporters_colour(
    browser: Any, slide: str, media: str
) -> None:
    L = _slides()[slide]
    with _served(browser, view="bright") as page:
        page.evaluate(_PAINT, L)
        if media == "print":
            page.emulate_media(media="print")
        shapes = page.evaluate(_SHAPES)
    kinds = {s["kind"] for s in shapes}
    assert {"lane", "item", "legend"} <= kinds, kinds
    if slide == "compare":
        assert {"summary", "ghost"} <= kinds, kinds
    rose = [s for s in shapes if s["n"] == ROSE + 1 and not s["done"]]
    assert {s["kind"] for s in rose} >= {"lane", "item", "legend"}, rose
    assert all(s["ink"] == _rgb(LANE_PALETTE[ROSE]) for s in rose)
    assert problems(L, shapes) == []


def test_mutation_the_six_hue_mapping_is_named(browser: Any) -> None:
    """MUTATION: the painter's mapping as it was — six hues, ``c % 6`` — the same check names
    the shapes of every swimlane past colour 5 (Rose, 6, among them)."""
    patch = {
        _SLIDE_JS: (
            "return ((c % LANES) + LANES) % LANES + 1;",
            "return ((c % 6) + 6) % 6 + 1;",
        )
    }
    L = _slides()["timeline"]
    with _served(browser, view="bright", patch=patch) as page:
        page.evaluate(_PAINT, L)
        shapes = page.evaluate(_SHAPES)
    found = problems(L, shapes)
    assert any("its swimlane is colour 6" in p for p in found), found
