"""A browser that cannot mark every printed sheet prints ONE sheet that says so (Law 1).

R-69 / ADR-0566. ADR-0565 marks every printed sheet of a POLARIS page by drawing the marking in
the ``@page`` margin boxes — a Chromium feature. A browser that does not paint margin boxes prints
the two in-flow marking bars on the FIRST and LAST sheet only, the sheets between them unmarked.
So ``base.css`` now prints, by default, ONE sheet: the two bars (the session's own marking text)
and a notice in the session's language — "This browser cannot mark every printed sheet. Print this
page from Microsoft Edge or Google Chrome." — and nothing of the page's content.
``static/printguard.js`` lifts that guard (``html.sf-print-marks``) only where the browser SHOWS
it is Chromium-based: a ``Chromium`` entry, version 131 or later, in
``navigator.userAgentData.brands``.

There is no Firefox or Safari here. A browser that is not shown to be Chromium is SIMULATED in
Chromium by an init script that deletes ``Navigator.prototype.userAgentData`` before any page
script runs (Firefox and Safari have no ``userAgentData``); Chromium still paints its margin boxes
on that sheet, so the check reads the CONTENT AREA, which is what a browser without margin boxes
prints: the top bar first, the bottom bar last, the notice between them, nothing else — and the
margin bands hold nothing but the marking.

THE PAPER IS READ with ADR-0565's std-lib reader (``_Paper`` in
``test_cui_marking_every_sheet_browser``), never poppler. The pages: ``/help`` (21 or 22 Letter
sheets, by the fonts) and the One-Pager with a date window that holds nothing (several sheets);
Letter and A4; CUI, UNCLASSIFIED and Spanish sessions; four themes, background graphics off and
on; the boot screen and the home page; scripting off.

With the guard LIFTED (Chromium, as served) the print is the print without this change, sheet for
sheet: the same page is printed, then the change is taken out of it in place — its two
``base.css`` rules, the notice, the class — and printed again; every text line, glyph size, fill
alpha, glyph run and filled shape of every sheet must match. The machine's telemetry HUD prints on
every sheet and changes every two seconds, so ``/api/system`` answers both prints with ONE
response. The screen is unchanged in Chromium and in the simulated browser: every element's box
and computed style, with the change and without it, in one synchronous step.

Mutation twins, red by name: the guard never set (the script lifts it everywhere; the CSS guard
removed), the guard set in Chromium too (the script never lifts it), the notice without the
marking, the guard served outside print (the screen).

The only skip is the suite's own module gate (no Python ``playwright``: the non-browser matrix);
CI's browser job installs it and fails on any skip.
"""

from __future__ import annotations

import re
import socket
import threading
import time
import urllib.parse
import urllib.request
from collections.abc import Callable, Iterator
from dataclasses import replace
from typing import Any

import pytest

from reports import page_space_population as pop
from schedule_forensics.ai.backend import AIConfig, Classification
from schedule_forensics.web import i18n
from schedule_forensics.web.app import SessionState, create_app
from schedule_forensics.web.htmlkit import CUI_MARKING, UNCLASSIFIED_MARKING
from web.browser_chrome import chrome_kwargs
from web.test_cui_marking_every_sheet_browser import (
    EMPTY_WINDOW,
    FORMATS,
    MARGIN_PT,
    THEMES,
    _at_margin,
    _composite,
    _contrast,
    _dialog_pdf,
    _norm,
    _Paper,
    _Sheet,
    _shown_rgb,
    _whole,
)

#: What the ONE sheet says, per language — written here, not read from the product: the test
#: states what the paper must say.
NOTICE = {
    "en": "This browser cannot mark every printed sheet. Print this page from Microsoft Edge or "
    "Google Chrome.",
    "es": "Este navegador no puede marcar cada hoja impresa. Imprima esta página desde Microsoft "
    "Edge o Google Chrome.",
    "fr": "Ce navigateur ne peut pas marquer chaque feuille imprimée. Imprimez cette page depuis "
    "Microsoft Edge ou Google Chrome.",
    "de": "Dieser Browser kann nicht jedes gedruckte Blatt kennzeichnen. Drucken Sie diese Seite "
    "aus Microsoft Edge oder Google Chrome.",
    "pt": "Este navegador não consegue marcar todas as folhas impressas. Imprima esta página a "
    "partir do Microsoft Edge ou do Google Chrome.",
}
#: A browser with no ``navigator.userAgentData`` (Firefox, Safari), simulated in Chromium.
NOT_CHROMIUM = "delete Navigator.prototype.userAgentData;"
#: (path, the fewest sheets it prints with the guard lifted — the defect needs several)
PAGES = {"/help": 10, "/onepager?empty-window": 3}
#: the class printguard.js sets where the guard is lifted
LIFTED = "sf-print-marks"


# ── the served session ────────────────────────────────────────────────────────────────────────


def _free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return int(s.getsockname()[1])


@pytest.fixture(scope="module")
def served() -> Iterator[tuple[str, SessionState]]:
    pytest.importorskip("playwright", reason="playwright not installed (runtime stays stdlib-only)")
    import uvicorn

    case = next(c for c in pop.timeline_cases() if c.ident == "timeline-005-dense+long-tasks")
    st = pop.session(case)
    st.onepager_today = case.today
    app = create_app(st)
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


def _rewriter(rewrite: Callable[[str], str]) -> Callable[[Any], None]:
    """A route handler serving the fetched body through ``rewrite`` (ONE argument: playwright
    passes the request too to a handler that takes two)."""

    def serve(route: Any) -> None:
        # WL-1 (STAGE-E-WORKLIST BACKLOG): an exception in a route handler never reaches the test
        # — playwright only logs it, leaves the route unanswered, and the page's ``goto`` times
        # out after 30 s (and the next tests cascade). A rewrite that fails (its anchor moved: a
        # ``_force_removed`` assertion) is kept on the handler instead, the request is ABORTED
        # (``goto`` fails at once) and ``_open`` raises the CAUSE.
        try:
            response = route.fetch()
            body = rewrite(response.text())
        except Exception as error:
            serve.failed.append(error)  # type: ignore[attr-defined]
            route.abort()
            return
        route.fulfill(response=response, body=body)

    serve.failed = []  # type: ignore[attr-defined]
    return serve


def _open(
    browser: Any,
    base: str,
    path: str,
    *,
    theme: str = "console",
    chromium: bool = True,
    script: bool = True,
    init: str | None = None,
    css: Callable[[str], str] | None = None,
    guard_js: Callable[[str], str] | None = None,
) -> Any:
    """``path`` in a new context. ``chromium=False`` simulates a browser with no
    ``userAgentData``; ``script=False`` turns scripting off; ``init`` is one more init script;
    ``css`` / ``guard_js`` rewrite the served ``base.css`` / ``printguard.js`` IN THE PAGE (a route,
    never the file on disk). ``/api/system`` answers every poll with its first response."""
    ctx = browser.new_context(viewport={"width": 1500, "height": 950}, java_script_enabled=script)
    ctx.add_init_script(f"try{{localStorage.setItem('sf-theme','{theme}')}}catch(e){{}}")
    if not chromium:
        ctx.add_init_script(NOT_CHROMIUM)
    if init is not None:
        ctx.add_init_script(init)
    page = ctx.new_page()
    frozen: list[str] = []

    def system(route: Any) -> None:
        if not frozen:
            frozen.append(route.fetch().text())
        route.fulfill(status=200, content_type="application/json", body=frozen[0])

    page.route(re.compile(r".*/api/system(\?.*)?$"), system)
    handlers = []
    for pattern, rewrite in (
        (r".*/static/base\.css(\?.*)?$", css),
        (r".*/static/printguard\.js(\?.*)?$", guard_js),
    ):
        if rewrite is not None:
            handlers.append(_rewriter(rewrite))
            page.route(re.compile(pattern), handlers[-1])
    stopped: Exception | None = None
    try:
        _navigate(page, base, path, script, theme)
    except Exception as error:  # re-raised below, unless a failed rewrite caused it
        stopped = error
    failed = [e for h in handlers for e in h.failed]  # type: ignore[attr-defined]
    if failed:  # the rewrite failed: say THAT, not the abort it caused (WL-1)
        raise AssertionError(f"the page's rewrite failed: {failed[0]!r}") from failed[0]
    if stopped is not None:
        raise stopped
    return page


def _navigate(page: Any, base: str, path: str, script: bool, theme: str) -> None:
    """Open ``path`` on ``page`` (the part of :func:`_open` that a failed rewrite can break)."""
    if path == "/onepager?empty-window":
        page.goto(base + "/onepager")
        page.wait_for_load_state("networkidle")
        form = 'form[action="/onepager/window"]'
        page.fill(f"{form} input[name=start]", EMPTY_WINDOW[0])
        page.fill(f"{form} input[name=end]", EMPTY_WINDOW[1])
        with page.expect_navigation():
            page.click(f"{form} button[value=apply]")
        assert page.evaluate("() => !document.getElementById('opHost')"), "the window drew a slide"
    else:
        if path == "/onepager":
            # 2026-12-09 (R-72): the module's session is shared, and the "?empty-window" cases set
            # its date window (the session keeps it). "/onepager" names the DEFAULT One-Pager: clear
            # the window through the route they set it by, whatever ran before, and check it drew
            # a slide (the empty window draws none).
            _clear_window(base)
        page.goto(base + path)
        if path == "/onepager":
            assert page.evaluate("() => !!document.getElementById('opHost')"), "no slide drawn"
    page.wait_for_load_state("networkidle")
    if script:
        assert page.evaluate("document.documentElement.dataset.theme") == theme


def _clear_window(base: str) -> None:
    """``POST /onepager/window`` with ``action=clear``: the One-Pager shows all dates again."""
    body = urllib.parse.urlencode({"action": "clear"}).encode()
    with urllib.request.urlopen(base + "/onepager/window", body, timeout=30) as reply:
        assert reply.status == 200, reply.status


def _lifted(page: Any) -> bool:
    return bool(page.evaluate(f"document.documentElement.classList.contains('{LIFTED}')"))


def _banner_text(page: Any) -> str:
    texts = page.evaluate(
        "[...document.querySelectorAll('body > .cui-banner')].map(e => e.textContent)"
    )
    assert len(texts) == 2 and texts[0] == texts[1], texts
    return str(texts[0])


# ── the check: ONE sheet, the two bars, the notice, nothing else ─────────────────────────────


def _legibility(sheet: _Sheet, y: float, ink: tuple[float, float, float]) -> float:
    """The contrast of the line at ``y`` AS PRINTED (ADR-0565's rule): its ink composited at its
    lowest fill alpha over the ground under it (the last shape filled across it, else paper)."""
    grounds = [rgb for t0, t1, rgb in sheet.fills if t0 <= y <= t1]
    ground = grounds[-1] if grounds else (1.0, 1.0, 1.0)
    printed = _composite(ink, sheet.alphas[y], ground)
    return _contrast(printed, ground)


def _guard_faults(pdf: bytes, marking: str, notice: str) -> tuple[list[_Sheet], list[str]]:
    """The guard's sheet, read from the paper: exactly ONE sheet; its content area's first line is
    the marking bar and its last line is the marking bar (what a browser without margin boxes
    shows); every line between them is the notice, and nothing else; the margin bands hold
    nothing but the marking (Chromium's margin boxes); the bars and the notice print at 4.5:1 or
    more. Returns the sheets and every fault, by name."""
    sheets = _Paper(pdf).sheets
    bar, said = _norm(marking), _norm(notice)
    if len(sheets) != 1:
        faults = [f"prints {len(sheets)} sheets, not one"]
        everything = "".join(_norm(t) for s in sheets for t, _ink in s.lines.values())
        if said not in everything:
            faults.append("no notice on any sheet")
        return sheets, faults
    (sheet,) = sheets
    faults = []
    ordered = sorted(sheet.lines.items())
    inside = [(y, t, ink) for y, (t, ink) in ordered if MARGIN_PT <= y <= sheet.height - MARGIN_PT]
    for y, (text, _ink) in ordered:
        if (y < MARGIN_PT or y > sheet.height - MARGIN_PT) and _norm(text) != bar:
            faults.append(f"the margin holds {text!r}")
    texts = [_norm(t) for _y, t, _ink in inside]
    rest = list(inside)
    if texts[:1] == [bar]:
        rest = rest[1:]
    else:
        faults.append("no marking bar at the top of the sheet")
    if texts[-1:] == [bar] and len(texts) > 1:
        rest = rest[:-1]
    else:
        faults.append("no marking bar at the bottom of the sheet")
    held = "".join(_norm(t) for _y, t, _ink in rest)
    if said in held:
        extra = held.replace(said, "", 1)
        if extra:
            faults.append(f"the sheet holds more than the notice: {extra[:80]}")
    else:
        faults.append("no notice on the sheet")
        if held:
            faults.append(f"the sheet holds more than the notice: {held[:80]}")
    for y, text, ink in inside:
        ratio = _legibility(sheet, y, ink)
        if ratio < 4.5:
            faults.append(f"{text[:24]!r} is illegible: ink {_shown_rgb(ink)}, {ratio:.1f}:1")
    return sheets, faults


def _judge(page: Any, fmt: str, notice: str, *, at: object, backgrounds: bool = False) -> None:
    """THE CHECK on a page the browser has not shown to be Chromium."""
    assert not _lifted(page), (at, "the guard is lifted")
    marking = _banner_text(page)
    _sheets, faults = _guard_faults(
        page.pdf(format=fmt, print_background=backgrounds), marking, notice
    )
    assert not faults, (at, faults)


# ── the contract: not shown to be Chromium → ONE sheet ───────────────────────────────────────


@pytest.mark.parametrize("fmt", FORMATS)
@pytest.mark.parametrize("path", list(PAGES))
def test_a_browser_not_shown_to_be_chromium_prints_one_sheet(
    browser: Any, served: tuple[str, SessionState], path: str, fmt: str
) -> None:
    base, _st = served
    page = _open(browser, base, path, chromium=False)
    assert _banner_text(page) == CUI_MARKING
    _judge(page, fmt, NOTICE["en"], at=(path, fmt))
    page.context.close()


@pytest.mark.parametrize("path", ["/launch", "/"])
def test_every_polaris_page_carries_the_guard(
    browser: Any, served: tuple[str, SessionState], path: str
) -> None:
    """The boot screen (its own document, ``launch.py``, its own grey ink on a dark ground) and
    the home page, background graphics off and on."""
    base, _st = served
    page = _open(browser, base, path, chromium=False)
    for backgrounds in (False, True):
        _judge(page, "Letter", NOTICE["en"], at=(path, backgrounds), backgrounds=backgrounds)
    page.context.close()


def test_an_unclassified_session_prints_its_own_marking_on_the_one_sheet(
    browser: Any, served: tuple[str, SessionState]
) -> None:
    base, st = served
    before = st.ai_config
    st.ai_config = replace(before, classification=Classification.UNCLASSIFIED)
    try:
        page = _open(browser, base, "/help", chromium=False)
        assert _banner_text(page) == UNCLASSIFIED_MARKING
        _judge(page, "Letter", NOTICE["en"], at="UNCLASSIFIED")
        page.context.close()
    finally:
        st.ai_config = before


def test_a_spanish_session_prints_the_notice_in_spanish(
    browser: Any, served: tuple[str, SessionState]
) -> None:
    """The bars keep the standard wording (``data-no-i18n``); the notice is the session's
    language, rendered by the server."""
    base, st = served
    before = st.language
    st.language = "es"
    try:
        page = _open(browser, base, "/onepager?empty-window", chromium=False)
        assert page.evaluate("document.documentElement.lang") == "es"
        assert _banner_text(page) == CUI_MARKING
        _judge(page, "A4", NOTICE["es"], at="es")
        page.context.close()
    finally:
        st.language = before


@pytest.mark.parametrize("theme", THEMES)
def test_the_one_sheet_is_legible_in_every_theme(
    browser: Any, served: tuple[str, SessionState], theme: str
) -> None:
    base, _st = served
    page = _open(browser, base, "/help", theme=theme, chromium=False)
    for backgrounds in (False, True):
        _judge(page, "Letter", NOTICE["en"], at=(theme, backgrounds), backgrounds=backgrounds)
    page.context.close()


def test_scripting_off_keeps_the_guard_even_in_chromium(
    browser: Any, served: tuple[str, SessionState]
) -> None:
    """FAIL CLOSED: with scripting off nothing shows the browser is Chromium, so even Chromium
    prints the one sheet (the cost of failing closed, ADR-0566)."""
    base, _st = served
    page = _open(browser, base, "/help", script=False)
    _judge(page, "Letter", NOTICE["en"], at="scripting off")
    page.context.close()


def _brands(*pairs: tuple[str, str]) -> str:
    """An init script that makes ``navigator.userAgentData.brands`` exactly ``pairs``."""
    listed = ",".join(f'{{brand:"{b}",version:"{v}"}}' for b, v in pairs)
    return (
        "Object.defineProperty(Navigator.prototype,'userAgentData',{configurable:true,"
        f"get(){{return {{brands:[{listed}],mobile:false,platform:'Windows'}}}}}});"
    )


@pytest.mark.parametrize(
    ("brands", "lifted"),
    [
        ((("Microsoft Edge", "158"), ("Chromium", "158"), ("Not.A/Brand", "24")), True),
        ((("Not.A/Brand", "24"), ("Chromium", "131"), ("Google Chrome", "131")), True),
        ((("Chromium", "130"), ("Google Chrome", "130")), False),
        ((("Google Chrome", "158"), ("Not.A/Brand", "24")), False),
        ((), False),
    ],
    ids=["edge-158", "chrome-131", "chromium-130", "no-chromium-brand", "no-brands"],
)
def test_only_a_chromium_brand_at_131_or_later_lifts_the_guard(
    browser: Any,
    served: tuple[str, SessionState],
    brands: tuple[tuple[str, str], ...],
    lifted: bool,
) -> None:
    """The script's one decision, on the brand lists it can meet: a ``Chromium`` entry at 131
    (margin boxes) or later lifts the guard; an older Chromium, a list without ``Chromium`` and an
    empty list keep it."""
    base, _st = served
    page = _open(browser, base, "/help", init=_brands(*brands))
    assert _lifted(page) is lifted, (brands, _lifted(page))
    page.context.close()


#: E-01-F1 (stage E, the verifier's m12): the floor is a NUMBER, 131 — compared as one. Each row is
#: worked by hand from that number alone, never from the script: a version below 131 keeps the
#: guard however its digits sort as text ("99", "90" and "9" all sort AFTER "131" as strings), a
#: version of four digits or a dotted full version number at or past it lifts it ("1000" sorts
#: BEFORE "131" as a string), and a version that is missing or empty is no number at all, so the
#: guard stays.
VERSIONS = [
    ("99", False),
    ("90", False),
    ("9", False),
    ("", False),
    ("130.9", False),
    ("131.0.6778.86", True),
    ("200", True),
    ("1000", True),
]


@pytest.mark.parametrize(
    ("version", "lifted"), VERSIONS, ids=[f"version-{v or 'empty'}" for v, _ in VERSIONS]
)
def test_the_chromium_version_is_compared_as_a_number_not_as_text(
    browser: Any, served: tuple[str, SessionState], version: str, lifted: bool
) -> None:
    """A real ``Chromium`` brand whose version sorts one way as a number and the other as text.
    Where the guard stays it prints ONE sheet (the bars and the notice: :func:`_judge`); where it
    lifts the class is on ``<html>``.

    Red under the mutant that compares the version as text (``String(version) >= "131"``): Chromium
    99 / 90 / 9 then LIFT the guard (they sort after "131") and 1000 keeps it."""
    base, _st = served
    page = _open(browser, base, "/help", init=_brands(("Chromium", version)))
    assert _lifted(page) is lifted, (version, _lifted(page))
    if not lifted:
        _judge(page, "Letter", NOTICE["en"], at=version)
    page.context.close()


#: E-01-F2 (stage E, the verifier's m5): "an exception keeps the guard". Each shape throws while the
#: script reads what the browser says it is — at the property, at the list's length, at an entry.
THROWS = {
    "the-property-getter-throws": (
        "Object.defineProperty(Navigator.prototype,'userAgentData',{configurable:true,"
        "get(){throw new Error('no brands')}});"
    ),
    "the-length-getter-throws": (
        "Object.defineProperty(Navigator.prototype,'userAgentData',{configurable:true,"
        "get(){return {brands:{get length(){throw new Error('no length')}}}}});"
    ),
    "an-entry-getter-throws": (
        "Object.defineProperty(Navigator.prototype,'userAgentData',{configurable:true,"
        "get(){const brands={length:1};"
        "Object.defineProperty(brands,'0',{get(){throw new Error('no entry')}});"
        "return {brands}}});"
    ),
}


@pytest.mark.parametrize("shape", list(THROWS))
def test_an_exception_while_reading_the_browser_keeps_the_guard(
    browser: Any, served: tuple[str, SessionState], shape: str
) -> None:
    """Fail CLOSED (``printguard.js``: "an exception ... the class is never set and the guard
    stays"): a browser whose ``userAgentData`` throws is not shown to be Chromium, so it prints
    ONE sheet — the two bars and the notice — not the page with its middle sheets unmarked.

    Red under the mutant whose ``catch`` block LIFTS the guard (fail open): /help then prints
    every sheet and no sheet carries the notice."""
    base, _st = served
    page = _open(browser, base, "/help", init=THROWS[shape])
    _judge(page, "Letter", NOTICE["en"], at=shape)
    page.context.close()


# ── the guard lifted (Chromium): the print is the print without this change ──────────────────


#: Take ADR-0566's change out of the page IN PLACE: its two base.css rules, the notice, the class.
_STRIP = """() => {
  const sheet = [...document.styleSheets].find(s => (s.href || '').includes('/static/base.css'));
  const rules = [...sheet.cssRules].map((r, i) => [i, r.cssText])
    .filter(([, text]) => text.includes('sf-print'));
  rules.slice().reverse().forEach(([i]) => sheet.deleteRule(i));
  const notes = [...document.querySelectorAll('.sf-print-guard')];
  notes.forEach(n => n.remove());
  const had = document.documentElement.classList.contains('sf-print-marks');
  document.documentElement.classList.remove('sf-print-marks');
  return [rules.length, notes.length, had];
}"""


def _paper_key(sheet: _Sheet) -> tuple[Any, ...]:
    """Everything the reader recovers of a sheet, rounded to 0.01 pt."""

    def r(v: float) -> float:
        return round(v, 2)

    return (
        r(sheet.height),
        sorted(sheet.lines.items()),
        sorted(sheet.sizes.items()),
        sorted(sheet.alphas.items()),
        [(r(a), r(b), ink) for a, b, ink in sheet.fills],
        [(o, r(x), r(t)) for o, x, t in sheet.runs],
        [(o, r(a), r(b), r(c), r(d)) for o, a, b, c, d in sheet.paints],
    )


def _paper_differences(served_pdf: bytes, without_pdf: bytes) -> list[str]:
    a, b = _Paper(served_pdf).sheets, _Paper(without_pdf).sheets
    if len(a) != len(b):
        return [f"prints {len(a)} sheets; without the guard the page prints {len(b)}"]
    return [
        f"sheet {i} of {len(a)} differs"
        for i, (x, y) in enumerate(zip(a, b, strict=True), 1)
        if _paper_key(x) != _paper_key(y)
    ]


def _print_twice(page: Any, fmt: str) -> tuple[bytes, bytes]:
    """The page as served, then the same page with the change taken out of it."""
    served_pdf = page.pdf(format=fmt)
    rules, notes, _had = page.evaluate(_STRIP)
    assert (rules, notes) == (2, 1), ("the change is not where the strip expects it", rules, notes)
    return served_pdf, page.pdf(format=fmt)


@pytest.mark.parametrize("fmt", FORMATS)
@pytest.mark.parametrize("path", list(PAGES))
def test_chromium_prints_every_sheet_as_before(
    browser: Any, served: tuple[str, SessionState], path: str, fmt: str
) -> None:
    base, _st = served
    page = _open(browser, base, path)
    assert _lifted(page), "Chromium did not lift the guard"
    served_pdf, without_pdf = _print_twice(page, fmt)
    assert len(_Paper(served_pdf).sheets) >= PAGES[path], (path, "too few sheets")
    assert not _paper_differences(served_pdf, without_pdf), (path, fmt)
    page.context.close()


# ── the screen: unchanged, in Chromium and in a browser that is not ─────────────────────────


#: every element's box and computed style (the notice left out: it is what the change adds) — and
#: the root's and body's ``::before``/``::after`` (ADR-0565's snapshot, the notice filtered)
_SNAPSHOT = """() => [...document.querySelectorAll('*')]
    .filter(e => !e.classList.contains('sf-print-guard')).map(e => [e, null])
    .concat([document.documentElement, document.body].flatMap(e =>
      ['::before', '::after'].map(p => [e, p])))
    .map(([e, pseudo]) => {
  const r = e.getBoundingClientRect(), c = getComputedStyle(e, pseudo);
  let text = pseudo ? pseudo : [r.x, r.y, r.width, r.height].join(',');
  for (let i = 0; i < c.length; i++) text += ';' + c[i] + ':' + c.getPropertyValue(c[i]);
  let h = 2166136261;
  for (let i = 0; i < text.length; i++) h = Math.imul(h ^ text.charCodeAt(i), 16777619) >>> 0;
  return e.tagName + (pseudo || '') + '#' + c.length + '#' + h;
})"""
#: the change out and back IN ONE synchronous step: rules, notice and class restored as they were
_OUT_AND_BACK = """() => {
  const snap = %SNAPSHOT%;
  const sheet = [...document.styleSheets].find(s => (s.href || '').includes('/static/base.css'));
  const note = document.querySelector('.sf-print-guard');
  const shown = getComputedStyle(note).display;
  const a = snap();
  const rules = [...sheet.cssRules].map((r, i) => [i, r.cssText])
    .filter(([, text]) => text.includes('sf-print'));
  rules.slice().reverse().forEach(([i]) => sheet.deleteRule(i));
  const parent = note.parentNode, next = note.nextSibling;
  note.remove();
  const had = document.documentElement.classList.contains('sf-print-marks');
  document.documentElement.classList.remove('sf-print-marks');
  const b = snap();
  rules.forEach(([i, text]) => sheet.insertRule(text, i));
  parent.insertBefore(note, next);
  if (had) document.documentElement.classList.add('sf-print-marks');
  return [a, b, snap(), rules.length, shown];
}""".replace("%SNAPSHOT%", _SNAPSHOT.strip())


def _screen_unchanged(page: Any, at: object) -> None:
    with_change, without, restored, rules, shown = page.evaluate(_OUT_AND_BACK)
    assert rules == 2, ("the change is not where the screen check expects it", rules)
    assert shown == "none", (at, "the notice is on the screen", shown)
    assert len(with_change) == len(without) > 500, (len(with_change), len(without))
    changed = [i for i, (a, b) in enumerate(zip(with_change, without, strict=True)) if a != b]
    first = [with_change[i] for i in changed[:3]]
    assert not changed, (at, "the screen changes", len(changed), first)
    assert restored == with_change


@pytest.mark.parametrize("chromium", [True, False], ids=["chromium", "not-chromium"])
@pytest.mark.parametrize("theme", THEMES)
def test_the_screen_is_unchanged(
    browser: Any, served: tuple[str, SessionState], theme: str, chromium: bool
) -> None:
    base, _st = served
    page = _open(browser, base, "/help", theme=theme, chromium=chromium)
    assert _lifted(page) is chromium
    _screen_unchanged(page, (theme, chromium))
    page.context.close()


# ── R-70: a page's own print CSS cannot hide the bars or the notice ──────────────────────────


#: A page print rule that hides the body's children, the marking bars included (R-70). The
#: One-Pager deck of #738 shipped one (``body.op-paged>:not(.op-print-pages)``, 0,2,1): on a trial
#: merge with this guard the one sheet held the notice ALONE, both bars computed ``display:none``.
#: The four shapes of the class: every body child (0,0,1); a body class keeping one child
#: (0,2,1, #738's own shape); one that out-ranks every selector of the guard's (2,3,1, two ids),
#: which only the cascade layer can beat; and (R-72) a class-only one that out-ranks the force
#: rule WITHOUT its id (0,5,1 against 0,2,2) and not with it (1,2,2) — the shape that measures the
#: id. Each is added AFTER every page stylesheet (adopted), the page's worst case for a tie.
HOSTILE = {
    "body-children": "body>*{display:none!important}",
    "body-class-keeps-one": "body.sf-hostile>:not(.sf-hostile-keep){display:none!important}",
    "out-ranks-the-guard": (
        ":root:not(#sf-a):not(#sf-b) body.sf-hostile>:not(.sf-hostile-keep){display:none!important}"
    ),
    "classes-out-rank-the-force": (
        ":root:not(.sf-a):not(.sf-b) body.sf-hostile>:not(.sf-hostile-keep){display:none!important}"
    ),
}
#: Adds a page print stylesheet through the CSSOM (as a page's own stylesheet; the CSP governs
#: what a page loads, not this) and gives the body the class the rule keys on.
_ADD_HOSTILE = """(rule) => {
  const s = new CSSStyleSheet();
  s.replaceSync('@media print{' + rule + '}');
  document.adoptedStyleSheets = [...document.adoptedStyleSheets, s];
  document.body.classList.add('sf-hostile');
  return getComputedStyle(document.body).display;
}"""
#: the pages of R-70: a content page, the boot screen (its own document) and the One-Pager
#: The empty-window One-Pager (a date window that leaves every bar off: no slide, the page's other
#: chrome only) joins the hostile-rule classes again (WL-2, STAGE-E-WORKLIST BACKLOG: the class
#: tests had stopped covering it once R-72 split "/onepager" off from it).
HOSTILE_PAGES = ("/help", "/launch", "/onepager", "/onepager?empty-window")


def _hostile(page: Any, shape: str) -> None:
    page.evaluate(_ADD_HOSTILE, HOSTILE[shape])
    page.emulate_media(media="print")
    hidden = page.evaluate(
        "[...document.body.children].filter(e => getComputedStyle(e).display === 'none').length"
    )
    page.emulate_media(media="null")  # the emulation OFF: ``None`` would leave print media on (P-6)
    assert hidden > 0, (shape, "the hostile rule hides nothing: it is not measured")


@pytest.mark.parametrize("fmt", FORMATS)
@pytest.mark.parametrize("shape", list(HOSTILE))
@pytest.mark.parametrize("path", HOSTILE_PAGES)
def test_a_page_print_rule_cannot_hide_the_bars_or_the_notice(
    browser: Any, served: tuple[str, SessionState], path: str, shape: str, fmt: str
) -> None:
    """R-70: in guard mode the two bars and the notice print whatever the page's own print CSS
    says — the guard FORCES them, it does not merely leave them out of its own hide rule."""
    base, _st = served
    page = _open(browser, base, path, chromium=False)
    _hostile(page, shape)
    _judge(page, fmt, NOTICE["en"], at=(path, shape, fmt))
    page.context.close()


def test_a_rewrite_that_fails_is_named_and_does_not_hang_the_page(
    browser: Any, served: tuple[str, SessionState]
) -> None:
    """WL-1 (STAGE-E-WORKLIST BACKLOG, 30 min): a route handler that raised — a mutation twin's
    anchor that moved (``_force_removed``'s assertion) — left the stylesheet request unanswered,
    and the page's ``goto`` timed out after 30 s with no word of the cause, the next tests
    cascading behind it. The failed rewrite is now the failure, at once and by name. Red on the
    handler without its ``try`` (a 30 s ``TimeoutError`` from ``goto``, or a read of the page the
    stylesheet never reached — never the cause)."""
    base, _st = served
    started = time.monotonic()
    with pytest.raises(AssertionError, match="the force rule is not where the mutation expects"):
        _open(browser, base, "/help", css=lambda text: _force_removed(text, re.compile("zz-no-")))
    assert time.monotonic() - started < 20.0, "the failed rewrite took a goto timeout to show"


#: R-70's force rules in base.css, each removable IN THE PAGE by a mutation twin
_FORCE_UNLAYERED = re.compile(
    r"\n  html:not\(\.sf-print-marks\):not\(#sf-print-guard\)[^{]*\{display:block!important\}"
)
_FORCE_LAYER = re.compile(r"\n  @layer sf-print-guard\{\n.*?\n  \}", re.S)


def _force_removed(css: str, which: re.Pattern[str]) -> str:
    out, n = which.subn("", css)
    assert n == 1, "the force rule is not where the mutation expects it"
    return out


def _no_layer(css: str) -> str:
    """A browser that does not parse ``@layer`` drops the whole block: the unlayered rule must
    hold on its own against every class-only page rule."""
    return _force_removed(css, _FORCE_LAYER)


@pytest.mark.parametrize(
    "shape", ["body-children", "body-class-keeps-one", "classes-out-rank-the-force"]
)
def test_without_the_layer_the_unlayered_force_still_holds(
    browser: Any, served: tuple[str, SessionState], shape: str
) -> None:
    base, _st = served
    page = _open(browser, base, "/help", chromium=False, css=_no_layer)
    _hostile(page, shape)
    _judge(page, "Letter", NOTICE["en"], at=("no @layer", shape))
    page.context.close()


@pytest.mark.parametrize("shape", list(HOSTILE))
def test_the_layer_alone_holds_against_every_shape(
    browser: Any, served: tuple[str, SessionState], shape: str
) -> None:
    """The cascade layer is what out-ranks a page rule of ANY specificity: with the unlayered
    rule taken out, every shape still prints the bars and the notice (measured in Chromium)."""
    base, _st = served
    page = _open(
        browser,
        base,
        "/help",
        chromium=False,
        css=lambda c: _force_removed(c, _FORCE_UNLAYERED),
    )
    _hostile(page, shape)
    _judge(page, "Letter", NOTICE["en"], at=("layer alone", shape))
    page.context.close()


@pytest.mark.parametrize(
    ("css", "shape"),
    [
        (lambda c: _force_removed(_no_layer(c), _FORCE_UNLAYERED), "body-children"),
        (lambda c: _force_removed(_no_layer(c), _FORCE_UNLAYERED), "body-class-keeps-one"),
        (_no_layer, "out-ranks-the-guard"),
    ],
    ids=["force-removed/body-children", "force-removed/body-class", "layer-removed/out-ranks"],
)
def test_mutation_the_force_removed_goes_red_by_name(
    browser: Any, served: tuple[str, SessionState], css: Callable[[str], str], shape: str
) -> None:
    """The force rules have teeth: without them the page rule hides the bars (and, for the shape
    that out-ranks the guard, the notice too) — the defect R-70 found, red by name."""
    base, _st = served
    page = _open(browser, base, "/help", chromium=False, css=css)
    _hostile(page, shape)
    _sheets, faults = _guard_faults(page.pdf(format="Letter"), _banner_text(page), NOTICE["en"])
    bars = ["no marking bar at the top of the sheet", "no marking bar at the bottom of the sheet"]
    expected = [*bars, "no notice on the sheet"] if shape == "out-ranks-the-guard" else bars
    assert faults == expected, (shape, faults)
    page.context.close()


def _force_id_removed(css: str) -> str:
    """``@layer`` stripped (a browser that does not parse it) AND the unlayered force rule without
    its ``:not(#sf-print-guard)`` id: the force rule at (0,2,2) instead of (1,2,2)."""
    out, n = _FORCE_UNLAYERED.subn(
        lambda m: m.group(0).replace(":not(#sf-print-guard)", ""), _no_layer(css)
    )
    assert n == 1 and out.count(":not(#sf-print-guard)") == 1, "the id is not where expected"
    return out


@pytest.mark.parametrize(
    ("shape", "red"),
    [
        ("body-children", False),
        ("body-class-keeps-one", False),
        ("classes-out-rank-the-force", True),
    ],
)
def test_mutation_the_force_without_its_id_goes_red_by_name(
    browser: Any, served: tuple[str, SessionState], shape: str, red: bool
) -> None:
    """R-72: the id in the unlayered force rule has teeth. Without it (and without ``@layer``) a
    class-only page rule of five classes out-ranks the rule: both bars AND the notice are gone,
    red by name. The ``red=False`` rows say which shapes the id is NOT needed for (0,0,1 and
    0,2,1 are below the id-less rule's 0,2,2)."""
    base, _st = served
    page = _open(browser, base, "/help", chromium=False, css=_force_id_removed)
    _hostile(page, shape)
    _sheets, faults = _guard_faults(page.pdf(format="Letter"), _banner_text(page), NOTICE["en"])
    bars = ["no marking bar at the top of the sheet", "no marking bar at the bottom of the sheet"]
    assert faults == ([*bars, "no notice on the sheet"] if red else []), (shape, faults)
    page.context.close()


# ── R-71: a page's own print CSS cannot SHOW what the guard hides ────────────────────────────


#: The converse of R-70: a page print rule that FORCES a body child displayed. Against the guard's
#: hide rule (``html:not(.sf-print-marks) body>*:not(.cui-banner):not(.sf-print-guard)``, 0,3,2)
#: a force-show that out-ranks it printed the page's content — /help as 21 sheets, the middle ones
#: unmarked where margin boxes are not painted (measured by R-70's fixer; no shipped stylesheet
#: has such a rule, on main or in #738). The shapes: two class-only ones the old hide rule already
#: beat (0,0,2 and 0,2,1); a class-only one that out-ranks it (0,6,1, no id); and one with two ids
#: (2,1,2), which only the cascade layer can beat. ``body>details`` is in every page (the boot
#: screen has no ``<main>``). Each is added AFTER every page stylesheet (adopted).
FORCE_SHOW = {
    "type-only": "body>main,body>details{display:block!important}",
    "every-child": "body>:not(.sf-print-guard):not(.cui-banner){display:block!important}",
    "classes-out-rank-the-hide": (
        ":root:not(.sf-a):not(.sf-b):not(.sf-c) body>:not(.sf-print-guard):not(.cui-banner)"
        "{display:block!important}"
    ),
    "two-ids": (
        ":root:not(#sf-a):not(#sf-b) body>main,:root:not(#sf-a):not(#sf-b) body>details"
        "{display:block!important}"
    ),
}
#: Is the force-show rule IN EFFECT under print media? Measured with the guard lifted for one
#: synchronous step (the rules' selectors do not name the guard's class, so lifting it changes
#: only which rule wins, not what matches) over a non-important control sheet that hides every
#: body child: the number of body children whose computed display the force-show sheet changes.
_FORCE_SHOW_APPLIES = """() => {
  const root = document.documentElement, had = root.classList.contains('sf-print-marks');
  const sheets = [...document.adoptedStyleSheets], hostile = sheets[sheets.length - 1];
  const control = new CSSStyleSheet();
  control.replaceSync('@media print{body>*{display:none}}');
  const shown = () => [...document.body.children].map(e => getComputedStyle(e).display);
  root.classList.add('sf-print-marks');
  document.adoptedStyleSheets = [control, ...sheets.filter(s => s !== hostile)];
  const off = shown();
  document.adoptedStyleSheets = [control, ...sheets];
  const on = shown();
  document.adoptedStyleSheets = sheets;
  if (!had) root.classList.remove('sf-print-marks');
  return off.filter((d, i) => d !== on[i]).length;
}"""


def _force_show(page: Any, shape: str) -> None:
    page.evaluate(_ADD_HOSTILE, FORCE_SHOW[shape])
    page.emulate_media(media="print")
    changed = page.evaluate(_FORCE_SHOW_APPLIES)
    page.emulate_media(media="null")  # the emulation OFF: ``None`` would leave print media on (P-6)
    assert changed > 0, (shape, "the force-show rule changes nothing: it is not measured")
    assert not _lifted(page), (shape, "the applies check left the guard lifted")


@pytest.mark.parametrize("fmt", FORMATS)
@pytest.mark.parametrize("shape", list(FORCE_SHOW))
@pytest.mark.parametrize("path", HOSTILE_PAGES)
def test_a_page_print_rule_cannot_show_what_the_guard_hides(
    browser: Any, served: tuple[str, SessionState], path: str, shape: str, fmt: str
) -> None:
    """R-71: in guard mode the sheet is the bars and the notice whatever the page's own print CSS
    forces onto it — the guard's hide rule is id-boosted and layered, like R-70's force rules."""
    base, _st = served
    page = _open(browser, base, path, chromium=False)
    _force_show(page, shape)
    _judge(page, fmt, NOTICE["en"], at=(path, shape, fmt))
    page.context.close()


@pytest.mark.parametrize("helper", [_hostile, _force_show], ids=["hostile", "force-show"])
def test_the_hostile_rule_helpers_hand_the_page_back_on_screen_media(
    browser: Any, served: tuple[str, SessionState], helper: Callable[[Any, str], None]
) -> None:
    """``_hostile`` and ``_force_show`` put the page under print media to measure their rule and
    must hand it back on SCREEN media (P-6, WP2's note): Playwright's ``emulate_media(media=None)``
    means "leave unchanged", so a helper that ends with it leaves the page in print media, where
    a later read of the screen layout, or a click, is made on the wrong layout. Red on
    ``media=None`` in either helper: ``[True, False]`` for print and screen."""
    base, _st = served
    page = _open(browser, base, "/help", chromium=False)
    probe = "() => [matchMedia('print').matches, matchMedia('screen').matches]"
    assert page.evaluate(probe) == [False, True]
    helper(page, "every-child" if helper is _force_show else "body-children")
    assert page.evaluate(probe) == [False, True], "the page was left in print media"
    page.context.close()


#: R-71's two copies of the hide rule in base.css, each removable IN THE PAGE by a mutation twin
_HIDE_UNLAYERED = re.compile(
    r"\n  html:not\(\.sf-print-marks\):not\(#sf-print-guard\) body>\*:not\(\.cui-banner\)"
    r":not\(\.sf-print-guard\)\{\n    display:none!important\}"
)
_HIDE_LAYERED = re.compile(
    r"\n    html:not\(\.sf-print-marks\) body>\*:not\(\.cui-banner\):not\(\.sf-print-guard\)"
    r"\{display:none!important\}"
)


@pytest.mark.parametrize("shape", ["type-only", "every-child", "classes-out-rank-the-hide"])
def test_without_the_layer_the_unlayered_hide_copy_still_holds(
    browser: Any, served: tuple[str, SessionState], shape: str
) -> None:
    """A browser that does not parse ``@layer``: the id-boosted copy out-ranks every class-only
    force-show (an id beats any number of classes)."""
    base, _st = served
    page = _open(browser, base, "/help", chromium=False, css=_no_layer)
    _force_show(page, shape)
    _judge(page, "Letter", NOTICE["en"], at=("no @layer", shape))
    page.context.close()


@pytest.mark.parametrize("shape", list(FORCE_SHOW))
def test_the_layered_hide_alone_holds_against_every_force_show(
    browser: Any, served: tuple[str, SessionState], shape: str
) -> None:
    """The cascade layer out-ranks a force-show of ANY specificity: with the unlayered copy taken
    out, every shape still prints the one sheet (measured in Chromium)."""
    base, _st = served
    page = _open(
        browser,
        base,
        "/help",
        chromium=False,
        css=lambda c: _force_removed(c, _HIDE_UNLAYERED),
    )
    _force_show(page, shape)
    _judge(page, "Letter", NOTICE["en"], at=("layered hide alone", shape))
    page.context.close()


def _layered_hide_removed(css: str) -> str:
    return _force_removed(css, _HIDE_LAYERED)


def _both_hide_copies_removed(css: str) -> str:
    """@layer stripped (a browser that does not parse it) AND the id-boosted copy removed: the
    hide rule as it was before R-71."""
    return _force_removed(_no_layer(css), _HIDE_UNLAYERED)


@pytest.mark.parametrize(
    ("css", "shape", "red"),
    [
        (_layered_hide_removed, "two-ids", True),
        (_layered_hide_removed, "classes-out-rank-the-hide", False),
        (_both_hide_copies_removed, "classes-out-rank-the-hide", True),
        (_both_hide_copies_removed, "two-ids", True),
        (_both_hide_copies_removed, "every-child", False),
    ],
    ids=[
        "layered-hide-removed/two-ids",
        "layered-hide-removed/classes",
        "both-copies-removed/classes",
        "both-copies-removed/two-ids",
        "both-copies-removed/every-child",
    ],
)
def test_mutation_the_hide_copies_removed_goes_red_by_name(
    browser: Any,
    served: tuple[str, SessionState],
    css: Callable[[str], str],
    shape: str,
    red: bool,
) -> None:
    """The hide copies have teeth: without the layered one a two-id force-show out-ranks the
    id-boosted copy (1,3,2) and the page prints all its sheets; without both, a class-only one
    that out-ranks the old hide rule (0,3,2) does too — the converse R-71 closed, red by name.
    The ``red=False`` rows say which copy holds the shape that stays one sheet."""
    base, _st = served
    page = _open(browser, base, "/help", chromium=False, css=css)
    _force_show(page, shape)
    sheets, faults = _guard_faults(page.pdf(format="Letter"), _banner_text(page), NOTICE["en"])
    if red:
        assert len(sheets) >= PAGES["/help"], (shape, len(sheets))
        assert faults == [f"prints {len(sheets)} sheets, not one"], (shape, faults)
    else:
        assert faults == [], (shape, faults)
    page.context.close()


# ── the words (no browser)───────────────────────────────────────────────────────────────────


@pytest.mark.parametrize("lang", list(NOTICE))
def test_the_notice_is_rendered_in_the_session_language(lang: str) -> None:
    """Every POLARIS page's notice is the server's ONE rendering of it, in the session's language
    from the catalog, kept out of ``translate.js`` (``data-no-i18n``)."""
    from schedule_forensics.web.chrome import _PRINT_GUARD_NOTICE, _print_guard_html

    assert NOTICE["en"] == _PRINT_GUARD_NOTICE
    assert i18n.translate(NOTICE["en"], lang) == NOTICE[lang]
    st = SessionState(ai_config=AIConfig())
    st.language = lang
    assert _print_guard_html(st) == (
        f'<div class=sf-print-guard lang="{lang}" data-no-i18n>{NOTICE[lang]}</div>'
    )


# ── mutation twins: the served files rewritten IN THE PAGE, the same check red by name ────────


def _lifts_everywhere(js: str) -> str:
    """The script sets the class in ANY browser (the guard never set)."""
    lift = 'document.documentElement.classList.add("sf-print-marks");'
    out = js.replace('"use strict";', '"use strict"; ' + lift, 1)
    assert out != js, "the script is not where the mutation expects it"
    return out


_GUARD_BLOCK = re.compile(r"\n\.sf-print-guard\{display:none\}\n@media print\{\n.*?\n\}\n", re.S)


def _guard_css_removed(css: str) -> str:
    """base.css without ADR-0566's block (the notice is then a bare unstyled div: hidden here so
    only the guard's absence is measured)."""
    out, n = _GUARD_BLOCK.subn("\n.sf-print-guard{display:none}\n", css)
    assert n == 1, "the guard block is not where the mutation expects it"
    return out


@pytest.mark.parametrize(
    ("guard_js", "css"),
    [(_lifts_everywhere, None), (None, _guard_css_removed)],
    ids=["script-lifts-it-everywhere", "css-guard-removed"],
)
def test_mutation_the_guard_never_set_goes_red_by_name(
    browser: Any,
    served: tuple[str, SessionState],
    guard_js: Callable[[str], str] | None,
    css: Callable[[str], str] | None,
) -> None:
    """The simulated browser prints every sheet of /help, sheets 2..n-1 unmarked, no notice."""
    base, _st = served
    page = _open(browser, base, "/help", chromium=False, guard_js=guard_js, css=css)
    pdf = page.pdf(format="Letter")
    sheets, faults = _guard_faults(pdf, _banner_text(page), NOTICE["en"])
    n = len(sheets)
    assert n >= PAGES["/help"], ("/help no longer prints several sheets", n)
    assert faults == [f"prints {n} sheets, not one", "no notice on any sheet"], faults
    page.context.close()


def _never_lifts(js: str) -> str:
    """The script never sets the class (the guard set in Chromium too)."""
    out = js.replace('classList.add("sf-print-marks")', 'classList.add("sf-print-mutant")')
    assert out != js, "the script is not where the mutation expects it"
    return out


def test_mutation_the_guard_set_in_chromium_too_goes_red_by_name(
    browser: Any, served: tuple[str, SessionState]
) -> None:
    base, _st = served
    page = _open(browser, base, "/help", guard_js=_never_lifts)
    assert not _lifted(page)
    served_pdf, without_pdf = _print_twice(page, "Letter")
    n = len(_Paper(without_pdf).sheets)
    assert n >= PAGES["/help"], ("/help no longer prints several sheets", n)
    differences = _paper_differences(served_pdf, without_pdf)
    assert differences == [f"prints 1 sheets; without the guard the page prints {n}"], differences
    page.context.close()


def _bars_hidden_too(css: str) -> str:
    """The guard hides the marking bars with the content: the notice without the marking. Since
    R-70 the guard also FORCES the bars, so the mutant takes the force rules out with the
    exclusion (otherwise the force would put the bars back and nothing would be measured)."""
    old = "body>*:not(.cui-banner):not(.sf-print-guard)"
    out = css.replace(old, "body>*:not(.sf-print-guard)")
    # 2026-12-09 (R-71): re-derived 1 -> 3. The hide rule is now held three ways (the rule, its
    # id-boosted unlayered copy, its copy in @layer sf-print-guard); the mutant takes the bars'
    # exclusion out of every one, and exactly those three.
    assert out.count("body>*:not(.sf-print-guard)") == 3, "the guard rule is not where expected"
    return _force_removed(_no_layer(out), _FORCE_UNLAYERED)


def test_mutation_the_notice_without_the_marking_goes_red_by_name(
    browser: Any, served: tuple[str, SessionState]
) -> None:
    base, _st = served
    page = _open(browser, base, "/help", chromium=False, css=_bars_hidden_too)
    _sheets, faults = _guard_faults(page.pdf(format="Letter"), _banner_text(page), NOTICE["en"])
    assert faults == [
        "no marking bar at the top of the sheet",
        "no marking bar at the bottom of the sheet",
    ], faults
    page.context.close()


def test_mutation_the_guard_on_screen_changes_the_screen(
    browser: Any, served: tuple[str, SessionState]
) -> None:
    """The screen check has teeth: the guard's print block served as ``@media all``."""
    base, _st = served

    def leak(css: str) -> str:
        out, n = re.subn(
            r"(\n\.sf-print-guard\{display:none\}\n)@media print\{", r"\1@media all{", css
        )
        assert n == 1
        return out

    page = _open(browser, base, "/help", chromium=False, css=leak)
    with pytest.raises(AssertionError, match=r"the screen changes|the notice is on the screen"):
        _screen_unchanged(page, "leak")
    page.context.close()


# ── R-104 / ADR-0568: the guarded sheet at the dialog's margin None and at the screen's Size ──
#
# base.css now ALSO prints the two bars as FIXED boxes (ADR-0565's margin boxes are off the paper
# at the dialog's "Margins: None": see ``test_cui_marking_every_sheet_browser``). Guarded, the
# print is ONE sheet, so the bars stay in the flow (ADR-0568's rule G): above and below the notice,
# never over it. The dialog's margin is simulated as there (``page.pdf`` at margin 0 with the
# @page margin injected; measured faithful to the real dialog, Chromium 158). The paged One-Pager
# deck (``body.op-paged``, #738) gets no room for fixed bars: there a fixed top bar covered the
# notice's first line on a LANDSCAPE sheet (measured; portrait cleared it), so both are run.


def _guarded_edge_faults(pdf: bytes, marking: str, notice: str) -> list[str]:
    """The guarded sheet at margin 0, read from the paper: exactly ONE sheet; on it two lines that
    are the marking word for word and WHOLLY on the paper (the first and the last such line are
    the bars); every other line between them is the notice, and nothing else; no notice line
    within one of a bar's ems of its baseline (nothing under a bar); the bars legible as printed.
    Every fault by name."""
    sheets = _Paper(pdf).sheets
    if len(sheets) != 1:
        return [f"prints {len(sheets)} sheets, not one"]
    (sheet,) = sheets
    bar, said = _norm(marking), _norm(notice)
    marks = sorted(y for y, (t, _ink) in sheet.lines.items() if _norm(t) == bar)
    whole = [y for y in marks if _whole(sheet, y)]
    if len(whole) < 2:
        return [f"{len(whole)} whole marking bar(s) on the sheet, not two"]
    top, bottom = whole[0], whole[-1]
    faults = []
    rest = [(y, t) for y, (t, _ink) in sorted(sheet.lines.items()) if y not in marks]
    if any(not top < y < bottom for y, _t in rest):
        faults.append("a line prints outside the two bars")
    held = "".join(_norm(t) for _y, t in rest)
    if held != said:
        faults.append(f"the sheet holds {held[:80]!r}, not the notice alone")
    for band, y in (("top", top), ("bottom", bottom)):
        size = sheet.sizes[y]
        under = [t for other, t in rest if y - size <= other <= y + size]
        if under:
            faults.append(f"the notice prints under the {band} bar: {under}")
        ratio = _legibility(sheet, y, sheet.lines[y][1])
        if ratio < 4.5:
            faults.append(f"the {band} bar is illegible: {ratio:.1f}:1")
    return faults


def _open_guarded_at_none(
    browser: Any,
    base: str,
    *,
    paged: bool,
    css: Callable[[str], str] | None = None,
    size: str | None = None,
) -> Any:
    """/help in a browser not shown to be Chromium, base.css with the dialog's None injected;
    ``paged`` gives the body the paged deck's class; ``size`` is the screen's Size menu."""
    margin = _at_margin("0", css)
    page = _open(
        browser,
        base,
        "/help",
        chromium=False,
        init=None
        if size is None
        else f"try{{localStorage.setItem('sf-scale','{size}')}}catch(e){{}}",
        css=margin,
    )
    if size is not None:
        assert page.evaluate("document.documentElement.style.zoom") == size, "Size not applied"
    if paged:
        page.evaluate("document.body.classList.add('op-paged')")
    assert not _lifted(page), "the guard is lifted"
    return page


@pytest.mark.parametrize("landscape", [False, True], ids=["portrait", "landscape"])
@pytest.mark.parametrize("paged", [False, True], ids=["page", "paged-deck"])
def test_the_guarded_sheet_at_margin_none_keeps_the_bars_off_the_notice(
    browser: Any, served: tuple[str, SessionState], paged: bool, landscape: bool
) -> None:
    """W8: one sheet, both bars whole on it, nothing under either."""
    base, _st = served
    page = _open_guarded_at_none(browser, base, paged=paged)
    pdf = _dialog_pdf(page, "Letter", landscape=landscape)
    faults = _guarded_edge_faults(pdf, _banner_text(page), NOTICE["en"])
    assert not faults, (paged, landscape, faults)
    page.context.close()


#: ADR-0568's rule G in ADR-0566's block: guarded, the bars back in the flow
_RULE_G = (
    "  html:not(.sf-print-marks) body>.cui-banner{position:relative!important;\n"
    "    top:auto;bottom:auto;margin:2.6vw 0!important}\n"
)


def _no_rule_g(css: str) -> str:
    """mG: rule G dropped — guarded, the bars stay fixed."""
    assert css.count(_RULE_G) == 1, "rule G is not where the twin expects it"
    return css.replace(_RULE_G, "")


@pytest.mark.parametrize(
    ("landscape", "red"), [(True, True), (False, False)], ids=["landscape", "portrait"]
)
def test_mutation_the_guarded_bars_left_fixed_go_red_by_name(
    browser: Any, served: tuple[str, SessionState], landscape: bool, red: bool
) -> None:
    """W8's twin (mG): the paged deck, guarded, with the bars left fixed — on a LANDSCAPE sheet
    the top bar covers the notice's first line, red by the under-a-bar check alone. Portrait
    clears it (the bar is shorter than the notice's top margin): the twin survives there, which
    is why W8 runs landscape."""
    base, _st = served
    page = _open_guarded_at_none(browser, base, paged=True, css=_no_rule_g)
    faults = _guarded_edge_faults(
        _dialog_pdf(page, "Letter", landscape=landscape), _banner_text(page), NOTICE["en"]
    )
    if red:
        assert faults and all(f.startswith("the notice prints under the top bar:") for f in faults)
    else:
        assert faults == [], faults
    page.context.close()


@pytest.mark.parametrize("landscape", [False, True], ids=["portrait", "landscape"])
def test_the_guarded_sheet_ignores_the_screen_size(
    browser: Any, served: tuple[str, SessionState], landscape: bool
) -> None:
    """W11 (rule Z): at the Size menu's 175 % the guarded sheet's bars carry the marking word for
    word. GREEN on main too (main's in-flow bar wrapped, whole): this is mZ's witness — without
    rule Z the one-line bar loses its last letters (``… • C``) on the ONE sheet a browser
    without margin boxes prints."""
    base, _st = served
    page = _open_guarded_at_none(browser, base, paged=False, size="1.75")
    pdf = _dialog_pdf(page, "Letter", landscape=landscape)
    faults = _guarded_edge_faults(pdf, _banner_text(page), NOTICE["en"])
    assert not faults, (landscape, faults)
    page.context.close()


def _size_reaches_the_paper(css: str) -> str:
    """mZ: rule Z dropped (DESIGN-H-v2's v4)."""
    rule = "html{zoom:1!important}"
    assert css.count(rule) == 1, "rule Z is not where the twin expects it"
    return css.replace(rule, "")


def test_mutation_the_screen_size_on_the_guarded_sheet_goes_red_by_name(
    browser: Any, served: tuple[str, SessionState]
) -> None:
    """W11's twin (mZ): no whole marking bar on the one sheet."""
    base, _st = served
    page = _open_guarded_at_none(
        browser, base, paged=False, css=_size_reaches_the_paper, size="1.75"
    )
    faults = _guarded_edge_faults(_dialog_pdf(page, "Letter"), _banner_text(page), NOTICE["en"])
    assert faults == ["0 whole marking bar(s) on the sheet, not two"], faults
    page.context.close()
