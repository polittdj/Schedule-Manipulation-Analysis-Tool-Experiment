"""The page's hygiene in a real browser (LODESTAR 2.5, sub-stage P1; attacks SKC3-06, SK8A-02).

With scripting OFF (``java_script_enabled=False``, the Dark view — a no-script page has one):

* **no visible control is dead** — every visible ``button``, ``select``, ``input``,
  ``textarea``, ``[role=button]`` and ``a`` is a control of a form the server answers, or a link
  with an ``href``. The five controls only the studio's script can work are hidden;
* **the tables are readable** — the DATA drawer, which only the script can open, is shown, its
  rows visible; on a pair of schedules holding a driving-slack target the three slack headings and
  a value too; and its wide tables scroll inside their own box, never the page.

With scripting ON the drawer stays closed until its button is pressed, and the five controls
are there and do their work. The no-script claims that need no browser (the marks, the rules)
are pinned in ``test_lodestar_page_hygiene.py``, which blocks a merge; these run in CI's browser
job. Every id, heading and sentence below is TYPED here.
"""

from __future__ import annotations

import io
import socketserver
import threading
import zipfile
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path
from typing import Any

import pytest
import test_lodestar_studio_schedule_controls as cc
from lodestar_menus_kit import reveal
from lodestar_probe import ROWS, form, request, twin_xlsx
from test_lodestar_frame_browser import _over, _ratio, _rgba

from schedule_forensics.lodestar.server import LodestarServer, LodestarState
from web.browser_chrome import chrome_kwargs

#: The three driving-slack headings of Compare's DATA drawer (typed: the oracle).
SLACK_HEADINGS = (
    "Prior driving slack (working days)",
    "Current driving slack (working days)",
    "Driving slack change (working days)",
)
#: The five controls only the script can work: ``selector -> what it is``.
FIVE = {
    "[data-ls-dismiss]": "the notice's Dismiss",
    "[data-ls-explain]": "How to read this",
    "[data-ls-data]": "the data grid",
    "[data-ls-full]": "the full-screen slide",
    "#lsPrint": "Print",
}

#: Every visible control that no form the page names owns and that is no link with an href:
#: ``tag #id [data-…] "its name"`` — and the action of every form that owns one.
_DEAD = r"""() => {
  const dead = [], actions = new Set();
  for (const el of document.querySelectorAll('button, select, input, textarea, [role=button], a')) {
    if (el.type === 'hidden') continue;
    const r = el.getBoundingClientRect(), cs = getComputedStyle(el);
    if (!(r.width > 0 && r.height > 0) || cs.visibility === 'hidden') continue;
    let alive = false;
    if (el.tagName === 'A') alive = el.hasAttribute('href');
    else if (el.form && el.form.getAttribute('action')) {
      alive = !(el.tagName === 'BUTTON' && el.type === 'button');
      if (alive) actions.add(el.form.getAttribute('action'));
    }
    if (!alive) dead.push(el.tagName + (el.id ? ' #' + el.id : '') + ' ' +
      [...el.attributes].filter(a => a.name.startsWith('data-')).map(a => a.name).join(',') +
      ' "' + (el.getAttribute('aria-label') || el.textContent || el.value || '')
        .trim().slice(0, 40) + '"');
  }
  return {dead, actions: [...actions]};
}"""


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
def _served() -> Iterator[cc.Live]:
    st = LodestarState(onepager_today=None)
    srv = LodestarServer(0, st, cc.TODAY)
    thread = threading.Thread(target=srv.serve_forever, kwargs={"poll_interval": 0.05}, daemon=True)
    thread.start()
    try:
        yield cc.Live(srv, st, thread)
    finally:
        socketserver.BaseServer.shutdown(srv)
        srv.server_close()
        thread.join(timeout=10)


def _load(live: cc.Live, state: str) -> None:
    """``empty``: nothing loaded. ``example``: the example list and the example pair, by their
    own forms. ``schedule``: a mapped schedule on the Timeline, a mapped pair holding a
    driving-slack target."""
    if state == "empty":
        return
    if state == "example":
        for path in ("/onepager/example", "/onepager-compare/example"):
            got = form(live.port, path, {})
            assert got.status == 303, (path, got.status)
        return
    cc._drop(live, "March.xml", cc.PRIOR_XML)
    cc._choose(live, "list")
    cc._mapped_pair(live)
    assert live.press("/onepager-compare/target", {"target": "4"}) == "/onepager-compare#lsSlack"


@contextmanager
def _page(browser: Any, live: cc.Live, page: str, *, scripting: bool) -> Iterator[Any]:
    ctx = browser.new_context(
        viewport={"width": 1440, "height": 900},
        java_script_enabled=scripting,
        reduced_motion="reduce",
    )
    ctx.add_init_script(
        "try { localStorage.setItem('lodestar-view', 'dark');"
        " sessionStorage.setItem('lodestar-tour-seen', '1');"
        " window.__printed = 0; window.print = () => { window.__printed += 1; }; } catch (e) {}"
    )
    tab = ctx.new_page()
    errors: list[str] = []
    tab.on("pageerror", lambda e: errors.append(str(e)))
    try:
        tab.goto(f"http://127.0.0.1:{live.port}{cc.PATH[page]}")
        yield tab
        assert errors == [], errors
    finally:
        ctx.close()


@pytest.mark.parametrize("page", ["timeline", "compare"])
def test_with_scripting_off_no_visible_control_is_dead(browser: Any, page: str) -> None:
    """Attack SKC3-06 / SK8A-02: with scripting off, a visible button no form owns does nothing
    when pressed. In each state — the EMPTY page, the example list and pair (the notice's
    Dismiss shows), a mapped schedule pair holding a target — every visible control is a form's
    or a link; and every form so used is one the server ANSWERS (a POST to its action is not "no
    route"). Seen red on the tree before P1: the five script-only controls, on both pages; and
    before F (ZF-05) on the empty pages: "Choose a file" / "Choose the PRIOR list" / "Choose the
    CURRENT list" (``data-ls-pick``)."""
    for state in ("empty", "example", "schedule"):
        with _served() as live:
            _load(live, state)
            with _page(browser, live, page, scripting=False) as tab:
                assert tab.evaluate("document.documentElement.classList.contains('no-js')")
                got = tab.evaluate(_DEAD)
            assert got["dead"] == [], (state, page, got["dead"])
            assert got["actions"], (state, page)
        for action in got["actions"]:
            # a fresh server per action: one of them is Quit, which stops the server it answers
            with _served() as fresh:
                answered = request(
                    fresh.port,
                    "POST",
                    action,
                    body=b"",
                    headers=[("Content-Type", "application/x-www-form-urlencoded")],
                )
                assert answered.status != 404, (state, page, action)


@pytest.mark.parametrize("page", ["timeline", "compare"])
def test_the_tables_are_readable_with_scripting_off(browser: Any, page: str) -> None:
    """With scripting off the DATA drawer's button cannot open it, so the drawer is SHOWN: its
    rows are visible; on a pair of schedules with a target its three driving-slack headings and
    a value are; and its wide tables scroll in their own box — the page is never pushed wider
    than the window. Seen red on the tree before P1: the drawer stood under ``hidden``."""
    for state in ("example", "schedule"):
        with _served() as live:
            _load(live, state)
            with _page(browser, live, page, scripting=False) as tab:
                assert tab.is_visible("#lsData"), (state, page)
                assert tab.locator("#lsData tbody tr").first.is_visible(), (state, page)
                wide = tab.evaluate(
                    "() => [document.documentElement.scrollWidth, window.innerWidth]"
                )
                assert wide[0] <= wide[1], (state, page, wide)
                if state == "schedule" and page == "compare":
                    heads = tab.eval_on_selector_all(
                        "#lsData th", "els => els.map(e => e.textContent.trim())"
                    )
                    assert [h for h in SLACK_HEADINGS if h not in heads] == [], heads
                    col = heads.index(SLACK_HEADINGS[1])
                    cell = tab.locator(
                        f"#lsData table >> nth=0 >> tbody tr >> nth=0 >> td >> nth={col}"
                    )
                    cell.scroll_into_view_if_needed()
                    assert cell.is_visible() and cell.inner_text().strip() not in ("", "—"), (
                        cell.inner_text()
                    )


def test_with_scripting_on_the_drawer_stays_closed_until_asked_and_the_five_controls_work(
    browser: Any,
) -> None:
    """With scripting on, nothing of the no-script rules shows: the drawer is closed until its
    button opens it (and closes again), and each of the five controls is visible and does its
    work — Dismiss removes the notice, the grid opens the drawer, the full-screen slide opens,
    Print prints, "How to read this" starts the demo."""
    with _served() as live:
        _load(live, "example")
        with _page(browser, live, "timeline", scripting=True) as tab:
            tab.wait_for_function("() => window.LSStudio && LSStudio.state().layout !== null")
            assert not tab.evaluate("document.documentElement.classList.contains('no-js')")
            assert tab.is_hidden("#lsData")
            for selector, what in FIVE.items():
                # PAGE RE-HOMED (item 12): Print is File ▸ Print every slide (was: the rail's
                # "4 · Take it with you" button) — visible once its menu is open
                reveal(tab, selector)
                assert tab.locator(selector).first.is_visible(), what
            tab.click("[data-ls-dismiss]")
            assert tab.locator(".ls-main .aismat-toast").count() == 0
            tab.click("[data-ls-data]")
            assert tab.is_visible("#lsData")
            tab.click("[data-ls-data]")
            assert tab.is_hidden("#lsData")
            tab.click("[data-ls-full]")
            tab.wait_for_selector("#lsFull", state="visible")
            tab.keyboard.press("Escape")
            tab.wait_for_selector("#lsFull", state="hidden")
            reveal(tab, "#lsPrint")  # PAGE RE-HOMED (item 12): File ▸ Print every slide
            tab.click("#lsPrint")
            tab.wait_for_function("() => window.__printed === 1")
            tab.click("[data-ls-explain]")
            tab.wait_for_selector("#lsDemoNote", state="visible")


#: Each page's upload forms in the rail — the plain way in with scripting off: ``(form, file box)``.
UPLOADS = {
    "timeline": (("#lsDrop", "#lsFile"),),
    "compare": (("#lsSlotPrior", "#lsFilePrior"), ("#lsSlotCurrent", "#lsFileCurrent")),
}
#: The empty page's three script-only buttons (ZF-05).
PICKS = "[data-ls-pick]"


@pytest.mark.parametrize("page", ["timeline", "compare"])
def test_with_scripting_off_an_empty_page_takes_its_file_by_the_rail_upload_form(
    browser: Any, page: str
) -> None:
    """ZF-05: on an EMPTY page with scripting off the main column's "Choose …" buttons (which
    only the script can work) are hidden, and the plain way in is visible and works: each of the
    rail's upload forms shows its "Choose" label and its Upload button; a file chosen in its box
    and Upload pressed lands on the slide (an Excel list: the slide frame is drawn)."""
    with _served() as live, _page(browser, live, page, scripting=False) as tab:
        picks = tab.locator(PICKS)
        assert picks.count() == len(UPLOADS[page]), page
        assert not any(picks.nth(n).is_visible() for n in range(picks.count())), page
        for form_sel, box in UPLOADS[page]:
            assert tab.locator(f"label[for={box[1:]}]").is_visible(), (page, box)
            upload = tab.locator(f"{form_sel} button[type=submit]")
            assert upload.is_visible() and upload.inner_text().strip() == "Upload", page
            xlsx = {"name": "list.xlsx", "mimeType": "application/octet-stream"}
            tab.set_input_files(box, files=[{**xlsx, "buffer": twin_xlsx(ROWS)}])
            with tab.expect_navigation():
                upload.click()
        assert tab.locator("#lsSlideBox").is_visible(), page
        docs = (
            [live.state.onepager]
            if page == "timeline"
            else [live.state.onepager_prior, live.state.onepager_current]
        )
        assert all(d is not None and d.items for d in docs), page


#: The one line under an empty slide frame with scripting off (ZF-10) — TYPED. RE-WORDED,
#: PAGE RE-HOMED (LODESTAR 2.8, item 12): the downloads are the File menu's entries now, the
#: rail's "4 · Take it with you" is gone. Was: "… The downloads under “4 · Take it with you” are
#: complete without it."
NO_SCRIPT_LINE = (
    "The slide is drawn by this page's script, and scripting is off. The downloads in the File "
    "menu are complete without it."
)
VIEWS = ("dark", "bright", "contrast", "console")
_INK_AND_GROUND = r"""(sel) => {
  const el = document.querySelector(sel), grounds = [];
  for (let e = el; e; e = e.parentElement) grounds.push(getComputedStyle(e).backgroundColor);
  return {ink: getComputedStyle(el).color, grounds};
}"""


def _contrast(tab: Any, sel: str) -> float:
    """The line's ink against what is under it: every ancestor's background colour composited
    from the canvas (white) up — WCAG 2.x arithmetic (``test_lodestar_frame_browser``'s)."""
    got = tab.evaluate(_INK_AND_GROUND, sel)
    ground: tuple[float, float, float] = (255.0, 255.0, 255.0)
    for css in reversed(got["grounds"]):
        ground = _over(_rgba(css), ground)
    return _ratio(_over(_rgba(got["ink"]), ground), ground)


@pytest.mark.parametrize("state", ["schedule", "example"])
def test_with_scripting_off_one_line_says_why_the_slide_frame_is_empty(
    browser: Any, state: str
) -> None:
    """ZF-10: with scripting off the slide frame is empty (a schedule's and an Excel list's, on
    the Timeline and on Compare): ONE plain line under it says why and that the downloads do not
    need the script — visible, its words as typed, at least 4.5:1 in each of the four views; not
    shown in print; not shown with scripting on. Its second sentence is TRUE: with scripting off
    each download of the File menu (since item 12; "4 · Take it with you" before) is pressed and
    its file arrives whole (a PowerPoint
    with its slide, a workbook, a PDF)."""
    with _served() as live:
        _load(live, state)
        for page in ("timeline", "compare"):
            with _page(browser, live, page, scripting=False) as tab:
                line = tab.locator("#lsNoScriptSlide")
                assert line.count() == 1 and line.is_visible(), (state, page)
                assert " ".join(line.inner_text().split()) == NO_SCRIPT_LINE
                assert tab.locator("#lsSlideBox").is_visible()
                for view in VIEWS:
                    tab.evaluate(
                        "(v) => document.documentElement.setAttribute('data-theme', v)", view
                    )
                    ratio = _contrast(tab, "#lsNoScriptSlide")
                    assert ratio >= 4.5, (state, page, view, round(ratio, 2))
                for link, magic in (("#lsPptx", b"PK"), ("#lsXlsx", b"PK"), ("#lsPdf", b"%PDF")):
                    # PAGE RE-HOMED (item 12): File ▸ Export … — the menu opened by its summary,
                    # a <details>, with scripting off (was: the rail's download buttons)
                    reveal(tab, link)
                    with tab.expect_download() as got:
                        tab.click(link)
                    path = got.value.path()
                    data = Path(path).read_bytes()
                    assert data[: len(magic)] == magic, (state, page, link, data[:8])
                    if link == "#lsPptx":
                        with zipfile.ZipFile(io.BytesIO(data)) as z:
                            assert "ppt/slides/slide1.xml" in z.namelist(), (state, page)
                tab.emulate_media(media="print")
                assert not line.is_visible(), (state, page, "print")
            with _page(browser, live, page, scripting=True) as tab:
                tab.wait_for_function("() => window.LSStudio && LSStudio.state().layout !== null")
                assert not tab.locator("#lsNoScriptSlide").is_visible(), (state, page)
