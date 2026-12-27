"""A swimlane's chosen background as Chromium PAINTS it (LODESTAR 2.8.1): every view, and print.

White is the slide's own ground: no band is painted, so the slide is white where the exports are.
Grey is an alpha over that ground, seen as the exports' E2E2E2 in Bright and in print and as the
ruled step in the dark views (R-A192-1) — and the month lines still show through both. The whole
swimlane takes it: the chart, the name block and Compare's CHANGE SUMMARY box. The oracle is the
screen's own pixels against the values typed here; the lines between the swimlanes (LODESTAR 2.9)
are held to the swimlanes' own edges and to a colour typed per view. The twins serve
a painter that forgets one surface, in memory.
"""

from __future__ import annotations

import html
import json
import re
from collections.abc import Iterator
from contextlib import contextmanager
from itertools import pairwise
from typing import Any

import pytest
from lodestar_probe import form, request
from png_pixels import Png
from test_lodestar_lane_bands_browser import VIEWS, _mode, _server
from test_lodestar_lane_tokens import GREY

from web.browser_chrome import chrome_kwargs

_SLIDE_JS = "lodestar_slide.js"
#: White's own ground per view, typed: the slide's.
GROUND = {
    "bright": (255, 255, 255),
    "dark": (0x0E, 0x15, 0x20),
    "contrast": (8, 8, 8),
    "console": (6, 0x11, 0x14),
}
#: The line between two swimlanes per view, typed (R-A193-16): in Bright and print the exports'
#: 5B6675, in a dark view its muted ink.
RULE = {
    "bright": "rgb(91, 102, 117)",
    "dark": "rgb(124, 144, 172)",
    "contrast": "rgb(207, 207, 207)",
    "console": "rgb(94, 167, 158)",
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
    wide: [...svg.querySelectorAll('.lss-lane-divider')].map(e => getComputedStyle(e).strokeWidth),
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
    pane = served[served.index("id=lsGrounds>") :]
    names = re.findall(
        r'<input type=hidden name=lane\d+ value="([^"]*)">', pane[: pane.index("</form>")]
    )
    fields = {"action": "apply"}
    for n, (name, ground) in enumerate(zip(names, grounds, strict=True), start=1):
        fields |= {f"lane{n}": html.unescape(name), f"ground{n}": ground}
    got = form(port, base + "/grounds", fields)
    assert got.status == 303 and got.headers["location"] == base + "#lsGrounds", got.status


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


def _lines_wrong(got: dict[str, Any], seen: str) -> list[str]:
    """What is wrong with the lines the page drew, judged from the swimlanes' own edges: one in the
    middle of every gap, one half a point under the last only when it is White, each from the name
    column to the slide's right edge (Compare: the CHANGE SUMMARY's), in the view's colour, 0.6 pt
    — and none of 2.8.1's faint ones beside them."""
    lanes, L = got["L"]["lanes"], got["L"]
    want = [(a["y1"] + b["y0"]) / 2 for a, b in pairwise(lanes)]
    if lanes[-1].get("ground") == "White":
        want.append(lanes[-1]["y1"] + 0.5)
    out = [f"{got['plain']} faint lines"] if got["plain"] else []
    if [r["y"] for r in got["rules"]] != pytest.approx(want, abs=1e-6):
        out.append(f"heights {[r['y'] for r in got['rules']]}, want {want}")
    out += [f"runs {r['x']}" for r in got["rules"] if r["x"] != [L["x0"], L["right"]]]
    out += [f"colour {r['ink']}" for r in got["rules"] if r["ink"] != RULE[seen]]
    return out + [f"width {w}" for w in got["wide"] if w != "0.6px"]


def _hidden(got: dict[str, Any], img: Png, seen: str) -> list[str]:
    """Where a line is painted over: from edge to edge, the columns in which no pixel at its height
    (or one beside it: a line of a pixel and a half falls between two) is nearer to the line's own
    colour than to the slide's ground — under the data-date caption's halo, say."""
    ink = tuple(int(v) for v in re.findall(r"\d+", RULE[seen]))
    k, dx, dy = got["ctm"]

    def far(px: tuple[int, ...], colour: tuple[int, ...]) -> int:
        return sum(abs(a - b) for a, b in zip(px[:3], colour, strict=True))

    out = []
    for r in got["rules"]:
        y = int((dy + r["y"] * k) * 2)
        x0, x1 = (int((dx + x * k) * 2) for x in r["x"])
        gone = 0
        for x in range(x0 + 2, x1 - 2):
            seen_at = [img.getpixel((x, y + d)) for d in (-1, 0, 1)]
            gone += all(far(px, GROUND[seen]) < far(px, ink) for px in seen_at)
        if gone > 4:
            out.append(f"line at {r['y']}: {gone} of {x1 - x0} pixels hidden")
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
    """White over White, Grey over White, a tint between — by pixels, exactly — and White or Grey
    as the last. Print is Bright's whatever view is on screen."""
    seen = "bright" if media == "print" else view
    with _server(page) as port:
        for grounds in PICKED[page]:
            _choose(port, page, grounds)
            got, img = _look(browser, port, page, view, media)
            assert [ln.get("ground", "") for ln in got["L"]["lanes"]] == grounds
            assert _wrong(got, img, seen, grounds) == []
            # the 3-pt edges keep their swimlanes' own colours
            assert len(set(got["edges"])) == len(grounds)
            assert _lines_wrong(got, seen) == [] and _hidden(got, img, seen) == []


@pytest.mark.parametrize("page", ["timeline", "compare"])
def test_with_no_background_chosen_the_page_paints_no_ground_but_the_lines_between(
    browser: Any, page: str
) -> None:
    with _server(page) as port:
        got, _img = _look(browser, port, page, "bright")
        # lead note: no line of this class and one faint `.lss-lane-line` a swimlane until 2.9
        assert _lines_wrong(got, "bright") == [] and len(got["rules"]) == len(got["L"]["lanes"]) - 1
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


@pytest.mark.parametrize(
    ("anchor", "broken", "named"),
    [
        # no line at all; the CHANGE SUMMARY left out; 2.8.1's faint line kept beside the new one
        ("(L.dividers || [])", "[]", "heights"),
        ("laneLine(g, L, right, i)", "laneLine(g, L, L.x1, i)", "runs"),
        ("laneLine(g, L, right, i)", "laneLine(g, L, right, i), g.appendChild(el('line', "
         "{ x1: 0, y1: ln.y1, x2: 9, y2: ln.y1, class: 'lss-lane-line' }))", "2 faint lines"),
        # the header rule's grey
        ('class: "lss-lane-divider"', 'class: "lss-rule"', "heights"),
        # the last line under the data-date caption's halo
        ("if (i < L.lanes.length - 1) laneLine(g, L, right, i);", "laneLine(g, L, right, i);"
         " if (i === L.lanes.length - 1) L = Object.assign({}, L, { dividers: [] });",
         "pixels hidden"),
    ],
)  # fmt: skip
def test_mutation_a_wrong_line_between_the_swimlanes_is_named(
    browser: Any, anchor: str, broken: str, named: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    """RED first: the painter with its lines wrong, served in memory."""
    from schedule_forensics.lodestar import server as server_mod

    real = server_mod.LodestarServer.__init__

    def patched(self: Any, *a: Any, **k: Any) -> None:
        real(self, *a, **k)
        data, ctype = self.assets[_SLIDE_JS]
        text = data.decode("utf-8")
        assert text.count(anchor) == 1, anchor
        self.assets[_SLIDE_JS] = (text.replace(anchor, broken).encode("utf-8"), ctype)

    monkeypatch.setattr(server_mod.LodestarServer, "__init__", patched)
    with _server("compare") as port:
        _choose(port, "compare", ["White", "", "White"])
        got, img = _look(browser, port, "compare", "bright")
        wrong = _lines_wrong(got, "bright") + _hidden(got, img, "bright")
    assert any(named in w for w in wrong), wrong


# ── the two panes, driven (R-A192-14) ──────────────────────────────────────────────────────────

#: Each pane (typed): its Format entry, its form and list, what is chosen, the layout's word for it
#: on swimlane 2, the step's name, its reset and what the reset's step is called.
DRIVEN = {
    "grounds": ("Swimlane background colour…", "lsPaneGrounds", "lsGrounds", "lsGround", "Grey",
                "Swimlane background colours changed", "Default background colours",
                "Swimlane background colours back to default"),
    "colours": ("Bar and milestone colour…", "lsPaneColours", "lsColours", "lsColour", "Rose",
                "Bar and milestone colours changed", "Default bar and milestone colours",
                "Bar and milestone colours back to default"),
}  # fmt: skip
_LANE2 = """() => { const ln = LSStudio.state().layout.lanes[1];
  return [ln.ground || '', ln.color]; }"""
_PATH = {"timeline": "/onepager", "compare": "/onepager-compare"}


@pytest.mark.parametrize("page", ["timeline", "compare"])
def test_with_scripting_on_a_choice_in_either_pane_commits_at_once_and_its_reset_is_its_own(
    browser: Any, page: str
) -> None:
    """Format's two entries, one after the other: a pointer's choice repaints the slide at once,
    one step of the log, the toast names it and the pane stays open; the other thing does not
    move. Each reset puts back its own alone, and Undo gives it back."""
    with _server(page) as port:
        ctx = browser.new_context(viewport={"width": 1440, "height": 900}, reduced_motion="reduce")
        ctx.add_init_script(
            "try { sessionStorage.setItem('lodestar-tour-seen', '1'); } catch (e) {}"
        )
        tab = ctx.new_page()
        try:
            tab.goto(f"http://127.0.0.1:{port}{_PATH[page]}")
            tab.wait_for_function("() => window.LSStudio && LSStudio.state().layout !== null")
            first = tab.evaluate(_LANE2)
            seen = [first]
            for entry, pane, _form, sel, choice, label, _reset, _back in DRIVEN.values():
                tab.click("#lsMenuFormat > summary")
                tab.click(f"text={entry}")
                tab.wait_for_selector(f"#{pane}", state="visible")
                tab.click(f"#{sel}2")  # the pointer's: a change then commits at once
                tab.select_option(f"#{sel}2", choice)
                tab.wait_for_function("l => LSStudio.state().undoLabel === l", arg=label)
                assert tab.input_value(f"#{sel}2") == choice and tab.is_visible(f"#{pane}")
                what = label.removesuffix(" changed")
                assert f"{what} applied — on both pages" in tab.inner_text("#lsToasts")
                seen.append(tab.evaluate(_LANE2))
                tab.keyboard.press("Escape")
                tab.keyboard.press("Escape")
            assert seen == [first, ["Grey", first[1]], ["Grey", 6]] and first[0] == ""
            both = seen[-1]
            for (_e, pane, form_id, *_r, reset, back), left in zip(
                DRIVEN.values(), (["", 6], ["Grey", first[1]]), strict=True
            ):
                tab.evaluate(f"() => {{ location.hash = '{pane}'; }}")
                assert tab.inner_text(f"#{form_id} button[value=default]").strip() == reset
                tab.click(f"#{form_id} button[value=default]")
                tab.wait_for_function("l => LSStudio.state().undoLabel === l", arg=back)
                assert tab.evaluate(_LANE2) == left
                tab.evaluate("() => document.getElementById('lsUndo').click()")
                tab.wait_for_function("l => LSStudio.state().undoLabel !== l", arg=back)
                assert tab.evaluate(_LANE2) == both
        finally:
            ctx.close()


def test_the_palette_opens_each_pane_and_each_default_clears_its_own(browser: Any) -> None:
    """Ctrl+K, the entry's words, Enter: the two panes and the two resets, by the names the menu
    gives them."""
    with _server("timeline") as port:
        ctx = browser.new_context(viewport={"width": 1440, "height": 900}, reduced_motion="reduce")
        ctx.add_init_script(
            "try { sessionStorage.setItem('lodestar-tour-seen', '1'); } catch (e) {}"
        )
        tab = ctx.new_page()

        def run(words: str) -> None:
            tab.keyboard.press("Control+k")
            tab.wait_for_function("() => document.activeElement.id === 'lsPaletteQ'")
            tab.keyboard.type(words)
            assert tab.locator("#lsPalette .ls-palette-item").count() == 1, words
            tab.keyboard.press("Enter")

        try:
            _choose(port, "timeline", ["", "Grey"])
            tab.goto(f"http://127.0.0.1:{port}/onepager")
            tab.wait_for_function("() => window.LSStudio && LSStudio.state().layout !== null")
            for entry, pane, *_r in DRIVEN.values():
                run(entry)
                tab.wait_for_selector(f"#{pane}", state="visible")
                tab.keyboard.press("Escape")
                tab.keyboard.press("Escape")
            tab.goto(f"http://127.0.0.1:{port}/onepager#lsPaneColours")
            tab.click("#lsColour2")
            tab.select_option("#lsColour2", "Rose")
            tab.wait_for_function("() => LSStudio.state().layout.lanes[1].color === 6")
            for (*_e, reset, back), left in zip(DRIVEN.values(), (["", 6], ["", 1]), strict=True):
                run(reset)
                tab.wait_for_function("l => LSStudio.state().undoLabel === l", arg=back)
                assert tab.evaluate(_LANE2) == left, reset
        finally:
            ctx.close()


@pytest.mark.parametrize("page", ["timeline", "compare"])
def test_with_scripting_off_apply_and_default_post_and_land_on_the_pane_that_was_used(
    browser: Any, page: str
) -> None:
    """Both panes with no script at all: a choice, Apply — the 303 lands on the form that was used
    and only its pane is shown, the other's choice untouched —, then its own Default."""
    with _server(page) as port:
        ctx = browser.new_context(
            viewport={"width": 1440, "height": 900}, java_script_enabled=False
        )
        tab = ctx.new_page()
        url = f"http://127.0.0.1:{port}{_PATH[page]}"
        try:
            for name, (entry, pane, form_id, sel, choice, *_r) in DRIVEN.items():
                other = next(d for k, d in DRIVEN.items() if k != name)
                tab.goto(url)
                tab.click("#lsMenuFormat > summary")
                tab.click(f"text={entry}")
                assert tab.is_visible(f"#{pane}") and not tab.is_visible(f"#{other[1]}")
                tab.select_option(f"#{sel}1", choice)
                tab.click(f"#{form_id} button[value=apply]")
                assert tab.url == f"{url}#{form_id}"
                assert tab.input_value(f"#{sel}1") == choice
                assert tab.is_visible(f"#{pane}") and not tab.is_visible(f"#{other[1]}")
            # the served page's own state says the same
            served = re.search(r'<script[^>]*id="?lsState"?[^>]*>(.*?)</script>', tab.content())
            if served:
                lanes = json.loads(served.group(1))["layout"]["lanes"]
                assert lanes[0]["ground"] == "Grey" and lanes[0]["color"] == 6
            assert tab.input_value("#lsGround1") == "Grey"
            tab.click("#lsColours button[value=default]")
            assert tab.url == url + "#lsColours"
            assert (tab.input_value("#lsGround1"), tab.input_value("#lsColour1")) == ("Grey", "")
            tab.goto(url + "#lsPaneGrounds")
            tab.click("#lsGrounds button[value=default]")
            assert tab.url == url + "#lsGrounds"
            assert (tab.input_value("#lsGround1"), tab.input_value("#lsColour1")) == ("", "")
        finally:
            ctx.close()


@pytest.mark.parametrize("scripting", [True, False], ids=["script", "no-script"])
def test_a_screen_reader_hears_the_swimlane_and_what_is_chosen(
    browser: Any, scripting: bool
) -> None:
    """The browser's own accessibility tree of each pane: one combobox per swimlane, named by the
    swimlane ALONE, its value the choice in words."""
    with _server("timeline") as port:
        _choose(port, "timeline", ["", "Grey"])
        ctx = browser.new_context(
            viewport={"width": 1440, "height": 900}, java_script_enabled=scripting
        )
        tab = ctx.new_page()
        try:
            tab.goto(f"http://127.0.0.1:{port}/onepager")
            names = tab.eval_on_selector_all(
                "#lsGrounds input[type=hidden]", "ns => ns.map(n => n.value)"
            )
            assert len(names) == 2
            for pane, title, said in (
                ("lsPaneGrounds", "Swimlane background colour",
                 ["Light tint of its bar colour", "Grey"]),
                ("lsPaneColours", "Bar and milestone colour",
                 ["Default (Blue)", "Default (Orange)"]),
            ):  # fmt: skip
                tab.goto(f"http://127.0.0.1:{port}/onepager#{pane}")
                region = tab.get_by_role("region", name=title, exact=True)
                assert region.is_visible() and region.get_by_role("combobox").count() == 2
                for name, words in zip(names, said, strict=True):
                    box = region.get_by_role("combobox", name=name, exact=True)
                    assert box.count() == 1, (pane, name)
                    chosen = box.evaluate("s => s.selectedOptions[0].textContent")
                    assert chosen == words, (pane, name)
        finally:
            ctx.close()


#: A row's geometry: each row's name and list side by side, in line with the heading's two words,
#: inside the pane, and the longest choice whole in its list. ``[]`` is the answer wanted.
_ROWS = """(pane) => {
  const p = document.getElementById(pane), out = [], box = e => e.getBoundingClientRect();
  const text = e => { const r = document.createRange(); r.selectNodeContents(e); return box(r); };
  const [h1, h2] = p.querySelectorAll('.ls-lanes-head > span'), edge = box(p);
  if (p.scrollWidth > p.clientWidth) out.push('the pane scrolls sideways');
  if (Math.abs(box(h1).top - box(h2).top) > 8) out.push('the heading row is broken');
  const pen = document.createElement('canvas').getContext('2d');
  const rows = [...p.querySelectorAll('.aismat-field')];
  rows.forEach((row, i) => {
    const label = row.querySelector('label'), sel = row.querySelector('select');
    const a = text(label), b = box(sel), cs = getComputedStyle(sel);
    if (a.right > b.left || a.bottom < b.top || a.top > b.bottom)
      out.push(i + ': not side by side');
    if (Math.abs(a.left - box(h1).left) > 1 || Math.abs(b.left - box(h2).left) > 1)
      out.push(i + ': not under its heading');
    if (b.right > edge.right || a.left < edge.left) out.push(i + ': out of the pane');
    if (i && a.top < box(rows[i - 1]).bottom) out.push(i + ': over the row before it');
    pen.font = cs.font;
    const room = sel.clientWidth - parseFloat(cs.paddingLeft) - parseFloat(cs.paddingRight);
    for (const o of sel.options) if (pen.measureText(o.text).width > room)
      out.push(i + ': "' + o.text + '" is cut');
  });
  return out; }"""
_LONG = "Integrated avionics, guidance and navigation verification with the vehicle systems teams 1"


def _long_names(sheet: Any = None) -> Any:
    """A Timeline of three swimlanes: a short name, one of 90 characters, and 90 with no space."""
    from test_lodestar_header_browser import _studio

    from schedule_forensics.web import lodestar_actions as la
    from schedule_forensics.web import onepager_actions as oa
    from schedule_forensics.web.onepager import TEMPLATE_ROWS

    names = {"Dallas": _LONG, "Crew Life": "W" * 90}
    book = la._workbook(tuple((names.get(r[0], r[0]), *r[1:]) for r in TEMPLATE_ROWS))

    @contextmanager
    def held() -> Iterator[int]:
        with _studio(sheet) as (st, port):
            oa.load_list(st, "long.xlsx", book, max_bytes=20 << 20)
            yield port

    return held()


def _broken_rows(browser: Any, scripting: bool, sheet: Any = None) -> dict[tuple[str, int], Any]:
    wrong: dict[tuple[str, int], Any] = {}
    with _long_names(sheet) as port:
        ctx = browser.new_context(
            viewport={"width": 1440, "height": 900}, java_script_enabled=scripting
        )
        tab = ctx.new_page()
        try:
            for pane in ("lsPaneGrounds", "lsPaneColours"):
                tab.goto(f"http://127.0.0.1:{port}/onepager")
                if scripting:
                    tab.wait_for_function("() => window.LSStudio && LSStudio.state().layout")
                tab.goto(f"http://127.0.0.1:{port}/onepager#{pane}")
                tab.wait_for_selector(f"#{pane}", state="visible")
                assert tab.locator(f"#{pane} .aismat-field").count() == 3
                for width in (1440, 1000, 580, 360):
                    tab.set_viewport_size({"width": width, "height": 720})
                    if got := tab.evaluate(_ROWS, pane):
                        wrong[(pane, width)] = got
        finally:
            ctx.close()
    return wrong


@pytest.mark.parametrize("scripting", [True, False], ids=["script", "no-script"])
def test_a_90_character_name_and_a_360_px_window_do_not_break_a_row(
    browser: Any, scripting: bool
) -> None:
    assert len(_LONG) == 90
    assert _broken_rows(browser, scripting) == {}


@pytest.mark.parametrize(
    ("rule", "named"),
    [
        (".ls-lanes>.aismat-field{display:flex}", "not side by side"),
        (".ls-lanes .aismat-label{overflow-wrap:normal}", "not side by side"),
        (".ls-lanes>.aismat-field{grid-template-columns:1fr 1.3fr}", "is cut"),
    ],
    ids=["the name over its list", "a name that does not wrap", "a list too narrow"],
)
def test_mutation_a_broken_row_is_named(browser: Any, rule: str, named: str) -> None:
    """RED first: the sheet with one rule more — the check names what broke."""
    wrong = _broken_rows(browser, True, lambda css: css + "\n" + rule)
    assert any(named in w for got in wrong.values() for w in got), wrong
