"""Polaris²'s two One-Pager pages SHOW THE DECK and PRINT IT (LODESTAR 2.5, stage Pj — PLAN-R G5).

Stage Pq laid the deck out on the page (``#opPages`` / ``#opcPages``: every slide of a list that
needs two or more). This module drives the scripts that show it, in Chromium, each case served by
its own ``create_app(pop.session(case))``:

* a list that fits ONE slide gets no pager and the page's DOM is what it was (a census taken on a
  second GET in a fresh context: element count and the ids, outside the slide's host);
* a list of K slides is shown one at a time: the pager stands right after the chart frame, says
  "Slide k of K" (K is the blob's ``pages.length``), paints page k's own items and links, and
  removes the server's "this page draws slide 1 of K" notice — and only when it is built;
* the keys page only where they should (A178's R-36 / R-45): never from a field, never with a
  modifier, never while the slide is zoomed wider than its frame (there the arrows pan), and
  PageUp / PageDown only from the frame, the pager or full screen;
* a logic link is picked across slides, and each slide paints its own links;
* PRINT (A178's R-44) is ONE MARKED LANDSCAPE SHEET PER SLIDE at every K, one slide included:
  both marking strips (the page's own banner, class and text, in their ink) and ONE source line
  — the exports' line, as the server wrote it on the host — on every sheet; no other page turns;
* the slide shown survives ONE post of the page's own forms and nothing else (R-45): the store
  holds one integer between the submit and the next arrival, and none after it;
* LAW 1: the marks (a task, its swimlane, the FILE's name) reach the slide and the sheet as text,
  a sentinel in an unselected column reaches neither; strips, source line and count are never
  handed to the translator.

The printed sheets are judged on the print-media DOM and on ``page.pdf()``'s page objects
(``/Type /Page``, ``/MediaBox``) — never through poppler, which CI's browser job does not have
(chromium's PDF text is font-encoded: a byte search of it finds nothing and so cannot fail).

Red first (2026-12-08, builder Pj and each fixer since): run on H5 (``7c0fed12``, a ``git
archive`` copy with this file copied in), every test below fails except EIGHT that pass there —
seven BY DESIGN: the one-slide census, ``[timeline]`` and ``[compare]`` (H5 builds no pager
either; their teeth are the builder's mutant "a pager at one slide"), the blob that does not
parse (H5 never removes the notice; its teeth are the first verifier's mutant "the notice
removed before the blob parses", red by name, and its full-screen leg is red on the build as
the fifth verify judged it), and the four ids of
:func:`test_one_slide_in_full_screen_is_drawn_as_before_the_deck` (they pin H5's own picture;
red by name on the build as the fifth verify judged it: the full-screen rule at every K); and
the test of this module's own PDF reader
(:func:`test_the_pdf_reader_takes_a_stream_by_its_length`: PDFs written by hand, no product in
it — red on the reader it replaced). The other load-bearing clauses' teeth are the mutants in
the builder's and the fixers' notes.

Added by the fixer after the first verify (2026-12-08; each seen red first — on the build as the
verifier judged it, or under the verifier's named mutant in a scratch copy — and green after): a
source line at the server's name cap prints whole on ONE sheet per slide (the slide yields the
height); the paper itself is judged (:func:`_on_paper`, :func:`_pdf_paints`: sheets that print
blank are no sheets); full screen on WIDE screens (the arrows page); each of the four modifiers
with each key that pages; every OTHER form and arrival shows slide 1; the one-slide census
leaves the chart frame's tip out by name; the keys test waits for the page's own scroll to end.

Added by the fixer after the second verify (2026-12-08; each seen GREEN under a named mutant
first — the verifier's three, and one of the fixer's own for the one-slide case, in a scratch
copy — and red by name after): PageUp / PageDown page FROM INSIDE THE CHART FRAME (the focus
put on a toolbar button), forth and back, zoomed too; a key is TAKEN only when it changes the
slide — every arrow and page key these tests press without a modifier is read by a late
listener (:func:`_taken`), and at a dead end the page scrolls; at ONE slide no key is taken at
all; and the strips and the source line are read ACROSS the sheet as well as down it
(:func:`_on_paper`, on every sheet of every print test, and at the name cap on an A5-wide and
a Legal-wide page too).

Added by the fixer after the third verify (2026-12-08; each seen red first — on the build as
the verifier judged it, or under a named mutant in a scratch copy — and green after): the
test's own PDF reader takes a content stream by its ``/Length`` (:func:`_pdf_stream`; a pattern
lost a stream's last byte when it was 0x0d, and a print test went red by the calendar), held by
a test of the reader on PDFs written by hand; the key is removed on every arrival on the
COMPARE page as on the Timeline — a window that holds nothing, a window that leaves one slide,
a list cleared; the sheets are read under SCREEN media after ``beforeprint`` (built off-screen
and laid out, never ``display:none``: :func:`_print_starts`), every text of a sheet's slide
ends inside it (:func:`_on_paper`) and the sheet of the slide shown holds as many texts to their
cells as the screen; and the pager's buttons carry their hint.

Added by the fixer after the fourth verify (2026-12-08; the second independent verify found the
same; each seen GREEN under a named mutant in a scratch copy first, and red by name after): a
kept index past the deck lands on the LAST slide on BOTH pages at every distance past it — one
past, an even multiple (where a modulo lands on slide 1) and far past — and the Timeline's
one-shot test seeds the even indexes 2 and 4 too; and the arrows' zoom rule is held for EACH
arrow where it could page: zoomed on slide 2, neither ← nor → is taken, the slide stays and ←
pans it back.

Changed by the fixer after the fifth verify (2026-12-08; the second independent verify's
PRODUCT defect: the full-screen rule reached a list of ONE slide, whose screen must not change):
the host gives up its cap in full screen ON A DECK only; a list of one slide, and a deck whose
blob does not parse (no pager), are drawn in full screen as they were before stage Pj — the
one-slide test is re-pinned BY NAME to that picture (renamed: it stood "inside its frame" only
under the rule it no longer meets), seen red on the build as the verifier judged it and green
after; the blob test gains the same full-screen leg.

Added after CI's browser job (A178's R-57, 2026-12-08; seen red first on CI's font set without
the painters' re-fit, both pages, and green with it): a slide the translator rewrites keeps its
texts inside the svg on screen
(:func:`test_a_translated_slide_keeps_its_texts_inside_it_on_screen`).

The only skip is the suite's own module gate (no Python ``playwright``: the non-browser test
matrix); CI's browser job installs it and fails on any skip.
"""

from __future__ import annotations

import contextlib
import datetime as dt
import hashlib
import html
import itertools
import json
import re
import socket
import threading
import time
import urllib.request
import zlib
from collections.abc import Iterator
from pathlib import Path
from typing import Any

import pytest

from reports import page_space_population as pop
from schedule_forensics.ai import AIConfig, Classification
from schedule_forensics.web import onepager_actions
from schedule_forensics.web.app import SessionState, create_app
from schedule_forensics.web.chrome import _cui_marking
from web.browser_chrome import chrome_kwargs
from web.onepager_twin import twin_xlsx
from web.test_print_guard_non_chromium_browser import (
    _FORCE_UNLAYERED,
    NOT_CHROMIUM,
    NOTICE,
    _banner_text,
    _force_removed,
    _guard_faults,
    _lifted,
    _no_layer,
    _rewriter,
)

#: The cases, by the population's own names, and the K each needs (``test_onepager_deck_page``'s).
TIMELINE_K1 = "timeline-008-full-span+links"
COMPARE_K1 = "compare-039-one-word+links+renames"
TIMELINE_K2 = "timeline-005-dense+long-tasks"  # 64 + 46 of 110
COMPARE_K3 = "compare-068-many-lanes+long-lanes"  # 36 + 32 + 29 of 97
TIMELINE_LINKS = "timeline-017-capacity+links"  # K 2, a link on slide 1 and one across slides
TIMELINE_LATER = "timeline-014-many-lanes+long-lanes+links"  # K 2, its one drawn link on slide 2
#: The server's notice a pager makes false (Pq's constant, typed here).
DECK_NOTE = (
    "This page draws slide 1 of {k}. ⤓ POWERPOINT holds all {k} slides, and ▦ DATA lists every "
    "item."
)
#: The pager's two glyphs — the LODESTAR studio's own (A178's R-52).
LEFT, RIGHT = "\u2039", "\u203a"
THEMES = ("console", "daylight", "apollo", "jarvis")
TODAY = dt.date(2027, 5, 1)
HEAD6 = ("Swimlane Name", "Unique ID", "Task", "Start", "Finish", "Complete")
#: The five marks in a TASK and its SWIMLANE (with a ``</script>``: the pages blob is a script),
#: and in a FILE's name (no slash: the server keeps a name's last path segment).
MARKS = 'Area & "Team" </script><b>\'s'
FILE_MARKS = 'Area & "Team" <b>\'s.xlsx'
#: :data:`MARKS` with each mark replaced by a letter: the control's swimlane and task (the same
#: lengths and word breaks, so the control is the same deck).
PLAIN = "Area n xTeamx xxscriptxxbxxs"
#: The one-slide page's census at H5, with H5's scripts: ``(elements outside the slide's host,
#: sha256 of the page's sorted ids)`` — printed by this test on the H5 copy (2026-12-08).
#: 2026-12-09, ADR-0566 (main's print guard, merged in): +2 elements, the ids unchanged — the
#: ``printguard.js`` ``<script>`` in the head and the ``.sf-print-guard`` ``<div>`` in the body,
#: neither with an id. Measured on the merged tree: the census without those two is H5's
#: (627 / 977, the same hashes), with them 629 / 979. (In Chromium ``printguard.js`` also sets
#: the class ``sf-print-marks`` on ``<html>`` — an attribute, not an element: not counted.)
H_CENSUS = {
    "timeline": (629, "67b71b47dd59300b45c631d669dc6628be01ab891cb4540bd2cce851fb986273"),
    "compare": (979, "a2694cc0e0c66e61ae17d3846ab41e8cb07d89b8ce37b2886a41706d5945d07d"),
}

_KEYS = (
    "(p) => [...document.querySelectorAll('#' + p + 'Host [data-key]')]"
    ".map(g => g.getAttribute('data-key'))"
)
_ITEMS = (
    "(p) => document.querySelectorAll('#' + p + 'Host .op-item, #' + p + 'Host .opc-item').length"
)
_SUB = (
    "(p) => [...document.querySelectorAll('#' + p + 'Host text.op-sub')]"
    ".map(t => t.textContent).join(' ')"
)
_STORE = "() => JSON.stringify(Object.entries(sessionStorage))"
#: One svg text as the painter left it: ``[the cell it was held to (its ``textLength``) or null,
#: its own length — measured with the hold lifted for that instant and then put back, its
#: content]``. The content is what :func:`_covered` decides the text's face from.
_FIT_JS = """(t) => { const cell = t.getAttribute('textLength');
    t.removeAttribute('textLength'); const natural = t.getComputedTextLength();
    if (cell !== null) t.setAttribute('textLength', cell);
    return [cell === null ? null : parseFloat(cell), natural, t.textContent]; }"""
#: Every sheet as built: its children in order, its strips, its source lines, its slide — and
#: ``paper``: what the PRINT shows of it (read under print media). For the sheet, each of its
#: children and its slide's svg: the computed ``visibility``, whether it and every ancestor is
#: displayed, the product of their opacities, and its laid-out box; the page's own width and
#: height; the strips' ink and ground beside the page's own banners'; whether the line is cut
#: DOWN the sheet (``line``) — and ``across``: for each strip and the line, in the sheet's order,
#: its ``scrollWidth`` and ``clientWidth``, its computed ``overflow-x``, and the left and right
#: edges of its TEXT (a Range over its contents) beside its own box's — and ``texts``: for the
#: slide's svg, ``[its texts that have a box, how many of them end outside the svg's box, the
#: farthest any ends outside it, px]``. ``held``: each of the slide's texts, in order, as
#: :data:`_FIT_JS` reads it (held to its cell or not, its own length, and its content).
_SHEETS = """() => {
  const part = (e) => { const r = e.getBoundingClientRect(); let shown = true, opacity = 1;
    for (let n = e; n && n.nodeType === 1; n = n.parentElement) {
      const c = getComputedStyle(n);
      if (c.display === 'none') shown = false;
      opacity *= parseFloat(c.opacity);
    }
    return [getComputedStyle(e).visibility, shown, opacity, r.left, r.top, r.right, r.bottom]; };
  const ink = (e) => [getComputedStyle(e).color, getComputedStyle(e).backgroundColor];
  const across = (e) => { const all = document.createRange(); all.selectNodeContents(e);
    const t = all.getBoundingClientRect(), b = e.getBoundingClientRect();
    return [e.classList.contains('op-print-source') ? 'source' : 'mark', e.scrollWidth,
            e.clientWidth, getComputedStyle(e).overflowX, t.left, t.right, b.left, b.right]; };
  return [...document.querySelectorAll('.op-print-pages .op-print-page')].map(s => ({
    order: [...s.children].map(c => c.classList.contains('op-print-mark') ? 'mark'
      : c.classList.contains('op-print-host') ? 'slide'
      : c.classList.contains('op-print-source') ? 'source' : c.tagName),
    strips: [...s.querySelectorAll('.op-print-mark')].map(x =>
      [x.className, x.textContent, getComputedStyle(x).printColorAdjust,
       x.hasAttribute('data-no-i18n')]),
    source: [...s.querySelectorAll('.op-print-source')].map(x =>
      [x.textContent, x.hasAttribute('data-no-i18n'), x.children.length]),
    keys: [...s.querySelectorAll('[data-key]')].map(g => g.getAttribute('data-key')),
    items: s.querySelectorAll('.op-item, .opc-item').length,
    links: s.querySelectorAll('.op-link').length,
    sub: [...s.querySelectorAll('text.op-sub')].map(t => t.textContent).join(' '),
    framed: s.querySelectorAll('.chart-host, .cf-frame, .cf-bar').length,
    breaks: [getComputedStyle(s).breakAfter, getComputedStyle(s).breakInside],
    paper: {
      page: [document.documentElement.clientWidth, innerHeight],
      sheet: part(s), parts: [...s.children].map(part),
      svgs: [...s.querySelectorAll('.op-print-host svg')].map(part),
      fit: [...s.querySelectorAll('.op-print-host svg')].map(g =>
        [g.viewBox.baseVal.width, g.viewBox.baseVal.height,
         g.getAttribute('preserveAspectRatio')]),
      inks: [...s.querySelectorAll('.op-print-mark')].map(ink),
      banners: [...document.querySelectorAll('.cui-banner:not(.op-print-mark)')].map(ink),
      line: [...s.querySelectorAll('.op-print-source')].map(x =>
        [x.scrollHeight, x.clientHeight, getComputedStyle(x).overflowY]),
      across: [...s.querySelectorAll('.op-print-mark, .op-print-source')].map(across),
      texts: [...s.querySelectorAll('.op-print-host svg')].map(g => {
        const b = g.getBoundingClientRect();
        const t = [...g.querySelectorAll('text')].map(x => x.getBoundingClientRect())
          .filter(r => r.width > 0);
        return [t.length, t.filter(r => r.left < b.left - 0.5 || r.right > b.right + 0.5).length,
                Math.max(...t.map(r => Math.max(b.left - r.left, r.right - b.right)))];
      }),
    },
    held: [...s.querySelectorAll('.op-print-host svg text')].map(__FIT__),
  }));
}""".replace("__FIT__", _FIT_JS)
#: Each text of the slide on SCREEN, in order, as :data:`_FIT_JS` reads it.
_HELD = "(p) => [...document.querySelectorAll('#' + p + 'Host svg text')].map(" + _FIT_JS + ")"
#: How far, as a share of its cell, a text's own length may sit from that cell and still be read
#: as "at it". The face is measured at the size it is RENDERED, and a text whose length is
#: within this of its cell is held or not by the scale it is drawn at: on CI's fonts the same
#: title (a 930-unit cell) measures 929.94 on the screen (scale 1.225) and 928.53 on the 960-px
#: off-screen sheet (0.998) — 0.15 %. Beyond it, the painter's decision is not rounding.
_HAIR = 0.005


#: The code points the slide's face (Calibri, which resolves to Carlito or to Liberation Sans) has
#: NO glyph for: the CJK / ideograph blocks and the full-width forms. The browser draws them with a
#: system fallback face it picks by itself — never a ``FontFace`` object, so
#: ``document.fonts.ready`` does not wait for it, and the face (hence the text's length) can
#: change between the painter's fit and a later read.
_UNCOVERED = ((0x2E80, 0x9FFF), (0xF900, 0xFAFF), (0xFF00, 0xFFEF))


def _covered(content: str) -> bool:
    """Whether the slide's face covers every glyph of ``content`` (no code point in
    :data:`_UNCOVERED`): only then is the text's length the painter's to decide on, and the
    test's to read back."""
    return not any(lo <= ord(c) <= hi for c in content for lo, hi in _UNCOVERED)


def _held_to_its_cell(texts: list[list[Any]], cells: list[float | None], at: object) -> None:
    """One slide's texts judged by THEIR OWN lengths (:data:`_FIT_JS`'s ``[cell, length,
    content]``): a slide that is laid out measures every text above 0 (one not laid out —
    ``display:none`` — measures nothing and is held to nothing); a text the painter held is held
    to a cell it really overruns (its length is not inside that cell by more than the hair); and
    a text the painter did not hold is not past ITS cell by more than the hair. ``cells``: the
    cell the layout gave each text where one is known (a held text's own ``textLength``, or the
    one the same text was held to elsewhere) — a text left unheld has no cell of its own to be
    judged against, so the one it was held to on the other side is what it is.

    R-60: those two held sub-checks apply ONLY to a text whose glyphs the slide's face covers
    (:func:`_covered`). A text with ideographs or full-width forms is drawn by a system fallback
    face the browser picks, which :data:`_UNCOVERED` explains: on CI's Chrome 159 the title of
    the full-width name-cap ids was held to its 930-unit cell by the painter's fit (at
    ``beforeprint``) and measured 879.3 when read later, 5.4 % inside it — the face had changed
    between the fit and the read, and nothing can say which length the painter saw. Such a text
    keeps "length > 0" here and the ``_on_paper`` check that it ends inside the slide (nothing is
    cut; on paper a title so held can be stretched to its cell, cosmetic, recorded for stage F).
    The latin ids exempt nothing, so a painter that holds every text is still caught there."""
    for i, ((own, natural, content), cell) in enumerate(zip(texts, cells, strict=True)):
        assert natural > 0, (at, i, "not laid out", natural)
        if not _covered(content):
            continue
        if own is not None:
            assert natural > own * (1 - _HAIR), (at, i, "held inside its cell", natural, own)
        if own is None and cell is not None:
            assert natural <= cell * (1 + _HAIR), (at, i, "unheld past its cell", natural, cell)


def _held_alike(sheet: list[list[Any]], screen: list[list[Any]], at: object) -> None:
    """The sheet's painter held its texts as its own lengths demand (fix-v1-r3's D3: a sheet is
    laid out, never ``display:none``, so the painter MEASURES its texts — one not laid out
    measures nothing and is held to nothing). R-59: each side is judged against ITS OWN
    rendering, never against the other's — on CI's fonts the screen and the off-screen sheet
    resolve the full-width glyphs to different fallback faces, so the same title is wider than
    its cell on one and 6.5 % inside it on the other, and neither is wrong. Per text, on the
    sheet and on the screen: its own length above 0; held only when its length is not inside its
    cell by more than :data:`_HAIR`, left unheld only when it is not past its cell by more than
    that (a text at its cell may honestly go either way); and a text held on both sides is held
    to the SAME cell (the cell is the layout's, in the svg's own units, whatever scale it is
    drawn at). R-60: the two held sub-checks apply to the texts the slide's face covers only —
    see :func:`_held_to_its_cell`; the count, the length above 0 and the equality of the two
    cells stay for EVERY text."""
    assert len(sheet) == len(screen), (at, "texts", len(sheet), len(screen))
    cells: list[float | None] = []
    for i, (mine, theirs) in enumerate(zip(sheet, screen, strict=True)):
        if mine[0] is not None and theirs[0] is not None:
            assert mine[0] == theirs[0], (at, i, "held to two cells", mine[0], theirs[0])
        cells.append(mine[0] if mine[0] is not None else theirs[0])
    _held_to_its_cell(sheet, cells, (at, "sheet"))
    _held_to_its_cell(screen, cells, (at, "screen"))


#: What the print would show: the body's children that are not ``display:none``.
_SHOWN = (
    "() => [...document.body.children].filter(e => getComputedStyle(e).display !== 'none')"
    ".map(e => e.id || e.tagName)"
)


# ── serving and opening ───────────────────────────────────────────────────────────────────────


def _case(ident: str) -> pop.Case:
    return next(c for c in (*pop.timeline_cases(), *pop.compare_cases()) if c.ident == ident)


def _session(ident: str) -> tuple[pop.Case, SessionState]:
    """The case's session — through the product's own intake — its data date the case's own."""
    case = _case(ident)
    st = pop.session(case)
    st.onepager_today = case.today
    return case, st


def _where(kind: str) -> tuple[str, str]:
    """``(the ids' prefix, the page's path)``."""
    return ("op", "/onepager") if kind == "timeline" else ("opc", "/onepager-compare")


@contextlib.contextmanager
def _serve(app: Any) -> Iterator[str]:
    import uvicorn

    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        port = int(s.getsockname()[1])
    server = uvicorn.Server(uvicorn.Config(app, host="127.0.0.1", port=port, log_level="error"))
    thread = threading.Thread(target=server.run, daemon=True)
    thread.start()
    for _ in range(150):
        if server.started:
            break
        time.sleep(0.1)
    try:
        yield f"http://127.0.0.1:{port}"
    finally:
        server.should_exit = True
        thread.join(timeout=10)


@pytest.fixture(scope="module")
def browser() -> Iterator[Any]:
    pytest.importorskip("playwright", reason="playwright not installed (runtime stays stdlib-only)")
    from playwright.sync_api import sync_playwright

    pw = sync_playwright().start()
    b = pw.chromium.launch(**chrome_kwargs())
    yield b
    b.close()
    pw.stop()


def _get(url: str) -> str:
    """The page AS SERVED: the response's own bytes (never the DOM a script has touched)."""
    with urllib.request.urlopen(url, timeout=30) as r:  # the test's own loopback server
        return str(r.read().decode("utf-8"))


def _served_source(served: str, p: str) -> str | None:
    """The host's ``data-source`` as the server wrote it (``None``: the host carries none)."""
    host = re.search(rf"<div id={p}Host [^>]*>", served)
    assert host is not None
    found = re.search(r' data-source="([^"]*)"', host.group(0))
    return None if found is None else html.unescape(found.group(1))


def _open(
    browser: Any,
    url: str,
    *,
    theme: str | None = None,
    init: str | None = None,
    size: tuple[int, int] = (1500, 950),
) -> tuple[Any, list[str]]:
    """A fresh context's page on ``url`` and its page errors (no pointer is ever moved here)."""
    context = browser.new_context(viewport={"width": size[0], "height": size[1]})
    page = context.new_page()
    if theme is not None:
        page.add_init_script(
            f"try {{ localStorage.setItem('sf-theme', '{theme}'); }} catch (e) {{}}"
        )
    if init is not None:
        page.add_init_script(init)
    errors: list[str] = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.goto(url)
    _painted(page)
    return page, errors


def _painted(page: Any) -> None:
    page.wait_for_selector("svg.op-svg")
    page.evaluate(
        "() => document.fonts.ready.then(() => new Promise(r => requestAnimationFrame(() =>"
        " requestAnimationFrame(() => r(true)))))"
    )


def _close(page: Any) -> None:
    page.context.close()


def _deck(page: Any, p: str) -> list[dict[str, Any]]:
    """Every slide's layout as the page was served it: the pages blob, or the one slide."""
    found = page.evaluate(
        "(p) => { const all = document.getElementById(p + 'Pages');"
        " return all ? JSON.parse(all.textContent).pages"
        " : [JSON.parse(document.getElementById(p + 'Data').textContent)]; }",
        p,
    )
    return [dict(one) for one in found]


def _keys(layout: dict[str, Any]) -> list[str]:
    return [str(it["key"]) for it in layout["items"] if it.get("key")]


def _label(page: Any, p: str) -> str:
    return str(page.inner_text(f"#{p}PageOf"))


def _shows(page: Any, p: str, pages: list[dict[str, Any]], k: int) -> None:
    """The host paints slide ``k`` (from 1) of ``pages``: the count says so, the painted keys
    are that page's in its order, as many items as it has, and its subtitle's own mark."""
    total = len(pages)
    assert _label(page, p) == f"Slide {k} of {total}"
    one = pages[k - 1]
    assert page.evaluate(_KEYS, p) == _keys(one), (k, "keys")
    assert page.evaluate(_ITEMS, p) == len(one["items"]), (k, "items")
    assert page.evaluate(_SUB, p).endswith(f"slide {k} of {total}"), (k, "subtitle")
    assert one["subtitle"].endswith(f"slide {k} of {total}")


def _pdf_sheets(data: bytes) -> list[tuple[float, float]]:
    """Each sheet of a ``page.pdf()`` as ``(width, height)`` in points: one ``/MediaBox`` per
    page object, and as many page objects (``/Type /Page``) as boxes."""
    count = len(re.findall(rb"/Type\s*/Page[^s]", data))
    boxes = [
        tuple(float(v) for v in box.split())
        for box in re.findall(rb"/MediaBox\s*\[([^\]]*)\]", data)
    ]
    assert count == len(boxes) >= 1, (count, boxes)
    return [(b[2] - b[0], b[3] - b[1]) for b in boxes]


def _pdf_stream(data: bytes, objects: dict[int, bytes], number: int) -> bytes:
    """The DATA of stream object ``number`` of a PDF, inflated when it is ``/FlateDecode``: taken
    from the file's own bytes by the stream's own ``/Length`` (a direct integer, or an indirect
    one resolved), and the ``endstream`` asserted right after it.

    NEVER BY A PATTERN OVER THE DATA. A deflate stream holds any byte; its last is the low byte
    of its checksum, so about one stream in 256 ends in 0x0d — and a pattern that ends the data
    at ``\\r?\\nendstream`` gives that byte to the end-of-line and leaves ``zlib`` a stream one
    byte short (the third verify of stage Pj: a print test went red by the CALENDAR, the line's
    "generated <date>" making each day's streams other bytes). The stream is read from ``data``
    itself, not from the ``N 0 obj … endobj`` cut, so no byte of it can end its object early."""
    head = re.search(rb"(?<!\d)%d 0 obj\s*<<(.*?)>>\s*stream(?:\r\n|\n)" % number, data, re.S)
    assert head is not None, ("no stream object", number)
    length = re.search(rb"/Length\s+(\d+)(?:\s+(\d+)\s+R\b)?", head.group(1))
    assert length is not None, ("a stream with no /Length", number)
    size = int(length.group(1))
    if length.group(2) is not None:  # /Length N 0 R: the integer object it names
        size = int(objects[int(length.group(1))].strip())
    raw = data[head.end() : head.end() + size]
    short = ("the stream is not /Length long", number, size)
    assert len(raw) == size and re.match(
        rb"(?:\r\n|\r|\n)?endstream\b", data[head.end() + size :]
    ), short
    if b"/FlateDecode" not in head.group(1) or not raw:
        return raw
    inflate = zlib.decompressobj()  # (``zlib.decompress`` would let a byte too many pass)
    drawn = inflate.decompress(raw)
    assert inflate.eof and not inflate.unused_data, short
    return drawn


def _pdf_paints(data: bytes) -> list[int]:
    """How much each sheet of a ``page.pdf()`` PAINTS, in page order: the count of text-showing
    and path-painting operators in the page's own content stream (inflated, read by its
    ``/Length``: :func:`_pdf_stream`). A sheet that prints blank has none. This reads the paper
    itself and needs no PDF tool: the operators are plain in the stream even though the text
    they show is font-encoded."""
    objects = {
        int(found.group(1)): found.group(2)
        for found in re.finditer(rb"(\d+) 0 obj\b(.*?)\bendobj", data, re.S)
    }
    tree = [body for body in objects.values() if re.search(rb"/Type\s*/Pages\b", body)]
    assert len(tree) == 1, len(tree)
    kids = re.search(rb"/Kids\s*\[([^\]]*)\]", tree[0])
    assert kids is not None
    paints: list[int] = []
    for ref in re.findall(rb"(\d+) 0 R", kids.group(1)):
        sheet = objects[int(ref)]
        assert re.search(rb"/Type\s*/Page[^s]", sheet), "the page tree is not flat"
        contents = re.search(rb"/Contents\s*(\d+) 0 R", sheet)
        assert contents is not None
        drawn = _pdf_stream(data, objects, int(contents.group(1)))
        paints.append(len(re.findall(rb"(?<![\w/])(?:Tj|TJ|f\*?|F|B\*?|b\*?|S|s)(?![\w*])", drawn)))
    return paints


def _on_paper(sheet: dict[str, Any], at: object) -> None:
    """WHAT THE PRINT SHOWS of one sheet (``_SHEETS``' ``paper``, read under print media): the
    sheet, each of its children — strip, slide, line, strip — and the slide's svg are VISIBLE
    (computed ``visibility``; displayed, they and every ancestor; opacity 1) and LAID OUT: a
    real box inside the page's width and inside the sheet, the children in order down it and
    none over another, the svg inside its slide's box and scaled whole into it (a ``viewBox``,
    never sliced). The sheet is no taller than the page. The strips print in the page's own
    banner's ink on its ground (at least 4.5:1), and the line is not cut — DOWN the sheet (its
    ``scrollHeight``) nor ACROSS it: each strip and the line holds its text inside its own box
    (``scrollWidth`` no more than ``clientWidth``, ``overflow-x`` visible — nothing clipped or
    scrolled away — and the text's own left and right edges, a Range's box, inside the box) and
    inside the PAGE's width. A name that ran off the paper's right edge is a name not printed.
    And no text of the sheet's SLIDE ends outside the slide's own svg box (the painter held each
    to its cell: it measured them on a sheet that was laid out)."""
    paper = sheet["paper"]
    wide, tall = paper["page"]
    top, bottom = paper["sheet"][4], paper["sheet"][6]
    assert len(paper["svgs"]) == 1 and len(paper["parts"]) == len(sheet["order"]), at
    named = [
        ("sheet", paper["sheet"]),
        *zip(sheet["order"], paper["parts"], strict=True),
        ("svg", paper["svgs"][0]),
    ]
    for name, (visibility, shown, opacity, x0, y0, x1, y1) in named:
        assert (visibility, shown, opacity) == ("visible", True, 1), (at, name, visibility, shown)
        assert x1 - x0 > 1 and y1 - y0 > 1, (at, name, "no box", x0, y0, x1, y1)
        assert x0 >= -0.5 and x1 <= wide + 0.5, (at, name, "outside the page's width", x0, x1)
        assert top - 0.5 <= y0 and y1 <= bottom + 0.5, (at, name, "outside its sheet", y0, y1)
    assert bottom - top <= tall + 0.5, (at, "a sheet taller than the page", bottom - top, tall)
    for (above, a), (below, b) in itertools.pairwise(named[1:-1]):
        assert b[4] >= a[6] - 0.5, (at, below, "lies over", above, b[4], a[6])
    slide = paper["parts"][sheet["order"].index("slide")]
    svg = paper["svgs"][0]
    assert slide[4] - 0.5 <= svg[4] and svg[6] <= slide[6] + 0.5, (at, "the svg leaves its slide")
    (box_w, box_h, aspect) = paper["fit"][0]
    assert box_w > 0 and box_h > 0 and (aspect is None or "meet" in aspect), (at, paper["fit"])
    # every text of the slide ends inside the slide (a text the painter could not measure is
    # not held to its cell, runs past the svg's edge and is cut there)
    texts, outside, worst = paper["texts"][0]
    assert texts > 0 and outside == 0, (at, "texts run off the slide", outside, "of", texts, worst)
    assert len(paper["banners"]) == 2 and paper["inks"] == paper["banners"], (at, paper["inks"])
    for colour, ground in paper["inks"]:
        ink = [float(v) for v in re.findall(r"[\d.]+", colour)][:3]
        under = [float(v) for v in re.findall(r"[\d.]+", ground)]
        assert len(under) == 3, (at, "a strip with no ground of its own", ground)
        assert _contrast(ink, under) >= 4.5, (at, colour, ground)
    for scrolls, holds, overflow in paper["line"]:
        assert scrolls <= holds and overflow == "visible", (at, "the line is cut", scrolls, holds)
    # ACROSS the sheet: every strip and the line, in the sheet's own order
    assert [row[0] for row in paper["across"]] == [n for n in sheet["order"] if n != "slide"], at
    for name, scrolls, holds, overflow, text0, text1, box0, box1 in paper["across"]:
        cut = (at, name, "is cut across the sheet", scrolls, holds, overflow)
        assert scrolls <= holds and overflow == "visible", cut
        assert text1 - text0 > 1, (at, name, "holds no text", text0, text1)
        assert box0 - 0.5 <= text0 and text1 <= box1 + 0.5, (
            at,
            name,
            "its text leaves its box",
            (text0, text1),
            (box0, box1),
        )
        assert text0 >= -0.5 and text1 <= wide + 0.5, (
            at,
            name,
            "its text runs off the page's width",
            (text0, text1),
            wide,
        )


def _sheets(page: Any) -> list[dict[str, Any]]:
    """Every sheet as built (``_SHEETS``), each one judged as the paper shows it."""
    found = [dict(sheet) for sheet in page.evaluate(_SHEETS)]
    for at, sheet in enumerate(found):
        _on_paper(sheet, at)
    return found


#: The sheets as the SCREEN holds them (read before any print media): for the sheets' box, each
#: sheet and each sheet's svg, ``[visibility, displayed — it and every ancestor, left, top, right,
#: bottom]``, and the window's width.
_OFF_SCREEN = """() => {
  const part = (e) => { const r = e.getBoundingClientRect(); let shown = true;
    for (let n = e; n && n.nodeType === 1; n = n.parentElement)
      if (getComputedStyle(n).display === 'none') shown = false;
    return [getComputedStyle(e).visibility, shown, r.left, r.top, r.right, r.bottom]; };
  return {
    boxes: [...document.querySelectorAll('.op-print-pages')].map(part),
    sheets: [...document.querySelectorAll('.op-print-pages .op-print-page')].map(part),
    svgs: [...document.querySelectorAll('.op-print-pages .op-print-host svg')].map(part),
  };
}"""


def _print_starts(page: Any) -> None:
    """What the browser does before it prints, twice (a builder that stacked sheets would show),
    under print media.

    BEFORE THE PRINT MEDIA, the sheets as the SCREEN holds them (A178's R-49 F4 / C7): BUILT
    OFF-SCREEN AND LAID OUT, never ``display:none`` (a sheet that is not displayed measures
    nothing, and the painter holds no text to its cell). Their box is displayed, hidden
    (``visibility``: no eye and no screen reader meets it), 10 in (960 px) wide, and wholly LEFT
    of the window; each sheet and each sheet's svg is displayed, has a box, and lies left of the
    window too."""
    page.evaluate("() => { for (const _ of [1, 2]) dispatchEvent(new Event('beforeprint')); }")
    assert page.evaluate("() => matchMedia('print').matches") is False
    screen = page.evaluate(_OFF_SCREEN)
    assert len(screen["boxes"]) == 1, screen["boxes"]
    visibility, shown, x0, y0, x1, y1 = screen["boxes"][0]
    assert (visibility, shown) == ("hidden", True), screen["boxes"]
    assert abs((x1 - x0) - 960) <= 1 and y1 - y0 > 1 and x1 <= 0, (
        "not laid out off-screen",
        x0,
        x1,
    )
    assert screen["sheets"] and len(screen["svgs"]) == len(screen["sheets"]), screen
    for name in ("sheets", "svgs"):
        for one in screen[name]:
            _, shown, x0, y0, x1, y1 = one
            assert shown is True and x1 - x0 > 1 and y1 - y0 > 1 and x1 <= 0, (name, one)
    page.emulate_media(media="print")
    assert page.evaluate("() => matchMedia('print').matches") is True


def _print_ends(page: Any) -> None:
    """After the print: the media override is REMOVED (``media="null"`` — ``None`` changes
    nothing in Python Playwright, and ``"screen"`` would make ``page.pdf()`` print the screen)."""
    page.evaluate("() => dispatchEvent(new Event('afterprint'))")
    page.emulate_media(media="null")
    assert page.evaluate("() => matchMedia('print').matches") is False


# ── the test's own PDF reader ─────────────────────────────────────────────────────────────────


def _hand_pdf(packed: bytes, *, eol: bytes, indirect: bool, length: int | None = None) -> bytes:
    """A one-sheet PDF written by hand around the deflated content ``packed``: a catalog, a page
    tree, one page and its content stream — ``/Length`` direct, or (``indirect``) an integer
    object of its own; ``eol`` the end-of-line after ``stream`` and before ``endstream``."""
    size = len(packed) if length is None else length
    said = b"/Length 5 0 R" if indirect else b"/Length %d" % size
    parts = [
        b"%PDF-1.4\n",
        b"1 0 obj\n<</Type /Catalog /Pages 2 0 R>>\nendobj\n",
        b"2 0 obj\n<</Type /Pages /Kids [3 0 R] /Count 1>>\nendobj\n",
        b"3 0 obj\n<</Type /Page /Parent 2 0 R /MediaBox [0 0 792 612] /Contents 4 0 R>>\nendobj\n",
        b"4 0 obj\n<</Filter /FlateDecode " + said + b">> stream" + eol + packed + eol,
        b"endstream\nendobj\n",
    ]
    if indirect:
        parts.append(b"5 0 obj\n%d\nendobj\n" % size)
    return b"".join(parts) + b"%%EOF\n"


def test_the_pdf_reader_takes_a_stream_by_its_length() -> None:
    """THE INSTRUMENT (:func:`_pdf_paints`), on PDFs written by hand — no browser. A deflate
    stream's last byte is its checksum's low byte, ANY byte: here one whose last byte is 0x0d
    (the carriage return a ``\\r?\\nendstream`` pattern takes for the end-of-line) and one whose
    last byte is a line feed. Each is read whole — two painting operators, ``Tj`` and ``S`` — with
    ``/Length`` direct and indirect, after a LF and after a CR LF. A ``/Length`` one byte short or
    one byte long is refused (an ``AssertionError``), never read as the stream."""
    found: dict[int, bytes] = {}
    for n in range(20000):
        packed = zlib.compress(b"BT /F1 12 Tf (" + b"x" * (n % 97) + b"%d) Tj ET 0 0 m 9 9 l S" % n)
        found.setdefault(packed[-1], packed)
        if 0x0D in found and 0x0A in found:
            break
    for last in (0x0D, 0x0A):
        packed = found[last]
        assert packed[-1] == last
        for eol, indirect in itertools.product((b"\n", b"\r\n"), (False, True)):
            at = (hex(last), eol, indirect)
            assert _pdf_paints(_hand_pdf(packed, eol=eol, indirect=indirect)) == [2], at
            for wrong in (len(packed) - 1, len(packed) + 1):
                with pytest.raises(AssertionError):
                    _pdf_paints(_hand_pdf(packed, eol=eol, indirect=indirect, length=wrong))


# ── one slide: no pager, the old DOM ──────────────────────────────────────────────────────────

#: The page's elements outside the slide's host — WITHOUT the chart frame's call-out
#: (``.cf-tip``), by name: chartframe.js makes that one ``div`` on the FIRST ``mousemove`` the
#: document sees, and a browser can deliver one that no test asked for (seen on about 2 loads in
#: 100 here). It is the hover's own furniture, on every page of the program since before H5, and
#: says nothing of a pager — a census that counted it read 978 for 977 now and then.
_CENSUS = """(p) => {
  const host = document.getElementById(p + 'Host');
  const outside = [...document.querySelectorAll('*')]
    .filter(e => (e === host || !host.contains(e)) && !e.matches('.cf-tip'));
  return [outside.length, outside.filter(e => e.id).map(e => e.id).sort().join('\\n')];
}"""


@pytest.mark.parametrize("ident", [TIMELINE_K1, COMPARE_K1], ids=["timeline", "compare"])
def test_one_slide_has_no_pager_and_the_old_dom(browser: Any, ident: str) -> None:
    """K = 1: nothing on SCREEN changes — no pager, no sheets, and the page's elements and ids
    outside the slide's host are H5's (:data:`H_CENSUS`). The census is taken on a SECOND GET in
    a fresh context: the first GET shows the one-shot "Loaded…" notice.

    THE CHART FRAME'S TIP IS NOT PART OF IT (:data:`_CENSUS` leaves ``.cf-tip`` out by name).
    The test moves no pointer before the census, but that is not enough: the frame makes its
    one call-out ``div`` on the first ``mousemove`` the document sees, and the browser now and
    then delivers one of its own. So the claim is proved both ways here: the census is read,
    THEN the pointer is moved on purpose (onto the marking strip, which carries no call-out
    text) until the tip stands, and the census is read again — the same count, the same ids."""
    case, st = _session(ident)
    p, path = _where(case.kind)
    with _serve(create_app(st)) as base:
        first = _get(base + path)
        assert f"<script id={p}Pages" not in first and f"id={p}DeckNote" not in first
        page, errors = _open(browser, base + path)
        assert len(_deck(page, p)) == 1
        count, ids = page.evaluate(_CENSUS, p)
        found = page.evaluate(
            "() => document.querySelectorAll('.op-pager, .op-pager-btn, .op-pager-of,"
            " .op-print-pages, .op-print-page').length"
        )
        paged = page.evaluate("() => document.body.classList.contains('op-paged')")
        store = page.evaluate(_STORE)
        strip = page.locator(".cui-banner").first.bounding_box()
        page.mouse.move(strip["x"] + strip["width"] / 2, strip["y"] + strip["height"] / 2)
        page.wait_for_function("() => document.querySelectorAll('.cf-tip').length === 1")
        tip = page.evaluate(
            "() => { const t = document.querySelector('.cf-tip');"
            " return [t.parentElement === document.body, t.id, t.textContent,"
            " getComputedStyle(t).display]; }"
        )
        with_tip = page.evaluate(_CENSUS, p)
        _close(page)
    assert errors == []
    assert found == 0 and paged is False and store == "[]"
    assert (count, hashlib.sha256(ids.encode()).hexdigest()) == H_CENSUS[case.kind]
    assert tip == [True, "", "", "none"], tip  # the tip stands in the page, empty and hidden
    assert with_tip == [count, ids], (with_tip[0], count)


# ── K slides: the pager ───────────────────────────────────────────────────────────────────────

#: The pager as built. Each button: ``[id, tag, aria-label, glyph, type, HINT]`` — the hint the
#: pointer shows, its ``title`` or the ``data-sf-hint`` the page's tooltips.js makes of it.
_PAGER = """(p) => {
  const bar = document.getElementById(p + 'Pager');
  if (!bar) return null;
  const one = (b) => [b.id, b.tagName, b.getAttribute('aria-label'), b.textContent,
                      b.getAttribute('type'),
                      b.getAttribute('title') || b.getAttribute('data-sf-hint')];
  const of = document.getElementById(p + 'PageOf');
  return {
    after: bar.previousElementSibling.className, role: bar.getAttribute('role'),
    label: bar.getAttribute('aria-label'), noprint: bar.hasAttribute('data-noprint'),
    children: [...bar.children].map(c => c.id),
    prev: one(document.getElementById(p + 'PagePrev')),
    next: one(document.getElementById(p + 'PageNext')),
    of: [of.getAttribute('aria-live'), of.hasAttribute('data-no-i18n')],
    inside: !!bar.closest('#' + p + 'Host, .cf-frame'),
  };
}"""


@pytest.mark.parametrize(
    ("ident", "k"), [(TIMELINE_K2, 2), (COMPARE_K3, 3)], ids=["timeline", "compare"]
)
def test_the_pager_walks_the_deck(browser: Any, ident: str, k: int) -> None:
    """A deck of K slides, one at a time. NUMBERS: K is the blob's ``pages.length`` (2 / 3 —
    typed), the count reads "Slide k of K", and slide k painted is ``pages[k - 1]`` (its keys in
    order, its item count — a Compare page's keyless rows included — its subtitle's mark). Each
    button says what it does to the ear (``aria-label``) and under the pointer (its hint). The
    server's notice is in the response and gone once the pager stands. K AGREES WITH THE PAGE'S
    OWN WORDS: the Timeline's headline says "on K slides"; the Compare headline carries no slide
    count (A178's R-27), so there it is the read-me's "one slide of the K"."""
    case, st = _session(ident)
    p, path = _where(case.kind)
    with _serve(create_app(st)) as base:
        served = _get(base + path)
        page, errors = _open(browser, base + path)
        pages = _deck(page, p)
        assert len(pages) == k
        bar = page.evaluate(_PAGER, p)
        assert bar == {
            "after": "cf-frame",
            "role": "group",
            "label": "Slides",
            "noprint": True,
            "children": [f"{p}PagePrev", f"{p}PageOf", f"{p}PageNext"],
            "prev": [f"{p}PagePrev", "BUTTON", "Previous slide", LEFT, "button", "Previous slide"],
            "next": [f"{p}PageNext", "BUTTON", "Next slide", RIGHT, "button", "Next slide"],
            "of": ["polite", True],
            "inside": False,
        }
        # the notice the pager makes false: served, then removed
        assert html.escape(DECK_NOTE.format(k=k), quote=False) in served
        assert f"id={p}DeckNote" in served
        assert page.evaluate("(p) => !!document.getElementById(p + 'DeckNote')", p) is False
        assert DECK_NOTE.format(k=k) not in page.inner_text("body")
        for at in range(1, k + 1):  # forward, slide by slide
            _shows(page, p, pages, at)
            assert page.is_disabled(f"#{p}PagePrev") is (at == 1)
            assert page.is_disabled(f"#{p}PageNext") is (at == k)
            if at < k:
                page.click(f"#{p}PageNext")
        for at in range(k - 1, 0, -1):  # and back
            page.click(f"#{p}PagePrev")
            _shows(page, p, pages, at)
        assert page.evaluate("() => document.querySelectorAll('.cf-bar').length") == 1
        _close(page)
    assert errors == []
    # the K the page's own words say
    visible = re.sub(r"<script\b[^>]*>.*?</script>", " ", served, flags=re.S)
    said = re.findall(r" on (\d+) slides", visible)
    if case.kind == "timeline":
        assert said and {int(n) for n in said} == {k}, said
    else:
        assert said == []
    assert f"What you see is one slide of the {k}:" in visible


def test_a_deck_blob_that_does_not_parse_keeps_the_notice_and_slide_one(browser: Any) -> None:
    """The notice is removed WHEN THE PAGER IS BUILT, and only then (A178's R-33): with the
    pages blob cut to ``{`` in the response, the page paints slide 1 from ``#opData`` as it did
    before stage Pj, builds no pager and keeps the server's notice — it is true again. And with
    no pager its full screen is drawn as before stage Pj too (:func:`_drawn_as_before_the_deck`,
    on a 1920 x 1080 screen): the host keeps its cap."""
    _, st = _session(TIMELINE_K2)
    with _serve(create_app(st)) as base:
        context = browser.new_context(viewport={"width": 1920, "height": 1080})
        page = context.new_page()
        errors: list[str] = []
        page.on("pageerror", lambda e: errors.append(str(e)))

        def cut(route: Any) -> None:
            response = route.fetch()
            body = response.text()
            blob = re.compile(r'(<script id=opPages type="application/json">).*?(</script>)', re.S)
            assert blob.search(body), "the pages blob moved"
            route.fulfill(response=response, body=blob.sub(r"\1{\2", body))

        page.route(base + "/onepager", cut)
        page.goto(base + "/onepager")
        _painted(page)
        blob = page.evaluate("() => document.getElementById('opPages').textContent")
        one = page.evaluate("() => JSON.parse(document.getElementById('opData').textContent)")
        painted = page.evaluate(_KEYS, "op")
        note = page.evaluate(
            "() => { const n = document.getElementById('opDeckNote'); return n && n.textContent; }"
        )
        pagers = page.evaluate("() => document.querySelectorAll('.op-pager').length")
        _into_full_screen(page, "op", True)
        full = page.evaluate(_HOST_IN_FRAME, "op")
        context.close()
    assert blob == "{" and errors == []
    assert note == DECK_NOTE.format(k=2) and pagers == 0
    # lead note: was 58 of the 110: LODESTAR 2.9 orders by finish, so slide 1 ends at another row
    assert painted == _keys(one) and len(painted) == 64
    _drawn_as_before_the_deck(full, "a deck blob that does not parse")


# ── the keys ──────────────────────────────────────────────────────────────────────────────────


def _blur(page: Any) -> None:
    page.evaluate("() => { if (document.activeElement) document.activeElement.blur(); }")


def _scroll_left(page: Any) -> float:
    return float(page.evaluate("() => document.querySelector('.cf-scroll').scrollLeft"))


#: The page's own scroll HAS ENDED: ``scrollY`` unchanged over twelve frames AND a quarter of a
#: second. A key's scroll (PageDown) is animated — it goes on for some frames after the key, and
#: a ``scrollTo`` made while it runs does not hold (the animation carries on to its own end).
_SCROLL_ENDED = """() => new Promise(done => {
  let last = scrollY, frames = 0, since = performance.now();
  const tick = () => {
    if (scrollY !== last) { last = scrollY; frames = 0; since = performance.now(); }
    else frames += 1;
    if (frames >= 12 && performance.now() - since >= 250) done(scrollY);
    else requestAnimationFrame(tick);
  };
  requestAnimationFrame(tick);
})"""
#: The four modifiers R-36 names; each is somebody else's shortcut with an arrow or a page key
#: (Alt + ← is the browser's Back, Meta + ← / → and Control + PageDown its own too).
MODIFIERS = ("Shift", "Control", "Alt", "Meta")
#: A ``keydown`` listener added AFTER the page's own (the document's listeners run in the order
#: they were added), so it reads what the page DID with each key that reaches the document:
#: ``[key, shift, control, alt, meta, defaultPrevented]``.
_LATE_KEYS = (
    "() => { window.__keys = []; document.addEventListener('keydown', (ev) =>"
    " window.__keys.push([ev.key, ev.shiftKey, ev.ctrlKey, ev.altKey, ev.metaKey,"
    " ev.defaultPrevented])); }"
)
#: The element holding the focus: ``[its id, its aria-label, inside the chart frame, inside the
#: slide's host, inside the pager]``.
_FOCUS = (
    "(p) => { const e = document.activeElement; return [e.id, e.getAttribute('aria-label'),"
    " !!e.closest('.cf-frame'), !!e.closest('#' + p + 'Host'), !!e.closest('#' + p + 'Pager')]; }"
)


def _taken(page: Any, key: str) -> bool:
    """Press ``key`` with no modifier and say whether the page TOOK it — ``defaultPrevented`` as
    :data:`_LATE_KEYS`' listener (added first, by the caller) saw it. A key that is taken is the
    page's; a key that is not is left to the browser (a page key scrolls, an arrow pans)."""
    page.evaluate("() => { window.__keys.length = 0; }")
    page.keyboard.press(key)
    seen = [row for row in page.evaluate("() => window.__keys") if row[0] == key]
    assert [row[:5] for row in seen] == [[key, False, False, False, False]], (key, seen)
    return bool(seen[0][5])


def _scrolls_from(page: Any, start: int, key: str) -> tuple[bool, float]:
    """Put the page's own scroll at ``start`` (asserted, once it has ended), press ``key``
    (whatever holds the focus keeps it) and wait for the scroll it starts to end: ``(whether
    the page took the key, where the page's scroll then stands)``."""
    page.evaluate("(y) => scrollTo(0, y)", start)
    assert page.evaluate(_SCROLL_ENDED) == start
    taken = _taken(page, key)
    return taken, float(page.evaluate(_SCROLL_ENDED))


@pytest.mark.parametrize("ident", [TIMELINE_K2, COMPARE_K3], ids=["timeline", "compare"])
def test_the_keys_page_only_where_they_should(browser: Any, ident: str) -> None:
    """A178's R-36 / R-45, on BOTH pages (a deck of two, a deck of three): ← / → walk the deck
    from the page, end to end and no further; NOT from a field (a focused select takes the arrow
    itself), NOT with a modifier — Shift, Control, Alt or Meta, each one alone, with → on slide
    1, with ← on slide 2 and with PageDown / PageUp from the pager: the count stays, the key is
    left to the browser (not ``defaultPrevented``) and the page is still this page (Alt + ← is
    Back); NOT while the slide is zoomed wider than its frame (there the arrows pan it, as
    before — proved by the frame's own ``scrollLeft`` after one click on an EMPTY spot of it):
    → on slide 1, and on SLIDE 2 → and then ← — the key ← could page there (and → too on a
    deck of three), yet neither is taken, slide 2 stays by its painted keys and ← pans the
    slide back; zoom reset, ← and → page again;
    PageUp / PageDown scroll the page from the body, and page the deck from the pager AND FROM
    INSIDE THE CHART FRAME.

    FROM INSIDE THE CHART FRAME (R-36: "focus inside the host's frame or the pager"). What can
    hold the focus in the frame is its toolbar — four buttons (read from the page, by their
    labels), none inside the slide's host — so the focus is PUT on each in turn (focused, never
    pressed: the zoom stays 100 %, the frame out of full screen) and from EACH of the four
    PageDown shows slide 2 and PageUp slide 1; then PageDown walks the deck to its last slide
    from one button and PageUp walks it back from another, each slide judged by its painted
    keys, the focus staying where it was. And once more while the slide is zoomed wider than
    its frame: that rule is the arrows' alone (R-45) — a page key from the frame still pages.

    A KEY IS TAKEN ONLY WHEN IT CHANGES THE SLIDE (the brief's BUILD 3). Every unmodified key
    this test presses is read by a listener added after the page's own (:func:`_taken`). A key
    that pages IS taken — and a page key that pages scrolls nothing. A key that cannot change
    the slide is LEFT to the browser, at every dead end: → on the last slide and ← on the first
    (from the page, and again with the focus on a button of the pager and on one of the
    frame), PageDown on the last slide and PageUp on the first from the pager and from the
    frame — and there the page then SCROLLS, down and up, as it does for anybody else's
    page key. So is an arrow in a field, an arrow over a zoomed slide and a page key from the
    body — PageDown on slide 1 and PageUp on slide 2, slides each could leave: the page scrolls
    and the slide stays.

    THE PAGE'S OWN SCROLL IS WAITED FOR (:data:`_SCROLL_ENDED`). PageDown from the body scrolls
    the page with an animation; a ``scrollTo(0, 0)`` made while it runs does not hold, and the
    page then ends where the key was taking it. So the test waits until the scroll has ended
    before it scrolls back, asserts it IS back, and — before it reads the frame's empty spot —
    that the spot lies inside the window."""
    case, st = _session(ident)
    p, path = _where(case.kind)
    with _serve(create_app(st)) as base:
        page, errors = _open(browser, base + path)
        pages = _deck(page, p)
        k = len(pages)
        first = f"Slide 1 of {k}"
        page.evaluate(_LATE_KEYS)
        for at in range(2, k + 1):
            assert _taken(page, "ArrowRight") is True, at
            _shows(page, p, pages, at)
        assert _taken(page, "ArrowRight") is False  # no wrap: on the last slide → is not ours
        _shows(page, p, pages, k)
        for at in range(k - 1, 0, -1):
            assert _taken(page, "ArrowLeft") is True, at
            _shows(page, p, pages, at)
        assert _taken(page, "ArrowLeft") is False  # no wrap: on the first slide ← is not ours
        _shows(page, p, pages, 1)
        # a field keeps its keys
        page.focus(f"#{p}LinkFrom")
        before = page.input_value(f"#{p}LinkFrom")
        assert _taken(page, "ArrowRight") is False
        assert _label(page, p) == first
        assert page.input_value(f"#{p}LinkFrom") != before, "the select took the arrow"
        page.select_option(f"#{p}LinkFrom", "")
        page.focus(f'form[action="{path}/title"] input[name=title]')
        assert _taken(page, "ArrowRight") is False
        assert _label(page, p) == first
        _blur(page)
        # a modifier is somebody else's shortcut: each of the four, alone, with each key that
        # pages — the count stays, and the key is LEFT to the browser (the late listener).

        def chords(key: str, stays: str) -> None:
            for at, modifier in enumerate(MODIFIERS):
                page.evaluate("() => { window.__keys.length = 0; }")
                page.keyboard.press(f"{modifier}+{key}")
                page.evaluate(
                    "() => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)))"
                )
                assert page.url == base + path, (modifier, key, page.url)
                assert _label(page, p) == stays, (modifier, key)
                seen = [row for row in page.evaluate("() => window.__keys") if row[0] == key]
                held = [False, False, False, False]
                held[at] = True
                assert seen == [[key, *held, False]], (modifier, key, seen)

        def in_view(selector: str) -> int:
            """Bring ``selector`` to the middle of the window (so that a focus moving to it or
            beside it scrolls nothing) and say where the page's scroll then stands."""
            page.evaluate(
                "(s) => document.querySelector(s).scrollIntoView({block: 'center'})", selector
            )
            return int(page.evaluate(_SCROLL_ENDED))

        chords("ArrowRight", first)
        assert _taken(page, "ArrowRight") is True
        _shows(page, p, pages, 2)
        chords("ArrowLeft", f"Slide 2 of {k}")
        # PageUp from the body, on a slide it COULD leave: the page scrolls up, the slide stays
        taken, stands = _scrolls_from(page, 300, "PageUp")
        assert taken is False and stands < 300, ("PageUp from the body", taken, stands)
        _shows(page, p, pages, 2)
        assert _taken(page, "ArrowLeft") is True  # a key that pages is taken
        _shows(page, p, pages, 1)
        # PageDown from the body scrolls the page and pages nothing (from the top: focusing a
        # field below the fold has scrolled the longer page to it)
        taken, stands = _scrolls_from(page, 0, "PageDown")
        assert taken is False and stands > 0, ("PageDown from the body", taken, stands)
        assert _label(page, p) == first
        page.evaluate("() => scrollTo(0, 0)")  # the key's own scroll has ENDED ...
        assert page.evaluate(_SCROLL_ENDED) == 0  # ... so this one holds
        # ... and from the pager it pages (the focus moves off a button that switches off: on a
        # deck of two, Next on its last slide) — but never with a modifier
        page.focus(f"#{p}PageNext")
        chords("PageDown", first)
        assert page.evaluate(_FOCUS, p)[0] == f"{p}PageNext"
        start = in_view(f"#{p}Pager")  # a modifier + page key may have scrolled the page
        taken, stands = _scrolls_from(page, start, "PageDown")
        # TAKEN: the deck pages and the page does not scroll as well
        assert (taken, stands) == (True, start), ("PageDown from the pager", taken, stands, start)
        _shows(page, p, pages, 2)
        held = f"{p}PagePrev" if k == 2 else f"{p}PageNext"
        assert page.evaluate(_FOCUS, p)[0] == held
        chords("PageUp", f"Slide 2 of {k}")
        assert page.evaluate(_FOCUS, p)[0] == held
        for at in range(3, k + 1):
            assert _taken(page, "PageDown") is True, at
            _shows(page, p, pages, at)
        # THE DEAD ENDS, from the pager. On the last slide Next is switched off and Prev holds
        # the focus: PageDown changes nothing there, so it is the browser's — the page scrolls
        # down. On the first slide (Next holds the focus) PageUp is: the page scrolls up.
        assert page.evaluate(_FOCUS, p)[0] == f"{p}PagePrev"
        taken, stands = _scrolls_from(page, 0, "PageDown")
        assert taken is False and stands > 0, ("the last slide, from the pager", taken, stands)
        assert _taken(page, "ArrowRight") is False  # nor is → there, from a button
        _shows(page, p, pages, k)
        start = in_view(f"#{p}Pager")
        for at in range(k - 1, 0, -1):
            assert _taken(page, "PageUp") is True, at
            _shows(page, p, pages, at)
        assert page.evaluate(_SCROLL_ENDED) == start  # taken: the page did not scroll as well
        assert page.evaluate(_FOCUS, p)[0] == f"{p}PageNext"
        taken, stands = _scrolls_from(page, 300, "PageUp")
        assert taken is False and stands < 300, ("the first slide, from the pager", taken, stands)
        assert _taken(page, "ArrowLeft") is False  # nor is ← there, from a button
        _shows(page, p, pages, 1)
        # FROM INSIDE THE CHART FRAME: the focus PUT on a toolbar button (never pressed). From
        # EACH of the four the page keys page, forth and back; then PageDown walks the deck from
        # one button and PageUp walks it back from another; at each dead end the key is the
        # browser's and the page scrolls; the focus stays put.
        zoom_in, full_screen = "Zoom in", "Full screen"
        toolbar = page.evaluate(
            "() => [...document.querySelectorAll('.cf-frame .cf-btn')]"
            ".filter(b => !b.disabled).map(b => b.getAttribute('aria-label'))"
        )
        assert toolbar == [full_screen, "Zoom out", zoom_in, "Reset zoom"]
        for label in toolbar:  # EVERY one: in the frame, outside the host and the pager
            page.focus(f'.cf-btn[aria-label="{label}"]')
            assert page.evaluate(_FOCUS, p) == ["", label, True, False, False]
            assert _taken(page, "PageDown") is True, label
            _shows(page, p, pages, 2)
            assert _taken(page, "PageUp") is True, label
            _shows(page, p, pages, 1)
            assert page.evaluate(_FOCUS, p) == ["", label, True, False, False]
        page.focus(f'.cf-btn[aria-label="{zoom_in}"]')
        for at in range(2, k + 1):
            assert _taken(page, "PageDown") is True, at
            _shows(page, p, pages, at)
        taken, stands = _scrolls_from(page, 0, "PageDown")
        assert taken is False and stands > 0, ("the last slide, from the frame", taken, stands)
        assert _taken(page, "ArrowRight") is False  # nor is → there, from a button
        _shows(page, p, pages, k)
        assert page.evaluate(_FOCUS, p) == ["", zoom_in, True, False, False]
        page.focus(f'.cf-btn[aria-label="{full_screen}"]')
        start = in_view(f'.cf-btn[aria-label="{full_screen}"]')
        for at in range(k - 1, 0, -1):
            assert _taken(page, "PageUp") is True, at
            _shows(page, p, pages, at)
        assert page.evaluate(_SCROLL_ENDED) == start  # taken: the page did not scroll as well
        taken, stands = _scrolls_from(page, 300, "PageUp")
        assert taken is False and stands < 300, ("the first slide, from the frame", taken, stands)
        assert _taken(page, "ArrowLeft") is False  # nor is ← there, from a button
        _shows(page, p, pages, 1)
        assert page.evaluate(_FOCUS, p) == ["", full_screen, True, False, False]
        assert page.inner_text(".cf-zoom") == "100%" and page.evaluate(_FULL) is False  # unpressed
        # zoomed wider than its frame: the arrows pan, they do not page
        wider = (
            "() => { const s = document.querySelector('.cf-scroll');"
            " return s.scrollWidth > s.clientWidth + 100; }"
        )
        page.click(f'.cf-btn[aria-label="{zoom_in}"]')
        page.wait_for_function(wider)
        # ... but that rule is the arrows' alone: a page key from the frame (the click left the
        # focus on its button) still pages, forth and back, the slide zoomed all the while
        assert page.evaluate(_FOCUS, p) == ["", zoom_in, True, False, False]
        assert _taken(page, "PageDown") is True
        _shows(page, p, pages, 2)
        assert _taken(page, "PageUp") is True
        _shows(page, p, pages, 1)
        page.wait_for_function(wider)
        _blur(page)
        assert _taken(page, "ArrowRight") is False
        assert _label(page, p) == first and _scroll_left(page) == 0
        page.evaluate(  # the Compare page's frame starts below the fold
            "() => document.querySelector('.cf-scroll').scrollIntoView({block: 'center'})"
        )
        page.evaluate(_SCROLL_ENDED)
        box = page.locator(".cf-scroll").bounding_box()
        spot = [box["x"] + 6, box["y"] + 6]
        wide, tall = page.evaluate("() => [innerWidth, innerHeight]")
        assert 0 <= spot[0] < wide and 0 <= spot[1] < tall, ("the spot is off the window", spot)
        assert page.evaluate(
            "([x, y]) => { const e = document.elementFromPoint(x, y);"
            " return [e.getAttribute('class'), !!e.closest('[data-key]')]; }",
            spot,
        ) == ["op-bg", False]
        page.mouse.click(*spot)
        assert _taken(page, "ArrowRight") is False  # left to the browser: it pans the slide
        assert _taken(page, "ArrowRight") is False
        page.wait_for_function("() => document.querySelector('.cf-scroll').scrollLeft > 0")
        assert _label(page, p) == first
        assert page.input_value(f"#{p}LinkFrom") == ""  # the click picked nothing
        # ... and on SLIDE 2, still zoomed, where ← COULD page (and → too on a deck of three):
        # neither is taken, the slide stays 2 by its painted keys, and the arrows pan it — → to
        # the right, then ← back to the left
        page.click(f"#{p}PageNext")
        _shows(page, p, pages, 2)
        page.wait_for_function(wider)
        page.evaluate(
            "() => document.querySelector('.cf-scroll').scrollIntoView({block: 'center'})"
        )
        page.evaluate(_SCROLL_ENDED)
        box = page.locator(".cf-scroll").bounding_box()
        spot = [box["x"] + 6, box["y"] + 6]
        assert 0 <= spot[0] < wide and 0 <= spot[1] < tall, ("the spot is off the window", spot)
        assert page.evaluate(
            "([x, y]) => { const e = document.elementFromPoint(x, y);"
            " return [!!e.closest('.cf-scroll'), !!e.closest('[data-key]')]; }",
            spot,
        ) == [True, False]
        page.mouse.click(*spot)
        assert page.input_value(f"#{p}LinkFrom") == ""  # the click picked nothing
        page.evaluate("() => document.querySelector('.cf-scroll').scrollLeft = 0")
        assert _taken(page, "ArrowRight") is False  # left to the browser: it pans the slide
        page.wait_for_function("() => document.querySelector('.cf-scroll').scrollLeft > 0")
        _shows(page, p, pages, 2)
        panned = _scroll_left(page)
        assert _taken(page, "ArrowLeft") is False  # NOT taken: the slide stays 2 ...
        page.wait_for_function(  # ... and ← pans it back to the left
            "(x) => document.querySelector('.cf-scroll').scrollLeft < x", arg=panned
        )
        _shows(page, p, pages, 2)
        page.click('.cf-btn[aria-label="Reset zoom"]')
        page.wait_for_function(
            "() => { const s = document.querySelector('.cf-scroll');"
            " return s.scrollWidth <= s.clientWidth + 8; }"
        )
        _blur(page)
        assert _taken(page, "ArrowLeft") is True  # not zoomed: the arrows page again
        _shows(page, p, pages, 1)
        assert _taken(page, "ArrowRight") is True
        _shows(page, p, pages, 2)
        _close(page)
    assert errors == []


#: Run before the page's scripts: no Fullscreen API, so the chart frame takes its fallback
#: (``.cf-max``: the frame fixed over the whole window).
_NO_FULLSCREEN_API = (
    "Element.prototype.requestFullscreen = undefined;"
    " Element.prototype.webkitRequestFullscreen = undefined;"
    " Element.prototype.msRequestFullscreen = undefined;"
)


_FULL = (
    "() => { const f = document.querySelector('.cf-frame');"
    " return document.fullscreenElement === f || f.classList.contains('cf-max'); }"
)


def _into_full_screen(page: Any, p: str, native: bool) -> list[float]:
    """Press the chart frame's ⤢ and wait until the frame has re-fitted the slide to the screen
    — in the browser's own full screen (``native``) or in the frame's fallback. Returns the
    frame as it then stands: ``[the frame's scrollWidth, its clientWidth, the slide's left edge
    inside the frame, the room right of the slide inside the frame, how far the slide's right
    edge lies past its host's]``."""
    page.click('.cf-btn[aria-label="Full screen"]')
    page.wait_for_function(_FULL)
    how = page.evaluate(
        "() => { const f = document.querySelector('.cf-frame');"
        " return [document.fullscreenElement === f, f.classList.contains('cf-max')]; }"
    )
    assert how == [native, not native]
    page.wait_for_function(
        "() => document.querySelector('.cf-btn[aria-label=\"Full screen\"]').textContent === '✕'"
    )
    page.wait_for_function(  # the frame has re-fitted the slide to the screen
        "() => { const s = document.querySelector('.cf-scroll');"
        " return /px$/.test(s.querySelector('svg').style.width); }"
    )
    page.evaluate("() => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)))")
    found = page.evaluate(
        "(p) => { const s = document.querySelector('.cf-scroll'),"
        " h = document.getElementById(p + 'Host').getBoundingClientRect(),"
        " g = s.querySelector('svg').getBoundingClientRect(),"
        " b = s.getBoundingClientRect();"
        " return [s.scrollWidth, s.clientWidth, g.left - b.left, b.right - g.right,"
        " g.right - h.right]; }",
        p,
    )
    return [float(v) for v in found]


def _inside_its_frame(frame: list[float], at: object) -> None:
    """The slide stands inside its frame: the frame does not scroll sideways, and the slide's
    two edges lie inside the frame and inside its own host."""
    assert frame[0] <= frame[1] + 1, ("the slide is wider than its frame", at, frame)
    assert frame[2] >= -0.5 and frame[3] >= -0.5 and frame[4] <= 0.5, (at, frame)


@pytest.mark.parametrize(
    ("ident", "size", "native"),
    [
        (TIMELINE_K2, (1280, 720), True),
        (TIMELINE_K2, (1500, 950), True),
        (TIMELINE_K2, (1920, 1080), True),
        (COMPARE_K3, (1920, 1080), True),
        (TIMELINE_K2, (1280, 720), False),
        (TIMELINE_K2, (1920, 1080), False),
        (COMPARE_K3, (1500, 950), False),
    ],
    ids=[
        "timeline-1280x720",
        "timeline-1500x950",
        "timeline-1920x1080",
        "compare-1920x1080",
        "timeline-1280x720-fallback",
        "timeline-1920x1080-fallback",
        "compare-1500x950-fallback",
    ],
)
def test_full_screen_pages_with_the_keys(
    browser: Any, ident: str, size: tuple[int, int], native: bool
) -> None:
    """In the chart frame's full screen the pager is covered and THE KEYS PAGE — on both pages,
    on a small screen and on WIDE ones, in the browser's own full screen and in the frame's
    fallback for a browser without one (``.cf-max``): → shows slide 2 and ← slide 1, and from
    anywhere PageDown / PageUp do. One toolbar, the zoom unchanged; full screen is left by its
    own ✕ (found by its ``aria-label``), and then PageUp from the body pages nothing again.
    Here too a key is TAKEN only when it changes the slide (:func:`_taken`, every key pressed):
    on the first slide ← and PageUp are left to the browser, on the last → and PageDown are.

    WIDE SCREENS ARE THE POINT. The slide's host is capped at 1400 px on the page; in full
    screen the frame sets the slide's width to the frame's own, so on a screen wider than about
    1436 px the slide stood wider than its host and the frame scrolled sideways (32 px at 1500,
    193 px at 1920) — and where the frame scrolls sideways the arrows pan (R-45), so they paged
    nothing. In full screen ON A DECK (the frame the pager follows) the host now takes the
    frame's width: the slide stands inside its frame (asserted: the frame does not scroll
    sideways) and the arrows page. A list of ONE slide keeps the old picture:
    :func:`test_one_slide_in_full_screen_is_drawn_as_before_the_deck`."""
    case, st = _session(ident)
    p, path = _where(case.kind)
    with _serve(create_app(st)) as base:
        page, errors = _open(
            browser, base + path, size=size, init=None if native else _NO_FULLSCREEN_API
        )
        pages = _deck(page, p)
        k = len(pages)
        zoom = page.inner_text(".cf-zoom")
        frame = _into_full_screen(page, p, native)
        covered = page.evaluate(
            "(p) => { const r = document.getElementById(p + 'Pager').getBoundingClientRect();"
            " const e = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2);"
            " return !(e && e.closest('#' + p + 'Pager')); }",
            p,
        )
        assert covered is True  # the pager cannot be reached: the keys are the way
        page.evaluate(_LATE_KEYS)
        assert _taken(page, "ArrowRight") is True
        _shows(page, p, pages, 2)
        assert _taken(page, "ArrowLeft") is True
        _shows(page, p, pages, 1)
        # WHY they page: the slide stood inside its frame (measured before the first key)
        _inside_its_frame(frame, size)
        _blur(page)
        for key in ("ArrowLeft", "PageUp"):  # the first slide: neither changes it, neither is ours
            assert _taken(page, key) is False, key
            _shows(page, p, pages, 1)
        for at in range(2, k + 1):
            assert _taken(page, "ArrowRight") is True, at
            _shows(page, p, pages, at)
        for key in ("ArrowRight", "PageDown"):  # no wrap — and on the last slide neither is ours
            assert _taken(page, key) is False, key
            _shows(page, p, pages, k)
        assert _taken(page, "PageUp") is True
        _shows(page, p, pages, k - 1)
        assert _taken(page, "PageDown") is True
        _shows(page, p, pages, k)
        assert page.evaluate("() => document.querySelectorAll('.cf-bar').length") == 1
        assert page.inner_text(".cf-zoom") == zoom == "100%"
        page.click('.cf-btn[aria-label="Full screen"]')
        page.wait_for_function(f"() => !({_FULL})()")
        _blur(page)
        assert _taken(page, "PageUp") is False
        assert _label(page, p) == f"Slide {k} of {k}"
        _close(page)
    assert errors == []


#: The slide's host and its slide as the chart frame lays them out: ``[the host's computed
#: max-width, the host's width, its left edge inside the frame, the frame's clientWidth, the
#: slide's drawn width, the width the frame fitted it to (its style, px), its left edge inside
#: the frame]``.
_HOST_IN_FRAME = """(p) => { const s = document.querySelector('.cf-scroll'),
  h = document.getElementById(p + 'Host'), g = s.querySelector('svg'),
  hb = h.getBoundingClientRect(), gb = g.getBoundingClientRect(), sb = s.getBoundingClientRect();
  return [getComputedStyle(h).maxWidth, hb.width, hb.left - sb.left, s.clientWidth,
          gb.width, parseFloat(g.style.width), gb.left - sb.left]; }"""


def _drawn_as_before_the_deck(found: list[Any], at: object) -> None:
    """Full screen as the page drew it before stage Pj (H5's ``app.css``): the host keeps its
    1400-px cap and stands centred in the frame, and the slide is drawn at the width the frame
    fitted it to, from its host's left edge (on a frame wider than the cap it hangs past the
    host, and the frame scrolls sideways — the old picture, kept)."""
    cap, host_w, host_x, frame_w, svg_w, fitted, svg_x = found
    assert cap == "1400px", ("the host's cap in full screen", at, found)
    assert abs(host_w - min(1400, frame_w)) <= 1, ("the host's width", at, found)
    assert abs(host_x - (frame_w - host_w) / 2) <= 1, ("the host is not centred", at, found)
    assert abs(svg_w - fitted) <= 1, ("the slide is not drawn at its fitted width", at, found)
    assert abs(svg_x - host_x) <= 1, ("the slide does not start at its host", at, found)


@pytest.mark.parametrize(
    ("ident", "native"),
    [(TIMELINE_K1, True), (COMPARE_K1, True), (TIMELINE_K1, False), (COMPARE_K1, False)],
    ids=["timeline", "compare", "timeline-fallback", "compare-fallback"],
)
def test_one_slide_in_full_screen_is_drawn_as_before_the_deck(
    browser: Any, ident: str, native: bool
) -> None:
    """AT ONE SLIDE NOTHING ON SCREEN CHANGES — full screen included (the brief: "At K = 1
    nothing changes on screen"). The host gives up its 1400-px cap in full screen ON A DECK only
    (the chart frame the pager follows); a list of ONE slide, on a 1920 x 1080 screen, both
    pages, both full-screen modes, is drawn as before stage Pj (:func:`_drawn_as_before_the_deck`
    — the host capped and centred, the slide at its fitted width from the host's left edge, so
    here it hangs past its host and the frame scrolls sideways: 193 px in the browser's own full
    screen, 184 px in the fallback, an older defect kept as it was); there is no pager, no key
    changes the slide, and after ✕ the host is as it was.

    AT ONE SLIDE NO KEY IS THE PAGE'S (the keys' own default state: there is nothing to page).
    Each of the four keys — →, ←, PageDown, PageUp — is read by a listener added after the
    page's own (:func:`_taken`): in full screen none is taken, and out of it none is with the
    focus put on a button of the chart frame (where, on a deck, the page keys page). They are
    the browser's, as they were before there was a deck."""
    case, st = _session(ident)
    p, path = _where(case.kind)
    capped = "(p) => getComputedStyle(document.getElementById(p + 'Host')).maxWidth"
    four = ("ArrowRight", "ArrowLeft", "PageDown", "PageUp")
    with _serve(create_app(st)) as base:
        page, errors = _open(
            browser, base + path, size=(1920, 1080), init=None if native else _NO_FULLSCREEN_API
        )
        assert len(_deck(page, p)) == 1
        before = page.evaluate(capped, p)
        painted = page.evaluate(_KEYS, p)
        frame = _into_full_screen(page, p, native)
        during = page.evaluate(_HOST_IN_FRAME, p)
        page.evaluate(_LATE_KEYS)
        taken_full = [_taken(page, key) for key in four]
        after_key = page.evaluate(_KEYS, p)
        pagers = page.evaluate("() => document.querySelectorAll('.op-pager').length")
        page.click('.cf-btn[aria-label="Full screen"]')
        page.wait_for_function(f"() => !({_FULL})()")
        after = page.evaluate(capped, p)
        page.focus('.cf-btn[aria-label="Zoom in"]')
        held = page.evaluate(_FOCUS, p)
        taken_frame = [_taken(page, key) for key in four]
        after_frame = [page.evaluate(_KEYS, p), page.inner_text(".cf-zoom")]
        _close(page)
    assert errors == []
    _drawn_as_before_the_deck(during, ident)
    assert frame[0] > frame[1] + 1, ("the old picture: the frame scrolls sideways", ident, frame)
    assert (before, after) == ("1400px", "1400px")
    assert pagers == 0 and after_key == painted and len(painted) > 0
    assert taken_full == [False] * 4, ("a key taken at one slide, in full screen", taken_full)
    assert held == ["", "Zoom in", True, False, False]
    assert taken_frame == [False] * 4, ("a key taken at one slide, from the frame", taken_frame)
    assert after_frame == [painted, "100%"]


# ── logic links on the slide shown ────────────────────────────────────────────────────────────

_RINGS = (
    "(p) => [document.querySelectorAll('#' + p + 'Host .op-pick-from').length,"
    " document.querySelectorAll('#' + p + 'Host .op-pick-to').length]"
)


def _pick(page: Any, p: str, key: str) -> None:
    """A click on the item's own shape (dispatched on it: a neighbour's label may lie over it)."""
    shape = page.locator(f'#{p}Host [data-key="{key}"] > :not(title):not(text)')
    shape.first.dispatch_event("click")


def _pickable(page: Any, p: str, layout: dict[str, Any]) -> list[str]:
    """The slide's keys a link may join: those the page's own FROM select offers, each drawn
    once on this slide (a Compare slide also draws rows no link may join)."""
    offered = set(
        page.evaluate(
            "(p) => [...document.getElementById(p + 'LinkFrom').options].map(o => o.value)", p
        )
    )
    keys = _keys(layout)
    return [key for key in keys if key in offered and keys.count(key) == 1]


@pytest.mark.parametrize("ident", [TIMELINE_LINKS, COMPARE_K3], ids=["timeline", "compare"])
def test_a_link_is_picked_across_slides(browser: Any, ident: str) -> None:
    """On BOTH pages. FROM on slide 1, TO on slide 2: both selects are set, each slide rings its
    own pick as it is shown (the picks are re-marked on a page change, the host is wired ONCE),
    and after three more page changes one click still starts a new pair."""
    case, st = _session(ident)
    p, path = _where(case.kind)
    selects = (f"#{p}LinkFrom", f"#{p}LinkTo")
    with _serve(create_app(st)) as base:
        page, errors = _open(browser, base + path)
        pages = _deck(page, p)
        first = _pickable(page, p, pages[0])[0]
        second, third = _pickable(page, p, pages[1])[:2]
        assert first not in _keys(pages[1]) and not {second, third} & set(_keys(pages[0]))
        _pick(page, p, first)
        assert page.input_value(selects[0]) == first and page.evaluate(_RINGS, p) == [1, 0]
        page.click(f"#{p}PageNext")
        _shows(page, p, pages, 2)
        assert page.evaluate(_RINGS, p) == [0, 0]  # the FROM item is on the other slide
        _pick(page, p, second)
        assert [page.input_value(s) for s in selects] == [first, second]
        assert page.evaluate(_RINGS, p) == [0, 1]
        page.click(f"#{p}PagePrev")
        assert page.evaluate(_RINGS, p) == [1, 0]
        hint = page.inner_text(f"#{p}LinkHint")
        assert hint.startswith("From ") and " to " in hint
        for button in ("Next", "Prev", "Next"):
            page.click(f"#{p}Page{button}")
        _shows(page, p, pages, 2)
        _pick(page, p, third)  # a click after a full pair starts a new one
        assert [page.input_value(s) for s in selects] == [third, ""]
        assert page.evaluate(_RINGS, p) == [1, 0]
        _close(page)
    assert errors == []


def test_each_slide_paints_its_own_links(browser: Any) -> None:
    """A deck whose one drawn link is on slide 2: each slide paints the links of ITS page
    (``pages[k].links``: 0, then 1 — typed), ends and type as the layout gives them."""
    _, st = _session(TIMELINE_LATER)
    links = (
        "() => [...document.querySelectorAll('#opHost g.op-link')].map(g =>"
        " [g.getAttribute('data-pred'), g.getAttribute('data-succ'), g.getAttribute('data-kind')])"
    )
    with _serve(create_app(st)) as base:
        page, errors = _open(browser, base + "/onepager")
        pages = _deck(page, "op")
        want = [[[ln["pred"], ln["succ"], ln["kind"]] for ln in one["links"]] for one in pages]
        assert [len(w) for w in want] == [0, 1]
        got = [page.evaluate(links)]
        page.click("#opPageNext")
        _shows(page, "op", pages, 2)
        got.append(page.evaluate(links))
        page.click("#opPagePrev")
        back = page.evaluate(links)
        _close(page)
    assert errors == []
    assert got == want and back == want[0]


# ── print: one marked landscape sheet per slide ───────────────────────────────────────────────


@pytest.mark.parametrize(
    ("ident", "k", "unclassified"),
    [
        (TIMELINE_K2, 2, False),
        (COMPARE_K3, 3, False),
        (TIMELINE_K1, 1, False),
        (COMPARE_K1, 1, False),
        (TIMELINE_K2, 2, True),
    ],
    ids=["timeline-k2", "compare-k3", "timeline-k1", "compare-k1", "unclassified"],
)
def test_print_gives_every_slide_its_own_marked_sheet(
    browser: Any, ident: str, k: int, unclassified: bool
) -> None:
    """A178's R-44, at every K (one slide included) and on both pages. LAW 1: every sheet is the
    session's marking strip, the slide, ONE source line, the marking strip — the strips the
    page's own banners (class and text, which are ``_cui_marking``'s: an UNCLASSIFIED session's
    sheets say so), printed in their ink (``print-color-adjust: exact``); the line the host's
    ``data-source`` AS SERVED (read from the response, not from the DOM). NUMBERS: as many sheets
    as slides, sheet k drawing slide k, on Letter AND A4, every sheet LANDSCAPE — and the page
    itself is not printed. The builder is idempotent (two ``beforeprint``), the sheets are gone
    after the print, and the chart frame never frames a sheet. AND THE PAPER SHOWS THEM
    (:func:`_on_paper`, on every sheet): strips, slide and line are visible and laid out inside
    the page — sheets that print blank are no sheets — and each sheet of the PDF itself paints
    (:func:`_pdf_paints`)."""
    case, st = _session(ident)
    if unclassified:
        st.ai_config = AIConfig(classification=Classification.UNCLASSIFIED)
    cls, marking = _cui_marking(st)
    assert (cls, "no CUI" in marking) == (
        ("unclassified", True) if unclassified else ("cui", False)
    )
    p, path = _where(case.kind)
    with _serve(create_app(st)) as base:
        source = _served_source(_get(base + path), p)
        assert source is not None and source.endswith(" by POLARIS²")
        assert source.startswith("Source: " if case.kind == "timeline" else "Prior: ")
        page, errors = _open(browser, base + path)
        pages = _deck(page, p)
        assert len(pages) == k
        banners = page.evaluate(
            "() => [...document.querySelectorAll('.cui-banner')]"
            ".map(b => [b.className, b.textContent])"
        )
        assert banners == [[f"cui-banner {cls}", marking], [f"cui-banner {cls} bottom", marking]]
        on_screen = page.evaluate(_KEYS, p)
        held = page.evaluate(_HELD, p)
        _print_starts(page)
        sheets = _sheets(page)
        shown = page.evaluate(_SHOWN)
        paged = page.evaluate("() => document.body.classList.contains('op-paged')")
        toolbars = page.evaluate("() => document.querySelectorAll('.cf-bar').length")
        _print_ends(page)
        left = page.evaluate(
            "() => [document.querySelectorAll('.op-print-pages, .op-print-page').length,"
            " document.body.classList.contains('op-paged')]"
        )
        after = page.evaluate(_KEYS, p)
        printed = {fmt: page.pdf(format=fmt) for fmt in ("Letter", "A4")}
        paper = {fmt: _pdf_sheets(data) for fmt, data in printed.items()}
        paints = {fmt: _pdf_paints(data) for fmt, data in printed.items()}
        left_by_pdf = page.evaluate("() => document.querySelectorAll('.op-print-pages').length")
        other = None
        if ident == TIMELINE_K2 and not unclassified:
            page.goto(
                base + "/help"
            )  # no OTHER page of the program turns (the rule is a named page)
            other = _pdf_sheets(page.pdf(format="Letter"))
        _close(page)
    assert errors == []
    assert len(sheets) == k and paged is True and toolbars == 1
    assert shown == [f"{p}PrintPages"], shown  # the page leaves the print: only the sheets show
    for at, sheet in enumerate(sheets):
        assert sheet["order"] == ["mark", "slide", "source", "mark"], (at, sheet["order"])
        assert sheet["strips"] == [
            [f"cui-banner {cls} op-print-mark", marking, "exact", True],
            [f"cui-banner {cls} bottom op-print-mark", marking, "exact", True],
        ], at
        assert sheet["source"] == [[source, True, 0]], at
        assert sheet["keys"] == _keys(pages[at]) and sheet["items"] == len(pages[at]["items"]), at
        assert sheet["links"] == len(pages[at].get("links") or []), at
        if k > 1:
            assert sheet["sub"].endswith(f"slide {at + 1} of {k}"), at
        assert sheet["framed"] == 0, at
        # each sheet ends its page and is never split (a 16:9 slide fills most of a landscape
        # sheet, so the PDF's count alone cannot tell the rule from its absence)
        assert sheet["breaks"] == ["page" if at < k - 1 else "auto", "avoid"], (at, sheet["breaks"])
    assert left == [0, False] and after == on_screen and left_by_pdf == 0
    # the sheet of the slide the screen shows holds its texts to their cells as the screen does
    _held_alike(sheets[0]["held"], held, 0)
    for fmt, long_side in (("Letter", 792.0), ("A4", 842.0)):
        assert len(paper[fmt]) == k, (fmt, paper[fmt])
        for width, height in paper[fmt]:
            assert width > height and abs(width - long_side) < 2, (fmt, width, height)
        # THE PAPER ITSELF: no sheet is blank — each paints at least its two strips, its line
        # and one mark for every item of its slide (the PDF's own operators, sheet by sheet)
        assert len(paints[fmt]) == k, (fmt, paints[fmt])
        for at, painted in enumerate(paints[fmt]):
            assert painted >= 3 + len(pages[at]["items"]), (fmt, at, painted)
    if other is not None:
        assert len(other) > 1 and all(width < height for width, height in other), other


def test_a_host_without_a_source_prints_no_source_line(browser: Any) -> None:
    """The line is the server's word or nothing: with ``data-source`` taken off the host in the
    response, every sheet still carries both strips and its slide, and NO source line — the
    script invents none."""
    _, st = _session(TIMELINE_K2)
    with _serve(create_app(st)) as base:
        context = browser.new_context(viewport={"width": 1500, "height": 950})
        page = context.new_page()
        errors: list[str] = []
        page.on("pageerror", lambda e: errors.append(str(e)))

        def strip(route: Any) -> None:
            response = route.fetch()
            body = response.text()
            cut = re.sub(r'(<div id=opHost [^>]*?) data-source="[^"]*"', r"\1", body)
            assert cut != body, "the host's data-source moved"
            route.fulfill(response=response, body=cut)

        page.route(base + "/onepager", strip)
        page.goto(base + "/onepager")
        _painted(page)
        assert (
            page.evaluate("() => document.getElementById('opHost').hasAttribute('data-source')")
            is False
        )
        _print_starts(page)
        sheets = _sheets(page)
        _print_ends(page)
        context.close()
    assert errors == [] and len(sheets) == 2
    for sheet in sheets:
        assert sheet["order"] == ["mark", "slide", "mark"] and sheet["source"] == []
        # lead note: was (58, 52): the same 110 rows, cut at another one (LODESTAR 2.9's order)
        assert len(sheet["strips"]) == 2 and len(sheet["keys"]) in (64, 46)


#: The server's own cap on a file's name (120), filled with the WIDEST glyphs a name can hold:
#: full-width ones (測 / 験) and the Latin capitals W / M. Two such names make the longest source
#: line the Compare page can be served; one, the Timeline's.
_CAP = onepager_actions.SOURCE_NAME_MAX
WIDE_NAMES = {
    "full-width": ("測" * (_CAP - 5) + ".xlsx", "験" * (_CAP - 5) + ".xlsx"),
    "latin": ("W" * (_CAP - 5) + ".xlsx", "M" * (_CAP - 5) + ".xlsx"),
}
#: A landscape sheet's printable area inside base.css's 14-mm margins, in CSS px (96 to the
#: inch): A4 is 297 x 210 mm, Letter 11 x 8.5 in, A5 210 x 148 mm (the NARROWEST of the four
#: papers the PDFs below are made on: 182 mm of line), Legal 14 x 8.5 in (the widest). "short"
#: is no paper: a page so low that the slide MUST yield whatever the fonts of the machine;
#: "tall" one on which it need not.
_PAGE_PX = {
    "A4": (1017, 688),
    "Letter": (950, 710),
    "A5": (688, 454),
    "Legal": (1238, 710),
    "short": (1017, 420),
    "tall": (1017, 950),
}


@pytest.mark.parametrize(
    ("kind", "glyphs", "n", "k"),
    [
        ("compare", "full-width", 5, 1),
        ("compare", "full-width", 130, 3),
        ("compare", "latin", 5, 1),
        ("compare", "latin", 130, 3),
        ("timeline", "latin", 5, 1),
    ],
    ids=[
        "compare-full-width-k1",
        "compare-full-width-k3",
        "compare-latin-k1",
        "compare-latin-k3",
        "timeline-latin-k1",
    ],
)
def test_a_source_line_at_the_name_cap_prints_whole_on_one_sheet_per_slide(
    browser: Any, kind: str, glyphs: str, n: int, k: int
) -> None:
    """THE SLIDE YIELDS THE HEIGHT, THE LINE IS NEVER CUT (LAW 1 and NUMBERS at the server's own
    name cap). Files named with 120 of the widest glyphs give a source line that wraps to
    several rows; a sheet is as tall as the page and no taller, so the slide is drawn smaller —
    whole — and every sheet still carries both strips, the slide and the WHOLE line: as many
    sheets as slides on Letter, A4, Legal AND A5 (the PDF's page objects, each one painting),
    and under print media on a page of each of those four papers' shape every part visible, in
    order, inside its sheet (:func:`_on_paper`), the line the served ``data-source`` uncut. On a
    page too low for the slide at full width — whatever the machine's fonts — the slide is
    smaller than its natural size; on a page tall enough it is not.

    THE LINE IS WHOLE ACROSS THE SHEET TOO (:func:`_on_paper`, on every page shape here — the
    A5-wide one is the narrowest). A name of 115 capitals has no place to break, so the line
    wraps it wherever the sheet ends; without that rule the name stands on ONE row (1,420 px
    long with this machine's fonts) and runs past the right edge of every one of these pages,
    the 1,238-px Legal one included. So the line's text is read ACROSS as well as down: it
    stays inside the line's own box and inside the page's width, nothing of it clipped or
    scrolled away — and so do the two strips'. (The full-width ids cannot tell: ideographs
    break anywhere on their own. The Latin ids do.)

    Before the sheets were given the page's height, the slide never yielded: at the cap an A4
    sheet spilled its bottom strip onto a sheet of its own (2 K sheets), and Legal and A5 did
    with any name."""
    names = WIDE_NAMES[glyphs]
    assert all(len(name) == _CAP == 120 for name in names)
    assert all(onepager_actions.source_name(name) == name for name in names)
    p, path = _where(kind)
    st = SessionState()
    st.onepager_today = TODAY
    book = twin_xlsx(_rows(n, marked=False), omit_blank=True)
    if kind == "timeline":
        onepager_actions.load_list(st, names[0], book, max_bytes=pop.MB)
        assert st.onepager is not None and not st.onepager_is_error, st.onepager_msg
        named = names[:1]
    else:
        for slot, name in zip(("prior", "current"), names, strict=True):
            onepager_actions.load_compare(st, slot, name, book, max_bytes=pop.MB)
        assert not st.onepager_compare_is_error, st.onepager_compare_msg
        named = names
    with _serve(create_app(st)) as base:
        source = _served_source(_get(base + path), p)
        assert source is not None and all(name in source for name in named)  # whole, uncut
        page, errors = _open(browser, base + path)
        pages = _deck(page, p)
        assert len(pages) == k
        held = page.evaluate(_HELD, p)
        printed = {fmt: page.pdf(format=fmt) for fmt in ("Letter", "A4", "Legal", "A5")}
        _print_starts(page)
        seen: dict[str, list[dict[str, Any]]] = {}
        for shape, (wide, tall) in _PAGE_PX.items():
            page.set_viewport_size({"width": wide, "height": tall})
            assert page.evaluate("() => innerHeight") == tall
            seen[shape] = [dict(sheet) for sheet in page.evaluate(_SHEETS)]
        _print_ends(page)
        _close(page)
    assert errors == []
    for fmt, data in printed.items():
        boxes, paints = _pdf_sheets(data), _pdf_paints(data)
        assert len(boxes) == len(paints) == k, (fmt, len(boxes), "sheets for", k, "slides")
        assert all(width > height for width, height in boxes), (fmt, boxes)
        for at, painted in enumerate(paints):
            assert painted >= 3 + len(pages[at]["items"]), (fmt, at, painted)
    for shape, sheets in seen.items():
        assert len(sheets) == k, shape
        for at, sheet in enumerate(sheets):
            _on_paper(sheet, (shape, at))  # every part visible, in order, in a sheet <= the page
            assert sheet["order"] == ["mark", "slide", "source", "mark"], (shape, at)
            assert sheet["source"] == [[source, True, 0]], (shape, at)
            assert sheet["keys"] == _keys(pages[at]), (shape, at)
            if at == 0:  # the slide the screen shows: its texts held to their cells as there
                _held_alike(sheet["held"], held, (shape, at))
            svg = sheet["paper"]["svgs"][0]
            box_w, box_h, _aspect = sheet["paper"]["fit"][0]
            natural = (svg[5] - svg[3]) * box_h / box_w
            height = svg[6] - svg[4]
            if shape == "short":
                assert 40 < height < natural - 1, (at, "the slide did not yield", height, natural)
            elif shape == "tall":
                assert abs(height - natural) <= 1, (at, "the slide yielded for nothing", height)


def _ratio_on_white(colour: str) -> float:
    """WCAG 2's contrast of a computed ``rgb()`` / ``rgba()`` ink on white — typed here."""
    parts = [float(v) for v in re.findall(r"[\d.]+", colour)]
    alpha = parts[3] if len(parts) > 3 else 1.0
    seen = [parts[i] * alpha + 255.0 * (1 - alpha) for i in range(3)]

    def channel(v: float) -> float:
        v /= 255.0
        return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4

    lum = 0.2126 * channel(seen[0]) + 0.7152 * channel(seen[1]) + 0.0722 * channel(seen[2])
    return 1.05 / (lum + 0.05)


@pytest.mark.parametrize("theme", THEMES)
def test_the_source_line_prints_in_an_ink_that_reads_on_white(browser: Any, theme: str) -> None:
    """LAW 1 on paper, in each theme: under print media the sheet's source line is in the
    print's own ink on a white sheet — at least 4.5:1 — not in the theme's ink (console's label
    ink is 1.17:1 on white). THE TWIN, in the page: the line given the theme's ``--ink`` is
    measured by the same reading, and in the three dark themes it falls short."""
    _, st = _session(TIMELINE_K2)
    ink = (
        "() => { const s = document.querySelector('.op-print-source'); return ["
        " getComputedStyle(s).color, getComputedStyle(document.body).backgroundColor,"
        " getComputedStyle(s).backgroundColor,"
        " getComputedStyle(s.closest('.op-print-page')).backgroundColor,"
        " document.documentElement.getAttribute('data-theme')]; }"
    )
    with _serve(create_app(st)) as base:
        page, errors = _open(browser, base + "/onepager", theme=theme)
        _print_starts(page)
        assert len(_sheets(page)) == 2  # each sheet as the paper shows it (:func:`_on_paper`)
        colour, ground, own, sheet, shown_theme = page.evaluate(ink)
        page.add_style_tag(content=".op-print-source{color:var(--ink) !important}")
        themed = page.evaluate(ink)[0]
        _print_ends(page)
        _close(page)
    assert errors == [] and shown_theme == theme
    transparent = "rgba(0, 0, 0, 0)"
    assert ground == "rgb(255, 255, 255)" and own == transparent and sheet == transparent
    assert _ratio_on_white(colour) >= 4.5, (theme, colour)
    assert (_ratio_on_white(themed) < 4.5) is (theme != "daylight"), (theme, themed)


def test_the_sheets_and_the_count_are_not_handed_to_the_translator(browser: Any) -> None:
    """LAW 1 in a Spanish session (A178's R-52): the sheets' marking strips and source line and
    the pager's count are shielded from the page translator, as the page's own banner is. The
    translator is ANSWERED here (a stub that rewrites every text it is handed — with no model
    answering, an unshielded text would stay intact and the test could not fail): no request
    holds the marking, the source line or the count; every strip still says the session's
    marking and every line the served ``data-source``. The witness that the stub is live: the
    slide's own texts ARE handed over (the screen's slide is translated by design, and a sheet's
    slide is shielded exactly as the screen's)."""
    _, st = _session(TIMELINE_K2)
    st.language = "es"
    _cls, marking = _cui_marking(st)
    handed: list[str] = []

    def answer(route: Any) -> None:
        texts = [str(t) for t in json.loads(route.request.post_data or "{}").get("texts", [])]
        handed.extend(texts)
        route.fulfill(json={"translations": {t: f"<<MODEL {t}>>" for t in texts}})

    with _serve(create_app(st)) as base:
        source = _served_source(_get(base + "/onepager"), "op")
        assert source is not None
        context = browser.new_context(viewport={"width": 1500, "height": 950})
        page = context.new_page()
        errors: list[str] = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.route("**/api/translate", answer)
        page.goto(base + "/onepager")
        _painted(page)
        assert page.evaluate("() => document.documentElement.lang") == "es"
        page.wait_for_function("() => document.body.textContent.includes('<<MODEL ')")
        _print_starts(page)
        # WAIT FOR THE TRANSLATOR, soundly: a witness text added AFTER the sheets is queued after
        # every text of theirs, so once IT has come back rewritten, all of theirs were sent and
        # answered (a slide's texts can come back at once from the translator's memo — reading
        # then would be reading before the sheets' own batch left)
        page.evaluate(
            "() => { const w = document.createElement('p'); w.id = 'pjWitness';"
            " w.textContent = 'Zeuge nach den Blaettern'; document.body.appendChild(w); }"
        )
        page.wait_for_function(
            "() => document.getElementById('pjWitness').textContent"
            " === '<<MODEL Zeuge nach den Blaettern>>'"
        )
        sheets = _sheets(page)
        count = _label(page, "op")
        banner = page.evaluate("() => document.querySelector('.cui-banner').textContent")
        shielded = page.evaluate(
            "() => [document.getElementById('opHost').hasAttribute('data-no-i18n'),"
            " [...document.querySelectorAll('.op-print-host')]"
            ".map(h => h.hasAttribute('data-no-i18n'))]"
        )
        _print_ends(page)
        context.close()
    assert errors == [] and len(sheets) == 2
    assert banner == marking and count == "Slide 1 of 2"
    for sheet in sheets:
        assert [s[1] for s in sheet["strips"]] == [marking, marking]
        assert sheet["source"] == [[source, True, 0]]
    assert shielded == [False, [False, False]]  # the sheet's slide: exactly as the screen's
    assert len(handed) > 50 and "Zeuge nach den Blaettern" in handed, len(handed)
    for text in (marking, source, "Slide 1 of 2", " by POLARIS²"):
        assert not any(text in t for t in handed), text


def test_the_pages_own_catalog_rewrites_the_marking_only_where_it_is_not_shielded(
    browser: Any,
) -> None:
    """THE UNPATCHED CONTROL of the stub above — the translator as the page really runs it, with
    nothing answered for it. In a Spanish session the page's OWN catalog holds the marking's
    words and rewrites them at once wherever they stand unshielded: a witness paragraph given
    the very same words, added after the sheets, comes back in other words — while every
    sheet's two strips still say the session's marking, its line the served ``data-source``,
    and the pager's count "Slide 1 of 2"."""
    _, st = _session(TIMELINE_K2)
    st.language = "es"
    _cls, marking = _cui_marking(st)
    with _serve(create_app(st)) as base:
        source = _served_source(_get(base + "/onepager"), "op")
        page, errors = _open(browser, base + "/onepager")
        assert page.evaluate("() => document.documentElement.lang") == "es"
        _print_starts(page)
        page.evaluate(
            "(words) => { const w = document.createElement('p'); w.id = 'pjWitness';"
            " w.textContent = words; document.body.appendChild(w); }",
            marking,
        )
        page.wait_for_function(
            "(words) => document.getElementById('pjWitness').textContent !== words", arg=marking
        )
        witness = page.evaluate("() => document.getElementById('pjWitness').textContent")
        sheets = _sheets(page)
        count = _label(page, "op")
        banner = page.evaluate("() => document.querySelector('.cui-banner').textContent")
        _print_ends(page)
        _close(page)
    assert errors == [] and len(sheets) == 2
    assert witness and witness != marking and "CUI" in witness  # the catalog's own Spanish
    assert banner == marking and count == "Slide 1 of 2"
    for sheet in sheets:
        assert [s[1] for s in sheet["strips"]] == [marking, marking]
        assert sheet["source"] == [[source, True, 0]]


#: The slide on SCREEN: ``[its texts that have a box, how many of them the stub rewrote, each
#: text that ends past the svg's viewBox as [class, text, how far past, in viewBox units]]`` —
#: the viewBox's corners mapped to the screen by the svg's own matrix.
_PAST_VIEWBOX = """(p) => { const g = document.querySelector('#' + p + 'Host svg');
  const m = g.getScreenCTM(), vb = g.viewBox.baseVal;
  const a = new DOMPoint(vb.x, vb.y).matrixTransform(m);
  const b = new DOMPoint(vb.x + vb.width, vb.y + vb.height).matrixTransform(m);
  const t = [...g.querySelectorAll('text')].map(x => [x, x.getBoundingClientRect()])
    .filter(([x, r]) => r.width > 0);
  return [t.length, t.filter(([x]) => x.textContent.includes('<<MODEL ')).length,
    t.map(([x, r]) => [x.getAttribute('class'), x.textContent,
                       Math.max(a.x - r.left, r.right - b.x, a.y - r.top, r.bottom - b.y) / m.a])
     .filter(e => e[2] > 0.1)];
}"""


#: The labels of the screen's slide that are WIDER than the cell the layout gave them (E-03-F1):
#: ``[data-key, text, drawn length, the cell]`` — the painter holds a label to its cell
#: (``textLength``) AGAIN after the translator rewrote it; ``widths`` is ``{key: label_w}`` from the
#: slide's own layout. Also how many of the labels measured were rewritten.
_WIDER_THAN_CELL = """([p, widths]) => { const wide = [], seen = {labels: 0, rewritten: 0};
  for (const g of document.querySelectorAll('#' + p + 'Host [data-key]')) {
    const w = widths[g.getAttribute('data-key')];
    if (!(w > 0)) continue;
    for (const t of g.querySelectorAll('text.op-label')) {
      seen.labels += 1;
      if (t.textContent.includes('<<MODEL ')) seen.rewritten += 1;
      const len = t.getComputedTextLength();
      if (len > w + 0.5) wide.push([g.getAttribute('data-key'), t.textContent, len, w]);
    }
  }
  return [wide, seen]; }"""


def test_a_translated_slide_keeps_its_texts_inside_it_on_screen(browser: Any) -> None:
    """A178's R-57: the painter fits each text to its cell again AFTER THE PAGE TRANSLATOR
    REWRITES IT — at paint time and on ``fonts.ready`` only, a translated label runs past the
    slide and is cut at the svg's edge. In a Spanish session with the translator ANSWERED (the
    stub above: every text comes back longer), on BOTH pages and on every slide the pager shows,
    once the slide's own texts were handed over and answered (a witness added after them comes
    back rewritten), no text of the screen's slide ends past the svg's viewBox. Red first on CI's
    font set (Calibri falls to Liberation Sans) without the observer: a label 3.76 units past on
    the Timeline's slide 1 (a probe of that slide found three), a legend text past on the
    Compare's."""

    def answer(route: Any) -> None:
        texts = [str(t) for t in json.loads(route.request.post_data or "{}").get("texts", [])]
        route.fulfill(json={"translations": {t: f"<<MODEL {t}>>" for t in texts}})

    for ident, k in ((TIMELINE_K2, 2), (COMPARE_K1, 1)):
        case, st = _session(ident)
        st.language = "es"
        p, path = _where(case.kind)
        with _serve(create_app(st)) as base:
            context = browser.new_context(viewport={"width": 1500, "height": 950})
            page = context.new_page()
            errors: list[str] = []
            page.on("pageerror", lambda e, errors=errors: errors.append(str(e)))
            page.route("**/api/translate", answer)
            page.goto(base + path)
            _painted(page)
            deck_now = _deck(page, p)
            assert len(deck_now) == k, ident
            for at in range(1, k + 1):
                if k > 1:
                    assert _label(page, p) == f"Slide {at} of {k}", (ident, at)
                witness = f"Zeuge nach der Folie {at}"
                page.evaluate(
                    "(w) => { const e = document.createElement('p'); e.className = 'pjWitness';"
                    " e.textContent = w; document.body.appendChild(e); }",
                    witness,
                )
                page.wait_for_function(
                    "(w) => [...document.querySelectorAll('.pjWitness')]"
                    ".some(e => e.textContent === '<<MODEL ' + w + '>>')",
                    arg=witness,
                )
                _painted(page)
                texts, rewritten, past = page.evaluate(_PAST_VIEWBOX, p)
                assert texts > 50 and rewritten > texts // 2, (ident, at, texts, rewritten)
                assert past == [], (ident, at, "past the slide", past)
                # E-03-F1: and every label is held to ITS cell again — "past the viewBox" alone
                # let the re-fit observer be removed (58 of 58 labels drawn wider than their
                # cells, 103 units in a 35 cell) with this test green on this machine
                cells = {
                    str(it["key"]): it["label_w"] for it in deck_now[at - 1]["items"] if it["key"]
                }
                wide, seen = page.evaluate(_WIDER_THAN_CELL, [p, cells])
                assert seen["labels"] >= 10 and seen["rewritten"] > seen["labels"] // 2, (
                    ident,
                    seen,
                )
                assert wide == [], (ident, at, "labels wider than their cell", wide[:3])
                if at < k:
                    page.click(f"#{p}PageNext")
                    _painted(page)
            context.close()
        assert errors == [], (ident, errors)


#: What each slide of a Compare deck paints: ``[prior-position ghosts (bars), ghost diamonds,
#: current bars, current diamonds, arrow heads]`` — counted in the DOM of the host.
_SHAPES = """() => { const q = (s) => document.querySelectorAll('#opcHost ' + s).length;
  return [q('.opc-ghost:not(.opc-ghost-ms)'), q('.opc-ghost-ms'), q('.op-bar'), q('.op-diamond'),
          q('.opc-item .opc-arrow-head')]; }"""


def _shapes_of(layout: dict[str, Any]) -> list[int]:
    """The same five counts, from the slide's own layout (the blob the page was served): each
    item with a prior position has a ghost, each with a current position a shape, each with an
    arrow an arrow head — an oracle read from the DATA, never from the painter."""
    items = [it for it in layout["items"] if it.get("kind", "item") == "item"]
    ghost = [it for it in items if it["ghost_x0"] is not None]
    now = [it for it in items if it["x0"] is not None]
    return [
        sum(1 for it in ghost if not it["ghost_milestone"]),
        sum(1 for it in ghost if it["ghost_milestone"]),
        sum(1 for it in now if not it["milestone"]),
        sum(1 for it in now if it["milestone"]),
        sum(1 for it in items if it["arrow_x0"] is not None),
    ]


def test_a_compare_deck_paints_its_ghosts_bars_and_arrows_on_every_slide(browser: Any) -> None:
    """E-18-F2 (stage E): the deck's tests read slide 1's painted SHAPES and the pager's counts,
    keys and subtitle on every slide — but no test read a painted SHAPE on slide 2 or later of a
    Compare deck, so a pager that stripped the prior-position ghosts (or the arrows) from every
    slide after the first passed all 140 tests of the files that page a deck. A Compare deck of
    three slides (36 + 32 + 29 of 97 rows), each slide paged to: the ghost bars, ghost diamonds,
    current bars, current diamonds and arrow heads the host draws are the counts the slide's own
    layout holds — and slides 2 and 3 hold ghosts and arrows (the witness is not vacuous)."""
    case, st = _session(COMPARE_K3)
    p, path = _where(case.kind)
    with _serve(create_app(st)) as base:
        context = browser.new_context(viewport={"width": 1500, "height": 950})
        page = context.new_page()
        page.goto(base + path)
        _painted(page)
        deck = _deck(page, p)
        assert len(deck) == 3
        wanted = [_shapes_of(layout) for layout in deck]
        for at in (2, 3):
            assert wanted[at - 1][0] + wanted[at - 1][1] > 0, (at, "no ghost on the slide")
            assert wanted[at - 1][4] > 0, (at, "no arrow on the slide")
        for at in range(1, 4):
            assert _label(page, p) == f"Slide {at} of 3"
            assert page.evaluate(_SHAPES) == wanted[at - 1], (at, "painted shapes")
            if at < 3:
                page.click(f"#{p}PageNext")
                _painted(page)
        _close(page)


# ── the slide shown across ONE form post ──────────────────────────────────────────────────────

_AT = "sf-onepager-at:/onepager"
#: The store as the arrival FOUND it: read by an init script, before any script of the page.
_AT_START = "window.__store_at_start = JSON.stringify(Object.entries(sessionStorage));"


def _arrived(page: Any) -> tuple[str, str]:
    """``(the store when the document started, the store now)``."""
    return (str(page.evaluate("() => window.__store_at_start")), str(page.evaluate(_STORE)))


def test_the_slide_shown_survives_one_form_post_and_nothing_else(
    browser: Any, tmp_path: Path
) -> None:
    """A178's R-45 (ONE-SHOT), on a deck of two. On slide 2: at SUBMIT time of the title form
    the store holds exactly ONE key of this page, an integer (LAW 1: nothing of the list); the
    arrival finds it, removes it and paints slide 2 — the painted keys are page 2's. A plain
    reload shows slide 1; the same list uploaded again shows slide 1. A stored index past the
    deck lands on the last slide — "2" (one past it), "4" and "7", even and odd, by the painted
    keys; a value that is not one lands on slide 1. (Both pages, every distance past the deck:
    :func:`test_a_kept_index_past_the_deck_lands_on_its_last_slide`.) And the key is
    removed on EVERY arrival, also one that draws no slide: after a window that holds nothing,
    "Show all dates" shows slide 1."""
    case, st = _session(TIMELINE_K2)
    book = tmp_path / case.files[0]
    book.write_bytes(pop.workbook(case.rows))
    title = 'form[action="/onepager/title"] button[type=submit]'
    window = 'form[action="/onepager/window"]'
    with _serve(create_app(st)) as base:
        page, errors = _open(browser, base + "/onepager", init=_AT_START)
        pages = _deck(page, "op")
        assert _arrived(page) == ("[]", "[]")
        page.click("#opPageNext")
        _shows(page, "op", pages, 2)
        # at submit time: a listener added AFTER the page's own stops the post and reads the store
        page.evaluate(
            "() => document.addEventListener('submit', (ev) => { if (!window.__hold) return;"
            " ev.preventDefault();"
            " window.__at_submit = JSON.stringify(Object.entries(sessionStorage)); })"
        )
        page.evaluate("() => { window.__hold = true; }")
        page.click(title)
        assert page.evaluate("() => window.__at_submit") == json.dumps(
            [[_AT, "1"]], separators=(",", ":")
        )
        page.evaluate("() => { window.__hold = false; }")
        with page.expect_navigation():
            page.click(title)
        _painted(page)
        assert _arrived(page) == (json.dumps([[_AT, "1"]], separators=(",", ":")), "[]")
        _shows(page, "op", pages, 2)
        page.reload()  # any other arrival: slide 1
        _painted(page)
        assert _arrived(page) == ("[]", "[]")
        _shows(page, "op", pages, 1)
        page.click("#opPageNext")
        with page.expect_navigation():
            page.set_input_files("#opFile", str(book))
        _painted(page)
        assert _arrived(page) == ("[]", "[]")
        _shows(page, "op", _deck(page, "op"), 1)
        # a stored index past the deck lands on its LAST slide — EVEN ones too (2 and 4 on a
        # deck of two: a modulo would land them on slide 1, where "7" cannot tell it from a clamp)
        for seeded, lands in (
            ("2", 2),
            ("4", 2),
            ("7", 2),
            ("x", 1),
            ("-1", 1),
            ("1.0", 1),
            ("0", 1),
        ):
            page.evaluate("([k, v]) => sessionStorage.setItem(k, v)", [_AT, seeded])
            page.reload()
            _painted(page)
            assert _arrived(page)[1] == "[]", seeded
            _shows(page, "op", pages, lands)
        # an arrival that draws no slide removes the key too
        page.click("#opPageNext")
        _shows(page, "op", pages, 2)
        page.fill(f"{window} input[name=start]", "1990-01-01")
        page.fill(f"{window} input[name=end]", "1990-01-02")
        with page.expect_navigation():
            page.click(f"{window} button[value=apply]")
        assert page.evaluate("() => !!document.getElementById('opHost')") is False
        assert _arrived(page) == (json.dumps([[_AT, "1"]], separators=(",", ":")), "[]")
        with page.expect_navigation():
            page.click(f"{window} button[value=clear]")
        _painted(page)
        assert _arrived(page) == ("[]", "[]")
        _shows(page, "op", pages, 1)
        _close(page)
    assert errors == []


@pytest.mark.parametrize("ident", [TIMELINE_K2, COMPARE_K3], ids=["timeline", "compare"])
def test_a_kept_index_past_the_deck_lands_on_its_last_slide(browser: Any, ident: str) -> None:
    """A178's R-45 / R-49 F9 (the clamp), on BOTH pages — a deck of two and a deck of three —
    each page's own line: a kept index inside the deck shows that slide (0 -> 1, 1 -> 2,
    ``K - 1`` -> K); one PAST it shows the LAST slide whatever the distance — ``K`` (one past),
    ``K + 1``, ``2K`` (a modulo would land it on slide 1) and ``1001``. Each is put in the store
    by the test and the page reloaded; each slide is judged by its painted keys, and the store
    is empty after every arrival."""
    case, st = _session(ident)
    p, path = _where(case.kind)
    key = f"sf-onepager-at:{path}"
    with _serve(create_app(st)) as base:
        page, errors = _open(browser, base + path)
        pages = _deck(page, p)
        k = len(pages)
        assert k == (3 if case.kind == "compare" else 2), k
        seeds = [(0, 1), (1, 2), (k - 1, k), (k, k), (k + 1, k), (2 * k, k), (1001, k)]
        for seeded, lands in seeds:
            page.evaluate("([k, v]) => sessionStorage.setItem(k, v)", [key, str(seeded)])
            page.reload()
            _painted(page)
            assert page.evaluate(_STORE) == "[]", seeded
            _shows(page, p, pages, lands)
        _close(page)
    assert errors == []


@pytest.mark.parametrize("ident", [TIMELINE_K2, COMPARE_K3], ids=["timeline", "compare"])
def test_every_arrival_removes_the_key_also_one_that_draws_no_slide(
    browser: Any, ident: str
) -> None:
    """A178's R-49 F7 on BOTH pages — the call is each page script's own, so each page is held:
    the key is read and removed at SCRIPT START, on every arrival, whatever the arrival then
    draws. From the deck's LAST slide (the store at document start: this page's ONE integer,
    ``K - 1``; after the arrival: nothing):

    * a window that holds NOTHING — the page draws no slide (no host);
    * a window that leaves ONE slide — the page draws it, with no pager (clamped to slide 1);
    * a key left in the store (put there by the test) when the list is CLEARED — the page holds
      no list at all.

    After each of the first two, "Show all dates" shows SLIDE 1 of the whole deck, the store
    empty at document start (by its painted keys: a key left behind would have shown slide K)."""
    case, st = _session(ident)
    p, path = _where(case.kind)
    key = f"sf-onepager-at:{path}"
    window = f'form[action="{path}/window"]'
    starts = sorted(r[3] for r in case.rows)
    finishes = sorted(r[4] for r in case.rows)
    with _serve(create_app(st)) as base:
        page, errors = _open(browser, base + path, init=_AT_START)
        pages = _deck(page, p)
        k = len(pages)
        assert k >= 3 if case.kind == "compare" else k == 2
        held = json.dumps([[key, str(k - 1)]], separators=(",", ":"))

        def from_the_last_slide(start: dt.date, end: dt.date) -> None:
            for _ in range(k - 1):
                page.click(f"#{p}PageNext")
            _shows(page, p, pages, k)
            page.fill(f"{window} input[name=start]", start.isoformat())
            page.fill(f"{window} input[name=end]", end.isoformat())
            with page.expect_navigation():
                page.click(f"{window} button[value=apply]")

        def all_dates() -> None:
            with page.expect_navigation():
                page.click(f"{window} button[value=clear]")
            _painted(page)
            assert _arrived(page) == ("[]", "[]")
            _shows(page, p, _deck(page, p), 1)
            assert _deck(page, p) == pages

        # a window that holds nothing: no slide, and the key is gone all the same
        from_the_last_slide(dt.date(1990, 1, 1), dt.date(1990, 1, 2))
        nothing = (page.evaluate("(p) => !!document.getElementById(p + 'Host')", p), _arrived(page))
        all_dates()
        # a window that leaves ONE slide: drawn, no pager, the key gone
        from_the_last_slide(starts[0], finishes[5])
        _painted(page)
        one = (
            _arrived(page),
            len(_deck(page, p)),
            page.evaluate("() => document.querySelectorAll('.op-pager').length"),
            page.evaluate(_KEYS, p) == _keys(_deck(page, p)[0]),
        )
        all_dates()
        # a key in the store when the list is cleared: no list, and the key is gone
        page.evaluate("([k, v]) => sessionStorage.setItem(k, v)", [key, "1"])
        with page.expect_navigation():
            page.click(f'form[action="{path}/clear"] button[type=submit]')
        cleared = (
            page.evaluate("(p) => !!document.getElementById(p + 'Host')", p),
            _arrived(page),
        )
        _close(page)
    assert errors == []
    assert nothing == (False, (held, "[]")), nothing
    assert one == ((held, "[]"), 1, 0, True), one
    assert cleared == (False, (json.dumps([[key, "1"]], separators=(",", ":")), "[]")), cleared


@pytest.mark.parametrize("ident", [TIMELINE_K2, COMPARE_K3], ids=["timeline", "compare"])
def test_each_of_the_pages_own_forms_keeps_the_slide_shown(browser: Any, ident: str) -> None:
    """The four forms R-45 names, on BOTH pages, from the deck's LAST slide: the title, the data
    date, a logic link added (the arrival lands on the links block) and the dates. Each arrival
    finds ONE integer under this page's own key and leaves none. The dates form is given a
    window that LEAVES ROWS OFF: the deck is then another deck, and the kept index is clamped to
    it. PRINTED UNDER THAT WINDOW: as many sheets as the windowed deck has slides, each with the
    line the server now writes (the windowed count — not the line of the whole list)."""
    case, st = _session(ident)
    p, path = _where(case.kind)
    held = json.dumps([[f"sf-onepager-at:{path}", "%d"]], separators=(",", ":"))
    with _serve(create_app(st)) as base:
        whole = _served_source(_get(base + path), p)
        page, errors = _open(browser, base + path, init=_AT_START)
        pages = _deck(page, p)
        k = len(pages)
        for _ in range(k - 1):
            page.click(f"#{p}PageNext")
        _shows(page, p, pages, k)

        def post(button: str) -> list[dict[str, Any]]:
            with page.expect_navigation():
                page.click(button)
            _painted(page)
            assert _arrived(page) == (held % (k - 1), "[]"), button
            return _deck(page, p)

        pages = post(f'form[action="{path}/title"] button[type=submit]')
        _shows(page, p, pages, k)
        pages = post(f'form[action="{path}/today"] button[value=apply]')
        _shows(page, p, pages, k)
        first, second = _keys(pages[k - 1])[:2]
        page.select_option(f"#{p}LinkFrom", first)
        page.select_option(f"#{p}LinkTo", second)
        pages = post(f"#{p}LinkForm button[type=submit]")
        assert page.url.endswith(f"#{p}Links")
        _shows(page, p, pages, k)
        drawn = page.evaluate(
            "(p) => document.querySelectorAll('#' + p + 'Host g.op-link').length", p
        )
        assert drawn == len(pages[k - 1]["links"]) == 1
        # the dates: from the list's first start to the middle of its finishes
        finishes = sorted(r[4] for r in case.rows)
        window = f'form[action="{path}/window"]'
        page.fill(f"{window} input[name=start]", min(r[3] for r in case.rows).isoformat())
        page.fill(f"{window} input[name=end]", finishes[len(finishes) // 3].isoformat())
        before = sum(len(one["items"]) for one in pages)
        pages = post(f"{window} button[value=apply]")
        cut = len(pages)
        assert 0 < sum(len(one["items"]) for one in pages) < before
        if cut > 1:
            _shows(page, p, pages, min(k, cut))
        else:
            assert page.evaluate("() => document.querySelectorAll('.op-pager').length") == 0
            assert page.evaluate(_KEYS, p) == _keys(pages[0])
        windowed = _served_source(_get(base + path), p)
        _print_starts(page)
        sheets = _sheets(page)
        _print_ends(page)
        _close(page)
    assert errors == []
    assert whole is not None and windowed is not None and windowed != whole
    assert len(sheets) == cut
    for at, sheet in enumerate(sheets):
        assert sheet["source"] == [[windowed, True, 0]], at
        assert sheet["keys"] == _keys(pages[at]) and len(sheet["strips"]) == 2, at


#: The four forms R-45 names, as their actions end under the page's own path. No other form of
#: the page keeps the slide shown.
KEPT_FORMS = ("title", "window", "today", "links")
#: Every form of the document, each given a ``submit`` event of its own with the store emptied
#: first: ``[action, the store as the page's own listener left it]``. The event is the test's —
#: it runs the page's listener and posts nothing.
_FORMS_AT_SUBMIT = """() => [...document.forms].map(f => {
  sessionStorage.clear();
  f.dispatchEvent(new Event('submit', {bubbles: true, cancelable: true}));
  const held = JSON.stringify(Object.entries(sessionStorage));
  sessionStorage.clear();
  return [f.getAttribute('action'), held];
})"""


@pytest.mark.parametrize("ident", [TIMELINE_LINKS, COMPARE_K3], ids=["timeline", "compare"])
def test_no_other_form_and_no_other_arrival_keeps_the_slide_shown(browser: Any, ident: str) -> None:
    """A178's R-45, the OTHER half ("any other arrival shows slide 1"), on BOTH pages, from the
    deck's LAST slide.

    AT SUBMIT, EVERY FORM OF THE PAGE, each by its own action: the store holds this page's one
    integer after the submit of a form whose action is the page's path + ``/title``, ``/window``,
    ``/today`` or ``/links`` (the add form and every remove / clear form of the link list post
    there), and NOTHING after any other — Clear, the upload(s), Swap prior and current, and the
    program's own forms in the page's chrome (language, target, wipe).

    AND THE ARRIVALS THEMSELVES, through the page's real controls: the language changed in the
    chrome comes back to this page, and (Compare) "Swap prior and current" lays the deck out
    anew — each arrival finds the store EMPTY when the document starts, and shows SLIDE 1 of a
    deck that still has two or more."""
    case, st = _session(ident)
    p, path = _where(case.kind)
    key = f"sf-onepager-at:{path}"
    with _serve(create_app(st)) as base:
        page, errors = _open(browser, base + path, init=_AT_START)
        pages = _deck(page, p)
        k = len(pages)
        assert k >= 2

        def last() -> None:
            for _ in range(k - 1):
                page.click(f"#{p}PageNext")
            _shows(page, p, pages, k)

        last()
        if case.kind == "compare":  # this pair carries no link: add one, so its remove form stands
            first, second = _pickable(page, p, pages[k - 1])[:2]
            page.select_option(f"#{p}LinkFrom", first)
            page.select_option(f"#{p}LinkTo", second)
            with page.expect_navigation():
                page.click(f"#{p}LinkForm button[type=submit]")
            _painted(page)
            pages = _deck(page, p)
            assert len(pages) == k
            _shows(page, p, pages, k)  # (one of the four: the slide was kept)
            with page.expect_navigation():
                page.goto(base + path)  # without the links block's fragment
            _painted(page)
            last()
        at_submit = [(str(action), str(held)) for action, held in page.evaluate(_FORMS_AT_SUBMIT)]
        assert _label(page, p) == f"Slide {k} of {k}" and page.url == base + path  # nothing posted
        # another arrival: the language, changed in the page's chrome, comes back to this page
        with page.expect_navigation():
            page.select_option("form.langform select[name=lang]", "es")
        _painted(page)
        assert page.url == base + path and page.evaluate("() => document.documentElement.lang") == (
            "es"
        )
        spanish = (_arrived(page), _label(page, p), page.evaluate(_KEYS, p))
        with page.expect_navigation():
            page.select_option("form.langform select[name=lang]", "en")
        _painted(page)
        swapped: list[dict[str, Any]] | None = None
        if case.kind == "compare":
            assert _deck(page, p) == pages
            last()
            with page.expect_navigation():
                page.click(f'form[action="{path}/swap"] button[type=submit]')
            _painted(page)
            assert page.url == base + path
            swapped = _deck(page, p)
            assert _arrived(page) == ("[]", "[]")  # nothing was stored at the swap's submit
            assert len(swapped) >= 2 and swapped != pages  # another deck, still paged
            _shows(page, p, swapped, 1)
        _close(page)
    assert errors == []
    kept = json.dumps([[key, str(k - 1)]], separators=(",", ":"))
    keeping = {f"{path}/{name}" for name in KEPT_FORMS}
    for action, held in at_submit:
        assert held == (kept if action in keeping else "[]"), (action, held)
    # the census is of the page's real forms: the four, and the others named above
    actions = {action for action, _ in at_submit}
    others = {f"{path}/clear", f"{path}/upload", "/language", "/target", "/session/wipe"}
    if case.kind == "compare":
        others.add(f"{path}/swap")
    assert keeping | others <= actions, sorted(actions)
    assert sum(action == f"{path}/links" for action, _ in at_submit) >= 2  # add + a link's remove
    assert len(at_submit) > len(keeping) + len(others) - 1
    assert spanish == (("[]", "[]"), f"Slide 1 of {k}", _keys(pages[0])), spanish[:2]


# ── LAW 1: the marks as text, the sentinel nowhere ────────────────────────────────────────────


def _rows(n: int, *, marked: bool) -> tuple[tuple[object, ...], ...]:
    """``n`` overlapping activities in one swimlane (130 need THREE slides at 5.0 pt), a sentinel
    in an UNSELECTED column G ("Owner") on every row; the LAST row — on the last slide — is a
    task in a swimlane of its own, both named with the marks (``marked``) or with
    :data:`PLAIN` (the control)."""
    start = dt.date(2027, 1, 4)
    out: list[tuple[object, ...]] = [(*HEAD6, "Owner")]
    for i in range(n):
        first = start + dt.timedelta(days=i % 3)
        last = first + dt.timedelta(days=60)
        out.append(
            (
                "Flight",
                1000 + i,
                f"Row {i:03d}",
                f"{first:%m/%d/%Y}",
                f"{last:%m/%d/%Y}",
                "",
                pop.SENTINEL,
            )
        )
    end, named = out[-1], MARKS if marked else PLAIN
    out[-1] = (named, end[1], f"{named} task", *end[3:])
    return tuple(out)


def _uploaded(n: int, *, marked: bool, kind: str = "timeline") -> Any:
    """The app after the list was loaded by the upload's own ACTION under its file name — as
    PRIOR and as CURRENT for ``kind`` "compare". Not through a BROWSER's upload: a browser writes a
    ``"`` in a file's name as ``%22`` (printed on this build: ``Area & %22Team%22 <b>'s.xlsx``),
    so the action is handed all five marks and a browser is not. (A hand-written multipart post
    with the raw ``"`` is handed all five too — measured, E-06-F2 — and the server keeps the
    name whole; this helper does not make one.)"""
    st = SessionState()
    st.onepager_today = TODAY
    name = FILE_MARKS if marked else "plain.xlsx"
    book = twin_xlsx(_rows(n, marked=marked), omit_blank=True)
    if kind == "timeline":
        onepager_actions.load_list(st, name, book, max_bytes=pop.MB)
        assert st.onepager is not None and not st.onepager_is_error, st.onepager_msg
        assert st.onepager.source == name
    else:
        for slot in ("prior", "current"):
            onepager_actions.load_compare(st, slot, f"{slot} {name}", book, max_bytes=pop.MB)
        assert not st.onepager_compare_is_error, st.onepager_compare_msg
        assert st.onepager_prior is not None and st.onepager_current is not None
        assert st.onepager_current.source == f"current {name}"
    return create_app(st)


_LAW1 = """(p) => {
  const sheets = document.querySelector('.op-print-pages');
  const titles = (root) => [...root.querySelectorAll('g.op-item > title, g.opc-item > title')]
    .map(t => t.textContent);
  return {
    b: document.querySelectorAll('b').length,
    sheet_b: sheets ? sheets.querySelectorAll('b').length : null,
    sheet_tags: sheets
      ? [...new Set([...sheets.querySelectorAll('*')].map(e => e.localName))].sort() : null,
    html: document.documentElement.outerHTML,
    text: document.documentElement.textContent,
    sheet_html: sheets ? sheets.outerHTML : null,
    sheet_text: sheets ? sheets.textContent : null,
    titles: titles(document.getElementById(p + 'Host')),
    lanes: [...document.querySelectorAll('#' + p + 'Host text.op-lane-name')]
      .map(t => t.textContent),
    sheet_titles: sheets ? [...sheets.querySelectorAll('.op-print-page')].map(titles) : null,
    lines: sheets ? [...sheets.querySelectorAll('.op-print-source')].map(s => s.textContent) : null,
  };
}"""


def _read(
    browser: Any, app: Any, kind: str = "timeline"
) -> tuple[dict[str, Any], dict[str, Any], str, int, list[str]]:
    """The page on its LAST slide, on screen and then with its sheets built: ``(screen, print,
    the source line as served, K, page errors)``."""
    p, path = _where(kind)
    with _serve(app) as base:
        source = _served_source(_get(base + path), p)
        assert source is not None
        page, errors = _open(browser, base + path)
        k = len(_deck(page, p))
        for _ in range(k - 1):
            page.click(f"#{p}PageNext")
        screen = page.evaluate(_LAW1, p)
        _print_starts(page)
        printed = page.evaluate(_LAW1, p)
        assert len(_sheets(page)) == k  # each sheet as the paper shows it (:func:`_on_paper`)
        _print_ends(page)
        _close(page)
    return dict(screen), dict(printed), source, k, errors


@pytest.mark.parametrize(
    ("kind", "n", "k"),
    [("timeline", 130, 3), ("timeline", 6, 1), ("compare", 130, 3), ("compare", 6, 1)],
    ids=[
        "timeline-three-slides",
        "timeline-one-slide",
        "compare-three-slides",
        "compare-one-slide",
    ],
)
def test_the_slides_and_the_sheets_carry_the_marks_as_text(
    browser: Any, kind: str, n: int, k: int
) -> None:
    """LAW 1, at K >= 2 and at K = 1, on both pages. A task and its swimlane named with the five
    marks (and a ``</script>``), in a FILE named with the five marks (a pair: BOTH files): the
    last slide and its sheet show both names whole, as TEXT — the page makes not one element
    more than the same list without the marks (``b`` counted on screen and in the sheets, and
    the sheets' kinds of element) — and each sheet's source line carries the file names whole.
    A sentinel in an UNSELECTED column on every row is in no byte of the page's DOM or of its
    sheets' (``outerHTML`` and ``textContent``), in any spelling; the marks ARE (the witness
    that the search can find)."""
    cleaned = onepager_actions.source_name(FILE_MARKS)
    assert cleaned == FILE_MARKS  # the server's name cleaner keeps this name whole (no slash)
    screen, printed, source, deck_k, errors = _read(
        browser, _uploaded(n, marked=True, kind=kind), kind
    )
    plain, plain_printed, plain_source, plain_k, plain_errors = _read(
        browser, _uploaded(n, marked=False, kind=kind), kind
    )
    assert errors == [] and plain_errors == []
    assert deck_k == plain_k == k
    name = f"{MARKS} task"
    squeezed = MARKS.replace(" ", "")
    # the names, whole, on the last slide and on its sheet (a tooltip begins with the name)
    tail = " — " if kind == "timeline" else " · "
    assert sum(t.startswith(name + tail) for t in screen["titles"]) == 1
    assert squeezed in "".join(screen["lanes"]).replace(" ", "")
    assert sum(t.startswith(name + tail) for t in printed["sheet_titles"][-1]) == 1
    assert not any(t.startswith(name) for page in printed["sheet_titles"][:-1] for t in page)
    # ... as text: not one element more than the plain list makes
    assert screen["b"] == plain["b"] and printed["b"] == plain_printed["b"]
    assert printed["sheet_b"] == plain_printed["sheet_b"] == 0
    assert printed["sheet_tags"] == plain_printed["sheet_tags"]  # no KIND of element more
    assert not {"b", "script"} & set(printed["sheet_tags"]) and "text" in printed["sheet_tags"]
    # the file names, whole, on every sheet's ONE source line — the line as served
    files = (
        f"Source: {FILE_MARKS} · {n} items"
        if kind == "timeline"
        else f"Prior: prior {FILE_MARKS} · Current: current {FILE_MARKS} · {n} rows"
        " · moves in calendar days"
    )
    assert re.fullmatch(re.escape(files) + r" · generated \d{4}-\d\d-\d\d by POLARIS²", source)
    assert printed["lines"] == [source] * k and plain_printed["lines"] == [plain_source] * k
    assert [ln.count(FILE_MARKS) for ln in printed["lines"]] == [1 if kind == "timeline" else 2] * k
    assert html.escape(FILE_MARKS, quote=False) in printed["sheet_html"]
    # the sentinel: in no byte, in no spelling; the marks are found by the same search
    spellings = {
        pop.SENTINEL,
        html.escape(pop.SENTINEL),
        html.escape(pop.SENTINEL, quote=False),
        pop.ESCAPED_SENTINEL,
        json.dumps(pop.SENTINEL)[1:-1],
        json.dumps(pop.SENTINEL)[1:-1].replace("<", "\\u003c"),
    }
    for where in ("html", "text", "sheet_html", "sheet_text"):
        for spelled in spellings:
            assert spelled not in screen["html" if where == "html" else "text"], (where, spelled)
            assert spelled not in printed[where], (where, spelled)
    assert name in printed["text"] and name in printed["sheet_text"]
    assert html.escape(name, quote=False) in printed["sheet_html"]


@pytest.mark.parametrize(
    ("kind", "line"),
    [
        ("timeline", "Source: plain.xlsx · 1 items · generated "),
        (
            "compare",
            "Prior: prior plain.xlsx · Current: current plain.xlsx · 1 rows"
            " · moves in calendar days · generated ",
        ),
    ],
    ids=["timeline", "compare"],
)
def test_a_list_of_one_item_prints_one_marked_sheet(browser: Any, kind: str, line: str) -> None:
    """The smallest list — ONE item, and a pair of one row — through the same page and print: no
    pager; one landscape sheet on Letter and on A4, both strips, the slide's one row, and the
    served source line (the exports' own wording for one: "1 items" / "1 rows")."""
    p, path = _where(kind)
    with _serve(_uploaded(1, marked=False, kind=kind)) as base:
        source = _served_source(_get(base + path), p)
        page, errors = _open(browser, base + path)
        pages = _deck(page, p)
        pagers = page.evaluate("() => document.querySelectorAll('.op-pager').length")
        _print_starts(page)
        sheets = _sheets(page)
        _print_ends(page)
        printed = {fmt: page.pdf(format=fmt) for fmt in ("Letter", "A4")}
        paper = {fmt: _pdf_sheets(data) for fmt, data in printed.items()}
        paints = {fmt: _pdf_paints(data) for fmt, data in printed.items()}
        _close(page)
    assert errors == [] and len(pages) == 1 and pagers == 0
    assert len(_keys(pages[0])) == 1 and len(pages[0]["items"]) == 1
    assert source is not None and source.startswith(line)
    assert len(sheets) == 1
    assert sheets[0]["order"] == ["mark", "slide", "source", "mark"]
    assert [m[1] for m in sheets[0]["strips"]] == ["Controlled Unclassified Information • CUI"] * 2
    assert sheets[0]["source"] == [[source, True, 0]] and sheets[0]["items"] == 1
    assert sheets[0]["keys"] == _keys(pages[0])
    for fmt in ("Letter", "A4"):
        assert len(paper[fmt]) == 1 and paper[fmt][0][0] > paper[fmt][0][1], (fmt, paper[fmt])
        assert len(paints[fmt]) == 1 and paints[fmt][0] >= 3 + 1, (fmt, paints[fmt])


# ── main's print guard (ADR-0566) over the deck ───────────────────────────────────────────────

#: Each print's own record, written by a ``beforeprint`` listener added AFTER the page's scripts
#: (so it runs after the deck's builder): ``[the body's op-paged class, sheets built]``.
_AT_PRINT = """() => { window.__sfAtPrint = [];
  addEventListener('beforeprint', () => window.__sfAtPrint.push([
    document.body.classList.contains('op-paged'),
    document.querySelectorAll('.op-print-pages .op-print-page').length])); }"""
#: the two faults the guard's judge names when the marking bars are not printed
_NO_BARS = ["no marking bar at the top of the sheet", "no marking bar at the bottom of the sheet"]


def _guarded_print(
    browser: Any, ident: str, formats: tuple[str, ...], css: Any = None
) -> tuple[int, str, list[tuple[str, list[str]]], list[list[Any]], list[str]]:
    """The deck page printed by a browser that is NOT shown to be Chromium (main's
    ``NOT_CHROMIUM`` init script: no ``userAgentData``, so ``printguard.js`` keeps the guard),
    ``css`` rewriting the served ``base.css`` in the page (a route, never the file). Returns
    ``(K, the marking, [(format, the guard's faults)], each print's record, page errors)``."""
    case, st = _session(ident)
    p, path = _where(case.kind)
    _cls, marking = _cui_marking(st)
    with _serve(create_app(st)) as base:
        context = browser.new_context(viewport={"width": 1500, "height": 950})
        context.add_init_script(NOT_CHROMIUM)
        page = context.new_page()
        rewriter = None
        if css is not None:
            rewriter = _rewriter(css)
            page.route(re.compile(r".*/static/base\.css(\?.*)?$"), rewriter)
        errors: list[str] = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.goto(base + path)
        # WL-1's handler ABORTS a stylesheet whose rewrite failed (its anchor moved) and keeps the
        # failure on itself: say THAT here, not the print faults of the page left without
        # ``base.css`` ("prints 3 sheets, not one" — measured, WP3-RV), which read as a LAW 1 fault
        if rewriter is not None and rewriter.failed:  # type: ignore[attr-defined]
            _close(page)
            failed = rewriter.failed[0]  # type: ignore[attr-defined]
            raise AssertionError(f"the page's rewrite failed: {failed!r}") from failed
        _painted(page)
        assert not _lifted(page), "the guard is lifted"
        assert _banner_text(page) == marking
        k = len(_deck(page, p))
        page.evaluate(_AT_PRINT)
        faults = []
        for fmt in formats:
            _sheets, found = _guard_faults(page.pdf(format=fmt), marking, NOTICE["en"])
            faults.append((fmt, found))
        at_print = page.evaluate("() => window.__sfAtPrint")
        _close(page)
    return k, marking, faults, at_print, errors


@pytest.mark.parametrize(
    ("ident", "k"),
    [(TIMELINE_K1, 1), (TIMELINE_K2, 2), (COMPARE_K3, 3)],
    ids=["timeline-k1", "timeline-k2", "compare-k3"],
)
def test_a_browser_not_shown_to_be_chromium_prints_the_deck_as_one_guarded_sheet(
    browser: Any, ident: str, k: int
) -> None:
    """Main's print guard (ADR-0566, R-70) over this deck: a browser not shown to be Chromium
    prints the One-Pager — at K = 1, 2 and 3, on Letter and A4 — as ONE sheet holding both
    marking bars and the notice and nothing else, judged by main's own ``_guard_faults``. The
    deck's print rule (``body.op-paged>:not(.op-print-pages){display:none!important}``) IS in
    effect at each print — the deck built its K sheets and set ``op-paged`` — and the guard's
    FORCE rules out-rank it (the mutation twin below takes them out: red by name)."""
    found, _marking, faults, at_print, errors = _guarded_print(browser, ident, ("Letter", "A4"))
    assert errors == [] and found == k
    assert at_print == [[True, k], [True, k]], at_print
    assert faults == [("Letter", []), ("A4", [])], faults


def test_mutation_the_guards_force_rules_removed_hide_the_bars_on_the_deck(browser: Any) -> None:
    """The twin, red by name: ``base.css`` served WITHOUT R-70's force rules (the
    ``@layer sf-print-guard`` block and the unlayered force rule, removed in the page by main's
    own mutation helpers) — the deck's print rule hides both marking bars, the notice alone
    prints. The deck test above is what this proves able to fail."""
    found, _marking, faults, at_print, errors = _guarded_print(
        browser,
        TIMELINE_K2,
        ("Letter",),
        css=lambda c: _force_removed(_no_layer(c), _FORCE_UNLAYERED),
    )
    assert errors == [] and found == 2 and at_print == [[True, 2]], at_print
    assert faults == [("Letter", _NO_BARS)], faults


def test_without_the_layer_the_unlayered_force_alone_holds_on_the_deck(browser: Any) -> None:
    """A browser that does not parse ``@layer`` drops the guard's ``@layer sf-print-guard``
    block (simulated here: ``base.css`` served without it, by main's own helper): the UNLAYERED,
    id-boosted force rule (1,2,2) must then hold the two marking bars against the deck's print
    rule (0,2,1) on its own — the property that browser depends on. The two-copy test above
    cannot show it: with either copy alone the bars still print. Red by name when the unlayered
    force rule is removed as well (the lead's R-73 check, 2026-12-09)."""
    found, _marking, faults, at_print, errors = _guarded_print(
        browser, TIMELINE_K2, ("Letter",), css=_no_layer
    )
    assert errors == [] and found == 2 and at_print == [[True, 2]], at_print
    assert faults == [("Letter", [])], faults


# ── the pager in every theme ──────────────────────────────────────────────────────────────────

_PAGER_INK = r"""() => {
  const parse = c => { const m = (c || '').match(/[\d.]+/g);
    return [+m[0], +m[1], +m[2], m.length > 3 ? +m[3] : 1]; };
  const over = (top, under) => { const a = top[3];
    return [0, 1, 2].map(i => top[i] * a + under[i] * (1 - a)).concat([1]); };
  // the ground an element stands on: every ancestor's background, composited from the root down
  const ground = (el) => { const chain = [];
    for (let e = el; e; e = e.parentElement)
      chain.unshift(parse(getComputedStyle(e).backgroundColor));
    return chain.reduce((under, top) => over(top, under), [255, 255, 255, 1]); };
  const read = (el) => { const g = ground(el);
    return [over(parse(getComputedStyle(el).color), g), g]; };
  const box = (el) => { const r = el.getBoundingClientRect();
    return [r.left, r.top, r.right, r.bottom]; };
  return {
    of: read(document.getElementById('opPageOf')),
    next: read(document.getElementById('opPageNext')),
    pager: box(document.getElementById('opPager')), svg: box(document.querySelector('#opHost svg')),
    theme: document.documentElement.getAttribute('data-theme'),
    focus: (() => { const b = document.getElementById('opPageNext'); b.focus();
      const s = getComputedStyle(b); return [s.outlineStyle, parseFloat(s.outlineWidth)]; })(),
  };
}"""


def _contrast(ink: list[float], ground: list[float]) -> float:
    def lum(c: list[float]) -> float:
        def channel(v: float) -> float:
            v /= 255.0
            return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4

        return 0.2126 * channel(c[0]) + 0.7152 * channel(c[1]) + 0.0722 * channel(c[2])

    hi, lo = sorted((lum(ink), lum(ground)), reverse=True)
    return (hi + 0.05) / (lo + 0.05)


@pytest.mark.parametrize("theme", THEMES)
def test_the_pager_reads_in_every_theme(browser: Any, theme: str) -> None:
    """The pager in each of the four themes: its count and its live button are at least 4.5:1
    on the ground they stand on (every ancestor's background composited), its box lies BELOW the
    slide's (off the slide), and a focused button shows a focus ring."""
    _, st = _session(TIMELINE_K2)
    with _serve(create_app(st)) as base:
        page, errors = _open(browser, base + "/onepager", theme=theme)
        page.keyboard.press("Tab")  # keyboard modality: :focus-visible
        found = page.evaluate(_PAGER_INK)
        _close(page)
    assert errors == [] and found["theme"] == theme
    for part in ("of", "next"):
        ink, ground = found[part]
        assert _contrast(ink, ground) >= 4.5, (theme, part, ink, ground)
    assert found["pager"][1] >= found["svg"][3], (found["pager"], found["svg"])
    assert found["focus"][0] == "solid" and found["focus"][1] >= 2, found["focus"]
