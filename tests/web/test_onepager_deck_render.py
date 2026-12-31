"""ONE deck as BOTH programs paint and print it, in Chromium (LODESTAR 2.5, stage Pe — PLAN-R G6).

Each case's list is served to Polaris² (``create_app``, uvicorn) and to LODESTAR (a live
``LodestarServer``, the list uploaded by its route) AT ONCE, on ONE clock (Polaris²'s by
``web.routes_onepager._onepager_dates``; LODESTAR's by the server's third argument):

* **Both programs paint every page of one deck alike** (C1): the deck each serves is the same, equal
  as values (a page's ``JSON.parse`` reads ``7.0`` as ``7``; A1 of ``tests/reports/
  test_onepager_deck_render.py`` holds them as canonical JSON, types kept), and the same deck the
  plain list makes (an UNSELECTED column holding a sentinel changes nothing); walked with each
  program's own pager, page k paints page k's items on both; each program's PRINT gives sheet k page
  k's items between the program's two marking strips with ONE source line — the program's, typed
  here — and the sentinel on no sheet; each program's PowerPoint slide k and LODESTAR's PDF page k
  hold page k's items; and the deck oracle finds no fault in the deck. C1's twin runs the same two
  decks in an UNCLASSIFIED session on both programs: every printed sheet's two strips read the
  UNCLASSIFIED sentence, never the CUI one. Both judge decks of two or more slides; at K = 1
  LODESTAR prints by a code path of its own (the studio's slide box, ``.ls-print-zone``,
  ``printPages``' ``if (!P)`` branch) and Polaris² builds its one sheet through the same
  sheets() from its first page, so C1's K = 1 test runs a list of
  ONE slide per page in a CUI session AND an UNCLASSIFIED one on both programs: the one sheet's two
  strips visible under print media and each the session's marking (never the other), ONE source
  line, the sentinel nowhere, one page object on Letter and A4 (A179 R-67; the verifier's mutant
  K1Z).
* **Every page reads in every view and theme** (C2): LODESTAR's four views and Polaris²'s four
  themes, EVERY page through the pager — the painted texts are the layout's (no painter problem),
  contrast reaches 4.5:1 where each program's own sweep (imported) reads it — LODESTAR's: every
  text and run of the slide on its ground; POLARIS²'s: the texts set INSIDE a bar (the bar-label
  and date runs, ``pps._INSIDE_INK``), NOT every slide text (an every-text POLARIS² sweep is
  BACKLOG for stage E, ~1 h; the verifier's mutant V3 shows the gap) — and each
  swimlane's band is painted in its legend chip's hue — the ``fill`` attribute AND the computed
  colour (F-2: FIXED since stage G3, a REGRESSION guard here, A178 R-58 (7)). The decks are
  witnesses that can fail: ``timeline-006`` / ``compare-068`` hold lanes of index >= 10;
  ``timeline-005``'s page 2 paints lane colours page 1 does not (A178 ATK-Pe AMEND 9).
* **LODESTAR paints every page of every deck of the population** (C4, AMEND 10): every list of
  the seeded population (Timeline and Compare, risk registers INCLUDED — LODESTAR draws them)
  that needs two or more slides, each page painted by the studio's own painter and judged by the
  page-space oracle against that page's own expectation (the deck oracle's ``_page_expect``): no
  painter problem, no fault, no text held by the backstop, no label under 5.0 pt; over each deck
  the drawn rows are the case's rows, each once. Polaris² is held the same way by
  ``test_onepager_page_space_browser.py`` (risk cases excluded there).

R-56 — a Polaris² page that draws NO slide (a window that holds nothing) prints the page itself;
at H6 its sheets 2 .. n-1 carried no CUI marking ([1, 0, …, 0, 1]; the builder's probe ``b1``,
pdftotext, LOCAL). FIXED on this branch since main 59ca3053 was merged in (PR #756, ADR-0565:
the marking in the @page margin boxes of every sheet, held by
``tests/web/test_cui_marking_every_sheet_browser.py``). The sheet census here covers the SLIDE
sheets only (A178 R-58 (1), option B; A179 R-68); nothing here is an xfail.
LODESTAR's studio with no slide prints ONE sheet that carries no
data word (pinned below as exactly that — never as "no strip": a LAW 1 fix that adds strips to it
must not go red).

The sheets are read on the print-media DOM and counted by ``page.pdf()``'s page objects — never
through poppler, which CI's browser job does not have. Counts that a font set moves are never
typed (CI's fonts differ: ``FONTCONFIG_FILE=…/fonts-ci3.conf``, A179). The only skip is the
module's browser fixture (no Python ``playwright``: the non-browser test matrix).

NUMBERS — the lead's model checks this: K and the items per page (typed, the builder's probe
``p1`` at H6; the K = 1 lists' items, probe ``probe1`` at H6), sheets == K on Letter and A4, C4's
deck and slide counts. LAW 1 — the lead's model checks this: both strips and ONE source line on
every slide sheet of both programs, in a CUI session AND an UNCLASSIFIED one (C1, its twin and
C1's K = 1 test — the one sheet of a list of ONE slide, sheets == 1 on Letter and A4); the sentinel
on no sheet; R-56 named above.
"""

from __future__ import annotations

import contextlib
import dataclasses
import datetime as dt
import json
import re
import socketserver
import sys
import threading
from collections import Counter
from collections.abc import Iterator
from dataclasses import replace
from pathlib import Path
from typing import Any

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lodestar"))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "reports"))
import test_lodestar_page_space_browser as lps
import test_lodestar_studio_browser as sb
import test_onepager_deck_exports as dx
from lodestar_probe import multipart, request

from reports import deck_oracle
from reports import deck_population as dp
from reports import page_space_oracle as oracle
from reports import page_space_painters as painters
from reports import page_space_population as pop
from schedule_forensics.ai.backend import Classification
from schedule_forensics.lodestar.server import LodestarServer, LodestarState
from schedule_forensics.reports import onepager as op
from schedule_forensics.reports import onepager_compare as oc
from schedule_forensics.web import app as web_app
from schedule_forensics.web import onepager as page_timeline
from schedule_forensics.web import onepager_actions as act
from schedule_forensics.web import onepager_compare as page_compare
from schedule_forensics.web import routes_onepager
from schedule_forensics.web.chrome import _cui_marking
from schedule_forensics.web.htmlkit import CUI_MARKING, UNCLASSIFIED_MARKING
from schedule_forensics.web.lodestar_shell import marking as ls_marking
from schedule_forensics.web.state import SessionState
from web import test_onepager_deck_browser as pj
from web import test_onepager_page_space_browser as pps
from web.browser_chrome import chrome_kwargs
from web.onepager_twin import twin_xlsx

#: The ONE clock both programs run on.
CLOCK = dt.date(2027, 9, 1)
FORBIDDEN = frozenset({*range(8797, 8814), 47931})
#: The decks, typed (NUMBERS): K, the items on each page, and each program's source line (Ps's
#: words: the file names, the count, the clock's day) — the builder's probe ``p1`` at H6.
DECKS = {
    "timeline-006-many-lanes": (
        2,
        [36, 33],
        "Source: list-006.xlsx · 69 items · generated 2027-09-01 by ",
    ),
    "compare-068-many-lanes+long-lanes": (
        3,
        # lead note: was [35, 30, 32]: LODESTAR 2.9 orders by finish and packs its rows anew, so
        # the pages are cut at other rows; the same 97 rows, each once
        [36, 32, 29],
        "Prior: prior-068.xlsx · Current: current-068.xlsx · 97 rows · moves in calendar days ·"
        " generated 2027-09-01 by ",
    ),
}
#: C1's K = 1 cases (NUMBERS): a list that needs ONE slide, its item count and each program's
#: source line (the probe ``probe1`` at H6: ``/api/state``'s ``source``, the deck seam's one page).
#: At K = 1 neither program builds a deck: LODESTAR prints the studio's one slide box (the
#: ``.ls-print-zone``, ``printPages``' ``if (!P)`` branch), Polaris² one sheet of its sheets().
ONE_SLIDE = {
    "timeline-253-typical+full-span+links": (
        7,
        "Source: list-253.xlsx · 7 items · generated 2027-09-01 by ",
    ),
    "compare-309-one-word+edge+links+reordered": (
        4,
        "Prior: prior-309.xlsx · Current: current-309.xlsx · 4 rows · moves in calendar days ·"
        " generated 2027-09-01 by ",
    ),
}
#: C2's decks: lanes of index >= 10 (the first two), and a page 2 with lane colours page 1 lacks.
SWEPT = (*DECKS, "timeline-005-dense+long-tasks")
VIEWS = ("dark", "bright", "contrast", "console")
THEMES = ("console", "daylight", "apollo", "jarvis")
TEMPLATE = (*page_timeline.TEMPLATE_HEADER, "Owner")


@pytest.fixture(scope="module")
def browser() -> Iterator[Any]:
    pytest.importorskip("playwright", reason="playwright not installed (runtime stays stdlib-only)")
    from playwright.sync_api import sync_playwright

    pw = sync_playwright().start()
    b = pw.chromium.launch(**chrome_kwargs())
    yield b
    b.close()
    pw.stop()


@pytest.fixture
def frozen(monkeypatch: pytest.MonkeyPatch) -> None:
    """Polaris²'s One-Pager routes on :data:`CLOCK` (the data date stays the session's)."""
    monkeypatch.setattr(
        routes_onepager, "_onepager_dates", lambda st: (st.onepager_today or CLOCK, CLOCK)
    )


# ── one session, both programs ───────────────────────────────────────────────────────────────


def _case(ident: str) -> pop.Case:
    return next(c for c in (*pop.timeline_cases(), *pop.compare_cases()) if c.ident == ident)


def _book(rows: Any, owner: str) -> bytes:
    """The rows in the product's template columns PLUS an ``Owner`` column holding ``owner`` on
    every row — a column no door selects (an Excel list has no field selection)."""
    out: list[tuple[object, ...]] = [TEMPLATE]
    for uid, lane, name, start, finish, done in rows:
        cell = {
            "swimlanename": lane,
            "uniqueid": uid,
            "task": name,
            "start": f"{start.month}/{start.day}/{start.year}",
            "finish": f"{finish.month}/{finish.day}/{finish.year}",
            "complete": done,
            "owner": owner,
        }
        out.append(tuple(cell[pop._squash(h)] for h in TEMPLATE))
    return twin_xlsx(out)


def _polaris_state(
    case: pop.Case, owner: str = pop.SENTINEL, unclassified: bool = False
) -> SessionState:
    """Polaris²'s session after the upload's own action took the case's list(s); ``unclassified``
    sets the operator's UNCLASSIFIED classification (the default session is CUI)."""
    st = SessionState()
    if unclassified:
        st.ai_config = dataclasses.replace(st.ai_config, classification=Classification.UNCLASSIFIED)
    st.onepager_today = case.today
    if case.kind == "timeline":
        act.load_list(st, case.files[0], _book(case.rows, owner), max_bytes=pop.MB)
        assert st.onepager is not None and not st.onepager_is_error, st.onepager_msg
    else:
        act.load_compare(st, "prior", case.files[0], _book(case.prior, owner), max_bytes=pop.MB)
        act.load_compare(st, "current", case.files[1], _book(case.rows, owner), max_bytes=pop.MB)
        assert not st.onepager_compare_is_error, st.onepager_compare_msg
    return st


def _upload(port: int, path: str, name: str, data: bytes, **fields: str) -> None:
    body, ctype = multipart(fields, name, data)
    got = request(port, "POST", path, body=body, headers=[("Content-Type", ctype)])
    assert got.status == 303, (path, name, got.status)


@contextlib.contextmanager
def _lodestar(
    case: pop.Case,
    patch: dict[str, tuple[str, str]] | None = None,
    owner: str = pop.SENTINEL,
    unclassified: bool = False,
) -> Iterator[LodestarServer]:
    """A live LODESTAR on a free port the operator's programs do not hold (re-bound until it is),
    its clock :data:`CLOCK`, the case's list(s) UPLOADED by its routes. ``patch`` rewrites a
    served asset IN MEMORY (``name -> (old, new)``); ``unclassified`` starts the session
    UNCLASSIFIED (``LodestarState.unclassified``)."""
    held: list[LodestarServer] = []
    srv = LodestarServer(
        0, LodestarState(onepager_today=case.today, unclassified=unclassified), CLOCK
    )
    while srv.server_port in FORBIDDEN:  # pragma: no cover - the kernel's pick, rarely there
        held.append(srv)
        srv = LodestarServer(
            0, LodestarState(onepager_today=case.today, unclassified=unclassified), CLOCK
        )
    for other in held:  # pragma: no cover
        other.server_close()
    for name, (old, new) in (patch or {}).items():
        data, ct = srv.assets[name]
        assert old.encode() in data, f"the mutation's anchor moved in {name}: {old!r}"
        srv.assets[name] = (data.replace(old.encode(), new.encode()), ct)
    thread = threading.Thread(target=srv.serve_forever, kwargs={"poll_interval": 0.05}, daemon=True)
    thread.start()
    try:
        port = srv.server_port
        if case.kind == "timeline":
            _upload(port, "/onepager/upload", case.files[0], _book(case.rows, owner))
        else:
            for slot, name, rows in (
                ("prior", case.files[0], case.prior),
                ("current", case.files[1], case.rows),
            ):
                _upload(port, "/onepager-compare/upload", name, _book(rows, owner), slot=slot)
        yield srv
    finally:
        socketserver.BaseServer.shutdown(srv)
        srv.server_close()
        thread.join(timeout=10)


def _studio(
    browser: Any, srv: LodestarServer, case: pop.Case, view: str = "dark", deck: bool = True
) -> tuple[Any, list[str]]:
    """The studio on the case's page in ``view``, faces loaded: its pager standing (a deck), or —
    ``deck=False``, a list of ONE slide, which has no pager — the slide painted."""
    ctx = browser.new_context(viewport={"width": 1500, "height": 950}, reduced_motion="reduce")
    ctx.add_init_script(
        f"try {{ localStorage.setItem('lodestar-view', '{view}');"
        " sessionStorage.setItem('lodestar-tour-seen', '1'); } catch (e) {}"
    )
    page = ctx.new_page()
    errors: list[str] = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    path = "/onepager" if case.kind == "timeline" else "/onepager-compare"
    page.goto(f"http://127.0.0.1:{srv.server_port}{path}")
    if deck:
        page.wait_for_selector("#lsPager")
    else:
        page.wait_for_selector("#lsSlide svg")
        assert page.evaluate(
            "() => document.getElementById('lsPager') === null || "
            "document.getElementById('lsPager').hidden"
        )
    assert page.evaluate(lps._LOAD_FACES, list(lps._FACES)) == [], "a slide face did not load"
    return page, errors


def _keys(layout: dict[str, Any]) -> list[str]:
    return [str(it["key"]) for it in layout["items"] if it.get("key")]


_LS_KEYS = "() => [...document.querySelectorAll('#lsSlide [data-key]')].map(g => g.dataset.key)"


def _ls_next(page: Any, k: int, total: int) -> None:
    """LODESTAR's pager to slide ``k + 1`` (0-based ``k``), by its own Next button."""
    page.click("#lsPageNext")
    page.wait_for_function(
        "(t) => document.getElementById('lsPageOf').textContent === t",
        arg=f"Slide {k + 1} of {total}",
    )
    page.evaluate(
        "() => document.fonts.ready.then(() => new Promise(r => requestAnimationFrame(r)))"
    )


#: LODESTAR's sheets as the print shows them (read under print media).
_LS_SHEETS = """() => {
  const seen = (e) => getComputedStyle(e).visibility === 'visible'
    && getComputedStyle(e).display !== 'none' && e.getClientRects().length > 0;
  return [...document.querySelectorAll('#lsPrintPages .ls-print-page')].map(s => ({
    kids: [...s.children].map(c => c.classList.contains('ls-print-mark') ? 'mark'
      : c.classList.contains('ls-print-host') ? 'slide'
      : c.classList.contains('ls-print-source') ? 'source' : c.tagName),
    marks: [...s.querySelectorAll('.ls-print-mark')].map(m => [seen(m), m.textContent.trim()]),
    sources: [...s.querySelectorAll('.ls-print-source')].map(m => [seen(m), m.textContent]),
    keys: [...s.querySelectorAll('[data-key]')].map(g => g.dataset.key),
    slide: !!s.querySelector('svg') && seen(s.querySelector('svg')),
  }));
}"""
_LS_SHEET_TEXT = (
    "() => { const a = document.getElementById('lsPrintPages');"
    " return a ? [a.outerHTML, a.textContent] : null; }"
)
_OP_SHEET_TEXT = (
    "() => { const a = document.querySelector('.op-print-pages');"
    " return a ? [a.outerHTML, a.textContent] : null; }"
)
#: Every spelling a sentinel could take in a page's markup or text.
SPELLINGS = (pop.SENTINEL, pop.ESCAPED_SENTINEL, "S1&lt;b&gt;&amp;\"'", "S1&lt;b&gt;&amp;&quot;'")


def _sentinel_in(found: list[str] | None) -> list[str]:
    assert found is not None, "no sheets were built"
    return [s for s in SPELLINGS for text in found if s in text]


def _pptx_keys(data: bytes) -> list[list[str]]:
    """Each slide's items' keys, from their alt text (the record's ``LODESTAR item:`` JSON)."""
    out = []
    for slide in dx._slides(data):
        keys = []
        for _n, descr, _t in dx._shapes(slide):
            if descr.startswith("LODESTAR item: "):
                got = json.loads(descr[len("LODESTAR item: ") :])
                if got.get("kind") == "item" and got.get("key"):
                    keys.append(str(got["key"]))
        out.append(keys)
    return out


def _names(layout: dict[str, Any]) -> Counter[str]:
    return Counter(str(it["name"]) for it in layout["items"] if it.get("kind") != "risk")


# ── C1: both programs paint every page of one deck alike ─────────────────────────────────────


@pytest.mark.parametrize("ident", list(DECKS), ids=["timeline", "compare"])
def test_both_programs_paint_every_page_of_one_deck_alike(
    browser: Any, frozen: None, ident: str
) -> None:
    """ONE list (a sentinel in its UNSELECTED ``Owner`` column), both programs at once, one
    clock. The deck: equal on both and to the plain list's; K and the items per page typed.
    Screen: each program's pager paints page k's items, k = 1..K. Print: each program's K
    sheets — sheet k page k's items, both strips the session's marking, ONE source line the
    program's — and the sentinel on no sheet; K PDF pages on Letter and A4. Exports: each
    program's PowerPoint slide k and LODESTAR's PDF page k draw page k's items. The deck oracle:
    no fault."""
    case = _case(ident)
    k, per_page, line = DECKS[ident]
    pol = _polaris_state(case)
    seam = (
        page_timeline.onepager_deck
        if case.kind == "timeline"
        else page_compare.onepager_compare_deck
    )
    plain = pop.session(case)
    plain.onepager_today = case.today
    plain_deck = seam(plain, case.today, CLOCK)
    assert plain_deck is not None
    to_json = op.deck_json if case.kind == "timeline" else oc.compare_deck_json
    want = json.loads(json.dumps(to_json(plain_deck)))
    p, path = pj._where(case.kind)
    stem = path.lstrip("/")
    with pj._serve(web_app.create_app(pol)) as base, _lodestar(case) as srv:
        port = srv.server_port
        state = json.loads(
            request(
                port,
                "GET",
                f"/api/state?page={'timeline' if case.kind == 'timeline' else 'compare'}",
            ).body
        )
        lod_pptx = request(port, "GET", f"/export/pptx/{stem}").body
        lod_pdf = request(port, "GET", f"/export/pdf/{stem}").body
        pol_pptx = request(int(base.rsplit(":", 1)[1]), "GET", f"/export/pptx/{stem}").body
        # ── LODESTAR: the pager, then the print ──
        page, ls_errors = _studio(browser, srv, case)
        pages = list(page.evaluate("() => LSStudio.state().pages"))
        ls_painted = [page.evaluate(_LS_KEYS)]
        for n in range(1, len(pages)):
            _ls_next(page, n, len(pages))
            ls_painted.append(page.evaluate(_LS_KEYS))
        page.evaluate(
            "() => { dispatchEvent(new Event('beforeprint'));"
            " dispatchEvent(new Event('beforeprint')); }"
        )
        page.emulate_media(media="print")
        ls_sheets = page.evaluate(_LS_SHEETS)
        ls_text = page.evaluate(_LS_SHEET_TEXT)
        page.emulate_media(media="null")
        ls_paper = {fmt: sb._pdf_pages(page, fmt) for fmt in ("Letter", "A4")}
        page.evaluate("() => dispatchEvent(new Event('afterprint'))")
        page.context.close()
        # ── Polaris²: the pager, then the print ──
        ppage, op_errors = pj._open(browser, base + path)
        blob = ppage.evaluate(f"() => JSON.parse(document.getElementById('{p}Pages').textContent)")
        op_painted = [ppage.evaluate(pj._KEYS, p)]
        for n in range(1, len(blob["pages"])):
            ppage.click(f"#{p}PageNext")
            assert pj._label(ppage, p) == f"Slide {n + 1} of {len(blob['pages'])}"
            op_painted.append(ppage.evaluate(pj._KEYS, p))
        pj._print_starts(ppage)
        op_sheets = pj._sheets(ppage)  # each judged as the paper shows it (Pj's ``_on_paper``)
        op_text = ppage.evaluate(_OP_SHEET_TEXT)
        pj._print_ends(ppage)
        op_paper = {fmt: pj._pdf_sheets(ppage.pdf(format=fmt)) for fmt in ("Letter", "A4")}
        pj._close(ppage)
    assert ls_errors == [] and op_errors == []
    # the deck: the same on both programs, and the plain list's (the Owner column moved nothing)
    # (compared as values: a page's JSON.parse reads 7.0 as 7)
    assert blob == want, ident
    assert pages == want["pages"], ident
    assert pages == state["pages"]
    assert len(pages) == k and [len(one["items"]) for one in pages] == per_page, ident
    keys = [_keys(one) for one in pages]
    # the screens: page k painted on each program, k = 1..K
    assert ls_painted == keys and op_painted == keys, ident
    # the prints (LAW 1): K sheets, each page k's items, both strips, ONE source line
    assert len(ls_sheets) == k and len(op_sheets) == k
    for n in range(k):
        one = ls_sheets[n]
        assert one["kids"] == ["mark", "slide", "source", "mark"], (n, one["kids"])
        assert one["marks"] == [[True, CUI_MARKING], [True, CUI_MARKING]], (n, one["marks"])
        assert one["sources"] == [[True, line + "Marco"]], (n, one["sources"])
        assert one["keys"] == keys[n] and one["slide"], n
        sheet = op_sheets[n]
        assert sheet["order"] == ["mark", "slide", "source", "mark"], (n, sheet["order"])
        assert [s[1] for s in sheet["strips"]] == [CUI_MARKING, CUI_MARKING], n
        assert sheet["source"] == [[line + "POLARIS²", True, 0]], (n, sheet["source"])
        assert sheet["keys"] == keys[n], n
    assert _sentinel_in(ls_text) == [] and _sentinel_in(op_text) == []
    assert ls_paper == {"Letter": k, "A4": k}
    assert {fmt: len(found) for fmt, found in op_paper.items()} == {"Letter": k, "A4": k}
    # the exports: slide k / PDF page k draw page k's items
    # (a Compare row may be written twice — its PRIOR ghost and its CURRENT shape — each
    # carrying the row's key: the keys are compared as a set per slide)
    assert [set(x) for x in _pptx_keys(lod_pptx)] == [set(x) for x in keys]
    assert [set(x) for x in _pptx_keys(pol_pptx)] == [set(x) for x in keys]
    pdf_pages = dx._pdf_pages(lod_pdf)
    assert len(pdf_pages) == k
    labelled = [
        Counter(n[len("Label: ") :] for n, _t in blocks if n.startswith("Label: "))
        for blocks in pdf_pages
    ]
    assert labelled == [_names(one) for one in pages]  # each drawn item's label, once
    # the deck oracle
    dc = dp.DeckCase(case.ident, case.kind, "population", case=case)
    expect = dp.deck_expect(dc, dp.session(dc), dp.old_layout(dc))
    assert deck_oracle.judge(blob, expect) == [], ident


@pytest.mark.parametrize("ident", list(DECKS), ids=["timeline", "compare"])
def test_both_programs_print_an_unclassified_deck_with_the_unclassified_marking(
    browser: Any, frozen: None, ident: str
) -> None:
    """C1's twin for the OTHER marking (LAW 1): the same deck in an UNCLASSIFIED session on BOTH
    programs (LODESTAR's ``LodestarState.unclassified``; Polaris²'s ``ai_config.classification``).
    Every printed sheet carries BOTH strips and each reads the program's own UNCLASSIFIED
    marking — never the CUI sentence — with ONE source line, K sheets, the sentinel on none. C1
    judges a CUI session only, so a studio that printed the CUI marking whatever the session
    asserts would pass it (the verifier's mutant V1)."""
    case = _case(ident)
    k, per_page, line = DECKS[ident]
    pol = _polaris_state(case, unclassified=True)
    want_pol = _cui_marking(pol)[1]
    want_ls = ls_marking(True)[1]
    # the two programs' derivations agree with each other and are NOT the CUI sentence
    assert want_pol == want_ls == UNCLASSIFIED_MARKING != CUI_MARKING
    path = pj._where(case.kind)[1]
    with pj._serve(web_app.create_app(pol)) as base, _lodestar(case, unclassified=True) as srv:
        page, ls_errors = _studio(browser, srv, case)
        pages = list(page.evaluate("() => LSStudio.state().pages"))
        assert len(pages) == k and [len(one["items"]) for one in pages] == per_page, ident
        page.evaluate(
            "() => { dispatchEvent(new Event('beforeprint'));"
            " dispatchEvent(new Event('beforeprint')); }"
        )
        page.emulate_media(media="print")
        ls_sheets = page.evaluate(_LS_SHEETS)
        ls_text = page.evaluate(_LS_SHEET_TEXT)
        page.emulate_media(media="null")
        page.evaluate("() => dispatchEvent(new Event('afterprint'))")
        page.context.close()
        ppage, op_errors = pj._open(browser, base + path)
        pj._print_starts(ppage)
        op_sheets = pj._sheets(ppage)
        op_text = ppage.evaluate(_OP_SHEET_TEXT)
        pj._print_ends(ppage)
        pj._close(ppage)
    assert ls_errors == [] and op_errors == []
    assert len(ls_sheets) == k and len(op_sheets) == k, ident
    keys = [_keys(one) for one in pages]
    assert [x["keys"] for x in ls_sheets] == keys, ident
    for n in range(k):
        one = ls_sheets[n]
        assert one["kids"] == ["mark", "slide", "source", "mark"], (n, one["kids"])
        assert one["marks"] == [[True, want_ls], [True, want_ls]], (n, one["marks"])
        assert one["sources"] == [[True, line + "Marco"]], (n, one["sources"])
        sheet = op_sheets[n]
        assert sheet["order"] == ["mark", "slide", "source", "mark"], (n, sheet["order"])
        assert [s[1] for s in sheet["strips"]] == [want_pol, want_pol], (n, sheet["strips"])
        assert sheet["keys"] == keys[n], n
        assert sheet["source"] == [[line + "POLARIS²", True, 0]], (n, sheet["source"])
    assert _sentinel_in(ls_text) == [] and _sentinel_in(op_text) == []


#: LODESTAR's ONE printed sheet (K = 1): the studio's slide box as the print shows it, read under
#: print media — each child of the zone with its kind and whether it is visible, both strips'
#: text, the source line(s), the slide's keys, and how many deck sheets exist (none: K = 1 builds
#: no ``#lsPrintPages``).
_LS_ZONE = """() => {
  const seen = (e) => getComputedStyle(e).visibility === 'visible'
    && getComputedStyle(e).display !== 'none' && e.getClientRects().length > 0;
  const zones = [...document.querySelectorAll('.ls-print-zone')];
  const z = zones[0];
  return {
    zones: zones.length,
    deck: document.querySelectorAll('#lsPrintPages .ls-print-page').length,
    kids: [...z.children].map(c => [c.classList.contains('ls-print-mark') ? 'mark'
      : c.id === 'lsSlide' ? 'slide' : c.classList.contains('ls-print-source') ? 'source'
      : c.tagName, seen(c)]),
    marks: [...z.querySelectorAll('.ls-print-mark')].map(m => [seen(m), m.textContent.trim()]),
    sources: [...z.querySelectorAll('.ls-print-source')].map(m => [seen(m), m.textContent]),
    keys: [...z.querySelectorAll('[data-key]')].map(g => g.dataset.key),
    slide: !!z.querySelector('svg') && seen(z.querySelector('svg')),
    all: z.textContent,
  };
}"""


@pytest.mark.parametrize("unclassified", [False, True], ids=["cui", "unclassified"])
@pytest.mark.parametrize("ident", list(ONE_SLIDE), ids=["timeline", "compare"])
def test_both_programs_print_a_one_slide_list_with_the_sessions_marking(
    browser: Any, frozen: None, ident: str, unclassified: bool
) -> None:
    """C1 at K = 1 (LAW 1; A179 R-67): a list that needs ONE slide, in a CUI session AND an
    UNCLASSIFIED one, on BOTH programs. At K = 1 LODESTAR prints by a code path of its own — the
    studio's slide box (the ``.ls-print-zone``: ``printPages``' ``if (!P)`` branch, no deck
    sheets); Polaris² builds its one sheet through the same sheets() from its first page — so C1
    and its twin, which judge K >= 2 decks, do not hold
    it (the verifier's mutant K1Z: the K = 1 branch writes the CUI sentence into the zone's two
    strips). The one sheet: both strips visible under print media and each the session's marking
    — never the OTHER one — ONE source line (the typed route line), the page's items between
    them, the sentinel nowhere, and ONE page object on Letter and on A4; after the print the
    zone's line is gone."""
    case = _case(ident)
    n_items, line = ONE_SLIDE[ident]
    pol = _polaris_state(case, unclassified=unclassified)
    typed = UNCLASSIFIED_MARKING if unclassified else CUI_MARKING
    other = CUI_MARKING if unclassified else UNCLASSIFIED_MARKING
    assert typed != other  # the two markings are two sentences
    assert _cui_marking(pol)[1] == ls_marking(unclassified)[1] == typed
    plain = pop.session(case)
    plain.onepager_today = case.today
    seam = (
        page_timeline.onepager_deck
        if case.kind == "timeline"
        else page_compare.onepager_compare_deck
    )
    plain_deck = seam(plain, case.today, CLOCK)
    assert plain_deck is not None and len(plain_deck.pages) == 1  # K = 1, as typed
    to_json = op.deck_json if case.kind == "timeline" else oc.compare_deck_json
    keys = _keys(json.loads(json.dumps(to_json(plain_deck)))["pages"][0])
    assert keys and len(plain_deck.pages[0].items) == n_items, ident
    path = pj._where(case.kind)[1]
    with (
        pj._serve(web_app.create_app(pol)) as base,
        _lodestar(case, unclassified=unclassified) as srv,
    ):
        page, ls_errors = _studio(browser, srv, case, deck=False)
        page.evaluate(
            "() => { dispatchEvent(new Event('beforeprint'));"
            " dispatchEvent(new Event('beforeprint')); }"
        )
        page.emulate_media(media="print")
        zone = page.evaluate(_LS_ZONE)
        page.emulate_media(media="null")
        ls_paper = {fmt: sb._pdf_pages(page, fmt) for fmt in ("Letter", "A4")}
        page.evaluate("() => dispatchEvent(new Event('afterprint'))")
        ls_after = page.evaluate("() => document.querySelectorAll('.ls-print-source').length")
        page.context.close()
        ppage, op_errors = pj._open(browser, base + path)
        pj._print_starts(ppage)
        op_sheets = pj._sheets(ppage)
        op_text = ppage.evaluate(_OP_SHEET_TEXT)
        pj._print_ends(ppage)
        op_paper = {fmt: pj._pdf_sheets(ppage.pdf(format=fmt)) for fmt in ("Letter", "A4")}
        pj._close(ppage)
    assert ls_errors == [] and op_errors == []
    # LODESTAR's one sheet: the zone, no deck sheets
    assert zone["zones"] == 1 and zone["deck"] == 0, (zone["zones"], zone["deck"])
    shown = [kind for kind, seen in zone["kids"] if seen]
    assert shown == ["mark", "slide", "source", "mark"], zone["kids"]
    assert zone["marks"] == [[True, typed], [True, typed]], zone["marks"]
    assert other not in zone["all"], "the other marking is on the sheet"
    assert zone["sources"] == [[True, line + "Marco"]], zone["sources"]
    assert zone["keys"] == keys and zone["slide"], ident
    assert pop.SENTINEL not in zone["all"] and pop.ESCAPED_SENTINEL not in zone["all"]
    assert ls_paper == {"Letter": 1, "A4": 1}, ls_paper
    assert ls_after == 0, "the print's source line stayed after the print"
    # Polaris²'s one sheet
    assert len(op_sheets) == 1, ident
    sheet = op_sheets[0]
    assert sheet["order"] == ["mark", "slide", "source", "mark"], sheet["order"]
    assert [s[1] for s in sheet["strips"]] == [typed, typed], sheet["strips"]
    assert sheet["source"] == [[line + "POLARIS²", True, 0]], sheet["source"]
    assert sheet["keys"] == keys, ident
    assert _sentinel_in(op_text) == []
    assert {fmt: len(found) for fmt, found in op_paper.items()} == {"Letter": 1, "A4": 1}


# ── C2: every page in every view and theme ───────────────────────────────────────────────────

_LS_BANDS = r"""() => {
  const svg = document.querySelector('#lsSlide svg');
  const lanes = [...svg.querySelectorAll('g.lss-lane rect.lss-band')];
  return {bands: lanes.map(r => [r.getAttribute('fill'), getComputedStyle(r).fill]),
    chips: [...svg.querySelectorAll('g.lss-legend[data-kind="lane"]')].map(g =>
      [g.querySelector('text').textContent, g.querySelector('rect').getAttribute('fill'),
       getComputedStyle(g.querySelector('rect')).fill])};
}"""
_OP_BANDS = r"""() => {
  const svg = document.querySelector('svg.op-svg');
  return {bands: [...svg.querySelectorAll('rect.op-lane-band')].map(r =>
      [r.getAttribute('fill'), getComputedStyle(r).fill]),
    chips: [...svg.querySelectorAll('g.op-legend-item')]
      .filter(g => g.querySelector('rect.op-legend-lane'))
      .map(g => [g.querySelector('text').textContent, g.querySelector('rect').getAttribute('fill'),
                 getComputedStyle(g.querySelector('rect')).fill])};
}"""


def _f2_problems(layout: dict[str, Any], got: dict[str, Any], at: str) -> list[str]:
    """Each swimlane's band against its legend chip: the same ``fill`` attribute and the same
    computed colour (F-2)."""
    chips = {name: (attr, colour) for name, attr, colour in got["chips"]}
    out = []
    names = [ln["name"] for ln in layout["lanes"]]
    if len(got["bands"]) != len(names):
        return [f"{at}: {len(got['bands'])} bands for {len(names)} swimlanes"]
    for name, (attr, colour) in zip(names, got["bands"], strict=True):
        if chips.get(name) != (attr, colour):
            out.append(f"{at}: {name!r} band {attr} {colour} chip {chips.get(name)}")
    return out


def _sweep_lodestar(browser: Any, ident: str, view: str) -> tuple[list[str], list[set[int]], int]:
    """Every page of ``ident``'s deck in LODESTAR's ``view``: ``(problems, the lane colours each
    page paints, the deck's highest lane index)``."""
    case = _case(ident)
    problems: list[str] = []
    with _lodestar(case) as srv:
        page, errors = _studio(browser, srv, case, view)
        pages = list(page.evaluate("() => LSStudio.state().pages"))
        for n, layout in enumerate(pages):
            if n:
                _ls_next(page, n, len(pages))
            at = f"lodestar-{view} {ident} page {n + 1}"
            texts = page.evaluate(painters.SVG_TEXTS, "#lsSlide svg")
            painted = painters.dom_scene(layout, texts, painters.LODESTAR_ROLES)
            problems += [f"{at}: {x}" for x in painted.problems]
            problems += [f"{at}: contrast {x}" for x in page.evaluate(sb._SVG_SWEEP)]
            problems += _f2_problems(layout, page.evaluate(_LS_BANDS), at)
        page.context.close()
    problems += [f"lodestar-{view} {ident}: page error {e}" for e in errors]
    colours = [{ln["color"] for ln in one["lanes"]} for one in pages]
    return problems, colours, max(ln["index"] for one in pages for ln in one["lanes"])


def _sweep_polaris(browser: Any, ident: str, theme: str) -> tuple[list[str], list[set[int]], int]:
    """Every page of ``ident``'s deck in Polaris²'s ``theme`` (as :func:`_sweep_lodestar`, but
    its contrast sweep reads the texts INSIDE a bar only — ``pps._INSIDE_INK``)."""
    case = _case(ident)
    st = _polaris_state(case)
    p, path = pj._where(case.kind)
    problems: list[str] = []
    with pj._serve(web_app.create_app(st)) as base:
        page, errors = pj._open(browser, base + path, theme=theme)
        blob = page.evaluate(f"() => JSON.parse(document.getElementById('{p}Pages').textContent)")
        pages = blob["pages"]
        for n, layout in enumerate(pages):
            if n:
                page.click(f"#{p}PageNext")
                assert pj._label(page, p) == f"Slide {n + 1} of {len(pages)}"
                page.evaluate("() => document.fonts.ready")
            at = f"polaris-{theme} {ident} page {n + 1}"
            texts = page.evaluate(painters.SVG_TEXTS, "svg.op-svg")
            painted = painters.dom_scene(layout, texts, painters.POLARIS_ROLES)
            problems += [f"{at}: {x}" for x in painted.problems]
            problems += [
                f"{at}: contrast {x}"
                for x in pps._ink_problems(page.evaluate(pps._INSIDE_INK), theme)
            ]
            problems += _f2_problems(layout, page.evaluate(_OP_BANDS), at)
        pj._close(page)
    problems += [f"polaris-{theme} {ident}: page error {e}" for e in errors]
    colours = [{ln["color"] for ln in one["lanes"]} for one in pages]
    return problems, colours, max(ln["index"] for one in pages for ln in one["lanes"])


@pytest.mark.parametrize(
    "where", [f"lodestar-{v}" for v in VIEWS] + [f"polaris-{t}" for t in THEMES]
)
def test_every_page_reads_in_every_view_and_theme(browser: Any, frozen: None, where: str) -> None:
    """Each of :data:`SWEPT`'s decks, EVERY page through the program's pager, in one LODESTAR
    view or one Polaris² theme: no painter problem, contrast read by the program's own sweep —
    LODESTAR's: every text and run of the slide against its ground; Polaris²'s: only the texts
    set INSIDE a bar (``pps._INSIDE_INK``: the bar-label and date runs), not every slide text —
    each band in its chip's hue (attribute and computed colour). The
    witnesses asserted, not assumed: the first two decks hold lanes of index >= 10, and
    ``timeline-005``'s page 2 paints a lane colour its page 1 does not."""
    program, mode = where.split("-", 1)
    sweep = _sweep_lodestar if program == "lodestar" else _sweep_polaris
    problems: list[str] = []
    for ident in SWEPT:
        found, colours, top = sweep(browser, ident, mode)
        problems += found
        if ident in DECKS:
            assert top >= 10, (ident, top)
        else:
            assert len(colours) >= 2 and colours[1] - colours[0], (ident, colours)
    assert problems == [], "\n".join(problems[:20])


# ── C3 (option B): what a print with NO slide carries ────────────────────────────────────────


def test_the_studio_with_no_slide_prints_no_data_word(browser: Any) -> None:
    """LODESTAR's studio whose window holds nothing draws no slide; its print is ONE sheet that
    carries no word of the data (no task, swimlane, file name or date of the list — a date as the
    slide writes it, ``M/D/YY``) — counted by
    the PDF's page objects and read as the print-media DOM's visible text. Pinned as "no data
    word", NEVER as "no strip" (A178 R-58 (2): a LAW 1 fix that adds the strips must stay green).
    Its twin, on the same server with the window cleared: the slide's print carries the list's
    words and dates (the check can see them)."""
    case = _case("timeline-005-dense+long-tasks")
    words = {name for _uid, _lane, name, *_rest in case.rows} | {
        lane for _u, lane, *_r in case.rows
    }
    words |= {case.files[0], "list-005"}
    # the list's dates as the slide writes them: M/D/YY (a bar's label, an axis tick)
    dates = {
        f"{d.month}/{d.day}/{d.year % 100:02d}" for _u, _l, _n, *span in case.rows for d in span[:2]
    }

    def dates_in(text: str) -> list[str]:
        """The list's dates written whole in ``text`` (``2/4/27`` is not ``12/4/27``)."""
        return [d for d in sorted(dates) if re.search(rf"(?<![\d/]){re.escape(d)}(?![\d/])", text)]

    visible = (
        "() => { const out = []; const walk = (n) => { for (const c of n.childNodes) {"
        " if (c.nodeType === 3) { const e = c.parentElement; const cs = getComputedStyle(e);"
        " if (cs.display !== 'none' && cs.visibility === 'visible' && e.getClientRects().length)"
        " out.push(c.textContent); } else if (c.nodeType === 1) walk(c); } };"
        " walk(document.body); return out.join(' '); }"
    )
    with _lodestar(case) as srv:
        port = srv.server_port
        got = request(
            port,
            "POST",
            "/onepager/window",
            body=b"start=1990-01-01&end=1990-01-02",
            headers=[("Content-Type", "application/x-www-form-urlencoded")],
        )
        assert got.status == 303
        assert json.loads(request(port, "GET", "/api/state?page=timeline").body)["layout"] is None
        ctx = browser.new_context(viewport={"width": 1500, "height": 950}, reduced_motion="reduce")
        ctx.add_init_script(
            "try { sessionStorage.setItem('lodestar-tour-seen', '1'); } catch (e) {}"
        )
        page = ctx.new_page()
        page.goto(f"http://127.0.0.1:{port}/onepager")
        page.wait_for_function("() => window.LSStudio && LSStudio.state().layout === null")
        page.evaluate("() => dispatchEvent(new Event('beforeprint'))")
        page.emulate_media(media="print")
        blank = page.evaluate(visible)
        page.emulate_media(media="null")
        sheets = sb._pdf_pages(page, "Letter")
        page.evaluate("() => dispatchEvent(new Event('afterprint'))")
        # the twin: the window cleared, the slide back — its print carries the list's words
        request(
            port,
            "POST",
            "/onepager/window",
            body=b"action=clear",
            headers=[("Content-Type", "application/x-www-form-urlencoded")],
        )
        page.goto(f"http://127.0.0.1:{port}/onepager")
        page.wait_for_selector("#lsPager")
        page.evaluate("() => dispatchEvent(new Event('beforeprint'))")
        page.emulate_media(media="print")
        drawn = page.evaluate(visible)
        page.emulate_media(media="null")
        ctx.close()
    assert sheets == 1, sheets
    assert [w for w in words if w in blank] == [], "a data word on the no-slide sheet"
    assert dates_in(blank) == [], "a date of the list on the no-slide sheet"
    assert len(dates_in(drawn)) >= 10, "the twin: the slide's print shows the list's dates"
    assert len([w for w in words if w in drawn]) >= 10, "the twin: the slide's print shows the list"


# ── C4: LODESTAR's painter on every page of every deck of the population ─────────────────────


def _population_decks() -> list[tuple[pop.Case, dict[str, Any], oracle.Expect]]:
    """Every case of the population whose deck has two or more pages (risk registers included):
    ``(case, the deck as JSON, the case's own Expect)``."""
    out = []
    for case in (*pop.timeline_cases(), *pop.compare_cases()):
        st = pop.session(case)
        st.onepager_today = case.today
        if case.kind == "compare":
            deck = page_compare.onepager_compare_deck(st, case.today, CLOCK)
            blob = None if deck is None or len(deck.pages) < 2 else oc.compare_deck_json(deck)
        else:
            deck = page_timeline.onepager_deck(st, case.today, CLOCK)
            blob = None if deck is None or len(deck.pages) < 2 else op.deck_json(deck)
        if blob is not None:
            out.append((case, json.loads(json.dumps(blob)), pop.expect(case, st)))
    return out


def test_every_page_of_every_deck_of_the_population_is_painted_by_lodestar(browser: Any) -> None:
    """AMEND 10: every K >= 2 deck of the seeded population — risk registers INCLUDED — painted
    page by page by the studio's own painter (``LSSlide.paint``) in ONE page, each page judged
    by the page-space oracle against its own Expect (the deck oracle's ``_page_expect``): no
    painter problem, no fault, no text held by the backstop, no label under 5.0 pt; over each
    deck the drawn rows are the case's rows, each once. NUMBERS (the builder's probe ``p4`` at
    H6): 63 Timeline and 76 Compare decks, 304 slides (lead note: 49, 68 and 254 until 2.9)."""
    decks = _population_decks()
    count = Counter(case.kind for case, _b, _e in decks)
    assert count == {"timeline": 63, "compare": 76}, count
    faults: list[str] = []
    squeezed: list[str] = []
    texts = slides = 0
    with lps._served(browser, dt.date(2026, 11, 30)) as (srv, page):
        lps._open(srv, page, lps._case("timeline", "operator"))  # the studio, its sheet, its faces
        for case, blob, asked in decks:
            expects = pps._page_expects(case, blob, asked.title)
            for n, layout in enumerate(blob["pages"]):
                page.evaluate(lps._PAINT, layout)
                painted = lps._measure(page, layout)
                texts += len(painted.placed)
                slides += 1
                expect = replace(expects[n], title=str(layout["title"]))
                faults += [f"{case.ident} slide {n + 1}: {x}" for x in lps._report(painted, expect)]
                squeezed += [
                    f"{case.ident} slide {n + 1}: {r}:{i} {t!r}" for r, i, t in painted.squeezed
                ]
                if layout["label_pt"] < 5.0:
                    faults.append(f"{case.ident} slide {n + 1}: label {layout['label_pt']} pt")
            want = Counter((oracle._fold(lane), name) for lane, name in asked.items)
            if pps._union(blob) != want:
                faults.append(f"{case.ident}: the deck's rows are not the case's, each once")
    print(f"C4: {len(decks)} decks, {slides} slides, {texts} texts measured")
    # lead note: 254 slides of 117 decks at H6; LODESTAR 2.9's lists are taller
    assert slides == 304, slides
    assert texts > 15_000, texts
    assert faults == [], f"{len(faults)} fault(s), e.g. {faults[:5]}"
    assert squeezed == [], f"{len(squeezed)} text(s) held only by the backstop: {squeezed[:5]}"
