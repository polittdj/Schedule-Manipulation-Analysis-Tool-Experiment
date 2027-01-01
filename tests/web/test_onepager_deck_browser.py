"""POLARIS²'s two One-Pager pages SHOW THE DECK and PRINT IT, in Chromium (ADR-0612).

The pages are Marco's, so what ``tests/lodestar`` holds of his deck and his print holds here too.
This module drives them THROUGH POLARIS² all the same wherever the claim is LAW 1 or a number, or
where Marco's own test walks one page only: his session hangs on ``SessionState``, his marking is
AI Settings', his addresses begin with ``/onepager``, and a wire that lost one of these would be
seen here and nowhere else.

* a list of K slides is shown one at a time, by the pager and by the keys, on BOTH pages;
* a link is picked across slides, and each slide paints its own links, ghosts and arrows;
* PRINT is ONE MARKED LANDSCAPE SHEET PER SLIDE at every K: two strips that read the session's
  marking and ONE source line, read on the printed PDF (``_Paper``, std-lib: CI has no poppler);
* the slide shown survives a change; the browser's stores hold nothing of the list;
* LAW 1: the marks (a task, its swimlane, the FILE's name) reach the slide and the sheet as text, a
  sentinel in an unselected column reaches neither.

The session is filled through the upload's own action on Marco's session (:func:`load`); the page
is opened by :func:`studio`. Three neighbours use both (the deck render, the page space, the list's
own page).
"""

from __future__ import annotations

import contextlib
import datetime as dt
import html
import json
import random
import re
import socket
import sys
import threading
import time
from collections.abc import Iterator
from pathlib import Path
from typing import Any

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lodestar"))
import test_lodestar_print_guard_browser as pg
import test_lodestar_print_sheets_browser as ps
import test_lodestar_studio_browser as sb
from lodestar_menus_kit import close_panes, reveal

from reports import page_space_population as pop
from schedule_forensics.ai import AIConfig, Classification
from schedule_forensics.web import onepager as page_timeline
from schedule_forensics.web import onepager_actions as act
from schedule_forensics.web import onepager_compare as page_compare
from schedule_forensics.web.app import SessionState, create_app
from schedule_forensics.web.htmlkit import CUI_MARKING, UNCLASSIFIED_MARKING
from web.browser_chrome import chrome_kwargs
from web.marco_kit import fix_clock, marco_of
from web.onepager_twin import twin_xlsx

#: The cases, by the population's own names, and the K each needs.
TIMELINE_K1 = "timeline-008-full-span+links"
COMPARE_K1 = "compare-039-one-word+links+renames"
TIMELINE_K2 = "timeline-005-dense+long-tasks"  # 64 + 46 of 110
COMPARE_K3 = "compare-068-many-lanes+long-lanes"  # 36 + 32 + 29 of 97
TIMELINE_LINKS = "timeline-017-capacity+links"  # K 2, a link on slide 1 and one across slides
TIMELINE_LATER = "timeline-014-many-lanes+long-lanes+links"  # K 2, its one drawn link on slide 2
BOTH = pytest.mark.parametrize("ident", [TIMELINE_K2, COMPARE_K3], ids=["timeline", "compare"])
VIEWS = ("dark", "bright", "contrast", "console")
TODAY = dt.date(2027, 5, 1)
#: The computer's date, as every source line here says it.
CLOCK = dt.date(2027, 9, 1)
HEAD6 = ("Swimlane Name", "Unique ID", "Task", "Start", "Finish", "Complete")
#: The five marks in a TASK and its SWIMLANE (with a ``</script>``: the page's boot block is a
#: script), and in a FILE's name (no slash: the server keeps a name's last path segment).
MARKS = 'Area & "Team" </script><b>\'s'
FILE_MARKS = 'Area & "Team" <b>\'s.xlsx'
#: :data:`MARKS` with each mark replaced by a letter: the control's swimlane and task (the same
#: lengths and word breaks, so the control is the same deck).
PLAIN = "Area n xTeamx xxscriptxxbxxs"

_KEYS = "() => [...document.querySelectorAll('#lsSlide [data-key]')].map(g => g.dataset.key)"
_SUB = (
    "() => [...document.querySelectorAll('#lsSlide text.lss-sub')]"
    ".map(t => t.textContent).join(' ')"
)
_HELD = (
    "() => { if (!window.LSStudio) return false; const S = LSStudio.state();"
    " return !!S.pages || (S.continued || []).length < 2; }"
)


# ── serving and opening ───────────────────────────────────────────────────────────────────────


def _case(ident: str) -> pop.Case:
    return next(c for c in (*pop.timeline_cases(), *pop.compare_cases()) if c.ident == ident)


def load(st: Any, case: pop.Case) -> None:
    """``case``'s list(s), register and links into ``st`` (Marco's session), every step through
    the product's own action — the steps of ``page_space_population.session``."""
    st.onepager_today = case.today
    rng = random.Random(f"ADR-0545 links {case.ident}")
    if case.kind == "timeline":
        act.load_list(st, case.files[0], pop.workbook(case.rows), max_bytes=pop.MB)
        assert st.onepager is not None and not st.onepager_is_error, st.onepager_msg
        page, keys = "onepager", [key for key, *_ in page_timeline.linkable_items(st)]
    else:
        act.load_compare(st, "prior", case.files[0], pop.workbook(case.prior), max_bytes=pop.MB)
        act.load_compare(st, "current", case.files[1], pop.workbook(case.rows), max_bytes=pop.MB)
        assert st.onepager_prior is not None and st.onepager_current is not None
        assert not st.onepager_compare_is_error, st.onepager_compare_msg
        page, keys = "compare", [key for key, *_ in page_compare.linkable_rows(st)]
    if case.risks:
        act.load_risks(st, page, "risks.xlsx", pop._risk_workbook(case.risks), max_bytes=pop.MB)
    pop._add_links(st, page, keys, rng, case.links)


def session(case: pop.Case | None = None, *, unclassified: bool = False) -> SessionState:
    """A POLARIS² session on :data:`CLOCK` holding ``case``, CUI unless ``unclassified``."""
    st = SessionState()
    if unclassified:
        st.ai_config = AIConfig(classification=Classification.UNCLASSIFIED)
    fix_clock(st, CLOCK)
    if case is not None:
        load(marco_of(st), case)
    return st


def _where(kind: str) -> str:
    return "/onepager" if kind == "timeline" else "/onepager-compare"


@contextlib.contextmanager
def serving(st: SessionState) -> Iterator[str]:
    """POLARIS² itself on a free port, holding ``st``."""
    import uvicorn

    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        port = int(s.getsockname()[1])
    config = uvicorn.Config(create_app(st), host="127.0.0.1", port=port, log_level="error")
    server = uvicorn.Server(config)
    thread = threading.Thread(target=server.run, daemon=True)
    thread.start()
    for _ in range(150):
        if server.started:
            break
        time.sleep(0.1)
    try:
        yield f"http://127.0.0.1:{port}"
    finally:
        server.should_exit = True
        thread.join(timeout=10)


@pytest.fixture(scope="module")
def browser() -> Iterator[Any]:
    pytest.importorskip("playwright", reason="playwright not installed (runtime stays stdlib-only)")
    from playwright.sync_api import sync_playwright

    pw = sync_playwright().start()
    b = pw.chromium.launch(**chrome_kwargs())
    yield b
    b.close()
    pw.stop()


@contextlib.contextmanager
def studio(
    browser: Any,
    st: SessionState,
    path: str = "/onepager",
    *,
    view: str = "dark",
    size: tuple[int, int] = (1500, 950),
    init: str = "",
    patch: ps.Patch = (),
) -> Iterator[Any]:
    """A fresh browser page on ``path`` of POLARIS² holding ``st``, its deck in hand. ``patch``
    rewrites a static file as it is SERVED (``(name, old, new)``, each anchor asserted present): a
    mutation of what the browser runs, never of the file. A page error fails the test."""
    with serving(st) as base:
        ctx = browser.new_context(
            viewport={"width": size[0], "height": size[1]}, reduced_motion="reduce"
        )
        ctx.add_init_script(
            f"{init}\ntry {{ localStorage.setItem('lodestar-view', '{view}');"
            " sessionStorage.setItem('lodestar-tour-seen', '1'); } catch (e) {}"
        )
        page = ctx.new_page()
        errors: list[str] = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        landed: list[str] = []

        def rewrite(route: Any) -> None:
            answer = route.fetch()
            body, name = answer.text(), route.request.url.split("?")[0].rsplit("/", 1)[1]
            for file, old, new in patch:
                if file == name and old in body:
                    landed.append(old)
                    body = body.replace(old, new)
            route.fulfill(response=answer, body=body)

        for name in {name for name, _old, _new in patch}:
            page.route(re.compile(rf"/static/{re.escape(name)}(\?|$)"), rewrite)
        try:
            page.goto(base + path)
            assert sorted(landed) == sorted(old for _n, old, _new in patch), "an anchor moved"
            settled(page)
            yield page
            assert errors == [], errors
        finally:
            ctx.close()


def settled(page: Any) -> None:
    """The studio runs, holds every slide of its list, and the slide's faces are in."""
    page.wait_for_function(_HELD)
    page.evaluate(
        "() => document.fonts.ready.then(() => new Promise(r => requestAnimationFrame(() =>"
        " requestAnimationFrame(() => r(true)))))"
    )


def deck(page: Any) -> list[dict[str, Any]]:
    """Every slide's layout as the studio holds it."""
    found = page.evaluate("() => LSStudio.state().pages || [LSStudio.state().layout]")
    return [dict(one) for one in found]


def keys_of(layout: dict[str, Any]) -> list[str]:
    return [str(it["key"]) for it in layout["items"] if it.get("key")]


def label(page: Any) -> str:
    return str(page.text_content("#lsPageOf"))


def shows(page: Any, pages: list[dict[str, Any]], k: int) -> None:
    """The slide box paints slide ``k`` (from 1) of ``pages``: the count says so, the painted keys
    are that page's in its order, as many items as it has, and its subtitle's own mark."""
    total, one = len(pages), pages[k - 1]
    assert label(page) == f"Slide {k} of {total}"
    assert page.evaluate(_KEYS) == keys_of(one), (k, "keys")
    assert page.locator("#lsSlide g.lss-item").count() == len(one["items"]), (k, "items")
    assert page.evaluate(_SUB).endswith(f"slide {k} of {total}"), (k, "subtitle")


def to_slide(page: Any, k: int) -> None:
    """Forward with the pager's own button to slide ``k`` (from 1)."""
    while not label(page).startswith(f"Slide {k} of "):
        page.click("#lsPageNext")


def act_on(page: Any, verb: str, fields: dict[str, Any]) -> None:
    """One studio call, and its answer applied."""
    assert sb._act(page, verb, fields) is not None, (verb, fields)


# ── K slides: the pager ───────────────────────────────────────────────────────────────────────

#: The pager as built. Each button: ``[tag, aria-label, glyph, type, hint]``.
_PAGER = """() => {
  const bar = document.getElementById('lsPager');
  const one = (id) => { const b = document.getElementById(id);
    return [b.tagName, b.getAttribute('aria-label'), b.textContent, b.getAttribute('type'),
            b.title]; };
  return {after: bar.previousElementSibling.id, role: bar.getAttribute('role'),
    label: bar.getAttribute('aria-label'), children: [...bar.children].map(c => c.id),
    prev: one('lsPagePrev'), next: one('lsPageNext'),
    live: document.getElementById('lsPageOf').getAttribute('aria-live')};
}"""


@pytest.mark.parametrize(
    ("ident", "k"), [(TIMELINE_K2, 2), (COMPARE_K3, 3)], ids=["timeline", "compare"]
)
def test_the_pager_walks_the_deck(browser: Any, ident: str, k: int) -> None:
    """A deck of K slides, one at a time. NUMBERS: K is typed, the count reads "Slide k of K", and
    slide k painted is ``pages[k - 1]`` (its keys in order, its item count — a Compare page's
    keyless rows included — its subtitle's mark). Each button says what it does to the ear and
    under the pointer, and is off where it leads nowhere."""
    case = _case(ident)
    with studio(browser, session(case), _where(case.kind)) as page:
        pages = deck(page)
        assert len(pages) == k
        assert page.evaluate(_PAGER) == {
            "after": "lsSlideBox",
            "role": "group",
            "label": "Slides",
            "children": ["lsPagePrev", "lsPageOf", "lsPageNext"],
            "prev": ["BUTTON", "Previous slide", "\u2039", "button", "Previous slide"],
            "next": ["BUTTON", "Next slide", "\u203a", "button", "Next slide"],
            "live": "polite",
        }
        for at in range(1, k + 1):  # forward, slide by slide
            shows(page, pages, at)
            assert page.is_disabled("#lsPagePrev") is (at == 1)
            assert page.is_disabled("#lsPageNext") is (at == k)
            if at < k:
                page.click("#lsPageNext")
        for at in range(k - 1, 0, -1):  # and back
            page.click("#lsPagePrev")
            shows(page, pages, at)


def test_a_deck_whose_slides_never_arrive_shows_slide_one_and_prints_none_of_it(
    browser: Any,
) -> None:
    """The page asks ``/onepager/api/state`` for its slides after it has opened. With that answer
    lost it paints slide 1 and builds no pager; and its print is ONE sheet, marked twice, that
    says the deck was not loaded — never slide 1 alone as if it were the whole list (LAW 1)."""
    case = _case(TIMELINE_K2)
    st = session(case)
    with serving(st) as base:
        page, ctl = ps.open_unheld(browser, base + "/onepager", "lost")
        page.wait_for_selector("#lsSlide svg")
        painted = page.evaluate(_KEYS)
        first = page.evaluate("() => LSStudio.state().layout")
        pagers = page.locator("#lsPager").count()
        faults = ps.not_loaded_faults(ps.browser_print(page), CUI_MARKING)
        page.context.close()
    assert ctl["asks"] >= 1
    assert painted == keys_of(first) and len(painted) == 64 and pagers == 0
    assert faults == []


# ── the keys ──────────────────────────────────────────────────────────────────────────────────

#: The four modifiers; each is somebody else's shortcut with an arrow or a page key (Alt + ← is
#: the browser's Back, Control + PageDown its next tab).
MODIFIERS = ("Shift", "Control", "Alt", "Meta")
#: Every ``keydown`` after the page's own listener has seen it: ``[key, defaultPrevented]``.
_LATE_KEYS = (
    "() => { window.__keys = []; window.addEventListener('keydown', (ev) =>"
    " window.__keys.push([ev.key, ev.defaultPrevented])); }"
)
_BLUR = "() => document.activeElement && document.activeElement.blur()"


def taken(page: Any, key: str) -> bool:
    """Press ``key`` (a modifier may stand before it) and say whether the page TOOK it: a key that
    is not taken is left to the browser (a page key scrolls, Alt + ← goes back)."""
    page.evaluate("() => { window.__keys.length = 0; }")
    page.keyboard.press(key)
    seen = [row for row in page.evaluate("() => window.__keys") if row[0] == key.split("+")[-1]]
    assert len(seen) == 1, (key, seen)
    return bool(seen[0][1])


@BOTH
def test_the_keys_page_only_where_they_should(browser: Any, ident: str) -> None:
    """← / → walk the deck from the page, end to end and no further; NOT from a field; NOT with a
    modifier — Shift, Control, Alt or Meta, each alone: the count stays, the key is left to the
    browser and the page is still this page. PageUp / PageDown scroll the page from its body, and
    page the deck from the slide and from the pager."""
    case = _case(ident)
    with studio(browser, session(case), _where(case.kind)) as page:
        pages, url = deck(page), page.url
        k = len(pages)
        page.evaluate(_LATE_KEYS)
        for at in range(2, k + 1):
            assert taken(page, "ArrowRight"), at
            shows(page, pages, at)
        page.keyboard.press("ArrowRight")  # no wrap
        shows(page, pages, k)
        for at in range(k - 1, 0, -1):
            assert taken(page, "ArrowLeft"), at
            shows(page, pages, at)
        page.keyboard.press("ArrowLeft")
        shows(page, pages, 1)
        # a field keeps its keys
        reveal(page, "#lsFrom")
        page.focus("#lsFrom")
        before = page.input_value("#lsFrom")
        assert not taken(page, "ArrowRight") and label(page) == f"Slide 1 of {k}"
        assert page.input_value("#lsFrom") != before, "the select took the arrow"
        page.select_option("#lsFrom", "")
        close_panes(page)
        reveal(page, "#lsTitle")
        page.focus("#lsTitle")
        assert not taken(page, "ArrowRight") and label(page) == f"Slide 1 of {k}"
        close_panes(page)
        page.evaluate(_BLUR)
        # a modifier is somebody else's shortcut, with each key that pages
        for modifier in MODIFIERS:
            assert not taken(page, f"{modifier}+ArrowRight"), modifier
            assert label(page) == f"Slide 1 of {k}" and page.url == url, modifier
        page.focus("#lsSlideBox")
        for modifier in MODIFIERS:
            assert not taken(page, f"{modifier}+PageDown"), modifier
            assert label(page) == f"Slide 1 of {k}", modifier
        # the page keys: from the body they scroll the page, from the slide and the pager they page
        page.evaluate(_BLUR)
        page.click("#lsTakeaway")
        assert not taken(page, "PageDown") and label(page) == f"Slide 1 of {k}"
        for where in ("#lsSlideBox", "#lsPageNext"):
            page.focus(where)
            assert taken(page, "PageDown"), where
            shows(page, pages, 2)
            page.focus("#lsSlideBox" if where == "#lsSlideBox" else "#lsPagePrev")
            assert taken(page, "PageUp"), where
            shows(page, pages, 1)


@BOTH
def test_a_key_that_cannot_change_the_slide_is_left_to_the_browser(
    browser: Any, ident: str
) -> None:
    """A KEY IS TAKEN ONLY WHEN IT CHANGES THE SLIDE: on the last slide → and PageDown, on the
    first ← and PageUp, pressed with the focus on the slide, are the browser's — the page then
    scrolls, as it does for anybody else's page key."""
    case = _case(ident)
    with studio(browser, session(case), _where(case.kind)) as page:
        k = len(deck(page))
        page.evaluate(_LATE_KEYS)
        page.focus("#lsSlideBox")
        first = {key: taken(page, key) for key in ("ArrowLeft", "PageUp")}
        to_slide(page, k)
        page.focus("#lsSlideBox")
        last = {key: taken(page, key) for key in ("ArrowRight", "PageDown")}
        assert label(page) == f"Slide {k} of {k}"
    assert (first, last) == (
        {"ArrowLeft": False, "PageUp": False},
        {"ArrowRight": False, "PageDown": False},
    )


@pytest.mark.parametrize(
    ("ident", "size"),
    [
        (TIMELINE_K2, (1280, 720)),
        (TIMELINE_K2, (1500, 950)),
        (TIMELINE_K2, (1920, 1080)),
        (COMPARE_K3, (1920, 1080)),
        (COMPARE_K3, (1500, 950)),
    ],
    ids=[
        "timeline-1280x720",
        "timeline-1500x950",
        "timeline-1920x1080",
        "compare-1920x1080",
        "compare-1500x950",
    ],
)
def test_full_screen_pages_with_the_keys(browser: Any, ident: str, size: tuple[int, int]) -> None:
    """In the full-screen view the pager is covered and THE KEYS PAGE — on both pages, on a small
    screen and on wide ones: → and ←, and from anywhere PageDown / PageUp. The slide stands whole
    inside the window; Escape leaves it on the slide last shown."""
    case = _case(ident)
    painted = (
        "() => [...document.querySelectorAll('#lsFullBox [data-key]')].map(g => g.dataset.key)"
    )
    box = (
        "() => { const r = document.querySelector('#lsFullBox svg').getBoundingClientRect();"
        " return [r.left, r.top, r.right, r.bottom]; }"
    )
    covered = (
        "() => { const r = document.getElementById('lsPager').getBoundingClientRect();"
        " const e = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2);"
        " return !(e && e.closest('#lsPager')); }"
    )
    with studio(browser, session(case), _where(case.kind), size=size) as page:
        pages = deck(page)
        k = len(pages)
        page.click("[data-ls-full]")
        page.wait_for_selector("#lsFull:not([hidden])")
        left, top, right, bottom = page.evaluate(box)
        assert page.evaluate(covered)
        page.evaluate(_BLUR)
        for keys in (("ArrowRight", "ArrowLeft"), ("PageDown", "PageUp")):
            for at in range(1, k + 1):
                assert page.evaluate(painted) == keys_of(pages[at - 1]), (keys, at)
                assert label(page) == f"Slide {at} of {k}"
                if at < k:
                    page.keyboard.press(keys[0])
            for _ in range(k - 1):
                page.keyboard.press(keys[1])
        page.keyboard.press("PageDown")
        page.keyboard.press("Escape")
        assert page.is_hidden("#lsFull")
        shows(page, pages, 2)
    assert 0 <= left < right <= size[0] and 0 <= top < bottom <= size[1], (left, top, right, bottom)


@pytest.mark.parametrize("ident", [TIMELINE_K1, COMPARE_K1], ids=["timeline", "compare"])
def test_at_one_slide_no_key_is_the_pages(browser: Any, ident: str) -> None:
    """A list of ONE slide has nothing to page: →, ←, PageDown and PageUp are the browser's, on
    the page and in the full-screen view, and the slide stays the slide."""
    case = _case(ident)
    four = ("ArrowRight", "ArrowLeft", "PageDown", "PageUp")
    with studio(browser, session(case), _where(case.kind)) as page:
        before = page.evaluate(_KEYS)
        page.evaluate(_LATE_KEYS)
        on_page = [taken(page, key) for key in four]
        page.click("[data-ls-full]")
        page.wait_for_selector("#lsFull:not([hidden])")
        in_full = [taken(page, key) for key in four]
        assert page.locator("#lsPager").count() == 0
        assert page.evaluate(_KEYS) == before and len(before) > 0
    assert on_page == in_full == [False] * 4


# ── logic links and painted shapes on the slide shown ─────────────────────────────────────────

_RINGS = (
    "() => [document.querySelectorAll('#lsSlide .lss-ring.is-from').length,"
    " document.querySelectorAll('#lsSlide .lss-ring.is-to').length]"
)
_LINKS = (
    "() => [...document.querySelectorAll('#lsSlide .lss-shaft')]"
    ".map(g => [g.dataset.pred, g.dataset.succ, g.dataset.kind])"
)


def _pickable(page: Any, layout: dict[str, Any]) -> list[str]:
    """The slide's keys a link may join: those the page's own FROM list offers, each drawn once on
    this slide (a Compare slide also draws rows no link may join)."""
    offered = set(
        page.evaluate("() => [...document.getElementById('lsFrom').options].map(o => o.value)")
    )
    keys = keys_of(layout)
    return [key for key in keys if key in offered and keys.count(key) == 1]


@pytest.mark.parametrize("ident", [TIMELINE_LINKS, COMPARE_K3], ids=["timeline", "compare"])
def test_a_link_is_picked_across_slides(browser: Any, ident: str) -> None:
    """FROM on slide 1, TO on slide 2: both lists are set, each slide rings its own pick as it is
    shown, and after three more page changes one click still starts a new pair."""
    case = _case(ident)
    with studio(browser, session(case), _where(case.kind)) as page:
        pages = deck(page)
        first = _pickable(page, pages[0])[0]
        second, third = _pickable(page, pages[1])[:2]
        assert first not in keys_of(pages[1]) and not {second, third} & set(keys_of(pages[0]))

        def picked() -> list[str]:
            return [page.input_value("#lsFrom"), page.input_value("#lsTo")]

        page.mouse.click(*sb._centre(page, first))
        assert picked() == [first, ""] and page.evaluate(_RINGS) == [1, 0]
        page.click("#lsPageNext")
        shows(page, pages, 2)
        assert page.evaluate(_RINGS) == [0, 0]  # the FROM item is on the other slide
        page.mouse.click(*sb._centre(page, second))
        assert picked() == [first, second] and page.evaluate(_RINGS) == [0, 1]
        page.click("#lsPagePrev")
        assert page.evaluate(_RINGS) == [1, 0]
        hint = str(page.text_content("#lsHintText"))
        assert hint.startswith("From ") and " to " in hint
        for button in ("Next", "Prev", "Next"):
            page.click(f"#lsPage{button}")
        shows(page, pages, 2)
        page.mouse.click(*sb._centre(page, third))  # a click after a full pair starts a new one
        assert picked() == [third, ""] and page.evaluate(_RINGS) == [1, 0]


def test_each_slide_paints_its_own_links(browser: Any) -> None:
    """A deck whose one drawn link is on slide 2: each slide paints the links of ITS page
    (``pages[k].links``: 0, then 1 — typed), ends and type as the layout gives them."""
    with studio(browser, session(_case(TIMELINE_LATER))) as page:
        pages = deck(page)
        want = [[[ln["pred"], ln["succ"], ln["kind"]] for ln in one["links"]] for one in pages]
        assert [len(w) for w in want] == [0, 1]
        got = [page.evaluate(_LINKS)]
        page.click("#lsPageNext")
        shows(page, pages, 2)
        got.append(page.evaluate(_LINKS))
        page.click("#lsPagePrev")
        assert got == want and page.evaluate(_LINKS) == want[0]


#: What a Compare slide paints: ``[prior-position ghosts (bars), ghost diamonds, current bars,
#: current diamonds, arrow heads]``, counted in the slide box.
_SHAPES = """() => { const q = (s) => document.querySelectorAll('#lsSlide g.lss-item ' + s).length;
  return [q('rect.lss-ghost'), q('polygon.lss-ghost'), q('rect.lss-shape'), q('polygon.lss-shape'),
          q('.lss-movehead')]; }"""


def _shapes_of(layout: dict[str, Any]) -> list[int]:
    """The same five counts from the slide's own layout: each item with a prior position has a
    ghost, each with a current one a shape, each with an arrow a head — an oracle read from the
    DATA, never from the painter."""
    items = [it for it in layout["items"] if it.get("kind", "item") == "item"]
    ghost = [it for it in items if it["ghost_x0"] is not None]
    now = [it for it in items if it["x0"] is not None]
    return [
        sum(1 for it in ghost if not it["ghost_milestone"]),
        sum(1 for it in ghost if it["ghost_milestone"]),
        sum(1 for it in now if not it["milestone"]),
        sum(1 for it in now if it["milestone"]),
        sum(1 for it in items if it["arrow_x0"] is not None),
    ]


def test_a_compare_deck_paints_its_ghosts_bars_and_arrows_on_every_slide(browser: Any) -> None:
    """A Compare deck of three slides (36 + 32 + 29 of 97 rows), each slide paged to: the ghost
    bars, ghost diamonds, current bars, current diamonds and arrow heads drawn are the counts the
    slide's own layout holds — and slides 2 and 3 hold ghosts and arrows (not a vacuous witness)."""
    with studio(browser, session(_case(COMPARE_K3)), "/onepager-compare") as page:
        pages = deck(page)
        assert [len(one["items"]) for one in pages] == [36, 32, 29]
        wanted = [_shapes_of(layout) for layout in pages]
        for at in (2, 3):
            assert wanted[at - 1][0] + wanted[at - 1][1] > 0, (at, "no ghost on the slide")
            assert wanted[at - 1][4] > 0, (at, "no arrow on the slide")
        for at in range(1, 4):
            to_slide(page, at)
            assert page.evaluate(_SHAPES) == wanted[at - 1], (at, "painted shapes")


# ── print: one marked landscape sheet per slide (LAW 1) ───────────────────────────────────────

#: Every sheet the print has built — a deck's sheets, else the one slide's print zone: its laid-out
#: children in order, its strips, its source lines, the keys of its slide and its subtitle; and
#: ``texts``: how many texts its slide draws, and how many of them end outside the slide.
_SHEETS = """() => {
  const seen = (e) => getComputedStyle(e).visibility === 'visible'
    && getComputedStyle(e).display !== 'none' && e.getClientRects().length > 0;
  const deck = [...document.querySelectorAll('#lsPrintPages .ls-print-page')];
  return (deck.length ? deck : [...document.querySelectorAll('.ls-print-zone')]).map(s => ({
    order: [...s.children].filter(seen).map(c => c.classList.contains('ls-print-mark') ? 'mark'
      : c.classList.contains('ls-print-source') ? 'source'
      : c.id === 'lsSlide' || c.classList.contains('ls-print-host') ? 'slide' : c.className),
    marks: [...s.querySelectorAll('.ls-print-mark')].map(m => m.textContent.trim()),
    sources: [...s.querySelectorAll('.ls-print-source')].map(m => m.textContent),
    keys: [...s.querySelectorAll('[data-key]')].map(g => g.dataset.key),
    items: s.querySelectorAll('g.lss-item').length,
    links: s.querySelectorAll('.lss-shaft').length,
    sub: [...s.querySelectorAll('text.lss-sub')].map(t => t.textContent).join(' '),
    texts: (() => { const b = s.querySelector('svg').getBoundingClientRect();
      const t = [...s.querySelectorAll('svg text')].map(x => x.getBoundingClientRect())
        .filter(r => r.width > 0);
      const off = t.filter(r => r.left < b.left - 0.5 || r.right > b.right + 0.5);
      return [t.length, off.length]; })(),
    html: s.outerHTML, text: s.textContent,
    titles: [...s.querySelectorAll('g.lss-item > title')].map(t => t.textContent),
    tags: [...new Set([...s.querySelectorAll('*')].map(e => e.localName))].sort(),
  }));
}"""


def sheets_of(page: Any, source: str | None, k: int) -> list[dict[str, Any]]:
    """The sheets as the print builds them, asked for twice (a builder that stacked them would
    show), judged under print media: each slide between two strips, its ONE source line whole,
    seen and legible (``sb._source_problems``) — ``source`` ``None`` skips that judge — and every
    text of the slide inside it (one the painter could not measure runs past the edge). After the
    print nothing of them is left and the screen shows what it showed."""
    before = page.evaluate(_KEYS)
    page.evaluate("() => { for (const _ of [1, 2]) dispatchEvent(new Event('beforeprint')); }")
    assert sb._screen_problems(page) == []
    page.emulate_media(media="print")
    sheets = [dict(one) for one in page.evaluate(_SHEETS)]
    assert all(one["texts"][0] > 0 and one["texts"][1] == 0 for one in sheets), [
        one["texts"] for one in sheets
    ]
    if source is not None:
        assert sb._source_problems(page, source, k) == []
    page.emulate_media(media="null")
    page.evaluate("() => dispatchEvent(new Event('afterprint'))")
    assert page.locator("#lsPrintPages, .ls-print-source").count() == 0
    assert page.evaluate(_KEYS) == before
    return sheets


def _boxes(pdf: bytes) -> list[tuple[float, float]]:
    """Each sheet of a ``page.pdf()`` as ``(width, height)`` in points."""
    found = [[float(v) for v in b.split()] for b in re.findall(rb"/MediaBox\s*\[([^\]]*)\]", pdf)]
    assert len(found) == len(re.findall(rb"/Type\s*/Page[^s]", pdf)) >= 1
    return [(b[2] - b[0], b[3] - b[1]) for b in found]


@pytest.mark.parametrize(
    ("ident", "k", "line"),
    [
        (TIMELINE_K2, 2, "Source: list-005.xlsx · 110 items"),
        (
            COMPARE_K3,
            3,
            "Prior: prior-068.xlsx · Current: current-068.xlsx · 97 rows · moves in calendar days",
        ),
        (TIMELINE_K1, 1, "Source: list-008.xlsx · "),
        (COMPARE_K1, 1, "Prior: prior-039.xlsx · Current: current-039.xlsx · "),
    ],
    ids=["timeline-k2", "compare-k3", "timeline-k1", "compare-k1"],
)
@pytest.mark.parametrize("unclassified", [False, True], ids=["cui", "unclassified"])
def test_print_gives_every_slide_its_own_marked_sheet(
    browser: Any, ident: str, k: int, line: str, unclassified: bool
) -> None:
    """LAW 1, at every K (one slide included), on both pages, under both markings of AI Settings.
    Every sheet is the session's marking strip, the slide, ONE source line, the marking strip; the
    other marking is nowhere on it; sheet k draws slide k. READ ON THE PRINTED PDF as well, on
    Letter, A4, A5 and Letter at 130 % with background graphics off: K sheets, on each two strips
    that read the marking and the one line. The page's own print is LANDSCAPE, and no OTHER page
    of POLARIS² turns with it."""
    case = _case(ident)
    marking, other = CUI_MARKING, UNCLASSIFIED_MARKING
    if unclassified:
        marking, other = other, marking
    with studio(browser, session(case, unclassified=unclassified), _where(case.kind)) as page:
        pages = deck(page)
        assert len(pages) == k
        # AS SERVED: POLARIS²'s heartbeat repaints a page whose marking is not the session's, so
        # the sheets alone would hide a page that left the server under the wrong one
        served = re.findall(r"data-ls-mark[^>]*>([^<]+)<", page.request.get(page.url).text())
        assert {html.unescape(text) for text in served} == {marking}
        source = str(page.evaluate("() => LSStudio.state().source"))
        assert source.startswith(line)
        assert source.endswith(" · generated 2027-09-01 by POLARIS²")
        sheets = sheets_of(page, source, k)
        faults = {
            (paper, scale): ps.sheet_faults(ps.printed(page, paper, scale), marking, source, k)
            for paper, scale in (("Letter", 1.0), ("A4", 1.0), ("A5", 1.0), ("Letter", 1.3))
        }
        inks = ps.ink_faults(ps.printed(page, "Letter"), marking, k)
        turned = {fmt: _boxes(page.pdf(format=fmt)) for fmt in ("Letter", "A4")}
        elsewhere = None
        if ident == TIMELINE_K2:
            page.goto(page.url.replace("/onepager", "/help"))
            elsewhere = _boxes(page.pdf(format="Letter"))
    assert len(sheets) == k
    for at, sheet in enumerate(sheets):
        assert sheet["order"] == ["mark", "slide", "source", "mark"], (at, sheet["order"])
        assert sheet["marks"] == [marking, marking] and sheet["sources"] == [source], at
        assert other not in sheet["text"], (at, "the other marking is on the sheet")
        assert sheet["keys"] == keys_of(pages[at]) and sheet["items"] == len(pages[at]["items"])
        assert sheet["links"] == len(pages[at].get("links") or []), at
        assert k == 1 or sheet["sub"].endswith(f"slide {at + 1} of {k}"), at
    assert {at: found for at, found in faults.items() if found} == {} and inks == []
    for fmt, long_side in (("Letter", 792.0), ("A4", 842.0)):
        assert len(turned[fmt]) == k, (fmt, turned[fmt])
        for width, height in turned[fmt]:
            assert width > height and abs(width - long_side) < 2, (fmt, width, height)
    if elsewhere is not None:
        assert len(elsewhere) > 1 and all(w < h for w, h in elsewhere), elsewhere


def test_a_slide_without_a_source_prints_no_source_line(browser: Any) -> None:
    """The line is the server's word or nothing: with ``source`` emptied in every answer, each
    sheet still carries both strips and its slide, and NO source line — the script invents none."""
    with studio(browser, session(_case(TIMELINE_K2))) as page:
        emptied: list[int] = []

        def strip(route: Any) -> None:
            answer = route.fetch()
            body, n = re.subn(r'"source": ?"(?:[^"\\]|\\.)*"', '"source": ""', answer.text())
            emptied.append(n)
            route.fulfill(response=answer, body=body)

        page.route(re.compile(r"/onepager(\?|$)|/onepager/api/state"), strip)
        page.reload()
        settled(page)
        assert len(emptied) == 2 and all(emptied), emptied
        sheets = sheets_of(page, None, 2)
    assert [sheet["order"] for sheet in sheets] == [["mark", "slide", "mark"]] * 2
    assert [len(sheet["keys"]) for sheet in sheets] == [64, 46]


#: The server's own cap on a file's name (120), filled with the WIDEST glyphs a name can hold:
#: full-width ones (測 / 験) and the Latin capitals W / M. Two such names make the longest source
#: line the Compare page can be served; one, the Timeline's.
_CAP = act.SOURCE_NAME_MAX
WIDE_NAMES = {
    "full-width": ("測" * (_CAP - 5) + ".xlsx", "験" * (_CAP - 5) + ".xlsx"),
    "latin": ("W" * (_CAP - 5) + ".xlsx", "M" * (_CAP - 5) + ".xlsx"),
}
#: A landscape sheet's printable area inside the studio's 0.4-in margins, in CSS px (96 to the
#: inch): A5 is the narrowest of the papers the PDFs below are made on.
_PAGE_PX = {"Letter": (979, 739), "A4": (1046, 717), "A5": (717, 482)}


@pytest.mark.parametrize(
    ("kind", "glyphs", "n", "k"),
    [
        ("compare", "full-width", 5, 1),
        ("compare", "full-width", 130, 3),
        ("compare", "latin", 5, 1),
        ("compare", "latin", 130, 3),
        ("timeline", "latin", 5, 1),
    ],
    ids=[
        "compare-full-width-k1",
        "compare-full-width-k3",
        "compare-latin-k1",
        "compare-latin-k3",
        "timeline-latin-k1",
    ],
)
def test_a_source_line_at_the_name_cap_prints_whole_on_one_sheet_per_slide(
    browser: Any, kind: str, glyphs: str, n: int, k: int
) -> None:
    """THE SLIDE YIELDS THE HEIGHT, THE LINE IS NEVER CUT (LAW 1 at the server's own name cap).
    Files named with 120 of the widest glyphs give a source line that wraps to several rows; every
    sheet still carries both strips, its slide and the WHOLE line, inside the sheet, every
    character inked (``sb._source_problems``), on a page of each paper's printable shape — and the
    PDF of each has as many sheets as slides, each with its two strips that read the marking."""
    names = WIDE_NAMES[glyphs]
    assert all(len(name) == _CAP == 120 and act.source_name(name) == name for name in names)
    st = session()
    state = marco_of(st)
    state.onepager_today = TODAY
    book = twin_xlsx(_rows(n, marked=False), omit_blank=True)
    if kind == "timeline":
        act.load_list(state, names[0], book, max_bytes=pop.MB)
        names = names[:1]
    else:
        for slot, name in zip(("prior", "current"), names, strict=True):
            act.load_compare(state, slot, name, book, max_bytes=pop.MB)
    with studio(browser, st, _where(kind)) as page:
        pages = deck(page)
        source = str(page.evaluate("() => LSStudio.state().source"))
        assert len(pages) == k and all(name in source for name in names)  # whole, uncut
        for paper, (wide, tall) in _PAGE_PX.items():
            page.set_viewport_size({"width": wide, "height": tall})
            sheets = sheets_of(page, source, k)
            assert [sheet["keys"] for sheet in sheets] == [keys_of(one) for one in pages], paper
            printed = ps._Paper(ps.printed(page, paper)).sheets
            assert len(printed) == k, (paper, len(printed), "sheets for", k, "slides")
            for sheet in printed:
                read = [text for _a, _b, text in ps.strips(sheet, CUI_MARKING)]
                assert [ps._norm(t) for t in read] == [ps._norm(CUI_MARKING)] * 2, (paper, read)


@pytest.mark.parametrize("view", VIEWS)
def test_the_source_line_prints_in_an_ink_that_reads_on_white(browser: Any, view: str) -> None:
    """LAW 1 on paper, in each view: under print media every sheet's source line is in an ink of at
    least 4.5 : 1 on a white sheet (``sb._source_problems``). THE TWIN, in the page: the line given
    the view's own ink is refused by the same judge in the three dark views."""
    with studio(browser, session(_case(TIMELINE_K2)), view=view) as page:
        source = str(page.evaluate("() => LSStudio.state().source"))
        assert len(sheets_of(page, source, 2)) == 2
        # the print sets the view's inks aside, so the twin takes the screen's own
        ink = page.evaluate(
            "() => getComputedStyle(document.documentElement).getPropertyValue('--text-primary')"
        )
        page.add_style_tag(content=f".ls-print-source{{color:{ink}!important}}")
        page.evaluate("() => dispatchEvent(new Event('beforeprint'))")
        page.emulate_media(media="print")
        themed = sb._source_problems(page, source, 2)
        page.emulate_media(media="null")
    assert bool(themed) is (view != "bright"), (view, ink, themed)


def test_a_spanish_session_prints_the_marking_the_line_and_the_count_as_they_are(
    browser: Any,
) -> None:
    """LAW 1 in a Spanish session. Marco's pages are English: POLARIS²'s page translator is not on
    them (it rewrites the marking wherever it is not shielded, which is what this holds them
    from). No text is handed to ``/api/translate``; both banners, every strip, every source line
    and the pager's count read as in English."""
    st = session(_case(TIMELINE_K2))
    st.language = "es"
    with studio(browser, st) as page:
        asked: list[str] = []
        page.on("request", lambda r: asked.append(r.url))
        page.reload()
        settled(page)
        source = str(page.evaluate("() => LSStudio.state().source"))
        sheets = sheets_of(page, source, 2)
        bars = page.locator(".cui-banner").all_text_contents()
        assert label(page) == "Slide 1 of 2"
        spanish = page.evaluate("() => fetch('/help').then(r => r.text())")
    assert 'lang="es"' in spanish or "lang=es" in spanish  # the session IS Spanish elsewhere
    assert asked and not [u for u in asked if "translate" in u], asked
    assert [bar.strip() for bar in bars] == [CUI_MARKING] * 2
    for sheet in sheets:
        assert sheet["marks"] == [CUI_MARKING] * 2 and sheet["sources"] == [source]


# ── the slide shown, across a change ──────────────────────────────────────────────────────────

_STORES = (
    "() => JSON.stringify([...Object.entries(sessionStorage), ...Object.entries(localStorage)])"
)


@BOTH
def test_each_change_of_the_slide_keeps_the_slide_shown(browser: Any, ident: str) -> None:
    """From the deck's LAST slide, on BOTH pages: the title, the data date, a logic link added and
    the dates each leave it shown. The dates are given a window that LEAVES ROWS OFF: the deck is
    then another deck, and the slide shown is its last. PRINTED UNDER THAT WINDOW: as many sheets
    as the windowed deck has slides, each with the line the server now writes (the windowed count,
    not the whole list's)."""
    case = _case(ident)
    with studio(browser, session(case), _where(case.kind)) as page:
        k = len(deck(page))
        whole = str(page.evaluate("() => LSStudio.state().source"))
        to_slide(page, k)

        def changed(verb: str, **fields: Any) -> list[dict[str, Any]]:
            act_on(page, verb, fields)
            settled(page)
            return deck(page)

        shows(page, changed("title", title="Another title"), k)
        shows(page, changed("today", action="apply", today="2027-02-01"), k)
        pages = deck(page)
        first, second = _pickable(page, pages[k - 1])[:2]
        pages = changed("links", action="add", pred=first, succ=second, kind="FS")
        shows(page, pages, k)
        assert [first, second, "FS"] in page.evaluate(_LINKS)
        # the dates: from the list's first start to a third of the way through its finishes
        finishes = sorted(r[4] for r in case.rows)
        before = sum(len(one["items"]) for one in pages)
        start, end = min(r[3] for r in case.rows), finishes[len(finishes) // 3]
        pages = changed("window", start=start.isoformat(), end=end.isoformat())
        cut = len(pages)
        assert 0 < sum(len(one["items"]) for one in pages) < before
        if cut > 1:
            shows(page, pages, min(k, cut))
        else:
            assert page.locator("#lsPager").count() == 0
            assert page.evaluate(_KEYS) == keys_of(pages[0])
        windowed = str(page.evaluate("() => LSStudio.state().source"))
        sheets = sheets_of(page, windowed, cut)
        # a window that holds nothing draws no slide and no pager
        act_on(page, "window", {"start": "1990-01-01", "end": "1990-01-02"})
        assert page.locator("#lsSlide svg, #lsPager").count() == 0
    assert windowed != whole and len(sheets) == cut
    for at, sheet in enumerate(sheets):
        assert sheet["sources"] == [windowed] and sheet["keys"] == keys_of(pages[at]), at
        assert sheet["marks"] == [CUI_MARKING] * 2, at


@BOTH
def test_a_reload_shows_slide_1_and_the_browsers_stores_hold_nothing_of_the_list(
    browser: Any, ident: str
) -> None:
    """The slide shown is the page's own, never the browser's to keep (LAW 1): after a walk to the
    last slide and a change, ``sessionStorage`` and ``localStorage`` hold the view and the tour's
    mark and no word of the list; a reload shows slide 1."""
    case = _case(ident)
    words = {str(v) for row in case.rows for v in (row[0], row[1], row[2]) if len(str(v)) > 3}
    words |= {*case.files, *(f.rsplit(".", 1)[0] for f in case.files)}
    with studio(browser, session(case), _where(case.kind)) as page:
        pages = deck(page)
        to_slide(page, len(pages))
        act_on(page, "title", {"title": "Words of the operator"})
        stored = json.loads(page.evaluate(_STORES))
        page.reload()
        settled(page)
        shows(page, deck(page), 1)
        again = json.loads(page.evaluate(_STORES))
    assert dict(stored) == {"lodestar-view": "dark", "lodestar-tour-seen": "1"}, stored
    assert dict(again) == dict(stored)
    assert len(words) > 20 and not [w for w in words if w in json.dumps(stored)]


# ── LAW 1: the marks as text, the sentinel nowhere ────────────────────────────────────────────


def _rows(n: int, *, marked: bool) -> tuple[tuple[object, ...], ...]:
    """``n`` overlapping activities in one swimlane (130 need THREE slides at 5.0 pt), a sentinel
    in an UNSELECTED column G ("Owner") on every row; the LAST row — on the last slide — is a
    task in a swimlane of its own, both named with the marks (``marked``) or with
    :data:`PLAIN` (the control)."""
    start = dt.date(2027, 1, 4)
    out: list[tuple[object, ...]] = [(*HEAD6, "Owner")]
    for i in range(n):
        first = start + dt.timedelta(days=i % 3)
        last = first + dt.timedelta(days=60)
        dates = (f"{first:%m/%d/%Y}", f"{last:%m/%d/%Y}")
        out.append(("Flight", 1000 + i, f"Row {i:03d}", *dates, "", pop.SENTINEL))
    end, named = out[-1], MARKS if marked else PLAIN
    out[-1] = (named, end[1], f"{named} task", *end[3:])
    return tuple(out)


def _uploaded(n: int, *, marked: bool, kind: str = "timeline") -> SessionState:
    """The session after the list was loaded by the upload's own ACTION under its file name — as
    PRIOR and as CURRENT for ``kind`` "compare". Not through a BROWSER's upload: a browser writes a
    ``"`` in a file's name as ``%22``, so only the action can be handed all five marks."""
    st = session()
    state = marco_of(st)
    state.onepager_today = TODAY
    name = FILE_MARKS if marked else "plain.xlsx"
    book = twin_xlsx(_rows(n, marked=marked), omit_blank=True)
    if kind == "timeline":
        act.load_list(state, name, book, max_bytes=pop.MB)
        assert state.onepager is not None and state.onepager.source == name, state.onepager_msg
    else:
        for slot in ("prior", "current"):
            act.load_compare(state, slot, f"{slot} {name}", book, max_bytes=pop.MB)
        assert state.onepager_prior is not None and state.onepager_current is not None
        assert state.onepager_current.source == f"current {name}"
    return st


_LAW1 = """() => ({
  tags: [...document.querySelectorAll('*')].reduce((n, e) => {
    n[e.localName] = (n[e.localName] || 0) + 1; return n; }, {}),
  html: document.documentElement.outerHTML, text: document.documentElement.textContent,
  titles: [...document.querySelectorAll('#lsSlide g.lss-item > title')].map(t => t.textContent),
  lanes: [...document.querySelectorAll('#lsSlide text.lss-lane-name')].map(t => t.textContent)})"""


def _read(
    browser: Any, st: SessionState, kind: str, k: int
) -> tuple[dict[str, Any], list[dict[str, Any]], str]:
    """The page on its LAST slide and then its sheets: ``(screen, sheets, the source line)``."""
    with studio(browser, st, _where(kind)) as page:
        assert len(deck(page)) == k
        if k > 1:
            to_slide(page, k)
        screen = dict(page.evaluate(_LAW1))
        source = str(page.evaluate("() => LSStudio.state().source"))
        sheets = sheets_of(page, source, k)
    return screen, sheets, source


@pytest.mark.parametrize(
    ("kind", "n", "k"),
    [("timeline", 130, 3), ("timeline", 6, 1), ("compare", 130, 3), ("compare", 6, 1)],
    ids=[
        "timeline-three-slides",
        "timeline-one-slide",
        "compare-three-slides",
        "compare-one-slide",
    ],
)
def test_the_slides_and_the_sheets_carry_the_marks_as_text(
    browser: Any, kind: str, n: int, k: int
) -> None:
    """LAW 1, at K >= 2 and at K = 1, on both pages. A task and its swimlane named with the five
    marks (and a ``</script>``), in a FILE named with the five marks (a pair: BOTH files): the
    last slide and its sheet show both names whole, as TEXT — the page makes not one ``b`` or
    ``script`` more than the same list without the marks, and the sheets no kind of element more —
    and each sheet's source line carries the file names whole. A sentinel in an UNSELECTED column
    on every row is in no byte of the page's DOM or of its sheets', in any spelling; the marks ARE
    (the witness that the search can find)."""
    assert act.source_name(FILE_MARKS) == FILE_MARKS  # the cleaner keeps this name whole
    screen, sheets, source = _read(browser, _uploaded(n, marked=True, kind=kind), kind, k)
    plain, plain_sheets, plain_source = _read(
        browser, _uploaded(n, marked=False, kind=kind), kind, k
    )
    name, squeezed = f"{MARKS} task", MARKS.replace(" ", "")
    # the names, whole, on the last slide and on its sheet (a hover text begins with the name)
    tail = " — " if kind == "timeline" else " · "
    assert sum(t.startswith(name + tail) for t in screen["titles"]) == 1
    assert squeezed in "".join(screen["lanes"]).replace(" ", "")
    assert sum(t.startswith(name + tail) for t in sheets[-1]["titles"]) == 1
    assert not any(t.startswith(name) for one in sheets[:-1] for t in one["titles"])
    # ... as text: not one such element more than the plain list makes
    for tag in ("b", "script"):
        assert screen["tags"].get(tag, 0) == plain["tags"].get(tag, 0), tag
    for mine, theirs in zip(sheets, plain_sheets, strict=True):
        assert mine["tags"] == theirs["tags"] and not {"b", "script"} & set(mine["tags"])
    # the file names, whole, on every sheet's ONE source line
    files = (
        f"Source: {FILE_MARKS} · {n} items"
        if kind == "timeline"
        else f"Prior: prior {FILE_MARKS} · Current: current {FILE_MARKS} · {n} rows"
        " · moves in calendar days"
    )
    assert source == f"{files} · generated 2027-09-01 by POLARIS²"
    assert [sheet["sources"] for sheet in sheets] == [[source]] * k
    assert [sheet["sources"] for sheet in plain_sheets] == [[plain_source]] * k
    # the sentinel: in no byte, in no spelling; the marks are found by the same search
    spellings = {
        pop.SENTINEL,
        html.escape(pop.SENTINEL),
        html.escape(pop.SENTINEL, quote=False),
        pop.ESCAPED_SENTINEL,
        json.dumps(pop.SENTINEL)[1:-1],
        json.dumps(pop.SENTINEL)[1:-1].replace("<", "\\u003c"),
    }
    for spelled in spellings:
        for where in ("html", "text"):
            assert spelled not in screen[where], (where, spelled)
            assert not any(spelled in sheet[where] for sheet in sheets), (where, spelled)
    assert name in screen["text"] and name in sheets[-1]["text"]
    assert html.escape(name, quote=False) in sheets[-1]["html"]


@pytest.mark.parametrize(
    ("kind", "line"),
    [
        ("timeline", "Source: plain.xlsx · 1 items"),
        (
            "compare",
            "Prior: prior plain.xlsx · Current: current plain.xlsx · 1 rows"
            " · moves in calendar days",
        ),
    ],
    ids=["timeline", "compare"],
)
def test_a_list_of_one_item_prints_one_marked_sheet(browser: Any, kind: str, line: str) -> None:
    """The smallest list — ONE item, and a pair of one row: no pager; one sheet on Letter and on
    A4, both strips, the slide's one row, and the source line in the exports' own wording."""
    with studio(browser, _uploaded(1, marked=False, kind=kind), _where(kind)) as page:
        pages = deck(page)
        assert len(pages) == 1 and page.locator("#lsPager").count() == 0
        source = f"{line} · generated 2027-09-01 by POLARIS²"
        (sheet,) = sheets_of(page, source, 1)
        faults = [
            ps.sheet_faults(ps.printed(page, paper), CUI_MARKING, source, 1)
            for paper in ("Letter", "A4")
        ]
    assert sheet["order"] == ["mark", "slide", "source", "mark"] and sheet["items"] == 1
    assert sheet["keys"] == keys_of(pages[0]) and len(sheet["keys"]) == 1
    assert faults == [[], []]


# ── the print guard (ADR-0566) over the deck ──────────────────────────────────────────────────


def _guarded_print(
    browser: Any, ident: str, patch: ps.Patch = (), *, unclassified: bool = False
) -> tuple[int, dict[str, list[str]]]:
    """The deck printed by a browser NOT shown to be Chromium: ``(K, each paper's faults)``."""
    case = _case(ident)
    marking = UNCLASSIFIED_MARKING if unclassified else CUI_MARKING
    st = session(case, unclassified=unclassified)
    with studio(browser, st, _where(case.kind), init=pg.NOT_CHROMIUM, patch=patch) as page:
        assert not pg._lifted(page), "the guard is lifted"
        return len(deck(page)), {
            paper: pg.guard_faults(ps.printed(page, paper), marking, pg.NOTICE)
            for paper in ("Letter", "A4")
        }


@pytest.mark.parametrize("unclassified", [False, True], ids=["cui", "unclassified"])
@pytest.mark.parametrize(
    ("ident", "k"),
    [(TIMELINE_K1, 1), (TIMELINE_K2, 2), (COMPARE_K3, 3)],
    ids=["timeline-k1", "timeline-k2", "compare-k3"],
)
def test_a_browser_not_shown_to_be_chromium_prints_the_deck_as_one_guarded_sheet(
    browser: Any, ident: str, k: int, unclassified: bool
) -> None:
    """A browser not shown to be Chromium prints the One-Pager — at K = 1, 2 and 3, on Letter and
    A4, under both markings — as ONE sheet holding both marking bars and the notice and nothing
    else, judged by the print guard's own reader."""
    found, faults = _guarded_print(browser, ident, unclassified=unclassified)
    assert (found, faults) == (k, {"Letter": [], "A4": []})


def test_mutation_the_guards_force_rules_removed_blank_the_guarded_sheet(browser: Any) -> None:
    """The twin, red by name: the studio's stylesheet served by POLARIS² WITHOUT the three copies
    of the rule that forces the guard shown — the sheet prints with no bar and no notice."""
    patch = tuple((pg.CSS, old, "") for old in (pg.FORCE_PLAIN, pg.FORCE_ID, pg.LAYER))
    found, faults = _guarded_print(browser, TIMELINE_K2, patch)
    assert (found, faults) == (2, {"Letter": pg.HIDDEN_GUARD, "A4": pg.HIDDEN_GUARD})


def test_without_the_layer_the_unlayered_force_alone_holds_on_the_deck(browser: Any) -> None:
    """A browser that does not parse ``@layer`` drops the guard's layer block: the unlayered force
    rules then hold both bars and the notice on their own."""
    found, faults = _guarded_print(browser, TIMELINE_K2, pg.NO_LAYER)
    assert (found, faults) == (2, {"Letter": [], "A4": []})


# ── the pager in every view ───────────────────────────────────────────────────────────────────

_PAGER_BOX = """() => {
  const box = (s) => { const r = document.querySelector(s).getBoundingClientRect();
    return [r.left, r.top, r.right, r.bottom]; };
  const b = document.getElementById('lsPageNext'); b.focus();
  const s = getComputedStyle(b);
  return {pager: box('#lsPager'), svg: box('#lsSlide svg'),
    ring: [s.outlineStyle, parseFloat(s.outlineWidth), s.boxShadow],
    view: document.documentElement.getAttribute('data-theme')};
}"""


@pytest.mark.parametrize("view", VIEWS)
def test_the_pager_reads_in_every_view(browser: Any, view: str) -> None:
    """The pager in each of the four views: its count and its live button pass the studio's own
    contrast sweep (every visible text of the page at 4.5 : 1 on the ground it stands on), its box
    lies BELOW the slide's, and a focused button shows a focus ring."""
    with studio(browser, session(_case(TIMELINE_K2)), view=view) as page:
        failures = page.evaluate(sb._TEXT_SWEEP)
        page.add_style_tag(content=".ls-pager-of{color:var(--bg-panel)!important}")
        twin = page.evaluate(sb._TEXT_SWEEP)  # the sweep does read the count
        page.keyboard.press("Tab")  # keyboard modality: :focus-visible
        found = page.evaluate(_PAGER_BOX)
    assert found["view"] == view and failures == []
    assert any("Slide 1 of 2" in line for line in twin), twin
    assert found["pager"][1] >= found["svg"][3], (found["pager"], found["svg"])
    style, width, shadow = found["ring"]
    assert (style == "solid" and width >= 2) or shadow != "none", found["ring"]
