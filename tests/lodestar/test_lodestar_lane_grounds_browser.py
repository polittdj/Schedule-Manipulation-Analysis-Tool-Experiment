"""A swimlane's chosen background as Chromium PAINTS it (LODESTAR 2.8.1): every view, and print.

White is the slide's own ground: no band is painted, so the slide is white where the exports are.
Grey is an alpha over that ground, seen as the exports' E2E2E2 in Bright and in print and as the
ruled step in the dark views (R-A192-1) — and the month lines still show through both. The whole
swimlane takes it: the chart, the name block and Compare's CHANGE SUMMARY box. The oracle is the
screen's own pixels against the values typed here; the hairlines are held to where the exporters
draw theirs. The twins serve a painter that forgets one surface, in memory.
"""

from __future__ import annotations

import html
import json
import re
from collections.abc import Iterator
from typing import Any

import pytest
from lodestar_probe import form, request
from png_pixels import Png
from test_lodestar_lane_bands_browser import VIEWS, _mode, _server
from test_lodestar_lane_tokens import GREY

from schedule_forensics.reports import onepager as op
from web.browser_chrome import chrome_kwargs

_SLIDE_JS = "lodestar_slide.js"
#: White's own ground per view, typed: the slide's.
GROUND = {
    "bright": (255, 255, 255),
    "dark": (0x0E, 0x15, 0x20),
    "contrast": (8, 8, 8),
    "console": (6, 0x11, 0x14),
}


@pytest.fixture(scope="module")
def browser() -> Iterator[Any]:
    pytest.importorskip("playwright", reason="playwright not installed (runtime stays stdlib-only)")
    from playwright.sync_api import sync_playwright

    pw = sync_playwright().start()
    b = pw.chromium.launch(**chrome_kwargs())
    yield b
    b.close()
    pw.stop()


_READ = r"""() => {
  const L = LSStudio.state().layout, svg = document.querySelector('#lsSlide svg');
  svg.scrollIntoView({block: 'start'});
  const r = svg.getBoundingClientRect(), m = svg.getScreenCTM();
  const line = e => ({y: +e.getAttribute('y1'), x: [+e.getAttribute('x1'), +e.getAttribute('x2')],
    ink: getComputedStyle(e).stroke});
  return {L: {lanes: L.lanes, x0: L.lane_col_x0, name1: L.lane_col_x1, x1: L.x1,
      right: L.summary_x1 || L.x1, months: L.months.map(t => t.x), row: [L.year_y1, L.mon_y1],
      sums: (L.summaries || []).map(s => [s.lane, s.x0, s.x1, s.y0, s.y1])},
    rules: [...svg.querySelectorAll('.lss-lane-divider')].map(line),
    plain: svg.querySelectorAll('.lss-lane-line').length,
    edges: [...svg.querySelectorAll('g.lss-lane')].map(g => getComputedStyle(
      [...g.querySelectorAll('rect')].find(e => e.getAttribute('width') === '3')).fill),
    rect: [r.x, r.y, r.width, r.height], ctm: [m.a, m.e - r.x, m.f - r.y]};
}"""


def _look(
    browser: Any, port: int, page: str, view: str, media: str = "screen"
) -> tuple[dict[str, Any], Png]:
    ctx = browser.new_context(
        viewport={"width": 1440, "height": 900}, device_scale_factor=2, reduced_motion="reduce"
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
        got = tab.evaluate(_READ)
        x, y, w, h = got["rect"]
        shot = tab.screenshot(clip={"x": x, "y": y, "width": w, "height": h})
    finally:
        ctx.close()
    return got, Png(shot)


def _choose(port: int, page: str, grounds: list[str]) -> None:
    """The backgrounds chosen on the plain form, as with scripting off (a 303 on the form)."""
    base = "/onepager-compare" if page == "compare" else "/onepager"
    served = request(port, "GET", base).body.decode("utf-8")
    names = re.findall(r'<input type=hidden name=lane\d+ value="([^"]*)">', served)
    fields = {"action": "apply"}
    for n, (name, ground) in enumerate(zip(names, grounds, strict=True), start=1):
        fields |= {f"lane{n}": html.unescape(name), f"colour{n}": "", f"ground{n}": ground}
    got = form(port, base + "/colours", fields)
    assert got.status == 303 and got.headers["location"] == base + "#lsColours", got.status


def _wrong(got: dict[str, Any], img: Png, view: str, grounds: list[str]) -> list[str]:
    """Every surface of every swimlane that is not its background: the chart (mid-way between two
    month lines), the name block (its free right end) and the summary box (its free left edge)."""
    r, g, b = (int(GREY[f"lodestar:{view}"][i : i + 2], 16) for i in (1, 3, 5))
    grey = (r, g, b)
    k, dx, dy = got["ctm"]
    s = 2  # the screenshot's pixels per CSS pixel
    L = got["L"]
    out = []

    def at(x: float, y0: float, y1: float) -> tuple[int, int, int]:
        colour, _share = _mode(
            img,
            int((dx + x * k) * s),
            int((dy + (y0 + 1.2) * k) * s),
            int((dy + (y1 - 1.2) * k) * s),
        )
        return colour

    months = L["months"]
    for i, (lane, ground) in enumerate(zip(L["lanes"], grounds, strict=True)):
        if not ground:
            continue
        want = GROUND[view] if ground == "White" else grey
        y0, y1 = lane["y0"], lane["y1"]
        spots = {f"chart {n}": (months[n] + months[n + 1]) / 2 for n in range(0, 8)}
        spots["name block"] = L["name1"] - 2
        for j, sx0, _sx1, _sy0, _sy1 in L["sums"]:
            if j == i:
                spots["summary"] = sx0 + 1.4
        for where, x in spots.items():
            seen = at(x, y0, y1)
            if seen != want:
                out.append(f"{lane['name']} {ground} {where}: {seen} (want {want})")
        # a month line still shows through it, one column of the slide's own dotted grid
        line = [
            sum(
                img.getpixel((int((dx + x * k) * s) + d, yy))[:3] != want
                for yy in range(int((dy + (y0 + 1) * k) * s), int((dy + (y1 - 1) * k) * s))
                for d in (-1, 0, 1)
            )
            for x in months[1:8]
        ]
        if min(line) == 0:
            out.append(f"{lane['name']} {ground}: a month line is hidden ({line})")
    return out


#: What is chosen, swimlane by swimlane (the Timeline draws two, Compare three).
PICKED = {
    "timeline": (["White", "White"], ["Grey", "White"]),
    "compare": (["White", "White", "Grey"], ["Grey", "", "White"]),
}
CASES = [*((v, "screen") for v in VIEWS), ("bright", "print"), ("dark", "print")]


@pytest.mark.parametrize(("view", "media"), CASES)
@pytest.mark.parametrize("page", ["timeline", "compare"])
def test_the_whole_swimlane_is_its_background(
    browser: Any, page: str, view: str, media: str
) -> None:
    """White over White, Grey over White, a tint between — by pixels, exactly — and White as the
    last. Print is Bright's whatever view is on screen."""
    seen = "bright" if media == "print" else view
    with _server(page) as port:
        for grounds in PICKED[page]:
            _choose(port, page, grounds)
            got, img = _look(browser, port, page, view, media)
            assert [ln.get("ground", "") for ln in got["L"]["lanes"]] == grounds
            assert _wrong(got, img, seen, grounds) == []
            # the 3-pt edges keep their swimlanes' own colours
            assert len(set(got["edges"])) == len(grounds)
            # the hairlines: where the exporters draw them, and nowhere else
            lanes = [
                op.Lane(ln["name"], [], 0, i, ln["y0"], ln["y1"], 1, 0, [], ln.get("ground", ""))
                for i, ln in enumerate(got["L"]["lanes"])
            ]
            want = [
                {"y": y, "x": [got["L"]["x0"], got["L"]["right"]]}
                for _i, y in op.lane_dividers(lanes)
            ]
            assert [{k: r[k] for k in ("y", "x")} for r in got["rules"]] == want != []
            assert got["plain"] == len(grounds) - len(want)


@pytest.mark.parametrize("page", ["timeline", "compare"])
def test_with_no_background_chosen_the_page_paints_no_ground_and_no_hairline(
    browser: Any, page: str
) -> None:
    with _server(page) as port:
        got, _img = _look(browser, port, page, "bright")
        assert (got["rules"], got["plain"]) == ([], len(got["L"]["lanes"]))
        assert all("ground" not in ln for ln in got["L"]["lanes"])


@pytest.mark.parametrize(
    ("anchor", "broken", "named"),
    [
        # the chosen background painted OVER the band and the name block, not in their place
        ("if (ground) g.appendChild", "if (ground) paintBand(g, ln, c), g.appendChild", "chart"),
        # Compare's summary box left in its tint
        ('class: ground || "lss-sum-bg"', 'class: "lss-sum-bg"', "summary"),
        # an opaque ground: the month lines go
        (
            "height: ln.y1 - ln.y0, class: ground }",
            'height: ln.y1 - ln.y0, class: "lss-bg" }',
            "month line",
        ),
    ],
)
def test_mutation_a_surface_left_in_its_tint_is_named(
    browser: Any, anchor: str, broken: str, named: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    """RED first: the painter with one surface wrong, served in memory — the pixels name it."""
    from schedule_forensics.lodestar import server as server_mod

    real = server_mod.LodestarServer.__init__

    def patched(self: Any, *a: Any, **k: Any) -> None:
        real(self, *a, **k)
        data, ctype = self.assets[_SLIDE_JS]
        text = data.decode("utf-8")
        assert text.count(anchor) >= 1, anchor
        text = text.replace(anchor, broken)
        if "paintBand" in broken:
            text = text.replace(
                "  function laneGround(ln)",
                "  function paintBand(g, ln, c) { g.appendChild(el('rect', { x: 0, y: ln.y0, "
                "width: 960, height: ln.y1 - ln.y0, fill: c, class: 'lss-band' })); }\n"
                "  function laneGround(ln)",
                1,
            )
        self.assets[_SLIDE_JS] = (text.encode("utf-8"), ctype)

    monkeypatch.setattr(server_mod.LodestarServer, "__init__", patched)
    with _server("compare") as port:
        grounds = ["White", "Grey", "White"]
        _choose(port, "compare", grounds)
        got, img = _look(browser, port, "compare", "bright")
        wrong = _wrong(got, img, "bright", grounds)
    assert any(named in w for w in wrong), wrong


# ── the form, driven ──────────────────────────────────────────────────────────────────────────


def test_a_choice_commits_at_once_with_scripting_on_and_with_apply_with_it_off(
    browser: Any,
) -> None:
    """The list beside each colour (``#lsGround{n}``): with scripting on a pointer's choice repaints
    the slide at once, one step of the log, and Undo takes it back; with it off, Apply posts it and
    lands on the form. The Format menu's entry names it."""
    with _server("timeline") as port:
        url = f"http://127.0.0.1:{port}/onepager"
        ctx = browser.new_context(viewport={"width": 1440, "height": 900}, reduced_motion="reduce")
        ctx.add_init_script(
            "try { sessionStorage.setItem('lodestar-tour-seen', '1'); } catch (e) {}"
        )
        tab = ctx.new_page()
        try:
            tab.goto(url)
            tab.wait_for_function("() => window.LSStudio && LSStudio.state().layout !== null")
            tab.click("summary:has-text('Format')")
            tab.click("text=Swimlane colours and backgrounds…")
            tab.wait_for_selector("#lsGround2", state="visible")
            tab.click("#lsGround2")  # the pointer's: a change then commits at once
            tab.select_option("#lsGround2", "Grey")
            tab.wait_for_function("() => LSStudio.state().layout.lanes[1].ground === 'Grey'")
            assert tab.input_value("#lsGround2") == "Grey"
            label = tab.evaluate("() => LSStudio.state().undoLabel")
            assert label == "Swimlane backgrounds changed", label
            tab.evaluate("() => document.getElementById('lsUndo').click()")
            tab.wait_for_function("() => !LSStudio.state().layout.lanes[1].ground")
        finally:
            ctx.close()
        ctx = browser.new_context(
            viewport={"width": 1440, "height": 900}, java_script_enabled=False
        )
        tab = ctx.new_page()
        try:
            tab.goto(url + "#lsPaneColours")
            tab.select_option("#lsGround1", "White")
            tab.click("#lsColours button[value=apply]")
            assert tab.url.endswith("/onepager#lsColours")
            assert tab.input_value("#lsGround1") == "White"
            page_state = re.search(r'<script[^>]*id="?lsState"?[^>]*>(.*?)</script>', tab.content())
            if page_state:  # the served page's own state says the same
                lanes = json.loads(page_state.group(1))["layout"]["lanes"]
                assert lanes[0]["ground"] == "White"
        finally:
            ctx.close()
