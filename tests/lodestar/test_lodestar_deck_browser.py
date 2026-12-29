"""LODESTAR's studio shows a DECK one slide at a time, in a real browser (LODESTAR 2.5, stage Pb —
P-PLAN b.6; the operator, 2026-12-06: "One at a time, arrows"; LEAD-RULINGS-A178 R-28 / R-36).

* **One slide is the studio it was**: no pager, no print sheets, the same elements and ids (H's
  census, d20f393d, printed by ``scratch/Pb-brief/probes/p8_dom.py`` and re-run on an H copy).
* **The pager walks the deck**: "Slide k of K", Previous / Next (disabled at the ends — no wrap),
  ← / → with focus outside a field and no modifier; PageUp / PageDown only on the slide, the pager
  or full screen (elsewhere they scroll the page, as before). What is painted is ``pages[k]``.
* **The page shown survives** a change while it exists, else falls to the last; full screen, a
  link pick and the data-date preview all work on the page shown.
* **Print** gives every slide a sheet of its own (Letter AND A4), each between its two marking
  strips (LAW 1) — built once however often it is asked for, gone after the print.
* **A page booted without ``pages``** (the page's weight bound) takes them from ONE
  ``/api/state`` call and keeps its banner.
"""

from __future__ import annotations

import datetime as dt
import sys
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path
from typing import Any

import pytest
import test_lodestar_studio_browser as sb
from lodestar_menus_kit import close_panes, reveal
from lodestar_probe import upload

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "reports"))
import deck_population as dp
import test_onepager_deck_exports as dx

from schedule_forensics.lodestar.server import LodestarState
from schedule_forensics.web.htmlkit import CUI_MARKING
from web.browser_chrome import chrome_kwargs

#: H's one-slide census (P10, d20f393d): elements outside the slide and the toasts, ids, the
#: sorted ids' sha256 (16 hex) and the slide svg's elements — the example list / pair loaded.
H_CENSUS = {
    # MOVED BY NAME 594 -> 599 and 878 -> 883 (lane P, R-169; R-100 Q7): the print guard's five
    # elements (a body child: itself, its two bars, the notice, the "nothing prints" sentence);
    # no id, so the ids, their sha and the svg's count stay. Was:
    #     "/onepager": (594, 92, "769628da7e5ba64a", 143),
    #     "/onepager-compare": (878, 99, "ccbc287568f5ab48", 194),
    # MOVED BY NAME 599 -> 606, 883 -> 911 and the Compare slide 194 -> 193 (LODESTAR 2.6, the
    # operator's request of 2026-12-18), measured 2026-12-19 against origin/main 4dc85376 in the
    # same browser: every added element is a DATA-drawer cell (#lsData th/td 56 -> 63 — the
    # Timeline table's "Schedule" column: 6 rows + its head; 170 -> 198 — the two file columns of
    # the compared rows and of the change log); the slide's one element fewer is the Compare
    # box's repeated line ("worst slip: Boots 1 (+26 cal d)" over the swimlane's one changed task
    # — it is named once now). No id moved. Was:
    #     "/onepager": (599, 92, "769628da7e5ba64a", 143),
    #     "/onepager-compare": (883, 99, "ccbc287568f5ab48", 194),
    # MOVED BY NAME 606 -> 670, 911 -> 975, ids 92 -> 96 and 99 -> 103 (LODESTAR 2.8, build 3,
    # item 11), measured 2026-12-20 in the same browser: every added element is the swimlane
    # colours' form (``#lsColours``: 64 elements on each page — three swimlanes' hidden name,
    # label and list of eleven), and the four new ids are exactly ``lsColours``, ``lsColour1``,
    # ``lsColour2``, ``lsColour3``. With that form removed from the live page the census is the
    # line below, id sha and all (builder A's probe). The slide's svg did not move. Was:
    #     "/onepager": (606, 92, "769628da7e5ba64a", 143),
    #     "/onepager-compare": (911, 99, "ccbc287568f5ab48", 193),
    # MOVED BY NAME 670 -> 720, ids 96 -> 105 on the Timeline only (LODESTAR 2.8, build 3, item
    # 8), measured 2026-12-20 in the same browser: every added element is the "Added by hand"
    # section (``#lsHand``: 50 elements), and the nine new ids are exactly ``lsHand``,
    # ``lsManual``, ``lsHandName``, ``lsHandKind``, ``lsHandStart``, ``lsHandFinish``,
    # ``lsHandLane``, ``lsHandNewLane``, ``lsHandMark``. With that section removed from the live
    # page the census is the line below, id sha and all (builder A8's probe); Compare and the
    # slide's svg did not move. Was:
    #     "/onepager": (670, 96, "c23c9eefd76e7b4e", 143),
    # RE-MEASURED, PAGE RE-HOMED (LODESTAR 2.8, build 3, item 12: the menu bar), 2026-12-20 in
    # the same browser, by this census on the stage-1 tree (028a859c — it reads the two lines
    # below this comment's "Was", exactly: the instrument is the pin's) and on this one: NO id
    # is gone and none is doubled; the ids added are exactly ``lsBar``, the six menus
    # ``lsMenuFile`` · ``lsMenuEdit`` · ``lsMenuView`` · ``lsMenuFormat`` · ``lsMenuData`` ·
    # ``lsMenuHelp`` and the panes ``lsPaneOpen`` · ``lsPaneRestore`` · ``lsPaneTitle`` ·
    # ``lsPaneWindow`` · ``lsPaneColours`` · ``lsPaneLinks`` · ``lsPaneColumns`` ·
    # ``lsPaneRisks`` · ``lsPaneLog`` · ``lsPaneKeys`` (and ``lsPaneHand`` on the Timeline):
    # 105 + 18 = 123, 103 + 17 = 120. The elements added (+64, +52) are the menus' entries and
    # the panes' frames around the sections they re-home. The slide's svg did not move. Was:
    #     "/onepager": (720, 105, "fbf87be766374442", 143),
    #     "/onepager-compare": (975, 103, "5d0b77849fe7e3c7", 193),
    # lead note: THE SLIDE 143 -> 142 and 193 -> 192 (LODESTAR 2.9, R-A193-4), measured 2026-12-23:
    # the last swimlane, which is not White, no longer has a line under it (it had 2.8.1's faint
    # ``.lss-lane-line``); every other one has its line as before, in the new class. Was:
    #     "/onepager": (784, 123, "5db0944c20821ba4", 143),
    #     "/onepager-compare": (1027, 120, "93ecaf4d85bf5715", 193),
    # MOVED BY NAME 784 -> 794, 1027 -> 1037 and one id more each (ADR-0597): Marco's head, the mark
    # in the header where the star stood as text (``lodestar_marco.head()``: 7 elements, no id), and
    # the pause glyph in the icons' sprite (3 elements, the id ``i-pause``: without it the ids hash
    # to the two older values, below). The slide's svg stays. Was:
    #     "/onepager": (784, 123, "5db0944c20821ba4", 142),
    #     "/onepager-compare": (1027, 120, "93ecaf4d85bf5715", 192),
    "/onepager": (794, 124, "13c5f4a23d80601a", 142),
    "/onepager-compare": (1037, 121, "37befd9e232e6ab1", 192),
}
CENSUS = """() => {
  const all = [...document.querySelectorAll('body *')]
    .filter(e => !e.closest('#lsSlide') && !e.closest('#lsToasts'));
  const ids = all.map(e => e.id).filter(Boolean).sort();
  return {elements: all.length, ids: ids, slide: document.querySelectorAll('#lsSlide svg *').length,
          pager: document.querySelectorAll('#lsPager, .ls-pager').length,
          sheets: document.querySelectorAll('#lsPrintPages, .ls-print-page').length,
          tabindex: document.getElementById('lsSlideBox').getAttribute('tabindex')}; }"""
#: LODESTAR 2.8.1's NAMED moves on that DOM (R-A192-14), taken off the live page before
#: :data:`CENSUS` reads it, so the pinned lines above stand as they were: the pane of the swimlanes'
#: background colours (``#lsPaneGrounds``) and its Format entry, and the colours pane's one heading
#: row (a row of two words). Returns what went: the pane's ids, and the elements of the pane, the
#: entry and the row — asserted too, so an element 2.8.1 did not name still moves the census.
WITHOUT_GROUNDS = """() => {
  const all = () => document.querySelectorAll('body *').length;
  const pane = document.getElementById('lsPaneGrounds');
  const ids = [pane, ...pane.querySelectorAll('[id]')].map(e => e.id);
  const gone = [pane, document.querySelector('#lsMenuFormat a[data-ls-pane=lsPaneGrounds]'),
    document.querySelector('#lsColours > .ls-lanes-head')].map(e => {
      const before = all(); e.remove(); return before - all(); });
  return [ids, gone]; }"""
#: ...and Compare's one new entry in the Format menu ("Pushed by / Why"), the same way: its form,
#: the field it posts and its button — how many entries, and how many elements went with them.
WITHOUT_PUSH = """() => {
  const all = () => document.querySelectorAll('body *').length, before = all();
  const forms = [...document.querySelectorAll('#lsBar form[action="/onepager-compare/push"]')];
  forms.forEach(f => f.remove());
  return [forms.length, before - all()]; }"""
#: ...and LODESTAR 2.10's one new pane, Format ▸ Timescale, and its entry, the same way.
WITHOUT_TIMESCALE = """() => {
  const all = () => document.querySelectorAll('body *').length;
  const pane = document.getElementById('lsPaneTimescale');
  const ids = [pane, ...pane.querySelectorAll('[id]')].map(e => e.id);
  const gone = [pane, document.querySelector('#lsMenuFormat a[data-ls-pane=lsPaneTimescale]')]
    .map(e => { const before = all(); e.remove(); return before - all(); });
  return [ids, gone]; }"""
PAINTED = (
    "(sel) => [...document.querySelectorAll(sel + ' [data-key]')]"
    ".map(g => g.getAttribute('data-key'))"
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


def _hold(target: LodestarState, source: Any) -> None:
    """Put ``source``'s Timeline on the server's session — what an upload leaves there."""
    for name in ("onepager", "onepager_title", "onepager_today", "onepager_links"):
        setattr(target, name, getattr(source, name))


@contextmanager
def _deck(
    browser: Any, source: Any, *, patch: dict[str, tuple[str, str]] | None = None
) -> Iterator[sb.Studio]:
    """A studio whose session holds ``source``'s Timeline, opened on /onepager (its boot block
    carries no ``pages``: the script asks for them) and waited for until the pager stands."""
    with sb._studio(browser, patch=patch) as s:
        _hold(s.state, source)
        s.page.goto(s.base + "/onepager")
        s.page.wait_for_selector("#lsPager")
        yield s


def _pages(page: Any) -> list[dict[str, Any]]:
    return list(page.evaluate("() => LSStudio.state().pages"))


def _keys(layout: dict[str, Any]) -> list[str]:
    return [p["key"] for p in layout["items"] if p.get("key")]


def _painted(page: Any, sel: str = "#lsSlide") -> list[str]:
    return list(page.evaluate(PAINTED, sel))


def _of(page: Any) -> str:
    return str(page.text_content("#lsPageOf"))


# ── one slide: the studio it was ──────────────────────────────────────────────────────────────


@pytest.mark.parametrize("path", ["/onepager", "/onepager-compare"])
def test_one_slide_has_no_pager_and_the_old_dom(browser: Any, path: str) -> None:
    import hashlib
    import json

    with sb._studio(browser) as s:
        sb._load_example(s.page, s.base, path)
        s.page.wait_for_timeout(300)
        rows = s.page.evaluate(WITHOUT_TIMESCALE)
        # lead note: R-A195-32: one line more, on choices not applied, so 87 for 86; it and the
        # usual line have ids (the script shows one or the other), and Apply has one as the way
        # back has: the keyboard stays on it when the box is drawn again
        ids = ["lsPaneTimescale", "lsTimescale", "lsTimescaleUsual"]
        ids += ["lsRow1", "lsRow2", "lsRow3", "lsYearsRun"]
        # lead note: one line more again (a7541ec), so 88 for 87: with scripting off the box says
        # that a choice is on the slide only after Apply. The script hides that line and keeps it in
        # the page, so it is counted, by its id
        ids += ["lsTimescaleUnsent", "lsTimescaleOnApply", "lsTimescaleApply", "lsTimescaleBack"]
        # the pane (1), its close link (3), its title (2), the form and its four lines (5), three
        # rows of a field (7) with 14 entries each (63), the years' field with its two (9) and the
        # two buttons' row (5)
        assert rows == [ids, [88, 1]], rows
        named = s.page.evaluate(WITHOUT_GROUNDS)
        # MOVED BY NAME (R-A192-14: a pane of its own). Was [["lsGround1", "lsGround2",
        # "lsGround3"], 33]: the lists beside the colours
        ids = ["lsPaneGrounds", "lsGrounds", "lsGround1", "lsGround2", "lsGround3"]
        # 49 is the pane (1), its close link (3), its title (2), the form and its line (2), the
        # heading row (3), eleven elements a swimlane (33) and the two buttons' row (5)
        assert named == [ids, [49, 1, 3]], named
        pushed = s.page.evaluate(WITHOUT_PUSH)
        assert pushed == ([1, 3] if path == "/onepager-compare" else [0, 0]), pushed
        got = s.page.evaluate(CENSUS)
        assert sb._state(s.page)["pages"] is None
    ids = hashlib.sha256(json.dumps(got["ids"]).encode()).hexdigest()[:16]
    assert (got["elements"], len(got["ids"]), ids, got["slide"]) == H_CENSUS[path], got
    assert (got["pager"], got["sheets"], got["tabindex"]) == (0, 0, None), got


# ── the pager and the keys ────────────────────────────────────────────────────────────────────


def test_the_pager_walks_the_deck(browser: Any) -> None:
    """The 130-row list (K = 3) through the pager's buttons and the keys."""
    with _deck(browser, dx._cap()) as s:
        page = s.page
        pages = _pages(page)
        assert len(pages) == 3 and _of(page) == "Slide 1 of 3"
        assert _painted(page) == _keys(pages[0])
        assert page.get_attribute("#lsPagePrev", "aria-label") == "Previous slide"
        assert page.get_attribute("#lsPageNext", "aria-label") == "Next slide"
        assert page.get_attribute("#lsPageOf", "aria-live") == "polite"
        assert page.is_disabled("#lsPagePrev") and not page.is_disabled("#lsPageNext")
        page.click("#lsPageNext")
        assert _of(page) == "Slide 2 of 3" and _painted(page) == _keys(pages[1])
        page.click("#lsPagePrev")
        assert _of(page) == "Slide 1 of 3" and _painted(page) == _keys(pages[0])
        # ← / → with focus outside a field; never with a modifier, never while typing
        page.evaluate("() => document.activeElement && document.activeElement.blur()")
        page.keyboard.press("ArrowRight")
        assert _of(page) == "Slide 2 of 3" and _painted(page) == _keys(pages[1])
        page.keyboard.press("Shift+ArrowRight")
        page.keyboard.press("Alt+ArrowRight")
        assert _of(page) == "Slide 2 of 3"
        # Ctrl and Meta too (R-36 KEYS: "no Ctrl/Meta/Alt/Shift")
        page.keyboard.press("Control+ArrowRight")
        assert _of(page) == "Slide 2 of 3", "Control+ArrowRight paged the deck"
        page.keyboard.press("Meta+ArrowRight")
        assert _of(page) == "Slide 2 of 3", "Meta+ArrowRight paged the deck"
        page.keyboard.press("ArrowLeft")
        assert _of(page) == "Slide 1 of 3"
        reveal(page, "#lsTitle")  # PAGE RE-HOMED (item 12): Format ▸ Title… (was: the rail's)
        page.focus("#lsTitle")
        assert page.evaluate("document.activeElement.id") == "lsTitle"  # typing, truly
        page.keyboard.press("ArrowRight")
        assert _of(page) == "Slide 1 of 3"
        close_panes(page)  # the pane lies over the slide's head (item 12)
        # PageDown on the page scrolls it, as before (never prevented, never a page turn); on the
        # slide it pages the deck
        page.evaluate(
            """() => { window.__pd = []; window.addEventListener('keydown', e => {
              if (e.key === 'PageDown') window.__pd.push(e.defaultPrevented); });
              document.getElementById('lsMain').scrollTop = 0; }"""
        )
        page.click("#lsTakeaway")
        page.keyboard.press("PageDown")
        assert _of(page) == "Slide 1 of 3"
        assert page.evaluate("() => window.__pd") == [False]
        # (the browser's own page scroll is animated: wait for it, never a page turn)
        page.wait_for_function("() => document.getElementById('lsMain').scrollTop > 0")
        assert _of(page) == "Slide 1 of 3"
        page.focus("#lsSlideBox")
        page.keyboard.press("PageDown")
        page.keyboard.press("PageDown")
        assert _of(page) == "Slide 3 of 3" and _painted(page) == _keys(pages[2])
        assert page.is_disabled("#lsPageNext") and not page.is_disabled("#lsPagePrev")
        page.keyboard.press("PageDown")
        page.keyboard.press("ArrowRight")
        assert _of(page) == "Slide 3 of 3", "no wrap"
        page.keyboard.press("PageUp")
        assert _of(page) == "Slide 2 of 3"


def test_full_screen_shows_the_page_shown_and_pages_with_the_keys(browser: Any) -> None:
    with _deck(browser, dx._cap()) as s:
        page = s.page
        pages = _pages(page)
        page.click("#lsPageNext")
        page.click("[data-ls-full]")
        page.wait_for_selector("#lsFull:not([hidden])")
        assert _painted(page, "#lsFullBox") == _keys(pages[1])
        page.keyboard.press("ArrowRight")
        assert _painted(page, "#lsFullBox") == _keys(pages[2]) and _of(page) == "Slide 3 of 3"
        page.keyboard.press("PageUp")
        assert _painted(page, "#lsFullBox") == _keys(pages[1]) and _of(page) == "Slide 2 of 3"
        page.keyboard.press("Escape")
        assert page.is_hidden("#lsFull") and _painted(page) == _keys(pages[1])


def test_the_keys_do_not_page_while_the_tour_or_a_demo_runs(browser: Any) -> None:
    """BUILD 5: ← / → leave the deck alone while the guided tour or a "Show me" demo runs; once
    it has ended (Escape), the same key pages again."""
    with _deck(browser, dx._cap()) as s:
        page = s.page
        blur = "() => document.activeElement && document.activeElement.blur()"
        page.evaluate("() => LSStudio.startTour(0)")
        page.wait_for_function("() => !!LSStudio.view.tour")
        page.evaluate(blur)
        page.keyboard.press("ArrowRight")
        assert page.evaluate("() => !!LSStudio.view.tour"), "the tour ended under the key"
        assert _of(page) == "Slide 1 of 3", "ArrowRight paged the deck during the tour"
        page.keyboard.press("Escape")
        page.wait_for_function("() => !LSStudio.view.tour")
        # PAGE RE-HOMED (item 12): Help ▸ Show me (was: the rail's demo button)
        reveal(page, "#lsMenuHelp [data-ls-demo=links]")
        page.click("#lsMenuHelp [data-ls-demo=links]")
        page.wait_for_function("() => !!LSStudio.view.demo")
        page.evaluate(blur)
        page.keyboard.press("ArrowRight")
        assert page.evaluate("() => !!LSStudio.view.demo"), "the demo ended under the key"
        assert _of(page) == "Slide 1 of 3", "ArrowRight paged the deck during a demo"
        page.keyboard.press("Escape")
        page.wait_for_function("() => !LSStudio.view.demo")
        page.evaluate(blur)
        page.keyboard.press("ArrowRight")
        assert _of(page) == "Slide 2 of 3", "the key does not page at all (the control)"


def _spread() -> LodestarState:
    """130 overlapping rows in one swimlane: 70 in early 2027 and 60 in early 2028 — K 3 whole,
    K 2 inside a 2028 window."""
    rows = list(dx._rows(70))
    later = dx._rows(60)
    for r in later:
        rows.append((r[0], int(str(r[1])) + 1000, f"Late {r[2]}", *_year_on(r[3:5]), r[5]))
    st = LodestarState()
    dx.act.load_list(st, "spread.xlsx", dx._book(tuple(rows)), max_bytes=dx.CAP)
    st.onepager_title = "Spread list"
    st.onepager_today = dx.TODAY
    return st


def _year_on(dates: Any) -> tuple[str, ...]:
    out = []
    for d in dates:
        day = dt.datetime.strptime(str(d), "%m/%d/%Y").date()
        out.append(f"{day.replace(year=day.year + 1):%m/%d/%Y}")
    return tuple(out)


def test_the_page_shown_survives_a_change_or_falls_to_the_last(browser: Any) -> None:
    with _deck(browser, _spread()) as s:
        page = s.page
        assert len(_pages(page)) == 3
        page.click("#lsPageNext")
        page.click("#lsPageNext")
        # PAGE RE-HOMED (item 12): Format ▸ Title… and Format ▸ Date window… (was: the rail's)
        reveal(page, "#lsTitle")
        page.fill("#lsTitle", "Renamed deck")
        page.press("#lsTitle", "Enter")
        page.wait_for_function("() => LSStudio.state().title === 'Renamed deck'")
        assert _of(page) == "Slide 3 of 3" and _painted(page) == _keys(_pages(page)[2])
        reveal(page, "#lsWinFrom")
        page.fill("#lsWinFrom", "2028-01-01")
        page.fill("#lsWinTo", "2028-12-31")
        page.click("#lsWindowForm button[value=apply]")
        page.wait_for_function("() => (LSStudio.state().window || [])[0] === '2028-01-01'")
        pages = _pages(page)
        assert len(pages) == 2 and _of(page) == "Slide 2 of 2"
        assert _painted(page) == _keys(pages[1])


def test_a_new_page_or_a_new_list_starts_at_slide_1(browser: Any, tmp_path: Path) -> None:
    """R-36 / ATK-Pb-10: the page shown is slide 1 after a program-page change (both ways) and
    after an upload, the example, a clear and a swap — never the slide left open before. The
    example and a clear leave at most ONE slide, so their reset shows when Undo brings the deck
    back: Undo keeps the page shown, and that is slide 1."""
    pair = dx._cap_pair()
    with sb._studio(browser) as s:
        _hold(s.state, dx._cap())
        for name in (
            "onepager_prior",
            "onepager_current",
            "onepager_compare_links",
            "onepager_compare_title",
        ):
            setattr(s.state, name, getattr(pair, name))
        page = s.page
        page.goto(s.base + "/onepager")
        page.wait_for_selector("#lsPager")

        def landed(do: Any) -> None:
            page.evaluate("() => { window.__was = LSStudio.state(); }")
            do()
            page.wait_for_function("() => LSStudio.state() !== window.__was")

        def last() -> None:
            k = len(_pages(page))
            for _ in range(k - 1):
                page.click("#lsPageNext")
            assert k >= 2 and _of(page) == f"Slide {k} of {k}"

        def first(why: str) -> None:
            pages = _pages(page)
            assert len(pages) >= 2, why
            got = (_of(page), _painted(page))
            assert got == (f"Slide 1 of {len(pages)}", _keys(pages[0])), (why, got[0])

        def one_or_none(why: str) -> None:
            assert page.query_selector("#lsPager") is None, why
            assert page.evaluate("() => LSStudio.view.at") == 0, why

        def undo() -> None:
            landed(lambda: page.click("#lsUndo"))

        def menu(sel: str) -> None:
            # PAGE RE-HOMED (item 12): the swap, the clears and the examples (once a list is
            # drawn) are File / Data menu entries (was: the rail's buttons) — the menu opened
            # first, by its summary
            reveal(page, sel)
            page.click(sel)

        last()
        landed(lambda: page.click("[data-ls-tab=compare]"))
        first("the Timeline -> the Compare page")
        last()
        landed(lambda: menu("form[action='/onepager-compare/swap'] button"))
        first("swap")
        last()
        landed(lambda: menu("form[action='/onepager-compare/clear'] button"))
        one_or_none("clear (Compare)")
        undo()
        first("clear (Compare), then Undo")
        last()
        landed(lambda: menu("form[action='/onepager-compare/example'] button"))
        one_or_none("the example pair")
        undo()
        first("the example pair, then Undo")
        last()
        landed(lambda: page.click("[data-ls-tab=timeline]"))
        first("the Compare page -> the Timeline")
        last()
        book = tmp_path / "ground.xlsx"
        book.write_bytes(dx._book(dx._rows(lane="Ground")))
        landed(lambda: page.set_input_files("#lsFile", str(book)))
        first("upload")
        last()
        landed(lambda: menu("form[action='/onepager/clear'] button"))
        one_or_none("clear (Timeline)")
        undo()
        first("clear (Timeline), then Undo")
        last()
        landed(lambda: menu("form[action='/onepager/example'] button"))
        one_or_none("the example list")
        undo()
        first("the example list, then Undo")


def test_a_link_is_picked_on_the_page_shown(browser: Any) -> None:
    with _deck(browser, dx._cap()) as s:
        page = s.page
        page.click("#lsPageNext")
        keys = _keys(_pages(page)[1])
        a, b = keys[0], keys[1]
        for key in (a, b):
            x, y = sb._centre(page, key)
            page.mouse.click(x, y)
        assert page.input_value("#lsFrom") == a and page.input_value("#lsTo") == b
        reveal(page, "#lsAddLink")  # PAGE RE-HOMED (item 12): Edit ▸ Logic links… (was: rail's)
        page.click("#lsAddLink")
        page.wait_for_function("() => LSStudio.state().links.length === 1")
        assert sb._state(page)["links"][0]["drawn"] is True
        assert _of(page) == "Slide 2 of 3"


def test_the_preview_paints_the_page_shown(browser: Any) -> None:
    """Scrubbing the data date on page 2 paints page 2 of the PREVIEW's deck — never its page 1,
    and never the state's page 2: the painted data-date line stands where the PREVIEW's page 2
    puts it (its ``today_x``), not where the committed state's page 2 does."""
    with _deck(browser, dx._cap()) as s:
        page = s.page
        page.click("#lsPageNext")
        with page.expect_response(lambda r: r.url.endswith("/api/preview")) as answer:
            page.evaluate(
                """() => { const r = document.getElementById('lsScrubRange');
                r.value = String(Math.max(1, +r.value - 20));
                r.dispatchEvent(new Event('input', {bubbles: true})); }"""
            )
        preview = answer.value.json()
        page.wait_for_timeout(200)
        assert _of(page) == "Slide 2 of 3"
        assert _painted(page) == _keys(_pages(page)[1])
        # the two decks hold the same items: only the data-date line tells their page 2s apart
        wanted, state_x = float(preview["pages"][1]["today_x"]), float(_pages(page)[1]["today_x"])
        assert abs(wanted - state_x) > 1.0, (wanted, state_x)
        x1 = page.evaluate(
            "() => document.querySelector('#lsSlide .lss-dd line').getAttribute('x1')"
        )
        assert abs(float(x1) - wanted) < 0.01, (x1, wanted, state_x)


# ── print: every slide its own marked sheet ───────────────────────────────────────────────────

_SHEETS = """() => {
  const visible = (el) => getComputedStyle(el).visibility === 'visible'
    && getComputedStyle(el).display !== 'none' && el.getClientRects().length > 0;
  return [...document.querySelectorAll('#lsPrintPages .ls-print-page')].map(p => ({
    marks: [...p.querySelectorAll('.ls-print-mark')].map(m => [visible(m), m.textContent.trim()]),
    slide: visible(p.querySelector('svg')), keys: p.querySelectorAll('[data-key]').length}));
}"""


#: The 120-task schedule witness of a K >= 2 deck. LEAD NOTE (anti-weakening, ADR-0564): it was
#: ``schedule-120-tasks-3-lanes-2-extras`` (2 slides on 2.6), which LODESTAR 2.7's item 10 (no
#: extras on a label) draws on ONE slide; re-pointed to the 8-swimlane, six-field schedule, which
#: still needs 2 slides (4 on 2.6) — the witness still pages, with fields selected.
S120 = "schedule-120-tasks-8-lanes-6-extras"


def _s120() -> Any:
    dc = next(d for d in dp.schedule_family() if d.ident == S120)
    return dp.session(dc)


#: Each deck's SOURCE LINE on the studio file's clock (30 September 2026), typed: the 130-row
#: list's and the 120-task schedule's — and the line of the 131-row list the session is handed
#: afterwards (a state change that MOVES the line).
_SHEET_SOURCE = {
    "cap130": "Source: long.xlsx · 130 items · generated 2026-09-30 by Marco",
    "s120": (
        "Source: schedule-120-tasks-8-lanes-6-extras.xml · 120 items · generated 2026-09-30 by "
        "Marco"
    ),
}
_LONGER_SOURCE = "Source: longer.xlsx · 131 items · generated 2026-09-30 by Marco"


def _longer() -> LodestarState:
    """A list of 131 rows under another file name: what the session holds after the change."""
    st = LodestarState()
    dx.act.load_list(st, "longer.xlsx", dx._book(dx._rows(131)), max_bytes=dx.CAP)
    return st


@pytest.mark.parametrize("which", ["cap130", "s120"])
def test_print_gives_every_page_its_own_marked_sheet(browser: Any, which: str) -> None:
    """Every slide of a deck prints on a sheet of its own (Letter and A4), between its two
    marking strips. EXTENDED by stage D2e (LAW 1; R-43, R-50): each sheet also says the exports'
    SOURCE LINE — the state's ``source``, typed here — seen under print media, exactly ONE per
    sheet, and gone after the print; on a page entered by its boot block (which carries the line
    and no ``pages``), and again after a state change that moves the line (the session handed
    another list, the next studio call's ANSWER carrying its line). The lines are for the PRINT
    alone: while the sheets stand built and the page is still on screen, none is laid out there.
    Red on 7c0fed12: no sheet carries a source line."""
    source = dx._cap() if which == "cap130" else _s120()
    with _deck(browser, source) as s:
        page = s.page
        pages = _pages(page)
        k = len(pages)
        assert k == (3 if which == "cap130" else 2)
        assert sb._state(page)["source"] == _SHEET_SOURCE[which]
        # built twice, printed once: the builder removes what it built before
        page.evaluate(
            "() => { dispatchEvent(new Event('beforeprint'));"
            " dispatchEvent(new Event('beforeprint')); }"
        )
        assert sb._screen_problems(page, k) == []
        page.emulate_media(media="print")
        sheets = page.evaluate(_SHEETS)
        assert len(sheets) == k, sheets
        for n, sheet in enumerate(sheets):
            assert sheet["marks"] == [[True, CUI_MARKING], [True, CUI_MARKING]], (n, sheet)
            assert sheet["slide"] and sheet["keys"] == len(_keys(pages[n])), (n, sheet)
        assert sb._source_problems(page, _SHEET_SOURCE[which], k) == []
        page.emulate_media(media="null")  # the emulation OFF (``None`` would leave print on, P-6)
        assert {fmt: sb._pdf_pages(page, fmt) for fmt in ("Letter", "A4")} == {"Letter": k, "A4": k}
        page.evaluate("() => dispatchEvent(new Event('afterprint'))")
        gone = (
            "() => [!!document.getElementById('lsPrintPages'),"
            " document.body.classList.contains('ls-paged'),"
            " document.querySelectorAll('.ls-print-source').length]"
        )
        assert page.evaluate(gone) == [False, False, 0]
        # the session is handed another list; the next studio call's answer carries ITS line,
        # and the print says that line — read from the state when the print is built
        _hold(s.state, _longer())
        sb._act(page, "title", {"title": "Changed"})
        assert sb._state(page)["source"] == _LONGER_SOURCE
        longer = len(_pages(page))
        assert longer >= 2
        page.emulate_media(media="null")  # the screen's again (``None`` above kept the print's)
        page.evaluate("() => { dispatchEvent(new Event('beforeprint')); }")
        assert sb._screen_problems(page, longer) == []
        page.emulate_media(media="print")  # set here: the read below is of the print's layout
        assert sb._source_problems(page, _LONGER_SOURCE, longer) == []
        page.emulate_media(media="null")
        page.evaluate("() => dispatchEvent(new Event('afterprint'))")
        assert page.evaluate(gone) == [False, False, 0]


def test_a_later_page_paints_its_finished_part(browser: Any) -> None:
    """Px's shaded schedule: its 50 % task sits on the LAST slide — paged to, it is painted with
    its finished part (one span, one mark)."""
    st, _name = dx._shaded_schedule()
    st.onepager_today = dt.date(2026, 9, 1)
    with _deck(browser, st) as s:
        page = s.page
        k = len(_pages(page))
        assert k >= 2
        for _ in range(k - 1):
            page.click("#lsPageNext")
        assert _of(page) == f"Slide {k} of {k}"
        got = page.evaluate(
            "() => [document.querySelectorAll('#lsSlide .lss-done-span').length,"
            " document.querySelectorAll('#lsSlide .lss-done-mark').length]"
        )
        assert got == [1, 1], got


def test_a_page_booted_without_its_pages_takes_them_and_keeps_its_banner(browser: Any) -> None:
    """The 130-row list uploaded by the plain form (303, the no-script route): the page that opens
    says so in its banner, asks ``/api/state`` once for its pages and keeps the banner (R-28)."""
    with sb._studio(browser) as s:
        rows = (dx.HEAD6, *dx._rows())
        got = upload(s.server.server_port, "/onepager/upload", rows, "long.xlsx")
        assert got.status == 303
        asked: list[str] = []
        s.page.on("request", lambda r: asked.append(r.url) if "/api/state" in r.url else None)
        s.page.goto(s.base + "/onepager")
        s.page.wait_for_selector("#lsPager")
        assert s.page.is_visible("#lsBanner"), "the banner was lost"
        assert len(asked) == 1 and len(_pages(s.page)) == 3, asked
