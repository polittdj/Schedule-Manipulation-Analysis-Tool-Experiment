"""LODESTAR 2.10: Format ▸ Timescale in Chromium: four lists set freely, in any order, and one
Apply (R-A195-32), by pointer, by keyboard and with scripting off; choices not applied yet while
the page is drawn again; the box in a narrow, a zoomed and a printed window, and its inks in the
four views. What the box SERVES is ``test_lodestar_timescale_box.py``'s.

lead note: until R-A195-32 each list committed itself. The tests of that way (a pointer's choice
drawn at once; a second choice before the first was answered, alone and beside a refused one; a
keyed choice sent when its list was left) are replaced here, one by one, by tests of Apply: nothing
is sent, sorted or refused before it, so none of those moments is left.
"""

from __future__ import annotations

import json
import socketserver
import threading
import time
from collections.abc import Iterator
from contextlib import contextmanager
from itertools import permutations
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
APPLY = "#lsTimescale button[value=apply]"
TWICE = "Years are chosen for two rows, and a unit stands in one. Nothing changed."
UNSENT = "These choices are not on the slide yet. Change them as you like, then press Apply."
ON_APPLY = "A choice in these lists is on the slide only after you press Apply."
MWD = ot.Timescale((("months", "long"), ("weeks", "long"), ("days", "short")))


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


def _lists(tab: Any) -> list[str]:
    return [tab.input_value(f"#{ident}") for ident in LISTS]


def _focus(tab: Any) -> str:
    return str(tab.evaluate("() => document.activeElement.id"))


def _pick(tab: Any, *picks: tuple[str, str]) -> None:
    for ident, value in picks:
        tab.click(f"#{ident}")
        tab.select_option(f"#{ident}", value)


def _calls(tab: Any) -> list[dict[str, str]]:
    """What each choice sent posted, from here on."""
    sent: list[dict[str, str]] = []
    tab.on(
        "request",
        lambda r: sent.append(json.loads(r.post_data)) if r.url.endswith("/api/timescale") else 0,
    )
    return sent


@pytest.mark.parametrize("order", list(permutations(range(3))), ids=str)
def test_three_lists_set_in_any_order_are_one_step_and_the_rows_asked_for(
    browser: Any, order: tuple[int, ...]
) -> None:
    """From years, quarters and months to months, weeks and days. While each list committed itself
    this met "Months are chosen for two rows" from the top, or lost a row (R-A195-32)."""
    st = both()
    hand.act(st, "window", start="2026-10-01", end="2026-12-31")
    hand.act(st, "timescale", row1="years:long", row2="quarters:long", row3="months:short")
    steps = len(st.history.past)
    picks = [("lsRow1", "months:long"), ("lsRow2", "weeks:long"), ("lsRow3", "days:short")]
    with _box(browser, st) as tab:
        sent = _calls(tab)
        _pick(tab, *(picks[n] for n in order))
        assert _lists(tab) == [*(value for _ident, value in picks), "calendar"]
        assert sent == [] and len(st.history.past) == steps
        tab.click(APPLY)
        tab.wait_for_function("() => (LSStudio.state().layout.tiers || []).length === 3"
                              " && LSStudio.state().layout.tiers[2].unit === 'days'")  # fmt: skip
        assert held(st, "timeline") == MWD and len(st.history.past) == steps + 1
        assert len(sent) == 1 and tab.locator("#lsTimescaleRefused").count() == 0
        assert _lists(tab) == [*(value for _ident, value in picks), "calendar"]
        assert tab.get_attribute("#lsUndo", "title") == "Undo — Timescale changed"
        tab.click("#lsUndo")
        tab.wait_for_function("() => LSStudio.state().layout.tiers[2].unit === 'months'")
        assert _lists(tab) == ["years:long", "quarters:long", "months:short", "calendar"]


@pytest.mark.parametrize("page", PAGES)
def test_apply_sorts_the_lists_keeps_the_keyboard_and_a_refusal_keeps_what_was_chosen(
    browser: Any, page: str
) -> None:
    st = both()
    with _box(browser, st, page) as tab:
        assert _lists(tab) == ["years:long", "", "months:short", "calendar"]
        assert not tab.is_visible("#lsTimescaleUnsent")
        wrong = ["months:letter", "years:long", "months:short", "fiscal"]
        _pick(tab, *zip(LISTS, wrong, strict=True))
        assert tab.inner_text("#lsTimescaleUnsent") == UNSENT
        assert not tab.is_visible("#lsTimescaleUsual")
        tab.click(APPLY)
        tab.wait_for_selector("#lsTimescaleRefused")
        assert "Months are chosen for two rows" in tab.inner_text("#lsTimescaleRefused")
        assert _lists(tab) == wrong and held(st, page) is None
        assert tab.is_visible("#lsTimescaleUnsent") and tab.is_visible("#lsPaneTimescale")
        assert tab.evaluate(f"() => document.activeElement === document.querySelector('{APPLY}')")
        _pick(tab, ("lsRow3", "halves:short"))  # the one list put right, out of order
        tab.click(APPLY)
        tab.wait_for_function("() => LSStudio.state().undoLabel === 'Timescale changed'")
        assert tab.locator("#lsTimescaleRefused").count() == 0
        want = (("years", "long"), ("halves", "short"), ("months", "letter"))
        assert held(st, page) == ot.Timescale(want, True)
        assert _lists(tab) == ["years:long", "halves:short", "months:letter", "fiscal"]
        assert not tab.is_visible("#lsTimescaleUnsent") and tab.is_visible("#lsPaneTimescale")
        assert tab.evaluate(f"() => document.activeElement === document.querySelector('{APPLY}')")
        # the way back acts at once, on choices not applied too
        _pick(tab, ("lsRow1", "days:long"))
        tab.click("#lsTimescaleBack")
        tab.wait_for_function("() => LSStudio.state().undoLabel === 'Timescale back to usual'")
        assert held(st, page) is None and _focus(tab) == "lsTimescaleBack"
        assert _lists(tab) == ["years:long", "", "months:short", "calendar"]
        assert "This is the usual timeline." in tab.inner_text("#lsTimescale")
        _pick(tab, ("lsRow1", "days:long"))  # ...where there is nothing to go back from as well
        tab.click("#lsTimescaleBack")
        tab.wait_for_function("() => document.getElementById('lsRow1').value === 'years:long'")


def test_the_usual_rows_picked_upside_down_are_shown_as_they_stand(browser: Any) -> None:
    """Apply that changes nothing is no step, and the lists show the rows as drawn all the same."""
    st = both()
    steps = len(st.history.past)
    with _box(browser, st) as tab:
        _pick(tab, ("lsRow1", "months:short"), ("lsRow3", "years:long"))
        tab.click(APPLY)
        tab.wait_for_function("() => document.getElementById('lsRow1').value === 'years:long'")
        assert _lists(tab) == ["years:long", "", "months:short", "calendar"]
        assert len(st.history.past) == steps and not tab.is_visible("#lsTimescaleUnsent")


#: What redraws the page while choices wait: ``(what the operator does, how the answer is known)``.
_REDRAWN = {
    "the scrubber": (
        """() => { const r = document.getElementById('lsScrubRange'); r.value = +r.value + 40;
        r.dispatchEvent(new Event('input', {bubbles: true}));
        r.dispatchEvent(new Event('change', {bubbles: true})); }""",
        "() => LSStudio.state().undoLabel.startsWith('Data date')",
    ),
    "a date window": (
        """() => { document.getElementById('lsWinFrom').value = '2026-11-01';
        document.getElementById('lsWinTo').value = '2027-06-30';
        document.querySelector('#lsWindowForm button[value=apply]').click(); }""",
        "() => LSStudio.state().undoLabel.startsWith('Date window')",
    ),
    "a refused date window": (
        """() => { document.getElementById('lsWinFrom').value = '2027-11-01';
        document.getElementById('lsWinTo').value = '2026-06-30';
        document.querySelector('#lsWindowForm button[value=apply]').click(); }""",
        "() => document.querySelectorAll('#lsToasts .aismat-toast').length > 0",
    ),
    "the marking": (
        "() => document.getElementById('lsMarking').click()",
        "() => LSStudio.state().undoLabel.startsWith('Marking')",
    ),
    "the rows undone": (
        "() => document.getElementById('lsUndo').click()",
        "() => LSStudio.state().canRedo",
    ),
}


@pytest.mark.parametrize("refused", [False, True], ids=["chosen", "refused"])
@pytest.mark.parametrize("what", list(_REDRAWN))
def test_choices_not_applied_outlive_a_redraw_and_are_said_to_be_so(
    browser: Any, what: str, refused: bool
) -> None:
    """...also those a refusal left in the lists, once the refusal itself is off the page."""
    does, done = _REDRAWN[what]
    st = both()
    hand.act(st, "timescale", row2="quarters:long")
    before = held(st, "timeline")
    with _box(browser, st) as tab:
        third = "weeks:short" if refused else "days:short"
        _pick(tab, ("lsRow1", "months:long"), ("lsRow2", "weeks:long"), ("lsRow3", third))
        _pick(tab, ("lsYearsRun", "fiscal"))
        waiting = ["months:long", "weeks:long", third, "fiscal"]
        if refused:
            tab.click(APPLY)
            tab.wait_for_selector("#lsTimescaleRefused")
            tab.evaluate("() => { document.getElementById('lsToasts').textContent = ''; }")
        tab.evaluate("() => { document.getElementById('lsTimescale').dataset.old = '1'; }")
        tab.evaluate(does)
        tab.wait_for_function(done)
        tab.wait_for_function("() => !document.getElementById('lsTimescale').dataset.old")
        assert _lists(tab) == waiting, what
        assert tab.inner_text("#lsTimescaleUnsent") == UNSENT
        assert tab.locator("#lsTimescaleRefused").count() == 0
        assert held(st, "timeline") == (None if what == "the rows undone" else before)


def test_a_list_changed_while_apply_is_answered_waits_for_the_next(browser: Any) -> None:
    st = both()
    with _box(browser, st) as tab:

        def hold(route: Any) -> None:
            time.sleep(0.4)
            route.continue_()

        tab.route("**/api/timescale", hold)
        _pick(tab, ("lsRow2", "quarters:long"))
        tab.evaluate(
            """() => { document.querySelector('#lsTimescale button[value=apply]').click();
            const e = document.getElementById('lsRow3'); e.value = 'months:letter';
            e.dispatchEvent(new Event('change', {bubbles: true})); }"""
        )
        tab.wait_for_function("() => LSStudio.state().undoLabel === 'Timescale changed'")
        rows = (("years", "long"), ("quarters", "long"), ("months", "short"))
        assert held(st, "timeline") == ot.Timescale(rows)
        assert _lists(tab) == ["years:long", "quarters:long", "months:letter", "calendar"]
        assert tab.is_visible("#lsTimescaleUnsent")
        tab.click(APPLY)
        tab.wait_for_function(
            "() => (LSStudio.state().layout.tiers || []).some(t => t.form === 'letter')"
        )
        assert held(st, "timeline") == ot.Timescale((*rows[:2], ("months", "letter")))
        assert not tab.is_visible("#lsTimescaleUnsent")


def test_apply_pressed_while_another_change_is_answered_is_sent_after_it(browser: Any) -> None:
    """...and the lists show the choice all the while."""
    st = both()
    with _box(browser, st) as tab:
        sent = _calls(tab)

        def hold(route: Any) -> None:
            time.sleep(0.4)
            route.continue_()

        tab.route("**/api/marking", hold)
        _pick(tab, ("lsRow2", "quarters:long"))
        seen = tab.evaluate(
            """async () => { const seen = [], list = () => document.getElementById('lsRow2').value;
            new MutationObserver(() => seen.push(list())).observe(
              document.getElementById('lsBar'), {childList: true});
            document.getElementById('lsMarking').click();
            document.querySelector('#lsTimescale button[value=apply]').click();
            while (LSStudio.state().undoLabel !== 'Timescale changed')
              await new Promise(r => setTimeout(r, 20));
            return seen; }"""
        )
        assert set(seen) == {"quarters:long"} and len(seen) == 2
        assert len(sent) == 1 and held(st, "timeline") is not None


def test_a_list_changed_while_apply_waits_its_turn_is_not_lost(browser: Any) -> None:
    """Apply waits for the marking's answer, and a list is changed meanwhile: what was applied is
    drawn, the later choice stays in its list."""
    st = both()
    with _box(browser, st) as tab:

        def hold(route: Any) -> None:
            time.sleep(0.4)
            route.continue_()

        tab.route("**/api/marking", hold)
        _pick(tab, ("lsRow2", "quarters:long"))
        tab.evaluate(
            """() => { document.getElementById('lsMarking').click();
            document.querySelector('#lsTimescale button[value=apply]').click();
            const e = document.getElementById('lsRow3'); e.value = 'months:letter';
            e.dispatchEvent(new Event('change', {bubbles: true})); }"""
        )
        tab.wait_for_function("() => LSStudio.state().undoLabel === 'Timescale changed'")
        rows = (("years", "long"), ("quarters", "long"), ("months", "short"))
        assert held(st, "timeline") == ot.Timescale(rows)
        assert _lists(tab) == ["years:long", "quarters:long", "months:letter", "calendar"]


@pytest.mark.parametrize("how", ["no answer", "an error"])
def test_choices_outlive_an_apply_that_failed(browser: Any, how: str) -> None:
    st = both()
    with _box(browser, st) as tab:
        failed: Any = (
            (lambda r: r.abort())
            if how == "no answer"
            else (lambda r: r.fulfill(status=500, content_type="application/json", body="{}"))
        )
        tab.route("**/api/timescale", failed)
        _pick(tab, ("lsRow2", "quarters:long"))
        tab.click(APPLY)
        tab.wait_for_selector("#lsToasts .aismat-toast")
        tab.click("#lsMarking")
        tab.wait_for_function("() => LSStudio.state().undoLabel.startsWith('Marking')")
        assert _lists(tab) == ["years:long", "quarters:long", "months:short", "calendar"]
        assert tab.is_visible("#lsTimescaleUnsent") and held(st, "timeline") is None


def test_choices_the_browser_puts_back_are_said_to_be_not_applied(browser: Any) -> None:
    """Chromium's Back sets the lists as they were left, and it does so after the script began."""
    with _box(browser, both()) as tab:
        _pick(tab, ("lsRow2", "quarters:long"))
        here = tab.url
        tab.goto(here.replace("/onepager", "/static/lodestar_studio.css"))
        tab.go_back()
        tab.wait_for_function("() => window.LSStudio && LSStudio.state().layout !== null")
        assert _lists(tab)[1] == "quarters:long"
        tab.wait_for_function("() => !document.getElementById('lsTimescaleUnsent').hidden")


@pytest.mark.parametrize("page", PAGES)
def test_with_scripting_off_the_box_says_what_puts_a_choice_on_the_slide(
    browser: Any, page: str
) -> None:
    """Back puts choices into the lists then too, and nothing can show the line on choices not
    applied: a line that is always true stands in its place. Not beside that line, and not where the
    script runs."""
    with _box(browser, both(), page, scripting=False) as tab:
        tab.select_option("#lsRow2", "quarters:long")
        here = tab.url
        tab.goto(here.split(PATH[page])[0] + "/static/lodestar_studio.css")
        tab.go_back()
        pane(tab, "lsPaneTimescale")
        assert _lists(tab)[1] == "quarters:long" and not tab.is_visible("#lsTimescaleUnsent")
        assert tab.is_visible("#lsTimescaleOnApply")
        assert tab.inner_text("#lsTimescaleOnApply") == ON_APPLY
        tab.select_option("#lsRow2", "years:short")
        tab.click(APPLY)
        assert tab.is_visible("#lsTimescaleUnsent")
        assert tab.locator("#lsTimescaleOnApply").count() == 0
    with _box(browser, both(), page) as tab:
        assert tab.locator("#lsTimescaleOnApply").count() == 1
        assert not tab.is_visible("#lsTimescaleOnApply")


def test_choices_not_applied_stay_on_their_own_page(browser: Any) -> None:
    st = both()
    with _box(browser, st) as tab:
        _pick(tab, ("lsRow2", "quarters:long"))
        tab.click("[data-ls-tab=compare]")
        tab.wait_for_function("() => LSStudio.state().page === 'compare'")
        assert _lists(tab) == ["years:long", "", "months:short", "calendar"]


def test_the_keyboard_alone_makes_every_choice(browser: Any) -> None:
    """A letter or an arrow picks, Tab goes on; Enter in a list applies, as in a date of the Date
    window box; so does Apply itself. Then the way back, and Esc."""
    st = both()
    with _box(browser, st) as tab:
        assert _focus(tab) == "lsRow1"
        sent = _calls(tab)
        tab.keyboard.press("Tab")
        tab.keyboard.press("q")
        tab.keyboard.press("Tab")
        tab.keyboard.press("ArrowDown")  # Jan to J
        assert sent == [] and tab.is_visible("#lsTimescaleUnsent")
        tab.keyboard.press("Enter")
        tab.wait_for_function("() => LSStudio.state().undoLabel === 'Timescale changed'")
        rows = (("years", "long"), ("quarters", "long"), ("months", "letter"))
        assert held(st, "timeline") == ot.Timescale(rows) and _focus(tab) == "lsRow3"
        tab.keyboard.press("Tab")
        assert _focus(tab) == "lsYearsRun"
        tab.keyboard.press("ArrowDown")
        tab.keyboard.press("Tab")
        assert tab.evaluate(f"() => document.activeElement === document.querySelector('{APPLY}')")
        tab.keyboard.press("Enter")
        tab.wait_for_function("() => document.getElementById('lsYearsRunNote')")
        assert held(st, "timeline") == ot.Timescale(rows, True) and len(sent) == 2
        assert tab.evaluate(f"() => document.activeElement === document.querySelector('{APPLY}')")
        tab.keyboard.press("Tab")
        assert _focus(tab) == "lsTimescaleBack"
        tab.keyboard.press("Enter")
        tab.wait_for_function("() => LSStudio.state().undoLabel === 'Timescale back to usual'")
        assert held(st, "timeline") is None and _focus(tab) == "lsTimescaleBack"
        tab.keyboard.press("Escape")
        assert not tab.is_visible("#lsPaneTimescale")


def test_enter_in_a_date_of_the_date_window_box_applies_it_too(browser: Any) -> None:
    """The control of what Enter in a list is held to."""
    st = both()
    with _box(browser, st) as tab:
        pane(tab, "lsPaneWindow")
        tab.fill("#lsWinFrom", "2026-11-01")
        tab.fill("#lsWinTo", "2027-06-30")
        tab.press("#lsWinTo", "Enter")
        tab.wait_for_function("() => LSStudio.state().undoLabel.startsWith('Date window')")


def test_a_sentence_about_a_row_goes_while_its_list_says_another(browser: Any) -> None:
    """The sentence under a list is about the row on the slide: it is not said of a choice that is
    not applied, to a screen reader either, and it is back with the row."""
    with _box(browser, _full()) as tab:
        seen = """() => ['lsRow2', 'lsRow3', 'lsYearsRun'].map(id =>
          [document.getElementById(id).getAttribute('aria-describedby') === id + 'Note',
           document.getElementById(id + 'Note').getClientRects().length > 0])"""
        assert tab.evaluate(seen) == [[True, True]] * 3
        _pick(tab, ("lsRow3", "weeks:long"), ("lsYearsRun", "calendar"))
        assert tab.evaluate(seen) == [[True, True], [False, False], [False, False]]
        _pick(tab, ("lsRow3", "days:long"), ("lsYearsRun", "fiscal"))
        assert tab.evaluate(seen) == [[True, True]] * 3
        assert not tab.is_visible("#lsTimescaleUnsent")


def test_the_message_names_the_rows_drawn_and_the_one_that_is_not(browser: Any) -> None:
    """R-A195-33: it said "years, quarters, days" over a slide that had no days."""
    st = both()
    with _box(browser, st) as tab:
        _pick(tab, ("lsRow2", "quarters:long"), ("lsRow3", "days:short"))
        tab.click(APPLY)
        tab.wait_for_selector("#lsToasts .aismat-toast")
        assert "Days are not shown." in tab.inner_text("#lsRow3Note")
        assert (
            "Timescale of the Timeline slide: years, quarters. Years run January to December. "
            "Days are not shown. The Timescale box says why."
        ) in tab.inner_text("#lsToasts")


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
    """...and the lists keep what was chosen (R-A195-32), so that one of them can be put right."""
    st = both()
    with _box(browser, st, page, scripting=False) as tab:
        assert not tab.is_visible("#lsTimescaleUnsent")
        tab.select_option("#lsRow2", "years:short")
        tab.select_option("#lsYearsRun", "fiscal")
        tab.click("#lsTimescale button[value=apply]")
        assert tab.evaluate("() => location.hash") == "#lsTimescale"
        assert held(st, page) is None and tab.inner_text("#lsTimescaleRefused") == TWICE
        # the reason it is said twice: the open box stands over the start of the banner
        covered = tab.evaluate("""() => { const b = document.querySelector('#lsBanner')
          .getBoundingClientRect(); const e = document.elementFromPoint(b.left + 20,
          b.top + b.height / 2); return !!e.closest('#lsPaneTimescale'); }""")
        assert covered
        # lead note: "Years run" was set a second time here; it stays set now
        assert _lists(tab) == ["years:long", "years:short", "months:short", "fiscal"]
        assert tab.inner_text("#lsTimescaleUnsent") == UNSENT
        tab.select_option("#lsRow2", "quarters:long")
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
    """With all it can hold: two sentences under rows, the fiscal line, a refusal and the line on
    choices not applied. 200 % of a
    1440 x 900 window IS a window of 720 x 450."""
    with _box(browser, _full(), size=size) as tab:
        _refuse(tab)
        # lead note: three until R-A195-32, whose line on choices not applied is the fourth
        assert tab.locator("#lsTimescale .ls-row-note:visible").count() == 4
        assert tab.evaluate(_REACH) == []


def _full() -> LodestarState:
    """A slide of four years on which "January" is shortened and days do not fit."""
    st = kit._window(kit._long_one, "timeline", "2022-01-01", "2025-12-31")
    hand.act(st, "timescale", row1="years:long", row2="months:long", row3="days:long",
             years="fiscal")  # fmt: skip
    return st


def _refuse(tab: Any) -> None:
    # lead note: the whole box stands: the refused list is put back, so its sentence is said too
    row = tab.input_value("#lsRow2")
    _pick(tab, ("lsRow2", "years:short"))
    tab.click(APPLY)
    tab.wait_for_selector("#lsTimescaleRefused")
    _pick(tab, ("lsRow2", row), ("lsRow1", "years:short"))
    assert tab.is_visible("#lsTimescaleUnsent")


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


@pytest.mark.parametrize("page", PAGES)
def test_the_palettes_way_back_takes_the_choices_that_wait_with_it(browser: Any, page: str) -> None:
    """The box's own button sends what its lists say; the palette's entry sends none of them. Both
    leave the usual rows in the lists, and nothing said to be waiting."""
    st = both()
    hand.act(st, "timescale", page, years="fiscal")
    with _box(browser, st, page) as tab:
        _pick(tab, ("lsRow2", "quarters:long"), ("lsRow3", "months:letter"))
        assert tab.is_visible("#lsTimescaleUnsent")
        tab.evaluate("() => document.activeElement.blur()")
        tab.keyboard.press("Control+k")
        tab.wait_for_function("() => document.activeElement.id === 'lsPaletteQ'")
        tab.keyboard.type("Back to the usual timeline")
        tab.keyboard.press("Enter")
        tab.wait_for_function("() => LSStudio.state().undoLabel === 'Timescale back to usual'")
        assert held(st, page) is None
        assert _lists(tab) == ["years:long", "", "months:short", "calendar"]
        assert tab.locator("#lsTimescaleUnsent").is_hidden()
