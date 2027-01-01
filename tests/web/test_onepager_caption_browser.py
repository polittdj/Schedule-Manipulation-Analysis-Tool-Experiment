"""The data-date caption clears the last swimlane band, measured in Chromium on both One-Pager
pages (ADR-0541, follow-up (1) of ADR-0540's review): at the old 4.5-pt offset the 6-pt caption
reached into the last band on every render; at 5.5 pt it clears the band and stays above the legend
rule.

What is measured is what the caption PAINTS: its ink and the halo round it, from the browser's own
glyph bounds in the slide's face, in slide points. (Until ADR-0612 it was ``getBBox``, the line box
of the page's Calibri. Marco sets the caption in IBM Plex Mono, whose line box is 8 pt high for a
6-pt text: it starts 0.5 pt above the band's foot, 1.8 pt above the ink, and paints nothing there.)
"""

from __future__ import annotations

import datetime as dt
import random
from collections.abc import Iterator
from typing import Any

import pytest

from schedule_forensics.reports.onepager import OnePagerDoc, OnePagerItem, keyed
from schedule_forensics.web.app import SessionState
from web import test_onepager_deck_browser as pj
from web.browser_chrome import chrome_kwargs
from web.marco_kit import marco_of

D = dt.date


def _items(n: int, lanes: int = 3) -> list[OnePagerItem]:
    rnd = random.Random(n)
    out = []
    for i in range(n):
        s = D(2026, 1, 5) + dt.timedelta(days=rnd.randint(0, 600))
        f = s + dt.timedelta(days=rnd.choice([0, 0, 14, 30, 60, 90]))
        out.append(OnePagerItem(f"Lane {i % lanes + 1}", f"Item {i + 1}", s, f, i + 2))
    return keyed(out)


def _state(n: int) -> SessionState:
    session = SessionState()
    st = marco_of(session)
    st.onepager_today = D(2026, 9, 1)
    st.onepager = OnePagerDoc("list.xlsx", "S", tuple(_items(n)), (), ())
    moved = [
        OnePagerItem(
            i.lane, i.name, i.start, i.finish + dt.timedelta(days=7 if k % 3 == 0 else 0), i.row
        )
        for k, i in enumerate(_items(n))
    ]
    st.onepager_prior = OnePagerDoc("p.xlsx", "S", tuple(_items(n)), (), ())
    st.onepager_current = OnePagerDoc("c.xlsx", "S", tuple(keyed(moved)), (), ())
    return session


@pytest.fixture(scope="module")
def browser() -> Iterator[Any]:
    pytest.importorskip("playwright", reason="playwright not installed (runtime stays stdlib-only)")
    from playwright.sync_api import sync_playwright

    pw = sync_playwright().start()
    b = pw.chromium.launch(**chrome_kwargs())
    yield b
    b.close()
    pw.stop()


_PROBE = """() => {
  const L = LSStudio.state().layout, t = document.querySelector('#lsSlide .lss-dd text');
  const s = getComputedStyle(t), band = L.lanes[L.lanes.length - 1], y = +t.getAttribute('y');
  const pen = document.createElement('canvas').getContext('2d');
  pen.font = s.fontWeight + ' 100px ' + s.fontFamily;  // at 100 px: the bounds to 1/100 em
  const m = pen.measureText(t.textContent), em = parseFloat(s.fontSize) / 100;
  const halo = parseFloat(s.strokeWidth) / 2;
  return {band_y1: band.y1, legend_y0: L.legend_y0, font: s.fontSize, halo: halo,
          face: document.fonts.check(pen.font), baseline: y,
          top: y - m.actualBoundingBoxAscent * em - halo,
          foot: y + m.actualBoundingBoxDescent * em};
}"""


@pytest.mark.parametrize("n", [3, 40])
def test_the_data_date_caption_clears_the_last_band_on_both_pages(browser: Any, n: int) -> None:
    for path in ("/onepager", "/onepager-compare"):
        with pj.studio(browser, _state(n), path) as page:
            got = page.evaluate(_PROBE)
        assert got["font"] == "6px" and got["face"] and got["halo"] > 0, got
        # the top of its halo is BELOW the last band's foot
        assert got["top"] > got["band_y1"], (n, path, got)
        # and its ink's foot stays above the legend rule
        assert got["baseline"] < got["foot"] < got["legend_y0"], (n, path, got)


def test_mutation_the_old_offset_puts_the_caption_into_the_band(
    browser: Any, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The check above has teeth: at ADR-0540's 4.5 pt the same measurement goes red."""
    from schedule_forensics.reports import onepager as op
    from schedule_forensics.reports import onepager_compare as oc

    monkeypatch.setattr(op, "TODAY_CAPTION_DY", 4.5)
    monkeypatch.setattr(oc, "TODAY_CAPTION_DY", 4.5)
    with pj.studio(browser, _state(3)) as page:
        got = page.evaluate(_PROBE)
    assert got["top"] < got["band_y1"], got
