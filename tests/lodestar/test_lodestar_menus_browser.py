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
            tab.goto(f"http://127.0.0.1:{live.port}{_PATH[page]}#lsColours")
            assert tab.evaluate(_SHOWN, ids) == ["lsPaneColours"]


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
            tab.focus("#lsTitle")
            tab.keyboard.press("Escape")
            assert not tab.is_visible("#lsPaneTitle")
            assert tab.evaluate("document.activeElement.getAttribute('data-ls-pane')") == (
                "lsPaneTitle"
            )
