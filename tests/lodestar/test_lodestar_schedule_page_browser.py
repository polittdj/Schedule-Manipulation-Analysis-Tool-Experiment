"""The WHOLE schedule page in a REAL browser (LODESTAR 2.5, stage C's C10 and C0's rest): the form
reader held to Chromium with scripting off, what PRINT shows, the four views and the focus rings
of every state, the keyboard alone, and a schedule session that is one page load.

Every state is one of ``schedule_page.STATES`` (brought about through the real routes of a live
in-process server, put back exactly after each test); the browser reads it, and every change it
makes goes through the page's own controls.
"""

from __future__ import annotations

import re
import time
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from pathlib import Path
from typing import Any
from urllib.parse import parse_qsl, urlsplit

import pytest
from lodestar_menus_kit import reveal
from schedule_page import (
    AREA,
    CURRENT_XML,
    FLAG,
    LANE,
    LEFT_NAME,
    MARKS,
    NO_PRESS,
    PATH,
    PHASE,
    POSTS_NOTHING,
    PRIOR_XML,
    STATES,
    NoScriptReader,
    PageForm,
    Scope,
    Server,
    close_all,
    lend,
)
from test_lodestar_schedule_card_browser import SWEEP
from test_lodestar_schedule_page import _HAND, LISTS_LEFT_OUT, PAGE_ONLY
from test_lodestar_studio_browser import VIEWS

from schedule_forensics.lodestar import server as server_mod
from web.browser_chrome import chrome_kwargs


@pytest.fixture(scope="module")
def browser() -> Iterator[Any]:
    pytest.importorskip("playwright", reason="playwright not installed (runtime stays stdlib-only)")
    from playwright.sync_api import sync_playwright

    pw = sync_playwright().start()
    b = pw.chromium.launch(**chrome_kwargs())
    yield b
    b.close()
    pw.stop()


@pytest.fixture(scope="module", autouse=True)
def _servers() -> Iterator[None]:
    yield
    close_all()


@pytest.fixture
def scope(request: pytest.FixtureRequest) -> Iterator[Scope]:
    yield from lend(request.param)


@contextmanager
def _tab(
    browser: Any,
    url: str,
    *,
    view: str = "dark",
    script: bool = True,
    width: int = 1440,
    height: int = 900,
) -> Iterator[Any]:
    """A fresh context on ``url`` in ``view`` (with scripting off every page is Dark: no script
    reads the seed)."""
    ctx = browser.new_context(
        viewport={"width": width, "height": height},
        java_script_enabled=script,
        reduced_motion="reduce",
    )
    seed = f"localStorage.setItem('lodestar-view', '{view}');"
    seed += " sessionStorage.setItem('lodestar-tour-seen', '1');"
    ctx.add_init_script(f"try {{ {seed} }} catch (e) {{}}")
    page = ctx.new_page()
    errors: list[str] = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    try:
        if url:
            page.goto(url)
        yield page
        assert errors == [], errors
    finally:
        ctx.close()


def _url(s: Server, page: str) -> str:
    return f"http://127.0.0.1:{s.port}{PATH[page]}"


def _until(test: Callable[[], bool], what: str, timeout: float = 10.0) -> None:
    deadline = time.monotonic() + timeout
    while not test():
        if time.monotonic() > deadline:
            raise AssertionError(f"timed out: {what}")
        time.sleep(0.02)


#: Every schedule card opened, and every disclosure inside one (the left-out list) — never the
#: handling drawer, which opens OVER the page.
_OPEN_DETAILS = (
    "() => document.querySelectorAll('details.ls-sched, .ls-sched details')"
    ".forEach(d => { d.open = true; })"
)

#: PAGE RE-HOMED (LODESTAR 2.8, item 12): with scripting off a control of the menu bar shows
#: the way the analyst shows it — a pane by its fragment (``:target``, what its menu entry's
#: link does), a menu entry by its ``<details>`` opened; every other menu is shut first and the
#: fragment dropped for a control that is in neither (so no menu or pane lies over it). Returns
#: what it opened.
_SHOW_HOST = """(el) => {
  document.querySelectorAll('#lsBar details.ls-menu').forEach(d => { d.open = false; });
  const pane = el.closest('#lsBar .ls-pane');
  if (pane) { if (location.hash !== '#' + pane.id) location.hash = pane.id; return pane.id; }
  if (location.hash) location.hash = '';
  const m = el.closest('#lsBar details.ls-menu');
  if (m) { m.open = true; return m.id; }
  return ''; }"""

# --- 2: the reader held to a browser with scripting OFF ---------------------------------------

_BUTTONS = "button, input[type=submit], input[type=image]"


def _posted(req: Any) -> list[tuple[str, str]]:
    """The pairs a form's submission carried, in order: a GET's query, a POST's body. A multipart
    form's FILE part — posted empty when no file is chosen — is left out, as the reader leaves
    the file control out (asserted empty)."""
    if req.method == "GET":
        return parse_qsl(urlsplit(req.url).query, keep_blank_values=True)
    ctype = req.headers.get("content-type", "")
    data = req.post_data_buffer or b""
    if ctype.startswith("application/x-www-form-urlencoded"):
        return parse_qsl(data.decode("utf-8"), keep_blank_values=True)
    assert ctype.startswith("multipart/form-data"), ctype
    boundary = ctype.split("boundary=", 1)[1].encode()
    out: list[tuple[str, str]] = []
    for part in data.split(b"--" + boundary)[1:-1]:
        head, _sep, body = part.partition(b"\r\n\r\n")
        body = body[:-2] if body.endswith(b"\r\n") else body
        m = re.search(rb'name="([^"]*)"', head)
        assert m is not None, head
        if b'filename="' in head:
            assert body == b"", "a file part with content"
            continue
        out.append((m.group(1).decode(), body.decode()))
    return out


def _reader_vs_browser(
    pg: Any,
    url: str,
    markup: str,
    body_of: Callable[..., Any] = PageForm.body,
    typed: dict[int, dict[str, str]] | None = None,
) -> tuple[list[str], int]:
    """Press every visible button of every form of ``url`` (scripting off; every form's
    submission is caught and answered here, never by the server; the page is loaded afresh
    after each) and hold what the browser sent against what the reader says it posts.
    ``(the disagreements, how many presses were judged)``."""
    reader = NoScriptReader()
    reader.feed(markup)
    reader.close()
    seen: list[Any] = []

    def on_route(route: Any) -> None:
        req = route.request
        if req.is_navigation_request() and (req.method == "POST" or req.url != url):
            seen.append(req)
            route.fulfill(status=204, body="")
        else:
            route.fallback()

    pg.route("**/*", on_route)
    problems: list[str] = []
    judged = 0
    fresh = False
    for i, form in enumerate(reader.forms):
        for j, button in enumerate(form.buttons):
            if not fresh:
                pg.goto(url)
                pg.evaluate(_OPEN_DETAILS)
                forms = pg.locator("form")
                assert forms.count() == len(reader.forms), (forms.count(), len(reader.forms))
                fresh = True
            dom = forms.nth(i)
            assert (dom.get_attribute("id") or "") == form.ident, (i, form.ident)
            buttons = dom.locator(_BUTTONS)
            assert buttons.count() == len(form.buttons), (form.ident or form.action, j)
            el = buttons.nth(j)
            el.evaluate(_SHOW_HOST)  # PAGE RE-HOMED (item 12): its menu or pane shown first
            if not el.is_visible():
                continue
            mine = (typed or {}).get(i, {})
            for name, value in mine.items():
                box = dom.locator(f"[name={name}]")
                if box.evaluate("e => e.tagName") == "SELECT":
                    box.select_option(value)
                else:
                    box.fill(value)
            want = body_of(form, button, **mine)
            where = f"form {form.ident or form.action} button {j}"
            judged += 1
            if el.is_disabled():
                if want != NO_PRESS:
                    problems.append(f"{where}: disabled in the browser, the reader says {want}")
                continue
            el.click(no_wait_after=True, timeout=5000)
            fresh = not mine
            for _ in range(100 if isinstance(want, list) else 12):
                if seen:
                    break
                pg.wait_for_timeout(20)
            got: Any = _posted(seen[0]) if seen else (NO_PRESS, POSTS_NOTHING)
            if seen:
                fresh = False
            seen.clear()
            if isinstance(want, list):
                if got != want:
                    problems.append(f"{where}: the browser sent {got}, the reader says {want}")
            elif got != (NO_PRESS, POSTS_NOTHING):
                problems.append(f"{where}: the browser sent {got}, the reader says {want}")
    return problems, judged


_HAND_URL = "http://hand.lodestar.test/"


def _hand(browser: Any, body_of: Callable[..., Any] = PageForm.body) -> tuple[list[str], int]:
    page = f"<!doctype html><html><body>{_HAND}</body></html>"
    with _tab(browser, "", script=False) as pg:
        pg.route(
            _HAND_URL,
            lambda route: route.fulfill(status=200, body=page, content_type="text/html"),
        )
        problems, judged = _reader_vs_browser(pg, _HAND_URL, page, body_of)
        typed, n = _reader_vs_browser(pg, _HAND_URL, page, body_of, {0: {"t": "typed", "s": "q"}})
        return problems + typed, judged + n


def test_the_form_reader_posts_what_a_browser_with_scripting_off_posts_on_a_hand_built_page(
    browser: Any,
) -> None:
    """C0-3 held to a REAL browser: the hand-built page of the no-browser file's reader test
    (named and nameless buttons, a disabled control, a disabled fieldset, a select with and
    without a selected option, a typed value, ``required``, ``pattern``, ``novalidate``, a
    non-submit button) — every press: the reader's pairs are Chromium's, its "no press" and
    "posts nothing" are no request."""
    problems, judged = _hand(browser)
    assert problems == [] and judged == 16, (problems, judged)


def _posts_disabled(form: PageForm, press: Any = None, **typed: str) -> Any:
    """The reader with ONE rule broken: a ``disabled`` control is posted."""
    saved = [c.disabled for c in form.controls]
    try:
        for c in form.controls:
            if c.tag != "button" and not c.submits:
                c.disabled = False
        return PageForm.body(form, press, **typed)
    finally:
        for c, was in zip(form.controls, saved, strict=True):
            c.disabled = was


def test_mutation_a_reader_that_posts_a_disabled_control_is_named(browser: Any) -> None:
    """RED first: under a reader that posts disabled controls the comparison names the forms
    that hold one (the first form's ``off``, the fieldset form's ``z``)."""
    problems, _judged = _hand(browser, _posts_disabled)
    named = " ".join(problems)
    assert "form f1 button 0" in named and "form f5 button 1" in named, problems


@pytest.mark.parametrize("scope", list(STATES), indirect=True)
def test_the_form_reader_posts_what_a_browser_with_scripting_off_posts(
    browser: Any, scope: Scope
) -> None:
    """C0-3 in EVERY state: each visible button of each form (every ``<details>`` opened) pressed
    in Chromium with scripting off — what it posts is what ``PageForm.body`` says, and where the
    reader says "no press" or "posts nothing", no request is made. The header's Quit is pressed
    too: its POST is answered here, never by the server."""
    s, page = scope.server, scope.state.page
    with _tab(browser, "", script=False) as pg:
        problems, judged = _reader_vs_browser(pg, _url(s, page), _served(s, page))
    assert problems == [], problems
    assert judged >= 8, judged


def _served(s: Server, page: str) -> str:
    """The page's markup as served (the reader reads what the server sent, not the DOM)."""
    return s.page(page).text


# --- 6 (c): PRINT shows no page-only name --------------------------------------------------------

#: The page-only words (a left-out name, an undrawn target's name, a label in a picker, an
#: unflagged task's name) that a page shows in rendered TEXT: a text node, or the option a shown
#: select displays.
_SHOWN = r"""(words) => { const out = [];
  const shown = el => { const cs = getComputedStyle(el);
    return cs.visibility !== 'hidden' && cs.display !== 'none' && el.getClientRects().length > 0; };
  const walk = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  for (let n = walk.nextNode(); n; n = walk.nextNode()) {
    const el = n.parentElement; if (!el || el.closest('script,style,template')) continue;
    let target = el;
    if (el.tagName === 'OPTION') { const sel = el.closest('select');
      if (!sel || !el.selected) continue; target = sel; }
    if (!shown(target)) continue;
    for (const w of words) if (n.textContent.includes(w)) out.push(w); }
  return [...new Set(out)]; }"""


@pytest.mark.parametrize("script", [True, False], ids=["scripting-on", "scripting-off"])
@pytest.mark.parametrize("scope", list(STATES), indirect=True)
def test_print_shows_no_page_only_name(browser: Any, scope: Scope, script: bool) -> None:
    """Item 6 (c), LAW 1 — the lead's model checks this: under PRINT media, scripting on and off,
    no page-only word is rendered (every ``<details>`` opened first). On the SCREEN the same
    walk finds the left-out name wherever the state lists one (and the undrawn target's name
    where the pair holds a target: it is set to task 10 here) — the witness that the print walk
    can see one. Seen red under ``.ls-sched{visibility:visible}`` (scratch mutant P1)."""
    s, state = scope.server, scope.state
    if state.pair in ("target", "target-on"):
        s.press("/onepager-compare/target", {"target": "10"})
    words = list(PAGE_ONLY)
    with _tab(browser, _url(s, state.page), script=script) as pg:
        pg.evaluate(_OPEN_DETAILS)
        # PAGE RE-HOMED (LODESTAR 2.8, item 12): the left-out names and the target's section are
        # in panes of the menu bar now (Data ▸ Excel columns…, Data ▸ Driving slack…) — so the
        # walk is made with NO pane shown and then with EACH pane shown by its fragment (what
        # its menu entry does), on the screen and under print alike; the words are the union.
        # Was: one walk, every name in the always-shown rail
        panes = ["", *pg.eval_on_selector_all("#lsBar .ls-pane", "ns => ns.map(n => n.id)")]
        screen_seen: set[str] = set()
        printed_seen: set[str] = set()
        for ident in panes:
            pg.evaluate("(h) => { location.hash = h; }", ident)
            pg.evaluate(_OPEN_DETAILS)
            if ident:
                assert pg.evaluate(f"() => document.getElementById('{ident}').checkVisibility()")
            screen_seen.update(pg.evaluate(_SHOWN, words))
            pg.emulate_media(media="print")
            printed_seen.update(pg.evaluate(_SHOWN, words))
            pg.emulate_media(media="screen")
        screen, printed = sorted(screen_seen), sorted(printed_seen)
    if set(state.slots) & LISTS_LEFT_OUT:
        assert LEFT_NAME in screen, screen
    if state.pair in ("target", "target-on"):
        assert "ZQXTARGETQZX" in screen, screen
    assert printed == [], printed


# --- 8: the four views, the five marks in the DOM, the focus rings --------------------------------

#: The five marks wherever the DOM holds them — a text, an attribute's value — WHOLE; and every
#: attribute name well formed. The DOM includes what the script set from the state's DATA (the
#: slide's names, the link pickers' labels).
_DOM_MARKS = r"""(marks) => { const bad = []; let whole = 0;
  const judge = (where, t) => { if (!t || t.indexOf('Area &') < 0) return;
    const parts = t.split('Area &').length - 1, full = t.split(marks).length - 1; whole += full;
    if (parts !== full) bad.push(where + ': ' + t.slice(0, 60)); };
  for (const el of document.querySelectorAll('*')) {
    for (const a of el.attributes) {
      if (!/^[a-zA-Z][a-zA-Z0-9:_.-]*$/.test(a.name))
        bad.push('<' + el.tagName + '> attribute ' + a.name);
      judge('<' + el.tagName + ' ' + a.name + '>', a.value); } }
  const walk = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  for (let n = walk.nextNode(); n; n = walk.nextNode()) {
    const el = n.parentElement; if (el && el.closest('script,style')) continue;
    judge('text in <' + (el ? el.tagName : '?') + '>', n.textContent); }
  return [bad, whole]; }"""
#: States whose page draws the task named with the five marks (8): the DOM must hold them whole.
_DRAWS_MARKS = frozenset({"mapped", "six"})


@pytest.mark.parametrize("scope", list(STATES), indirect=True)
def test_every_state_reads_in_every_view(browser: Any, scope: Scope) -> None:
    """C0-5 / item 8 over EVERY state: the four views with scripting on (each asserted to be the
    view painted: ``dataset.theme``) and Bright with scripting off (a no-script page has ONE view:
    the served ``<html>``'s, Bright since LODESTAR 2.6 — Dark before)
    — every text reaches WCAG AA (the lead's sweep, made to say what it judged: a sweep that
    judged no card text proves nothing of one); and the five marks, as the script set them from
    the state's data too, make no element and no attribute (item 6 (d) in the DOM)."""
    s, state = scope.server, scope.state
    failures: list[str] = []
    # RE-PINNED (LODESTAR 2.6, item 4: the default view is Bright) — was: [("dark", False)]
    runs = [(view, True) for view in VIEWS] + [("bright", False)]
    for view, script in runs:
        with _tab(browser, _url(s, state.page), view=view, script=script) as pg:
            if script:
                pg.wait_for_function("() => !!window.LSStudio")
            theme = pg.evaluate("() => document.documentElement.dataset.theme")
            assert theme == view, (view, script, theme)
            out, judged = pg.evaluate(SWEEP)
            failures += [f"{view}{'' if script else ' no-script'}: {x}" for x in out]
            bad, whole = pg.evaluate(_DOM_MARKS, MARKS)
            assert bad == [], (view, script, bad)
            if set(state.slots) & _DRAWS_MARKS and state.page == "timeline":
                assert whole > 0, (view, script, "no copy of the marks in the DOM")
            text = " ".join(judged)
            if set(state.slots) - {"empty", "excel", "excel-in-pair"}:
                assert "Swimlane" in text or "schedule" in text, (view, "judged no card text")
    assert failures == [], "\n".join(failures)


#: The element the keyboard is on, and whether it shows a ring (an outline, or a box shadow).
_RING_HERE = r"""() => { const el = document.activeElement;
  if (!el || el === document.body || el === document.documentElement) return null;
  const cs = getComputedStyle(el);
  const ring = (cs.outlineStyle !== 'none' && parseFloat(cs.outlineWidth) > 0)
    || (cs.boxShadow && cs.boxShadow !== 'none');
  const name = el.id ? '#' + el.id : el.tagName.toLowerCase()
    + (el.getAttribute('name') ? '[name=' + el.getAttribute('name') + ']' : '')
    + (el.getAttribute('href') ? '[href=' + el.getAttribute('href') + ']' : '');
  return [name, !!ring, !!el.closest('svg')]; }"""


@pytest.mark.parametrize("scope", list(STATES), indirect=True)
def test_every_control_of_every_state_shows_a_focus_ring_when_tabbed_to(
    browser: Any, scope: Scope
) -> None:
    """C0-5's focus rings, over EVERY state (Dark, scripting on): Tab from the top of the page
    until the keyboard comes round again — every control it lands on shows a ring when it
    first lands on it. (A date input takes four stops — month, day, year and Chromium's own
    calendar button; on the last the input itself matches no ``:focus`` style: that stop is the
    browser's, and is not judged here.)"""
    s, state = scope.server, scope.state
    with _tab(browser, _url(s, state.page)) as pg:
        pg.wait_for_function("() => !!window.LSStudio")
        seen: list[str] = []
        missing: list[str] = []
        for _ in range(400):
            pg.keyboard.press("Tab")
            here = pg.evaluate(_RING_HERE)
            if here is None:
                continue
            name, ring, _svg = here
            if seen and name == seen[0]:
                break
            if name in seen:
                continue  # a date input's next stop (its day, its year, its picker): judged once
            seen.append(name)
            if not ring:
                missing.append(name)
        else:
            raise AssertionError("the keyboard never came round")
    assert len(seen) >= 10, seen
    assert missing == [], missing


# --- 8: the keyboard alone ------------------------------------------------------------------------


def _active(pg: Any) -> str:
    return str(pg.evaluate("() => (document.activeElement && document.activeElement.id) || ''"))


def _tab_to(pg: Any, ident: str, limit: int = 300) -> int:
    """Tab (forward) until the keyboard is on ``#ident``; how many presses it took."""
    for n in range(1, limit + 1):
        pg.keyboard.press("Tab")
        if _active(pg) == ident:
            return n
    raise AssertionError(f"Tab never reached #{ident}")


def _tab_to_sel(pg: Any, selector: str, limit: int = 300) -> int:
    """Tab (forward) until the keyboard is on an element matching ``selector``."""
    for n in range(1, limit + 1):
        pg.keyboard.press("Tab")
        if pg.evaluate(
            "s => !!document.activeElement && document.activeElement.matches(s)", selector
        ):
            return n
    raise AssertionError(f"Tab never reached {selector}")


def _by_menu(pg: Any, menu: str, pane: str) -> None:
    """The KEYBOARD's way to a pane since LODESTAR 2.8, item 12: Tab to the menu's head (unless
    the keyboard is in that menu already), Enter opens it, Home and ArrowDown walk to the entry,
    Enter opens the pane (a dialog, the keyboard on its first control)."""
    if not pg.evaluate("m => !!document.activeElement.closest('#' + m)", menu):
        _tab_to_sel(pg, f"#{menu} > summary")
    if not pg.evaluate("m => document.getElementById(m).open", menu):
        pg.keyboard.press("Enter")
    pg.keyboard.press("Home")  # the menu's first entry, wherever the keyboard was in it
    for _ in range(20):
        if pg.evaluate("p => document.activeElement.getAttribute('data-ls-pane') === p", pane):
            break
        pg.keyboard.press("ArrowDown")
    else:
        raise AssertionError(f"the keyboard never reached the entry of {pane} in {menu}")
    pg.keyboard.press("Enter")
    pg.wait_for_selector(f"#{pane}", state="visible")
    assert _inside(pg, pane), _active(pg)


def _arrow_to(pg: Any, ident: str, value: str) -> None:
    """Arrow keys on the focused select until it shows ``value``."""
    opts, now = pg.evaluate(
        "id => { const s = document.getElementById(id);"
        " return [[...s.options].filter(o => !o.disabled).map(o => o.value), s.value]; }",
        ident,
    )
    delta = opts.index(value) - opts.index(now)
    for _ in range(abs(delta)):
        pg.keyboard.press("ArrowDown" if delta > 0 else "ArrowUp")
    assert pg.evaluate("id => document.getElementById(id).value", ident) == value


def _inside(pg: Any, box: str) -> bool:
    return bool(
        pg.evaluate(
            "box => !!(document.activeElement && document.activeElement.closest('#' + box))", box
        )
    )


def _idle(pg: Any) -> None:
    """Let the answer's swap settle (the keyboard is put back by the swap)."""
    pg.wait_for_timeout(150)


def test_the_keyboard_alone_runs_the_card_and_the_section(
    browser: Any, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Item 8, Tab and Enter (and the arrow keys of a select) only, on a pair of schedules with
    scripting on: the PRIOR card's swimlane and include (arrow keys are NO step — not one — until
    the select is left; leaving it is ONE step; Enter is one), an extra added and its chip
    removed, the CURRENT card takes PRIOR's fields, a target typed, both switches, the target
    cleared — after each, the keyboard is still INSIDE the card or the section it acted in. And
    a choice made while a held call is in flight is in the session when it lands. Seen red under
    an auto select that commits on every arrow (scratch mutant K1)."""
    s = Server.start()
    try:
        s.drop("March.xml", PRIOR_XML, "prior")
        s.drop("April.xml", CURRENT_XML, "current")
        st = s.state
        steps = lambda: len(st.history.past)  # noqa: E731
        with _tab(browser, _url(s, "compare")) as pg:
            pg.wait_for_function("() => !!window.LSStudio")
            n = steps()
            _tab_to(pg, "lsLanePrior")
            _arrow_to(pg, "lsLanePrior", LANE)
            pg.wait_for_timeout(400)
            assert steps() == n, "an arrow key on an auto select made a step"
            pg.keyboard.press("Tab")
            _until(lambda: steps() == n + 1, "leaving the swimlane select")
            pg.wait_for_timeout(400)
            assert steps() == n + 1, "leaving the select made more than one step"
            assert _inside(pg, "lsFieldsPrior"), _active(pg)
            if _active(pg) != "lsIncludePrior":
                _tab_to(pg, "lsIncludePrior")
            _arrow_to(pg, "lsIncludePrior", FLAG)
            pg.keyboard.press("Enter")
            _until(lambda: steps() == n + 2, "Enter on the include select")
            # PAGE RE-HOMED (LODESTAR 2.8, item 12): the choice SATISFIES PRIOR's card, which
            # leaves the side panel for Data ▸ Excel columns…; the keyboard goes on to the next
            # REQUIRED field — CURRENT's waiting card — never the BODY. Was: still inside
            # lsFieldsPrior (the card stayed in the rail)
            _idle(pg)
            assert _inside(pg, "lsFieldsCurrent") and _inside(pg, "lsRail"), _active(pg)
            # ... and PRIOR's extras are reached by the keyboard's way to the pane
            _by_menu(pg, "lsMenuData", "lsPaneColumns")
            _tab_to(pg, "lsAddPrior")
            _arrow_to(pg, "lsAddPrior", PHASE)
            pg.keyboard.press("Enter")
            _until(lambda: steps() == n + 3, "Enter on the add select")
            _idle(pg)
            assert _inside(pg, "lsFieldsPrior"), _active(pg)
            chip = f"lsRmPrior-{PHASE.encode().hex()}"
            _tab_to(pg, chip)  # the chips sit before the add select: the keyboard goes round
            pg.keyboard.press("Enter")
            _until(lambda: steps() == n + 4, "Enter on a chip's Remove")
            _idle(pg)
            assert _inside(pg, "lsFieldsPrior"), _active(pg)
            prior = st.onepager_prior
            assert prior is not None and prior.mapping is not None
            assert (prior.mapping.lane, prior.mapping.include, prior.mapping.extras) == (
                LANE,
                FLAG,
                (),
            )
            _tab_to(pg, "lsTakeCurrent")
            pg.keyboard.press("Enter")
            _until(lambda: steps() == n + 5, "Enter on take-fields")
            _idle(pg)
            # PAGE RE-HOMED (item 12): CURRENT's card is satisfied too and leaves the side panel
            # (now empty) for Data ▸ Excel columns… — which the keyboard opened above and left
            # open: so the keyboard follows the card into it. Was: inside lsFieldsCurrent in the
            # rail
            assert _inside(pg, "lsFieldsCurrent") and _inside(pg, "lsPaneColumns"), _active(pg)
            # the target's section is Data ▸ Driving slack… (was: the rail's)
            _by_menu(pg, "lsMenuData", "lsPaneSlack")
            _tab_to(pg, "lsTarget")
            pg.keyboard.type("4")
            pg.keyboard.press("Enter")
            _until(lambda: steps() == n + 6, "Enter in the target box")
            _idle(pg)
            assert _inside(pg, "lsSlack"), _active(pg)
            for k, button in enumerate(("lsShowSwitch", "lsChangeSwitch")):
                _tab_to(pg, button)
                pg.keyboard.press("Enter")
                _until(lambda k=k: steps() == n + 7 + k, f"Enter on {button}")
                _idle(pg)
                assert _inside(pg, "lsSlack"), (button, _active(pg))
            _tab_to(pg, "lsTargetClear")
            pg.keyboard.press("Enter")
            _until(lambda: steps() == n + 9, "Enter on Clear the target")
            _idle(pg)
            assert _inside(pg, "lsSlack"), _active(pg)
            assert {
                (d.slack.target, d.slack.show_slack, d.slack.show_change)
                for d in (st.onepager_prior, st.onepager_current)
                if d is not None and d.slack is not None
            } <= {(None, True, True)}
            # a choice made while a held call is in flight: the target's call answered late
            real = server_mod._Handler._json_body

            def late(self: Any, **kw: Any) -> dict[str, Any]:
                if self.path == "/api/target":
                    time.sleep(2.0)
                return real(self, **kw)  # type: ignore[no-any-return]

            monkeypatch.setattr(server_mod._Handler, "_json_body", late)
            if _active(pg) != "lsTarget":
                _tab_to(pg, "lsTarget")
            pg.keyboard.type("3")
            pg.keyboard.press("Enter")
            sent = time.monotonic()
            # PAGE RE-HOMED (item 12): CURRENT's card is in Data ▸ Excel columns… — Esc shuts
            # the slack pane (the keyboard back on its entry, the Data menu open), then the
            # columns' entry (was: Tab to it in the rail)
            pg.keyboard.press("Escape")
            _by_menu(pg, "lsMenuData", "lsPaneColumns")
            _tab_to(pg, "lsLaneCurrent")
            _arrow_to(pg, "lsLaneCurrent", PHASE)
            pg.keyboard.press("Tab")
            assert time.monotonic() - sent < 2.0, "the choice was made after the call landed"
            _until(lambda: steps() == n + 11, "the held choice landing", timeout=15)
            current = st.onepager_current
            assert current is not None and current.mapping is not None
            assert current.mapping.lane == PHASE, current.mapping
            assert current.slack is not None and current.slack.target == 3
    finally:
        s.close()


@pytest.mark.parametrize("width,height", [(1440, 900), (1152, 720)])
def test_the_target_box_is_reached_by_tab_and_scrolled_into_view(
    browser: Any, width: int, height: int
) -> None:
    """P2V-5: from the top of a pair's page, the keyboard alone reaches the target box, and once
    it holds the keyboard the box is inside the window (its pane scrolled to it) — no mouse
    wheel."""
    gen = lend("c-target")
    scope = next(gen)
    try:
        s = scope.server
        with _tab(browser, _url(s, "compare"), width=width, height=height) as pg:
            pg.wait_for_function("() => !!window.LSStudio")
            # PAGE RE-HOMED (LODESTAR 2.8, item 12): the target's box is in Data ▸ Driving
            # slack… — the keyboard's way there is Tab to the Data menu's head, then its entry
            # (``_by_menu``), then Tab in the pane (was: Tab alone, down the rail); the presses
            # counted are both Tab runs
            presses = _tab_to_sel(pg, "#lsMenuData > summary")
            _by_menu(pg, "lsMenuData", "lsPaneSlack")
            if _active(pg) != "lsTarget":
                presses += _tab_to(pg, "lsTarget")
            box = pg.evaluate(
                "() => { const r = document.getElementById('lsTarget').getBoundingClientRect();"
                " return [r.top, r.bottom, innerHeight]; }"
            )
    finally:
        gen.close()
    top, bottom, room = box
    assert top >= 0 and bottom <= room, (presses, box)
    assert presses < 120, presses


# --- 8: a schedule session with scripting on is ONE page load ------------------------------------


def _session_loads(
    browser: Any, tmp_path: Path, patch: tuple[str, str] | None = None
) -> tuple[list[str], bool]:
    """Two schedules dropped on their slots, both cards' fields chosen (a pointer choice commits
    at once), an extra added and its chip removed, the target typed, a switch, a swap, the target
    cleared, undo and redo; ``(the documents loaded after the first, whether the first one's
    mark is gone)``. ``patch`` rewrites the served script IN MEMORY (``old -> new``)."""
    s = Server.start()
    try:
        if patch is not None:
            data, ctype = s.server.assets["lodestar_studio.js"]
            assert patch[0].encode() in data, "the mutation's anchor moved"
            s.server.assets["lodestar_studio.js"] = (
                data.replace(patch[0].encode(), patch[1].encode()),
                ctype,
            )
        march, april = tmp_path / "March.xml", tmp_path / "April.xml"
        march.write_bytes(PRIOR_XML)
        april.write_bytes(CURRENT_XML)
        st = s.state
        steps = lambda: len(st.history.past)  # noqa: E731
        with _tab(browser, _url(s, "compare")) as pg:
            pg.wait_for_function("() => !!window.LSStudio")
            loads: list[str] = []
            pg.on("load", lambda p: loads.append(p.url))
            pg.evaluate("() => { window.lsSameDocument = true; }")

            def _landed(n: int, what: str) -> None:
                """Step ``n`` is done on the server AND shown on the page. Waited for on the server
                alone, the next act could meet the page in the middle of its swap: a file dropped on
                a box that has just been taken out is lost (CI, 2026-12-28; here 33 of 67 within
                8 ms of the server's step, and 0 of 298 with this wait)."""
                _until(lambda: steps() == n, what)
                pg.wait_for_function(
                    "(n) => !!window.LSStudio && LSStudio.state().history.length === n", arg=n
                )

            pg.set_input_files("#lsFilePrior", str(march))
            _landed(1, "PRIOR loaded")
            pg.set_input_files("#lsFileCurrent", str(april))
            _landed(2, "CURRENT loaded")
            n = 2
            for sel, value in (
                ("#lsLanePrior", LANE),
                ("#lsIncludePrior", FLAG),
                ("#lsLaneCurrent", LANE),
                ("#lsIncludeCurrent", FLAG),
                ("#lsAddCurrent", AREA),
            ):
                pg.wait_for_selector(sel, state="attached")
                # PAGE RE-HOMED (item 12): a mapped card is in Data ▸ Excel columns… (was: the
                # rail, where every one of these selects stood)
                reveal(pg, sel)
                pg.select_option(sel, value)
                n += 1
                _landed(n, sel)

            # PAGE RE-HOMED (item 12): each control is opened from its menu first (``_at``): the
            # chip in Data ▸ Excel columns…, the target and the switches in Data ▸ Driving
            # slack…, the swap Data ▸ Swap (was: all in the rail)
            def _at(sel: str) -> str:
                reveal(pg, sel)
                return sel

            for act, what in (
                (lambda: pg.click(_at(f"#lsRmCurrent-{AREA.encode().hex()}")), "the chip removed"),
                (
                    lambda: (pg.fill(_at("#lsTarget"), "4"), pg.press("#lsTarget", "Enter")),
                    "target",
                ),
                (lambda: pg.click(_at("#lsShowSwitch")), "show"),
                (lambda: pg.click(_at("form[action='/onepager-compare/swap'] button")), "swap"),
                (lambda: pg.click(_at("#lsTargetClear")), "clear the target"),
            ):
                pg.wait_for_load_state()
                act()
                n += 1
                _landed(n, what)
            pg.wait_for_load_state()
            pg.click("#lsUndo")
            _landed(n - 1, "undo")
            pg.wait_for_load_state()
            pg.click("#lsRedo")
            _landed(n, "redo")
            pg.wait_for_load_state()
            gone = not pg.evaluate("() => window.lsSameDocument === true")
            assert pg.url.split("#")[0].endswith("/onepager-compare")
        prior = st.onepager_prior
        assert prior is not None and prior.source == "April.xml"  # the swap held
        return loads, gone
    finally:
        s.close()


def test_a_schedule_session_with_scripting_on_is_one_page_load(
    browser: Any, tmp_path: Path
) -> None:
    """Item 8: every change of a whole schedule session is a studio call — not one new
    document — and the server's log has each step."""
    loads, gone = _session_loads(browser, tmp_path)
    assert loads == [] and not gone, (loads, gone)


#: The script's live verbs with a schedule's three taken out: its forms post and navigate. The
#: anchor MOVED BY NAME (LODESTAR 2.7, build 2, item 9): the live verbs gained ``parts`` (remove
#: a schedule from a Timeline of several), which stays live here — only the three are taken out.
#: MOVED BY NAME again (LODESTAR 2.8, build 3, item 11): the live verbs gained ``colours`` (the
#: swimlane colours), which stays live here too. And again (item 8): ``manual`` (the items added
#: by hand), live here too — and (LODESTAR 2.8.1) ``push`` and ``grounds``.
#: lead note: and (LODESTAR 2.10) ``timescale`` (the rows of a slide's timeline).
_NO_SCHEDULE_VERBS = (
    "risks: 1, mapping: 1, target: 1, slack: 1, parts: 1, colours: 1, grounds: 1, manual: 1, "
    "push: 1, timescale: 1, percent: 1 };",
    "risks: 1, parts: 1, colours: 1, grounds: 1, manual: 1, push: 1, timescale: 1, percent: 1 };",
)


def test_mutation_schedule_forms_left_to_navigate_are_counted(browser: Any, tmp_path: Path) -> None:
    """RED first: with ``mapping``, ``target`` and ``slack`` taken out of the script's live verbs
    (in memory), the same session loads new documents — and the count says so."""
    loads, gone = _session_loads(browser, tmp_path, _NO_SCHEDULE_VERBS)
    assert loads or gone, "a session whose forms navigate was counted as one page load"
