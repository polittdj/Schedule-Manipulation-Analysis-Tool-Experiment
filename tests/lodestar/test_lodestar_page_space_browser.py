"""LODESTAR's slide as Chromium PAINTS it, judged by the page-space oracle (ADR-0545).

The operator's fourth ask of 2026-11-30 — nothing flows off the page, nothing overlaps — is
proved for the LAYOUT by ``tests/reports/test_onepager_page_space.py``: the oracle's own boxes,
sized from the committed advance tables. This module proves it for the PAINTER: the studio is
loaded in a real browser, every ``<text>`` of the slide is measured where it was drawn (its
advance extent, its baseline, its size), and the oracle judges THOSE boxes.

* **Three pairs through the app**, uploaded the way a browser uploads them — the operator's own
  six-row template pair, a pair whose swimlane names run to 90 characters and to single
  40-character words, and a dense pair — on the Compare page, and each pair's current list on
  the Timeline. For each: the painted strings, baselines and sizes ARE the model's (what ties
  the oracle's painter constants to this DOM), the measured slide has no fault, and the red
  line is drawn exactly between the layout's ``today_gaps``.
* **The whole seeded population** (324 Timeline + 324 Compare slides) painted by the same
  script in the same page: no fault as measured — and NOT ONE text needed the painter's
  ``textLength`` squeeze. The squeeze is a backstop for a face the browser substitutes; a
  backstop that made a slide fit would be the layout failing where no one looks.
* **A tag reads in every view.** A DUPLICATE NAME tag (status ``ambiguous``) had no colour rule
  in the sheet: it was painted black on the dark views.

Every load-bearing check has a ``test_mutation_*`` twin that breaks the product the browser
runs (the served script or sheet rewritten in the server's asset table, in memory — never on
disk) and watches the SAME check go red BY NAME.

The only skip is the suite's own module gate (no Python ``playwright``: the non-browser test
matrix); CI's browser job installs it and fails on any skip.
"""

from __future__ import annotations

import datetime as dt
import json
import socketserver
import threading
from collections.abc import Iterator
from contextlib import contextmanager
from dataclasses import replace
from typing import Any

import pytest
from lodestar_probe import multipart, request

from reports import page_space_oracle as oracle
from reports import page_space_painters as painters
from reports import page_space_population as pop
from schedule_forensics.lodestar.server import LodestarServer, LodestarState
from schedule_forensics.reports.onepager import layout_json
from schedule_forensics.reports.onepager_compare import compare_layout_json
from web.browser_chrome import chrome_kwargs

VIEWS = ("dark", "bright", "contrast", "console")
#: The subjects, by their place in the seeded population — ``(Compare pair, Timeline list)``:
#: the product's own template pair, a long-swimlane-names pair, a dense pair, and a slide with
#: a label too long for any one line of its chart (the layout WRAPS it on rows of its own).
PAIRS = {"operator": (0, 0), "long-lanes": (2, 2), "dense": (5, 5), "wrapped": (51, 33)}
SVG = "#lsSlide svg"
#: Every face the slide sets, loaded BEFORE anything is measured (a face that arrives after the
#: paint is measured as its fallback).
_FACES = (
    "600 15px 'Space Grotesk'",
    "400 10px 'IBM Plex Sans'",
    "600 10px 'IBM Plex Sans'",
    "400 10px 'IBM Plex Mono'",
    "600 10px 'IBM Plex Mono'",
    "700 10px 'IBM Plex Mono'",
)
_LOAD_FACES = """(faces) => Promise.all(faces.map(f => document.fonts.load(f)))
  .then(() => document.fonts.ready)
  .then(() => faces.filter(f => !document.fonts.check(f)))"""
#: Paint a layout with the product's own painter into the studio's slide host, then wait for the
#: painter's own after-fonts fit.
_PAINT = """(L) => { LSSlide.paint(document.getElementById('lsSlide'), L);
  return document.fonts.ready.then(
    () => new Promise(r => requestAnimationFrame(() => r(true)))); }"""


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
def _served(
    browser: Any,
    today: dt.date,
    *,
    view: str = "bright",
    patch: dict[str, tuple[str, str]] | None = None,
) -> Iterator[tuple[LodestarServer, Any]]:
    """A fresh LODESTAR server (an empty session, its data date ``today``) and a page on it.
    ``patch`` rewrites a served asset IN MEMORY (``name -> (old, new)``) — a mutation of the
    product the browser runs, never of the file on disk."""
    srv = LodestarServer(0, LodestarState(), today)
    for name, (old, new) in (patch or {}).items():
        data, ct = srv.assets[name]
        assert old.encode() in data, f"the mutation's anchor moved in {name}: {old!r}"
        srv.assets[name] = (data.replace(old.encode(), new.encode()), ct)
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
    try:
        yield srv, page
        assert errors == [], errors
    finally:
        ctx.close()
        socketserver.BaseServer.shutdown(srv)
        srv.server_close()
        thread.join(timeout=10)


def _upload(srv: LodestarServer, path: str, name: str, rows: Any, **fields: str) -> None:
    body, ctype = multipart(fields, name, pop.workbook(rows))
    got = request(srv.server_port, "POST", path, body=body, headers=[("Content-Type", ctype)])
    assert got.status == 303, (path, name, got.status)


def _open(srv: LodestarServer, page: Any, case: pop.Case) -> dict[str, Any]:
    """Upload ``case`` the way a browser does, open its page, and return the layout the STUDIO
    holds — the server's, as the painter received it — with every face loaded."""
    if case.kind == "compare":
        _upload(srv, "/onepager-compare/upload", case.files[0], case.prior, slot="prior")
        _upload(srv, "/onepager-compare/upload", case.files[1], case.rows, slot="current")
        path = "/onepager-compare"
    else:
        _upload(srv, "/onepager/upload", case.files[0], case.rows)
        path = "/onepager"
    page.goto(f"http://127.0.0.1:{srv.server_port}{path}")
    page.wait_for_function("() => window.LSStudio && LSStudio.state().layout !== null")
    assert page.evaluate(_LOAD_FACES, list(_FACES)) == [], "a slide face did not load"
    page.evaluate("() => new Promise(r => requestAnimationFrame(() => r(true)))")
    return dict(page.evaluate("() => LSStudio.state().layout"))


def _case(kind: str, pair: str) -> pop.Case:
    if kind == "compare":
        return pop.compare_cases()[PAIRS[pair][0]]
    return pop.timeline_cases()[PAIRS[pair][1]]


def _expect(case: pop.Case, layout: dict[str, Any]) -> oracle.Expect:
    """What the case's own rows say must be on the slide, and the title LODESTAR asked for."""
    return replace(pop.expect(case, pop.session(case)), title=str(layout["title"]))


def _measure(page: Any, layout: dict[str, Any]) -> painters.Painted:
    texts = page.evaluate(painters.SVG_TEXTS, SVG)
    return painters.dom_scene(layout, texts, painters.LODESTAR_ROLES)


def _report(painted: painters.Painted, expect: oracle.Expect | None = None) -> list[str]:
    """Everything wrong with a painted slide, as sentences: strings that are not the model's,
    then every page-space fault of the measured boxes."""
    return [*painted.problems, *(str(f) for f in painters.judged(painted, expect))]


# ── three pairs through the app ───────────────────────────────────────────────────────────────


@pytest.mark.parametrize("pair", list(PAIRS))
@pytest.mark.parametrize("kind", ["compare", "timeline"])
def test_the_slide_as_painted_keeps_the_page(browser: Any, kind: str, pair: str) -> None:
    case = _case(kind, pair)
    with _served(browser, case.today) as (srv, page):
        layout = _open(srv, page, case)
        painted = _measure(page, layout)
        today = page.evaluate(painters.SVG_TODAY, f"{SVG} .lss-dd line")
    # the slide the test thinks it is looking at: every row of the list, drawn
    assert len(layout["items"]) >= len(case.rows) and not layout["left_off"], case.ident
    assert len(painted.placed) == len(oracle.text_boxes(layout)) >= 20
    # the painted strings, baselines and sizes ARE the model's ...
    assert painted.problems == []
    assert painters.unplaced(painted, layout) == []
    # ... the measured slide keeps the page ...
    assert _report(painted, _expect(case, layout)) == []
    # ... no text needed the backstop ...
    assert painted.squeezed == []
    # ... and the red line is drawn between the layout's gaps, at its own x
    assert layout["today_x"] is not None and layout["today_gaps"], case.ident
    assert painters.spans_problems([(a, b) for a, b, _x in today], layout) == []
    assert {round(x, 3) for _a, _b, x in today} == {round(layout["today_x"], 3)}


def test_the_three_pairs_are_what_their_names_say() -> None:
    """The proof's subjects, pinned: the operator's pair IS the product's template pair; the
    long-names pair carries the 90-character name and both 40-character words, set WHOLE in a
    widened column; the dense pair really is dense."""
    operator, long_lanes, dense, wrapped = (_case("compare", p) for p in PAIRS)
    assert "template" in operator.traits and len(operator.rows) == 6
    for case in (wrapped, _case("timeline", "wrapped")):
        lay, _ = pop.build(case)
        assert max(len(p.lines) for p in lay.items) == 2, case.ident
    lay, _ = pop.build(long_lanes)
    names = {ln.name for ln in lay.lanes}
    assert pop.LANE_90 in names and set(pop.WORD_40) <= names
    assert lay.lane_col_x1 > 108 and all(" ".join(ln.lines) == ln.name for ln in lay.lanes)
    assert max(len(ln.lines) for ln in lay.lanes) >= 3
    lay, _ = pop.build(dense)
    assert len(lay.items) >= 80 and lay.label_pt < 5 and len(lay.title_lines) == 2


# ── the whole population, painted ─────────────────────────────────────────────────────────────


def _population(kind: str) -> list[tuple[str, dict[str, Any], oracle.Expect]]:
    out = []
    cases = pop.compare_cases() if kind == "compare" else pop.timeline_cases()
    to_json = compare_layout_json if kind == "compare" else layout_json
    for case in cases:
        lay, expect = pop.build(case)
        # through JSON, as the page receives it (a tuple arrives as a list)
        out.append((case.ident, json.loads(json.dumps(to_json(lay))), expect))
    return out


def _paint_population(
    page: Any, slides: list[tuple[str, dict[str, Any], oracle.Expect]]
) -> tuple[list[str], list[str], int]:
    """Paint every slide with the product's painter and measure it: ``(faults, squeezes,
    texts measured)`` — each fault and each squeeze a sentence naming its slide."""
    faults: list[str] = []
    squeezed: list[str] = []
    texts = 0
    for ident, layout, expect in slides:
        page.evaluate(_PAINT, layout)
        painted = _measure(page, layout)
        texts += len(painted.placed)
        faults += [f"{ident}: {line}" for line in _report(painted, expect)]
        squeezed += [f"{ident}: {role}:{n} {text!r}" for role, n, text in painted.squeezed]
    return faults, squeezed, texts


@pytest.mark.parametrize("kind", ["timeline", "compare"])
def test_no_painted_slide_of_the_population_has_a_fault_or_needs_the_squeeze(
    browser: Any, kind: str
) -> None:
    slides = _population(kind)
    assert len(slides) == 324
    with _served(browser, dt.date(2026, 11, 30)) as (srv, page):
        _open(srv, page, _case("timeline", "operator"))  # the studio, its sheet and its faces
        faults, squeezed, texts = _paint_population(page, slides)
    assert texts > 20_000, texts  # a population that painted nothing proves nothing
    assert faults == [], f"{len(faults)} fault(s), e.g. {faults[:5]}"
    assert squeezed == [], f"{len(squeezed)} text(s) held only by the backstop: {squeezed[:5]}"


# ── mutation twins: the product broken in the served script, the same checks red by name ──────

_SLIDE_JS = "lodestar_slide.js"


def test_mutation_a_painter_that_ignores_the_labels_lines_is_named(browser: Any) -> None:
    """MUTATION: the painter draws ``label`` as ONE run whatever ``lines`` says — the wrapped
    label's first line is painted as the whole label and its second line never."""
    patch = {
        _SLIDE_JS: (
            "function ownRows(p) { return !!(p.lines && p.lines.length); }",
            "function ownRows(p) { return false; }",
        )
    }
    case = _case("timeline", "wrapped")
    with _served(browser, case.today, patch=patch) as (srv, page):
        layout = _open(srv, page, case)
        painted = _measure(page, layout)
    wrapped = next(p for p in layout["items"] if len(p["lines"]) == 2)
    assert any(
        f"painted {wrapped['label']!r}, the model has {wrapped['lines'][0]!r}" in line
        for line in painted.problems
    ), painted.problems
    # one text fewer on the slide: the model's second line is matched by the NEXT item's label
    # (or by nothing), and the count comes out one short
    assert any(
        f"the model has {wrapped['lines'][1]!r}" in line or "never painted" in line
        for line in painted.problems
        if repr(wrapped["lines"][1]) in line
    ), painted.problems
    assert sum("never painted" in line for line in painted.problems) == 1
    # ... and that one run is wider than the row the layout gave the label: the backstop —
    # which no slide needs while the painter draws the layout's lines — has to hold it
    assert [text for role, _n, text in painted.squeezed if role == "label"] == [wrapped["label"]]


def test_mutation_a_painter_that_ignores_the_labels_own_row_is_named(browser: Any) -> None:
    """MUTATION: the painter centres every label on its SHAPE's row whatever ``label_y`` says —
    the label the layout set under its shape is named by the baseline the model gives it."""
    patch = {
        _SLIDE_JS: (
            "function labelY(p) { return p.label_y === null || p.label_y === undefined ? p.y"
            " : p.label_y; }",
            "function labelY(p) { return p.y; }",
        )
    }
    case = _case("timeline", "long-lanes")
    with _served(browser, case.today, patch=patch) as (srv, page):
        layout = _open(srv, page, case)
        painted = _measure(page, layout)
    below = [p for p in layout["items"] if p["lines"]]
    assert len(below) == 1, "this case no longer carries exactly one label on rows of its own"
    moved = [line for line in painters.unplaced(painted, layout) if line.startswith("label:")]
    assert len(moved) == 1 and repr(below[0]["lines"][0][:40]) in moved[0], moved


def test_mutation_a_painter_that_draws_the_whole_red_line_is_named(browser: Any) -> None:
    """MUTATION: the data-date line is drawn through the layout's gaps, as it was."""
    patch = {
        _SLIDE_JS: (
            "L.today_label_x, L.today_label_anchor, L.today_gaps);",
            "L.today_label_x, L.today_label_anchor);",
        )
    }
    case = _case("compare", "operator")
    with _served(browser, case.today, patch=patch) as (srv, page):
        layout = _open(srv, page, case)
        today = page.evaluate(painters.SVG_TODAY, f"{SVG} .lss-dd line")
    problems = painters.spans_problems([(a, b) for a, b, _x in today], layout)
    assert problems == [
        f"1 piece(s) painted, the layout's gaps leave {len(layout['today_gaps']) + 1}"
    ]


def test_mutation_a_painter_that_sets_the_title_as_one_run_is_named(browser: Any) -> None:
    """MUTATION: the title painted as ONE run of the whole string, whatever ``title_lines``
    says — on the dense pair, whose two file names make a two-line title."""
    patch = {
        _SLIDE_JS: (
            'header(L.title_lines, L.title, L.title_pt || 15, L.title_y, "lss-title");',
            'header(null, L.title, L.title_pt || 15, L.title_y, "lss-title");',
        )
    }
    case = _case("compare", "dense")
    with _served(browser, case.today, patch=patch) as (srv, page):
        layout = _open(srv, page, case)
        painted = _measure(page, layout)
    assert len(layout["title_lines"]) == 2
    assert any("('title', 1)" in line and "never painted" in line for line in painted.problems)
    assert any("('title', 0)" in line and "painted" in line for line in painted.problems)


def test_mutation_a_wider_face_is_named_by_the_squeeze_count_and_held_by_the_backstop(
    browser: Any,
) -> None:
    """MUTATION: the swimlane names' face tracked 1.2 px wider per glyph in the served sheet. The
    SAME squeeze count names the lines the backstop now has to hold — and it does hold them:
    no line is painted outside its cell."""
    patch = {
        "lodestar_studio.css": (
            ".lss-lane-name{fill:var(--text-primary);font-family:var(--font-sans);font-weight:600}",
            ".lss-lane-name{fill:var(--text-primary);font-family:var(--font-sans);font-weight:600;"
            "letter-spacing:1.2px}",
        )
    }
    case = _case("compare", "long-lanes")
    with _served(browser, case.today, patch=patch) as (srv, page):
        layout = _open(srv, page, case)
        painted = _measure(page, layout)
    assert painted.squeezed and {role for role, _n, _t in painted.squeezed} == {"lane-name"}
    kinds = {f.kind for f in painters.judged(painted)}
    assert "lane_line_outside_gutter" not in kinds, kinds


def test_mutation_without_the_backstop_a_wider_face_leaves_the_name_column(browser: Any) -> None:
    """MUTATION: the same wider face AND the painter's fit removed — the measured judge names
    the swimlane lines that leave their cell."""
    patch = {
        "lodestar_studio.css": (
            ".lss-lane-name{fill:var(--text-primary);font-family:var(--font-sans);font-weight:600}",
            ".lss-lane-name{fill:var(--text-primary);font-family:var(--font-sans);font-weight:600;"
            "letter-spacing:1.2px}",
        ),
        _SLIDE_JS: (
            "function fitAll(fits) { fits.forEach(function (f) { squeeze(f[0], f[1], f[2]); }); }",
            "function fitAll(fits) { }",
        ),
    }
    case = _case("compare", "long-lanes")
    with _served(browser, case.today, patch=patch) as (srv, page):
        layout = _open(srv, page, case)
        painted = _measure(page, layout)
    assert painted.squeezed == []
    assert "lane_line_outside_gutter" in {f.kind for f in painters.judged(painted)}


# ── a tag reads in every view ─────────────────────────────────────────────────────────────────

#: A pair with a name that repeats in one swimlane and NO Unique IDs (the id cells are blank):
#: the comparison cannot tell which is which, so the copies are tagged DUPLICATE NAME (status
#: ``ambiguous``).
_DUP_PRIOR = (
    ("", "Flight", "Review", dt.date(2027, 3, 1), dt.date(2027, 3, 1), ""),
    ("", "Flight", "Review", dt.date(2027, 6, 1), dt.date(2027, 6, 1), ""),
    ("", "Flight", "Launch", dt.date(2027, 9, 1), dt.date(2027, 9, 1), ""),
)
_DUP_CURRENT = (
    ("", "Flight", "Review", dt.date(2027, 3, 9), dt.date(2027, 3, 9), ""),
    ("", "Flight", "Review", dt.date(2027, 6, 20), dt.date(2027, 6, 20), ""),
    ("", "Flight", "Launch", dt.date(2027, 9, 1), dt.date(2027, 9, 1), ""),
)
_TAG_INK = """() => {
  const probe = document.createElementNS('http://www.w3.org/2000/svg', 'text');
  probe.setAttribute('fill', 'var(--status-warn)');
  const svg = document.querySelector('#lsSlide svg'); svg.appendChild(probe);
  const warn = getComputedStyle(probe).fill; probe.remove();
  return [...svg.querySelectorAll('text.lss-badge')].map(t => ({
    text: t.textContent, fill: getComputedStyle(t).fill, warn: warn,
    ground: getComputedStyle(t.previousSibling).fill}));
}"""


def _duplicate_tags(browser: Any, view: str, patch: dict[str, tuple[str, str]] | None) -> Any:
    case = pop.Case("dup", "compare", (), dt.date(2027, 5, 1), ("p.xlsx", "c.xlsx"), _DUP_CURRENT)
    case = replace(case, prior=_DUP_PRIOR)
    with _served(browser, case.today, view=view, patch=patch) as (srv, page):
        layout = _open(srv, page, case)
        assert {p["status"] for p in layout["items"]} >= {"ambiguous"}
        return page.evaluate(_TAG_INK)


@pytest.mark.parametrize("view", VIEWS)
def test_a_duplicate_name_tag_is_set_in_the_warning_ink_in_every_view(
    browser: Any, view: str
) -> None:
    tags = [t for t in _duplicate_tags(browser, view, None) if t["text"] == "DUPLICATE NAME"]
    assert len(tags) >= 2
    for t in tags:
        assert t["fill"] == t["warn"] == t["ground"], t


def test_mutation_a_sheet_without_the_ambiguous_rule_paints_the_tag_black(browser: Any) -> None:
    """MUTATION: the sheet as it was — no rule for ``is-st-ambiguous`` — and the same read
    finds the tag in the SVG default, black."""
    patch = {
        "lodestar_studio.css": (
            ".is-st-start-moved,.is-st-duplicate-name,.is-st-ambiguous{",
            ".is-st-start-moved,.is-st-duplicate-name{",
        )
    }
    tags = [t for t in _duplicate_tags(browser, "dark", patch) if t["text"] == "DUPLICATE NAME"]
    assert tags and all(t["fill"] == "rgb(0, 0, 0)" != t["warn"] for t in tags), tags
