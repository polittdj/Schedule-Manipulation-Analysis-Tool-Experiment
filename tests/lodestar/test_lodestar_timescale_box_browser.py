"""LODESTAR 2.10: Format ▸ Timescale in Chromium: a choice by pointer, by keyboard and with
scripting off; a second choice before the first is answered; the box in a narrow, a zoomed and a
printed window, and its inks in the four views. What the box SERVES is
``test_lodestar_timescale_box.py``'s.
"""

from __future__ import annotations

import json
import socketserver
import threading
import time
from collections.abc import Iterator
from contextlib import contextmanager
from typing import Any

import pytest
import test_lodestar_hand_items as hand
import timescale_kit as kit
from lodestar_menus_kit import pane
from test_lodestar_studio_browser import VIEWS, _sweep
from test_lodestar_timescale import FYQM, both, held

from schedule_forensics.lodestar.server import LodestarServer, LodestarState
from schedule_forensics.reports import onepager_tiers as ot
from web.browser_chrome import chrome_kwargs

PATH = {"timeline": "/onepager", "compare": "/onepager-compare"}
PAGES = tuple(PATH)
LISTS = ("lsRow1", "lsRow2", "lsRow3", "lsYearsRun")
TWICE = "Years are chosen for two rows, and a unit stands in one. Nothing changed."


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
def _box(
    browser: Any,
    st: LodestarState,
    page: str = "timeline",
    *,
    scripting: bool = True,
    size: tuple[int, int] = (1440, 900),
    view: str = "bright",
) -> Iterator[Any]:
    """The page of ``st`` with the box open, as an operator opens it."""
    srv = LodestarServer(0, st, kit.TODAY)
    thread = threading.Thread(target=srv.serve_forever, kwargs={"poll_interval": 0.05}, daemon=True)
    thread.start()
    ctx = browser.new_context(
        viewport={"width": size[0], "height": size[1]},
        reduced_motion="reduce",
        java_script_enabled=scripting,
    )
    ctx.add_init_script(
        f"try {{ localStorage.setItem('lodestar-view', '{view}');"
        " sessionStorage.setItem('lodestar-tour-seen', '1'); } catch (e) {}"
    )
    tab = ctx.new_page()
    errors: list[str] = []
    tab.on("pageerror", lambda e: errors.append(str(e)))
    try:
        tab.goto(f"http://127.0.0.1:{srv.server_port}{PATH[page]}")
        if scripting:
            tab.wait_for_function("() => window.LSStudio && LSStudio.state().layout !== null")
        pane(tab, "lsPaneTimescale")
        yield tab
        assert errors == []
    finally:
        ctx.close()
        socketserver.BaseServer.shutdown(srv)
        srv.server_close()
        thread.join(timeout=10)


_SETTLED = "() => !LSStudio.view.busy && !LSStudio.view.queue.length"


def _lists(tab: Any) -> list[str]:
    return [tab.input_value(f"#{ident}") for ident in LISTS]


def _focus(tab: Any) -> str:
    return str(tab.evaluate("() => document.activeElement.id"))


@pytest.mark.parametrize("page", PAGES)
def test_a_pointers_choice_is_drawn_at_once_and_the_box_shows_it_sorted(
    browser: Any, page: str
) -> None:
    """The unit picked for the BOTTOM row belongs above the months: the slide is drawn again, the
    lists show the rows as they stand, the keyboard stays on the list, the box stays open, and
    Undo names the step."""
    st = both()
    with _box(browser, st, page) as tab:
        assert _lists(tab) == ["years:long", "", "months:short", "calendar"]
        tab.click("#lsRow2")
        tab.select_option("#lsRow2", "months:short")  # held by the bottom row: refused
        tab.wait_for_selector("#lsTimescaleRefused")
        assert "Months are chosen for two rows" in tab.inner_text("#lsTimescaleRefused")
        assert _lists(tab) == ["years:long", "", "months:short", "calendar"]
        assert _focus(tab) == "lsRow2" and held(st, page) is None
        tab.select_option("#lsRow1", "")
        tab.wait_for_function("() => LSStudio.state().undoLabel === 'Timescale changed'")
        assert tab.locator("#lsTimescaleRefused").count() == 0
        assert _lists(tab) == ["months:short", "", "", "calendar"]
        tab.click("#lsRow2")
        tab.select_option("#lsRow2", "years:long")  # longer than the months above it
        tab.wait_for_function("() => document.getElementById('lsRow1').value === 'years:long'")
        assert _lists(tab) == ["years:long", "", "months:short", "calendar"]
        tab.click("#lsRow3")
        tab.select_option("#lsRow3", "quarters:long")
        tab.wait_for_function("() => (LSStudio.state().layout.tiers || []).length === 2")
        assert _focus(tab) == "lsRow3" and tab.is_visible("#lsPaneTimescale")
        assert tab.get_attribute("#lsUndo", "title") == "Undo — Timescale changed"
        units = tab.evaluate("() => LSStudio.state().layout.tiers.map(t => t.unit)")
        assert units == ["years", "quarters"]
        tab.click("#lsTimescaleBack")
        tab.wait_for_function("() => LSStudio.state().undoLabel === 'Timescale back to usual'")
        assert held(st, page) is None and _focus(tab) == "lsTimescaleBack"
        assert "This is the usual timeline." in tab.inner_text("#lsTimescale")


#: Lists set one after the other in ONE turn of the page, as a pointer's choices: every one of them
#: is made before the first is answered.
_PICK = """(picks) => { for (const [id, value] of picks) {
  const e = document.getElementById(id);
  e.focus(); e.value = value; e.dispatchEvent(new Event('change', {bubbles: true})); } }"""


def _slowly(tab: Any) -> list[dict[str, str]]:
    """Every choice's answer held back; what each one posted."""
    sent: list[dict[str, str]] = []

    def hold(route: Any) -> None:
        sent.append(json.loads(route.request.post_data))
        time.sleep(0.3)
        route.continue_()

    tab.route("**/api/timescale", hold)
    return sent


@pytest.mark.parametrize(
    ("picks", "want"),
    [
        ([("lsRow2", "quarters:long"), ("lsYearsRun", "fiscal")], FYQM),
        (  # two rows: the first moves what stands in the second's place
            [("lsRow3", "quarters:short"), ("lsRow2", "halves:short")],
            ot.Timescale((("years", "long"), ("halves", "short"), ("quarters", "short"))),
        ),
        (  # three: the last waits in the second's place, and holds it too
            [("lsRow2", "quarters:long"), ("lsYearsRun", "fiscal"), ("lsRow1", "years:short")],
            ot.Timescale((("years", "short"), *FYQM.rows[1:]), True),
        ),
        (  # the first alone would be refused: the second mends it
            [("lsRow2", "years:short"), ("lsRow1", "quarters:long")],
            ot.Timescale((("years", "short"), ("quarters", "long"), ("months", "short"))),
        ),
    ],
    ids=["a row and the years", "two rows", "three lists", "a refused one mended"],
)
def test_a_second_choice_before_the_first_is_answered_loses_neither(
    browser: Any, picks: list[tuple[str, str]], want: ot.Timescale
) -> None:
    st = both()
    with _box(browser, st) as tab:
        sent = _slowly(tab)
        tab.evaluate(_PICK, picks)
        tab.wait_for_function(_SETTLED)
        tab.wait_for_function("() => LSStudio.state().undoLabel === 'Timescale changed'")
        assert len(sent) == 2 and held(st, "timeline") == want, sent
        shown = [ot.row_word(row) for row in want.rows]
        assert _lists(tab) == [*shown, want.years] and _focus(tab) == picks[-1][0]


def test_a_second_choice_beside_a_refused_one_is_refused_with_it_and_said(browser: Any) -> None:
    """The box is judged whole: what stands is what was held, and the sentence is in the box."""
    st = both()
    with _box(browser, st) as tab:
        _slowly(tab)
        tab.evaluate(_PICK, [("lsRow2", "years:short"), ("lsYearsRun", "fiscal")])
        tab.wait_for_function(
            "() => document.querySelectorAll('#lsToasts .aismat-toast').length > 1"
        )
        assert held(st, "timeline") is None and tab.inner_text("#lsTimescaleRefused") == TWICE
        assert _lists(tab) == ["years:long", "", "months:short", "calendar"]


def test_the_keyboard_alone_makes_every_choice(browser: Any) -> None:
    """A list opens nothing: a letter picks, Tab commits it and goes on. The next list, keyed but
    not left yet when the answer draws the box again, keeps its choice. Then the way back."""
    st = both()
    with _box(browser, st) as tab:
        assert _focus(tab) == "lsRow1"
        sent = _slowly(tab)
        tab.keyboard.press("Tab")
        tab.keyboard.press("q")
        assert sent == []  # not before the list is left
        tab.keyboard.press("Tab")
        tab.keyboard.press("ArrowDown")  # Jan to J, while the quarters' answer is awaited
        tab.wait_for_function("() => (LSStudio.state().layout.tiers || []).length === 3")
        tab.wait_for_function(_SETTLED)
        rows = (("years", "long"), ("quarters", "long"), ("months", "letter"))
        assert held(st, "timeline") == ot.Timescale(rows) and _focus(tab) == "lsRow3"
        tab.keyboard.press("Tab")
        assert _focus(tab) == "lsYearsRun"
        tab.keyboard.press("ArrowDown")
        tab.keyboard.press("Enter")
        tab.wait_for_function("() => LSStudio.state().layout.tiers[0].bands.length"
                              " && document.getElementById('lsYearsRunNote')")  # fmt: skip
        assert held(st, "timeline") == ot.Timescale(rows, True) and _focus(tab) == "lsYearsRun"
        tab.keyboard.press("Tab")
        assert _focus(tab) == "lsTimescaleBack"  # Apply is for a page without scripting
        tab.keyboard.press("Enter")
        tab.wait_for_function("() => LSStudio.state().undoLabel === 'Timescale back to usual'")
        assert held(st, "timeline") is None and _focus(tab) == "lsTimescaleBack"
        tab.keyboard.press("Escape")
        assert not tab.is_visible("#lsPaneTimescale")


def test_the_lists_and_the_box_have_names_a_screen_reader_says(browser: Any) -> None:
    st = both()
    hand.act(st, "timescale", row2="weeks:long", years="fiscal", row1="years:long", row3="")
    with _box(browser, st) as tab:
        assert tab.get_by_role("dialog", name="Timescale", exact=True).count() == 1
        for name in ("Top row", "Middle row", "Bottom row", "Years run"):
            assert tab.get_by_role("combobox", name=name, exact=True).count() == 1, name
        said = tab.evaluate(
            "() => [...document.querySelectorAll('#lsTimescale [aria-describedby]')].map(e =>"
            " [e.id, document.getElementById(e.getAttribute('aria-describedby')).textContent])"
        )
        assert [ident for ident, _words in said] == ["lsRow3", "lsYearsRun"]
        assert said[0][1].startswith("Weeks are not shown.")


@pytest.mark.parametrize("page", PAGES)
def test_with_scripting_off_apply_works_and_a_refusal_is_read_in_the_box(
    browser: Any, page: str
) -> None:
    st = both()
    with _box(browser, st, page, scripting=False) as tab:
        tab.select_option("#lsRow2", "years:short")
        tab.click("#lsTimescale button[value=apply]")
        assert tab.evaluate("() => location.hash") == "#lsTimescale"
        assert held(st, page) is None and tab.inner_text("#lsTimescaleRefused") == TWICE
        # the reason it is said twice: the open box stands over the start of the banner
        covered = tab.evaluate("""() => { const b = document.querySelector('#lsBanner')
          .getBoundingClientRect(); const e = document.elementFromPoint(b.left + 20,
          b.top + b.height / 2); return !!e.closest('#lsPaneTimescale'); }""")
        assert covered
        tab.select_option("#lsRow2", "quarters:long")
        tab.select_option("#lsYearsRun", "fiscal")
        tab.click("#lsTimescale button[value=apply]")
        assert held(st, page) == FYQM and tab.is_visible("#lsPaneTimescale")
        assert _lists(tab) == ["years:long", "quarters:long", "months:short", "fiscal"]
        tab.click("#lsTimescaleBack")
        assert held(st, page) is None and tab.is_visible("#lsPaneTimescale")


#: What of the open box cannot be reached: it scrolls sideways, or a control of it cannot be brought
#: whole into the window with nothing over it.
_REACH = """() => {
  const box = document.getElementById('lsPaneTimescale'), out = [];
  if (box.scrollWidth > box.clientWidth) out.push('the box scrolls sideways');
  if (document.documentElement.scrollWidth > innerWidth) out.push('the page scrolls sideways');
  for (const e of box.querySelectorAll('select, button, .ls-fine, .ls-warnline')) {
    if (!e.getClientRects().length) continue;
    e.scrollIntoView({block: 'center'});
    const r = e.getBoundingClientRect();
    if (r.left < 0 || r.right > innerWidth || r.top < 0 || r.bottom > innerHeight)
      out.push((e.id || e.className) + ' is out of the window');
    for (const x of [0.02, 0.5, 0.98]) {
      const at = document.elementFromPoint(r.left + r.width * x, r.top + r.height / 2);
      if (!at || !(e.contains(at) || at.contains(e) || at.closest('.aismat-selectwrap__chev')))
        out.push((e.id || e.className) + ' is under ' + (at && (at.id || at.className)));
    }
  }
  return out; }"""


@pytest.mark.parametrize(
    "size", [(1440, 900), (720, 450), (360, 740), (360, 560)],
    ids=["1440", "1440 at 200%", "360", "360 short"],
)  # fmt: skip
def test_every_part_of_the_box_is_in_reach_in_a_narrow_and_a_zoomed_window(
    browser: Any, size: tuple[int, int]
) -> None:
    """With all it can hold: two sentences under rows, the fiscal line and a refusal. 200 % of a
    1440 x 900 window IS a window of 720 x 450."""
    with _box(browser, _full(), size=size) as tab:
        _refuse(tab)
        assert tab.locator("#lsTimescale .ls-row-note").count() == 3
        assert tab.evaluate(_REACH) == []


def _full() -> LodestarState:
    """A slide of four years on which "January" is shortened and days do not fit."""
    st = kit._window(kit._long_one, "timeline", "2022-01-01", "2025-12-31")
    hand.act(st, "timescale", row1="years:long", row2="months:long", row3="days:long",
             years="fiscal")  # fmt: skip
    return st


def _refuse(tab: Any) -> None:
    tab.evaluate(_PICK, [("lsRow2", "years:short")])
    tab.wait_for_selector("#lsTimescaleRefused")


@pytest.mark.parametrize("view", VIEWS)
def test_every_word_of_the_box_reaches_wcag_aa(browser: Any, view: str) -> None:
    with _box(browser, _full(), view=view) as tab:
        _refuse(tab)
        assert tab.evaluate("() => document.documentElement.dataset.theme") == view
        assert [f for f in _sweep(tab, view)] == []


def test_the_open_box_is_not_printed(browser: Any) -> None:
    with _box(browser, _full()) as tab:
        assert tab.is_visible("#lsPaneTimescale")
        tab.emulate_media(media="print")
        assert not tab.is_visible("#lsPaneTimescale") and tab.is_visible("#lsSlide svg")


def test_the_palette_opens_the_box_and_goes_back_to_the_usual_timeline(browser: Any) -> None:
    def run(tab: Any, words: str) -> None:
        tab.keyboard.press("Control+k")
        tab.wait_for_function("() => document.activeElement.id === 'lsPaletteQ'")
        tab.keyboard.type(words)
        assert tab.locator("#lsPalette .ls-palette-item").count() == 1, words
        tab.keyboard.press("Enter")

    st = both()
    hand.act(st, "timescale", years="fiscal")
    with _box(browser, st) as tab:
        tab.keyboard.press("Escape")
        tab.keyboard.press("Escape")
        run(tab, "Timescale…")
        assert tab.is_visible("#lsPaneTimescale") and _focus(tab) == "lsRow1"
        run(tab, "Back to the usual timeline")
        tab.wait_for_function("() => LSStudio.state().undoLabel === 'Timescale back to usual'")
        assert held(st, "timeline") is None
        hand.act(st, "clear")
        tab.reload()
        tab.wait_for_function("() => window.LSStudio && LSStudio.state().layout === null")
        run(tab, "Timescale…")
        assert "There is no slide on this page yet" in tab.inner_text("#lsToasts")
