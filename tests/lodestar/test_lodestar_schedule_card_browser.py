"""The schedule card and the driving-slack section in a REAL browser (LODESTAR 2.5, stage C, P2):
every text reaches WCAG AA in the four views, every new control shows a focus ring when reached by
keyboard, the picker and take-fields print nothing, and the Compare drawer's caption wraps inside
the drawer. The sessions are built through the server by form (the C-core file's helpers); the
browser only reads.
"""

from __future__ import annotations

import socketserver
import threading
from collections.abc import Iterator
from contextlib import contextmanager
from typing import Any

import pytest
import test_lodestar_schedule_card as card
import test_lodestar_studio_schedule_controls as cc
from lodestar_menus_kit import pane, reveal
from test_lodestar_studio_browser import _TEXT_SWEEP, VIEWS

from schedule_forensics.lodestar.server import LodestarServer, LodestarState
from web.browser_chrome import chrome_kwargs

#: The sweep, made to say WHAT it judged as well as what failed (the population: a sweep that
#: judged no schedule state proves nothing about one).
_JUDGED = "const out = [], seen = new Set();"
_FAILS = " if (ratio < need) out.push("
_END = " return out; }"
for _anchor in (_JUDGED, _FAILS, _END):
    assert _TEXT_SWEEP.count(_anchor) == 1, _anchor
SWEEP = (
    _TEXT_SWEEP.replace(_JUDGED, _JUDGED + " const judged = [];")
    .replace(_FAILS, " judged.push(t.textContent.trim());\n" + _FAILS)
    .replace(_END, " return [out, judged]; }")
)
#: Sentences only a schedule state shows (the existing sweep's states — the example list and
#: pair — show none of them).
ONLY_A_SCHEDULE = (
    "Use the CURRENT schedule's fields",
    "Use this task",
    card.TWO_DAYS,
    "CURRENT does not show 1 of these fields",
    "flagged tasks left out — shown on this page only",
)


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
def _live() -> Iterator[cc.Live]:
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


@contextmanager
def _tab(
    browser: Any,
    live: cc.Live,
    view: str = "dark",
    *,
    script: bool = True,
    width: int = 1440,
    ready: str = "#lsSlack",
) -> Iterator[Any]:
    ctx = browser.new_context(
        viewport={"width": width, "height": 900},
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
        page.goto(f"http://127.0.0.1:{live.port}/onepager-compare")
        page.wait_for_selector(ready, state="attached")
        yield page
        assert errors == [], errors
    finally:
        ctx.close()


def _waiting_and_wide(live: cc.Live) -> None:
    """PRIOR waits beside a mapped CURRENT (take-fields, and the picker of CURRENT's tasks)."""
    card._pair(live)
    cc._choose(live, "current")
    for key in (cc.PHASE, cc.AREA):
        live.press("/onepager-compare/mapping", {"slot": "current", "add": key})


def _two_days_differ(live: cc.Live) -> None:
    """A mapped pair on two day lengths, a target, extras that differ, one task left out."""
    card._pair(live, current=card._two_days())
    cc._choose(live, "prior")
    cc._choose(live, "current")
    live.press("/onepager-compare/mapping", {"slot": "prior", "add": cc.PHASE})
    live.press("/onepager-compare/target", {"target": "4"})
    live.press("/onepager-compare/slack", {"show": "on"})


@pytest.mark.parametrize("view", VIEWS)
def test_every_text_of_the_card_and_the_section_reaches_wcag_aa(browser: Any, view: str) -> None:
    """Two schedule states — a card that waits (take-fields) beside the picker; a pair on two day
    lengths with a target, a switch on and extras that differ — swept in ``view`` (asserted to be
    the view the page paints: with scripting off every seed renders Dark). The sweep must have
    judged a sentence only a schedule state shows (red by POPULATION on the example's states)."""
    failures: list[str] = []
    judged: list[str] = []
    for build in (_waiting_and_wide, _two_days_differ):
        with _live() as live:
            build(live)
            with _tab(browser, live, view) as page:
                theme = page.evaluate("() => document.documentElement.dataset.theme")
                assert theme == view, (view, theme)
                out, seen = page.evaluate(SWEEP)
                failures += [f"{view} {build.__name__}: {x}" for x in out]
                judged += seen
                # PAGE RE-HOMED (item 12): a mapped schedule's card is Data ▸ Excel columns…
                # and the target's section Data ▸ Driving slack… (was: both in the rail, swept
                # with the page) — each pane swept open, as the analyst reads it
                for ident in ("lsPaneSlack", "lsPaneColumns"):
                    if page.query_selector(f"#{ident}"):
                        pane(page, ident)
                        out, seen = page.evaluate(SWEEP)
                        failures += [f"{view} {build.__name__} {ident}: {x}" for x in out]
                        judged += seen
    text = " ".join(judged)
    assert [s for s in ONLY_A_SCHEDULE if s not in text] == [], "the sweep judged no such state"
    assert failures == [], "\n".join(failures)


def test_mutation_a_card_line_painted_in_its_ground_is_named(browser: Any) -> None:
    """RED by EYE: one rule appended in memory paints the take-fields line in no ink — the sweep
    names it."""
    with _live() as live:
        _waiting_and_wide(live)
        with _tab(browser, live) as page:
            page.add_style_tag(content=".ls-sched .ls-fine{color:transparent}")
            page.wait_for_timeout(250)
            out, _seen = page.evaluate(SWEEP)
    assert any("Swimlane field: Swimlane" in x for x in out), out


#: The controls P2 adds, each with the control the keyboard leaves to reach it.
NEW_CONTROLS = (
    ("lsTakePrior", ""),
    ("lsTargetPick", "lsTargetSet"),
    ("lsTargetUse", "lsTargetPick"),
)
_RING = """id => { const el = document.getElementById(id); if (document.activeElement !== el)
  return 'not focused: ' + (document.activeElement && document.activeElement.id);
  const cs = getComputedStyle(el);
  const outline = cs.outlineStyle !== 'none' && parseFloat(cs.outlineWidth) > 0;
  return outline || (cs.boxShadow && cs.boxShadow !== 'none') ? 'ring' : 'no ring'; }"""
_BEFORE = """id => { const all = [...document.querySelectorAll(
  'a[href],button,select,input,summary')]
  .filter(e => !e.disabled && e.getClientRects().length && e.tabIndex >= 0);
  const at = all.indexOf(document.getElementById(id)); all[at - 1].focus();
  return all[at - 1].id || all[at - 1].tagName; }"""


def _rings(page: Any) -> dict[str, str]:
    got = {}
    for ident, before in NEW_CONTROLS:
        reveal(page, f"#{ident}")  # PAGE RE-HOMED (item 12): the picker is Data ▸ Driving slack…
        if before:
            page.focus(f"#{before}")
        else:
            page.evaluate(_BEFORE, ident)
        page.keyboard.press("Tab")
        got[ident] = page.evaluate(_RING, ident)
    return got


@pytest.mark.parametrize("mutant", [False, True], ids=["tree", "mutant-no-ring"])
def test_every_new_control_shows_a_focus_ring_when_reached_by_keyboard(
    browser: Any, mutant: bool
) -> None:
    """Tab onto each new control — the take-fields button, the picker, its button — and it shows
    a ring (an outline or the button's glow). The mutant strips every focus-visible ring in
    memory: each is named."""
    with _live() as live:
        _waiting_and_wide(live)
        with _tab(browser, live) as page:
            if mutant:
                page.add_style_tag(
                    content="*:focus-visible{outline:none!important;box-shadow:none!important}"
                )
            got = _rings(page)
    want = "no ring" if mutant else "ring"
    assert got == {ident: want for ident, _b in NEW_CONTROLS}, got


_PRINTED = """() => { const out = [];
  for (const id of ['lsTargetPickForm', 'lsTakeFormPrior', 'lsFieldsPrior']) {
    const root = document.getElementById(id); if (!root) { out.push('missing ' + id); continue; }
    const walk = document.createTreeWalker(root, NodeFilter.SHOW_TEXT);
    for (let n = walk.nextNode(); n; n = walk.nextNode()) {
      if (!n.textContent.trim()) continue;
      const el = n.parentElement, cs = getComputedStyle(el), box = el.getBoundingClientRect();
      if (el.tagName !== 'OPTION' && cs.visibility !== 'hidden' && cs.display !== 'none'
          && box.width > 0) out.push(id + ': ' + n.textContent.trim().slice(0, 40)); } }
  return out; }"""


@pytest.mark.parametrize("script", [True, False], ids=["scripting-on", "scripting-off"])
def test_the_picker_and_take_fields_print_nothing_page_only(browser: Any, script: bool) -> None:
    """Under print media, scripting on and off: the picker and the take-fields form — and the
    card that holds the field labels — show no text (they are on the screen: the control)."""
    with _live() as live:
        _waiting_and_wide(live)
        with _tab(browser, live, script=script) as page:
            on_screen = page.evaluate(_PRINTED)
            page.emulate_media(media="print")
            printed = page.evaluate(_PRINTED)
    assert any("Use the CURRENT schedule" in x for x in on_screen), on_screen
    assert any("Swimlane field: Swimlane" in x for x in on_screen), on_screen
    assert printed == [], printed


_CAPTION = """() => { const d = document.getElementById('lsData'),
  c = d.querySelector('caption'), a = d.getBoundingClientRect(), b = c.getBoundingClientRect();
  return [c.textContent.slice(0, 16), Math.round(b.width), Math.round(d.clientWidth),
          Math.round(b.right - a.right), Math.round(b.height),
          d.querySelector('table').scrollWidth > d.clientWidth]; }"""


@pytest.mark.parametrize("width", [1440, 1152])
@pytest.mark.parametrize("pair", ["schedules", "excel"])
def test_the_compare_drawers_caption_wraps_inside_the_drawer(
    browser: Any, width: int, pair: str
) -> None:
    """The Compare drawer's caption was set ``nowrap`` (its table's): its last words could only be
    read by scrolling the box sideways. It wraps now, inside the drawer, for both kinds of pair —
    the table itself is still wider than the drawer (the witness that the caption could run
    past it)."""
    with _live() as live:
        if pair == "schedules":
            cc._mapped_pair(live)
            for key in (cc.PHASE, cc.AREA, "std:Actual Start"):
                live.press("/onepager-compare/mapping", {"slot": "current", "add": key})
            live.press("/onepager-compare/target", {"target": "4"})
            head = "Compared tasks —"
        else:
            data = cc.twin_xlsx(list(cc.LIST_ROWS))
            cc._drop(live, "a.xlsx", data, "prior")
            cc._drop(live, "b.xlsx", data, "current")
            head = "Compared rows — "
        with _tab(browser, live, width=width, ready="#lsData") as page:
            page.click("[data-ls-data]")
            page.wait_for_selector("#lsData:not([hidden])")
            said, wide, room, past, tall, scrolls = page.evaluate(_CAPTION)
    assert said.startswith(head.strip()), said
    assert scrolls, "the table is no wider than the drawer: nothing to prove"
    assert wide <= room and past <= 0, (wide, room, past)
    assert tall > 20, "a caption that wraps is more than one line"
