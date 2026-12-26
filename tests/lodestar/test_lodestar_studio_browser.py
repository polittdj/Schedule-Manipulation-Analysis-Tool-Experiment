"""LODESTAR 2.0's studio in a real browser (ADR-0543): what the operator does, measured where it
happens.

* **A whole session is one page load.** Load a list, name the slide, scope the dates, set the
  data date, pick and link two items, undo, switch the marking, visit the other page and come
  back: every change is a studio call, never a navigation.
* **Linking.** Clicking a predecessor then a successor on the slide fills the From / To lists,
  rings and tags them FROM / TO, and Add draws the link with the chosen type; DRAGGING one item
  onto another adds the link too (a dashed lead follows the pointer).
* **The keyboard.** Ctrl+Z / Ctrl+Shift+Z undo and redo (never while typing in a field); Ctrl+K
  opens the command palette, typing filters it, Enter runs the first match, Esc closes it.
* **The tour** starts by itself once, after the first list is loaded, at STEP 2 OF 7 — Back,
  Next, Finish and Esc work, and it never starts by itself again.
* **The scrubber** moves the red line while it is dragged and commits ONE data date on release.
* **Full screen** opens and closes; a **Show me** demo runs on a preview and changes neither the
  session nor its log.
* **Print** shows the slide zone alone — both marking bars, a white ground, no credit — and a
  page prints on ONE sheet, Letter or A4 (the lead's 2026-10-01 fix: the frame had made a
  second sheet that repeated the slide).
* **Reduced motion** stills the slide's reveal.
* **The slide's ink order** — every link shaft under every item, every arrowhead over them — and
  every outside label carries a halo in the panel colour (``paint-order: stroke``, 0.42 x its
  size), while a label inside its bar carries none; since LODESTAR 2.4 so does a bar's date run
  (beside its bar: the halo; inside it: none).
* **Contrast** — every visible text on the launch page, the empty studio, a loaded Timeline and
  a loaded Compare, and in the palette, the tour, the DATA drawer, the open handling drawer and a
  toast, reaches WCAG AA (4.5:1; 3:1 for large text) in all four views; every text on the slide
  reaches 4.5:1 against its halo (or the slide's ground) — and a text INSIDE a bar against that
  BAR (flag G9, LODESTAR 2.4). The lead's sweep found 93 failures before the 2026-10-01 token
  fix and none after; its JavaScript is reused here.

Each load-bearing check has a ``test_mutation_*`` twin that breaks the product (a style injected
into the page, or the studio's script rewritten in the server's asset table in memory — never on
disk) and asserts the SAME check goes red by name.
"""

from __future__ import annotations

import datetime as dt
import json
import re
import socketserver
import struct
import threading
import time
import zlib
from collections.abc import Iterator
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import pytest
import test_lodestar_studio_schedule_controls as cc
from lodestar_menus_kit import close_panes, pane, reveal
from lodestar_probe import ROWS, upload

from schedule_forensics.lodestar import server as server_mod
from schedule_forensics.lodestar.server import LodestarServer, LodestarState
from schedule_forensics.web.htmlkit import CUI_MARKING, UNCLASSIFIED_MARKING
from web.browser_chrome import chrome_kwargs
from web.onepager_twin import twin_xlsx

TODAY = dt.date(2026, 9, 30)
VIEWS = ("dark", "bright", "contrast", "console")
#: The example list's items (the template's own rows) the tests link by name.
ITEM_A, ITEM_B, ITEM_C = "Boots 1", "Uncrewed Lander Campaign", "CDR"


@dataclass
class Studio:
    """One LODESTAR server and one browser page on it."""

    server: LodestarServer
    state: LodestarState
    page: Any

    @property
    def base(self) -> str:
        return f"http://127.0.0.1:{self.server.server_port}"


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
def _studio(
    browser: Any,
    *,
    view: str = "dark",
    height: int = 900,
    reduced: bool = True,
    tour_seen: bool = True,
    patch: dict[str, tuple[str, str]] | None = None,
) -> Iterator[Studio]:
    """A fresh server (an empty session, its clock fixed) and a fresh page in ``view``.
    ``patch`` rewrites a served asset IN MEMORY (``name -> (old, new)``) — a mutation of the
    product the browser runs, never of the file on disk."""
    state = LodestarState()
    srv = LodestarServer(0, state, TODAY)
    for name, (old, new) in (patch or {}).items():
        data, ct = srv.assets[name]
        assert old.encode() in data, f"the mutation's anchor moved in {name}: {old!r}"
        srv.assets[name] = (data.replace(old.encode(), new.encode()), ct)
    thread = threading.Thread(target=srv.serve_forever, kwargs={"poll_interval": 0.05}, daemon=True)
    thread.start()
    ctx = browser.new_context(
        viewport={"width": 1440, "height": height},
        reduced_motion="reduce" if reduced else "no-preference",
    )
    seed = f"localStorage.setItem('lodestar-view', '{view}');"
    if tour_seen:
        seed += " sessionStorage.setItem('lodestar-tour-seen', '1');"
    ctx.add_init_script(f"try {{ {seed} }} catch (e) {{}}")
    page = ctx.new_page()
    errors: list[str] = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    try:
        yield Studio(srv, state, page)
        assert errors == [], errors
    finally:
        ctx.close()
        socketserver.BaseServer.shutdown(srv)
        srv.server_close()
        thread.join(timeout=10)


def _state(page: Any) -> dict[str, Any]:
    return dict(page.evaluate("() => LSStudio.state()"))


def _load_example(page: Any, base: str, path: str = "/onepager") -> None:
    page.goto(base + path)
    page.click("main [data-ls-example]")
    page.wait_for_function("() => window.LSStudio && LSStudio.state().layout !== null")


def _key(page: Any, name: str) -> str:
    keys = [x["key"] for x in _state(page)["linkable"] if f"· {name} (" in x["label"]]
    assert len(keys) == 1, name
    return str(keys[0])


def _centre(page: Any, key: str) -> tuple[float, float]:
    """The screen centre of an item's bar or diamond on the slide."""
    box = page.evaluate(
        """(k) => { const g = document.querySelector('#lsSlide [data-key="' + k + '"] .lss-glyph');
          g.scrollIntoView({block: 'center'}); const r = g.getBoundingClientRect();
          return [r.x + r.width / 2, r.y + r.height / 2]; }""",
        key,
    )
    return float(box[0]), float(box[1])


def _act(page: Any, verb: str, fields: dict[str, Any]) -> str | None:
    """Run one studio call in the page (``LSStudio.act``) and wait for its answer."""
    return page.evaluate(  # type: ignore[no-any-return]
        "async ([v, f]) => { const s = await LSStudio.act(v, f); return s ? s.label : null; }",
        [verb, fields],
    )


def _list_file(tmp_path: Path) -> str:
    path = tmp_path / "Program list.xlsx"
    path.write_bytes(twin_xlsx(ROWS, omit_blank=True))
    return str(path)


# ── a whole session, one page load ────────────────────────────────────────────────────────────


def _session_of_edits(s: Studio, tmp_path: Path) -> int:
    """Upload → title → window → data date → link → undo → marking → Compare and back; the
    number of documents the page loaded after its first (counted from the browser's own
    ``load`` events — a document's ``performance`` entries cannot count it: each new document
    starts its own list at one; and a tab switch's ``pushState`` is not a load), plus one if the
    first document's marker is gone."""
    page = s.page
    page.goto(s.base + "/onepager")
    navigations = _watch_loads(page)
    page.set_input_files("#lsFile", _list_file(tmp_path))
    page.wait_for_function("() => LSStudio.state().layout !== null")
    # PAGE RE-HOMED (LODESTAR 2.8, item 12): the title, the date window and the link picker are
    # panes of the menu bar now — reached by Format ▸ Title…, Format ▸ Date window… and Edit ▸
    # Logic links… (was: filled in the side panel's "2 · Shape the slide" / "3 · Logic links")
    reveal(page, "#lsTitle")
    page.fill("#lsTitle", "Program review")
    page.press("#lsTitle", "Enter")
    page.wait_for_function("() => LSStudio.state().title === 'Program review'")
    reveal(page, "#lsWinFrom")
    page.fill("#lsWinFrom", "2027-01-01")
    page.fill("#lsWinTo", "2027-12-31")
    page.click("#lsWindowForm button[value=apply]")
    page.wait_for_function("() => (LSStudio.state().window || [])[1] === '2027-12-31'")
    page.fill("#lsToday", "2027-03-01")
    page.wait_for_function("() => LSStudio.state().dataDate === '2027-03-01'")
    keys = {x["label"]: x["key"] for x in _state(page)["linkable"]}
    reveal(page, "#lsFrom")
    page.select_option("#lsFrom", keys["Alpha · Design Review (1/15/27)"])
    page.select_option("#lsTo", keys["Alpha · Build (2/1/27 to 4/15/27)"])
    page.click("#lsAddLink")
    page.wait_for_function("() => LSStudio.state().links.length === 1")
    page.click("#lsUndo")
    page.wait_for_function("() => LSStudio.state().links.length === 0")
    page.click("#lsMarking")
    page.wait_for_function("() => LSStudio.state().marking.cls === 'unclassified'")
    page.click("header a[data-ls-tab=compare]")
    page.wait_for_function("() => LSStudio.state().page === 'compare'")
    page.click("header a[data-ls-tab=timeline]")
    page.wait_for_function("() => LSStudio.state().page === 'timeline'")
    return _loads(page, navigations)


def _watch_loads(page: Any) -> list[str]:
    """Start counting the documents ``page`` loads from now on, and mark this one."""
    loads: list[str] = []
    page.on("load", lambda p: loads.append(p.url))
    page.evaluate("() => { window.lsSameDocument = true; }")
    return loads


def _loads(page: Any, loads: list[str]) -> int:
    """How many documents loaded since :func:`_watch_loads` — at least one if its mark is gone."""
    gone = not page.evaluate("() => window.lsSameDocument === true")
    return max(len(loads), int(gone))


def test_a_whole_session_of_edits_is_one_page_load(browser: Any, tmp_path: Path) -> None:
    """Every change above is a studio call: ONE navigation for the whole session; the server
    holds every change, the log names each, and the bars follow the marking at once."""
    with _studio(browser) as s:
        assert _session_of_edits(s, tmp_path) == 0  # not one new document
        assert s.page.url.endswith("/onepager")
        bars = s.page.eval_on_selector_all(".cui-banner", "ns => ns.map(n => n.textContent.trim())")
        assert bars == [UNCLASSIFIED_MARKING] * 2
        assert s.state.onepager_title == "Program review" and s.state.unclassified is True
        assert s.state.onepager_today == dt.date(2027, 3, 1) and s.state.onepager_links == ()
        assert [st.label for st in reversed(s.state.history.past)] == [
            "Marking switched to Unclassified",
            "Data date 2027-03-01",
            "Date window 2027-01-01 → 2027-12-31",
            "Slide title changed",
            "List loaded: Program list.xlsx",
        ]


def test_mutation_a_studio_that_lets_forms_post_navigates(browser: Any, tmp_path: Path) -> None:
    """MUTATION: the studio's script with no studio actions (every form posts as it is) — the
    title edit alone now loads a new document, and the same count sees it."""
    patch = {
        "lodestar_studio.js": (
            # the anchor MOVED BY NAME (LODESTAR 2.7, item 9): the studio's actions gained
            # ``parts`` (remove a schedule from a Timeline of several)
            # MOVED BY NAME again (LODESTAR 2.8, item 11): ``colours`` (the swimlane colours)
            # and again (item 8): ``manual`` (the items added by hand)
            # and again (LODESTAR 2.8.1): ``push`` (Compare's "Pushed by / Why" switch), and
            # ``grounds`` (a swimlane's background, its own form: R-A192-14)
            "var API = { title: 1, window: 1, today: 1, clear: 1, links: 1, swap: 1, "
            "example: 1, risks: 1, mapping: 1, target: 1, slack: 1, parts: 1, colours: 1, "
            # lead note: and (LODESTAR 2.10) ``timescale`` (the rows of a slide's timeline)
            "grounds: 1, manual: 1, push: 1, timescale: 1, percent: 1 };",
            "var API = {};",
        )
    }
    with _studio(browser, patch=patch) as s:
        page = s.page
        page.goto(s.base + "/onepager")
        page.set_input_files("#lsFile", _list_file(tmp_path))
        page.wait_for_function("() => LSStudio.state().layout !== null")
        loads = _watch_loads(page)
        reveal(page, "#lsTitle")  # PAGE RE-HOMED (item 12): Format ▸ Title… (was: the rail's)
        with page.expect_navigation():
            page.fill("#lsTitle", "Program review")
            page.press("#lsTitle", "Enter")
        page.wait_for_load_state()
        assert _loads(page, loads) >= 1
        assert s.state.onepager_title == "Program review"


# ── linking: click-pick, then Add; drag one item onto another ────────────────────────────────


def test_click_pick_two_items_then_add_draws_the_link(browser: Any) -> None:
    with _studio(browser, height=1400) as s:
        page = s.page
        _load_example(page, s.base)
        a, c = _key(page, ITEM_A), _key(page, ITEM_C)
        assert page.is_disabled("#lsAddLink")
        page.mouse.click(*_centre(page, a))
        assert page.input_value("#lsFrom") == a and page.input_value("#lsTo") == ""
        assert "now pick the successor" in page.text_content("#lsHintText")
        page.mouse.click(*_centre(page, c))
        assert page.input_value("#lsTo") == c
        rings = page.eval_on_selector_all(
            "#lsSlide .lss-ring-tag",
            "ns => ns.map(n => n.getAttribute('class') + ':' + n.textContent)",
        )
        assert rings == ["lss-ring-tag is-from:FROM", "lss-ring-tag is-to:TO"], rings
        hint = page.text_content("#lsHintText")
        assert hint.startswith("From ") and hint.endswith(
            "choose the type and press Add logic link."
        )
        # PAGE RE-HOMED (item 12): the type and Add are in Edit ▸ Logic links… — opened AFTER
        # the two picks on the slide, which filled its From / To while it was shut (was: the
        # rail's "3 · Logic links", always shown)
        reveal(page, "#lsKind")
        assert page.input_value("#lsFrom") == a and page.input_value("#lsTo") == c
        page.click("#lsKind label:has-text('SS')")
        page.click("#lsAddLink")
        page.wait_for_function("() => LSStudio.state().links.length === 1")
        links = [(x["pred"], x["succ"], x["kind"], x["drawn"]) for x in _state(page)["links"]]
        assert links == [(a, c, "SS", True)]
        assert page.input_value("#lsFrom") == "" and page.locator("#lsSlide .lss-ring").count() == 0
        assert page.locator("#lsSlide .lss-shaft").count() == 1


def _drag(page: Any, a: str, b: str) -> dict[str, Any]:
    """Press on ``a``, drag in steps onto ``b`` and release; what the lead showed mid-drag."""
    x0, y0 = _centre(page, a)
    x1, y1 = _centre(page, b)
    page.mouse.move(x0, y0)
    page.mouse.down()
    page.mouse.move(x0 + 12, y0 + 4, steps=4)
    page.mouse.move(x1, y1, steps=12)
    mid = page.evaluate(
        """() => ({lead: document.querySelectorAll('#lsSlide .lss-drag line').length,
                   text: (document.querySelector('#lsSlide .lss-drag text') || {}).textContent})"""
    )
    page.mouse.up()
    return dict(mid)


#: The screen centre of the slide's first START date (LODESTAR 2.4) and the item it belongs to.
_FIRST_START = """() => { const t = document.querySelector('#lsSlide text.lss-start-date');
  t.scrollIntoView({block: 'center'}); const r = t.getBoundingClientRect();
  return [r.x + r.width / 2, r.y + r.height / 2, t.closest('[data-key]').getAttribute('data-key')];
}"""


@pytest.mark.parametrize("mutant", [False, True], ids=["as-built", "mutation-extent-without-dates"])
def test_a_click_on_a_bars_date_picks_its_item(browser: Any, mutant: bool) -> None:
    """A bar's date runs are its own (LODESTAR 2.4): the item's hit area reaches them, so a click
    on a start date picks the item as a click on its bar does. MUTATION: the extent without the
    runs — the same click picks nothing."""
    patch = None
    if mutant:
        patch = {
            "lodestar_slide.js": (
                "RUNS.forEach(function (r) { var d = runSpan(p, r[0]);"
                " if (d) xs.push(d[0], d[1]); });",
                "",
            )
        }
    with _studio(browser, height=1400, patch=patch) as s:
        _load_example(s.page, s.base)
        x, y, key = s.page.evaluate(_FIRST_START)
        s.page.mouse.click(x, y)
        picked = s.page.input_value("#lsFrom")
    assert (picked == key) is not mutant, (picked, key)


def test_dragging_one_item_onto_another_adds_the_link(browser: Any) -> None:
    """A tall viewport, so the drop target is on screen (a 900-px one put it off-screen)."""
    with _studio(browser, height=1600) as s:
        page = s.page
        _load_example(page, s.base)
        a, b = _key(page, ITEM_A), _key(page, ITEM_B)
        mid = _drag(page, a, b)
        assert mid == {"lead": 1, "text": "release to link (FS)"}, mid
        page.wait_for_function("() => LSStudio.state().links.length === 1")
        assert [(x["pred"], x["succ"], x["kind"]) for x in _state(page)["links"]] == [(a, b, "FS")]
        assert page.locator("#lsSlide .lss-drag line").count() == 0  # the lead is gone
        assert _state(page)["history"][0] == f"Add link {ITEM_A} → {ITEM_B} (FS)"


def test_mutation_a_drop_that_adds_nothing_is_named(browser: Any) -> None:
    """MUTATION: the studio's script with the drop's add removed — the same drag leaves no link."""
    patch = {"lodestar_studio.js": ("if (d.over && d.target) addLink(", "if (false) addLink(")}
    with _studio(browser, height=1600, patch=patch) as s:
        page = s.page
        _load_example(page, s.base)
        _drag(page, _key(page, ITEM_A), _key(page, ITEM_B))
        page.wait_for_timeout(400)  # time for a call that should never be made
        assert _state(page)["links"] == [] and s.state.onepager_links == ()


# ── the keyboard: undo / redo, the palette ────────────────────────────────────────────────────


def test_ctrl_z_undoes_and_ctrl_shift_z_redoes_but_never_while_typing(browser: Any) -> None:
    with _studio(browser) as s:
        page = s.page
        _load_example(page, s.base)
        _act(
            page, "links", {"action": "add", "pred": _key(page, ITEM_A), "succ": _key(page, ITEM_C)}
        )
        reveal(page, "#lsTitle")  # PAGE RE-HOMED (item 12): Format ▸ Title… (was: the rail's)
        page.focus("#lsTitle")
        assert page.evaluate("document.activeElement.id") == "lsTitle"
        page.keyboard.press("Control+z")  # the field's own undo, never the studio's
        page.wait_for_timeout(300)
        assert len(_state(page)["links"]) == 1
        close_panes(page)  # the pane lies over the slide's head (item 12)
        page.click("#lsPanel h1")  # off the field
        page.keyboard.press("Control+z")
        page.wait_for_function("() => LSStudio.state().links.length === 0")
        assert _state(page)["canRedo"] is True
        page.keyboard.press("Control+Shift+z")
        page.wait_for_function("() => LSStudio.state().links.length === 1")
        assert s.state.onepager_links != ()


def test_the_command_palette_filters_runs_the_first_match_and_closes(browser: Any) -> None:
    with _studio(browser) as s:
        page = s.page
        page.goto(s.base + "/onepager")
        page.keyboard.press("Control+k")
        page.wait_for_selector("#lsPalette:not([hidden])")
        page.wait_for_function("() => document.activeElement.id === 'lsPaletteQ'")
        everything = page.locator("#lsPalette .ls-palette-item").count()
        page.keyboard.type("example list")
        labels = page.eval_on_selector_all(
            "#lsPalette .ls-palette-item span:first-child", "ns => ns.map(n => n.textContent)"
        )
        assert 0 < len(labels) < everything and labels[0] == "Load the example list", labels
        assert all("example" in x.lower() for x in labels), labels
        page.keyboard.press("Enter")
        page.wait_for_function("() => LSStudio.state().layout !== null")
        assert page.is_hidden("#lsPalette") and s.state.onepager is not None
        page.keyboard.press("Control+k")
        page.wait_for_function("() => document.activeElement.id === 'lsPaletteQ'")
        page.keyboard.type("zzz no such command")
        assert page.text_content("#lsPaletteList") == "No command matches."
        page.keyboard.press("Escape")
        assert page.is_hidden("#lsPalette")


# ── the guided tour ──────────────────────────────────────────────────────────────────────────


def _tour(page: Any) -> tuple[str, str, str, bool]:
    return (
        page.text_content("#lsTourStep") or "",
        page.text_content("#lsTourTitle") or "",
        page.text_content("#lsTourNext") or "",
        page.is_disabled("[data-ls-tour-back]"),
    )


def test_the_tour_starts_once_after_the_first_list_and_steps(browser: Any) -> None:
    with _studio(browser, tour_seen=False) as s:
        page = s.page
        _load_example(page, s.base)
        page.wait_for_selector("#lsTour:not([hidden])", timeout=5000)
        assert _tour(page) == ("STEP 2 OF 7", "Name the slide", "Next", False)
        page.click("[data-ls-tour-next]")
        assert _tour(page)[:2] == ("STEP 3 OF 7", "Set the data date")
        page.click("[data-ls-tour-back]")
        page.click("[data-ls-tour-back]")
        assert _tour(page) == ("STEP 1 OF 7", "Start with your list", "Next", True)
        for _ in range(6):
            page.click("[data-ls-tour-next]")
        assert _tour(page) == ("STEP 7 OF 7", "Mark it right", "Finish", False)
        page.click("[data-ls-tour-next]")  # Finish
        assert page.is_hidden("#lsTour")
        # PAGE RE-HOMED (item 12): Help ▸ Tour (was: the header's Tour button)
        reveal(page, "[data-ls-tour]")
        page.click("[data-ls-tour]")  # Help ▸ Tour starts it at step 1
        assert _tour(page)[0] == "STEP 1 OF 7"
        page.keyboard.press("Escape")
        assert page.is_hidden("#lsTour")
        # a second list load, by File ▸ Load the example list (PAGE RE-HOMED, item 12 — was the
        # rail's example button, which is gone once a list is drawn): never by itself again
        steps = len(s.state.history.past)
        reveal(page, "#lsMenuFile form[action='/onepager/example'] button")
        page.click("#lsMenuFile form[action='/onepager/example'] button")
        page.wait_for_function(f"() => LSStudio.state().history.length === {steps + 1}")
        page.wait_for_timeout(1200)  # past the 650-ms start the first load had
        assert page.is_hidden("#lsTour")


# ── the scrubber ─────────────────────────────────────────────────────────────────────────────


def test_the_scrubber_moves_the_red_line_and_commits_once_on_release(browser: Any) -> None:
    """A pointer drag: the red line and the date box follow the slider while it moves, nothing
    is committed until the release, and the release commits ONE step at the date shown."""
    with _studio(browser) as s:
        page = s.page
        _load_example(page, s.base)
        page.locator("#lsScrub").scroll_into_view_if_needed()
        line = "() => document.querySelector('#lsSlide .lss-dd line').getAttribute('x1')"
        x_before, steps_before = page.evaluate(line), len(s.state.history.past)
        box = page.locator("#lsScrubRange").bounding_box()
        value, span = (int(page.get_attribute("#lsScrubRange", a) or 0) for a in ("value", "max"))
        y = box["y"] + box["height"] / 2
        x = box["x"] + 8 + (box["width"] - 16) * value / span  # the thumb
        page.mouse.move(x, y)
        page.mouse.down()
        page.mouse.move(x + 120, y, steps=10)
        dragged = page.evaluate(line)
        shown = page.input_value("#lsToday")
        assert dragged != x_before and shown != TODAY.isoformat()
        assert len(s.state.history.past) == steps_before  # nothing committed while dragging
        page.mouse.up()
        page.wait_for_function(f"() => LSStudio.state().history.length === {steps_before + 1}")
        assert _state(page)["history"][0] == f"Data date {shown}"
        assert s.state.onepager_today == dt.date.fromisoformat(shown)


def _keyboard_scrub(s: Studio, *, then: str, keys: int = 12) -> tuple[dt.date, int, str]:
    """Focus the slider, press ArrowRight ``keys`` times, then either wait past the 700-ms
    gathering (``then="wait"``) or Tab away inside it (``then="tab"``). Returns ``(the data date
    the SERVER holds, the new log steps, the date the page shows)`` — once the page is quiet."""
    page = s.page
    _load_example(page, s.base)
    steps = len(s.state.history.past)
    page.focus("#lsScrubRange")
    for _ in range(keys):
        page.keyboard.press("ArrowRight")
    if then == "tab":
        page.keyboard.press("Tab")
    page.wait_for_function(
        f"() => LSStudio.state().history.length > {steps} && !LSStudio.view.busy"
        " && LSStudio.view.pendingToday === null",
        timeout=10_000,
    )
    page.wait_for_timeout(900)  # past a second (wrong) commit the old script would have made
    assert s.state.onepager_today is not None
    return s.state.onepager_today, len(s.state.history.past) - steps, _state(page)["dataDate"]


@pytest.mark.parametrize("then", ["wait", "tab"])
def test_keyboard_nudges_of_the_scrubber_commit_once(browser: Any, then: str) -> None:
    """Twelve ArrowRight presses move the data date twelve days — ONE step in the log, the page
    and the server agreeing — whether the operator waits or Tabs away at once (the lead's fix,
    2026-10-01: the old script committed a step per key and lost the keys pressed while a call was
    in flight: +2 / +5 / +3 days, 2 / 5 / 3 steps, measured)."""
    with _studio(browser) as s:
        got, steps, shown = _keyboard_scrub(s, then=then)
    assert (got, steps, shown) == (TODAY + dt.timedelta(days=12), 1, got.isoformat())


def test_mutation_a_scrubber_that_commits_every_key_is_named(browser: Any) -> None:
    """MUTATION: the keyboard's gathering removed (every nudge commits at once) — the same
    measurement sees more than one step, or a date short of twelve days."""
    patch = {"lodestar_studio.js": ("commitTimer = setTimeout(flushScrub, 700);", "flushScrub();")}
    with _studio(browser, patch=patch) as s:
        got, steps, _shown = _keyboard_scrub(s, then="wait")
    assert (got, steps) != (TODAY + dt.timedelta(days=12), 1), (got, steps)


def _slow_titles(monkeypatch: pytest.MonkeyPatch) -> None:
    """The server answers a studio title call 0.8 s late — the delay is the SERVER's (its body
    read, before the session lock), so the browser really has a call in flight meanwhile. (A
    Playwright route that sleeps would block the test's own thread instead, and the two calls
    would never overlap.)"""
    real = server_mod._Handler._json_body

    def late(self: Any, **kw: Any) -> dict[str, Any]:
        if self.path == "/api/title":
            time.sleep(0.8)
        return real(self, **kw)  # type: ignore[no-any-return]

    monkeypatch.setattr(server_mod._Handler, "_json_body", late)


def _scrub_during_a_slow_title(s: Studio) -> int:
    """Commit a title (answered late), then nudge the slider three days and Tab away while that
    call is still in flight; wait until the page is quiet. The log steps added."""
    page = s.page
    _load_example(page, s.base)
    steps = len(s.state.history.past)
    reveal(page, "#lsTitle")  # PAGE RE-HOMED (item 12): Format ▸ Title… (was: the rail's)
    page.fill("#lsTitle", "Late title")
    page.press("#lsTitle", "Enter")  # the title call is in flight from here …
    assert page.evaluate("() => LSStudio.view.busy") is True
    page.focus("#lsScrubRange")
    for _ in range(3):
        page.keyboard.press("ArrowRight")
    page.keyboard.press("Tab")  # … and the data date is committed while it still is
    assert page.evaluate("() => LSStudio.view.busy") is True, "the two calls did not overlap"
    page.wait_for_function("() => LSStudio.state().title === 'Late title'", timeout=10_000)
    page.wait_for_function(
        "() => !LSStudio.view.busy && LSStudio.view.pendingToday === null", timeout=10_000
    )
    page.wait_for_timeout(300)
    return len(s.state.history.past) - steps


def test_a_data_date_committed_while_a_call_is_in_flight_is_never_dropped(
    browser: Any, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A title change still on its way when the slider is nudged and left: the data date waits
    its turn and lands after it — both changes, two steps, in that order."""
    _slow_titles(monkeypatch)
    with _studio(browser) as s:
        assert _scrub_during_a_slow_title(s) == 2
        assert s.state.onepager_title == "Late title"
        assert s.state.onepager_today == TODAY + dt.timedelta(days=3)
        assert [x.label for x in s.state.history.past[-2:]] == [
            "Slide title changed",
            f"Data date {(TODAY + dt.timedelta(days=3)).isoformat()}",
        ]
        assert _state(s.page)["dataDate"] == (TODAY + dt.timedelta(days=3)).isoformat()


def test_mutation_a_commit_dropped_while_busy_is_named(
    browser: Any, monkeypatch: pytest.MonkeyPatch
) -> None:
    """MUTATION: the waiting commit thrown away instead of kept — the same run lands the title
    alone, and the data date never."""
    _slow_titles(monkeypatch)
    patch = {
        "lodestar_studio.js": (
            "if (view.busy) { view.pendingToday = iso; return; }",
            "if (view.busy) return;",
        )
    }
    with _studio(browser, patch=patch) as s:
        assert _scrub_during_a_slow_title(s) == 1
        assert s.state.onepager_title == "Late title" and s.state.onepager_today is None


# ── the DATA drawer, the completion check, files dropped on the page ───────────────────────


def test_the_data_drawer_opens_shows_the_rows_and_survives_a_change(browser: Any) -> None:
    """v1's ▦ DATA: the panel's DATA button shows the parsed rows (pressed), keeps them open
    across a change (the region the script swaps in is re-rendered), and hides them again."""
    with _studio(browser) as s:
        page = s.page
        _load_example(page, s.base)
        assert page.is_hidden("#lsData")
        page.click("[data-ls-data]")
        assert page.is_visible("#lsData")
        assert page.get_attribute("[data-ls-data]", "aria-pressed") == "true"
        assert page.locator("#lsData tbody tr").count() == 6
        _act(page, "title", {"title": "Still open"})
        assert page.is_visible("#lsData") and page.locator("#lsData tbody tr").count() == 6
        page.click("[data-ls-data]")
        assert page.is_hidden("#lsData")
        assert page.get_attribute("[data-ls-data]", "aria-pressed") == "false"


_DROP = """async ([b64, name, selector]) => {
  const bytes = Uint8Array.from(atob(b64), c => c.charCodeAt(0));
  const file = new File([bytes], name, {type: 'application/octet-stream'});
  const data = new DataTransfer();
  data.items.add(file);
  const target = document.querySelector(selector);
  target.dispatchEvent(new DragEvent('drop',
    {dataTransfer: data, bubbles: true, cancelable: true}));
}"""


def _drop(page: Any, rows: Any, name: str, selector: str) -> None:
    """Drop ``rows`` as a workbook called ``name`` onto ``selector`` (a real DataTransfer)."""
    import base64

    data = base64.b64encode(twin_xlsx(rows, omit_blank=True)).decode("ascii")
    page.evaluate(_DROP, [data, name, selector])


def test_a_list_dropped_anywhere_on_the_timeline_loads(browser: Any) -> None:
    with _studio(browser) as s:
        page = s.page
        page.goto(s.base + "/onepager")
        _drop(page, ROWS, "Dropped list.xlsx", "#lsMain")
        page.wait_for_function("() => LSStudio.state().layout !== null")
        assert s.state.onepager is not None and s.state.onepager.source == "Dropped list.xlsx"


def test_compare_never_guesses_which_list_a_drop_is(browser: Any) -> None:
    """Dropped beside the slots, the workbook is refused by name — the page never guesses PRIOR
    or CURRENT — and nothing is sent; dropped ON a slot, it loads into that slot."""
    with _studio(browser) as s:
        page = s.page
        page.goto(s.base + "/onepager-compare")
        sent: list[str] = []
        page.on("request", lambda r: sent.append(r.url) if r.method == "POST" else None)
        _drop(page, ROWS, "Which one.xlsx", "#lsMain")
        page.wait_for_selector("#lsDropHint:not([hidden])")
        assert "never guesses" in (page.text_content("#lsDropHint") or "")
        page.wait_for_timeout(300)
        assert sent == [] and s.state.onepager_prior is None and s.state.onepager_current is None
        _drop(page, ROWS, "Prior list.xlsx", "#lsSlotPrior")
        page.wait_for_function("() => LSStudio.state().loaded.prior === true")
        assert s.state.onepager_prior is not None and s.state.onepager_current is None
        assert s.state.onepager_prior.source == "Prior list.xlsx"


# ── full screen, a demo ──────────────────────────────────────────────────────────────────────


def test_full_screen_opens_and_closes(browser: Any) -> None:
    with _studio(browser) as s:
        page = s.page
        _load_example(page, s.base)
        page.click("[data-ls-full]")
        page.wait_for_selector("#lsFull:not([hidden])")
        assert page.locator("#lsFullBox svg").count() == 1
        page.keyboard.press("Escape")
        assert page.is_hidden("#lsFull")
        page.click("[data-ls-full]")
        page.mouse.click(4, 450)  # the backdrop, beside the slide
        assert page.is_hidden("#lsFull")


@pytest.mark.parametrize("path,demo", [("/onepager", "links"), ("/onepager-compare", "compare")])
def test_a_show_me_demo_runs_and_changes_neither_the_session_nor_its_log(
    browser: Any, path: str, demo: str
) -> None:
    """The links demo on a loaded Timeline, the compare demo on an EMPTY Compare (shown on the
    example pair, never loaded): the caption shows, the demo rings an item, and afterwards the
    session's content and log are what they were."""
    with _studio(browser) as s:
        page = s.page
        if demo == "links":
            _load_example(page, s.base, path)
        else:
            page.goto(s.base + path)
        before = (s.state.onepager_links, s.state.onepager_prior, len(s.state.history.past))
        # PAGE RE-HOMED (item 12): on a loaded page the "Show me" demos are Help ▸ Show me
        # entries (was: the rail's) — the empty page's own demo buttons are still in its main
        where = "#lsMenuHelp " if demo == "links" else ""
        reveal(page, f"{where}[data-ls-demo={demo}]")
        page.click(f"{where}[data-ls-demo={demo}]")
        page.wait_for_selector("#lsDemoNote:not([hidden])")
        page.wait_for_selector("#lsSlide .lss-ring.is-demo", timeout=8000)
        assert page.text_content("#lsDemoText")
        page.wait_for_selector("#lsDemoNote", state="hidden", timeout=15000)
        after = (s.state.onepager_links, s.state.onepager_prior, len(s.state.history.past))
        assert after == before
        if demo == "compare":  # an empty page: the demo loaded nothing, logged nothing
            assert _state(page)["history"] == [] and _state(page)["layout"] is None


# ── print: the slide alone, one sheet ────────────────────────────────────────────────────────

_PRINT_PROBE = r"""() => {
  const visible = (el) => getComputedStyle(el).visibility === 'visible'
    && getComputedStyle(el).display !== 'none' && el.getClientRects().length > 0;
  const zone = document.querySelector('.ls-print-zone');
  const marks = [...zone.querySelectorAll('.ls-print-mark')];
  const stray = [];
  const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  while (walker.nextNode()) {
    const el = walker.currentNode.parentElement;
    if (!walker.currentNode.textContent.trim() || !el || zone.contains(el)) continue;
    if (visible(el)) stray.push(el.tagName + '.' + el.className + ': '
      + walker.currentNode.textContent.trim().slice(0, 30));
  }
  return {marks: marks.map(m => [visible(m), m.textContent.trim()]),
          ground: getComputedStyle(zone).backgroundColor,
          credit: [...document.querySelectorAll('a[href^="mailto:"]')].filter(visible).length,
          slide: visible(zone.querySelector('svg')), stray: stray.slice(0, 5)};
}"""


def _pdf_pages(page: Any, fmt: str) -> int:
    pdf = page.pdf(landscape=True, format=fmt, print_background=True, prefer_css_page_size=True)
    return len(re.findall(rb"/Type\s*/Page[^s]", pdf))


#: The WCAG contrast of an element's TEXT AS IT REACHES A WHITE SHEET (a script fragment the
#: print readers share, here and in ``test_lodestar_progress_page.py``): the colour the text is
#: FILLED with (``-webkit-text-fill-color`` wins over ``color``), its alpha times every
#: ``opacity`` from the element up to the root, laid over white — and only then the ratio. A
#: transparent ink, or a line faded to nothing, reads 1 : 1 here; read from the first three
#: numbers of ``color`` alone (as these readers did at first) it read 21 : 1.
_INK_JS = r"""const ink = (n) => {
  const cs = getComputedStyle(n);
  const c = (cs.webkitTextFillColor || cs.color).match(/[\d.]+/g).map(Number);
  let a = c.length > 3 ? c[3] : 1;
  for (let e = n; e; e = e.parentElement) a *= parseFloat(getComputedStyle(e).opacity);
  const lin = (v) => { v = (a * v + (1 - a) * 255) / 255;
    return v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4); };
  return 1.05 / (0.2126 * lin(c[0]) + 0.7152 * lin(c[1]) + 0.0722 * lin(c[2]) + 0.05);
};
// a line is PLACED when its box lies inside its sheet (all four sides), under the slide and over
// the second strip
const placed = (n, sheet) => {
  const slide = sheet.querySelector('#lsSlide') || sheet.querySelector('.ls-print-host');
  const strips = sheet.querySelectorAll('.ls-print-mark');
  if (!slide || strips.length !== 2) return false;
  const r = n.getBoundingClientRect(), s = sheet.getBoundingClientRect();
  return r.left >= s.left - 1 && r.right <= s.right + 1 && r.width > 0
    && r.top >= s.top - 1 && r.bottom <= s.bottom + 1
    && r.top >= slide.getBoundingClientRect().bottom - 1
    && r.bottom <= strips[1].getBoundingClientRect().top + 1;
};
"""

#: The print's SOURCE LINES as laid out UNDER PRINT MEDIA (stage D2e, LEAD-RULINGS-A178 R-43), per
#: printed sheet — a deck's ``.ls-print-page`` sheets, else the one slide's print zone: where the
#: line sits among the sheet's laid-out children, its text, whether it is SEEN (a box of some
#: height, displayed, visible), whether that box is PLACED inside its sheet between the slide and
#: the second strip, how many elements it holds (a line is text) and its ink against the white
#: sheet (the WCAG contrast ratio of :data:`_INK_JS`).
_PRINT_SOURCE = (
    r"""() => {
"""
    + _INK_JS
    + r"""
  const deck = [...document.querySelectorAll('#lsPrintPages .ls-print-page')];
  const sheets = deck.length ? deck : [...document.querySelectorAll('.ls-print-zone')];
  return sheets.map(p => ({
    kids: [...p.children].filter(c => getComputedStyle(c).display !== 'none')
      .map(c => c.id === 'lsSlide' || c.classList.contains('ls-print-host') ? 'slide'
        : c.classList.contains('ls-print-source') ? 'source'
        : c.classList.contains('ls-print-mark') ? 'mark' : c.className),
    lines: [...p.querySelectorAll('.ls-print-source')].map(n => ({text: n.textContent,
      seen: getComputedStyle(n).visibility === 'visible' && getComputedStyle(n).display !== 'none'
        && n.getBoundingClientRect().height > 0,
      placed: placed(n, p), elements: n.childElementCount, contrast: ink(n)}))}));
}"""
)


def _png_rows(png: bytes) -> tuple[int, int, list[bytearray]]:
    """A screenshot's pixel rows, std-lib only (Chromium writes 8-bit RGB or RGBA, not
    interlaced): ``(width, bytes a pixel, the rows top to bottom)``, the five PNG filters undone."""
    assert png[:8] == b"\x89PNG\r\n\x1a\n"
    pos, width, height, colour, idat = 8, 0, 0, 6, b""
    while pos < len(png):
        (size,) = struct.unpack(">I", png[pos : pos + 4])
        kind, body = png[pos + 4 : pos + 8], png[pos + 8 : pos + 8 + size]
        if kind == b"IHDR":
            width, height, depth, colour = struct.unpack(">IIBB", body[:10])
            assert depth == 8 and colour in (2, 6) and body[12] == 0, (depth, colour, body[12])
        elif kind == b"IDAT":
            idat += body
        pos += 12 + size
    step = 4 if colour == 6 else 3
    raw, stride = zlib.decompress(idat), width * step
    before, at, rows = bytearray(stride), 0, []
    for _ in range(height):
        kind_of, row = raw[at], bytearray(raw[at + 1 : at + 1 + stride])
        at += 1 + stride
        for i in range(stride):
            left = row[i - step] if i >= step else 0
            up = before[i]
            corner = before[i - step] if i >= step else 0
            if kind_of == 1:
                row[i] = (row[i] + left) & 255
            elif kind_of == 2:
                row[i] = (row[i] + up) & 255
            elif kind_of == 3:
                row[i] = (row[i] + ((left + up) >> 1)) & 255
            elif kind_of == 4:
                p = left + up - corner
                pl, pu, pc = abs(p - left), abs(p - up), abs(p - corner)
                near = left if pl <= pu and pl <= pc else up if pu <= pc else corner
                row[i] = (row[i] + near) & 255
        before = row
        rows.append(row)
    return width, step, rows


def _png_ink(png: bytes, ring: int = 0) -> tuple[int, int, int]:
    """``(dark, white, all)`` pixels of a screenshot, its outermost ``ring`` pixels left out: a
    pixel is DARK under half luminance (Rec. 601) and WHITE when every channel is at least 250.
    What a box really shows — no computed style is trusted."""
    width, step, rows = _png_rows(png)
    dark = white = 0
    for row in rows[ring : len(rows) - ring]:
        for i in range(ring * step, (width - ring) * step, step):
            r, g, b = row[i], row[i + 1], row[i + 2]
            dark += 299 * r + 587 * g + 114 * b < 128_000
            white += min(r, g, b) >= 250
    return dark, white, max(0, width - 2 * ring) * max(0, len(rows) - 2 * ring)


def _blank_cells(png: bytes, cells: list[list[Any]], ring: int = 1) -> str:
    """The characters of a line that show NO INK where they stand: ``cells`` are each
    character's own box in the screenshot's pixels (``[left, top, right, bottom, character]``,
    already rounded inward), and a character is blank when no pixel of its cell — the shot's
    outermost ``ring`` left out, as in :func:`_png_ink` — is anything but white (a channel under
    250). A character clipped away, pushed out of the box or painted over in white is blank."""
    width, step, rows = _png_rows(png)
    blank = []
    for left, top, right, bottom, character in cells:
        inked = any(
            min(rows[y][x * step : x * step + 3]) < 250
            for y in range(max(ring, top), min(len(rows) - ring, bottom))
            for x in range(max(ring, left), min(width - ring, right))
        )
        if not inked:
            blank.append(character)
    return "".join(blank)


#: ONE source line as it is laid out under the media the caller has set (print), sheet and line
#: counted from 0 — what tells a line that is WHOLE on its sheet from one that is CUT: the fonts
#: loaded first; its ``scroll`` sizes beside its client sizes (text wider or taller than the box
#: that shows it is clipped, or spills out of it); the ``rows`` of type it is set in (the distinct
#: tops of its characters' own boxes), one line of ``type`` (a character box's height) and its
#: box's ``height`` and vertical ``pad``; the width the text ``natural``ly takes on ONE line in
#: the line's own font, beside the box's ``inner`` width; and each character's own cell in the
#: pixels of the line's screenshot (rounded INWARD — a cell rounded outward takes in the
#: neighbouring row's ink; the shot starts at the floor of the box's place in the document).
_LINE_CELLS = r"""async ([sheet, line]) => {
  const deck = [...document.querySelectorAll('#lsPrintPages .ls-print-page')];
  const p = (deck.length ? deck : [...document.querySelectorAll('.ls-print-zone')])[sheet];
  const n = p.querySelectorAll('.ls-print-source')[line];
  n.getBoundingClientRect();
  await document.fonts.ready;
  const cs = getComputedStyle(n), r = n.getBoundingClientRect();
  const fx = (r.left + scrollX) - Math.floor(r.left + scrollX);
  const fy = (r.top + scrollY) - Math.floor(r.top + scrollY);
  const pen = document.createElement('canvas').getContext('2d');
  pen.font = cs.font;
  const cells = [], tops = new Set();
  let type = 0;
  const walk = document.createTreeWalker(n, NodeFilter.SHOW_TEXT);
  while (walk.nextNode()) {
    const t = walk.currentNode;
    for (let i = 0; i < t.data.length; i++) {
      if (!t.data[i].trim()) continue;
      const g = document.createRange();
      g.setStart(t, i);
      g.setEnd(t, i + 1);
      const c = g.getBoundingClientRect();
      type = Math.max(type, c.height);
      tops.add(Math.round(c.top - r.top));
      cells.push([Math.ceil(c.left - r.left + fx), Math.ceil(c.top - r.top + fy),
                  Math.floor(c.right - r.left + fx), Math.floor(c.bottom - r.top + fy), t.data[i]]);
    }
  }
  return {cells, rows: tops.size, type, height: r.height,
    pad: parseFloat(cs.paddingTop) + parseFloat(cs.paddingBottom),
    scroll: [n.scrollWidth, n.clientWidth, n.scrollHeight, n.clientHeight],
    natural: pen.measureText(n.textContent).width,
    inner: n.clientWidth - parseFloat(cs.paddingLeft) - parseFloat(cs.paddingRight)};
}"""


def _line_whole(page: Any, sheet: int, line: int = 0) -> dict[str, Any]:
    """ONE source line's own box as the browser lays it out AND paints it under the media the
    caller has set (print): sheet ``sheet`` (from 0) of the deck's sheets, else the print zone.
    :data:`_LINE_CELLS`' facts, plus ``ink`` — the ``(dark, white, all)`` pixels of the box — and
    ``blank`` — the characters that show no ink where they stand (:func:`_blank_cells`), both read
    from ONE screenshot of the box. The shot's outermost pixel ring is left out of both: a box at a
    fractional position is shot rounded OUTWARD, so that ring is its neighbours' as much as its
    own (measured: the last sheet of a three-sheet deck shows a full row of the marking strip
    under the line, 1440 dark pixels)."""
    facts = dict(page.evaluate(_LINE_CELLS, [sheet, line]))
    deck = page.locator("#lsPrintPages .ls-print-page")
    scope = (deck if deck.count() else page.locator(".ls-print-zone")).nth(sheet)
    shot = scope.locator(".ls-print-source").nth(line).screenshot(timeout=10_000)
    facts["ink"] = _png_ink(shot, ring=1)
    facts["blank"] = _blank_cells(shot, facts.pop("cells"))
    return facts


def _ink_problem(text: str, ink: tuple[int, int, int]) -> str | None:
    """What is wrong with a line's painted box: its text must put INK on the sheet — at least
    one dark pixel for every character that is not a space — on a ground that is mostly white."""
    dark, white, every = ink
    letters = len("".join(text.split()))
    if dark >= letters > 0 and 2 * white > every:
        return None
    return f"{dark} dark and {white} white of {every} pixels for {letters} characters"


def _whole_problem(whole: dict[str, Any]) -> str | None:
    """What is wrong with a line that must be WHOLE on its sheet (:func:`_line_whole`'s facts):
    its text may not be wider or taller than the box that shows it (a line kept on one line of
    type and clipped, a box held one line high), and every character must show ink where it
    stands (a box painted in part). That the box itself lies on its sheet is ``placed``'s."""
    wide, width, tall, height = whole["scroll"]
    if wide > width or tall > height:
        return f"the line is cut: {wide} x {tall} of text in a box of {width} x {height}"
    if whole["blank"]:
        lost = whole["blank"]
        return f"{len(lost)} of its characters show no ink where they stand: {lost[:16]!r}"
    return None


#: Where a printed line belongs (``placed`` in :data:`_INK_JS`), as both readers say it.
_PLACED = "inside its sheet between the slide and the strip"


def _source_problems(page: Any, line: str, sheets: int) -> list[str]:
    """What is wrong with the SOURCE LINE of the print the page has built — read under print
    media, which the caller has set: ``sheets`` sheets, each laid out strip / slide / line /
    strip with exactly ONE line, seen, placed inside its sheet between the slide and the second
    strip, its text ``line`` and nothing but text, in an ink that reads on the white sheet (WCAG
    AA, 4.5 : 1, the ink's alpha and every opacity counted) — that ink really PAINTED in the
    line's box, and the line WHOLE there: nothing of it clipped, every character showing ink
    where it stands."""
    got = page.evaluate(_PRINT_SOURCE)
    problems = [] if len(got) == sheets else [f"{len(got)} sheet(s), not {sheets}"]
    for n, sheet in enumerate(got, start=1):
        if sheet["kids"] != ["mark", "slide", "source", "mark"]:
            problems.append(f"sheet {n}: laid out as {sheet['kids']}")
        for j, found in enumerate(sheet["lines"]):
            if found["text"] != line:
                problems.append(f"sheet {n}: the line reads {found['text']!r}")
            if not found["seen"] or found["elements"] or found["contrast"] < 4.5:
                problems.append(f"sheet {n}: the line is not text seen in a dark ink: {found}")
            elif not found["placed"]:
                problems.append(f"sheet {n}: the line is not {_PLACED}")
            else:
                whole = _line_whole(page, n - 1, j)
                if painted := _ink_problem(found["text"], whole["ink"]):
                    problems.append(f"sheet {n}: the line's box shows {painted}")
                elif cut := _whole_problem(whole):
                    problems.append(f"sheet {n}: {cut}")
        if len(sheet["lines"]) != 1:
            problems.append(f"sheet {n}: {len(sheet['lines'])} source line(s)")
    return problems


#: PRINT-ONLY (R-32): what the page shows ON SCREEN of the print it has built — between
#: ``beforeprint`` and ``afterprint`` the page stays on screen behind the print dialog. Every
#: source line's computed ``display`` and how many boxes it has, and whether the print medium is
#: (still) matched: a read under an emulation left on would prove nothing of the screen.
_ON_SCREEN = """() => ({print: matchMedia('print').matches,
  lines: [...document.querySelectorAll('.ls-print-source')]
    .map(n => [getComputedStyle(n).display, n.getClientRects().length])})"""


def _screen_problems(page: Any, lines: int | None = None) -> list[str]:
    """What is wrong ON SCREEN with the source lines a fired print has built: under SCREEN media
    every one computes ``display: none`` and has no box (``lines`` of them, when given)."""
    got = page.evaluate(_ON_SCREEN)
    problems = ["read under print media, not the screen's"] if got["print"] else []
    if lines is not None and len(got["lines"]) != lines:
        problems.append(f"{len(got['lines'])} source line(s) built, not {lines}")
    for n, (display, boxes) in enumerate(got["lines"], start=1):
        if display != "none" or boxes:
            problems.append(f"line {n}: on screen as display {display} with {boxes} box(es)")
    return problems


#: The example list's and the example pair's SOURCE LINE on this file's clock (30 September 2026)
#: — six items; seven compared rows — and under the window 2027 (1 January to 31 December), BY
#: HAND from the example's dates: the list keeps Boots 1 (6/27/27), the Uncrewed Lander Campaign
#: (4/20 to 6/20/27), CDR (9/25/27) and MET Testing (12/1/26 to 4/30/27) and leaves off Boots 2
#: (3/28/28) and MET On-Dock (10/15/26): 4 of 6. The pair keeps those four and Crew Readiness
#: Review (removed; it was on 2/1/27) and leaves off the same two: 5 of 7.
_EXAMPLE_SOURCE = {
    "/onepager": (
        "Source: example-list.xlsx · 6 items · generated 2026-09-30 by LODESTAR",
        "Source: example-list.xlsx · 4 items · generated 2026-09-30 by LODESTAR",
    ),
    "/onepager-compare": (
        "Prior: example-prior.xlsx · Current: example-current.xlsx · 7 rows · moves in calendar "
        "days · generated 2026-09-30 by LODESTAR",
        "Prior: example-prior.xlsx · Current: example-current.xlsx · 5 rows · moves in calendar "
        "days · generated 2026-09-30 by LODESTAR",
    ),
}


def _the_one_sheet_is_marked_and_says(page: Any, line: str) -> None:
    """A print of ONE slide, fired the way ``page.pdf()`` and the browser's own print fire it
    (``beforeprint`` — twice here: the line is written ONCE) and read under print media: the
    slide alone, on white, between its two marking strips, with its ONE source line, ``line``;
    and after the print the line is gone from the page. The line is for the PRINT alone: while
    the print is built and the page is still on screen, it is not laid out there."""
    page.evaluate(
        "() => { dispatchEvent(new Event('beforeprint'));"
        " dispatchEvent(new Event('beforeprint')); }"
    )
    assert _screen_problems(page, 1) == []
    page.emulate_media(media="print")
    got = page.evaluate(_PRINT_PROBE)
    assert got["marks"] == [[True, CUI_MARKING], [True, CUI_MARKING]], got
    assert got["ground"] == "rgb(255, 255, 255)" and got["slide"], got
    assert got["credit"] == 0 and got["stray"] == [], got
    assert _source_problems(page, line, 1) == []
    page.emulate_media(media="null")
    page.evaluate("() => { dispatchEvent(new Event('afterprint')); }")
    assert page.evaluate("() => document.querySelectorAll('.ls-print-source').length") == 0


@pytest.mark.parametrize("path", ["/onepager", "/onepager-compare"])
def test_print_is_the_slide_alone_marked_on_white_on_one_sheet(browser: Any, path: str) -> None:
    """ONE slide prints alone, on white, on ONE sheet (Letter and A4), between its two marking
    strips. EXTENDED by stage D2e (LAW 1; R-43, R-50): the sheet also says the exports' SOURCE
    LINE — the state's ``source``, typed here — seen under print media, exactly once; the print
    is FIRED (before D2e this test only emulated the print medium, which fires no ``beforeprint``
    and builds nothing); and the page is entered three ways: by a studio call's answer, by the
    page's own boot block (a page of one slide never asks ``/api/state``), and after a change
    that moves the line (a window that leaves items off). Red on 7c0fed12: no source line."""
    whole, windowed = _EXAMPLE_SOURCE[path]
    with _studio(browser) as s:
        page = s.page
        _load_example(page, s.base, path)  # the state is a studio call's ANSWER
        assert _state(page)["source"] == whole
        _the_one_sheet_is_marked_and_says(page, whole)
        page.goto(s.base + path)  # ... and now the page's own boot block
        page.wait_for_function("() => window.LSStudio && document.querySelector('#lsSlide svg')")
        _the_one_sheet_is_marked_and_says(page, whole)
        _act(page, "window", {"start": "2027-01-01", "end": "2027-12-31"})  # the line moves
        assert _state(page)["source"] == windowed != whole
        _the_one_sheet_is_marked_and_says(page, windowed)
        assert {fmt: _pdf_pages(page, fmt) for fmt in ("Letter", "A4")} == {"Letter": 1, "A4": 1}


def test_mutation_a_frame_left_in_the_print_flow_prints_two_sheets(browser: Any) -> None:
    """MUTATION: the frame back in the flow (the pre-fix ``position:static``) — the same count
    sees more than one sheet (the lead measured 2 per format; 3 here at this page's length)."""
    with _studio(browser) as s:
        page = s.page
        _load_example(page, s.base)
        # RE-MEASURED (LODESTAR 2.8, item 12): with the side panel gone once the list is drawn,
        # the frame in the flow no longer runs past one sheet on its own (measured: 1 sheet,
        # Letter and A4, at 900 and 700 px) — so the page is made long the way an operator
        # makes it, the DATA table open, and the as-built print is held to ONE sheet in that
        # same state first (the control), then the mutant: measured 2 (Letter and A4)
        page.click("[data-ls-data]")
        assert {fmt: _pdf_pages(page, fmt) for fmt in ("Letter", "A4")} == {"Letter": 1, "A4": 1}
        page.add_style_tag(content="@media print{body.ls-app .ls-root{position:static!important}}")
        assert _pdf_pages(page, "Letter") >= 2  # measured 2-3 by viewport: the slide repeated


def test_mutation_a_credit_left_visible_in_print_is_named(browser: Any) -> None:
    """MUTATION: the status bar kept visible in print — the same probe counts its credit."""
    with _studio(browser) as s:
        page = s.page
        _load_example(page, s.base)
        page.add_style_tag(content="@media print{body.ls-app .ls-status *{visibility:visible}}")
        page.emulate_media(media="print")
        got = page.evaluate(_PRINT_PROBE)
        assert got["credit"] == 1 and got["stray"], got


# ── motion ───────────────────────────────────────────────────────────────────────────────────

_REVEAL = r"""() => {
  const svg = document.querySelector('#lsSlide svg');
  const moving = document.getAnimations().filter(a => a.effect && a.effect.target
    && a.effect.target.closest && a.effect.target.closest('#lsSlide'));
  return {reveal: svg.classList.contains('is-reveal'), moving: moving.length};
}"""


@pytest.mark.parametrize("reduced", [False, True], ids=["motion", "reduced-motion"])
def test_reduced_motion_stills_the_slides_reveal(browser: Any, reduced: bool) -> None:
    """A list loaded: the slide reveals itself (lanes fade, bars grow, shafts draw) — unless the
    operator asked for reduced motion, when it is simply there (nothing animates on it)."""
    with _studio(browser, reduced=reduced) as s:
        page = s.page
        page.goto(s.base + "/onepager")
        page.click("main [data-ls-example]")
        page.wait_for_function("() => document.querySelector('#lsSlide svg') !== null")
        got = page.evaluate(_REVEAL)
    if reduced:
        assert got == {"reveal": False, "moving": 0}, got
    else:
        assert got["reveal"] is True and got["moving"] > 0, got


# ── the slide's ink order and its halos ───────────────────────────────────────────────────────

_ORDER = r"""() => {
  const svg = document.querySelector('#lsSlide svg');
  const after = (a, b) => !!(a.compareDocumentPosition(b) & Node.DOCUMENT_POSITION_FOLLOWING);
  const shafts = [...svg.querySelectorAll('.lss-shaft')];
  const items = [...svg.querySelectorAll('g.lss-item')];
  const heads = [...svg.querySelectorAll('g.lss-heads .lss-head')];
  const layers = [...svg.children].map(n => n.getAttribute('class') || n.tagName);
  return {shafts: shafts.length, items: items.length, heads: heads.length, layers: layers,
    shaftsUnder: shafts.every(s => items.every(i => after(s, i))),
    headsOver: heads.every(h => items.every(i => after(i, h)))};
}"""


def _order_problems(got: dict[str, Any]) -> list[str]:
    problems = []
    if not (got["shafts"] and got["heads"] and got["items"]):
        problems.append(f"counts: {got['shafts']} shafts, {got['heads']} heads")
    if not got["shaftsUnder"]:
        problems.append("shafts: a link shaft is painted over an item")
    if not got["headsOver"]:
        problems.append("heads: an arrowhead is painted under an item")
    layers = [c for c in got["layers"] if c.startswith("lss-") and c.split()[0] in _LAYERS]
    if [c.split()[0] for c in layers] != list(_LAYERS):
        problems.append(f"layers: {layers}")
    return problems


#: The design's z-order of the slide's layers (lodestar_slide.js's header), bottom to top.
_LAYERS = ("lss-shafts", "lss-items", "lss-heads", "lss-dd-layer", "lss-rings", "lss-drag")


def test_every_shaft_is_under_every_item_and_every_head_over_them(browser: Any) -> None:
    with _studio(browser) as s:
        page = s.page
        _load_example(page, s.base)
        _act(
            page, "links", {"action": "add", "pred": _key(page, ITEM_A), "succ": _key(page, ITEM_C)}
        )
        _act(
            page,
            "links",
            {"action": "add", "pred": _key(page, ITEM_B), "succ": _key(page, ITEM_A), "kind": "SS"},
        )
        page.wait_for_function(
            "() => document.querySelectorAll('#lsSlide .lss-shaft').length === 2"
        )
        assert _order_problems(page.evaluate(_ORDER)) == []


def test_mutation_shafts_painted_last_are_named(browser: Any) -> None:
    """MUTATION: the painter appends the shafts' layer AFTER the items — named by the same check."""
    # appending the (already placed) shafts' layer again MOVES it to after the items
    patch = {}
    patch["lodestar_slide.js"] = (
        "    svg.appendChild(items);\n",
        "    svg.appendChild(items);\n    svg.appendChild(shafts);\n",
    )
    with _studio(browser, patch=patch) as s:
        page = s.page
        _load_example(page, s.base)
        _act(
            page, "links", {"action": "add", "pred": _key(page, ITEM_A), "succ": _key(page, ITEM_C)}
        )
        page.wait_for_function(
            "() => document.querySelectorAll('#lsSlide .lss-shaft').length === 1"
        )
        problems = _order_problems(page.evaluate(_ORDER))
    assert any(p.startswith("shafts:") for p in problems), problems


#: Every item text of the slide — its label and (LODESTAR 2.4) a bar's two date runs — with its
#: halo as the browser computed it.
_HALO = r"""() => {
  const probe = document.createElementNS('http://www.w3.org/2000/svg', 'text');
  probe.setAttribute('fill', 'var(--bg-panel)');
  const svg = document.querySelector('#lsSlide svg'); svg.appendChild(probe);
  const panel = getComputedStyle(probe).fill; probe.remove();
  const L = LSStudio.state().layout;
  return [...svg.querySelectorAll('text.lss-label, text.lss-date')].map(t => {
    const cs = getComputedStyle(t);
    return {inside: t.classList.contains('is-in'), date: t.classList.contains('lss-date'),
            stroke: cs.stroke, width: t.getAttribute('stroke-width'), order: cs.paintOrder,
            panel: panel, want: (0.42 * L.label_pt).toFixed(3), text: t.textContent};
  });
}"""


def _halo_problems(
    labels: list[dict[str, Any]], *, dates: str = "outside", inside_label: bool = True
) -> list[str]:
    """What the slide must carry for the check to stand on anything: a name outside its bar,
    one inside it (``inside_label``), and a date run ``dates`` — ``"outside"`` (beside its bar)
    or ``"inside"`` (in it)."""
    problems = []
    inside = [x for x in labels if x["inside"]]
    outside = [x for x in labels if not x["inside"]]
    names_in = [x for x in inside if not x["date"]]
    if (inside_label and not names_in) or not [x for x in outside if not x["date"]]:
        problems.append(f"sample: {len(inside)} inside and {len(outside)} outside labels")
    if not [x for x in (inside if dates == "inside" else outside) if x["date"]]:
        problems.append(f"sample: no date run {dates} a bar")
    for x in outside:
        if (
            x["stroke"] != x["panel"]
            or x["width"] != x["want"]
            or not x["order"].startswith("stroke")
        ):
            problems.append(f"halo: {x['text']!r} stroke {x['stroke']} {x['width']} {x['order']}")
    for x in inside:
        if x["stroke"] != "none" or x["width"] is not None:
            problems.append(f"inside: {x['text']!r} carries a halo ({x['stroke']} {x['width']})")
    return problems


def test_outside_labels_carry_a_halo_and_inside_labels_none(browser: Any, tmp_path: Path) -> None:
    """The probe's list puts Build and Test INSIDE their bars and the two milestones outside;
    with the dates at the bar (LODESTAR 2.4) the two bars' four dates stand BESIDE them, haloed.
    The example pair on Compare sets a date INSIDE its bar (the Lander campaign's finish): no
    halo there."""
    with _studio(browser) as s:
        page = s.page
        page.goto(s.base + "/onepager")
        page.set_input_files("#lsFile", _list_file(tmp_path))
        page.wait_for_function("() => LSStudio.state().layout !== null")
        assert _halo_problems(page.evaluate(_HALO)) == []
        compare = s.base + "/onepager-compare"
        _load_example(page, s.base, "/onepager-compare")
        assert page.url == compare
        assert _halo_problems(page.evaluate(_HALO), dates="inside", inside_label=False) == []
        page.goto(s.base + "/onepager")
        page.wait_for_function("() => LSStudio.state().layout !== null")
        # v1's completion check: the one row marked Complete carries the check, and the legend
        # names it
        done = page.evaluate(
            "() => [document.querySelectorAll('#lsSlide g.lss-items .lss-done').length,"
            " document.querySelectorAll('#lsSlide g.lss-legend[data-kind=done]').length]"
        )
        assert done == [1, 1], done


@pytest.mark.parametrize(
    "css,named",
    [
        (".lss-label{paint-order:normal}", "halo:"),
        (".lss-label.is-in{stroke:var(--bg-panel)}", "inside:"),
        # LODESTAR 2.4: a date run beside its bar that lost its halo
        (".lss-date{paint-order:normal}", "halo:"),
    ],
)
def test_mutation_a_lost_halo_or_a_haloed_inside_label_is_named(
    browser: Any, tmp_path: Path, css: str, named: str
) -> None:
    with _studio(browser) as s:
        page = s.page
        page.goto(s.base + "/onepager")
        page.set_input_files("#lsFile", _list_file(tmp_path))
        page.wait_for_function("() => LSStudio.state().layout !== null")
        page.add_style_tag(content=css)
        problems = _halo_problems(page.evaluate(_HALO))
    assert any(p.startswith(named) for p in problems), problems


def test_mutation_a_haloed_inside_date_is_named(browser: Any) -> None:
    """MUTATION (LODESTAR 2.4): a date run INSIDE its bar given the label's halo — a box of the
    slide's ground on the bar — on the example pair's Lander campaign finish: named by the same
    check, ``inside:``."""
    with _studio(browser) as s:
        _load_example(s.page, s.base, "/onepager-compare")
        s.page.add_style_tag(content=".lss-date.is-in{stroke:var(--bg-panel)}")
        problems = _halo_problems(s.page.evaluate(_HALO), dates="inside", inside_label=False)
    assert any(p.startswith("inside:") and "6/20/27" in p for p in problems), problems


# ── contrast: every visible text, every view (the lead's sweep, reused) ──────────────────────

#: Every visible, non-aria-hidden, enabled HTML text's contrast against the composited stack of
#: its ancestors' backgrounds (its own opacity applied) — 4.5:1, or 3:1 for >= 24 px or
#: >= 18.66 px bold. The slide's own text is judged by _SVG_SWEEP.
_TEXT_SWEEP = r"""() => {
 const parse = c => { const m = c.match(/[\d.]+/g); if (!m) return [0,0,0,0];
   return [+m[0], +m[1], +m[2], m.length > 3 ? +m[3] : 1]; };
 const over = (top, bot) => { const a = top[3];
   return [top[0]*a + bot[0]*(1-a), top[1]*a + bot[1]*(1-a), top[2]*a + bot[2]*(1-a), 1]; };
 const lum = c => { const f = v => { v /= 255; return v <= 0.03928 ? v/12.92
   : Math.pow((v+0.055)/1.055, 2.4); }; return .2126*f(c[0]) + .7152*f(c[1]) + .0722*f(c[2]); };
 const ground = el => { const stack = [];
   for (let n = el; n && n.nodeType === 1; n = n.parentElement) {
     const b = parse(getComputedStyle(n).backgroundColor);
     if (b[3] > 0) { stack.push(b); if (b[3] >= 1) break; } }
   let g = [255,255,255,1];
   if (!stack.length || stack[stack.length-1][3] < 1)
     g = parse(getComputedStyle(document.documentElement).backgroundColor);
   if (g[3] < 1) g = [255,255,255,1];
   for (let i = stack.length - 1; i >= 0; i--) g = over(stack[i], g); return g; };
 const out = [], seen = new Set();
 const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
 while (walker.nextNode()) {
   const t = walker.currentNode; if (!t.textContent.trim()) continue;
   const el = t.parentElement; if (!el || seen.has(el)) continue; seen.add(el);
   if (el.closest('svg') || el.closest('[aria-hidden=true]')) continue;
   if (!el.getClientRects().length) continue;
   const cs = getComputedStyle(el); if (cs.visibility === 'hidden' || +cs.opacity === 0) continue;
   if (el.closest('[disabled]') || el.closest('.is-disabled')) continue;
   let op = 1; for (let n = el; n && n.nodeType === 1; n = n.parentElement)
     op *= +getComputedStyle(n).opacity;
   const fg0 = parse(cs.color), g = ground(el), fg = over([fg0[0], fg0[1], fg0[2], fg0[3]*op], g);
   const L1 = lum(fg), L2 = lum(g), ratio = (Math.max(L1,L2)+.05)/(Math.min(L1,L2)+.05);
   const px = parseFloat(cs.fontSize), w = +cs.fontWeight;
   const need = (px >= 24 || (px >= 18.66 && w >= 700)) ? 3 : 4.5;
   if (ratio < need) out.push((el.id ? '#' + el.id : el.tagName.toLowerCase()
     + (typeof el.className === 'string' && el.className.trim()
        ? '.' + el.className.trim().split(/\s+/).join('.') : ''))
     + ' ' + ratio.toFixed(2) + '<' + need + ' '
     + JSON.stringify(t.textContent.trim().slice(0, 30)));
 }
 return out; }"""

#: Every slide text against its halo (or, with none, the slide's ground) — 4.5:1. A text INSIDE
#: a bar (``is-in``: its name or, since LODESTAR 2.4, a date run) is read against that BAR — the
#: item's own ``.lss-glyph``, what lies under it (flag G9). MOVED BY NAME (2026-12-02): the sweep
#: read an inside text against the slide's ground, which a text on a bar never touches: the
#: example pair's inside date, set in the dark ink its bar needs, read 1.08 / 1.05 / 1.01:1 to it
#: in the Dark, High contrast and Console views (measured) — the old sweep passed only because no
#: example slide set a text inside a bar before the dates did.
#: MOVED BY NAME (LODESTAR 2.5, D2p — :data:`_SVG_SWEEP_BEFORE_2_5` is the sweep it replaces): every
#: ``<tspan>`` is judged by ITS OWN fill as well (a Compare row's driving-slack run, a delta), on
#: the ground its ``<text>`` stands on; and a text inside a bar is read against the BAR (named
#: as the bar: never a finished-part copy) AND against each ``.lss-done-span`` of its item — the
#: bar's FINISHED part, a tone of its own under the same text — the lower ratio counting. The old
#: sweep read only ``<text>`` fills and only the item's FIRST shape, so a run in the ground's ink
#: and a span in the inside ink both passed it (measured: ``[]`` on both plants,
#: ``test_mutation_a_run_or_a_span_the_old_sweep_could_not_see_is_named``).
#: lead note (LODESTAR 2.10, R-A196-2 and 3): a text inside a bar is judged against its finished
#: part only where it is painted there, and its COPY over that part (``.lss-over``, aria-hidden) is
#: judged too, against the part, or against the mark; the % complete against its own ground. WAS:
#: the one text against the bar and the part both, when one ink served the two. ``percent_look``
#: judges the same letter by letter.
_SVG_SWEEP = r"""() => {
 const parse = c => { const m = (c||'').match(/[\d.]+/g); if (!m) return null;
   return [+m[0], +m[1], +m[2], m.length > 3 ? +m[3] : 1]; };
 const lum = c => { const f = v => { v /= 255; return v <= 0.03928 ? v/12.92
   : Math.pow((v+0.055)/1.055, 2.4); }; return .2126*f(c[0]) + .7152*f(c[1]) + .0722*f(c[2]); };
 const over = (top, bot) => { const a = top[3];
   return [top[0]*a + bot[0]*(1-a), top[1]*a + bot[1]*(1-a), top[2]*a + bot[2]*(1-a), 1]; };
 const ratio = (fg0, g) => { const fg = over(fg0, g), L1 = lum(fg), L2 = lum(g);
   return (Math.max(L1,L2)+.05)/(Math.min(L1,L2)+.05); };
 const fill = e => parse(getComputedStyle(e).fill);
 const svg = document.querySelector('#lsSlide svg'); if (!svg) return ['no slide'];
 const bg = parse(getComputedStyle(svg.querySelector('rect')).fill), out = [];
 let n = 0;
 svg.querySelectorAll('text, tspan').forEach(t => {
   if (!t.textContent.trim() || !t.getClientRects().length) return;
   const copy = t.closest('.lss-over');
   if (!copy && t.closest('.lss-rings,.lss-drag,[aria-hidden=true]')) return;
   const cs = getComputedStyle(t), fg0 = parse(cs.fill); if (!fg0) return; n++;
   const sw = parseFloat(cs.strokeWidth) || 0, text = t.closest('text');
   const item = text.classList.contains('is-in') || copy ? text.parentNode : null;
   const bar = item && item.querySelector('.lss-glyph:not(.lss-done-span):not(.lss-done-mark)');
   const wide = e => { const u = e.getAttribute('clip-path'), b = e.getBBox();
     return u ? [...svg.querySelector(u.slice(4, -1)).children].map(r => r.getBBox()) : [b]; };
   const under = e => wide(e).some(b => { const a = text.getBBox();
     return Math.min(a.x + a.width, b.x + b.width) - Math.max(a.x, b.x) > .3; });
   const parts = q => [...item.querySelectorAll(q)].map(fill).filter(Boolean);
   let grounds = [];
   if (t.classList.contains('lss-number')) grounds = [...text.parentNode
     .querySelectorAll('.lss-number-bg')].map(fill);
   else if (copy) grounds = parts(copy.matches('.is-mark') ? '.lss-done-mark' : '.lss-done-span');
   else if (bar) grounds = [bar, ...(text.hasAttribute('clip-path') ? []
     : [...item.querySelectorAll('.lss-done-span')].filter(under))].map(fill).filter(Boolean);
   const halo = sw > 0 && cs.stroke !== 'none' ? parse(cs.stroke) : null;
   if (!grounds.length) grounds.push(halo || bg);
   const r = Math.min(...grounds.map(g => ratio(fg0, g)));
   if (r < 4.5) out.push((t.getAttribute('class') || t.tagName) + ' ' + r.toFixed(2)
     + ' ' + JSON.stringify(t.textContent.trim().slice(0, 30)));
 });
 return n ? out : ['no slide text']; }"""

#: The slide sweep as it stood before LODESTAR 2.5 (HEAD 52435142), kept VERBATIM only as the
#: control of ``test_mutation_a_run_or_a_span_the_old_sweep_could_not_see_is_named``: it must
#: pass the plants that :data:`_SVG_SWEEP` names.
_SVG_SWEEP_BEFORE_2_5 = r"""() => {
 const parse = c => { const m = (c||'').match(/[\d.]+/g); if (!m) return null;
   return [+m[0], +m[1], +m[2], m.length > 3 ? +m[3] : 1]; };
 const lum = c => { const f = v => { v /= 255; return v <= 0.03928 ? v/12.92
   : Math.pow((v+0.055)/1.055, 2.4); }; return .2126*f(c[0]) + .7152*f(c[1]) + .0722*f(c[2]); };
 const over = (top, bot) => { const a = top[3];
   return [top[0]*a + bot[0]*(1-a), top[1]*a + bot[1]*(1-a), top[2]*a + bot[2]*(1-a), 1]; };
 const svg = document.querySelector('#lsSlide svg'); if (!svg) return ['no slide'];
 const bg = parse(getComputedStyle(svg.querySelector('rect')).fill), out = [];
 let n = 0;
 svg.querySelectorAll('text').forEach(t => {
   if (!t.textContent.trim() || !t.getClientRects().length) return;
   if (t.closest('.lss-rings,.lss-drag,[aria-hidden=true]')) return;
   const cs = getComputedStyle(t), fg0 = parse(cs.fill); if (!fg0) return; n++;
   const sw = parseFloat(cs.strokeWidth) || 0;
   const bar = t.classList.contains('is-in') && t.parentNode.querySelector('.lss-glyph');
   const g = (bar ? parse(getComputedStyle(bar).fill) : null)
     || (sw > 0 && cs.stroke !== 'none' ? parse(cs.stroke) : null) || bg;
   const fg = over(fg0, g);
   const L1 = lum(fg), L2 = lum(g), r = (Math.max(L1,L2)+.05)/(Math.min(L1,L2)+.05);
   if (r < 4.5) out.push((t.getAttribute('class') || 'text') + ' ' + r.toFixed(2)
     + ' ' + JSON.stringify(t.textContent.trim().slice(0, 30)));
 });
 return n ? out : ['no slide text']; }"""


def _sweep(page: Any, where: str, *, slide: bool = False) -> list[str]:
    found = [f"{where}: {x}" for x in page.evaluate(_TEXT_SWEEP)]
    if slide:
        found += [f"{where} slide: {x}" for x in page.evaluate(_SVG_SWEEP)]
    return found


def _contrast_failures(browser: Any, view: str) -> list[str]:
    """Every failing text in ``view``: the launch page, the empty studio, a loaded Timeline (and
    its slide, the palette, the tour, the DATA drawer, the open handling drawer, a toast) and a
    loaded Compare (and its slide)."""
    found: list[str] = []
    with _studio(browser, view=view) as s:
        page = s.page
        page.goto(s.base + "/launch?replay=1")
        page.wait_for_selector("#lsHeroK:not(:empty)")
        found += _sweep(page, f"{view} launch")
        page.goto(s.base + "/onepager")
        found += _sweep(page, f"{view} empty")
        page.click("main [data-ls-example]")
        page.wait_for_function("() => LSStudio.state().layout !== null")
        found += _sweep(page, f"{view} timeline", slide=True)
        page.keyboard.press("Control+k")
        found += _sweep(page, f"{view} palette")
        page.keyboard.press("Escape")
        # PAGE RE-HOMED (item 12): Help ▸ Tour (was: the header's Tour button)
        reveal(page, "[data-ls-tour]")
        page.click("[data-ls-tour]")
        found += _sweep(page, f"{view} tour")
        page.keyboard.press("Escape")
        # NEW (item 12): the menu bar's surfaces — an open menu, and the panes that hold the
        # session log's count and the logic links' count (the faint-ink mutant's element)
        page.click("#lsMenuFile > summary")
        found += _sweep(page, f"{view} file menu")
        for ident in (
            "lsPaneLog",
            "lsPaneLinks",
            "lsPaneTimescale",
            "lsPaneGrounds",
            "lsPaneColours",
        ):
            pane(page, ident)
            found += _sweep(page, f"{view} {ident}")
        close_panes(page)
        page.click("[data-ls-data]")
        found += _sweep(page, f"{view} data drawer")
        page.click("[data-ls-data]")
        page.click("#complianceDrawer summary")
        found += _sweep(page, f"{view} handling drawer")
        page.click("#complianceDrawer summary")
        reveal(page, "#lsTitle")  # PAGE RE-HOMED (item 12): Format ▸ Title… (was: the rail's)
        page.fill("#lsTitle", f"Contrast {view}")
        page.press("#lsTitle", "Enter")
        page.wait_for_selector("#lsToasts .aismat-toast")
        found += _sweep(page, f"{view} toast")
        page.goto(s.base + "/onepager-compare")
        page.click("main [data-ls-example]")
        page.wait_for_function("() => LSStudio.state().layout !== null")
        found += _sweep(page, f"{view} compare", slide=True)
        # the example pair sets a date INSIDE a bar (the Lander campaign's finish, LODESTAR 2.4):
        # the sweep above read it against that bar, so the G9 ink is judged in every view
        inside = page.evaluate("() => document.querySelectorAll('#lsSlide text.is-in').length")
        if not inside:
            found.append(f"{view} compare slide: no text inside a bar to judge")
    return found


@pytest.mark.parametrize("view", VIEWS)
def test_every_text_reaches_wcag_aa_in_every_view(browser: Any, view: str) -> None:
    failures = _contrast_failures(browser, view)
    assert failures == [], "\n".join(failures)


@pytest.mark.parametrize(
    ("view", "path", "css", "named"),
    [
        # the Bright muted ink before the fix, on the launch page's --bg-void
        (
            "bright",
            "/launch?replay=1",
            ":root[data-theme=bright]{--text-muted:#5E6E83}",
            ".ls-launch-foot",
        ),
        # the faint token back on real text (the session log's count)
        ("dark", "/onepager", ".ls-count{color:var(--text-faint)}", ".ls-count"),
    ],
)
def test_mutation_the_pre_fix_inks_are_named(
    browser: Any, view: str, path: str, css: str, named: str
) -> None:
    with _studio(browser, view=view) as s:
        page = s.page
        page.goto(s.base + path)
        if path == "/onepager":
            page.click("main [data-ls-example]")
            page.wait_for_function("() => LSStudio.state().layout !== null")
            # PAGE RE-HOMED (item 12): the session log (and its count) is View ▸ Session log…
            # now (was: the rail's last section, always shown)
            pane(page, "lsPaneLog")
        else:
            page.wait_for_selector("#lsHeroK:not(:empty)")
        page.add_style_tag(content=css)
        page.wait_for_timeout(250)  # past any colour transition
        failures = _sweep(page, view)
    assert any(named in f for f in failures), failures


@pytest.mark.parametrize(
    ("view", "ink"),
    [
        # 2.2's ink inside a bar in Bright: --accent-contrast, WHITE (3.32:1 on its cyan)
        ("bright", "var(--accent-contrast)"),
        # the label's own (light) ink inside a bar in a dark view
        ("dark", "var(--text-primary)"),
    ],
)
def test_mutation_a_text_inside_a_bar_in_the_lower_ink_is_named(
    browser: Any, view: str, ink: str
) -> None:
    """MUTATION (flag G9, LODESTAR 2.4): every text inside a bar set in the LOWER-contrast ink of
    the view — the slide sweep, reading it against its bar, names the example pair's inside date
    (the Lander campaign's finish, on the Dallas lane's cyan) by its class and its text."""
    with _studio(browser, view=view) as s:
        _load_example(s.page, s.base, "/onepager-compare")
        s.page.add_style_tag(content=f".lss-label.is-in,.lss-date.is-in{{fill:{ink}}}")
        failures = _sweep(s.page, view, slide=True)
    assert any("lss-finish-date is-in" in f and '"6/20/27"' in f for f in failures), failures


#: P6's two plants on the example pair's slide: a driving-slack run in the slide GROUND's ink after
#: an outside label (a ``<tspan>``: the old sweep read ``<text>`` fills only), and a finished-part
#: copy of a bar right AFTER it, filled in the ink of the text set inside that bar (the old sweep
#: read the item's FIRST shape only). Returns the two texts the plants sit under.
_PLANTS = r"""() => {
  const svg = document.querySelector('#lsSlide svg'), NS = 'http://www.w3.org/2000/svg';
  const out = [...svg.querySelectorAll('text.lss-label')].find(e => !e.classList.contains('is-in'));
  const run = document.createElementNS(NS, 'tspan');
  run.textContent = ' DS 9.99 d'; run.setAttribute('class', 'lss-slack');
  run.setAttribute('style', 'fill:' + getComputedStyle(svg.querySelector('rect')).fill);
  out.appendChild(run);
  const ins = svg.querySelector('text.is-in'), bar = ins.parentNode.querySelector('.lss-glyph');
  const span = bar.cloneNode();
  span.setAttribute('fill', getComputedStyle(ins).fill);
  span.setAttribute('class', 'lss-glyph lss-done-span');
  bar.after(span);
  return [out.textContent, ins.textContent];
}"""


def test_mutation_a_run_or_a_span_the_old_sweep_could_not_see_is_named(browser: Any) -> None:
    """MUTATION (LODESTAR 2.5, D2p): the two inks the 2.4 sweep could not see, planted on the
    example pair's slide — a slack run in the ground's own ink, and a finished part in the ink of
    the text inside its bar. :data:`_SVG_SWEEP` names BOTH by class and text; the sweep it
    replaced (:data:`_SVG_SWEEP_BEFORE_2_5`) passes the very same slide."""
    with _studio(browser, view="dark") as s:
        _load_example(s.page, s.base, "/onepager-compare")
        assert s.page.evaluate(_SVG_SWEEP) == [], "the example slide fails before any plant"
        outside, inside = s.page.evaluate(_PLANTS)
        found = s.page.evaluate(_SVG_SWEEP)
        old = s.page.evaluate(_SVG_SWEEP_BEFORE_2_5)
    assert outside.endswith(" DS 9.99 d") and inside
    assert any(f.startswith("lss-slack 1.0") and '"DS 9.99 d"' in f for f in found), found
    assert any("is-in 1.0" in f and json.dumps(inside.strip()[:30]) in f for f in found), found
    assert len(found) == 2, found
    assert old == [], old


# ── the CHANGE SUMMARY strip, the tags and the deltas fit their boxes (ADR-0544) ──────────────

#: A pair shaped like the operator's August → September lists (typed here): a lane with eight
#: slips and long names, a lane with a pull-in, a removal, an addition and a repeated name whose
#: copies match no date (a DUPLICATE NAME tag), and a lane that stands still.
_FIT_HEAD = ("Swimlane Name", "Task", "Start", "Finish", "Complete")
_FIT_PRIOR: tuple[tuple[object, ...], ...] = (
    _FIT_HEAD,
    ("GRC-MET Testing", "Facility Prep - Process Water", "11/20/26", "11/20/26", ""),
    ("GRC-MET Testing", "Facility Prep - ISP Steam Ejector Systems", "11/6/26", "11/6/26", ""),
    (
        "GRC-MET Testing",
        "Facility Prep - LOX Integrated System Checkout Test",
        "12/28/26",
        "12/28/26",
        "",
    ),
    ("GRC-MET Testing", "Facility Prep - LH2 Checkout Testing", "10/26/26", "10/26/26", ""),
    ("GRC-MET Testing", "MET ATP for Hot-Fire", "2/1/27", "2/1/27", ""),
    ("GRC-MET Testing", "Exhaust Certification Test (ECT) ORR", "10/28/26", "10/28/26", ""),
    ("GRC-MET Testing", "ECT Test", "12/9/26", "1/4/27", ""),
    ("GRC-MET Testing", "MET Hot-Fire ORR/TRR", "2/1/27", "2/1/27", ""),
    ("GRC-MET Testing", "Cold Fire / WDR", "2/8/27", "2/8/27", ""),
    ("GRC-MET Testing", "Hotfire Test (Test Points #2-22)", "4/27/27", "4/27/27", ""),
    ("Blue Origin", "BOR Demo Mission IDR #2", "9/15/26", "9/15/26", ""),
    ("Blue Origin", "MET On-Dock", "11/13/26", "11/13/26", ""),
    ("Blue Origin", "MET Testing", "1/5/27", "4/16/27", ""),
    ("Blue Origin", "EOR FRR", "9/1/27", "9/1/27", ""),
    ("Blue Origin", "BOTM - Uncrewed Demo Lander Launch", "3/18/28", "3/18/28", ""),
    ("Blue Origin", "Monthly Review", "5/5/27", "5/5/27", ""),
    ("Blue Origin", "Monthly Review", "6/5/27", "6/5/27", ""),
    ("Flight Manifests", "Artemis III", "6/15/27", "6/15/27", ""),
    ("Flight Manifests", "Artemis IV", "3/31/28", "3/31/28", ""),
)
_FIT_CURRENT: tuple[tuple[object, ...], ...] = (
    _FIT_HEAD,
    ("GRC-MET Testing", "Facility Prep - Process Water", "12/11/26", "12/11/26", ""),
    (
        "GRC-MET Testing",
        "Facility Prep - ISP Steam Ejector Systems",
        "12/2/26",
        "12/2/26",
        "Complete",
    ),
    (
        "GRC-MET Testing",
        "Facility Prep - LOX Integrated System Checkout Test",
        "3/5/27",
        "3/5/27",
        "",
    ),
    ("GRC-MET Testing", "Facility Prep - LH2 Checkout Testing", "12/1/26", "12/1/26", ""),
    ("GRC-MET Testing", "MET ATP for Hot-Fire", "3/14/27", "3/14/27", ""),
    ("GRC-MET Testing", "Exhaust Certification Test (ECT) ORR", "12/13/26", "12/13/26", ""),
    ("GRC-MET Testing", "ECT Test", "1/29/27", "2/24/27", ""),
    ("GRC-MET Testing", "MET Hot-Fire ORR/TRR", "3/29/27", "3/29/27", ""),
    ("GRC-MET Testing", "Cold Fire / WDR", "4/20/27", "4/20/27", ""),
    ("GRC-MET Testing", "Hotfire Test (Test Points #2-22)", "4/27/27", "4/27/27", ""),
    ("Blue Origin", "BOR Demo Mission IDR #2", "10/6/26", "10/6/26", ""),
    ("Blue Origin", "MET On-Dock", "12/9/26", "12/9/26", "Complete"),
    ("Blue Origin", "MET Testing", "1/5/27", "4/7/27", ""),
    ("Blue Origin", "EOR FRR", "10/12/27", "10/12/27", ""),
    ("Blue Origin", "Monthly Review", "5/8/27", "5/8/27", ""),
    ("Blue Origin", "Monthly Review", "6/8/27", "6/8/27", ""),
    ("Blue Origin", "BOTM - Uncrewed Demo Lander Launch (Mk2-A-U)", "3/22/28", "3/22/28", ""),
    ("Flight Manifests", "Artemis III", "6/15/27", "6/15/27", ""),
    ("Flight Manifests", "Artemis IV", "3/31/28", "3/31/28", ""),
)
#: Each summary line's and tag's NATURAL width (its ``textLength`` fit lifted for the measure)
#: against the box the layout gave it — a strip line keeps 2.5 pt clear of the left edge, a tag 1.6.
_NATURAL_FIT = """() => {
  const nat = (t) => {
    const had = t.getAttribute('textLength'); t.removeAttribute('textLength');
    const w = t.getComputedTextLength(); if (had !== null) t.setAttribute('textLength', had);
    return w;
  };
  const over = [], held = [];
  const painted = (t, box, kind) => {
    const w = t.getComputedTextLength();
    if (w > box + 0.5) held.push([kind, t.textContent, +w.toFixed(1), +box.toFixed(1)]);
  };
  document.querySelectorAll('g.lss-summary').forEach((g) => {
    const box = parseFloat(g.querySelector('.lss-sum-bg').getAttribute('width')) - 2.5;
    g.querySelectorAll('.lss-sum-text').forEach((t) => {
      const w = nat(t);
      if (w > box + 0.5) over.push(['summary', t.textContent, +w.toFixed(1), +box.toFixed(1)]);
      painted(t, box, 'summary');
    });
  });
  document.querySelectorAll('.lss-badge').forEach((t) => {
    const w = nat(t), box = parseFloat(t.previousSibling.getAttribute('width')) - 1.6;
    if (w > box + 0.5) over.push(['tag', t.textContent, +w.toFixed(1), +box.toFixed(1)]);
    painted(t, box, 'tag');
  });
  const first = document.querySelector('.lss-sum-text');
  const cs = first ? getComputedStyle(first) : null;
  return { over: over, held: held, lines: document.querySelectorAll('.lss-sum-text').length,
    tags: document.querySelectorAll('.lss-badge').length,
    rendering: cs ? cs.textRendering : '', face: cs ? cs.fontFamily : '' };
}"""


def _fit_pair(s: Studio) -> Any:
    """The operator-shaped pair on the Compare page, the fonts in, the strip measured."""
    for slot, rows, name in (
        ("prior", _FIT_PRIOR, "August.xlsx"),
        ("current", _FIT_CURRENT, "Sept.xlsx"),
    ):
        got = upload(s.server.server_port, "/onepager-compare/upload", rows, name, slot=slot)
        assert got.status == 303, (slot, got.status)
    page = s.page
    page.goto(s.base + "/onepager-compare")
    page.wait_for_function("() => window.LSStudio && LSStudio.state().layout !== null")
    page.wait_for_selector("svg[data-ls-slide] .lss-sum-text")
    page.evaluate("() => document.fonts.ready")
    return page.evaluate(_NATURAL_FIT)


@pytest.mark.parametrize("view", ["dark", "bright"])
def test_the_summary_strip_tags_and_deltas_fit_their_boxes_in_the_face_that_paints_them(
    browser: Any, view: str
) -> None:
    """Operator report 2026-10-01 (a screenshot): the CHANGE SUMMARY text ran outside its coloured
    boxes. The strip and the tags are set in IBM Plex Mono — 0.6 em per glyph — and the layout now
    wraps and sizes them for that face (ADR-0544); the slide renders with geometric precision so
    the browser's pixel-rounded advances at small sizes cannot widen them past the box."""
    with _studio(browser, view=view) as s:
        got = _fit_pair(s)
        assert got["lines"] >= 6 and got["tags"] >= 3, got
        assert "IBM Plex Mono" in got["face"] and got["rendering"] == "geometricprecision", got
        assert got["over"] == [], got["over"]


def test_mutation_the_calibri_width_model_on_the_strip_overflows_the_boxes(
    browser: Any, monkeypatch: pytest.MonkeyPatch
) -> None:
    """MUTATION: the 0.52 model put back on the strip (in-process — the server runs here) and
    the SAME measurement reports summary lines AND tags past their boxes, by name."""
    from schedule_forensics.reports import onepager_compare as oc

    monkeypatch.setattr(oc, "MONO_CHAR_W", 0.52)
    # RE-DERIVED on purpose (ADR-0545, 2026-11-30): a tag's box is now the WIDER of its tracked
    # monospace width and its Helvetica-Bold width (``oc.tag_width``), so the constant alone no
    # longer undersizes a tag — the bold term holds the box open. The 0.52 model is put back on
    # the tags where it now lives, and the same measurement still names both.
    monkeypatch.setattr(
        oc,
        "tag_width",
        lambda badge, pt: len(badge) * (pt * 0.52 + oc.BADGE_TRACK) + 2 * oc.BADGE_PAD,
    )
    with _studio(browser) as s:
        got = _fit_pair(s)
        kinds = {o[0] for o in got["over"]}
        assert kinds == {"summary", "tag"}, got["over"]


def test_mutation_a_wider_face_runs_past_the_boxes_and_the_squeeze_holds_it(browser: Any) -> None:
    """MUTATION: the strip's face tracked 0.4 px wider per glyph in the served sheet — the natural
    widths run past the boxes (the SAME checker names them) while the painter's exact box squeeze
    still holds every PAINTED line and tag inside its box. Deterministic on every Chromium: the
    pixel-rounded advances this change also guards against (measured +2.5 % on a 6-pt line in the
    session's container, absent on CI's runner) are an environment's, not a mutant's."""
    patch = {
        "lodestar_studio.css": (
            ".lss-sum-text{fill:var(--text-primary);font-family:var(--font-mono)}",
            ".lss-sum-text{fill:var(--text-primary);font-family:var(--font-mono);letter-spacing:.4px}",
        )
    }
    with _studio(browser, patch=patch) as s:
        got = _fit_pair(s)
        assert any(o[0] == "summary" for o in got["over"]), got
        assert got["held"] == [], got["held"]


# ── ADR-0545's surface, in the browser: the change log, the picker, the six columns ───────────

_HEAD6 = ("Swimlane Name", "Unique ID", "Task", "Start", "Finish", "Complete")
#: A swimlane name of 85 characters and a task name of 74 — and, in the pair, that task RENAMED
#: (its Unique ID kept), one task moved to another swimlane, one slipped.
_LONG_LANE = "INTEGRATED PROPULSION AND CRYOGENIC FLUID MANAGEMENT QUALIFICATION CAMPAIGN (STAGE 2)"
_LONG_ITEM = "Integrated vehicle stack qualification test campaign, acoustic and thermal"
_UID_PRIOR: tuple[tuple[object, ...], ...] = (
    _HEAD6,
    (_LONG_LANE, 1, "Stack qualification campaign (acoustic)", "2/1/2027", "4/15/2027", ""),
    (_LONG_LANE, 2, "Ship", "7/15/2027", "7/15/2027", ""),
    ("Dallas", 3, "Lander Campaign", "4/20/2027", "7/15/2027", ""),
)
_UID_CURRENT: tuple[tuple[object, ...], ...] = (
    _HEAD6,
    ("Dallas", 2, "Ship", "8/30/2027", "8/30/2027", ""),
    (_LONG_LANE, 1, _LONG_ITEM, "2/1/2027", "5/20/2027", ""),
    ("Dallas", 3, "Lander Campaign", "4/20/2027", "6/20/2027", ""),
)
#: What the DATA drawer's tables measure as: the change log's rows, whether the table is inside
#: the drawer's own width (it WRAPS — it does not scroll sideways), and the page's own width.
_DRAWER = """() => {
  const drawer = document.getElementById('lsData'), log = document.getElementById('lsChangeLog');
  const d = drawer.getBoundingClientRect(), t = log.getBoundingClientRect();
  return {
    rows: [...log.querySelectorAll('tbody tr')].map(
      tr => [...tr.cells].map(c => c.textContent)),
    head: [...log.querySelectorAll('th')].map(c => c.textContent),
    inside: drawer.scrollLeft === 0 && t.left >= d.left - 0.5
      && t.width <= drawer.clientWidth + 0.5,
    wraps: Math.max(...[...log.querySelectorAll('tbody tr')].map(
      tr => tr.getBoundingClientRect().height)) > 40,
    pageWide: Math.max(document.documentElement.scrollWidth, document.body.scrollWidth)
      > window.innerWidth + 1,
    button: document.querySelector('[data-ls-data]').getAttribute('aria-label'),
  };
}"""


def _load_uid_pair(s: Studio) -> None:
    for slot, rows, name in (
        ("prior", _UID_PRIOR, "prior.xlsx"),
        ("current", _UID_CURRENT, "c.xlsx"),
    ):
        got = upload(s.server.server_port, "/onepager-compare/upload", rows, name, slot=slot)
        assert got.status == 303, (slot, got.status)
    s.page.goto(s.base + "/onepager-compare")
    s.page.wait_for_function("() => window.LSStudio && LSStudio.state().layout !== null")


@pytest.mark.parametrize("view", VIEWS)
def test_the_compare_drawer_shows_the_change_log_wrapped_and_readable(
    browser: Any, view: str
) -> None:
    """The DATA drawer on Compare: the CHANGE LOG is there under the compared rows, says what
    the engine's log says (the rename, the swimlane move, both dates), WRAPS inside the drawer
    — a sentence held on one line pushed the same table past its panel on the Polaris² page —
    and every word of the open drawer passes the contrast sweep, in every view."""
    with _studio(browser, view=view) as s:
        page = s.page
        _load_uid_pair(s)
        assert page.is_hidden("#lsChangeLog")
        page.click("[data-ls-data]")
        assert page.is_visible("#lsChangeLog")
        got = page.evaluate(_DRAWER)
        assert got["button"] == "Data grid — the compared rows and the change log"
        assert got["head"] == [
            "Unique ID",
            "Swimlane",
            "Item",
            "Status",
            "Change",
            "Prior row",
            "Current row",
            # LODESTAR 2.6 (the operator's request of 2026-12-18): the file each side is in
            "Prior schedule",
            "Current schedule",
        ]
        changes = {row[2]: row[4] for row in got["rows"]}
        assert changes == {
            "Ship": "swimlane was \u201c"
            + _LONG_LANE
            + "\u201d; moved +46 cal d (7/15/27 to 8/30/27)",
            _LONG_ITEM: "renamed (was \u201cStack qualification campaign (acoustic)\u201d); "
            "finish +35 cal d (4/15/27 to 5/20/27)",
            "Lander Campaign": "finish \u221225 cal d (7/15/27 to 6/20/27)",
        }
        assert got["inside"] and got["wraps"] and not got["pageWide"], got
        assert _sweep(page, f"{view} compare drawer") == []


def test_mutation_a_change_log_held_on_one_line_leaves_the_drawer(browser: Any) -> None:
    """MUTATION: the change log given the wide table's rule (every cell on one line) in the
    served sheet — the same measurement finds the table wider than its drawer."""
    patch = {
        "lodestar_studio.css": (
            ".ls-table-wide{white-space:nowrap}",
            ".ls-table-wide,#lsChangeLog{white-space:nowrap}",
        )
    }
    with _studio(browser, patch=patch) as s:
        _load_uid_pair(s)
        s.page.click("[data-ls-data]")
        got = s.page.evaluate(_DRAWER)
    assert not got["inside"] and not got["wraps"], got


def test_the_link_picker_keeps_a_long_swimlane_name_whole_and_the_page_its_width(
    browser: Any,
) -> None:
    """The rail's From and To lists with an 85-character swimlane name: every option starts
    with the WHOLE name (the cut at 56 characters took its tail), the closed control stays
    inside the rail, and the document does not scroll sideways."""
    with _studio(browser) as s:
        page = s.page
        _load_uid_pair(s)
        got = page.evaluate(
            """() => { const sel = document.getElementById('lsFrom');
              const rail = document.getElementById('lsRail').getBoundingClientRect();
              const r = sel.getBoundingClientRect();
              return {options: [...sel.options].slice(1).map(o => [o.textContent, o.title]),
                inRail: r.left >= rail.left - 0.5 && r.right <= rail.right + 0.5,
                pageWide: Math.max(document.documentElement.scrollWidth,
                  document.body.scrollWidth) > window.innerWidth + 1}; }"""
        )
    long = [text for text, _title in got["options"] if text.startswith(_LONG_LANE)]
    assert len(got["options"]) == 3 and len(long) == 1, got["options"]
    assert long[0] == f"{_LONG_LANE} · {_LONG_ITEM[:23]}\u2026 \u2014 row 3"
    assert all(title in text or "\u2026" in text for text, title in got["options"])
    assert got["inRail"] and not got["pageWide"], got


def test_the_teaching_animation_paints_six_columns_inside_its_sheet(browser: Any) -> None:
    """The empty studio's list-to-slide animation, as painted: six column letters, and every
    cell of the sheet inside the sheet's rectangle (measured, in the SVG's own units)."""
    with _studio(browser) as s:
        page = s.page
        page.goto(s.base + "/onepager")
        got = page.evaluate(
            """() => { const svg = document.querySelector('.ls-empty-anim svg.ls-l2s');
              const sheet = svg.querySelector('.ls-l2s-sheet').getBBox();
              const slide = svg.querySelector('.ls-l2s-slide').getBBox();
              const cells = [...svg.querySelectorAll('.ls-l2s-cell, rect[class^="ls-v"]')]
                .map(r => r.getBBox()).filter(b => b.x < slide.x);
              const letters = [...svg.querySelectorAll('.ls-l2s-col')];
              return {letters: letters.map(t => t.textContent),
                lettersIn: letters.every(t => { const b = t.getBBox();
                  return b.x >= sheet.x && b.x + b.width <= sheet.x + sheet.width; }),
                cells: cells.length,
                out: cells.filter(b => b.x < sheet.x || b.x + b.width > sheet.x + sheet.width)
                  .length}; }"""
        )
    assert got == {"letters": list("ABCDEF"), "lettersIn": True, "cells": 36, "out": 0}


def test_the_tour_opens_on_the_six_columns_of_the_template(browser: Any) -> None:
    with _studio(browser) as s:
        page = s.page
        _load_example(page, s.base)
        reveal(page, "[data-ls-tour]")  # PAGE RE-HOMED (item 12): Help ▸ Tour (was: the header's)
        page.click("[data-ls-tour]")
        assert _tour(page)[:2] == ("STEP 1 OF 7", "Start with your list")
        body = page.inner_text(".ls-tour")
    assert "A swimlane · B Unique ID · C task · D start · E finish · F complete" in body
    assert "B item" not in body


# ── a schedule's controls with scripting on (LODESTAR 2.5, stage C, sub-stage S) ─────────────
#
# The schedule's forms (its fields, the pair's target and switches) post as live calls; its
# selects choose at once; a choice made while a call is in flight waits its turn (the latest of a
# form's); a swap keeps a closed card, unsent text and the keyboard's place; a file dropped on a
# card lands in its slot; the tour waits for a slide. A slow answer is a server HELD BY AN EVENT.

#: The toast a queued choice dropped by an upload to its slot says (typed; LAW 1: the action and
#: the slot, never a field or a task).
DROPPED_BY_UPLOAD = "The choice waiting for PRIOR was not sent: a file was loaded into its slot."


def _live(s: Studio) -> Any:
    """The C-core file's no-script driver on this studio's server (its reader, its forms)."""
    return cc.Live(s.server, s.state, threading.current_thread())


def _posts(page: Any, base: str) -> list[tuple[str, str]]:
    """Every POST the page sends from now on: ``(path, body)``."""
    sent: list[tuple[str, str]] = []
    page.on(
        "request",
        lambda r: (
            sent.append((r.url[len(base) :], r.post_data or "")) if r.method == "POST" else None
        ),
    )
    return sent


def _until(page: Any, test: Any, what: str, timeout: float = 10.0) -> None:
    """Wait until ``test()`` holds (the server's own state), or fail naming ``what``."""
    end = time.monotonic() + timeout
    while not test():
        assert time.monotonic() < end, f"never: {what}"
        page.wait_for_timeout(50)


def _quiet(page: Any) -> None:
    page.wait_for_function(
        "() => !LSStudio.view.busy && (LSStudio.view.queue || []).length === 0"
        " && LSStudio.view.pendingToday === null",
        timeout=10_000,
    )
    page.wait_for_timeout(200)


def _hold(monkeypatch: pytest.MonkeyPatch, path: str) -> tuple[threading.Event, threading.Event]:
    """The server holds the FIRST studio call to ``path`` until the test lets it go — in its body
    read, before the session lock, so the browser really has a call in flight. ``(arrived,
    release)``."""
    arrived, release = threading.Event(), threading.Event()
    real = server_mod._Handler._json_body

    def held(self: Any, **kw: Any) -> dict[str, Any]:
        if self.path == path and not arrived.is_set():
            arrived.set()
            release.wait(timeout=20)
        return real(self, **kw)  # type: ignore[no-any-return]

    monkeypatch.setattr(server_mod._Handler, "_json_body", held)
    return arrived, release


def _schedule(s: Studio, *, mapped: bool = True, extras: tuple[str, ...] = ()) -> None:
    """A schedule on the Timeline (posted as a no-script browser does), then the page."""
    live = _live(s)
    cc._drop(live, "March.xml", cc.PRIOR_XML)
    if mapped:
        cc._choose(live, "list")
    for key in extras:
        live.press("/onepager/mapping", {"slot": "list", "add": key})
    s.page.goto(s.base + "/onepager")


def _pair(s: Studio, *, target: str = "", show: bool = False) -> None:
    """A mapped pair on Compare (a target, the slack switch on, as asked), then the page."""
    live = _live(s)
    cc._mapped_pair(live)
    if target:
        live.press("/onepager-compare/target", {"target": target})
    if show:
        live.press("/onepager-compare/slack", {"show": "on"})
    s.page.goto(s.base + "/onepager-compare")


def _lane(s: Studio) -> str:
    doc = s.state.onepager
    return "" if doc is None or doc.mapping is None else doc.mapping.lane


def _slack_state(s: Studio) -> tuple[int | None, bool]:
    doc = s.state.onepager_current
    return (
        (None, False)
        if doc is None or doc.slack is None
        else (doc.slack.target, doc.slack.show_slack)
    )


@pytest.mark.parametrize("verb", ["mapping", "target", "slack"])
def test_a_schedule_form_is_a_live_call_with_scripting_on(browser: Any, verb: str) -> None:
    """A schedule's form — its fields, the target, a switch — is a studio call: a ``POST
    /api/<verb>``, the session changed, no new document. Red before S: each navigated."""
    with _studio(browser) as s:
        page = s.page
        if verb == "mapping":
            _schedule(s, mapped=False)
        else:
            _pair(s, target="4" if verb == "slack" else "")
        loads, sent = _watch_loads(page), _posts(page, s.base)
        if verb == "mapping":
            page.evaluate(
                """([lane, flag]) => { document.getElementById('lsLane').value = lane;
                  document.getElementById('lsInclude').value = flag;
                  document.getElementById('lsFieldsForm').requestSubmit(); }""",
                [cc.LANE, cc.FLAG],
            )
            _until(page, lambda: _lane(s) == cc.LANE, "the fields chosen")
        elif verb == "target":
            reveal(
                page, "#lsTarget"
            )  # PAGE RE-HOMED (item 12): Data ▸ Driving slack… (was: the rail's)
            page.fill("#lsTarget", "4")
            page.click("#lsTargetSet")
            _until(page, lambda: _slack_state(s)[0] == 4, "the target set")
        else:
            reveal(
                page, "#lsShowSwitch"
            )  # PAGE RE-HOMED (item 12): Data ▸ Driving slack… (was: the rail's)
            page.click("#lsShowSwitch")
            _until(page, lambda: _slack_state(s)[1] is True, "the switch on")
        page.wait_for_timeout(300)
        assert _loads(page, loads) == 0
        assert [p for p, _b in sent] == [f"/api/{verb}"]


def test_a_one_button_form_with_a_hidden_field_posts_it_without_a_submitter(browser: Any) -> None:
    """Stage C's one-button forms carry their meaning in a HIDDEN field, never on the button: a
    browser that gives the submit no ``submitter`` still posts it whole."""
    with _studio(browser) as s:
        page = s.page
        _pair(s, target="4")
        page.evaluate(
            "() => Object.defineProperty(SubmitEvent.prototype, 'submitter',"
            " { get() { return undefined; }, configurable: true })"
        )
        reveal(
            page, "#lsShowSwitch"
        )  # PAGE RE-HOMED (item 12): Data ▸ Driving slack… (was: the rail's)
        loads, sent = _watch_loads(page), _posts(page, s.base)
        page.click("#lsShowSwitch")
        _until(page, lambda: _slack_state(s)[1] is True, "the switch on")
        assert _loads(page, loads) == 0
        assert [(p, json.loads(b).get("show")) for p, b in sent] == [("/api/slack", "on")]


def test_a_pointer_choice_on_an_auto_select_is_one_call_at_once(browser: Any) -> None:
    """A choice from the list (Playwright's ``select_option``: the value set and ``change`` fired,
    no key pressed) commits at once: ONE call, ONE step, no button pressed."""
    with _studio(browser) as s:
        page = s.page
        _schedule(s)
        # PAGE RE-HOMED (item 12): a MAPPED schedule's card is in Data ▸ Excel columns… (was:
        # the rail's "1 · The list"); an unmapped one's stays in the side panel (required)
        reveal(page, "#lsLane")
        steps, sent = len(s.state.history.past), _posts(page, s.base)
        page.select_option("#lsLane", cc.PHASE)
        _until(page, lambda: _lane(s) == cc.PHASE, "the swimlane chosen")
        _quiet(page)
        assert [p for p, _b in sent] == ["/api/mapping"]
        assert [x.label for x in s.state.history.past[steps:]] == ["Swimlane field chosen"]


@pytest.mark.parametrize("then", ["blur", "enter"])
def test_arrow_keys_on_an_auto_select_are_one_step_on_blur_or_enter(
    browser: Any, then: str
) -> None:
    """Three ArrowDown on a closed select move its value three times and send NOTHING; leaving it
    (Tab) or Enter sends ONE call — one step in the log, the value the keys reached. UNVERIFIED
    beyond headless Chromium on Linux (a closed select on an arrow key in Chrome / Edge on
    Windows and macOS)."""
    with _studio(browser) as s:
        page = s.page
        _schedule(s, mapped=False)
        steps, sent = len(s.state.history.past), _posts(page, s.base)
        page.focus("#lsLane")
        for _ in range(3):
            page.keyboard.press("ArrowDown")
        page.wait_for_timeout(400)
        assert page.input_value("#lsLane") == cc.AREA and sent == []
        page.keyboard.press("Tab" if then == "blur" else "Enter")
        _until(page, lambda: _lane(s) == cc.AREA, "the swimlane chosen")
        _quiet(page)
        assert [p for p, _b in sent] == ["/api/mapping"]
        assert [x.label for x in s.state.history.past[steps:]] == ["Swimlane field chosen"]


def test_an_auto_selects_button_is_hidden_with_scripting_on_and_submits_with_it_off(
    browser: Any,
) -> None:
    """ "Apply fields" and "Add field" stand for the selects' own commit: hidden with scripting
    on, and with it off the very buttons that submit the forms."""
    with _studio(browser) as s:
        _schedule(s, mapped=False)
        assert s.page.is_hidden("#lsApply") and s.page.is_hidden("#lsAddGo")
        off = browser.new_context(java_script_enabled=False)
        try:
            tab = off.new_page()
            tab.goto(s.base + "/onepager")
            assert tab.is_visible("#lsApply") and tab.is_visible("#lsAddGo")
            tab.select_option("#lsLane", cc.LANE)
            tab.select_option("#lsInclude", cc.FLAG)
            with tab.expect_navigation():
                tab.click("#lsApply")
            assert _lane(s) == cc.LANE
            tab.select_option("#lsAdd", cc.PHASE)
            with tab.expect_navigation():
                tab.click("#lsAddGo")
            doc = s.state.onepager
            assert doc is not None and doc.mapping is not None
            assert doc.mapping.extras == (cc.PHASE,)
        finally:
            off.close()


def _while_a_title_is_held(
    s: Studio, monkeypatch: pytest.MonkeyPatch
) -> tuple[threading.Event, list[tuple[str, str]]]:
    """A mapped schedule on the Timeline and a title call the server holds: in flight."""
    arrived, release = _hold(monkeypatch, "/api/title")
    _schedule(s)
    # PAGE RE-HOMED (item 12): the mapped schedule's card is Data ▸ Excel columns… and the title
    # Format ▸ Title… (was: both in the rail) — the card's pane opened FIRST, the title's pane
    # last, so the choices below are made in the card while the title's call is in flight
    reveal(s.page, "#lsLane")
    s.page.evaluate("() => { window.__card = document.getElementById('lsPaneColumns'); }")
    reveal(s.page, "#lsTitle")
    sent = _posts(s.page, s.base)
    s.page.fill("#lsTitle", "Held title")
    s.page.press("#lsTitle", "Enter")
    assert arrived.wait(timeout=10), "the title call never reached the server"
    assert s.page.evaluate("() => LSStudio.view.busy") is True
    reveal(s.page, "#lsLane", settle=False)  # back to the card, the title's call in flight
    return release, sent


def test_a_choice_made_while_a_call_is_in_flight_is_not_lost(
    browser: Any, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A field added while a title call is in flight waits its turn and lands after it: both
    changes, two steps, in that order. Red before S: the choice was dropped without a word."""
    with _studio(browser) as s:
        release, sent = _while_a_title_is_held(s, monkeypatch)
        s.page.select_option("#lsAdd", cc.PHASE)
        s.page.wait_for_timeout(200)
        release.set()
        _until(s.page, lambda: s.state.onepager_title == "Held title", "the title")
        _quiet(s.page)
        doc = s.state.onepager
        assert doc is not None and doc.mapping is not None and doc.mapping.extras == (cc.PHASE,)
        assert [x.label for x in s.state.history.past[-2:]] == [
            "Slide title changed",
            "A field added",
        ]
        assert [p for p, _b in sent] == ["/api/title", "/api/mapping"]


def test_the_latest_of_two_submissions_of_one_form_wins_while_busy(
    browser: Any, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Two choices on ONE form while a call is in flight: the LATEST is sent, once."""
    with _studio(browser) as s:
        release, sent = _while_a_title_is_held(s, monkeypatch)
        s.page.select_option("#lsLane", cc.PHASE)
        s.page.select_option("#lsLane", cc.AREA)
        s.page.wait_for_timeout(200)
        release.set()
        _until(s.page, lambda: s.state.onepager_title == "Held title", "the title")
        _quiet(s.page)
        assert _lane(s) == cc.AREA
        assert [p for p, _b in sent] == ["/api/title", "/api/mapping"]
        assert s.state.history.past[-1].label == "Swimlane field chosen"


def test_a_choice_queued_before_an_upload_to_its_slot_is_dropped_with_a_word(
    browser: Any, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """A choice for PRIOR waits behind a call in flight; a file is then loaded into PRIOR: the
    choice is NOT sent onto the file that replaced its schedule, and one toast says so — the
    action and the slot, never a field. Red before S: nothing was queued, the choice was lost
    without a word."""
    arrived, release = _hold(monkeypatch, "/api/title")
    with _studio(browser) as s:
        page = s.page
        _pair(s)
        sent = _posts(page, s.base)
        reveal(page, "#lsTitle")  # PAGE RE-HOMED (item 12): Format ▸ Title… (was: the rail's)
        page.fill("#lsTitle", "Held title")
        page.press("#lsTitle", "Enter")
        assert arrived.wait(timeout=10)
        # PAGE RE-HOMED (item 12): the mapped pair's cards are Data ▸ Excel columns…, the PRIOR
        # slot's upload File ▸ Open… (was: both in the rail's "1 · The two lists")
        reveal(page, "#lsLanePrior", settle=False)  # the title's call still in flight
        page.select_option("#lsLanePrior", cc.PHASE)
        page.wait_for_timeout(200)
        nxt = tmp_path / "May.xml"
        nxt.write_bytes(cc.PRIOR_XML)
        page.set_input_files("#lsFilePrior", str(nxt))
        _until(page, lambda: (s.state.onepager_prior or op_none).source == "May.xml", "the upload")
        release.set()
        _quiet(page)
        toasts = page.eval_on_selector_all(".aismat-toast__msg", "ns => ns.map(n => n.textContent)")
        assert DROPPED_BY_UPLOAD in toasts, toasts
        assert "/api/mapping" not in [p for p, _b in sent]
        prior = s.state.onepager_prior
        assert prior is not None and prior.mapping is not None and prior.mapping.lane == cc.LANE


#: What a choice made WHILE its slot's schedule is being replaced or moved is told (typed; LAW 1:
#: the action and the slot, never a field or a task).
DROPPED_IN_FLIGHT = {
    "undo": "The choice waiting for the Timeline's schedule was not sent: Undo was sent first.",
    "swap": "The choice waiting for PRIOR was not sent: the two slots were swapped first.",
    "upload": (
        "The choice waiting for the Timeline's schedule was not sent:"
        " a file was loaded into its slot."
    ),
}


def _hold_upload(
    monkeypatch: pytest.MonkeyPatch, path: str
) -> tuple[threading.Event, threading.Event]:
    """As :func:`_hold`, for the FIRST upload to ``path`` (its multipart read)."""
    arrived, release = threading.Event(), threading.Event()
    real = server_mod._Handler._upload

    def held(self: Any) -> tuple[dict[str, str], str | None, bytes]:
        if self.path == path and not arrived.is_set():
            arrived.set()
            release.wait(timeout=20)
        return real(self)

    monkeypatch.setattr(server_mod._Handler, "_upload", held)
    return arrived, release


@pytest.mark.parametrize("move", ["undo", "swap", "upload"])
def test_a_choice_made_while_its_slots_schedule_is_replaced_is_dropped_with_a_word(
    browser: Any, monkeypatch: pytest.MonkeyPatch, tmp_path: Path, move: str
) -> None:
    """A choice made on a card WHILE an undo, a swap or an upload that replaces or moves that
    card's schedule is in flight is NOT sent after it lands — it would change a schedule other
    than the one it was made on — and one toast says so: the action and the slot. Red before the
    fix: the choice waited, then landed on the schedule the undo restored / the swap moved in, with
    no word; beside an upload it was sent at once and the server then refused the FILE ("the list
    slot changed while it was read") — the analyst's upload lost (verifier S-verify, SV-1)."""
    with _studio(browser) as s:
        page = s.page
        if move == "swap":
            _pair(s)
            moved_from = (s.state.onepager_prior or op_none).source
        else:
            live = _live(s)
            cc._drop(live, "March.xml", cc.PRIOR_XML)
            cc._choose(live, "list")
            if move == "undo":
                cc._drop(live, "May.xml", cc.CURRENT_XML)  # keeps March.xml's fields (A1)
            page.goto(s.base + "/onepager")
        if move == "upload":  # held only now: the set-up loads its schedule the same way
            arrived, release = _hold_upload(monkeypatch, "/onepager/upload")
        else:
            arrived, release = _hold(monkeypatch, "/api/" + move)
        # PAGE RE-HOMED (item 12): a mapped schedule's card is Data ▸ Excel columns…, the swap
        # Data ▸ Swap, the upload File ▸ Open… (was: all in the rail) — the card's pane open
        # first; the swap and the upload are reached without closing it
        reveal(page, "#lsLanePrior" if move == "swap" else "#lsLane")
        sent = _posts(page, s.base)
        if move == "undo":
            page.evaluate("() => document.activeElement && document.activeElement.blur()")
            page.keyboard.press("Control+z")
        elif move == "swap":
            reveal(page, "form[action='/onepager-compare/swap'] button")
            page.click("form[action='/onepager-compare/swap'] button")
        else:
            nxt = tmp_path / "May.xml"
            nxt.write_bytes(cc.CURRENT_XML)
            page.set_input_files("#lsFile", str(nxt))
        assert arrived.wait(timeout=10), f"the {move} never reached the server"
        reveal(page, "#lsLanePrior" if move == "swap" else "#lsLane", settle=False)
        page.select_option("#lsLanePrior" if move == "swap" else "#lsLane", cc.PHASE)
        page.wait_for_timeout(200)
        release.set()
        if move == "upload":
            _until(page, lambda: (s.state.onepager or op_none).source == "May.xml", "the upload")
        _quiet(page)
        toasts = page.eval_on_selector_all(".aismat-toast__msg", "ns => ns.map(n => n.textContent)")
        assert DROPPED_IN_FLIGHT[move] in toasts, toasts
        assert "/api/mapping" not in [p for p, _b in sent]
        if move == "swap":
            prior, current = s.state.onepager_prior, s.state.onepager_current
            assert prior is not None and current is not None
            assert prior.source != moved_from, "the swap did not land"
            assert [d.mapping.lane for d in (prior, current) if d.mapping] == [cc.LANE, cc.LANE]
        else:
            doc = s.state.onepager
            assert doc is not None and doc.mapping is not None
            assert (doc.source, doc.mapping.lane) == (
                "March.xml" if move == "undo" else "May.xml",
                cc.LANE,
            )


def test_queued_choices_on_two_forms_are_sent_in_the_order_they_were_first_made(
    browser: Any, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Two DIFFERENT forms wait behind a call in flight: they are sent in the order the analyst
    made them — the history log and Undo walk them in that order. (The mutant that puts the
    newest form first survived every other test: verifier S-verify, SV-2.)"""
    with _studio(browser) as s:
        release, sent = _while_a_title_is_held(s, monkeypatch)
        s.page.select_option("#lsLane", cc.PHASE)  # lsFieldsForm, first
        s.page.select_option("#lsAdd", cc.AREA)  # lsAddForm, second
        s.page.wait_for_timeout(200)
        release.set()
        _until(s.page, lambda: s.state.onepager_title == "Held title", "the title")
        _quiet(s.page)
        assert [x.label for x in s.state.history.past[-3:]] == [
            "Slide title changed",
            "Swimlane field chosen",
            "A field added",
        ]
        assert [p for p, _b in sent] == ["/api/title", "/api/mapping", "/api/mapping"]


class _NoDoc:
    source = ""


op_none = _NoDoc()


def test_an_open_panel_a_closed_card_and_unsent_text_survive_a_swap(browser: Any) -> None:
    """What the analyst left stands through a swap: a card they CLOSED stays closed (the server
    renders it open), a panel they opened stays open, and text typed and not sent stays typed."""
    with _studio(browser) as s:
        page = s.page
        _pair(s)
        page.evaluate(
            """() => { document.getElementById('lsFieldsPrior').open = false;
              document.getElementById('lsLeftOutCurrent').open = false; }"""
        )
        reveal(
            page, "#lsTarget"
        )  # PAGE RE-HOMED (item 12): Data ▸ Driving slack… (was: the rail's)
        page.fill("#lsTarget", "15")
        _act(page, "title", {"title": "Swapped"})
        assert _state(page)["title"] == "Swapped"  # the regions were swapped
        got = page.evaluate(
            """() => [document.getElementById('lsFieldsPrior').open,
              document.getElementById('lsFieldsCurrent').open,
              document.getElementById('lsLeftOutCurrent').open,
              document.getElementById('lsTarget').value]"""
        )
        assert got == [False, True, False, "15"]


@pytest.mark.parametrize("control", ["a-chip", "the-clear"])
def test_focus_stays_in_the_card_after_a_control_that_is_gone(browser: Any, control: str) -> None:
    """Keyboard only: Enter on a control the change makes vanish — a chip's Remove, "Clear the
    target" — leaves the keyboard in the card or section (the next chip; the target's box), never
    on the page's BODY."""
    with _studio(browser) as s:
        page = s.page
        if control == "a-chip":
            _schedule(s, extras=("std:Actual Start", cc.PHASE))
            first, then = (f"lsRm-{k.encode().hex()}" for k in ("std:Actual Start", cc.PHASE))
            reveal(
                page, f"#{first}"
            )  # PAGE RE-HOMED (item 12): Data ▸ Excel columns… (was: the rail's)
            page.focus(f"#{first}")
            page.keyboard.press("Enter")
            _until(page, lambda: len(s.state.onepager.mapping.extras) == 1, "the chip removed")  # type: ignore[union-attr]
        else:
            _pair(s, target="4")
            then = "lsTarget"
            reveal(
                page, "#lsTargetClear"
            )  # PAGE RE-HOMED (item 12): Data ▸ Driving slack… (was: the rail's)
            page.focus("#lsTargetClear")
            page.keyboard.press("Enter")
            _until(page, lambda: _slack_state(s)[0] is None, "the target cleared")
        _quiet(page)
        assert page.evaluate("() => document.activeElement.id") == then


def test_focus_stays_on_a_switch_after_it_flips(browser: Any) -> None:
    """Keyboard only: Enter on "Show driving slack" turns it on, and the keyboard stays on the
    switch — now "Hide driving slack"."""
    with _studio(browser) as s:
        page = s.page
        _pair(s, target="4")
        reveal(page, "#lsShowSwitch")  # PAGE RE-HOMED (item 12): Data ▸ Driving slack…
        page.focus("#lsShowSwitch")
        page.keyboard.press("Enter")
        _until(page, lambda: _slack_state(s)[1] is True, "the switch on")
        _quiet(page)
        assert page.evaluate(
            "() => [document.activeElement.id, document.activeElement.textContent.trim()]"
        ) == [
            "lsShowSwitch",
            "Hide driving slack",
        ]


_DROP_BYTES = """async ([b64, name, selector]) => {
  const bytes = Uint8Array.from(atob(b64), c => c.charCodeAt(0));
  const data = new DataTransfer();
  data.items.add(new File([bytes], name, {type: 'text/xml'}));
  document.querySelector(selector).dispatchEvent(new DragEvent('drop',
    {dataTransfer: data, bubbles: true, cancelable: true}));
}"""


@pytest.mark.parametrize("slot", ["list", "prior", "current"])
def test_a_file_dropped_on_a_slots_card_lands_in_that_slot(browser: Any, slot: str) -> None:
    """A real ``drop`` with a File on a schedule's card (its counts line) uploads through ITS
    slot's form. Red before S on Compare (a card was no drop zone); the Timeline took a drop
    anywhere already."""
    import base64

    with _studio(browser) as s:
        page = s.page
        if slot == "list":
            _schedule(s)
        else:
            _pair(s)
        card = cc.CARD[slot]
        data = base64.b64encode(cc.CURRENT_XML).decode("ascii")
        page.evaluate(_DROP_BYTES, [data, "Dropped.xml", f"#{card} .ls-sched-counts"])
        docs = {"list": lambda: s.state.onepager, "prior": lambda: s.state.onepager_prior}
        docs["current"] = lambda: s.state.onepager_current
        _until(page, lambda: (docs[slot]() or op_none).source == "Dropped.xml", "the drop landed")
        others = [d() for k, d in docs.items() if k != slot and d() is not None]
        assert all(d.source != "Dropped.xml" for d in others)


def test_the_tour_opens_over_the_first_slide_and_never_over_a_schedule_with_no_fields_chosen(
    browser: Any, tmp_path: Path
) -> None:
    """A schedule loaded with no fields chosen draws no slide: the tour does not start over it.
    The fields chosen draw the session's first slide — and the tour starts there, at STEP 2.
    Red before S: it opened over the unmapped schedule."""
    with _studio(browser, tour_seen=False) as s:
        page = s.page
        page.goto(s.base + "/onepager")
        path = tmp_path / "March.xml"
        path.write_bytes(cc.PRIOR_XML)
        page.set_input_files("#lsFile", str(path))
        page.wait_for_function("() => (LSStudio.state().label || '').indexOf('March.xml') >= 0")
        page.wait_for_timeout(1200)  # past the 650-ms start
        assert page.is_hidden("#lsTour")
        page.evaluate(
            """([lane, flag]) => { document.getElementById('lsLane').value = lane;
              document.getElementById('lsInclude').value = flag;
              document.getElementById('lsFieldsForm').requestSubmit(); }""",
            [cc.LANE, cc.FLAG],
        )
        page.wait_for_selector("#lsTour:not([hidden])", timeout=5000)
        assert _tour(page)[:2] == ("STEP 2 OF 7", "Name the slide")


def test_a_repeated_field_name_posts_its_first_value_as_the_form_does(browser: Any) -> None:
    """A form that names a field twice means its FIRST value to the form door (``server._form``
    keeps ``v[0]``): the script sends the same. Red before S: it sent the last."""
    with _studio(browser) as s:
        page = s.page
        _load_example(page, s.base)
        page.evaluate(
            """() => { const f = document.createElement('form');
              f.action = '/onepager/title'; f.method = 'post'; f.id = 'lsTwice';
              f.innerHTML = '<input type=hidden name=title value=First>'
                + '<input type=hidden name=title value=Second><button id=lsTwiceGo>Go</button>';
              document.body.appendChild(f); }"""
        )
        page.click("#lsTwiceGo")
        _until(page, lambda: s.state.onepager_title in ("First", "Second"), "the title")
        assert s.state.onepager_title == "First"
