"""POLARIS²'s two One-Pager pages as Chromium PAINTS them, judged by the page-space oracle
(ADR-0545, ADR-0612).

The painter is Marco's (``static/lodestar_slide.js``): that no slide of the whole population has a
fault or needs the painter's squeeze, and what a broken painter or a broken layout looks like, is
held for both programs by ``tests/lodestar/test_lodestar_page_space_browser.py``. This module holds
what only POLARIS²'s page can show:

* **Four subjects through the app**, loaded with the page's own file inputs, on BOTH pages: the
  operator's six-row template pair, a pair whose swimlane names run to 90 characters and to single
  40-character words, a dense pair, and a slide with a label the layout had to wrap. For each, on
  EVERY slide of its deck: the painted strings are the model's, in the studio's own faces, the
  measured slide has no fault, no text needed the ``textLength`` backstop, and the data-date marker
  is drawn between the layout's ``today_gaps``, with its caption and its hover text.
* **The lines between the swimlanes**, in each view, where the exports draw them.

:func:`_page_expects` and :func:`_union` (what each page of a deck owes its list) are the deck
render's too. The only skip is the suite's own module gate (no Python ``playwright``).
"""

from __future__ import annotations

import sys
from collections import Counter
from collections.abc import Iterator
from dataclasses import replace
from itertools import pairwise
from pathlib import Path
from typing import Any

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lodestar"))
import test_lodestar_lane_grounds_browser as lg
import test_lodestar_page_space_browser as lps

from reports import deck_oracle, deck_population
from reports import page_space_oracle as oracle
from reports import page_space_painters as painters
from reports import page_space_population as pop
from schedule_forensics.lodestar.server import LodestarState
from schedule_forensics.reports import onepager as op
from web import test_onepager_deck_browser as pj
from web.browser_chrome import chrome_kwargs
from web.marco_kit import marco_of

#: The subjects, by their place in the seeded population — ``(Compare pair, Timeline list)``.
SUBJECTS = {"operator": (0, 0), "long-lanes": (2, 2), "dense": (5, 5), "wrapped": (51, 33)}
VIEWS = ("dark", "bright", "contrast", "console")


@pytest.fixture(scope="module")
def browser() -> Iterator[Any]:
    pytest.importorskip("playwright", reason="playwright not installed (runtime stays stdlib-only)")
    from playwright.sync_api import sync_playwright

    pw = sync_playwright().start()
    b = pw.chromium.launch(**chrome_kwargs())
    yield b
    b.close()
    pw.stop()


def _case(kind: str, subject: str) -> pop.Case:
    if kind == "compare":
        return pop.compare_cases()[SUBJECTS[subject][0]]
    return pop.timeline_cases()[SUBJECTS[subject][1]]


def _union(pages: dict[str, Any]) -> Counter[tuple[str, str]]:
    """Every drawn row of every page as ``(swimlane identity, name)``, a continued part's lane
    read bare by the deck's own ``continued`` positions (a risk is not a row)."""
    got: Counter[tuple[str, str]] = Counter()
    for k, one in enumerate(pages["pages"]):
        for item in one["items"]:
            if item.get("kind") == "risk":
                continue
            name = one["lanes"][item["lane"]]["name"]
            if item["lane"] in pages["continued"][k] and name.endswith(op.CONTINUED):
                name = name[: -len(op.CONTINUED)]
            got[(oracle._fold(name), item["name"])] += 1
    return got


def _page_expects(case: pop.Case, pages: dict[str, Any], title: str) -> list[oracle.Expect]:
    """Each page's Expect as the deck oracle builds it (``deck_oracle._page_expect`` — a continued
    swimlane's name as the page PAINTS it, one ``(swimlane, name)`` per row the page draws), from
    the case's own rows. ``title``: the title the session asks for. The OLD seam's fields of the
    deck expectation are not read by that rule and are left empty."""
    dc = deck_population.DeckCase(case.ident, case.kind, "population", case=case)
    items = deck_population._items(dc)
    asked = deck_oracle.DeckExpect(
        items=items,
        lanes=tuple(dict.fromkeys(lane for lane, *_rest in items)),
        title=title,
        extras=deck_population._extras(dc),
        unselected=(),
        links=(),
        old_left_off=(),
        old_layout_json=None,
        old_label_pt=0.0,
        at_the_floor=False,
    )
    deck = deck_oracle._Deck(pages, asked)
    return [deck_oracle._page_expect(deck, k) for k in range(deck.k)]


# ── four subjects through the app, on both pages ──────────────────────────────────────────────


def _put_in(page: Any, case: pop.Case, tmp: Path) -> None:
    """``case``'s workbook(s) through the page's own file input(s)."""
    files = [("#lsFile", case.files[0], case.rows)]
    if case.kind == "compare":
        files = [
            ("#lsFilePrior", case.files[0], case.prior),
            ("#lsFileCurrent", case.files[1], case.rows),
        ]
    for slot, (selector, name, rows) in zip(("prior", "current"), files, strict=False):
        path = tmp / name
        path.write_bytes(pop.workbook(rows))
        page.set_input_files(selector, str(path))
        which = slot if case.kind == "compare" else "timeline"
        page.wait_for_function("(w) => LSStudio.state().loaded[w] === true", arg=which)
    page.wait_for_selector("#lsSlide svg")
    pj.settled(page)


_MARKER = """() => { const g = document.querySelector('#lsSlide .lss-dd');
  return {title: g.querySelector('title').textContent,
          caption: g.querySelector('text').textContent}; }"""


@pytest.mark.parametrize("subject", list(SUBJECTS))
@pytest.mark.parametrize("kind", ["compare", "timeline"])
def test_the_page_as_painted_keeps_the_slide(
    browser: Any, tmp_path: Path, kind: str, subject: str
) -> None:
    """Nothing is left off for space and no label is set under 5.0 pt: a list that needs more is
    drawn on more slides, and EVERY slide, reached through the pager, is measured as painted and
    judged against ITS page (its Expect the deck oracle's: a continued swimlane as painted). The
    dense pair is the one of two slides."""
    case = _case(kind, subject)
    st = pj.session()
    marco_of(st).onepager_today = case.today
    with pj.studio(browser, st, pj._where(kind)) as page:
        _put_in(page, case, tmp_path)
        assert page.evaluate(lps._LOAD_FACES, list(lps._FACES)) == [], "a face did not load"
        state = dict(page.evaluate("() => LSStudio.state()"))
        pages = pj.deck(page)
        seen = []
        for k, layout in enumerate(pages):
            if k:
                page.click("#lsPageNext")
                pj.settled(page)
            texts = page.evaluate(painters.SVG_TEXTS, lps.SVG)
            painted = painters.dom_scene(layout, texts, painters.LODESTAR_ROLES)
            lines = page.evaluate(painters.SVG_TODAY, f"{lps.SVG} .lss-dd line")
            seen.append((layout, painted, lines, page.evaluate(_MARKER)))
    assert len(pages) == (2 if subject == "dense" else 1), case.ident
    asked = LodestarState()
    pj.load(asked, case)
    whole = replace(pop.expect(case, asked), title=str(pages[0]["title"]))
    want = Counter((oracle._fold(lane), name) for lane, name in whole.items)
    if len(pages) == 1:
        expects, blob = [whole], {"pages": pages, "continued": [[]]}
    else:
        blob = {"pages": pages, "continued": state["continued"], "more": state["more"]}
        expects = _page_expects(case, {**blob, "size": [0.0, 0.0]}, whole.title)
    assert _union(blob) == want and max(want.values()) == 1, case.ident
    for k, (layout, painted, lines, marker) in enumerate(seen):
        assert layout["label_pt"] >= 5.0 and not layout["left_off"], (case.ident, k)
        assert len(painted.placed) == len(oracle.text_boxes(layout)) >= 20, (case.ident, k)
        assert painters.unplaced(painted, layout) == [], (case.ident, k)
        assert lps._report(painted, expects[k]) == [] and painted.squeezed == [], (case.ident, k)
        # the marker: drawn between the layout's gaps, at its x, its hover text and its caption
        assert layout["today_x"] is not None and layout["today_gaps"], (case.ident, k)
        assert painters.spans_problems([(a, b) for a, b, _x in lines], layout) == []
        assert {round(x, 3) for _a, _b, x in lines} == {round(layout["today_x"], 3)}
        assert marker["title"] == f"DATA DATE {layout['today_iso']}"
        assert marker["caption"] == layout["today_label"] and "DATA DATE" in marker["caption"]


# ── the lines between the swimlanes (LODESTAR 2.9) ─────────────────────────────────────────────

_LINES = """() => [...document.querySelectorAll('#lsSlide .lss-lane-divider')].map(e => [
  +e.getAttribute('y1'), +e.getAttribute('y2'), +e.getAttribute('x1'), +e.getAttribute('x2'),
  getComputedStyle(e).stroke, getComputedStyle(e).strokeWidth])"""


def _line_problems(found: list[list[Any]], layout: dict[str, Any], view: str) -> list[str]:
    """What is wrong with the lines painted, judged from the swimlanes' own edges: one in the middle
    of every gap (no swimlane is White here, so none under the last), from the name column to the
    slide's right edge — on Compare the CHANGE SUMMARY's — in the view's typed grey, 0.6 pt."""
    want = [(a["y1"] + b["y0"]) / 2 for a, b in pairwise(layout["lanes"])]
    out = []
    if [y for y, *_r in found] != pytest.approx(want, abs=1e-6):
        out.append(f"heights {[y for y, *_r in found]}, want {want}")
    right = layout.get("summary_x1", layout["x1"])
    for y, y2, x1, x2, ink, wide in found:
        if (y2, x1, x2) != (y, layout["lane_col_x0"], right):
            out.append(f"runs {(y2, x1, x2)}")
        if (ink, wide) != (lg.RULE[view], "0.6px"):
            out.append(f"colour {ink} {wide}")
    return out


@pytest.mark.parametrize("view", VIEWS)
@pytest.mark.parametrize("kind", ["compare", "timeline"])
def test_a_line_stands_between_every_two_swimlanes_as_in_the_exports(
    browser: Any, kind: str, view: str
) -> None:
    """These pages show the slide their PowerPoint and PDF carry, so they draw its lines too."""
    st = pj.session(_case(kind, "long-lanes"))
    with pj.studio(browser, st, pj._where(kind), view=view) as page:
        (layout,) = pj.deck(page)
        found = page.evaluate(_LINES)
    assert len(layout["lanes"]) >= 3 and _line_problems(found, layout, view) == []


_SLIDE_JS = "lodestar_slide.js"


@pytest.mark.parametrize(
    ("kind", "old", "new", "named"),
    [
        # 2.8.1's page: no line at all
        ("timeline", "(L.dividers || [])", "[]", "heights"),
        ("compare", "(L.dividers || [])", "[]", "heights"),
        # Compare's line stopped at the chart, short of the CHANGE SUMMARY
        ("compare", "laneLine(g, L, right, i)", "laneLine(g, L, L.x1, i)", "runs"),
        # the header rule's grey
        (
            "timeline",
            'class: "lss-lane-divider"',
            'class: "lss-lane-divider", style: "stroke:var(--axis-line)"',
            "colour",
        ),
    ],
)
def test_mutation_a_page_without_the_swimlane_lines_is_named(
    browser: Any, kind: str, old: str, new: str, named: str
) -> None:
    """RED first: the script POLARIS² serves with one thing wrong."""
    st = pj.session(_case(kind, "long-lanes"))
    patch = ((_SLIDE_JS, old, new),)
    with pj.studio(browser, st, pj._where(kind), view="bright", patch=patch) as page:
        (layout,) = pj.deck(page)
        problems = _line_problems(page.evaluate(_LINES), layout, "bright")
    assert problems and all(p.startswith(named) for p in problems), problems
