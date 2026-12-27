"""LODESTAR 2.8, item 8, as Chromium PAINTS it: an item added by hand carries its mark on the page.

The page's painter (``lodestar_slide.js``) is the fourth painter of the mark, beside the
PowerPoint, the PDF and print (the page's own ``@media print``). Here the product's painter paints
the example Timeline with two items added by hand — a bar and a diamond — and every item group is
read back as the page resolves it: each hand item, and ONLY a hand item, carries one dashed
outline (``.lss-hand``: no fill, a dash array, the label ink ``--text-primary``) over its filled
shape, in every view and in print; the legend has ONE ``manual`` entry with that outline. With the
mark switched off, nothing of it is painted. The mutation twin paints the bar's outline out (the
served script rewritten in memory) and the same check names the bar.
"""

from __future__ import annotations

import json
from collections.abc import Iterator
from typing import Any

import pytest
from test_lodestar_progress_browser import _PAINT, TODAY, _served

from schedule_forensics.lodestar.server import LodestarState
from schedule_forensics.reports.onepager import layout_json
from schedule_forensics.web import lodestar_actions as la
from schedule_forensics.web.onepager import onepager_deck
from web.browser_chrome import chrome_kwargs

_SLIDE_JS = "lodestar_slide.js"

#: Every item group: its key, its outlines (fill, stroke, dash array as the page resolves them),
#: and the legend's ``manual`` entries with their outlines; and the page's --text-primary.
_MARKS = r"""() => {
  const svg = document.querySelector('#lsSlide svg'), css = getComputedStyle;
  const ring = r => ({fill: css(r).fill, stroke: css(r).stroke, dash: css(r).strokeDasharray,
    tag: r.tagName});
  const ink = document.createElement('span');
  ink.style.color = 'var(--text-primary)'; document.body.appendChild(ink);
  const primary = css(ink).color; ink.remove();
  return {
    primary: primary,
    items: [...svg.querySelectorAll('g.lss-item')].map(g => ({key: g.getAttribute('data-key'),
      rings: [...g.querySelectorAll('.lss-hand')].map(ring)})),
    legend: [...svg.querySelectorAll('g.lss-legend[data-kind="manual"]')].map(g =>
      [...g.querySelectorAll('.lss-hand')].map(ring)),
  };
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


def _layout(mark: bool) -> dict[str, Any]:
    """The example Timeline with a hand bar and a hand milestone, as the JSON the page paints."""
    st = LodestarState()

    def act(verb: str, **params: str) -> None:
        la.perform(st, st.history, verb, {"page": "timeline", **params}, max_bytes=1 << 22)

    act("example")
    act(
        "manual",
        name="Hand bar",
        kind="task",
        start="2026-05-01",
        finish="2026-07-01",
        lane="Dallas",
    )
    act("manual", name="Hand ms", kind="milestone", start="2026-06-01", newlane="Extra")
    if not mark:
        act("manual", action="mark", mark="off")
    deck = onepager_deck(st, TODAY)
    assert deck is not None and len(deck.pages) == 1
    out: dict[str, Any] = json.loads(json.dumps(layout_json(deck.pages[0])))
    return out


def problems(found: dict[str, Any], mark: bool) -> list[str]:
    out: list[str] = []
    for item in found["items"]:
        want = 1 if mark and item["key"] in ("m1", "m2") else 0
        if len(item["rings"]) != want:
            out.append(f"{item['key']}: {len(item['rings'])} outline(s), not {want}")
        for r in item["rings"]:
            if r["fill"] != "none" or r["dash"] in ("none", "") or r["stroke"] != found["primary"]:
                out.append(f"{item['key']}: outline {r}")
    legend = found["legend"]
    if mark and (len(legend) != 1 or len(legend[0]) != 1 or legend[0][0]["dash"] in ("none", "")):
        out.append(f"legend: {legend}")
    if not mark and legend:
        out.append(f"legend with the mark off: {legend}")
    return out


@pytest.mark.parametrize("media", ["screen", "print"])
@pytest.mark.parametrize("view", ["bright", "dark", "contrast", "console"])
def test_each_hand_item_and_only_it_is_outlined_dashed(browser: Any, view: str, media: str) -> None:
    L = _layout(mark=True)
    assert sum(1 for p in L["items"] if p.get("dashed")) == 2
    with _served(browser, view=view) as page:
        page.evaluate(_PAINT, L)
        if media == "print":
            page.emulate_media(media="print")
        found = page.evaluate(_MARKS)
    assert {i["key"] for i in found["items"]} >= {"m1", "m2"}
    assert problems(found, mark=True) == []


def test_with_the_mark_off_nothing_of_it_is_painted(browser: Any) -> None:
    L = _layout(mark=False)
    assert all(not p.get("dashed") for p in L["items"])
    assert sum(1 for p in L["items"] if p.get("manual")) == 2
    with _served(browser, view="bright") as page:
        page.evaluate(_PAINT, L)
        found = page.evaluate(_MARKS)
    assert problems(found, mark=False) == []


def test_mutation_the_bar_painted_without_its_outline_is_named(browser: Any) -> None:
    """MUTATION: the painter forgets a hand BAR's outline — the same check names the bar (m1)."""
    patch = {
        _SLIDE_JS: (
            'if (p.dashed) g.appendChild(el("rect"',
            'if (false) g.appendChild(el("rect"',
        )
    }
    L = _layout(mark=True)
    with _served(browser, view="bright", patch=patch) as page:
        page.evaluate(_PAINT, L)
        found = page.evaluate(_MARKS)
    assert problems(found, mark=True) == ["m1: 0 outline(s), not 1"]
