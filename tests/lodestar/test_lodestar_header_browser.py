"""The header in a narrower window (LODESTAR 2.8.1): the marking switch — LAW 1's control — Undo,
Redo and Quit are wholly in view from 1,440 down to 360 px, in both markings, scripting on and off.

2.8.0's header takes 1,291 px whole and neither shrank nor wrapped, so the switch stood out of the
window under 1,187 px with scripting on (ADR-0580 §8.7: the page never scrolls sideways to it).
The widths are the brief's, 20 px apart. "In view" is what the browser says: the control's box is
inside the window AND a click at its middle meets it. The red twin is 2.8.0's own header: the same
sheet, served in memory without the narrow window's rules.

A wrapped header is taller, so a pane and a menu open lower: neither may run under the marking bar
at the foot of the page.

LAW 1 itself is the two marking bars: both are PINNED, wholly in view and under nothing, at every
width and from 200 px high (verifier A192 F1: the wrapped header pushed the foot's bar out of a
narrow and short window, whose frame hides its overflow). Held by name, with red twins.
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
    # RE-DERIVED 2026-12-28 (ADR-0597), each one step of 20 px lower: the head and "Marco" take
    # about 20 px less than the star and "LODESTAR" did. Was: 1180, 1120, 760, 700
    first = {(True, False): 1160, (True, True): 1100, (False, False): 740, (False, True): 680}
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
    and at a width under the breakpoint that needs it (1,240; 1,280 until ADR-0597's narrower
    name) it does not: the check sees a header that moved."""
    seen = {}
    for name, sheet in (("now", None), ("2.8.0", _of_2_8_0)):
        with _studio(sheet) as (_st, port), _tab(browser, port, scripting=scripting) as tab:
            for width in (1440, 1380, 1320, BREAKPOINT + 1, 1240, 1000):
                tab.set_viewport_size({"width": width, "height": 720})
                seen[(name, width)] = tab.evaluate(_HEADER)
    assert len(seen[("now", 1440)]) > 30
    for width in (1440, 1380, 1320, BREAKPOINT + 1):
        assert seen[("now", width)] == seen[("2.8.0", width)], width
    assert seen[("now", 1000)] != seen[("2.8.0", 1000)]
    if scripting:
        assert seen[("now", 1240)] != seen[("2.8.0", 1240)]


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
                        assert tab.query_selector("#lsBar .ls-pane#lsPaneGrounds"), page
                        assert tab.query_selector("#lsBar .ls-pane#lsPaneTimescale"), page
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


# ── both marking bars, by name (verifier A192, F1) ───────────────────────────────────────────────
HEIGHTS = (*range(200, 451, 25), 330)
PAGES = ("/onepager", "/onepager-compare")
#: Is each bar there, wholly inside the window, and on top at fifteen points of it? ``{}`` is the
#: answer wanted; a bar that fails is NAMED, with its box and what lies over it.
_BARS = """() => {
  const out = {};
  for (const name of ['top', 'bottom']) {
    const bar = document.querySelector('#lsRoot > .ls-mark-bar.' + name);
    if (!bar) { out[name] = 'missing'; continue; }
    const r = bar.getBoundingClientRect();
    if (!(r.width > 0 && r.height > 0 && r.left >= 0 && r.right <= innerWidth
          && r.top >= 0 && r.bottom <= innerHeight && bar.textContent.trim())) {
      out[name] = 'out of view, y ' + Math.round(r.top) + ' to ' + Math.round(r.bottom); continue; }
    for (const x of [0.02, 0.25, 0.5, 0.75, 0.98]) for (const y of [0.1, 0.5, 0.9]) {
      const at = document.elementFromPoint(r.left + r.width * x, r.top + r.height * y);
      if (!at || !bar.contains(at))
        out[name] = 'under ' + (at && (at.id || at.className || at.tagName));
    }
  }
  return out;
}"""
#: Everything of the menu bar that opens, and the handling notice: ``[kind, id]``.
_OPENS = """() => [
  ...[...document.querySelectorAll('#lsBar details.ls-menu')].map(d => ['menu', d.id]),
  ...[...document.querySelectorAll('#lsBar .ls-pane')].map(p => ['pane', p.id]),
  ['notice', 'complianceDrawer']]"""
_OPEN = """([kind, id, on]) => { const e = document.getElementById(id);
  if (kind === 'pane') e.classList.toggle('is-open', on); else e.open = on; }"""


def _bars_at_every_size(tab: Any) -> dict[str, list[tuple[int, int]]]:
    """``{bar: the windows it is not wholly in view in, or is covered in}`` over the whole grid."""
    wrong: dict[str, list[tuple[int, int]]] = {}
    for height in HEIGHTS:
        for width in WIDTHS:
            tab.set_viewport_size({"width": width, "height": height})
            for name in tab.evaluate(_BARS):
                wrong.setdefault(name, []).append((width, height))
    return wrong


def _more(rule: str) -> Any:
    """The sheet with one rule after it."""
    return lambda css: css + "\n" + rule


#: The pin, taken off: the bars are where the frame's column puts them (2.8.0's rule).
_UNPINNED = "#lsRoot>.ls-mark-bar{position:relative!important}"


@pytest.mark.parametrize("scripting", [True, False], ids=["script", "no-script"])
@pytest.mark.parametrize("unclassified", [False, True], ids=["cui", "unclassified"])
def test_the_top_and_the_bottom_marking_bar_are_in_view_at_every_width_and_height(
    browser: Any, scripting: bool, unclassified: bool
) -> None:
    with _studio() as (st, port):
        st.unclassified = unclassified
        for page in PAGES:
            with _tab(browser, port, scripting=scripting, page=page) as tab:
                assert _bars_at_every_size(tab) == {}, page


@pytest.mark.parametrize(
    ("rule", "named"),
    [
        (_UNPINNED, {"bottom"}),
        ("@media (max-width:1000px){.ls-mark-bar.bottom{display:none}}", {"bottom"}),
        ("@media (max-width:1000px){.ls-mark-bar.top{display:none}}", {"top"}),
        (
            "#lsRoot>.top{z-index:0}.ls-header{position:relative;z-index:1;margin-top:-9px}",
            {"top"},
        ),
    ],
    ids=["unpinned", "no-bottom", "no-top", "header-over-top"],
)
def test_mutation_a_marking_bar_out_of_view_or_covered_is_named(
    browser: Any, rule: str, named: set[str]
) -> None:
    """RED first: the bars not pinned (the foot's bar leaves a narrow, short window), either bar
    taken away in a narrow window, and the header drawn over the top one. Each names its bar."""
    with _studio(_more(rule)) as (_st, port), _tab(browser, port, scripting=True) as tab:
        wrong = _bars_at_every_size(tab)
    assert set(wrong) == named, {k: v[:5] for k, v in wrong.items()}
    if rule == _UNPINNED:
        assert (360, 200) in wrong["bottom"] and (1440, 450) not in wrong["bottom"]


def _bars_with_each_thing_open(
    browser: Any, sheet: Any = None, *, scripting: bool = True
) -> dict[tuple[str, int, int], dict[str, str]]:
    """The bars out of view or covered while a menu, a pane or the handling notice is open."""
    wrong: dict[tuple[str, int, int], dict[str, str]] = {}
    with _studio(sheet) as (_st, port):
        for page in PAGES:
            with _tab(browser, port, scripting=scripting, page=page) as tab:
                opens = tab.evaluate(_OPENS)
                assert len(opens) >= 16, (page, opens)
                panes = {"lsPaneTimescale", "lsPaneGrounds", "lsPaneColours"}
                assert panes <= {ident for _kind, ident in opens}
                for width in (1440, 1301, 1000, 760, 580, 360):
                    for height in (200, 330, 450, 720):
                        tab.set_viewport_size({"width": width, "height": height})
                        for kind, ident in opens:
                            tab.evaluate(_OPEN, [kind, ident, True])
                            got = tab.evaluate(_BARS)
                            tab.evaluate(_OPEN, [kind, ident, False])
                            if got:
                                wrong[(f"{page} {ident}", width, height)] = got
    return wrong


@pytest.mark.parametrize("scripting", [True, False], ids=["script", "no-script"])
def test_no_menu_pane_or_notice_covers_a_marking_bar_or_moves_it(
    browser: Any, scripting: bool
) -> None:
    assert _bars_with_each_thing_open(browser, scripting=scripting) == {}


def test_mutation_a_menu_a_pane_and_the_notice_over_a_bar_are_named(browser: Any) -> None:
    """RED first: the bars not lifted over what opens. A menu, a pane and the handling notice are
    each named, over the bar at the foot."""
    wrong = _bars_with_each_thing_open(browser, _more("#lsRoot>.ls-mark-bar{z-index:0}"))
    assert {b for got in wrong.values() for b in got} == {"bottom"}
    named = {n.split()[1] for n, _w, _h in wrong}
    assert named >= {"lsMenuFile", "lsPaneRestore", "complianceDrawer"}, named


def _bars_in_a_scrolled_frame(browser: Any, sheet: Any = None) -> dict[str, str]:
    """The frame hides its overflow but still SCROLLS to what takes the focus: the bars after a
    keyboard user reached the foot of a low window."""
    with _studio(sheet) as (_st, port), _tab(browser, port, scripting=True) as tab:
        tab.set_viewport_size({"width": 360, "height": 200})
        scrolled = tab.evaluate(
            "() => { [...document.querySelectorAll('.ls-status a')].pop().focus();"
            " return document.getElementById('lsRoot').scrollTop; }"
        )
        assert scrolled > 0, "the control: this window scrolls its frame"
        return dict(tab.evaluate(_BARS))


def test_both_bars_stay_when_the_focus_scrolls_the_frame(browser: Any) -> None:
    assert _bars_in_a_scrolled_frame(browser) == {}


def test_mutation_a_top_bar_that_scrolls_away_with_the_frame_is_named(browser: Any) -> None:
    wrong = _bars_in_a_scrolled_frame(browser, _more("#lsRoot>.ls-mark-bar.top{position:relative}"))
    assert set(wrong) == {"top"}, wrong


def _bars_under_three_messages(
    browser: Any, sheet: Any = None
) -> dict[tuple[int, int], dict[str, str]]:
    """The bars out of view or covered while the page shows three messages at once (the most it
    keeps) — each as long as the longest a restore says — in windows of every height up to 900, and
    in a low one whose frame the keyboard's focus has scrolled (re-verifier A192, N2)."""
    wrong: dict[tuple[int, int], dict[str, str]] = {}
    with _studio(sheet) as (_st, port), _tab(browser, port, scripting=True) as tab:
        for width in (1440, 1000, 580, 360):
            for height in (*HEIGHTS, 512, 614, 633, 768, 900):
                tab.set_viewport_size({"width": width, "height": height})
                tab.evaluate(
                    "() => { const a = [...document.querySelectorAll('.ls-status a')].pop();"
                    " a.focus(); a.scrollIntoView(); }"
                )
                shown = tab.evaluate(
                    "() => { const box = document.getElementById('lsToasts'); box.innerHTML = '';"
                    " for (let i = 0; i < 3; i++) { const n = document.createElement('div');"
                    " n.className = 'aismat-toast aismat-toast--warn'; n.textContent ="
                    " 'The file was not loaded: it holds no task with both dates. '.repeat(13);"
                    " box.appendChild(n); } const r = box.lastChild.getBoundingClientRect();"
                    " return r.height > 30 && r.bottom <= innerHeight; }"
                )
                assert shown, (width, height)
                got = tab.evaluate(_BARS)
                if got:
                    wrong[(width, height)] = got
    return wrong


def test_three_messages_at_once_cover_no_marking_bar(browser: Any) -> None:
    assert _bars_under_three_messages(browser) == {}


def test_mutation_messages_stacked_over_the_top_bar_are_named(browser: Any) -> None:
    free = "#lsToasts{max-height:none;overflow:visible}"
    wrong = _bars_under_three_messages(browser, _more(free))
    assert wrong and {b for got in wrong.values() for b in got} == {"top"}, wrong


def test_the_credit_and_the_handling_notice_are_in_reach_at_every_width(browser: Any) -> None:
    """The credit strip gives way in a narrow window — 143 px high at 360 px wide in 2.8.0, whose
    sheet is the twin — never the credit or the notice: at an ordinary height both lie wholly in
    the window at every width, and the opened notice is read to its last line without leaving it."""
    parts = {"credit": ".ls-credit .ls-credit-who", "mail": ".ls-credit .ls-credit-who a",
             "notice": "#complianceDrawer > summary"}  # fmt: skip
    wrong: dict[tuple[str, int], Any] = {}
    strip = "() => document.querySelector('.ls-credit').getBoundingClientRect().height"
    with _studio(_of_2_8_0) as (_st, port), _tab(browser, port, scripting=True) as tab:
        tab.set_viewport_size({"width": 360, "height": 720})
        # far over the 70 px allowed below. Not "143": its keys (⌘, ⇧) are drawn in whatever font
        # the machine has for them, and wrap to a line less on CI's (126.5 px, run 51165380969)
        assert tab.evaluate(strip) > 100
    with _studio() as (_st, port), _tab(browser, port, scripting=True) as tab:
        for width in WIDTHS:
            tab.set_viewport_size({"width": width, "height": 720})
            if tab.evaluate(strip) > 70:
                wrong[("strip", width)] = tab.evaluate(strip)
            for name, box in tab.evaluate(
                "(sel) => Object.fromEntries(Object.entries(sel).map(([n, s]) => { const r ="
                " document.querySelector(s).getBoundingClientRect(); return [n, [r.left, r.top,"
                " r.right, r.bottom]]; }))",
                parts,
            ).items():
                left, top, right, bottom = box
                if not (0 <= left < right <= width and 0 < top < bottom < 720):
                    wrong[(name, width)] = box
            last = tab.evaluate(
                "() => { const d = document.getElementById('complianceDrawer'); d.open = true;"
                " const b = d.querySelector('.compliance-body'), p = b.lastElementChild;"
                " b.scrollTop = b.scrollHeight; const r = p.getBoundingClientRect(),"
                " o = b.getBoundingClientRect(), at = document.elementFromPoint((r.left + r.right)"
                " / 2, r.bottom - 4);"
                " const ok = o.left >= 0 && o.right <= innerWidth && p.contains(at);"
                " b.scrollTop = 0; d.open = false; return ok; }"
            )
            if not last:
                wrong[("opened notice", width)] = last
            for height in (512, 450, 420):  # re-verifier A192, N4: its limits bite only here
                tab.set_viewport_size({"width": width, "height": height})
                gap = tab.evaluate(
                    "() => { const d = document.getElementById('complianceDrawer'); d.open = true;"
                    " const box = (s) => document.querySelector(s).getBoundingClientRect();"
                    " const o = box('#complianceDrawer .compliance-body'),"
                    " f = box('#lsRoot > .ls-mark-bar.bottom');"
                    " d.open = false; return f.top - o.bottom; }"
                )
                if gap < 0:
                    wrong[(f"opened notice at {height}", width)] = gap
    assert wrong == {}


def test_a_menu_too_tall_for_the_window_scrolls_to_its_last_entry(browser: Any) -> None:
    """The box of a menu's list ends above the foot's bar (held above); its ENTRIES must too: where
    the list is taller than its box it scrolls, and its last entry is then met by the pointer. The
    twin: without the scrolling the entries run out of the box, under the bar, out of reach."""
    probe = """() => { const out = {}; let tall = 0;
      for (const d of document.querySelectorAll('#lsBar details.ls-menu')) {
        d.open = true;
        const l = d.querySelector('.ls-menu-list');
        if (l.scrollHeight > l.clientHeight + 1) tall++;
        l.scrollTop = l.scrollHeight;
        const items = [...l.querySelectorAll('.ls-menu-item')], last = items[items.length - 1];
        const r = last.getBoundingClientRect(), box = l.getBoundingClientRect();
        const at = document.elementFromPoint(r.left + 12, (r.top + r.bottom) / 2);
        if (!at || !last.contains(at) || r.bottom > box.bottom + 0.5)
          out[d.id] = Math.round(r.bottom - box.bottom);
        d.open = false;
      }
      return [tall, out]; }"""

    def beyond(sheet: Any = None) -> tuple[int, dict[tuple[str, int, int], int]]:
        wrong: dict[tuple[str, int, int], int] = {}
        tall = 0
        with _studio(sheet) as (_st, port), _tab(browser, port, scripting=True) as tab:
            for width in (1000, 760, 580, 360):
                for height in (330, 450):
                    tab.set_viewport_size({"width": width, "height": height})
                    n, out = tab.evaluate(probe)
                    tall += n
                    wrong.update({(name, width, height): by for name, by in out.items()})
        return tall, wrong

    tall, wrong = beyond()
    assert tall and wrong == {}, wrong
    _tall, cut = beyond(_more("@media (max-width:1000px){.ls-menu-list{overflow-y:visible}}"))
    assert ("lsMenuFile", 360, 330) in cut, cut
