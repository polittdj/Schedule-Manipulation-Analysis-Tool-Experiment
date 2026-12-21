"""A swimlane's band is ONE colour across the whole slide (the operator's request of 2026-12-18,
item 7: "If I change the date range to prior to when the date was originally showing I want the
color of the swimlanes to continue across the page and remain uniform").

The preview painted the alternating year shading (``.lss-year.is-shade``) from the year row down
to the last swimlane, and the lanes over it at 7 % opacity — so every lane stepped lighter or
darker at each 1 January (measured on 4dc85376, Compare, window 2025-10-01 … 2028-03-31, Dark:
(31,33,35) left of 1 Jan 2026, (45,49,53) right of it). The PDF and the PowerPoint draw their lanes
opaque and so show the year shading only in the timescale strip above the lanes. LEAD RULING
(build 1, item 7): the preview matches the exports — the year shading stays in the header strip
and no longer runs under the lanes.

THE ORACLE is independent of the painter: the screen's own pixels (a screenshot) sampled left and
right of each 1-January line inside every lane, and the lane's expected colour worked out here by
hand — the lane's hue at the band's 16 % (7 % until 2.8) over the slide's ground (both read back as
computed colours), alpha-composited in Python. Every view (bright, dark, contrast, console), both
pages, and the print media. ``test_mutation_*`` serves the painter as it was (in memory, never on
disk) and asserts the same check goes red by name.
"""

from __future__ import annotations

import collections
import datetime as dt
import re
import socketserver
import threading
from collections.abc import Iterator
from contextlib import contextmanager
from typing import Any

import pytest
from lodestar_probe import ROWS, form, upload
from png_pixels import Png

from schedule_forensics.lodestar.server import LodestarServer, LodestarState
from web.browser_chrome import chrome_kwargs

TODAY = dt.date(2026, 12, 18)
VIEWS = ("bright", "dark", "contrast", "console")
#: the band's opacity (``.lss-band{fill-opacity:.16}``) — the exports' ``tint(hue, BAND_TINT)``
#: (was 0.07 until the operator's report of 2026-12-21, LODESTAR 2.8)
BAND = 0.16
#: the painter as it was on 4dc85376: the year rect ran from the year row to the last swimlane
NEW_YEAR = "height: Math.max(0, (L.lanes_y0 === undefined ? L.lanes_y1 : L.lanes_y0) - L.year_y0)"
OLD_YEAR = "height: L.lanes_y1 - L.year_y0"


@pytest.fixture(scope="module")
def browser() -> Iterator[Any]:
    pytest.importorskip("playwright", reason="playwright not installed (runtime stays stdlib-only)")
    from playwright.sync_api import sync_playwright

    pw = sync_playwright().start()
    b = pw.chromium.launch(**chrome_kwargs())
    yield b
    b.close()
    pw.stop()


@contextmanager
def _server(page: str, *, old: bool = False) -> Iterator[int]:
    """A server whose ``page`` holds a slide whose date window starts about a year BEFORE its data
    (so at least two 1-January lines, one shaded year, cross every lane). ``old`` serves the
    painter as it was (in memory)."""
    state = LodestarState()
    srv = LodestarServer(0, state, TODAY)
    if old:
        data, ct = srv.assets["lodestar_slide.js"]
        assert NEW_YEAR.encode() in data, "the mutation's anchor moved in lodestar_slide.js"
        srv.assets["lodestar_slide.js"] = (data.replace(NEW_YEAR.encode(), OLD_YEAR.encode()), ct)
    thread = threading.Thread(target=srv.serve_forever, kwargs={"poll_interval": 0.05}, daemon=True)
    thread.start()
    port = int(srv.server_port)
    try:
        if page == "compare":
            got = form(port, "/onepager-compare/example", {})
            base = "/onepager-compare"
        else:
            got = upload(port, "/onepager/upload", ROWS, "Program list.xlsx")
            base = "/onepager"
        assert got.status == 303, got.status
        # the example's / the list's data run from late 2026 to 2028: widen the window a year back
        got = form(
            port, base + "/window", {"start": "2025-10-01", "end": "2028-03-31", "action": "apply"}
        )
        assert got.status == 303, got.status
        assert state.onepager_compare_window if page == "compare" else state.onepager_window
        yield port
    finally:
        socketserver.BaseServer.shutdown(srv)
        srv.server_close()
        thread.join(timeout=10)


_GEOMETRY = r"""() => {
  const L = LSStudio.state().layout, svg = document.querySelector('#lsSlide svg');
  svg.scrollIntoView({block: 'start'});
  const r = svg.getBoundingClientRect(), m = svg.getScreenCTM();
  const bands = [...svg.querySelectorAll('g.lss-lane rect.lss-band')];
  return {years: L.years.map(y => [y.label, y.x0, y.x1, y.shade]), year_y0: L.year_y0,
          year_y1: L.year_y1, lanes: L.lanes.map(l => [l.name, l.y0, l.y1]),
          hues: bands.map(b => getComputedStyle(b).fill),
          ground: getComputedStyle(svg.querySelector('rect.lss-bg')).fill,
          rect: [r.x, r.y, r.width, r.height], ctm: [m.a, m.e - r.x, m.f - r.y],
          theme: document.documentElement.dataset.theme};
}"""


def _rgb(css: str) -> tuple[int, int, int]:
    got = re.fullmatch(r"rgba?\((\d+), (\d+), (\d+)(?:, [\d.]+)?\)", css.strip())
    assert got, f"not a computed colour: {css!r}"
    r, g, b = (int(v) for v in got.groups())
    return r, g, b


def _over(hue: tuple[int, int, int], ground: tuple[int, int, int]) -> tuple[int, int, int]:
    """``hue`` at the band's opacity over ``ground`` — source-over, by hand."""
    r, g, b = (round(h * BAND + c * (1 - BAND)) for h, c in zip(hue, ground, strict=True))
    return r, g, b


def _mode(img: Png, x: int, y0: int, y1: int) -> tuple[tuple[int, int, int], float]:
    """The commonest colour of pixel column ``x`` over rows ``y0`` … ``y1``, and its share."""
    seen = collections.Counter(img.getpixel((x, y))[:3] for y in range(y0, y1))
    (colour, n), *_ = seen.most_common(1)
    return colour, n / max(1, y1 - y0)


def _bands(browser: Any, port: int, page: str, view: str, *, media: str = "screen") -> list[str]:
    """Every place a swimlane's colour is NOT the one colour it should be, sampled 4 slide units
    left and right of each 1-January line (and mid-way through each year) in every lane — and,
    as a control, that the header strip still shades a shaded year."""
    ctx = browser.new_context(
        viewport={"width": 1440, "height": 900}, device_scale_factor=1, reduced_motion="reduce"
    )
    ctx.add_init_script(
        f"try {{ localStorage.setItem('lodestar-view', '{view}');"
        " sessionStorage.setItem('lodestar-tour-seen', '1'); } catch (e) {}"
    )
    tab = ctx.new_page()
    try:
        tab.goto(f"http://127.0.0.1:{port}/onepager" + ("-compare" if page == "compare" else ""))
        tab.wait_for_function("() => window.LSStudio && LSStudio.state().layout !== null")
        tab.emulate_media(media=media)
        tab.wait_for_timeout(400)  # past the lanes' reveal
        g = tab.evaluate(_GEOMETRY)
        x, y, w, h = g["rect"]
        shot = tab.screenshot(clip={"x": x, "y": y, "width": w, "height": h})
    finally:
        ctx.close()
    img = Png(shot)  # std-lib only (png_pixels): CI installs no Pillow
    k, dx, dy = g["ctm"]  # slide units -> screenshot pixels (the svg letterboxes in print)

    def px(v: float) -> int:
        return int(dx + v * k)

    def py(v: float) -> int:
        return int(dy + v * k)

    ground = _rgb(g["ground"])
    years = g["years"]
    assert len(years) >= 3 and any(s for *_r, s in years), f"no shaded year to test: {years}"
    columns = [(f"1 Jan {lab} -4", x0 - 4) for lab, x0, _x1, _s in years[1:]]
    columns += [(f"1 Jan {lab} +4", x0 + 4) for lab, x0, _x1, _s in years[1:]]
    columns += [(f"mid {lab}", (x0 + x1) / 2) for lab, x0, x1, _s in years]
    wrong: list[str] = []
    for (name, y0, y1), hue in zip(g["lanes"], g["hues"], strict=True):
        want = _over(_rgb(hue), ground)
        for where, cx in columns:
            got, share = _mode(img, px(cx), py(y0 + 3), py(y1 - 3))
            if share < 0.5 or max(abs(a - b) for a, b in zip(got, want, strict=True)) > 2:
                wrong.append(f"{g['theme']}: lane {name!r} at {where}: {got} (want {want})")
    # the control: the timescale strip still tells a shaded year from an unshaded one
    strip = py((g["year_y0"] + g["year_y1"]) / 2)
    shades = {s: _mode(img, px(x0 + 6), strip - 1, strip + 2)[0] for _l, x0, _x1, s in years}
    if len(set(shades.values())) < 2:
        wrong.append(f"{g['theme']}: the header strip no longer shades a year: {shades}")
    return wrong


@pytest.mark.parametrize("view", VIEWS)
@pytest.mark.parametrize("page", ["compare", "timeline"])
def test_a_swimlane_is_one_colour_across_every_year(browser: Any, page: str, view: str) -> None:
    """Every lane, left and right of every 1 January and mid-way through every year: the lane's
    hue at 16 % over the slide's ground — the colour it has over an unshaded year — and the
    header strip still shades alternate years (where the PDF shades them)."""
    with _server(page) as port:
        assert _bands(browser, port, page, view) == []


def test_the_printed_slide_keeps_its_lanes_one_colour(browser: Any) -> None:
    """The deck page prints the same SVG: under ``print`` media too, every lane is one colour."""
    with _server("compare") as port:
        assert _bands(browser, port, "compare", "bright", media="print") == []


@pytest.mark.parametrize(("view", "media"), [*((v, "screen") for v in VIEWS), ("bright", "print")])
@pytest.mark.parametrize("page", ["compare", "timeline"])
def test_mutation_the_year_shade_under_the_lanes_is_named(
    browser: Any, page: str, view: str, media: str
) -> None:
    """MUTATION: the painter as it was (the year rect down to the last lane, served in memory) —
    the same check names the lanes that step at 1 January, in every view and in print."""
    with _server(page, old=True) as port:
        wrong = _bands(browser, port, page, view, media=media)
    assert any("1 Jan 2027" in w for w in wrong), wrong


#: the name block's strength as SEEN — the exports' opaque ``tint(hue, NAME_TINT)``
NAME = 0.28

_NAME_BLOCKS = r"""() => {
  const svg = document.querySelector('#lsSlide svg');
  svg.scrollIntoView({block: 'start'});
  return {ground: getComputedStyle(svg.querySelector('rect.lss-bg')).fill,
    blocks: [...svg.querySelectorAll('g.lss-lane')].map(g => {
      const n = g.querySelector('.lss-namebg').getBoundingClientRect();
      return [getComputedStyle(g.querySelector('.lss-namebg')).fill, n.right - 4, n.top + 3];
    }).filter(b => b[2] < innerHeight - 40)};
}"""


@pytest.mark.parametrize(("view", "media"), [*((v, "screen") for v in VIEWS), ("bright", "print")])
@pytest.mark.parametrize("page", ["compare", "timeline"])
def test_a_name_block_is_seen_at_the_exports_strength(
    browser: Any, page: str, view: str, media: str
) -> None:
    """The page paints the name block OVER the band, the exports paint it opaque: what is SEEN must
    be one colour, 28 % of the hue over the slide's ground. (Red first at ``.lss-namebg`` .28, which
    was seen at 39.5 %: the re-verifier's finding on LODESTAR 2.8's stronger band. 2.7's page had
    22 % where its exports had 16 %.) Pixels, in every view and in print."""
    with _server(page) as port:
        ctx = browser.new_context(
            viewport={"width": 1440, "height": 900}, device_scale_factor=1, reduced_motion="reduce"
        )
        ctx.add_init_script(
            f"try {{ localStorage.setItem('lodestar-view', '{view}');"
            " sessionStorage.setItem('lodestar-tour-seen', '1'); } catch (e) {}"
        )
        tab = ctx.new_page()
        try:
            where = "/onepager" + ("-compare" if page == "compare" else "")
            tab.goto(f"http://127.0.0.1:{port}{where}")
            tab.wait_for_function("() => window.LSStudio && LSStudio.state().layout !== null")
            tab.emulate_media(media=media)
            tab.wait_for_timeout(400)
            got = tab.evaluate(_NAME_BLOCKS)
            img = Png(tab.screenshot())
        finally:
            ctx.close()
    assert got["blocks"]
    ground, wrong = _rgb(got["ground"]), []
    for fill, x, y in got["blocks"]:
        want = [round(h * NAME + c * (1 - NAME)) for h, c in zip(_rgb(fill), ground, strict=True)]
        seen = img.getpixel((int(x), int(y)))[:3]
        if max(abs(a - b) for a, b in zip(seen, want, strict=True)) > 2:
            wrong.append((fill, seen, want))
    assert wrong == []


_OUTLINES = r"""(kill) => {
  const svg = document.querySelector('#lsSlide svg');
  if (kill) svg.querySelectorAll('.lss-shape').forEach(e => e.classList.remove('lss-shape'));
  const ground = getComputedStyle(svg.querySelector('rect.lss-bg')).fill;
  const bars = [...svg.querySelectorAll('.lss-item')].filter(g => !g.classList.contains('is-risk'))
    .map(g => g.querySelector('.lss-glyph')).filter(Boolean);
  const bad = bars.map(b => getComputedStyle(b)).filter(
    c => c.stroke !== ground || parseFloat(c.strokeWidth) !== 0.5).length;
  return [bars.length, bad];
}"""


@pytest.mark.parametrize(("view", "media"), [*((v, "screen") for v in VIEWS), ("bright", "print")])
@pytest.mark.parametrize("page", ["compare", "timeline"])
def test_every_bar_and_milestone_is_outlined_in_the_slides_ground(
    browser: Any, page: str, view: str, media: str
) -> None:
    """LODESTAR 2.8's 16 % band: each bar and milestone stands off it by a 0.5-pt outline in the
    slide's own ground, as COMPUTED by the browser (a rule another rule overrides would pass a
    reading of the sheet). The twin: the class taken off, every one of them is named."""
    with _server(page) as port:
        ctx = browser.new_context(viewport={"width": 1440, "height": 900}, reduced_motion="reduce")
        ctx.add_init_script(
            f"try {{ localStorage.setItem('lodestar-view', '{view}');"
            " sessionStorage.setItem('lodestar-tour-seen', '1'); } catch (e) {}"
        )
        tab = ctx.new_page()
        try:
            where = "/onepager" + ("-compare" if page == "compare" else "")
            tab.goto(f"http://127.0.0.1:{port}{where}")
            tab.wait_for_function("() => window.LSStudio && LSStudio.state().layout !== null")
            tab.emulate_media(media=media)
            bars, bad = tab.evaluate(_OUTLINES, False)
            assert bars >= 3 and bad == 0, (bars, bad)
            assert tab.evaluate(_OUTLINES, True) == [bars, bars]
        finally:
            ctx.close()
