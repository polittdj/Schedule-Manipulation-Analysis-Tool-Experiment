"""Both Polaris² One-Pager pages as Chromium PAINTS them, judged by the page-space oracle.

ADR-0545.

The two page scripts (``onepager.js``, ``onepager_compare.js``) are the same slide's other
browser painters: they share the layout with LODESTAR and set it in the page's own face
(Calibri, or the machine's Arial where it has none). This module measures what they draw — every
``<text>`` of the slide's SVG: its advance extent, its baseline, its size — and has the oracle
judge those boxes, the page's own furniture (its axis captions) included.

* **Four subjects through the app**, uploaded with the page's own file inputs, on BOTH pages:
  the operator's six-row template pair, a pair whose swimlane names run to 90 characters and to
  single 40-character words, a dense pair, and a slide with a label the layout had to wrap. For
  each: the painted strings are the model's, the measured slide has no fault, no text needed
  the painter's ``textLength`` backstop, and the tool-wide data-date marker is drawn between the
  layout's ``today_gaps`` — with no "DD" label left in the header zone, where the layout now
  fits a wrapped title and subtitle.
* **The seeded population**, painted by the same scripts in the same pages — in the face the
  page ships (here: whatever the machine gives Calibri) AND in Arial, the widest face the layout
  sizes for (Helvetica's widths: where a machine has no Calibri, the page's own stack falls to
  it): no fault as measured, and not one text held by the backstop.

Each load-bearing check has a ``test_mutation_*`` twin that breaks the served script in the
page (a route that rewrites the response — never the file on disk) and watches the same check
go red BY NAME.

The only skip is the suite's own module gate (no Python ``playwright``: the non-browser test
matrix); CI's browser job installs it and fails on any skip.
"""

from __future__ import annotations

import json
import socket
import threading
import time
from collections.abc import Iterator
from dataclasses import replace
from pathlib import Path
from typing import Any

import pytest
from fastapi.testclient import TestClient

from reports import page_space_oracle as oracle
from reports import page_space_painters as painters
from reports import page_space_population as pop
from schedule_forensics.reports.onepager import layout_json
from schedule_forensics.reports.onepager_compare import compare_layout_json
from schedule_forensics.reports.pdf import text_width as helvetica_width
from schedule_forensics.web.app import SessionState, create_app
from web.browser_chrome import chrome_kwargs

#: The subjects, by their place in the seeded population — ``(Compare pair, Timeline list)``.
SUBJECTS = {"operator": (0, 0), "long-lanes": (2, 2), "dense": (5, 5), "wrapped": (51, 33)}
SVG = "svg.op-svg"
#: The page's face as shipped, and Arial — the widest face the layout sizes a cell for.
FACES = {"shipped": "", "arial": ".op-svg{font-family:Arial,sans-serif !important}"}
#: Letters, digits and a label's own punctuation. NOT the middle dot: Arial's is 0.055 em wider
#: than Helvetica's (measured — the one glyph of this set where the twins differ); the subtitle
#: and the summary lines carry it, and the population below holds in Arial all the same.
_PROBE = "Hamburgefonstiv 0123456789 WMmw (\u2013) /"
#: The width the slide's face gives a probe string at 100 px, regular and bold.
_FACE_WIDTH = """(text) => {
  const svg = document.querySelector('svg.op-svg');
  const out = [];
  for (const weight of ['400', '700']) {
    const t = document.createElementNS('http://www.w3.org/2000/svg', 'text');
    t.setAttribute('style', 'font-size:100px;font-weight:' + weight);
    t.textContent = text; svg.appendChild(t);
    out.push(t.getComputedTextLength()); t.remove();
  }
  return out;
}"""
#: Paint a layout with the page's own painter (and the links painter, as ``boot`` does).
_PAINT = """([L, compare]) => {
  const host = document.getElementById(compare ? 'opcHost' : 'opHost');
  const svg = (compare ? SFOnePagerCompare : SFOnePager).paint(host, L);
  if (window.SFOnePagerLinks) SFOnePagerLinks.paint(svg, L);
  return document.fonts.ready.then(() => new Promise(r => requestAnimationFrame(() => r(true))));
}"""


def _free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return int(s.getsockname()[1])


@pytest.fixture(scope="module")
def served() -> Iterator[tuple[str, SessionState]]:
    pytest.importorskip("playwright", reason="playwright not installed (runtime stays stdlib-only)")
    import uvicorn

    st = SessionState()
    app = create_app(st)
    with TestClient(app):
        pass
    port = _free_port()
    server = uvicorn.Server(uvicorn.Config(app, host="127.0.0.1", port=port, log_level="error"))
    threading.Thread(target=server.run, daemon=True).start()
    for _ in range(150):
        if server.started:
            break
        time.sleep(0.1)
    yield f"http://127.0.0.1:{port}", st
    server.should_exit = True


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


def _open(
    browser: Any,
    served: tuple[str, SessionState],
    case: pop.Case,
    tmp: Path,
    *,
    script: tuple[str, str, str] | None = None,
) -> tuple[Any, dict[str, Any], list[str]]:
    """Upload ``case`` through the page's own file input(s) and return the page, the layout it
    was served (its JSON block) and the page's errors. ``script`` — ``(file, old, new)`` —
    serves that static script with one line rewritten: a mutation of what the browser runs."""
    base, st = served
    st.onepager_today = case.today
    page = browser.new_page(viewport={"width": 1500, "height": 950})
    errors: list[str] = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    if script is not None:
        name, old, new = script

        def rewrite(route: Any) -> None:
            body = route.fetch().text()
            assert old in body, f"the mutation's anchor moved in {name}: {old!r}"
            route.fulfill(body=body.replace(old, new), content_type="application/javascript")

        page.route(f"**/static/{name}*", rewrite)
    if case.kind == "compare":
        page.goto(base + "/onepager-compare")
        for slot, rows, name in (
            ("Prior", case.prior, case.files[0]),
            ("Current", case.rows, case.files[1]),
        ):
            path = tmp / f"{slot}-{name}"
            path.write_bytes(pop.workbook(rows))
            with page.expect_navigation():
                page.set_input_files(f"#opcFile{slot}", str(path))
        data = "opcData"
    else:
        page.goto(base + "/onepager")
        path = tmp / case.files[0]
        path.write_bytes(pop.workbook(case.rows))
        with page.expect_navigation():
            page.set_input_files("#opFile", str(path))
        data = "opData"
    page.wait_for_selector(SVG)
    page.evaluate("() => document.fonts.ready")
    layout = page.evaluate(f"() => JSON.parse(document.getElementById('{data}').textContent)")
    return page, dict(layout), errors


def _measure(page: Any, layout: dict[str, Any]) -> painters.Painted:
    texts = page.evaluate(painters.SVG_TEXTS, SVG)
    return painters.dom_scene(layout, texts, painters.POLARIS_ROLES)


def _report(painted: painters.Painted, expect: oracle.Expect | None = None) -> list[str]:
    return [*painted.problems, *(str(f) for f in painters.judged(painted, expect))]


# ── four subjects through the app, on both pages ──────────────────────────────────────────────


@pytest.mark.parametrize("subject", list(SUBJECTS))
@pytest.mark.parametrize("kind", ["compare", "timeline"])
def test_the_page_as_painted_keeps_the_slide(
    browser: Any, served: tuple[str, SessionState], tmp_path: Path, kind: str, subject: str
) -> None:
    case = _case(kind, subject)
    page, layout, errors = _open(browser, served, case, tmp_path)
    painted = _measure(page, layout)
    marker = page.evaluate(
        "() => ({lines: [...document.querySelectorAll('svg.op-svg .ch-dd line')].map(l =>"
        " [Number(l.getAttribute('y1')), Number(l.getAttribute('y2')),"
        " Number(l.getAttribute('x1'))]),"
        " labels: document.querySelectorAll('svg.op-svg .ch-dd text').length,"
        " title: (document.querySelector('svg.op-svg .ch-dd title') || {}).textContent || '',"
        " caption: (document.querySelector('svg.op-svg .op-today') || {}).textContent || ''})"
    )
    page.close()
    assert errors == []
    expect = replace(pop.expect(case, pop.session(case)), title=str(layout["title"]))
    assert len(layout["items"]) >= len(case.rows) and not layout["left_off"], case.ident
    assert len(painted.placed) == len(oracle.text_boxes(layout)) >= 20
    assert painted.problems == []
    assert _report(painted, expect) == []
    assert painted.squeezed == []
    # the page's own furniture was measured too: its two axis captions, and nothing else
    assert sorted(b.text for b in painted.furniture) == sorted(
        ["Swimlane", next(b.text for b in painted.furniture if b.text.startswith("Timeline"))]
    )
    # the tool-wide marker, fitted to the slide: drawn between the layout's gaps, at its x,
    # hover title kept, the "DD" label gone (the slide's dated caption labels the line)
    assert layout["today_x"] is not None and layout["today_gaps"], case.ident
    assert painters.spans_problems([(a, b) for a, b, _x in marker["lines"]], layout) == []
    assert {round(x, 3) for _a, _b, x in marker["lines"]} == {round(layout["today_x"], 3)}
    assert marker["labels"] == 0 and marker["title"] == f"DATA DATE {layout['today_iso']}"
    assert marker["caption"] == layout["today_label"] and "DATA DATE" in marker["caption"]


# ── the seeded population, in the page's face and in the widest face the layout sizes for ─────


def _population(kind: str) -> list[tuple[str, dict[str, Any], oracle.Expect]]:
    """Every case of the population as the page receives it (through JSON) — less the cases
    that carry a risk register: Polaris² has no register (its pages never draw a risk), so a
    layout with risk rows is not a slide these two scripts are ever handed."""
    out = []
    cases = pop.compare_cases() if kind == "compare" else pop.timeline_cases()
    to_json = compare_layout_json if kind == "compare" else layout_json
    for case in cases:
        if case.risks:
            continue
        lay, expect = pop.build(case)
        out.append((case.ident, json.loads(json.dumps(to_json(lay))), expect))
    return out


@pytest.mark.parametrize("face", list(FACES))
@pytest.mark.parametrize("kind", ["timeline", "compare"])
def test_no_painted_slide_of_the_population_has_a_fault_or_needs_the_squeeze(
    browser: Any, served: tuple[str, SessionState], tmp_path: Path, kind: str, face: str
) -> None:
    slides = _population(kind)
    assert len(slides) >= 290, len(slides)
    page, _layout, errors = _open(browser, served, _case(kind, "operator"), tmp_path)
    if FACES[face]:
        page.add_style_tag(content=FACES[face])
    regular, bold = (w / 100.0 for w in page.evaluate(_FACE_WIDTH, _PROBE))
    faults: list[str] = []
    squeezed: list[str] = []
    texts = 0
    for ident, layout, expect in slides:
        page.evaluate(_PAINT, [layout, kind == "compare"])
        painted = _measure(page, layout)
        texts += len(painted.placed)
        faults += [f"{ident}: {line}" for line in _report(painted, expect)]
        squeezed += [f"{ident}: {role}:{n} {text!r}" for role, n, text in painted.squeezed]
    page.close()
    assert errors == []
    assert texts > 20_000, texts  # a population that painted nothing proves nothing
    # the face this run measured is one the layout sizes for: no wider than Helvetica (the
    # exporters' face, Arial's twin) — a WIDER face is what the backstop exists for, and on a
    # machine that has one THIS sentence is what fails, naming the face's width
    widest = (helvetica_width(_PROBE, 1.0), helvetica_width(_PROBE, 1.0, True))
    assert regular <= widest[0] + 0.01 and bold <= widest[1] + 0.01, (face, regular, bold, widest)
    if face == "arial":  # ... and Arial IS that widest face, to a hundredth of an em
        assert abs(regular - widest[0]) < 0.01 and abs(bold - widest[1]) < 0.01, (regular, bold)
    assert faults == [], f"{len(faults)} fault(s), e.g. {faults[:5]}"
    assert squeezed == [], f"{len(squeezed)} text(s) held only by the backstop: {squeezed[:5]}"


# ── mutation twins: the served script broken, the same checks red by name ─────────────────────


def test_mutation_a_page_that_ignores_the_labels_lines_is_named(
    browser: Any, served: tuple[str, SessionState], tmp_path: Path
) -> None:
    """MUTATION: ``onepager.js`` draws ``label`` as ONE run whatever ``lines`` says."""
    case = _case("timeline", "wrapped")
    script = (
        "onepager.js",
        "var own = !!(p.lines && p.lines.length), lines",
        "var own = false, lines",
    )
    page, layout, _errors = _open(browser, served, case, tmp_path, script=script)
    painted = _measure(page, layout)
    page.close()
    wrapped = next(p for p in layout["items"] if len(p["lines"]) == 2)
    assert any(
        f"painted {wrapped['label']!r}, the model has {wrapped['lines'][0]!r}" in line
        for line in painted.problems
    ), painted.problems
    assert sum("never painted" in line for line in painted.problems) == 1


def test_mutation_a_page_that_draws_the_whole_red_line_is_named(
    browser: Any, served: tuple[str, SessionState], tmp_path: Path
) -> None:
    """MUTATION: ``onepager_compare.js`` leaves the tool-wide marker as the helper drew it —
    one line through the labels, its "DD" label in the header zone (on the dense pair, whose
    subtitle runs under it)."""
    case = _case("compare", "dense")
    script = (
        "onepager_compare.js",
        "slideMarker(SFGantt.dataDateLine(",
        "(function () {})(SFGantt.dataDateLine(",
    )
    page, layout, _errors = _open(browser, served, case, tmp_path, script=script)
    lines = page.evaluate(painters.SVG_TODAY, "svg.op-svg .ch-dd line")
    painted = _measure(page, layout)
    page.close()
    assert painters.spans_problems([(a, b) for a, b, _x in lines], layout) == [
        f"1 piece(s) painted, the layout's gaps leave {len(layout['today_gaps']) + 1}"
    ]
    # ... and the "DD" label is measured as furniture, on the subtitle it was drawn over
    assert "DD" in {b.text for b in painted.furniture}
    hits = [f for f in painters.judged(painted) if f.kind == "text_on_text" and "'DD'" in f.detail]
    assert hits, [str(f) for f in painters.judged(painted)]


def test_mutation_a_page_that_sets_the_title_as_one_run_is_named(
    browser: Any, served: tuple[str, SessionState], tmp_path: Path
) -> None:
    """MUTATION: the title as ONE run of the whole string at 16 px, as it was — on the dense
    pair, whose two file names make a two-line title: its second line is never painted, and
    the one run is wider than the slide's header — held only by the backstop."""
    case = _case("compare", "dense")
    script = (
        "onepager_compare.js",
        "header(svg, L, fits, L.title_lines, L.title, (L.title_pt || 15) * TITLE_F,",
        "header(svg, L, fits, null, L.title, 16,",
    )
    page, layout, _errors = _open(browser, served, case, tmp_path, script=script)
    painted = _measure(page, layout)
    page.close()
    assert len(layout["title_lines"]) == 2
    assert any("('title', 1)" in line and "never painted" in line for line in painted.problems)
    assert [(role, n) for role, n, _text in painted.squeezed] == [("title", 0)]


def test_mutation_without_the_backstop_a_wider_face_leaves_its_cells(
    browser: Any, served: tuple[str, SessionState], tmp_path: Path
) -> None:
    """A face WIDER than the layout sizes for (the swimlane names tracked 1.2 px per glyph):
    with the page's backstop the squeeze count names the lines and none is painted outside its
    cell; MUTATION — the backstop removed — and the measured judge names them."""
    case = _case("compare", "long-lanes")
    wide = ".op-lane-name{letter-spacing:1.2px}"
    page, layout, _errors = _open(browser, served, case, tmp_path)
    page.add_style_tag(content=wide)
    page.evaluate(_PAINT, [layout, True])
    held = _measure(page, layout)
    page.close()
    assert held.squeezed and {role for role, _n, _t in held.squeezed} == {"lane-name"}
    assert "lane_line_outside_gutter" not in {f.kind for f in painters.judged(held)}
    script = (
        "onepager_compare.js",
        "function fitAll(fits) { fits.forEach(function (f) { squeeze(f[0], f[1]); }); }",
        "function fitAll(fits) { }",
    )
    page, layout, _errors = _open(browser, served, case, tmp_path, script=script)
    page.add_style_tag(content=wide)
    page.evaluate(_PAINT, [layout, True])
    loose = _measure(page, layout)
    page.close()
    assert loose.squeezed == []
    assert "lane_line_outside_gutter" in {f.kind for f in painters.judged(loose)}
