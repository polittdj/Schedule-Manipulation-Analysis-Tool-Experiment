"""A chosen timeline as Chromium PAINTS it (LODESTAR 2.10): the third painter, read back.

The fifteen decks of ``timescale_kit``, each in LODESTAR's own page, served the way an operator
sees it: the rows the page draws are the layout's, label for label and stroke for stroke, and the
same words the PowerPoint and the PDF say (``test_lodestar_timescale_exports.py`` reads those
back); every label as MEASURED is inside its own band, clear of its neighbours, the data-date
marker and every stroke; none needs the painter's squeeze. In the four views and in print the
rows are read in the views' own inks, on both grounds.

Each check of the painter has a ``test_mutation_*`` twin: the script the browser runs is broken in
memory, never on disk, and the same check is red by name.
"""

from __future__ import annotations

import socketserver
import threading
from collections.abc import Iterator
from contextlib import AbstractContextManager, contextmanager
from typing import Any

import pytest
import timescale_kit as kit
from test_lodestar_frame_browser import _over, _ratio, _rgba
from test_lodestar_page_space_browser import _FACES, _LOAD_FACES, _PAINT, SVG, _measure

from reports import page_space_painters as painters
from reports import timescale_oracle as cal
from schedule_forensics.lodestar.server import LodestarServer, LodestarState
from web.browser_chrome import chrome_kwargs

VIEWS = ("dark", "bright", "contrast", "console")
SCRIPT, SHEET = "lodestar_slide.js", "lodestar_studio.css"


@pytest.fixture(scope="module")
def browser() -> Iterator[Any]:
    pytest.importorskip("playwright", reason="playwright not installed (runtime stays stdlib-only)")
    from playwright.sync_api import sync_playwright

    pw = sync_playwright().start()
    b = pw.chromium.launch(**chrome_kwargs())
    yield b
    b.close()
    pw.stop()


def _open(
    browser: Any, name: str, *, view: str = "bright", patch: tuple[str, str, str] | None = None
) -> AbstractContextManager[tuple[Any, list[dict[str, Any]]]]:
    """:func:`served` for one deck of the kit."""
    return served(browser, kit.built(name)[0], kit.DECKS[name][0], view=view, patch=patch)


@contextmanager
def served(
    browser: Any,
    st: LodestarState,
    which: str,
    *,
    view: str = "bright",
    patch: tuple[str, str, str] | None = None,
) -> Iterator[tuple[Any, list[dict[str, Any]]]]:
    """``(the page, every slide's layout as the page was handed it)`` of a session's ``which``."""
    srv = LodestarServer(0, st, kit.TODAY)
    if patch is not None:
        asset, old, new = patch
        data, ctype = srv.assets[asset]
        assert data.count(old.encode()) == 1, f"the mutation's anchor moved in {asset}: {old!r}"
        srv.assets[asset] = (data.replace(old.encode(), new.encode()), ctype)
    thread = threading.Thread(target=srv.serve_forever, kwargs={"poll_interval": 0.05}, daemon=True)
    thread.start()
    ctx = browser.new_context(viewport={"width": 1500, "height": 950}, reduced_motion="reduce")
    ctx.add_init_script(
        f"try {{ localStorage.setItem('lodestar-view', '{view}');"
        " sessionStorage.setItem('lodestar-tour-seen', '1'); } catch (e) {}"
    )
    page = ctx.new_page()
    errors: list[str] = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    path = "/onepager" if which == "timeline" else "/onepager-compare"
    try:
        page.goto(f"http://127.0.0.1:{srv.server_port}{path}")
        page.wait_for_function("() => window.LSStudio && LSStudio.state().layout !== null")
        page.wait_for_function(
            "() => { const S = LSStudio.state();"
            " return !!S.pages || (S.continued || []).length < 2; }"
        )
        assert page.evaluate(_LOAD_FACES, list(_FACES)) == [], "a slide face did not load"
        layouts = page.evaluate("() => LSStudio.state().pages || [LSStudio.state().layout]")
        yield page, layouts
        assert errors == [], errors
    finally:
        ctx.close()
        socketserver.BaseServer.shutdown(srv)
        srv.server_close()
        thread.join(timeout=10)


#: How the rows are painted beside where: each shaded band's foot, each stroke's dashes by its
#: row, each label's letter-spacing.
_HOW = r"""(sel) => {
  const svg = document.querySelector(sel), n = (e, k) => Number(e.getAttribute(k));
  return {feet: [...svg.querySelectorAll('.lss-tiers > .lss-year')]
      .map(b => n(b, 'y') + n(b, 'height')),
    rows: [...svg.querySelectorAll('.lss-tier')].map(g => ({
      dashes: [...new Set([...g.querySelectorAll('.lss-tier-line')]
        .map(l => getComputedStyle(l).strokeDasharray))],
      track: [...new Set([...g.querySelectorAll('.lss-tier-label')]
        .map(t => parseFloat(getComputedStyle(t).letterSpacing) || 0))]}))};
}"""


def _how_wrong(page: Any, layout: dict[str, Any]) -> list[str]:
    """The shading ends where the swimlanes begin (the operator, 2026-12-18, item 7: no year's
    shade over a swimlane); the lowest row's strokes are dotted and no other's; each label is
    spaced as its width was measured."""
    how, tiers = page.evaluate(_HOW, SVG), layout["tiers"]
    out = [
        f"a year's shade runs down to {foot}, the swimlanes begin at {layout['lanes_y0']}"
        for foot in how["feet"]
        if abs(foot - layout["lanes_y0"]) > 0.01
    ]
    for t, got in zip(tiers, how["rows"], strict=False):
        dotted = [d != "none" for d in got["dashes"]]
        if dotted != [t["style"] == "dotted"]:
            out.append(f"{t['unit']} strokes are dashed {got['dashes']}, the row is {t['style']}")
        if got["track"] != [t["track"]]:
            out.append(f"{t['unit']} labels are spaced {got['track']}, not {t['track']}")
    return out


def _faults(page: Any, layout: dict[str, Any]) -> list[str]:
    """Everything wrong with the rows of the slide now painted: against the layout's own numbers,
    then as measured by the browser."""
    rows = painters.svg_rows(page.evaluate(painters.SVG_ROWS, SVG))
    painted = _measure(page, layout)
    boxes = {t.owner: (t.x0, t.y0, t.x1, t.y1) for t in painted.scene.texts if t.role == "tier"}
    line = [(a, b) for a, b, _x in page.evaluate(painters.SVG_TODAY, f"{SVG} .lss-dd line")]
    return [
        *painters.rows_problems(rows, layout, export=False),
        *_how_wrong(page, layout),
        *painted.problems,
        *painters.unplaced(painted, layout),
        *(f"{k} [{w}] {d}" for k, w, d in cal.tier_faults(layout, boxes)),
        *(str(f) for f in painters.judged(painted) if f.kind != "text_on_text" or "tier" in str(f)),
        *(f"squeezed: {s}" for s in painted.squeezed),
        *(painters.spans_problems(line, layout) if layout["today_x"] is not None else []),
    ]


@pytest.mark.parametrize("name", list(kit.DECKS))
def test_every_slide_is_painted_as_its_layout_says(browser: Any, name: str) -> None:
    _st, _plain, deck = kit.built(name)
    with _open(browser, name) as (page, layouts):
        assert len(layouts) == len(deck.pages)
        for k, (layout, built) in enumerate(zip(layouts, deck.pages, strict=True)):
            if k:
                page.evaluate(_PAINT, layout)
            assert [t["unit"] for t in layout["tiers"]] == [t.unit for t in built.tiers]
            assert _faults(page, layout) == []
            # the usual years and months are drawn nowhere, and the rows once
            assert page.locator(f"{SVG} .lss-tiers").count() == 1
            assert page.locator(f"{SVG} :is(.lss-year-label, .lss-month-line)").count() == 0
            said = [
                [b["label"] for b in t["bands"] if b["label_x"] is not None]
                for t in layout["tiers"]
            ]
            rows = painters.svg_rows(page.evaluate(painters.SVG_ROWS, SVG))
            assert [[lb[0] for lb in r.labels] for r in rows] == said


def test_the_half_year_at_the_data_date_is_named_on_the_page(browser: Any) -> None:
    """R-A195-27 and -34: the page paints "H1" beside the red line, its neighbours with their years,
    and "H1" over the first half year, which the slide's edge cuts."""
    with _open(browser, "the long list, half years at the data date") as (page, _layouts):
        halves, quarters = painters.svg_rows(page.evaluate(painters.SVG_ROWS, SVG))
        said = [lb[0] for lb in halves.labels]
        # lead note: the cut one had no name before R-A195-34, and the first "H1" was the line's
        assert said[:2] == ["H1", "H2 FY18"]
        at = said.index("H1", 1)
        assert said[at - 1 : at + 2] == ["H2 FY26", "H1", "H2 FY27"]
        assert [lb[0] for lb in quarters.labels].count("Q1") == 11


#: Each way the painter may go wrong: ``(asset, what it says, what it is changed to) -> a word of
#: the fault it must raise``.
BROKEN: dict[str, tuple[str, str, str, str]] = {
    "the last row is not drawn": (
        SCRIPT,
        "    L.tiers.forEach(function (t) {\n",
        "    L.tiers.slice(0, -1).forEach(function (t) {\n",
        "the quarters row is missing",
    ),
    "labels on the usual years' baseline": (
        SCRIPT,
        "{ x: b.label_x, y: t.base,",
        "{ x: b.label_x, y: t.y0 + 8.5,",
        "quarters label",
    ),
    "labels all middle": (
        SCRIPT,
        '"text-anchor": t.anchor',
        '"text-anchor": "end"',
        "AssertionError",
    ),
    "one size for every row": (SCRIPT, '"font-size": t.pt', '"font-size": 7', "quarters label"),
    "no hairline": (SCRIPT, "if (t.rule) row", "if (false) row", "quarters rule"),
    "strokes to the foot": (SCRIPT, "y2: s[2], class", "y2: s[2] - 5, class", "years line"),
    "no shading": (
        SCRIPT,
        '(b.shade ? " is-shade" : "") }));\n    });\n    L.tiers',
        '"" }));\n    });\n    L.tiers',
        "years band",
    ),
    "a year's shade over the swimlanes": (
        SCRIPT,
        "Math.max(0, L.lanes_y0 - top.y0)",
        "Math.max(0, L.lanes_y1 - top.y0)",
        "a year's shade",
    ),
    "the lowest row's lines solid": (
        SHEET,
        "stroke-width:.6;stroke-dasharray:1 2}\n.lss-tier-rule",
        "stroke-width:.6}\n.lss-tier-rule",
        "strokes are dashed",
    ),
    "the letter-spacing dropped": (
        SCRIPT,
        '"letter-spacing": t.track || null }, b.label',
        '"letter-spacing": null }, b.label',
        "labels are spaced",
    ),
    "the top row is not bold": (
        SHEET,
        ".lss-tier-label.is-top{fill:var(--text-primary);font-weight:700}",
        ".lss-tier-label.is-top{fill:var(--text-primary)}",
        "years label",
    ),
}


@pytest.mark.parametrize("what", list(BROKEN))
def test_mutation_a_broken_painter_is_named(browser: Any, what: str) -> None:
    asset, old, new, said = BROKEN[what]
    with _open(browser, "the long list", patch=(asset, old, new)) as (page, layouts):
        if said == "AssertionError":
            with pytest.raises(AssertionError):
                _faults(page, layouts[0])
            return
        assert any(said in f for f in _faults(page, layouts[0])), what


_INKS = r"""(sel) => {
  const svg = document.querySelector(sel), rgb = (e, k) => getComputedStyle(e)[k];
  const on = q => svg.querySelector(q);
  return {top: rgb(on('.lss-tier-label.is-top'), 'fill'),
    low: rgb(on('.lss-tier-label:not(.is-top)'), 'fill'),
    ground: rgb(on('.lss-bg'), 'fill'), shade: rgb(on('.lss-year.is-shade'), 'fill'),
    solid: rgb(on('.lss-tier-line.is-solid'), 'stroke'),
    dotted: rgb(on('.lss-tier-line.is-dotted'), 'stroke'),
    rule: rgb(on('.lss-tier-rule'), 'stroke')};
}"""


@pytest.mark.parametrize("view", VIEWS)
def test_the_rows_read_in_every_view_and_in_print(browser: Any, view: str) -> None:
    """Every ink is a token of the view: each label at 4.5 to 1 or more on the slide's ground and
    on the shaded band, and no stroke in the ground's own colour. In print the same rows are on
    the sheet."""
    with _open(browser, "operator's 18 tasks", view=view) as (page, layouts):
        raw = {k: _rgba(v) for k, v in page.evaluate(_INKS, SVG).items()}
        ink = {k: _over(v, raw["ground"][:3]) for k, v in raw.items()}  # a grid line is a tint
        for label in ("top", "low"):
            for ground in ("ground", "shade"):
                assert _ratio(ink[label], ink[ground]) >= 4.5, (view, label, ground, ink)
        assert all(ink[k] != ink["ground"] for k in ("solid", "dotted", "rule")), (view, ink)
        page.evaluate("() => { dispatchEvent(new Event('beforeprint')); }")
        page.emulate_media(media="print")
        sheet = ".ls-print-zone svg"
        if page.locator(sheet).count():
            rows = painters.svg_rows(page.evaluate(painters.SVG_ROWS, sheet))
        else:
            rows = painters.svg_rows(page.evaluate(painters.SVG_ROWS, SVG))
        assert painters.rows_problems(rows, layouts[0], export=False) == []
