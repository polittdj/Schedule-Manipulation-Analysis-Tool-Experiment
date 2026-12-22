"""The header in a narrower window (LODESTAR 2.8.1): the marking switch — LAW 1's control — Undo,
Redo and Quit are wholly in view from 1,440 down to 360 px, in both markings, scripting on and off.

2.8.0's header takes 1,291 px whole and neither shrank nor wrapped, so the switch stood out of the
window under 1,187 px with scripting on (ADR-0580 §8.7: the page never scrolls sideways to it).
The widths are the brief's, 20 px apart. "In view" is what the browser says: the control's box is
inside the window AND a click at its middle meets it. The red twin is 2.8.0's own header: the same
sheet, served in memory without the narrow window's rules.

A wrapped header is taller, so a pane and a menu open lower: neither may run under the marking bar
at the foot of the page.
"""

from __future__ import annotations

import datetime as dt
import re
import socketserver
import threading
from collections.abc import Iterator
from contextlib import contextmanager
from typing import Any

import pytest

from schedule_forensics.lodestar.server import LodestarServer, LodestarState
from schedule_forensics.web import lodestar_actions as la
from web.browser_chrome import chrome_kwargs

TODAY = dt.date(2026, 12, 20)
WIDTHS = tuple(range(1440, 359, -20))
#: The control's name -> its selector: LAW 1's switch, and the three the plan names beside it.
CONTROLS = {
    "marking": "#lsMarking",
    "undo": "#lsUndo",
    "redo": "#lsRedo",
    "quit": ".ls-header .ls-quit",
}
#: The narrow window's rules in the studio's sheet, from their comment to the next section's.
_NARROW = re.compile(
    r"/\* A NARROWER WINDOW \(LODESTAR 2\.8\.1\).*?(?=/\* the credit strip \*/)", re.S
)
#: ...and where they begin: above this nothing of the header may have changed.
BREAKPOINT = 1300


@pytest.fixture(scope="module")
def browser() -> Iterator[Any]:
    pytest.importorskip("playwright", reason="playwright not installed (runtime stays stdlib-only)")
    from playwright.sync_api import sync_playwright

    pw = sync_playwright().start()
    b = pw.chromium.launch(**chrome_kwargs())
    yield b
    b.close()
    pw.stop()


def _act(st: LodestarState, verb: str, page: str = "timeline", **params: str) -> None:
    got = la.perform(st, st.history, verb, {"page": page, **params}, max_bytes=20 << 20)
    assert got.label, got.toast


@contextmanager
def _studio(sheet: Any = None) -> Iterator[tuple[LodestarState, int]]:
    """A session with an example slide on both pages, a step to undo and one to redo; ``sheet``
    rewrites the studio's stylesheet in memory."""
    st = LodestarState()
    _act(st, "example")
    _act(st, "example", "compare")
    _act(st, "title", title="One")
    _act(st, "title", title="Two")
    assert st.history.undo(st)
    srv = LodestarServer(0, st, TODAY)
    if sheet is not None:
        data, ctype = srv.assets["lodestar_studio.css"]
        srv.assets["lodestar_studio.css"] = (sheet(data.decode("utf-8")).encode("utf-8"), ctype)
    thread = threading.Thread(target=srv.serve_forever, kwargs={"poll_interval": 0.05}, daemon=True)
    thread.start()
    try:
        yield st, int(srv.server_port)
    finally:
        socketserver.BaseServer.shutdown(srv)
        srv.server_close()
        thread.join(timeout=10)


def _of_2_8_0(css: str) -> str:
    """The sheet with the narrow window's rules out — 2.8.0's header."""
    out, taken = _NARROW.subn("", css)
    assert taken == 1 and "max-width:1000px" not in out
    return out


@contextmanager
def _tab(browser: Any, port: int, *, scripting: bool, page: str = "/onepager") -> Iterator[Any]:
    ctx = browser.new_context(
        viewport={"width": 1440, "height": 720},
        java_script_enabled=scripting,
        reduced_motion="reduce",
    )
    if scripting:
        ctx.add_init_script(
            "try { sessionStorage.setItem('lodestar-tour-seen', '1'); } catch (e) {}"
        )
    tab = ctx.new_page()
    try:
        tab.goto(f"http://127.0.0.1:{port}{page}", wait_until="load")
        if scripting:
            tab.wait_for_function("() => window.LSStudio && LSStudio.state().layout !== null")
        tab.evaluate("() => document.fonts.ready.then(() => 0)")
        yield tab
    finally:
        ctx.close()


_BOXES = """(sel) => Object.fromEntries(Object.entries(sel).map(([name, s]) => {
  const e = document.querySelector(s), r = e.getBoundingClientRect();
  const hit = document.elementFromPoint((r.left + r.right) / 2, (r.top + r.bottom) / 2);
  return [name, {box: [r.left, r.top, r.right, r.bottom],
    seen: r.width > 0 && r.left >= 0 && r.top >= 0 && r.right <= innerWidth
      && r.bottom <= innerHeight && !!hit && e.contains(hit)}];
}))"""


def _out_of_view(tab: Any) -> dict[str, list[int]]:
    """``{control: the widths it is not wholly in view at}`` — none is the answer wanted."""
    out: dict[str, list[int]] = {}
    for width in WIDTHS:
        tab.set_viewport_size({"width": width, "height": 720})
        for name, got in tab.evaluate(_BOXES, CONTROLS).items():
            if not got["seen"]:
                out.setdefault(name, []).append(width)
    return out


@pytest.mark.parametrize("scripting", [True, False], ids=["script", "no-script"])
@pytest.mark.parametrize("unclassified", [False, True], ids=["cui", "unclassified"])
def test_the_marking_switch_undo_redo_and_quit_are_in_view_at_every_width(
    browser: Any, scripting: bool, unclassified: bool
) -> None:
    with _studio() as (st, port):
        st.unclassified = unclassified
        with _tab(browser, port, scripting=scripting) as tab:
            assert _out_of_view(tab) == {}


@pytest.mark.parametrize("scripting", [True, False], ids=["script", "no-script"])
@pytest.mark.parametrize("unclassified", [False, True], ids=["cui", "unclassified"])
def test_mutation_the_header_of_2_8_0_is_named(
    browser: Any, scripting: bool, unclassified: bool
) -> None:
    """RED first: the sheet without the narrow window's rules is 2.8.0's. The same check names the
    switch, from the widths ADR-0580 §8.7 and the plan's attacker measured down to 360 px."""
    first = {(True, False): 1180, (True, True): 1120, (False, False): 760, (False, True): 700}
    with _studio(_of_2_8_0) as (st, port):
        st.unclassified = unclassified
        with _tab(browser, port, scripting=scripting) as tab:
            out = _out_of_view(tab)
    assert out["marking"] == [w for w in WIDTHS if w <= first[(scripting, unclassified)]]
    assert set(out["quit"]) > set(out["marking"])


_HEADER = """() => [...document.querySelectorAll('.ls-header, .ls-header *')].map(e => {
  const r = e.getBoundingClientRect(); return [e.tagName, r.left, r.top, r.width, r.height]; })"""


@pytest.mark.parametrize("scripting", [True, False], ids=["script", "no-script"])
def test_above_the_breakpoint_the_header_is_2_8_0s_box_for_box(
    browser: Any, scripting: bool
) -> None:
    """Every element of the header, at 1,440 to 1,301 px, stands where 2.8.0's sheet stood it —
    and at the first width under the breakpoint that needs it (1,280) it does not: the check sees
    a header that moved."""
    seen = {}
    for name, sheet in (("now", None), ("2.8.0", _of_2_8_0)):
        with _studio(sheet) as (_st, port), _tab(browser, port, scripting=scripting) as tab:
            for width in (1440, 1380, 1320, BREAKPOINT + 1, 1280, 1000):
                tab.set_viewport_size({"width": width, "height": 720})
                seen[(name, width)] = tab.evaluate(_HEADER)
    assert len(seen[("now", 1440)]) > 30
    for width in (1440, 1380, 1320, BREAKPOINT + 1):
        assert seen[("now", width)] == seen[("2.8.0", width)], width
    assert seen[("now", 1000)] != seen[("2.8.0", 1000)]
    if scripting:
        assert seen[("now", 1280)] != seen[("2.8.0", 1280)]


_OPENED = """() => {
  const foot = [...document.querySelectorAll('.ls-root > .ls-mark-bar')].pop();
  const limit = foot.getBoundingClientRect().top, out = {}, bar = document.getElementById('lsBar');
  const add = (name, e) => { const r = e.getBoundingClientRect();
    if (r.height < 40) out[name] = 'only ' + r.height + ' px high';
    else if (r.bottom > limit) out[name] = Math.round(r.bottom - limit); };
  let n = 0;
  for (const p of bar.querySelectorAll('.ls-pane')) {
    p.classList.add('is-open'); add(p.id, p); p.classList.remove('is-open'); n++;
  }
  for (const d of bar.querySelectorAll('details.ls-menu')) {
    d.open = true;
    add(d.querySelector('summary').textContent.trim(), d.querySelector('.ls-menu-list'));
    d.open = false; n++;
  }
  return [n, out];
}"""


def _under_the_foot(browser: Any, sheet: Any = None) -> dict[tuple[str, int, int], Any]:
    """Every pane and menu that runs under the marking bar at the foot (by how many pixels), or is
    squeezed to nothing, at each breakpoint's widths in a short window."""
    wrong: dict[tuple[str, int, int], Any] = {}
    with _studio(sheet) as (_st, port):
        for page in ("/onepager", "/onepager-compare"):
            with _tab(browser, port, scripting=True, page=page) as tab:
                for width in (1440, 1301, 1300, 1001, 1000, 760, 581, 580, 440, 360):
                    for height in (450, 600, 720):
                        tab.set_viewport_size({"width": width, "height": height})
                        opened, out = tab.evaluate(_OPENED)
                        assert opened >= 15, (page, opened)
                        for name, by in out.items():
                            wrong[(f"{page} {name}", width, height)] = by
    return wrong


def test_no_pane_and_no_menu_runs_under_the_marking_bar_at_the_foot(browser: Any) -> None:
    assert _under_the_foot(browser) == {}


def test_mutation_a_pane_as_tall_as_under_a_56_px_header_is_named(browser: Any) -> None:
    """RED first: the wrapped header WITHOUT its panes' and menus' own limits (a pane keeps the
    limit written for a 56-px header): a pane or menu runs under the foot's bar, only where the
    header wraps — and is named with its window."""

    def tall(css: str) -> str:
        out, taken = re.subn(
            r"\n  \.ls-(?:pane|menu-list)\{max-height:calc\(100vh - \d{3}px\)[^}]*\}", "", css
        )
        assert taken == 4, taken
        return out

    wrong = _under_the_foot(browser, tall)
    assert wrong and all(width <= 1000 for _n, width, _h in wrong), wrong
    assert {n.split()[1] for n, _w, _h in wrong} >= {"lsPaneRestore", "File"}, sorted(wrong)
