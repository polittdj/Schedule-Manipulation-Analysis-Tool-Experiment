"""LODESTAR 2.8, item 12: the menu bar and its panes in a real browser (builder B, stage 2).

The no-browser half (``test_lodestar_menus.py``) pins the markup. This half pins what only a
browser can show, with scripting OFF and ON:

* **scripting off (P8)** — a menu is a ``<details>`` a click opens; a pane is hidden until the
  page's fragment names it (or a control inside it, as every 303 landing does), and then shows;
  with no fragment every pane is hidden;
* **scripting on** — one menu open at a time; a click outside or Esc closes it; Enter opens a
  menu from the keyboard and the arrow keys move in it; a pane entry opens its pane as a dialog
  with the keyboard on its first control; Esc closes it and the keyboard goes back to the menu
  entry; a pane stays open across the region swap its own form causes.

These run in CI's browser job; a SKIP here is a failure. Every id and label below is TYPED.
"""

from __future__ import annotations

from collections.abc import Iterator
from typing import Any

import pytest
from lodestar_menus_kit import pane
from test_lodestar_page_hygiene_browser import _load, _page, _served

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


#: The panes an example session shows, by page (typed).
PANES = {
    "timeline": (
        "lsPaneOpen",
        "lsPaneRestore",
        "lsPaneTitle",
        "lsPaneWindow",
        "lsPaneTimescale",
        "lsPaneGrounds",
        "lsPaneColours",
        "lsPaneHand",
        "lsPaneLinks",
        "lsPaneColumns",
        "lsPaneRisks",
        "lsPaneLog",
        "lsPaneKeys",
    ),
    "compare": (
        "lsPaneOpen",
        "lsPaneRestore",
        "lsPaneTitle",
        "lsPaneWindow",
        "lsPaneTimescale",
        "lsPaneGrounds",
        "lsPaneColours",
        "lsPaneLinks",
        "lsPaneColumns",
        "lsPaneRisks",
        "lsPaneLog",
        "lsPaneKeys",
    ),
}
_SHOWN = (
    "ids => ids.filter(i => { const n = document.getElementById(i);"
    " return !!n && n.getClientRects().length > 0; })"
)
_PATH = {"timeline": "/onepager", "compare": "/onepager-compare"}


@pytest.mark.parametrize("page", ["timeline", "compare"])
def test_with_scripting_off_each_pane_shows_by_its_fragment_and_only_then(
    browser: Any, page: str
) -> None:
    with _served() as live:
        _load(live, "example")
        with _page(browser, live, page, scripting=False) as tab:
            ids = list(PANES[page])
            present = tab.evaluate("ids => ids.filter(i => !!document.getElementById(i))", ids)
            assert present == ids, present
            assert tab.evaluate(_SHOWN, ids) == [], "a pane shows with no fragment"
            for pane in ids:
                tab.goto(f"http://127.0.0.1:{live.port}{_PATH[page]}#{pane}")
                assert tab.evaluate(_SHOWN, ids) == [pane], pane
            # a 303 landing names a control INSIDE its pane: the pane shows (``:has(:target)``)
            for form, pane in (
                ("lsColours", "lsPaneColours"),
                ("lsGrounds", "lsPaneGrounds"),
                ("lsTimescale", "lsPaneTimescale"),
            ):
                tab.goto(f"http://127.0.0.1:{live.port}{_PATH[page]}#{form}")
                assert tab.evaluate(_SHOWN, ids) == [pane]


@pytest.mark.parametrize("page", ["timeline", "compare"])
def test_with_scripting_off_a_menu_opens_by_a_click_and_its_entry_opens_the_pane(
    browser: Any, page: str
) -> None:
    with _served() as live:
        _load(live, "example")
        with _page(browser, live, page, scripting=False) as tab:
            assert not tab.is_visible("#lsMenuFormat .ls-menu-list")
            tab.click("#lsMenuFormat > summary")
            assert tab.is_visible("#lsMenuFormat .ls-menu-list")
            tab.click("#lsMenuFormat a[href='#lsPaneTitle']")
            assert tab.is_visible("#lsTitle")
            assert tab.evaluate("location.hash") == "#lsPaneTitle"


@pytest.mark.parametrize("page", ["timeline", "compare"])
def test_with_scripting_on_one_menu_is_open_and_a_click_outside_or_esc_closes_it(
    browser: Any, page: str
) -> None:
    opened = "() => [...document.querySelectorAll('#lsBar details.ls-menu[open]')].map(d => d.id)"
    with _served() as live:
        _load(live, "example")
        with _page(browser, live, page, scripting=True) as tab:
            tab.click("#lsMenuFile > summary")
            assert tab.evaluate(opened) == ["lsMenuFile"]
            tab.click("#lsMenuEdit > summary")
            assert tab.evaluate(opened) == ["lsMenuEdit"]
            tab.mouse.click(700, 600)  # the slide's column: outside every menu
            assert tab.evaluate(opened) == []
            tab.click("#lsMenuView > summary")
            tab.keyboard.press("Escape")
            assert tab.evaluate(opened) == []
            assert tab.evaluate("document.activeElement.closest('details').id") == "lsMenuView"


@pytest.mark.parametrize("page", ["timeline", "compare"])
def test_with_scripting_on_the_keyboard_opens_a_menu_and_walks_it(browser: Any, page: str) -> None:
    with _served() as live:
        _load(live, "example")
        with _page(browser, live, page, scripting=True) as tab:
            tab.focus("#lsMenuEdit > summary")
            tab.keyboard.press("Enter")
            assert tab.evaluate("document.getElementById('lsMenuEdit').open")
            tab.keyboard.press("ArrowDown")
            first = tab.evaluate("document.activeElement.textContent.trim()")
            tab.keyboard.press("ArrowDown")
            second = tab.evaluate("document.activeElement.textContent.trim()")
            assert (first, second) == ("Undo", "Redo") or first != second, (first, second)
            tab.keyboard.press("ArrowRight")
            assert tab.evaluate("document.getElementById('lsMenuView').open")
            assert not tab.evaluate("document.getElementById('lsMenuEdit').open")


@pytest.mark.parametrize("page", ["timeline", "compare"])
def test_with_scripting_on_a_pane_is_a_dialog_esc_closes_it_and_the_keyboard_goes_back(
    browser: Any, page: str
) -> None:
    with _served() as live:
        _load(live, "example")
        with _page(browser, live, page, scripting=True) as tab:
            tab.click("#lsMenuFormat > summary")
            tab.click("#lsMenuFormat a[href='#lsPaneTitle']")
            assert tab.evaluate("document.getElementById('lsPaneTitle').getAttribute('role')") == (
                "dialog"
            )
            assert tab.is_visible("#lsPaneTitle")
            assert tab.evaluate("document.activeElement.id") == "lsTitle"
            # the pane's own form commits — the region is swapped — and the pane stays open
            tab.fill("#lsTitle", "Menus review")
            tab.keyboard.press("Enter")
            tab.wait_for_function(
                "() => window.LSStudio && LSStudio.state().title === 'Menus review'"
            )
            assert tab.is_visible("#lsPaneTitle")
            tab.focus("#lsTitle")  # (Enter in the title box commits by leaving it — as always)
            tab.keyboard.press("Escape")
            assert not tab.is_visible("#lsPaneTitle")
            assert tab.evaluate("document.activeElement.getAttribute('data-ls-pane')") == (
                "lsPaneTitle"
            )


# ── the tour (the brief's point 5): every step lands on its control, in a menu or a pane ─────

#: (``checkVisibility``, not ``getClientRects``: a control in a CLOSED ``<details>`` keeps its
#: boxes in Chromium — measured: the exports' step passed on ``getClientRects`` with the File
#: menu shut.)
#: What a step's spotlight must show: the target's box inside the spot (the spot is the target's
#: box grown by 6 px on each side, ``lodestar_studio.js`` placeTour) — a tolerance of 1 px.
_TOUR_STEP = """() => {
  const tour = document.getElementById('lsTour');
  const step = document.getElementById('lsTourStep').textContent;
  const title = document.getElementById('lsTourTitle').textContent;
  const spot = document.getElementById('lsTourSpot').getBoundingClientRect();
  return {step, title, hidden: tour.hidden, missing: tour.classList.contains('is-missing'),
          spot: [spot.left, spot.top, spot.right, spot.bottom]};
}"""
_TARGET_BOX = """(name) => {
  const n = [...document.querySelectorAll('[data-tour="' + name + '"]')]
    .filter(x => x.checkVisibility());
  if (n.length !== 1) return null;
  const r = n[0].getBoundingClientRect();
  return [r.left, r.top, r.right, r.bottom];
}"""
_OPENED = (
    "() => [...document.querySelectorAll('#lsBar details.ls-menu[open], #lsBar .ls-pane')]"
    ".filter(n => n.tagName === 'DETAILS' || n.getClientRects().length > 0).map(n => n.id)"
)


#: What each step holds open while it shows (typed): the drop zone is in File ▸ Open once a
#: slide is drawn, the exports are the File menu's own entries, the data date and the marking
#: switch are always on the page.
_TOUR_OPENS = {
    "drop": ["lsPaneOpen"],
    "title": ["lsPaneTitle"],
    "datadate": [],
    "window": ["lsPaneWindow"],
    "links": ["lsPaneLinks"],
    "export": ["lsMenuFile"],
    "marking": [],
}


@pytest.mark.parametrize("page", ["timeline", "compare"])
def test_the_tour_lands_every_step_on_its_control_and_puts_back_what_it_opened(
    browser: Any, page: str
) -> None:
    """Help ▸ Tour on a page that draws a slide: each of the seven steps spotlights its OWN
    control — visible (the tour opens the pane or the menu that holds it: Title, Date window,
    Logic links, the drop zone in File ▸ Open, the exports in the File menu) — and none lands on
    the centred "is-missing" card. Finish leaves no menu and no pane open. Red on B1's head
    (4c8944d6): the steps whose control sits in a closed pane or menu are "missing"."""
    from schedule_forensics.web import lodestar_studio as studio

    with _served() as live:
        _load(live, "example")
        with _page(browser, live, page, scripting=True) as tab:
            tab.click("#lsMenuHelp > summary")
            tab.click("#lsMenuHelp [data-ls-tour]")
            tab.wait_for_selector("#lsTour:not([hidden])")
            landed, held = [], []
            for i, (target, title, _body) in enumerate(studio.TOUR):
                got = tab.evaluate(_TOUR_STEP)
                assert (got["step"], got["title"]) == (f"STEP {i + 1} OF 7", title)
                box = tab.evaluate(_TARGET_BOX, target)
                spot = got["spot"]
                inside = box is not None and (
                    box[0] >= spot[0] - 1
                    and box[1] >= spot[1] - 1
                    and box[2] <= spot[2] + 1
                    and box[3] <= spot[3] + 1
                )
                landed.append((target, not got["missing"] and inside))
                held.append((target, tab.evaluate(_OPENED)))
                tab.click("[data-ls-tour-next]")
            assert [t for t, ok in landed if not ok] == [], landed
            # ... each by opening the ONE pane or menu that holds it (typed), and only that
            assert held == list(_TOUR_OPENS.items()), held
            assert tab.is_hidden("#lsTour")
            assert tab.evaluate(_OPENED) == [], "the tour left a menu or a pane open"


# ── the keyboard when a required card is satisfied (it leaves the side panel) ────────────────

_ACTIVE = """() => { const a = document.activeElement;
  return [a ? a.tagName : '', a ? a.id : '', !!(a && a.closest('#lsMenuData')),
          !!(a && a.closest('#lsRail #lsFieldsCurrent')), !!(a && a.checkVisibility())]; }"""


@pytest.mark.parametrize("page", ["timeline", "compare"])
def test_the_keyboard_follows_a_card_that_leaves_the_side_panel(browser: Any, page: str) -> None:
    """A schedule's card is REQUIRED until its swimlane field and include flag are chosen; the
    choice that satisfies it moves it into Data ▸ Excel columns… (a pane, shut). The keyboard
    that made that choice is never dropped on the page's BODY: it goes to the next required
    field in the side panel (on Compare, the other slot's waiting card), else to the Data menu's
    head — where the card went. Red on 4c8944d6: the BODY (measured)."""
    import test_lodestar_studio_schedule_controls as cc

    with _served() as live:
        if page == "timeline":
            cc._drop(live, "March.xml", cc.PRIOR_XML)
        else:
            cc._drop(live, "March.xml", cc.PRIOR_XML, "prior")
            cc._drop(live, "April.xml", cc.CURRENT_XML, "current")
        suffix = "" if page == "timeline" else "Prior"
        with _page(browser, live, page, scripting=True) as tab:
            tab.select_option(f"#lsLane{suffix}", cc.LANE)
            tab.wait_for_function(
                "(s) => document.getElementById('lsInclude' + s)"
                " && !document.getElementById('lsInclude' + s).disabled",
                arg=suffix,
            )
            tab.focus(f"#lsInclude{suffix}")
            steps = len(live.state.history.past)
            tab.select_option(f"#lsInclude{suffix}", cc.FLAG)
            tab.wait_for_function(
                f"() => LSStudio.state().history.length > {steps - 0} && !LSStudio.view.busy"
            )
            tab.wait_for_timeout(300)
            tag, ident, in_data, in_rail, visible = tab.evaluate(_ACTIVE)
            assert tag != "BODY" and visible, (tag, ident)
            if page == "timeline":
                assert in_data and tag == "SUMMARY", (tag, ident)
            else:
                assert in_rail, (tag, ident)  # CURRENT's waiting card (its head, first)


#: The entries of ``menu`` NOT under the pointer at their own centre (by index).
_UNDER = """(menu) => [...document.querySelectorAll('#' + menu + ' .ls-menu-item')]
  .map((n, i) => { const r = n.getBoundingClientRect();
    const at = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2);
    return !!at && (at === n || n.contains(at)) ? -1 : i; }).filter(i => i >= 0)"""


@pytest.mark.parametrize("page", ["timeline", "compare"])
def test_a_menu_opened_over_an_open_pane_draws_its_entries_on_top(browser: Any, page: str) -> None:
    """A pane is open (Format ▸ Title…); the analyst opens the Data menu: every entry of it is
    under the pointer — on top of the pane, as a menu is over a dialog — and a click on one
    works. Red before the stacking rule (measured: the Data menu's entries lay UNDER the pane,
    and a click timed out on "intercepts pointer events")."""
    with _served() as live:
        _load(live, "example")
        with _page(browser, live, page, scripting=True) as tab:
            tab.click("#lsMenuFormat > summary")
            tab.click("#lsMenuFormat a[href='#lsPaneTitle']")
            assert tab.is_visible("#lsPaneTitle")
            tab.click("#lsMenuData > summary")
            assert tab.locator("#lsMenuData .ls-menu-item").count() >= 2
            assert tab.evaluate(_UNDER, "lsMenuData") == [], "entries under the pane"
            tab.click("#lsMenuData a[href='#lsPaneRisks']", timeout=5000)
            assert tab.is_visible("#lsPaneRisks") and not tab.is_visible("#lsPaneTitle")


# ── render-verify, tier 2 (the brief): four views, print, scripting off ──────────────────────

VIEWS = ("bright", "dark", "contrast", "console")

#: The work area's geometry: the side panel's boxes, the main column's left and right against the
#: work area's, and the slide box's width.
_WORK = """() => { const w = document.querySelector('.ls-work').getBoundingClientRect();
  const m = document.getElementById('lsMain').getBoundingClientRect();
  const rail = document.getElementById('lsRail'), box = document.getElementById('lsSlideBox');
  return {rail: rail.getClientRects().length, railText: rail.textContent.trim().length,
          work: [w.left, w.right], main: [m.left, m.right],
          slide: box ? box.getBoundingClientRect().width : 0, vw: innerWidth}; }"""

#: Is each marking bar ON TOP at five points across it (its own element, or one inside it, is
#: what the pointer would hit)? ``[top, bottom]`` — each a list of five booleans.
_MARKS_ON_TOP = """() => [...document.querySelectorAll('#lsRoot > .ls-mark-bar')].map(bar => {
  const r = bar.getBoundingClientRect();
  return [0.02, 0.25, 0.5, 0.75, 0.98].map(f => {
    const at = document.elementFromPoint(r.left + r.width * f, r.top + r.height / 2);
    return !!at && (at === bar || bar.contains(at)); }); })"""

#: The box of ``#id`` against the viewport: ``[left, top, right, bottom, innerWidth, innerHeight]``.
_BOX = """(id) => { const r = document.getElementById(id).getBoundingClientRect();
  return [r.left, r.top, r.right, r.bottom, innerWidth, innerHeight]; }"""


#: Every box that holds ``#id`` and is scrolled: ``["<id or class>:left,top", ...]``.
_SCROLLED = """(id) => { const out = [];
  for (let n = document.getElementById(id).parentElement; n; n = n.parentElement)
    if (n.scrollLeft || n.scrollTop) out.push((n.id || n.className || n.tagName) + ':'
      + n.scrollLeft + ',' + n.scrollTop);
  return out; }"""


def _theme(tab: Any, view: str) -> None:
    tab.evaluate("(v) => document.documentElement.setAttribute('data-theme', v)", view)
    tab.wait_for_timeout(50)


def _inside_viewport(box: list[float]) -> bool:
    left, top, right, bottom, width, height = box
    return left >= 0 and top >= 0 and right <= width and bottom <= height and right > left


@pytest.mark.parametrize("view", VIEWS)
@pytest.mark.parametrize("page", ["timeline", "compare"])
def test_render_the_slide_takes_the_width_the_side_panel_left(
    browser: Any, page: str, view: str
) -> None:
    """With every required field satisfied (the example drawn) the side panel holds nothing and
    takes no room: the main column spans the whole work area, so the slide box is wider than any
    slide beside the old 320-px panel could be. And while a field IS required (an empty page)
    the panel is there — the control that the measure can see a panel."""
    with _served() as live:
        with _page(browser, live, page, scripting=True) as tab:
            _theme(tab, view)
            empty = tab.evaluate(_WORK)
            assert empty["rail"] and empty["railText"], empty
            assert empty["main"][1] <= empty["work"][1] - 300, empty  # the panel beside main
        _load(live, "example")
        with _page(browser, live, page, scripting=True) as tab:
            tab.wait_for_function("() => window.LSStudio && LSStudio.state().layout !== null")
            _theme(tab, view)
            got = tab.evaluate(_WORK)
    assert got["rail"] == 0 and got["railText"] == 0, got
    assert got["main"] == got["work"], got
    assert got["slide"] > got["vw"] - 320, got


@pytest.mark.parametrize("view", VIEWS)
@pytest.mark.parametrize("page", ["timeline", "compare"])
def test_render_an_open_menu_or_pane_never_hides_a_marking_bar_and_a_pane_is_in_view(
    browser: Any, page: str, view: str
) -> None:
    """LAW 1 in the menus' own geometry: with each menu open, and with each pane open, both
    marking bars are on top across their width (an open menu or pane hides no part of either),
    and every pane lies wholly inside the viewport (1440 x 900)."""
    with _served() as live:
        _load(live, "example")
        with _page(browser, live, page, scripting=True) as tab:
            _theme(tab, view)
            hidden: list[str] = []
            for menu in ("File", "Edit", "View", "Format", "Data", "Help"):
                tab.click(f"#lsMenu{menu} > summary")
                marks = tab.evaluate(_MARKS_ON_TOP)
                if len(marks) != 2 or not all(all(m) for m in marks):
                    hidden.append(f"menu {menu}: {marks}")
                tab.keyboard.press("Escape")
            outside: list[str] = []
            for ident in PANES[page]:
                pane(tab, ident)  # its menu, then its entry
                marks = tab.evaluate(_MARKS_ON_TOP)
                if len(marks) != 2 or not all(all(m) for m in marks):
                    hidden.append(f"pane {ident}: {marks}")
                box = tab.evaluate(_BOX, ident)
                if not _inside_viewport(box):
                    outside.append(f"{ident}: {box}")
                tab.keyboard.press("Escape")
                tab.keyboard.press("Escape")
    assert hidden == [], hidden
    assert outside == [], outside


@pytest.mark.parametrize("page", ["timeline", "compare"])
def test_in_a_short_window_no_open_menu_covers_a_marking_bar(browser: Any, page: str) -> None:
    """LAW 1 where a menu is TALLER than the room under the bar (R-A191-1): in a window 330 px
    high the File menu's box runs past the bottom marking bar, and the bar stays on top because it
    is lifted above the menu bar (``.ls-root>.ls-mark-bar{z-index:35}``). At 1440 x 900, where the
    test above looks, no menu reaches a bar. The control: that menu does reach it here. The twin:
    with the lift taken off, the bar IS covered."""
    with _served() as live:
        _load(live, "example")
        with _page(browser, live, page, scripting=True) as tab:
            tab.set_viewport_size({"width": 1440, "height": 330})
            covered = []
            for menu in ("File", "Edit", "View", "Format", "Data", "Help"):
                tab.click(f"#lsMenu{menu} > summary")
                marks = tab.evaluate(_MARKS_ON_TOP)
                if len(marks) != 2 or not all(all(m) for m in marks):
                    covered.append(f"{menu}: {marks}")
                tab.keyboard.press("Escape")
            assert covered == []
            tab.click("#lsMenuFile > summary")
            foot = tab.evaluate(
                "() => document.querySelector('#lsMenuFile .ls-menu-list')"
                ".getBoundingClientRect().bottom"
            )
            assert foot > 330 - 21, foot
            tab.add_style_tag(content=".ls-root>.ls-mark-bar{z-index:0!important}")
            assert not all(tab.evaluate(_MARKS_ON_TOP)[1]), "the twin: the bar is not covered"


@pytest.mark.parametrize("page", ["timeline", "compare"])
def test_render_print_hides_the_bar_and_keeps_both_marking_bars(browser: Any, page: str) -> None:
    """Print, with a menu AND a pane open on the screen: the menu bar and its panes print
    nothing (``.ls-bar`` has no box), and both marking bars are there."""
    with _served() as live:
        _load(live, "example")
        with _page(browser, live, page, scripting=True) as tab:
            tab.click("#lsMenuEdit > summary")
            tab.click("#lsMenuEdit [data-ls-pane=lsPaneLinks]")
            tab.click("#lsMenuFile > summary")
            assert tab.is_visible("#lsPaneLinks") and tab.is_visible("#lsPptx")
            tab.emulate_media(media="print")
            got = tab.evaluate(
                "() => [document.getElementById('lsBar').getClientRects().length,"
                " [...document.querySelectorAll('#lsRoot > .ls-mark-bar')]"
                ".filter(b => b.getClientRects().length).length]"
            )
    assert got == [0, 2], got


@pytest.mark.parametrize("view", VIEWS)
@pytest.mark.parametrize("page", ["timeline", "compare"])
def test_render_with_scripting_off_a_landed_pane_is_in_view_under_both_marking_bars(
    browser: Any, page: str, view: str
) -> None:
    """Scripting off: each pane landed on by its fragment (a 303's landing) lies inside the
    viewport; with a menu open over it both marking bars stay on top."""
    with _served() as live:
        _load(live, "example")
        with _page(browser, live, page, scripting=False) as tab:
            problems: list[str] = []
            for ident in PANES[page]:
                tab.goto(f"http://127.0.0.1:{live.port}{_PATH[page]}#{ident}")
                _theme(tab, view)
                box = tab.evaluate(_BOX, ident)
                if not _inside_viewport(box):
                    problems.append(f"{ident} outside: {box}")
                # ... in view WITHOUT the frame moved to bring it there: a landing scrolls any
                # box that holds its target, ``#lsRoot`` included (measured under a pane put off
                # the right edge: lsRoot scrolled 100 px, the pane then "in view", both marking
                # bars shifted) — so no box that holds the pane may be scrolled
                moved = tab.evaluate(_SCROLLED, ident)
                if moved:
                    problems.append(f"{ident} scrolled the frame: {moved}")
                tab.click("#lsMenuFile > summary")
                marks = tab.evaluate(_MARKS_ON_TOP)
                if len(marks) != 2 or not all(all(m) for m in marks):
                    problems.append(f"{ident} marks: {marks}")
    assert problems == [], problems


#: The words the links pane writes — TYPED (a prefix of each).
_SELF_LINK = "cannot be linked to itself"
_REMOVED = "Removed the logic link"


@pytest.mark.parametrize("page", ["timeline", "compare"])
def test_with_scripting_off_a_refused_first_link_and_the_last_removal_land_in_the_shown_pane(
    browser: Any, page: str
) -> None:
    """V-A190-4: with scripting off a logic-links form's 303 lands on an element that is ALWAYS
    in the Logic links pane — so with NO link held, a refused first link (an item linked to
    itself) and the removal of the LAST link land in a shown pane with their message shown
    (``#lsLinksMsg``, the one place either is written). Seen red on the tree before the fix: the
    landing named ``#lsLinks``, which exists only while a link is held — no pane shown, the
    message hidden."""
    shown = "i => { const n = document.getElementById(i); return !!n && n.checkVisibility(); }"
    with _served() as live:
        _load(live, "example")
        with _page(browser, live, page, scripting=False) as tab:
            ids = list(PANES[page])
            tab.goto(f"http://127.0.0.1:{live.port}{_PATH[page]}#lsPaneLinks")
            assert tab.evaluate("() => document.querySelectorAll('.ls-link').length") == 0
            first = tab.evaluate(
                "() => document.querySelector('#lsFrom option[value]:not([value=\"\"])').value"
            )
            second = tab.evaluate(
                "() => document.querySelectorAll('#lsTo option[value]:not([value=\"\"])')[1].value"
            )
            # a refused FIRST link: an item linked to itself
            tab.select_option("#lsFrom", first)
            tab.select_option("#lsTo", first)
            with tab.expect_navigation():
                tab.click("#lsAddLink")
            assert tab.evaluate(_SHOWN, ids) == ["lsPaneLinks"], tab.url
            assert tab.evaluate(shown, "lsLinksMsg"), tab.url
            assert _SELF_LINK in tab.inner_text("#lsLinksMsg")
            # a valid link, then the removal of that LAST link with its own remove button
            tab.select_option("#lsFrom", first)
            tab.select_option("#lsTo", second)
            with tab.expect_navigation():
                tab.click("#lsAddLink")
            assert tab.evaluate(_SHOWN, ids) == ["lsPaneLinks"], tab.url
            assert tab.evaluate("() => document.querySelectorAll('.ls-link').length") == 1
            with tab.expect_navigation():
                tab.click(".ls-link form.ls-inline button[type=submit]")
            assert tab.evaluate("() => document.querySelectorAll('.ls-link').length") == 0
            assert tab.evaluate(_SHOWN, ids) == ["lsPaneLinks"], tab.url
            assert tab.evaluate(shown, "lsLinksMsg"), tab.url
            assert tab.inner_text("#lsLinksMsg").startswith(_REMOVED)
