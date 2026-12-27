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
* **The switch is the whole slide** (flag G20, LODESTAR 2.4): a slide laid out with the dates in
  its labels (``DATE_RUNS = False``) is painted as main painted it, colour included — no item
  group carries ``--bar-ink`` and every text inside a bar keeps 2.2's ``--accent-contrast`` in
  each view and in print; with the switch on, each takes its hue's ``--lane-N-contrast`` (G19).

Every load-bearing check has a ``test_mutation_*`` twin that breaks the product the browser
runs (the served script or sheet rewritten in the server's asset table, in memory — never on
disk) and watches the SAME check go red BY NAME.

* **ADR-0545's three named twins, as painted** (the surface stage, 2026-11-30): the LAYOUT put
  back the way LODESTAR 2.1 had it, in memory, and the slide Chromium then paints judged by the
  very checks above — the two-line swimlane cap restored (the cut names are on the slide, by
  name), a label left clipped beside its shape instead of given rows of its own (held only by
  the backstop; off the slide and over a swimlane's name without it), and the variance run
  restored after labels the layout reserved no room for (the squeeze count names exactly the
  moved rows; without the backstop the runs lie on their neighbours).

The only skip is the suite's own module gate (no Python ``playwright``: the non-browser test
matrix); CI's browser job installs it and fails on any skip.
"""

from __future__ import annotations

import datetime as dt
import json
import socketserver
import threading
from collections import Counter
from collections.abc import Iterator
from contextlib import contextmanager
from dataclasses import replace
from typing import Any

import pytest
from lodestar_probe import multipart, request

from reports import deck_oracle
from reports import deck_population as dp
from reports import page_space_oracle as oracle
from reports import page_space_painters as painters
from reports import page_space_population as pop
from schedule_forensics.lodestar.server import LodestarServer, LodestarState
from schedule_forensics.reports import onepager as op
from schedule_forensics.reports import onepager_compare as oc
from schedule_forensics.reports.onepager import layout_json
from schedule_forensics.reports.onepager_compare import compare_layout_json
from schedule_forensics.web import onepager as page_timeline
from schedule_forensics.web import onepager_compare as page_compare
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


def _studio_pages(page: Any, layout: dict[str, Any]) -> list[dict[str, Any]]:
    """Every page the studio holds (LODESTAR 2.5, stage Pb): a deck's ``pages`` — taken by the
    page's one ``/api/state`` call after its boot — else the one slide."""
    page.wait_for_function(
        "() => { const S = LSStudio.state(); return !!S.pages || (S.continued || []).length < 2; }"
    )
    return list(page.evaluate("() => LSStudio.state().pages") or [layout])


def _page_expects(case: pop.Case, pages: list[dict[str, Any]], state: dict[str, Any]) -> list[Any]:
    """Each page's own Expect, as the deck oracle builds it (d.1: a continued swimlane as the page
    names it, only the rows drawn on that page) — a deck's; a single slide keeps ``_expect``."""
    if len(pages) == 1:
        return [_expect(case, pages[0])]
    dc = dp.DeckCase(case.ident, case.kind, "population", case=case)
    st = dp.session(dc)
    expect = dp.deck_expect(dc, st, dp.old_layout(dc))
    d = deck_oracle._Deck(
        {
            "pages": pages,
            "size": [0.0, 0.0],
            "continued": state["continued"],
            "more": state["more"],
        },
        expect,
    )
    return [
        replace(deck_oracle._page_expect(d, k), title=str(lay["title"]))
        for k, lay in enumerate(pages)
    ]


@pytest.mark.parametrize("pair", list(PAIRS))
@pytest.mark.parametrize("kind", ["compare", "timeline"])
def test_the_slide_as_painted_keeps_the_page(browser: Any, kind: str, pair: str) -> None:
    """Re-pinned by stage Pb (G4, LEAD-RULINGS-A178 R-34) for the DENSE pair, which no longer fits
    one slide: "nothing is left off for space (ruling 23)" — EVERY page of the deck is painted
    through the studio's pager and judged against its own ``pages[k]``, and the union of the
    pages' items is the case's rows, each once. A pair that fits one slide is judged as before."""
    case = _case(kind, pair)
    seen = []
    with _served(browser, case.today) as (srv, page):
        layout = _open(srv, page, case)
        pages = _studio_pages(page, layout)
        state = dict(page.evaluate("() => LSStudio.state()"))
        for k, lay in enumerate(pages):
            if k:
                page.click("#lsPageNext")
                page.wait_for_function(
                    "(t) => document.getElementById('lsPageOf').textContent === t",
                    arg=f"Slide {k + 1} of {len(pages)}",
                )
                page.evaluate("() => new Promise(r => requestAnimationFrame(() => r(true)))")
            seen.append(
                (lay, _measure(page, lay), page.evaluate(painters.SVG_TODAY, f"{SVG} .lss-dd line"))
            )
    assert layout == pages[0], case.ident
    # the slides the test thinks it is looking at: every row of the list, drawn ONCE over them
    drawn = Counter(p["name"] for lay in pages for p in lay["items"] if p["kind"] == "item")
    assert drawn == Counter(name for _lane, name in _expect(case, layout).items), case.ident
    assert not any(lay["left_off"] for lay in pages), case.ident
    for lay, painted, today in seen:
        expect = _page_expects(case, pages, state)[pages.index(lay)]
        assert len(painted.placed) == len(oracle.text_boxes(lay)) >= 20
        # the painted strings, baselines and sizes ARE the model's ...
        assert painted.problems == []
        assert painters.unplaced(painted, lay) == []
        # ... the measured slide keeps the page ...
        assert _report(painted, expect) == []
        # ... no text needed the backstop ...
        assert painted.squeezed == []
        # ... and the red line is drawn between the layout's gaps, at its own x
        assert lay["today_x"] is not None and lay["today_gaps"], case.ident
        assert painters.spans_problems([(a, b) for a, b, _x in today], lay) == []
        assert {round(x, 3) for _a, _b, x in today} == {round(lay["today_x"], 3)}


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


# ── the schedule population (LODESTAR 2.5, D2b's cases), painted ──────────────────────────────

#: D2b's schedule slides (``page_space_population.schedule_cases``): the finished part at two data
#: dates, at the floor, on and past a window's first day, cut at both edges, relocated, the extra
#: fields, the Compare shading, the driving-slack runs and their key, the committed SSI pair.
SCHEDULES = [c.ident for c in pop.schedule_cases()]

#: Per item group, in the layout's order: how many finished-part spans and done marks it paints,
#: and the bar's fill, then each span's — the ``fill`` it names and the colour the page resolves it
#: to. (lead note: the bar's joined with LODESTAR 2.10; the span's no longer names a swimlane.)
_DONE_PARTS = r"""() => [...document.querySelectorAll('#lsSlide svg g.lss-item')].map(g =>
  [g.querySelectorAll('.lss-done-span').length, g.querySelectorAll('.lss-done-mark').length,
   [...g.querySelectorAll('.lss-shape')].map(r =>
     [r.getAttribute('fill'), getComputedStyle(r).fill])])"""

#: A token's colour as the page resolves it: a probe rect painted in ``var(...)`` in the slide.
_TOKEN = r"""(v) => { const svg = document.querySelector('#lsSlide svg');
  const r = document.createElementNS('http://www.w3.org/2000/svg', 'rect');
  r.setAttribute('fill', v); svg.appendChild(r); const c = getComputedStyle(r).fill; r.remove();
  return c; }"""

#: A bar of a swimlane of colour ``c`` is ``--lane-{c % 10 + 1}`` — its COLOUR, never its place
#: on the slide (F-2; D2p-v2-r1's surviving mutant R2 took the place). LODESTAR 2.8 (item 11) made
#: it the exporters' own LANE_PALETTE index. WAS (to 2.7): ``--viz-_PAL[c % 6]`` with
#: ``_PAL = (3, 1, 2, 5, 4, 6)``, and this comment called that six-hue order "the exporters'
#: LANE_PALETTE's" — wrong: only colour 0 was of the same family as the export's.
_LANES = 10


def _fills(layout: dict[str, Any], p: dict[str, Any]) -> list[str]:
    """The ``fill`` a shaded item's bar and its span must name: its swimlane COLOUR's hue, then the
    one finished colour of every swimlane (lead note: WAS the span alone, in that hue's ``-done``
    tone; LODESTAR 2.10, R-A196-1)."""
    return [f"var(--lane-{layout['lanes'][p['lane']]['color'] % _LANES + 1})", "var(--done-part)"]


def _place_is_not_colour(layout: dict[str, Any], p: dict[str, Any]) -> bool:
    """A shaded bar whose swimlane's PLACE on the slide and COLOUR name different hues — the
    items that tell a span toned by its swimlane's colour from one toned by its place. (Lead note:
    ten hues, WAS six, since 2.8; and a split bar's shading counts, since 2.9.)"""
    shaded = p.get("progress_x") is not None or bool(p.get("shaded"))
    return shaded and p["lane"] % 10 != layout["lanes"][p["lane"]]["color"] % 10


def _schedule_slide(ident: str) -> tuple[dict[str, Any], oracle.Expect]:
    case = next(c for c in pop.schedule_cases() if c.ident == ident)
    lay, expect = pop.build_schedule(case)
    to_json = compare_layout_json if case.kind == "compare" else layout_json
    return json.loads(json.dumps(to_json(lay))), expect


@pytest.fixture(scope="module")
def schedule_page(browser: Any) -> Iterator[Any]:
    """ONE studio (its sheet and its faces loaded) every schedule slide is painted into."""
    with _served(browser, dt.date(2026, 3, 10)) as (srv, page):
        _open(srv, page, _case("timeline", "operator"))
        yield page


@pytest.mark.parametrize("ident", SCHEDULES)
def test_every_schedule_case_as_painted_keeps_the_page(schedule_page: Any, ident: str) -> None:
    """LODESTAR 2.5 as painted: each schedule slide's strings, baselines and sizes are the
    model's — a Compare row's driving-slack run inside its label's own ``<text>``, its key's "DS"
    legend furniture — the measured slide has no fault and needs no squeeze, and each item paints
    exactly the finished-part spans and done marks the oracle's scene gives it, each shaded bar in
    its swimlane COLOUR's hue (named and resolved), never its swimlane's place's, and its span in
    the one finished colour."""
    layout, expect = _schedule_slide(ident)
    schedule_page.evaluate(_PAINT, layout)
    painted = _measure(schedule_page, layout)
    assert painted.problems == []
    assert painters.unplaced(painted, layout) == []
    assert _report(painted, expect) == []
    assert painted.squeezed == []
    glyphs = Counter(
        (g.owner, g.kind) for g in oracle.scene(layout).glyphs if g.kind in oracle.DONE_KINDS
    )
    want = [
        [glyphs[(f"item:{i}", "done-span")], glyphs[(f"item:{i}", "done-mark")]]
        for i in range(len(layout["items"]))
    ]
    # lead note: the split bars of these two slides were expected unshaded until the page drew them
    # (LODESTAR 2.9, builder 3b). Each shows one finished piece here; a bar with several has ONE
    # span too, clipped to all of them (``test_lodestar_splits_browser.py`` reads its bands)
    split = [i for i, p in enumerate(layout["items"]) if p.get("pieces") is not None]
    assert bool(split) == (ident in ("t3-ssi-timeline-window", "c3-ssi-compare-window"))
    assert all(want[i][0] == len(layout["items"][i]["shaded"]) <= 1 for i in split)
    got = schedule_page.evaluate(_DONE_PARTS)
    assert [[spans, marks] for spans, marks, _tones in got] == want
    toned = []
    for i, (p, (spans, _marks, fills)) in enumerate(zip(layout["items"], got, strict=True)):
        if spans:
            want_fills = _fills(layout, p)
            assert len(fills) == 2, (i, fills)
            toned += [
                f"item {i} {p['name']!r} (place {p['lane']}, colour "
                f"{layout['lanes'][p['lane']]['color']}): {named!r} = {ink}, want {token!r} "
                f"= {schedule_page.evaluate(_TOKEN, token)}"
                for (named, ink), token in zip(fills, want_fills, strict=True)
                if named != token or ink != schedule_page.evaluate(_TOKEN, token)
            ]
    assert toned == []


def test_the_schedule_population_paints_spans_marks_and_runs() -> None:
    """The cases the painted proof stands on carry what it is about: finished parts, done marks
    and driving-slack runs — counted from the layouts (a population that shades nothing proves
    nothing about shading) — and shaded bars whose swimlane's place and colour name different hues
    (without them the tone check cannot tell colour from place: D2p-v2-r1's mutant R2). Counted at
    52435142 + D2p: the two SSI window slides, 39 swimlanes each, items 23 (place 22, colour 2:
    hue _PAL[2] = 2, not _PAL[22 % 6 = 4] = 4) and 26 (place 25, colour 5: hue _PAL[5] = 6, not
    _PAL[25 % 6 = 1] = 1) — 4 in all.

    MOVED BY NAME at C''s carry-in (lead ruling R-129; R-95 item 3): items 23 and 26 are Unique IDs
    3849 and 3858, and C' draws both WITHOUT shading (their recorded work stops before the drawn
    done point — S0's oracle table), so the real population now holds NO shaded bar whose place and
    colour differ: ``apart`` was ``>= 4`` and is pinned ``== 0``, so a change that shades them again
    is seen here. Mutant R2 (the tone taken from the lane's place) stays killed by the synthetic
    ``test_lodestar_progress_browser.py::test_a_shaded_bar_takes_its_swimlanes_colour_never_its_...``
    (measured red on R2 by the carry-in reviewer, 2 failed)."""
    spans = marks = runs = apart = 0
    for ident in SCHEDULES:
        layout, _expect = _schedule_slide(ident)
        shaded = [p for p in layout["items"] if p.get("progress_x") is not None or p.get("shaded")]
        spans += len(shaded)
        marks += sum(
            p.get("mark") is not None if p["progress_x"] is None else p["progress_x"] < p["x1"]
            for p in shaded
        )
        runs += sum(bool(p.get("slack")) for p in layout["items"])
        apart += sum(_place_is_not_colour(layout, p) for p in shaded)
    counts = (spans, marks, runs, apart)
    assert len(SCHEDULES) >= 28 and spans >= 20 and marks >= 10 and runs >= 10, counts
    # was: assert apart >= 4, counts  (3849 / 3858 shaded before C'). Still 0 with both shaded again
    # (LODESTAR 2.9): since 2.8 the page has ten hues, and their places 22 and 25 name colours 2
    # and 5, which are theirs
    assert apart == 0, counts


def test_mutation_a_painter_that_drops_the_slack_run_is_named(browser: Any) -> None:
    """MUTATION: the painter as it was before LODESTAR 2.5 drew a Compare row's label — without
    its driving-slack run. Every row the layout gave a run is named by the strings check: painted
    as its bare line where the model has the line and the run."""
    patch = {
        _SLIDE_JS: (
            'if (p.slack && j === lines.length - 1) t.appendChild(el("tspan", '
            '{ class: "lss-slack" }, " " + p.slack));',
            "",
        )
    }
    layout, _expect = _schedule_slide("c2-change")
    with _served(browser, dt.date(2026, 3, 10), patch=patch) as (srv, page):
        _open(srv, page, _case("timeline", "operator"))
        page.evaluate(_PAINT, layout)
        painted = _measure(page, layout)
    rows = [p for p in layout["items"] if p["slack"]]
    assert len(rows) == 4
    for p in rows:
        line = p["lines"][-1] if p["lines"] else p["label"]
        said = f"painted {line!r}, the model has {line + ' ' + p['slack']!r}"
        assert any(said in x for x in painted.problems), (said, painted.problems)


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
    the label the layout set under its shape is named by the baseline the model gives it.

    WITNESS MOVED BY NAME (LODESTAR 2.4, dates at the bar, 2026-12-02): the long-lanes Timeline
    list set exactly one label on rows of its own while a bar's label carried its two dates; its
    names now fit beside their bars and it sets none. ``timeline-111`` sets exactly one (the same
    slide the rows-of-its-own measurement below stands on)."""
    patch = {
        _SLIDE_JS: (
            "function labelY(p) { return p.label_y === null || p.label_y === undefined ? p.y"
            " : p.label_y; }",
            "function labelY(p) { return p.y; }",
        )
    }
    case = pop.timeline_cases()[111]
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


def test_mutation_a_painter_that_centres_the_year_label_in_its_band_is_named(browser: Any) -> None:
    """MUTATION: the year label painted in the middle of its band whatever the layout says
    (``years[].label_x``), as it was — on a pair of the population whose data date stands
    4.5 pt from the middle of 2026: the layout moved that label aside and no longer breaks the
    line there, so the label is painted under the marker's triangle. (Review of 2026-12-01,
    V2's F3.)"""
    patch = {
        _SLIDE_JS: (
            "if (b.label_x !== null && b.label_x !== undefined) svg.appendChild("
            'el("text", { x: b.label_x, y: L.year_y0 + 8.5,',
            'if (b.x1 - b.x0 > 18) svg.appendChild(el("text", { x: (b.x0 + b.x1) / 2, '
            "y: L.year_y0 + 8.5,",
        )
    }
    case = pop.compare_cases()[20]
    with _served(browser, case.today) as (srv, page):
        layout = _open(srv, page, case)
        assert _report(_measure(page, layout)) == []
    moved = [b for b in layout["years"] if b["label_x"] != (b["x0"] + b["x1"]) / 2]
    assert [b["label"] for b in moved] == ["2026"]
    with _served(browser, case.today, patch=patch) as (srv, page):
        layout = _open(srv, page, case)
        found = _kinds(_measure(page, layout))
    # under the triangle AND under the line (no gap is declared where the label should not be)
    assert sorted(found) == ["marker_on_text", "today_line_on_text"]
    assert all(
        len(hits) == 1 and "year:" in hits[0] and "'2026'" in hits[0] for hits in found.values()
    )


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


# ── ADR-0545's three named twins: the 2.1 LAYOUT put back in memory, the slide as painted ─────

#: The painter's backstop removed from the served script (the squeeze that holds a text to the
#: cell the layout gave it) — what shows where a text WOULD have gone.
_NO_BACKSTOP = {
    _SLIDE_JS: (
        "function fitAll(fits) { fits.forEach(function (f) { squeeze(f[0], f[1], f[2]); }); }",
        "function fitAll(fits) { }",
    )
}


def _laid_out(case: pop.Case) -> tuple[dict[str, Any], oracle.Expect]:
    """``case`` through the real intake and the page's own layout call — laid out NOW, so a
    layout rule patched in memory is the rule used — as the JSON the painter receives, and what
    the case's own rows say must be on the slide."""
    st = pop.session(case)
    if case.kind == "compare":
        lay: Any = page_compare.onepager_compare_layout(st, case.today)
        blob = compare_layout_json(lay)
    else:
        lay = page_timeline.onepager_layout(st, case.today)
        blob = layout_json(lay)
    return json.loads(json.dumps(blob)), pop.expect(case, st)


def _paint_one(page: Any, layout: dict[str, Any]) -> painters.Painted:
    page.evaluate(_PAINT, layout)
    return _measure(page, layout)


def _kinds(painted: painters.Painted, expect: oracle.Expect | None = None) -> dict[str, list[str]]:
    out: dict[str, list[str]] = {}
    for f in painters.judged(painted, expect):
        out.setdefault(f.kind, []).append(str(f))
    return out


def test_the_painted_population_holds_the_slides_the_operator_asked_about() -> None:
    """The sample the painted proof stands on, counted from the cases themselves (not from their
    labels alone): far more than forty slides, among them the operator's own six-row pair, long
    swimlane names, dense lists, many swimlanes, renames and swimlane moves by Unique ID, and
    prior lists in another row order."""
    timeline, compare = pop.timeline_cases(), pop.compare_cases()
    assert len(_population("timeline")) == len(timeline) == 324
    assert len(_population("compare")) == len(compare) == 324
    for cases in (timeline, compare):
        traits = [set(c.traits) for c in cases]
        for trait, least in (
            ("template", 18),
            ("long-lanes", 80),
            ("dense", 36),
            ("many-lanes", 36),
        ):
            assert sum(trait in t for t in traits) >= least, trait
    # the operator's pair IS the product's template and example pair, row for row
    operator = compare[0]
    assert "template" in operator.traits and len(operator.rows) == len(operator.prior) == 6
    # long swimlane names: the 90-character name and both 40-character words really are set
    names = {row[1] for c in timeline for row in c.rows}
    assert pop.LANE_90 in names and set(pop.WORD_40) <= names
    assert max(len(n) for n in names) >= 90
    # dense, and many swimlanes: measured on the laid-out slides, not read off a label
    dense = [len(pop.build(c)[0].items) for c in compare if "dense" in c.traits]
    lanes = [len(pop.build(c)[0].lanes) for c in compare if "many-lanes" in c.traits]
    assert min(dense) >= 40 and max(dense) >= 100, (min(dense), max(dense))
    assert min(lanes) >= 12 and max(lanes) >= 30, (min(lanes), max(lanes))
    # renames and swimlane moves: slides whose rows carry what the task WAS called / where it sat
    renamed = moved = reordered = 0
    for case in compare:
        lay, _expect = pop.build(case)
        renamed += any(p.prior_name for p in lay.items)
        moved += any(p.prior_lane for p in lay.items)
        ids = [r[0] for r in case.rows if r[0]]
        was = [r[0] for r in case.prior if r[0] in set(ids)]
        reordered += was != [i for i in ids if i in set(was)]
    assert renamed >= 100 and moved >= 60 and reordered >= 100, (renamed, moved, reordered)


def test_mutation_the_two_line_cap_restored_paints_cut_swimlane_names_by_name(
    browser: Any, monkeypatch: pytest.MonkeyPatch
) -> None:
    """MUTATION: LODESTAR 2.1's rule — a swimlane name takes two lines at most, the second cut
    with an ellipsis — put back in the layout. The slide Chromium paints carries the cut names,
    and the measured judge names them: the operator's first ask, as a failing measurement."""
    real = op.name_lines

    def capped(name: str, pt: float, gutter: float, *, break_words: bool) -> list[str] | None:
        lines = real(name, pt, gutter, break_words=break_words)
        if lines is None or len(lines) <= 2:
            return lines
        return [lines[0], lines[1][: max(1, len(lines[1]) - 1)] + "\u2026"]

    cut = "() => [...document.querySelectorAll('#lsSlide svg text.lss-lane-name')]" + (
        ".map(t => t.textContent).filter(t => t.endsWith('\u2026'))"
    )
    # MOVED BY NAME (LODESTAR 2.4, dates at the bar, 2026-12-02): the Compare slide's swimlane
    # names are set at 6.5 pt where 2.2 set them at 6.57 (the rows the dates moved), so the cap
    # cuts the 90-character name's second line shorter there; the Timeline's cut is unchanged.
    # Lead note: both cut elsewhere since LODESTAR 2.9 ("Flight Software Verificatio" and "Flight
    # Softwar" before): the rows moved, and the names' size with them
    tail = {
        "timeline": "Software Verification an\u2026",
        "compare": "Flight Software Verificatio\u2026",
    }
    for kind in ("timeline", "compare"):
        case = _case(kind, "long-lanes")
        with _served(browser, case.today) as (srv, page):
            _open(srv, page, _case("timeline", "operator"))  # the studio, its sheet, its faces
            layout, expect = _laid_out(case)
            whole = _paint_one(page, layout)
            assert _kinds(whole, expect) == {} and page.evaluate(cut) == []
            with monkeypatch.context() as patched:
                patched.setattr(op, "name_lines", capped)
                layout, expect = _laid_out(case)
            painted = _paint_one(page, layout)
            on_slide = page.evaluate(cut)
        found = _kinds(painted, expect)
        assert set(found) == {"lane_name_cut", "ellipsis"}, found
        assert len(found["lane_name_cut"]) == len(on_slide) == 3, (found, on_slide)
        # by name: the 90-character name, whose tail the cut took
        assert any("Cruise Stage 2" in f and tail[kind] in f for f in found["lane_name_cut"])
        assert tail[kind] in on_slide
        assert painted.problems == []  # the painter drew exactly what the (broken) layout said


def test_mutation_a_label_left_clipped_beside_its_shape_is_named(
    browser: Any, monkeypatch: pytest.MonkeyPatch
) -> None:
    """MUTATION: the layout's last resort taken away — a label that fits neither side of its
    shape nor inside it is end-anchored left of the shape whatever room there is, as LODESTAR
    2.1 did (it then clipped it). As painted: on Compare the label's cell itself is off the
    slide and over a swimlane's name (compare-004; lead note: compare-051 until LODESTAR 2.9, whose
    label now lies on a tag and another label); on the Timeline the backstop is all that holds it
    (the
    squeeze count names the label) and, without the backstop, it lies on the swimlane's name."""
    real = op.place_label

    def clipped(label: str, left: float, right: float, *args: Any, **kw: Any) -> op.LabelSpot:
        spot = real(label, left, right, *args, **kw)
        if spot.below is None:
            return spot
        return op.LabelSpot(
            "end", left - 3, left - 3 - spot.width, right, False, None, 0.0, spot.width
        )

    def mutant(case: pop.Case) -> tuple[dict[str, Any], oracle.Expect, list[str]]:
        layout, expect = _laid_out(case)
        own_rows = [p["label"] for p in layout["items"] if p["lines"]]
        assert own_rows, f"{case.ident} no longer has a label on rows of its own"
        with monkeypatch.context() as patched:
            patched.setattr(op, "place_label", clipped)
            patched.setattr(oc, "place_label", clipped)
            layout, expect = _laid_out(case)
        assert not any(p["lines"] for p in layout["items"])
        return layout, expect, own_rows

    compare, timeline = pop.compare_cases()[4], _case("timeline", "wrapped")
    with _served(browser, compare.today) as (srv, page):
        _open(srv, page, _case("timeline", "operator"))
        layout, expect, own_rows = mutant(compare)
        painted = _paint_one(page, layout)
        found = _kinds(painted, expect)
        assert {"off_slide", "text_on_text"} <= set(found), found
        assert all(any(label[:40] in f for label in own_rows) for f in found["off_slide"])
        assert any("lane-name" in f for f in found["text_on_text"]), found["text_on_text"]
        layout, expect, own_rows = mutant(timeline)
        held = _paint_one(page, layout)
        # the backstop holds it — and is the ONLY thing that does: no slide may need it
        assert [text for role, _n, text in held.squeezed if role == "label"] == own_rows
    with _served(browser, timeline.today, patch=_NO_BACKSTOP) as (srv, page):
        _open(srv, page, _case("timeline", "operator"))
        layout, expect, own_rows = mutant(timeline)
        loose = _paint_one(page, layout)
        found = _kinds(loose, expect)
    assert loose.squeezed == [] and set(found) == {"text_on_text"}, found
    assert all("lane-name" in f and own_rows[0][:40] in f for f in found["text_on_text"]), found


def _with_variance_runs(layout: dict[str, Any]) -> list[str]:
    """Put LODESTAR 2.1's variance run back on every compared row whose finish moved — AFTER
    the layout was made, so no room is reserved for it (what "restored" means: the run is not
    in the layout any more). Returns the labels of the rows that got one."""
    got = []
    for p in layout["items"]:
        days = p.get("finish_delta_days")
        if p.get("status") in ("slipped", "pulled in") and days:
            p["delta"] = ("+" if days > 0 else "\u2212") + f"{abs(days)} cal d"
            got.append(p["label"])
    return got


def test_mutation_the_variance_run_restored_overflows_its_row_and_is_named(browser: Any) -> None:
    """MUTATION: the red ``+N cal d`` run back after the labels of the moved rows. The layout
    reserves no room for it (ADR-0545 moved the variance to the CHANGE SUMMARY), so on the
    operator's own pair every such label is held only by the backstop — the squeeze count names
    exactly the three moved rows — and on the dense pair, without the backstop, the runs lie on
    the next shapes, on the summary column and across the data-date line.

    MOVED BY NAME (LODESTAR 2.4, dates at the bar, 2026-12-02): a moved BAR's label is its name
    alone now, its two dates runs of their own ("Uncrewed Lander Campaign", "MET Testing" where
    2.2 pinned "... (4/20/27 to 6/20/27)" and "... (12/1/26 to 4/30/27)", en dashes; the
    milestone keeps its date); and on the dense pair the one run that lands on something lands
    on the NEXT item's start date — a date run, so the oracle names it ``date_run_on_text``
    (the set below gains that one class)."""
    operator, dense = _case("compare", "operator"), _case("compare", "dense")
    runs = (
        "() => [...document.querySelectorAll('#lsSlide svg tspan.lss-delta')]"
        ".map(t => t.textContent)"
    )
    with _served(browser, operator.today) as (srv, page):
        _open(srv, page, _case("timeline", "operator"))
        layout, expect = _laid_out(operator)
        clean = _paint_one(page, layout)
        assert clean.squeezed == [] and _kinds(clean, expect) == {} and page.evaluate(runs) == []
        moved = _with_variance_runs(layout)
        painted = _paint_one(page, layout)
        assert page.evaluate(runs) == [" +26 cal d", " \u221225 cal d", " +30 cal d"]
    assert moved == ["Boots 1 (6/27/27)", "Uncrewed Lander Campaign", "MET Testing"]
    assert [(role, text) for role, _n, text in painted.squeezed] == [
        ("label", "Boots 1 (6/27/27) +26 cal d"),
        ("label", "Uncrewed Lander Campaign \u221225 cal d"),
        ("label", "MET Testing +30 cal d"),
    ]
    with _served(browser, dense.today, patch=_NO_BACKSTOP) as (srv, page):
        _open(srv, page, _case("timeline", "operator"))
        layout, expect = _laid_out(dense)
        assert _kinds(_paint_one(page, layout), expect) == {}  # no backstop is needed as laid out
        moved = _with_variance_runs(layout)
        loose = _paint_one(page, layout)
        found = _kinds(loose, expect)
    assert len(moved) >= 20 and loose.squeezed == []
    assert found and set(found) <= {
        "label_on_glyph",
        "text_on_text",
        "today_line_on_label",
        "off_slide",
        "date_run_on_text",
        # lead note (LODESTAR 2.9): the runs also bring a label nearer another item's ghost
        "label_not_by_own_shape",
    }
    # every fault names a label that was given a run — the overflow is the run's
    named = [f for faults in found.values() for f in faults]
    assert all(any(label[:40] in f for label in moved) for f in named), named


# ── a label on rows of its own, measured where it is painted (ADR-0545) ───────────────────────


#: A roomy slide of each kind with a ONE-line label on rows of its own under a BAR.
#: WITNESSES MOVED BY NAME (LODESTAR 2.4, dates at the bar, 2026-12-02): they were the template
#: pair (compare 0, "Uncrewed Lander Campaign (4/20/27 to 6/20/27)", rows 67 pt apart) and a
#: Timeline list of eight (31, rows 57 pt apart); with the dates at the bar each name fits
#: beside its bar and neither slide sets such a label. The Timeline's is now ``timeline-111``
#: (rows 67.08 pt apart — the ONLY slide of the 324 that sets one); no Compare slide of the
#: population does, so the Compare witness is the template pair with ONE name lengthened by
#: three words (:data:`_UNDER_NAME`): it then fits nowhere beside its bar and takes rows of its
#: own, its first letter under the bar's left end (names of 35 to 60 characters all do).
#:
#: LEAD NOTE (LODESTAR 2.9): one task per row sets both slides' rows 50 pt apart, too near for the
#: mutation below to be told by 35 pt of empty slide. Both pages take the hand-made list of
#: ``page_space_population.under_case`` now (rows 57.5 pt apart, one such label under
#: its bar), on Compare as the prior and the current list alike.


def _air_as_painted(page: Any, layout: dict[str, Any]) -> float:
    """The empty slide between the bar's foot and the ink box of the label painted on rows of
    its own under it — the bar's box and the line's baseline MEASURED in the page."""
    (p,) = (q for q in layout["items"] if q["lines"] and not q["milestone"])
    assert len(p["lines"]) == 1 and layout["row_h"] > 55 and layout["label_pt"] == 14
    got = page.evaluate(painters.SVG_UNDER, [SVG, p["lines"][0], ".lss-glyph"])
    assert got is not None, "the item's bar or its label is not in the slide"
    half = layout["bar_h"] / 2
    assert got["shape"][1] == pytest.approx(p["y"] - half, abs=0.01)  # this item's own bar
    assert got["shape"][3] == pytest.approx(p["y"] + half, abs=0.01)
    assert got["shape"][0] - 0.01 <= got["x"] < got["shape"][2], "the line starts under the bar"
    return painters.air_under(got)


@pytest.mark.parametrize("kind", ["compare", "timeline"])
def test_a_label_on_rows_of_its_own_is_painted_just_under_its_shape(
    browser: Any, kind: str
) -> None:
    """The lead's finding of 2026-12-01, as LODESTAR paints it (the painter was not changed: it
    reads ``label_y``): the label's ink box begins 5.94 pt under its bar's foot — the 3-pt gap
    and the halo of a 14-pt label — on slides whose rows are 57.5 pt apart (the witness: see
    ``pop.under_case``)."""
    case = pop.under_case(kind)
    with _served(browser, case.today) as (srv, page):
        layout = _open(srv, page, case)
        air = _air_as_painted(page, layout)
    assert air == pytest.approx(3.0 + 0.21 * 14.0, abs=0.05)


@pytest.mark.parametrize("kind", ["compare", "timeline"])
def test_mutation_a_label_left_a_row_pitch_under_is_named_as_painted(
    browser: Any, monkeypatch: pytest.MonkeyPatch, kind: str
) -> None:
    """MUTATION: the layout as it was — the label one row PITCH under its shape, in memory (the
    server lays the slide out in this process). The same measurement finds most of a row of
    empty slide, and the oracle names the painted label."""
    monkeypatch.setattr(op, "label_drop", lambda row_h, _ink, _pt: row_h)
    monkeypatch.setattr(oc, "label_drop", lambda row_h, _ink, _pt: row_h)
    case = pop.under_case(kind)
    with _served(browser, case.today) as (srv, page):
        layout = _open(srv, page, case)
        air = _air_as_painted(page, layout)
        found = _kinds(_measure(page, layout))
    assert air == pytest.approx(layout["row_h"] - layout["bar_h"] / 2 - 0.45 * 14.0, abs=0.05)
    assert air > 35 and list(found) == ["label_far_under_shape"], found
    (named,) = found["label_far_under_shape"]
    assert f"begins {air:.1f} pt under the ink of its shape's row" in named


# ── the switch is the whole slide: inside-bar inks with it off and on (flags G19, G20) ─────────

#: Every item group's style and every text inside a bar, as computed: its ink, 2.2's ink there
#: (the view's ``--accent-contrast``) and the ink its hue's token gives (``--lane-N-contrast``,
#: the hue read off its bar's ``var(--lane-N)`` fill; ``--viz-N`` until LODESTAR 2.8, item 11) —
#: the tokens resolved by probes painted in them.
_INSIDE_INKS = r"""() => {
  const svg = document.querySelector('#lsSlide svg');
  const ink = v => { const r = document.createElementNS('http://www.w3.org/2000/svg', 'rect');
    r.setAttribute('fill', v); svg.appendChild(r); const c = getComputedStyle(r).fill; r.remove();
    return c; };
  const main = ink('var(--accent-contrast)');
  return {
    styled: [...svg.querySelectorAll('g.lss-item')].filter(g => g.hasAttribute('style'))
      .map(g => g.getAttribute('style')),
    inside: [...svg.querySelectorAll('text.is-in')].map(t => {
      const bar = t.parentNode.querySelector('rect.lss-glyph');
      const hue = /--lane-(\d+)\)/.exec(bar ? bar.getAttribute('fill') || '' : '');
      return {text: t.textContent, ink: getComputedStyle(t).fill, main: main,
              token: hue ? ink('var(--lane-' + hue[1] + '-contrast)') : null};
    }),
  };
}"""


def _ink_switch_problems(found: dict[str, Any], switched_on: bool, where: str) -> list[str]:
    """What a painted slide's inside texts show against the switch its layout was laid out
    under: OFF — no item group styled, every inside text in 2.2's ink; ON — every inside text in
    its hue's contrast token."""
    if switched_on:
        return [
            f"{where}: {t['text']!r} inside its bar in {t['ink']}, its token {t['token']}"
            for t in found["inside"]
            if t["token"] is None or t["ink"] != t["token"]
        ]
    out = [f"{where}: a group carries {s!r}" for s in found["styled"]]
    out += [
        f"{where}: {t['text']!r} inside its bar in {t['ink']}, main's ink {t['main']}"
        for t in found["inside"]
        if t["ink"] != t["main"]
    ]
    return out


def _inside_inks(
    browser: Any,
    monkeypatch: pytest.MonkeyPatch,
    view: str,
    switched_on: bool,
    patch: dict[str, tuple[str, str]] | None = None,
) -> dict[str, dict[str, Any]]:
    """The Compare long-swimlane pair (names inside bars either way) laid out under the switch
    and painted by the studio in ``view`` — on screen and, in Bright, under print media too."""
    monkeypatch.setattr(op, "DATE_RUNS", switched_on)
    case = _case("compare", "long-lanes")
    out = {}
    with _served(browser, case.today, view=view, patch=patch) as (srv, page):
        layout = _open(srv, page, case)
        assert layout["date_runs"] is switched_on
        out[view] = page.evaluate(_INSIDE_INKS)
        if view == "bright":
            page.emulate_media(media="print")
            out["print"] = page.evaluate(_INSIDE_INKS)
    return out


@pytest.mark.parametrize("switched_on", [False, True], ids=["switch-off", "switch-on"])
@pytest.mark.parametrize("view", VIEWS)
def test_a_text_inside_a_bar_follows_the_switch_its_slide_was_laid_out_under(
    browser: Any, monkeypatch: pytest.MonkeyPatch, view: str, switched_on: bool
) -> None:
    """G20 with G19, in each view (and print): switched OFF, the slide is main's — no item group
    carries ``--bar-ink`` and every text inside a bar keeps 2.2's ``--accent-contrast`` (in
    Bright and print that is WHITE, where G19 sets black); switched ON, every text inside a bar
    is in its hue's ``--lane-N-contrast``. (The whole-slide proof against the pristine checkout —
    every element's attributes and computed styles, 48 slides, eight views and print — is in the
    build's notes.)"""
    found = _inside_inks(browser, monkeypatch, view, switched_on)
    for where, got in found.items():
        assert len(got["inside"]) >= 2, f"{where}: the pair sets texts inside bars"
        assert _ink_switch_problems(got, switched_on, where) == []
    if switched_on and view == "bright":  # G19 moves Bright's inside ink: white -> black
        # MOVED BY NAME (LODESTAR 2.8, item 11 — the page paints the exporters' ten colours):
        # WAS ``== {"rgb(0, 0, 0)"}`` (black on all six --viz hues). On the ten --lane hues G19
        # gives black on Orange, Gold and Teal (lanes 2, 5, 6) and white on the rest (the token
        # table, test_lodestar_lane_tokens.py) — the pair's slide has bars of both kinds
        assert {t["ink"] for t in found["bright"]["inside"]} == {
            "rgb(0, 0, 0)",
            "rgb(255, 255, 255)",
        }
        assert {t["main"] for t in found["bright"]["inside"]} == {"rgb(255, 255, 255)"}


@pytest.mark.parametrize("view", ["bright", "dark"])
def test_mutation_a_painter_that_sets_the_bar_ink_whatever_the_switch_is_named(
    browser: Any, monkeypatch: pytest.MonkeyPatch, view: str
) -> None:
    """MUTATION: the painter as it was before G20 — ``--bar-ink`` on every item group, the
    layout's ``date_runs`` unread (the served script rewritten in memory). With the switch off
    the same check names every group's style in each view and the names inside bars set in a
    G19 ink that is not main's (since LODESTAR 2.8, in the dark views too: the white of the darker
    lane hues; in Bright and print the black of the lighter ones)."""
    patch = {
        _SLIDE_JS: (
            'style: L.date_runs ? "--bar-ink:" + laneInk(L, p.lane) : null',
            'style: "--bar-ink:" + laneInk(L, p.lane)',
        )
    }
    found = _inside_inks(browser, monkeypatch, view, False, patch)
    for where, got in found.items():
        problems = _ink_switch_problems(got, False, where)
        assert any(
            p.startswith(f"{where}: a group carries '--bar-ink:var(--lane-") for p in problems
        )
        recoloured = [p for p in problems if "inside its bar in" in p]
        # MOVED BY NAME (LODESTAR 2.8, item 11): WAS ``is (where in ("bright", "print"))`` — the
        # six --viz hues took the dark views' own dark ink; the ten --lane hues take WHITE on the
        # darker ones in the dark views too (G19), so the mutant recolours there as well
        assert recoloured, (where, recoloured)
