"""The % complete after a bar's name as Chromium PAINTS it (LODESTAR 2.10): the third painter.

The eleven decks of ``percent_kit``, each in LODESTAR's own page: the same words as the PowerPoint
and the PDF, bar for bar, judged against the schedule files' own XML; the hover says the number
whole; every label as MEASURED stands where the layout put it, clear of everything, unsqueezed.

Each check of the painter has a ``test_mutation_*`` twin: the script the browser runs is broken in
memory, never on disk, and the same check is red by name."""

from __future__ import annotations

from collections.abc import Iterator
from typing import Any

import percent_kit as pk
import pytest
from test_lodestar_page_space_browser import _PAINT, SVG, _measure
from test_lodestar_timescale_browser import SCRIPT, served

from reports import page_space_painters as painters
from reports import percent_oracle as po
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


def _painted(page: Any, layouts: list[dict[str, Any]]) -> tuple[list[po.Slide], list[str]]:
    """Every slide of the deck as painted, and what stands where it should not."""
    slides, faults = [], []
    for k, layout in enumerate(layouts):
        if k:
            page.evaluate(_PAINT, layout)
        slides.append(po.from_page(page.evaluate(po.PAGE, SVG)))
        seen = _measure(page, layout)
        faults += [*seen.problems, *painters.unplaced(seen, layout)]
        faults += [f"squeezed: {s}" for s in seen.squeezed]
        faults += [str(f) for f in painters.judged(seen)]
    return slides, faults


@pytest.mark.parametrize("name", list(pk.DECKS))
def test_the_page_says_what_the_file_says(browser: Any, name: str) -> None:
    with served(browser, pk.made(name), pk.DECKS[name].page) as (page, layouts):
        slides, faults = _painted(page, layouts)
    assert pk.problems(name, slides) == [] and faults == []


#: Each way the painter may go wrong: ``(what the script says, what it is changed to, the rule)``.
BROKEN = {
    "the hover forgets it": (
        'return p.percent_label ? [p.percent_label + " complete in the file"] : [];',
        "return [];",
        "hover",
    ),
    "the hover says it of every bar": (
        'return p.percent_label ? [p.percent_label + " complete in the file"] : [];',
        'return [p.percent_label + " complete in the file"];',
        "hover",
    ),
}


@pytest.mark.parametrize("what", list(BROKEN))
@pytest.mark.parametrize("name", ["his 18 tasks", "his pair"])
def test_mutation_a_broken_hover_is_named(browser: Any, name: str, what: str) -> None:
    old, new, rule = BROKEN[what]
    with served(browser, pk.made(name), pk.DECKS[name].page, patch=(SCRIPT, old, new)) as (page, _):
        slide = po.from_page(page.evaluate(po.PAGE, SVG))
    assert rule in po.rules(pk.problems(name, [slide]))


@pytest.mark.parametrize("name", ["his 18 tasks", "his pair"])
def test_the_format_menu_hides_and_shows_it_in_place(browser: Any, name: str) -> None:
    """One press: the slide is drawn again without a number, a shading or either entry; the menu
    then offers the way back; Undo is it too. The page is never loaded again: ``percent`` is one of
    the script's live verbs, and what a script left on the window is still there."""
    deck = pk.DECKS[name]
    label = "() => LSStudio.state().undoLabel"
    shades = f"{SVG} :is(.lss-done-span, .lss-done-mark)"
    with served(browser, deck.make(), deck.page) as (page, _layouts):

        def press(what: str, said: str) -> None:
            page.click("#lsMenuFormat > summary")
            page.click(f'#lsMenuFormat button:has-text("{what}")')
            page.wait_for_function(f"(want) => ({label})() === want", arg=said)

        def read() -> list[po.Slide]:
            return [po.from_page(page.evaluate(po.PAGE, SVG))]

        page.evaluate("() => { window.stillHere = 1; }")
        assert pk.problems(name, read()) == [] and page.locator(shades).count()
        press("Hide % complete", "% complete hidden")
        assert pk.problems(name, read(), numbers=False) == []
        assert page.locator(shades).count() == 0 and page.locator(f"{SVG} .lss-done").count()
        assert page.evaluate("() => window.stillHere") == 1
        press("Show % complete", "% complete shown")
        assert pk.problems(name, read()) == [] and page.locator(shades).count()
        page.click("#lsUndo")
        page.wait_for_function(f"() => ({label})() === '% complete hidden'")
        assert pk.problems(name, read(), numbers=False) == []


def test_the_legends_key_is_a_bare_percent_sign(browser: Any) -> None:
    """R-A195-20: never a sample number, which would stand on slides that hold no such bar."""
    with served(browser, pk.made("his 18 tasks"), "timeline") as (page, _layouts):
        keys = page.evaluate(
            "(sel) => [...document.querySelectorAll(sel)].map(t => t.textContent)",
            f"{SVG} .lss-legend-ds",
        )
    assert keys == ["%"]
