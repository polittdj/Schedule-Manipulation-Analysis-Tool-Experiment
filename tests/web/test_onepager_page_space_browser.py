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

* **ADR-0545's three named twins, as these pages paint them** (the surface stage, 2026-11-30):
  the LAYOUT put back the way LODESTAR 2.1 had it, in memory, and the slide the page's own
  script then paints judged by the same checks — the two-line swimlane cap restored (cut names
  on both pages, by name), a label left clipped beside its shape (off the slide and over a
  swimlane's name on the Compare page), and the variance run restored after labels the layout
  reserved no room for (held only by the backstop: the squeeze count names the moved rows).
* **A text inside a bar is set in that bar's contrast ink** (flags G9 and G19, LODESTAR 2.4) in
  each of the four themes: the ink the sheet gives the bar's hue (``--lane-N-ink``), reaching
  4.5:1 against the bar on every lane — and, with the switch off (flag G20), main's ink:
  no item group carries ``--bar-ink`` and every text inside a bar is in 2.2's ``--panel``.

* **Every slide of a deck, through the page's pager** (LODESTAR 2.5, stage Pj): a list that
  needs two or more slides is shown one at a time, and each slide is measured and judged as it is
  painted — the dense pair of the four subjects on both pages, the lower-ink twin on the slide
  that draws its lane, and EVERY deck of the seeded population (44 Timeline lists, 64 pairs),
  each served by its own app and walked with the pager's own button.

The only skip is the suite's own module gate (no Python ``playwright``: the non-browser test
matrix); CI's browser job installs it and fails on any skip.
"""

from __future__ import annotations

import json
import socket
import threading
import time
from collections import Counter
from collections.abc import Iterator
from dataclasses import replace
from itertools import pairwise
from pathlib import Path
from typing import Any

import pytest
from fastapi.testclient import TestClient

from reports import deck_oracle, deck_population
from reports import page_space_oracle as oracle
from reports import page_space_painters as painters
from reports import page_space_population as pop
from schedule_forensics.reports import onepager as op
from schedule_forensics.reports import onepager_compare as oc
from schedule_forensics.reports.onepager import layout_json
from schedule_forensics.reports.onepager_compare import compare_layout_json
from schedule_forensics.reports.pdf import text_width as helvetica_width
from schedule_forensics.web import onepager as page_timeline
from schedule_forensics.web import onepager_compare as page_compare
from schedule_forensics.web.app import SessionState, create_app
from schedule_forensics.web.routes_onepager import _onepager_dates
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
    theme: str | None = None,
) -> tuple[Any, dict[str, Any], list[str]]:
    """Upload ``case`` through the page's own file input(s) and return the page, the layout it
    was served (its JSON block) and the page's errors. ``script`` — ``(file, old, new)`` —
    serves that static script with one line rewritten: a mutation of what the browser runs.
    ``theme``: the saved view the page opens in (``sf-theme``; the page's default otherwise)."""
    base, st = served
    st.onepager_today = case.today
    page = browser.new_page(viewport={"width": 1500, "height": 950})
    if theme is not None:
        page.add_init_script(
            f"try {{ localStorage.setItem('sf-theme', '{theme}'); }} catch (e) {{}}"
        )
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


def _pages(page: Any, compare: bool) -> dict[str, Any] | None:
    """The page's ``#opPages`` / ``#opcPages`` blob — every slide of a deck of two or more
    (LODESTAR 2.5, stage Pq) — or ``None`` (one slide)."""
    found = page.evaluate(
        "(id) => { const e = document.getElementById(id); return e ? JSON.parse(e.textContent)"
        " : null; }",
        "opcPages" if compare else "opPages",
    )
    return None if found is None else dict(found)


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


def _page_one(full: oracle.Expect, layout: dict[str, Any]) -> oracle.Expect:
    """Page 1's Expect: one ``(swimlane, name)`` per row it DRAWS, spelled as the case spells
    it (page 1 continues no swimlane); whether every row is drawn is the union's to judge."""
    spelled: dict[tuple[str, str], str] = {}
    for lane, name in full.items:
        spelled.setdefault((oracle._fold(lane), name), lane)
    names = [str(ln["name"]) for ln in layout["lanes"]]
    items = tuple(
        (spelled[(oracle._fold(names[it["lane"]]), it["name"])], it["name"])
        for it in layout["items"]
        if it.get("kind") != "risk"
    )
    return replace(full, lanes=tuple(dict.fromkeys(lane for lane, _n in items)), items=items)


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


#: What the host paints NOW: the pager's count, its items' keys in order, how many items.
_SHOWN = """(compare) => {
  const p = compare ? 'opc' : 'op', host = document.getElementById(p + 'Host');
  const of = document.getElementById(p + 'PageOf');
  return [of ? of.textContent : null,
          [...host.querySelectorAll('[data-key]')].map(g => g.getAttribute('data-key')),
          host.querySelectorAll('.op-item, .opc-item').length];
}"""


def _next_slide(page: Any, compare: bool, pages: dict[str, Any], k: int) -> dict[str, Any]:
    """Press the pager's own Next and return slide ``k``'s layout (0-based) — once the page says
    "Slide k + 1 of K" and paints THAT page's items (its keys, in order, and its item count)."""
    total = len(pages["pages"])
    page.click("#opcPageNext" if compare else "#opPageNext")
    one = dict(pages["pages"][k])
    label, keys, items = page.evaluate(_SHOWN, compare)
    assert label == f"Slide {k + 1} of {total}", (label, k, total)
    assert keys == [str(it["key"]) for it in one["items"] if it.get("key")], (k, "keys")
    assert items == len(one["items"]), (k, items)
    page.evaluate("() => document.fonts.ready")
    return one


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
    pages = _pages(page, kind == "compare")
    # RE-PINNED BY NAME (LODESTAR 2.5, stage Pj — A178's R-34 / R-45; the dense pair): every
    # slide is shown, one at a time (the operator's "one at a time, arrows"). Stage Pq judged
    # slide 1, the only slide the page could reach; the pager now reaches each, and each is
    # measured as painted and judged against ITS page of the blob, its Expect the deck oracle's
    # (a continued swimlane's name as painted)
    later: list[tuple[int, list[str], list[tuple[str, int, str]], int]] = []
    if pages is not None:
        expects = _page_expects(case, pages, str(layout["title"]))
        for k in range(1, len(pages["pages"])):
            one = _next_slide(page, kind == "compare", pages, k)
            shown = _measure(page, one)
            later.append((k, _report(shown, expects[k]), shown.squeezed, len(shown.placed)))
    page.close()
    assert errors == []
    expect = replace(pop.expect(case, pop.session(case)), title=str(layout["title"]))
    # the text stops shrinking at a 5.0-pt label: a list that needs more is drawn on more slides
    assert layout["label_pt"] >= 5.0, (case.ident, layout["label_pt"])
    if pages is None:
        assert len(layout["items"]) >= len(case.rows) and not layout["left_off"], case.ident
    else:
        # RE-PINNED BY NAME (LODESTAR 2.5, stage Pq — A178's R-34; the dense pair): nothing is
        # left off for space (ruling 23) and no LABEL is set under 5.0 pt (ruling 28: H drew this
        # pair on ONE slide at 4.1 pt) — the label, ``label_pt``, which is all ruling 28 holds:
        # measured on 2026-12-18 over the population's 68 Compare decks of two slides or more
        # (148 pages), ``label_pt`` is 5.0 at the least, but a page's change-summary strip is set
        # down to 3.2 pt (143 of the 148 under 5.0) and its subtitle to 4.2 pt (E-18-F3: this
        # comment said "no text"). The page paints page 1 of the deck — judged against
        # page 1 — and its pages blob holds every row of the case, each once.
        assert layout == pages["pages"][0] and not layout["left_off"], case.ident
        want = Counter((oracle._fold(lane), name) for lane, name in expect.items)
        got = _union(pages)
        assert got == want and max(got.values()) == 1, case.ident
        expect = _page_one(expect, layout)
        assert len(later) == len(pages["pages"]) - 1 >= 1, case.ident
        for k, report, squeezed, placed in later:
            assert placed == len(oracle.text_boxes(pages["pages"][k])) >= 20, (case.ident, k)
            assert report == [] and squeezed == [], (case.ident, k, report[:3], squeezed[:3])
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


def _squeezed_alone(
    browser: Any, served: tuple[str, SessionState], tmp: Path, kind: str, face: str, layout: Any
) -> list[tuple[str, int, str]]:
    """The texts of ONE slide the painter's backstop holds, on a page that painted no other list.

    Lead note (LODESTAR 2.9). Chromium keeps a font per device size cut to 1/100 px and hands it to
    every later text of that bucket, so what a text measures hangs on what was painted before it: at
    1.225 px a unit a 3.4411-unit text of 45.013 units measures 45.179 once a 3.45-unit text was
    drawn (measured in an empty page, 2026-12-23), 0.05 over its cell. So the walk under
    named 25 names on two slides, by 0.1 %, at sizes no deck draws (3.44 and 4.07 pt). Asked again
    alone, a text that is truly too wide is still named: the mutation twin under."""
    page, _layout, errors = _open(browser, served, _case(kind, "operator"), tmp)
    if FACES[face]:
        page.add_style_tag(content=FACES[face])
    page.evaluate(_PAINT, [layout, kind == "compare"])
    held = _measure(page, layout).squeezed
    page.close()
    assert errors == []
    return held


def test_mutation_a_name_one_percent_over_its_cell_is_squeezed_on_a_page_of_its_own(
    browser: Any, served: tuple[str, SessionState], tmp_path: Path
) -> None:
    layout = json.loads(json.dumps(compare_layout_json(pop.build(pop.compare_cases()[269])[0])))
    assert layout["label_pt"] < 4
    assert _squeezed_alone(browser, served, tmp_path, "compare", "arial", layout) == []
    for item in layout["items"]:
        item["label_w"] *= 0.99
    assert len(_squeezed_alone(browser, served, tmp_path, "compare", "arial", layout)) > 10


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
        if painted.squeezed:  # ... on this page, after every slide before it: asked again alone
            held = _squeezed_alone(browser, served, tmp_path, kind, face, layout)
            squeezed += [f"{ident}: {role}:{n} {text!r}" for role, n, text in held]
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


# ── every slide of every deck of the population, through the pager (LODESTAR 2.5, stage Pj) ───


def _free_served(case: pop.Case) -> tuple[Any, str, dict[str, Any] | None, oracle.Expect]:
    """``case``'s own session behind its own server: ``(the server, its address, the deck as
    JSON, what the case's rows ask of the slide)`` — no server and no deck when the list fits one
    slide. The deck is the page's own seam's, asked once; the page then reads the session's
    cached answer."""
    import uvicorn

    st = pop.session(case)
    st.onepager_today = case.today
    dates = _onepager_dates(st)  # as the route dates it: the case's data date, the clock's day
    if case.kind == "compare":
        deck = page_compare.onepager_compare_deck(st, *dates)
        blob = None if deck is None or len(deck.pages) < 2 else oc.compare_deck_json(deck)
    else:
        deck = page_timeline.onepager_deck(st, *dates)
        blob = None if deck is None or len(deck.pages) < 2 else op.deck_json(deck)
    asked = pop.expect(case, st)
    if blob is None:
        return None, "", None, asked
    port = _free_port()
    config = uvicorn.Config(create_app(st), host="127.0.0.1", port=port, log_level="error")
    server = uvicorn.Server(config)
    threading.Thread(target=server.run, daemon=True).start()
    for _ in range(150):
        if server.started:
            break
        time.sleep(0.1)
    return server, f"http://127.0.0.1:{port}", json.loads(json.dumps(blob)), asked


def test_every_slide_of_every_deck_of_the_population_is_painted_through_the_pager(
    browser: Any,
) -> None:
    """A178's R-45 (G5-CRITIC gap 9): the population test above paints the OLD seam's one slide;
    the lists that need two or more slides are served as DECKS since stage Pq, and this test
    paints those — every K >= 2 deck of the population (no risk register: Polaris² has none),
    each SERVED by its own ``create_app(pop.session(case))`` and walked with the pager's own
    button, in the face the page ships and its default theme. EVERY slide as painted: the page's
    own blob page (asserted equal to the seam's), no painter problem, no fault against that
    page's Expect (the deck oracle's), no text held by the backstop; over each deck the union of
    the drawn rows is the case's rows, each once. NUMBERS (typed from the population, printed by
    the builder's probe): 44 Timeline decks of 96 slides, 64 Compare decks of 139."""
    decks = {"timeline": 0, "compare": 0}
    slides = {"timeline": 0, "compare": 0}
    faults: list[str] = []
    squeezed: list[str] = []
    errors: list[str] = []
    texts = namesakes = 0
    page = browser.new_page(viewport={"width": 1500, "height": 950})
    page.on("pageerror", lambda e: errors.append(str(e)))
    for case in (*pop.timeline_cases(), *pop.compare_cases()):
        if case.risks:
            continue
        server, base, deck, asked = _free_served(case)
        if deck is None:
            continue
        compare = case.kind == "compare"
        try:
            page.goto(base + ("/onepager-compare" if compare else "/onepager"))
            page.wait_for_selector(SVG)
            page.evaluate("() => document.fonts.ready")
            pages = _pages(page, compare)
            assert pages == deck, case.ident  # the page serves the seam's deck, whole
            expects = _page_expects(case, pages, asked.title)
            for k, one in enumerate(pages["pages"]):
                if k:
                    _next_slide(page, compare, pages, k)
                else:
                    assert page.evaluate(_SHOWN, compare)[0] == f"Slide 1 of {len(pages['pages'])}"
                painted = _measure(page, dict(one))
                texts += len(painted.placed)
                faults += [f"{case.ident} slide {k + 1}: {x}" for x in _report(painted, expects[k])]
                squeezed += [
                    f"{case.ident} slide {k + 1}: {r}:{n} {t!r}" for r, n, t in painted.squeezed
                ]
                if one["label_pt"] < 5.0:
                    faults.append(f"{case.ident} slide {k + 1}: label {one['label_pt']} pt")
        finally:
            server.should_exit = True
        want = Counter((oracle._fold(lane), name) for lane, name in asked.items)
        got = _union(pages)
        if got != want:  # a Counter: two rows of a case that share swimlane AND name are two rows
            faults.append(f"{case.ident}: the deck's rows are not the case's, each once")
        namesakes += max(want.values()) > 1
        decks[case.kind] += 1
        slides[case.kind] += len(pages["pages"])
    page.close()
    assert errors == []
    assert (decks, slides) == (
        # lead note: 44 and 64 decks, 96 and 139 slides until LODESTAR 2.9's taller lists
        {"timeline": 56, "compare": 71},
        {"timeline": 120, "compare": 159},
    ), (decks, slides)
    assert texts > 15_000, texts
    # (lead note: 23 until LODESTAR 2.9, of fewer decks)
    assert namesakes == 29, namesakes  # decks holding two rows with one swimlane and one name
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


@pytest.mark.parametrize("kind", ["compare", "timeline"])
def test_mutation_a_page_that_centres_the_year_label_in_its_band_is_named(
    browser: Any, served: tuple[str, SessionState], tmp_path: Path, kind: str
) -> None:
    """MUTATION: the page paints the year label in the middle of its band whatever the layout
    says (``years[].label_x``), as it was. On a slide whose data date stands in the middle of a
    year the layout moved that label aside and no longer breaks the line there — the label is
    painted under the data-date line's head. (Review of 2026-12-01, V2's F3; the oracle judges
    LODESTAR's triangle there, and one layout serves every painter.)"""
    # two slides of the population whose data date stands under 5 pt from a year's middle
    case = pop.compare_cases()[20] if kind == "compare" else pop.timeline_cases()[62]
    name = "onepager_compare.js" if kind == "compare" else "onepager.js"
    script = (
        name,
        "if (b.label_x !== null && b.label_x !== undefined) svg.appendChild("
        'el("text", { x: b.label_x, y: L.year_y0 + 9,',
        'if (b.x1 - b.x0 > 18) svg.appendChild(el("text", { x: (b.x0 + b.x1) / 2, '
        "y: L.year_y0 + 9,",
    )
    page, layout, _errors = _open(browser, served, case, tmp_path)
    assert _report(_measure(page, layout)) == []
    page.close()
    moved = [b for b in layout["years"] if b["label_x"] != (b["x0"] + b["x1"]) / 2]
    assert len(moved) == 1
    page, layout, _errors = _open(browser, served, case, tmp_path, script=script)
    found = [f for f in painters.judged(_measure(page, layout))]
    page.close()
    # under the marker's head AND under the line (no gap is declared where the label should not be)
    assert sorted(f.kind for f in found) == ["marker_on_text", "today_line_on_text"]
    assert all("year:" in f.detail and repr(moved[0]["label"]) in f.detail for f in found)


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


# ── ADR-0545's three named twins: the 2.1 LAYOUT put back in memory, the page as painted ──────


def _laid_out(case: pop.Case) -> tuple[dict[str, Any], oracle.Expect]:
    """``case`` through the real intake and the page's own layout call — laid out NOW, so a
    layout rule patched in memory is the rule used — as the JSON the page's script receives."""
    st = pop.session(case)
    if case.kind == "compare":
        lay: Any = page_compare.onepager_compare_layout(st, case.today)
        blob = compare_layout_json(lay)
    else:
        lay = page_timeline.onepager_layout(st, case.today)
        blob = layout_json(lay)
    return json.loads(json.dumps(blob)), pop.expect(case, st)


def _paint_one(page: Any, layout: dict[str, Any], compare: bool) -> painters.Painted:
    page.evaluate(_PAINT, [layout, compare])
    return _measure(page, layout)


def _kinds(painted: painters.Painted, expect: oracle.Expect | None = None) -> dict[str, list[str]]:
    out: dict[str, list[str]] = {}
    for f in painters.judged(painted, expect):
        out.setdefault(f.kind, []).append(str(f))
    return out


@pytest.mark.parametrize("kind", ["timeline", "compare"])
def test_mutation_the_two_line_cap_restored_paints_cut_swimlane_names_by_name(
    browser: Any,
    served: tuple[str, SessionState],
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    kind: str,
) -> None:
    """MUTATION: LODESTAR 2.1's rule — a swimlane name takes two lines at most, the second cut
    with an ellipsis — put back in the layout. The page paints the cut names, and the measured
    judge names them."""
    real = op.name_lines

    def capped(name: str, pt: float, gutter: float, *, break_words: bool) -> list[str] | None:
        lines = real(name, pt, gutter, break_words=break_words)
        if lines is None or len(lines) <= 2:
            return lines
        return [lines[0], lines[1][: max(1, len(lines[1]) - 1)] + "\u2026"]

    cut = (
        "() => [...document.querySelectorAll('svg.op-svg text.op-lane-name')]"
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
    }[kind]
    case = _case(kind, "long-lanes")
    page, _layout, errors = _open(browser, served, _case(kind, "operator"), tmp_path)
    layout, expect = _laid_out(case)
    whole = _paint_one(page, layout, kind == "compare")
    assert _kinds(whole, expect) == {} and page.evaluate(cut) == []
    with monkeypatch.context() as patched:
        patched.setattr(op, "name_lines", capped)
        layout, expect = _laid_out(case)
    painted = _paint_one(page, layout, kind == "compare")
    on_slide = page.evaluate(cut)
    page.close()
    assert errors == []
    found = _kinds(painted, expect)
    assert set(found) == {"lane_name_cut", "ellipsis"}, found
    assert len(found["lane_name_cut"]) == len(on_slide) == 3, (found, on_slide)
    assert any("Cruise Stage 2" in f for f in found["lane_name_cut"])
    assert tail in on_slide and painted.problems == []


def test_mutation_a_label_left_clipped_beside_its_shape_is_named(
    browser: Any,
    served: tuple[str, SessionState],
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """MUTATION: the layout's last resort taken away — a label that fits neither side of its
    shape nor inside it is end-anchored left of the shape whatever room there is (LODESTAR 2.1
    then clipped it). On the Compare page it is painted off the slide and over a tag."""
    real = op.place_label

    def clipped(label: str, left: float, right: float, *args: Any, **kw: Any) -> op.LabelSpot:
        spot = real(label, left, right, *args, **kw)
        if spot.below is None:
            return spot
        return op.LabelSpot(
            "end", left - 3, left - 3 - spot.width, right, False, None, 0.0, spot.width
        )

    case = _case("compare", "wrapped")
    page, _layout, errors = _open(browser, served, _case("compare", "operator"), tmp_path)
    layout, expect = _laid_out(case)
    own_rows = [p["label"] for p in layout["items"] if p["lines"]]
    assert own_rows and _kinds(_paint_one(page, layout, True), expect) == {}
    with monkeypatch.context() as patched:
        patched.setattr(op, "place_label", clipped)
        patched.setattr(oc, "place_label", clipped)
        layout, expect = _laid_out(case)
    assert not any(p["lines"] for p in layout["items"])
    painted = _paint_one(page, layout, True)
    page.close()
    assert errors == []
    found = _kinds(painted, expect)
    assert {"off_slide", "text_on_text"} <= set(found), found
    assert all(any(label[:40] in f for label in own_rows) for f in found["off_slide"]), found


def test_mutation_the_variance_run_restored_is_held_only_by_the_backstop(
    browser: Any, served: tuple[str, SessionState], tmp_path: Path
) -> None:
    """MUTATION: the ``+N cal d`` run back after the labels of the moved rows — put on the
    layout AFTER it was made, so no room is reserved for it (ADR-0545 moved the variance to the
    CHANGE SUMMARY). On the operator's own pair the page's backstop has to squeeze exactly the
    three moved rows: the count that no slide may need names them.

    MOVED BY NAME (LODESTAR 2.4, dates at the bar, 2026-12-02): a moved BAR's label is its name
    alone now, its two dates runs of their own — the squeezed labels read "Uncrewed Lander
    Campaign" and "MET Testing" where 2.2 pinned them with their dates (en dashes); the
    milestone keeps its date."""
    case = _case("compare", "operator")
    page, _layout, errors = _open(browser, served, case, tmp_path)
    layout, expect = _laid_out(case)
    clean = _paint_one(page, layout, True)
    runs = (
        "() => [...document.querySelectorAll('svg.op-svg tspan.opc-delta')].map(t => t.textContent)"
    )
    assert clean.squeezed == [] and _kinds(clean, expect) == {} and page.evaluate(runs) == []
    for p in layout["items"]:
        days = p.get("finish_delta_days")
        if p.get("status") in ("slipped", "pulled in") and days:
            p["delta"] = ("+" if days > 0 else "\u2212") + f"{abs(days)} cal d"
    painted = _paint_one(page, layout, True)
    drawn = page.evaluate(runs)
    page.close()
    assert errors == []
    assert drawn == [" +26 cal d", " \u221225 cal d", " +30 cal d"]
    assert [(role, text) for role, _n, text in painted.squeezed] == [
        ("label", "Boots 1 (6/27/27) +26 cal d"),
        ("label", "Uncrewed Lander Campaign \u221225 cal d"),
        ("label", "MET Testing +30 cal d"),
    ]


# ── a label on rows of its own, measured where each page paints it (ADR-0545) ─────────────────


#: A roomy slide of each kind with a ONE-line label on rows of its own under a BAR.
#: WITNESSES MOVED BY NAME (LODESTAR 2.4, dates at the bar, 2026-12-02): they were the template
#: pair (compare 0, "Uncrewed Lander Campaign (4/20/27 to 6/20/27)", rows 67 pt apart) and a
#: Timeline list of eight (31, rows 57 pt apart); with the dates at the bar each name fits
#: beside its bar and neither slide sets such a label. The Timeline's is now ``timeline-111``
#: (rows 67.08 pt apart — the ONLY slide of the 324 that sets one); no Compare slide of the
#: population does, so the Compare witness is the template pair with ONE name lengthened by
#: three words (:data:`_UNDER_NAME`): it then fits nowhere beside its bar and takes rows of its
#: own, its first letter under the bar's left end (names of 35 to 60 characters all do) — the
#: same two witnesses as LODESTAR's painter proof.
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
    got = page.evaluate(painters.SVG_UNDER, [SVG, p["lines"][0], ".op-bar"])
    assert got is not None, "the item's bar or its label is not in the slide"
    half = layout["bar_h"] / 2
    assert got["shape"][1] == pytest.approx(p["y"] - half, abs=0.01)  # this item's own bar
    assert got["shape"][3] == pytest.approx(p["y"] + half, abs=0.01)
    assert got["shape"][0] - 0.01 <= got["x"] < got["shape"][2], "the line starts under the bar"
    return painters.air_under(got)


@pytest.mark.parametrize("kind", ["compare", "timeline"])
def test_a_label_on_rows_of_its_own_is_painted_just_under_its_shape(
    browser: Any, served: tuple[str, SessionState], tmp_path: Path, kind: str
) -> None:
    """The lead's finding of 2026-12-01, as each Polaris² page paints it (neither script was
    changed: both read ``label_y``): the label's ink box begins 5.94 pt under its bar's foot —
    the 3-pt gap and the halo of a 14-pt label — on slides whose rows are 57.5 pt apart (the
    witness: see ``pop.under_case``)."""
    page, layout, errors = _open(browser, served, pop.under_case(kind), tmp_path)
    air = _air_as_painted(page, layout)
    page.close()
    assert errors == []
    assert air == pytest.approx(3.0 + 0.21 * 14.0, abs=0.05)


@pytest.mark.parametrize("kind", ["compare", "timeline"])
def test_mutation_a_label_left_a_row_pitch_under_is_named_as_painted(
    browser: Any,
    served: tuple[str, SessionState],
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    kind: str,
) -> None:
    """MUTATION: the layout as it was — the label one row PITCH under its shape, in memory —
    laid out NOW and painted by the page's own script (the page itself serves a layout it has
    already made for this upload). The same measurement finds most of a row of empty slide, and
    the oracle names the painted label."""
    case = pop.under_case(kind)
    page, _served_layout, errors = _open(browser, served, case, tmp_path)
    monkeypatch.setattr(op, "label_drop", lambda row_h, _ink, _pt: row_h)
    monkeypatch.setattr(oc, "label_drop", lambda row_h, _ink, _pt: row_h)
    layout, _expect = _laid_out(case)
    found = _kinds(_paint_one(page, layout, kind == "compare"))
    air = _air_as_painted(page, layout)
    page.close()
    assert errors == []
    assert air == pytest.approx(layout["row_h"] - layout["bar_h"] / 2 - 0.45 * 14.0, abs=0.05)
    assert air > 35 and list(found) == ["label_far_under_shape"], found
    (named,) = found["label_far_under_shape"]
    assert f"begins {air:.1f} pt under the ink of its shape's row" in named


# ── a text inside a bar is set in that bar's contrast ink (flag G9, LODESTAR 2.4) ──────────────

THEMES = ("console", "daylight", "apollo", "jarvis")
#: Compare slides that set texts inside bars: the template pair (the Lander campaign's finish, on
#: lane 2) and the dense pair (dates on lane 5 — the amber whose ink in daylight is its label ink).
_INK_SUBJECTS = ("operator", "dense")
#: Every text set INSIDE a bar (its name or a date run): its ink as the browser computed it, the
#: bar's fill, the bar's hue (N of its ``var(--lane-N)``) and that hue's ink token, resolved by a
#: probe that is painted in it.
_INSIDE_INK = r"""() => {
  const parse = c => { const m = (c || '').match(/[\d.]+/g); if (!m) return null;
    return [+m[0], +m[1], +m[2], m.length > 3 ? +m[3] : 1]; };
  const svg = document.querySelector('svg.op-svg');
  return [...svg.querySelectorAll('text.op-label-in, text.op-date-in')].map(t => {
    const bar = t.parentNode.querySelector('.op-bar');
    const hue = /--lane-(\d+)\)/.exec(bar ? bar.getAttribute('fill') || '' : '');
    const probe = document.createElementNS('http://www.w3.org/2000/svg', 'rect');
    probe.setAttribute('fill', 'var(--lane-' + (hue ? hue[1] : 0) + '-ink)');
    svg.appendChild(probe);
    const token = parse(getComputedStyle(probe).fill); probe.remove();
    return {text: t.textContent, cls: t.getAttribute('class'), lane: hue ? +hue[1] : null,
            ink: parse(getComputedStyle(t).fill), token: token,
            bar: bar ? parse(getComputedStyle(bar).fill) : null};
  });
}"""


def _contrast(ink: list[float], fill: list[float]) -> float:
    """WCAG 2's ratio of ``ink`` (seen over the bar when translucent) on ``fill`` — typed here."""

    def lum(c: list[float]) -> float:
        def ch(v: float) -> float:
            v /= 255.0
            return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4

        return 0.2126 * ch(c[0]) + 0.7152 * ch(c[1]) + 0.0722 * ch(c[2])

    a = ink[3]
    seen = [ink[i] * a + fill[i] * (1 - a) for i in range(3)]
    hi, lo = sorted((lum(seen), lum(fill)), reverse=True)
    return (hi + 0.05) / (lo + 0.05)


def _ink_problems(texts: list[dict[str, Any]], theme: str) -> list[str]:
    """What is wrong with the inside texts of a painted slide (in ``theme``): one not set in its
    bar's ink token, or under 4.5:1 against its bar — G19 leaves no lane short (the two daylight
    lanes G9's two inks left at 4.33 and 4.15 take black, 4.84 and 5.06), so none is excused."""
    out = []
    for t in texts:
        if t["bar"] is None or t["lane"] is None:
            out.append(f"{t['text']!r}: no bar under it")
            continue
        if t["ink"] != t["token"]:
            out.append(f"{t['text']!r} on --lane-{t['lane']}: ink {t['ink']}, token {t['token']}")
        got = _contrast(t["ink"], t["bar"])
        if got < 4.5:
            out.append(f"{theme}: {t['cls']} {t['text']!r} on --lane-{t['lane']}: {got:.2f}:1")
    return out


def _inside_ink_of_every_slide(page: Any) -> list[list[dict[str, Any]]]:
    """:data:`_INSIDE_INK` of the slide shown and then of every later slide of its deck, walked
    with the Compare page's pager (LODESTAR 2.5, stage Pj); one entry for a one-slide pair."""
    pages = _pages(page, True)
    out = [page.evaluate(_INSIDE_INK)]
    for k in range(1, len(pages["pages"]) if pages is not None else 1):
        assert pages is not None
        _next_slide(page, True, pages, k)
        out.append(page.evaluate(_INSIDE_INK))
    return out


@pytest.mark.parametrize("theme", THEMES)
def test_every_text_inside_a_bar_is_set_in_its_bars_contrast_ink(
    browser: Any, served: tuple[str, SessionState], tmp_path: Path, theme: str
) -> None:
    """G9 / G19 as the Compare page paints it, in each theme: every text inside a bar is set in
    its hue's ink token and reaches 4.5:1 against the bar. (MOVED BY NAME 2026-12-02: the two
    daylight lanes G9 left short, 4.33 and 4.15, were excused at those ratios; G19 closes them.)
    EXTENDED BY NAME (LODESTAR 2.5, stage Pj — A178's R-45): on EVERY slide of the pair's deck,
    reached through the pager — the dense pair is two slides."""
    found, problems = 0, []
    for subject in _INK_SUBJECTS:
        page, _layout, errors = _open(
            browser, served, _case("compare", subject), tmp_path, theme=theme
        )
        slides = _inside_ink_of_every_slide(page)
        page.close()
        assert errors == []
        assert len(slides) == (2 if subject == "dense" else 1), (subject, len(slides))
        for k, texts in enumerate(slides):
            found += len(texts)
            problems += [f"{subject} slide {k + 1}: {p}" for p in _ink_problems(texts, theme)]
    assert found >= 4, found  # a slide with nothing inside a bar judges nothing
    assert problems == []


@pytest.mark.parametrize(
    ("theme", "subject", "ink", "lane", "slide"),
    [
        # RE-PINNED BY NAME (LODESTAR 2.5, stage Pq — A178's R-34; was ``daylight-dense-var(--panel)
        # -5``: 2.2's white ink on the amber lane 5, which the dense pair now draws on SLIDE 2,
        # where the page cannot go until G5's pager): the dark label ink inside a bar in daylight,
        # on lane 4, which slide 1 draws (2.38:1)
        ("daylight", "dense", "var(--ink)", 4, 1),
        # RESTORED BY NAME (LODESTAR 2.5, stage Pj — A178's R-45): 2.2's white ink on the amber
        # lane 5 in daylight, which the dense pair draws on SLIDE 2 — the pager reaches it now
        ("daylight", "dense", "var(--panel)", 5, 2),
        # the light label ink inside a bar in console
        ("console", "operator", "var(--ink)", 2, 1),
    ],
)
def test_mutation_a_text_inside_a_bar_in_the_lower_ink_is_named(
    browser: Any,
    served: tuple[str, SessionState],
    tmp_path: Path,
    theme: str,
    subject: str,
    ink: str,
    lane: int,
    slide: int,
) -> None:
    """MUTATION: every text inside a bar set in the LOWER-contrast ink, injected into the page —
    the same check names the texts on that lane by their ratio, on the ``slide`` of the pair's
    deck that draws the lane (and on no earlier one: the twin is planted where the lane is)."""
    page, _layout, _errors = _open(
        browser, served, _case("compare", subject), tmp_path, theme=theme
    )
    page.add_style_tag(content=f".op-label-in,.op-date-in{{fill:{ink} !important}}")
    slides = [_ink_problems(texts, theme) for texts in _inside_ink_of_every_slide(page)]
    page.close()

    def named(problems: list[str]) -> bool:
        return any(f"on --lane-{lane}: " in p and p.endswith(":1") for p in problems)

    assert named(slides[slide - 1]), slides[slide - 1]
    assert not any(named(earlier) for earlier in slides[: slide - 1]), slides[: slide - 1]


# ── with the switch off, a text inside a bar keeps main's ink (flag G20, LODESTAR 2.4) ────────

#: Every item group's style attribute and every text inside a bar: its computed ink, and the ink
#: 2.2 set there (the theme's ``--panel``, resolved by a probe painted in it).
_SWITCHED_OFF_INK = r"""() => {
  const svg = document.querySelector('svg.op-svg');
  const probe = document.createElementNS('http://www.w3.org/2000/svg', 'rect');
  probe.setAttribute('fill', 'var(--panel)'); svg.appendChild(probe);
  const main = getComputedStyle(probe).fill; probe.remove();
  return {
    styled: [...svg.querySelectorAll('g.op-item, g.opc-item')]
      .filter(g => g.hasAttribute('style')).map(g => g.getAttribute('style')),
    inside: [...svg.querySelectorAll('text.op-label-in, text.op-date-in')]
      .map(t => ({text: t.textContent, ink: getComputedStyle(t).fill, main: main})),
  };
}"""


def _switched_off_problems(found: dict[str, Any], theme: str) -> list[str]:
    """What a slide painted with the switch off shows that main's does not: an item group that
    carries a style (``--bar-ink``), or a text inside a bar not in 2.2's ink."""
    out = [f"{theme}: a group carries {s!r}" for s in found["styled"]]
    out += [
        f"{theme}: {t['text']!r} inside its bar in {t['ink']}, main's ink {t['main']}"
        for t in found["inside"]
        if t["ink"] != t["main"]
    ]
    return out


#: The pre-G20 painter: ``--bar-ink`` on every item group whatever the layout says.
_G20_UNGATED = {
    "compare": (
        "onepager_compare.js",
        'style: L.date_runs ? "--bar-ink:" + laneInk(L.lanes[p.lane].color) : null',
        'style: "--bar-ink:" + laneInk(L.lanes[p.lane].color)',
    ),
    "timeline": (
        "onepager.js",
        'style: L.date_runs ? "--bar-ink:" + laneInk(L.lanes[p.lane].color) : null',
        'style: "--bar-ink:" + laneInk(L.lanes[p.lane].color)',
    ),
}


#: Slides that set names inside bars — on the amber lane among others — with the switch off: the
#: Compare long-swimlane pair, and Timeline list 4 of the population (the Timeline long-swimlane
#: list sets none with the switch off; probed 2026-12-02).
_SWITCHED_OFF_CASES = {
    "compare": lambda: _case("compare", "long-lanes"),
    "timeline": lambda: pop.timeline_cases()[4],
}


def _switched_off(
    browser: Any,
    served: tuple[str, SessionState],
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    theme: str,
    kind: str,
    *,
    ungated: bool = False,
) -> tuple[dict[str, Any], dict[str, Any]]:
    """A slide that sets names inside bars with the switch off (:data:`_SWITCHED_OFF_CASES`)
    laid out with ``DATE_RUNS = False`` and painted by the page in ``theme``: the served layout
    and what :data:`_SWITCHED_OFF_INK` reads. The session's slide cache is emptied before and
    after — a slide laid out under the other setting of the switch is never served, nor left
    for the next test."""
    _base, st = served
    monkeypatch.setattr(op, "DATE_RUNS", False)
    st.onepager_cache.clear()
    try:
        page, layout, errors = _open(
            browser,
            served,
            _SWITCHED_OFF_CASES[kind](),
            tmp_path,
            theme=theme,
            script=_G20_UNGATED[kind] if ungated else None,
        )
        found = page.evaluate(_SWITCHED_OFF_INK)
        page.close()
    finally:
        st.onepager_cache.clear()
    assert errors == []
    return layout, found


@pytest.mark.parametrize("kind", ["compare", "timeline"])
@pytest.mark.parametrize("theme", THEMES)
def test_with_the_switch_off_a_text_inside_a_bar_keeps_mains_ink(
    browser: Any,
    served: tuple[str, SessionState],
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    theme: str,
    kind: str,
) -> None:
    """G20: "with ``DATE_RUNS = False`` every painter paints exactly what main paints — geometry
    AND colour". The layout says the switch is off (``date_runs``), so the page's painter puts
    no ``--bar-ink`` on any item group and every text inside a bar — a name, the switch off
    draws no date run — keeps 2.2's ink, the theme's ``--panel``: in daylight that is WHITE on
    the amber, where G19's ink would be black. (The whole-slide proof against the pristine
    checkout — every element's attributes and computed styles, 48 slides, eight views — is in
    the build's notes.)"""
    layout, found = _switched_off(browser, served, tmp_path, monkeypatch, theme, kind)
    assert layout["date_runs"] is False
    assert not any(p.get("start_label") for p in layout["items"])
    assert len(found["inside"]) >= 2, "the subject sets names inside bars with the switch off"
    assert _switched_off_problems(found, theme) == []


@pytest.mark.parametrize("theme", ["daylight", "console"])
def test_mutation_a_painter_that_sets_the_bar_ink_whatever_the_switch_is_named(
    browser: Any,
    served: tuple[str, SessionState],
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    theme: str,
) -> None:
    """MUTATION: the Compare painter as it was before G20 — ``--bar-ink`` on every item group,
    the layout's switch unread (the served script rewritten in the page). The same check names
    every group's style in each theme and, in daylight, the names inside an amber bar now set
    in G19's black instead of main's white."""
    _layout, found = _switched_off(
        browser, served, tmp_path, monkeypatch, theme, "compare", ungated=True
    )
    problems = _switched_off_problems(found, theme)
    assert any("a group carries '--bar-ink:var(--lane-" in p for p in problems), problems
    recoloured = [p for p in problems if "inside its bar in" in p]
    assert bool(recoloured) is (theme == "daylight"), recoloured


# ── the lines between the swimlanes (LODESTAR 2.9, R-A193-4 and 16) ────────────────────────────

#: Each theme's muted ink, typed: the line is the slide's, in the page's own grey.
_LINE_INK = {
    "console": "rgb(130, 149, 171)",
    "daylight": "rgb(91, 106, 126)",
    "apollo": "rgb(110, 138, 87)",
    "jarvis": "rgb(98, 145, 172)",
}
_LINES = """() => [...document.querySelectorAll('svg.op-svg .op-lane-divider')].map(e => [
  +e.getAttribute('y1'), +e.getAttribute('y2'), +e.getAttribute('x1'), +e.getAttribute('x2'),
  getComputedStyle(e).stroke, getComputedStyle(e).strokeWidth])"""


def _line_problems(found: list[list[Any]], layout: dict[str, Any], theme: str) -> list[str]:
    """What is wrong with the lines painted, judged from the swimlanes' own edges: one in the middle
    of every gap (these pages offer no White, so none under the last), from the name column to the
    slide's right edge — on Compare the CHANGE SUMMARY's — in the theme's muted ink, 0.6 pt."""
    want = [(a["y1"] + b["y0"]) / 2 for a, b in pairwise(layout["lanes"])]
    out = []
    if [y for y, *_r in found] != pytest.approx(want, abs=1e-6):
        out.append(f"heights {[y for y, *_r in found]}, want {want}")
    right = layout.get("summary_x1", layout["x1"])
    for y, y2, x1, x2, ink, wide in found:
        if (y2, x1, x2) != (y, layout["lane_col_x0"], right):
            out.append(f"runs {(y2, x1, x2)}")
        if (ink, wide) != (_LINE_INK[theme], "0.6px"):
            out.append(f"colour {ink} {wide}")
    return out


@pytest.mark.parametrize("theme", THEMES)
@pytest.mark.parametrize("kind", ["compare", "timeline"])
def test_a_line_stands_between_every_two_swimlanes_as_in_the_exports(
    browser: Any, served: tuple[str, SessionState], tmp_path: Path, kind: str, theme: str
) -> None:
    """These pages show the slide their PowerPoint and PDF carry, so they draw its lines too."""
    page, layout, errors = _open(browser, served, _case(kind, "long-lanes"), tmp_path, theme=theme)
    found = page.evaluate(_LINES)
    page.close()
    assert errors == [] and len(layout["lanes"]) >= 3
    assert _line_problems(found, layout, theme) == []


@pytest.mark.parametrize(
    ("kind", "script", "named"),
    [
        # 2.8.1's page: no line at all
        ("timeline", ("onepager.js", "(L.dividers || [])", "[]"), "heights"),
        ("compare", ("onepager_compare.js", "(L.dividers || [])", "[]"), "heights"),
        # Compare's line stopped at the chart, short of the CHANGE SUMMARY
        ("compare", ("onepager_compare.js", "x2: L.summary_x1, y2: d[1]", "x2: L.x1, y2: d[1]"),
         "runs"),
        # the header rule's lighter grey
        ("timeline", ("onepager.js", 'class: "op-lane-divider" }',
                      'class: "op-lane-divider", style: "stroke:var(--line)" }'), "colour"),
    ],
)  # fmt: skip
def test_mutation_a_page_without_the_swimlane_lines_is_named(
    browser: Any,
    served: tuple[str, SessionState],
    tmp_path: Path,
    kind: str,
    script: tuple[str, str, str],
    named: str,
) -> None:
    """RED first: the served script with one thing wrong."""
    page, layout, _errors = _open(
        browser, served, _case(kind, "long-lanes"), tmp_path, script=script, theme="daylight"
    )
    found = page.evaluate(_LINES)
    page.close()
    problems = _line_problems(found, layout, "daylight")
    assert problems and all(p.startswith(named) for p in problems), problems
