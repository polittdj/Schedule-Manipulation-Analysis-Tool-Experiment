"""The operator's LOGIC LINKS in a real browser (ADR-0539, ADR-0612): pick two items on the slide,
add the link, see it painted — in every view, in the legend, at any width.

What only a browser can show, pinned here on POLARIS²'s pages:

* **Click-to-pick** — the first click rings the item FROM (dashed), the second rings the other TO
  (solid), each ring wraps its item's shape, and the hint names both by their full labels;
  clicking the From item again un-picks it; the form then adds exactly that link.
* **After an add both lists are empty again**, also when the pair was chosen in the lists, so the
  pair is never sent twice.
* **Colour** — in all four views the link's stroke differs from every status colour (it would read
  as a slip or a completion).
* **The legend** — the link entry is a line and an arrowhead, never a lane swatch.
* **Width** — a 120-character item name never makes the page scroll sideways.
* **Landing** — the sentence that says what an action did is in sight where the operator is.
* **The z-order** (ADR-0543), on both pages in all four views — every link SHAFT is painted under
  every item, every arrowhead and type tag over them and under the data-date line; every label
  outside its bar, and every type tag, is haloed in the slide's own ground and a label inside its
  bar is not.

Each load-bearing check has a mutation twin (``test_mutation_*``) that breaks the page IN THE
BROWSER (a script rewritten as it is served, an injected style) and asserts the SAME checker goes
red.
"""

from __future__ import annotations

import contextlib
import datetime as dt
import sys
from collections.abc import Iterator
from pathlib import Path
from typing import Any

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lodestar"))
import test_lodestar_print_sheets_browser as ps
import test_lodestar_studio_browser as sb
from lodestar_menus_kit import close_panes, reveal

from reports import page_space_population as pop
from schedule_forensics.web import onepager_actions as act
from schedule_forensics.web.app import SessionState
from web import test_onepager_deck_browser as pj
from web.browser_chrome import chrome_kwargs
from web.marco_kit import fix_clock, marco_of
from web.onepager_twin import twin_xlsx

TODAY = dt.date(2026, 9, 1)
VIEWS = ("dark", "bright", "contrast", "console")
PATHS = {"timeline": "/onepager", "compare": "/onepager-compare"}
PAGES = pytest.mark.parametrize("kind", list(PATHS))
_SLIDE_JS, _STUDIO_JS = "lodestar_slide.js", "lodestar_studio.js"

HEAD = ("Swimlane Name", "Task", "Start", "Finish", "Complete")
ROWS: tuple[tuple[object, ...], ...] = (
    HEAD,
    ("Alpha", "Design Review", "1/15/2027", "1/15/2027", "Complete"),
    ("Alpha", "Build", "2/1/2027", "4/15/2027", ""),
    ("Beta", "Test", "5/1/2027", "6/30/2027", ""),
    ("Beta", "Ship", "7/15/2027", "7/15/2027", ""),
)
#: PRIOR for the compare page: Design Review earlier (a ghost), "Old Thing" REMOVED from CURRENT.
PRIOR_ROWS: tuple[tuple[object, ...], ...] = (
    HEAD,
    ("Alpha", "Design Review", "1/10/2027", "1/10/2027", "Complete"),
    ("Alpha", "Build", "2/1/2027", "4/15/2027", ""),
    ("Beta", "Test", "5/1/2027", "6/30/2027", ""),
    ("Beta", "Old Thing", "3/1/2027", "3/1/2027", ""),
)
DR = "Alpha · Design Review (1/15/27)"
BUILD = "Alpha · Build (2/1/27 to 4/15/27)"
TEST = "Beta · Test (5/1/27 to 6/30/27)"
SHIP = "Beta · Ship (7/15/27)"
#: A 120-character task name: in words, as a real long name is written, and with no place to break.
LONG = {
    "words": (
        "Integrated vehicle stack structural qualification campaign including acoustic "
        "vibration shock and thermal vacuum testing"
    ),
    "unbroken": "Q" * 120,
}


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
def _open(
    browser: Any,
    kind: str = "timeline",
    *,
    rows: tuple[tuple[object, ...], ...] = ROWS,
    view: str = "dark",
    width: int = 1440,
    patch: ps.Patch = (),
) -> Iterator[Any]:
    """POLARIS² with ``rows`` on the Timeline and PRIOR_ROWS -> ``rows`` on Compare, open on
    ``kind``'s page."""
    session = SessionState()
    fix_clock(session, TODAY)
    st = marco_of(session)
    book = twin_xlsx(rows)
    act.load_list(st, "Logic list.xlsx", book, max_bytes=pop.MB)
    act.load_compare(st, "prior", "March.xlsx", twin_xlsx(PRIOR_ROWS), max_bytes=pop.MB)
    act.load_compare(st, "current", "April.xlsx", book, max_bytes=pop.MB)
    with pj.studio(
        browser, session, PATHS[kind], view=view, size=(width, 900), patch=patch
    ) as page:
        yield page


def _keys(page: Any) -> dict[str, str]:
    """Every linkable item's full label -> its key, as the From list offers them."""
    offered = page.evaluate(
        "() => [...document.getElementById('lsFrom').options].filter(o => o.value)"
        ".map(o => [o.title, o.value])"
    )
    return {str(title): str(key) for title, key in offered}


def _click_item(page: Any, key: str) -> None:
    """Click the item the way the operator does: a pointer at the centre of its own shape."""
    page.mouse.click(*sb._centre(page, key))


def _add(page: Any, pred: str, succ: str, kind: str = "FS") -> None:
    pj.act_on(page, "links", {"action": "add", "pred": pred, "succ": succ, "kind": kind})


_PICK = """() => {
  const svg = document.querySelector('#lsSlide svg');
  const rings = [...svg.querySelectorAll('.lss-ring')];
  const from = document.getElementById('lsFrom').value;
  const to = document.getElementById('lsTo').value;
  const inside = (r, key) => {
    const g = svg.querySelector('g[data-key="' + key + '"]');
    const s = g && g.querySelector('.lss-shape');
    if (!s) return false;
    const a = r.getBBox(), b = s.getBBox();
    return a.x <= b.x && a.y <= b.y && a.x + a.width >= b.x + b.width
      && a.y + a.height >= b.y + b.height;
  };
  return {
    from: from, to: to,
    rings: rings.map(r => r.getAttribute('class')),
    tags: [...svg.querySelectorAll('.lss-ring-tag')].map(t => t.textContent),
    wraps: rings.map(r => inside(r, r.classList.contains('is-from') ? from : to)),
    hint: document.getElementById('lsHintText').textContent,
  };
}"""


def _painted(page: Any) -> dict[str, Any]:
    """The links painted on the slide and what the two item lists read now."""
    return {
        "links": page.evaluate(pj._LINKS),
        "from": page.input_value("#lsFrom"),
        "to": page.input_value("#lsTo"),
    }


# ── click-to-pick ─────────────────────────────────────────────────────────────────────────────


def test_two_clicks_ring_from_and_to_name_both_and_the_form_adds_that_link(browser: Any) -> None:
    """First click: a FROM ring round that item's own shape and a hint naming it. The same item
    again: un-picked, no ring, the first hint back. Two clicks: FROM (dashed) and TO (solid) rings,
    each wrapping its item, and a hint naming both by full label. Add: one link joining exactly that
    pair, and both lists empty."""
    with _open(browser) as page:
        keys = _keys(page)
        dr, test = keys[DR], keys[TEST]
        nothing = page.evaluate(_PICK)
        assert (nothing["from"], nothing["to"], nothing["rings"]) == ("", "", [])

        def picked() -> dict[str, Any]:
            page.mouse.move(5, 5)  # off the slide: a ring of the hover is not a pick
            return dict(page.evaluate(_PICK))

        _click_item(page, dr)
        assert picked() == {
            "from": dr,
            "to": "",
            "rings": ["lss-ring is-from"],
            "tags": ["FROM"],
            "wraps": [True],
            "hint": f"From {DR} — now pick the successor on the slide or in the list.",
        }
        _click_item(page, dr)  # the From item again: un-picked
        assert picked() == nothing
        _click_item(page, dr)
        _click_item(page, test)
        assert picked() == {
            "from": dr,
            "to": test,
            "rings": ["lss-ring is-from", "lss-ring is-to"],
            "tags": ["FROM", "TO"],
            "wraps": [True, True],
            "hint": f"From {DR} to {TEST} — choose the type and press Add logic link.",
        }
        dash = page.evaluate(
            "() => [...document.querySelectorAll('#lsSlide .lss-ring')]"
            ".map(r => getComputedStyle(r).strokeDasharray)"
        )
        assert dash[0] not in ("", "none") and dash[1] == "none"  # dashed, solid: by shape
        reveal(page, "#lsAddLink")
        page.click("#lsAddLink")
        page.wait_for_function("() => LSStudio.state().links.length === 1")
        pj.settled(page)
        assert _painted(page) == {"links": [[dr, test, "FS"]], "from": "", "to": ""}


def _click_the_ghost(page: Any) -> str:
    """Click ON the REMOVED item's ghost with the pointer and return From's value."""
    ghost = page.locator('#lsSlide g.lss-item[data-status="removed"] .lss-ghost')
    assert ghost.count() == 1
    ghost.scroll_into_view_if_needed()
    box = ghost.bounding_box()
    page.mouse.click(box["x"] + box["width"] / 2, box["y"] + box["height"] / 2)
    return str(page.input_value("#lsFrom"))


def test_a_removed_ghost_is_never_picked_on_the_compare_slide(browser: Any) -> None:
    """A REMOVED row has no current position to join: clicking its ghost picks nothing, while a
    current item next picked is the From."""
    with _open(browser, "compare") as page:
        keys = _keys(page)
        assert keys and not any("Old Thing" in label for label in keys)
        assert _click_the_ghost(page) == ""
        assert not page.locator("#lsSlide .lss-ring.is-from").count()
        _click_item(page, keys[BUILD])
        assert page.input_value("#lsFrom") == keys[BUILD]


def test_mutation_a_keyed_ghost_is_caught_being_picked(browser: Any) -> None:
    """Mutation: give the REMOVED item the key of a joinable one (as if the server keyed REMOVED
    rows) — the same ghost click now picks it, so the check above does see a pick when one
    happens."""
    with _open(browser, "compare") as page:
        build = _keys(page)[BUILD]
        page.evaluate(
            "(k) => document.querySelector('#lsSlide g.lss-item[data-status=\"removed\"]')"
            ".setAttribute('data-key', k)",
            build,
        )
        assert _click_the_ghost(page) == build


# ── after an add, both lists are empty ────────────────────────────────────────────────────────


def _add_through_the_lists(page: Any) -> tuple[str, str]:
    """Pick From and To in the LISTS and press Add; the pair chosen."""
    keys = _keys(page)
    reveal(page, "#lsFrom")
    page.select_option("#lsFrom", keys[DR])
    page.select_option("#lsTo", keys[BUILD])
    page.click("#lsAddLink")
    page.wait_for_function("() => LSStudio.state().links.length === 1")
    pj.settled(page)
    return keys[DR], keys[BUILD]


@PAGES
def test_after_an_add_both_lists_are_empty_again(browser: Any, kind: str) -> None:
    """An add made through the LISTS leaves From and To empty — at once, and when the page is
    opened again (nothing of the browser's brings the pair back) — with exactly the one link
    painted."""
    with _open(browser, kind) as page:
        pred, succ = _add_through_the_lists(page)
        want = {"links": [[pred, succ, "FS"]], "from": "", "to": ""}
        assert _painted(page) == want
        page.reload()
        pj.settled(page)
        assert _painted(page) == want


@PAGES
def test_mutation_a_pick_kept_after_the_add_is_caught(browser: Any, kind: str) -> None:
    """The fault the check looks for, produced: the studio served without the line that lets the
    pick go — the pair just added stands in both lists, ready to be sent again."""
    line = 'if (st && st.label) view.pick = { from: "", to: "", kind: view.pick.kind };'
    patch = ((_STUDIO_JS, line, ""),)
    with _open(browser, kind, patch=patch) as page:
        pred, succ = _add_through_the_lists(page)
        assert _painted(page) == {"links": [[pred, succ, "FS"]], "from": pred, "to": succ}


# ── colour: never a status colour, in any view ────────────────────────────────────────────────

_TOKENS = ("--status-fail", "--status-pass", "--status-warn")
_CLASH = """(names) => {
  const probe = document.createElement('span');
  document.body.appendChild(probe);
  const tokens = {};
  names.forEach(n => { probe.style.color = 'var(' + n + ')';
    tokens[n] = getComputedStyle(probe).color; });
  probe.remove();
  const ink = (s, what) => [...document.querySelectorAll('#lsSlide ' + s)]
    .map(e => getComputedStyle(e)[what]);
  const inks = {shaft: ink('.lss-shaft', 'stroke'), head: ink('.lss-heads .lss-head', 'fill'),
    legend: ink('.lss-legend[data-kind=link] line', 'stroke')};
  const all = Object.values(inks).flat();
  return {view: document.documentElement.getAttribute('data-theme'), inks, tokens,
    clash: names.filter(n => all.includes(tokens[n]))};
}"""


@pytest.mark.parametrize("view", VIEWS)
def test_the_link_line_is_never_a_status_colour(browser: Any, view: str) -> None:
    """In each of the four views the link's line and head, on the slide and in the legend, are a
    real colour and none of the three status colours as that view resolves them."""
    with _open(browser, view=view) as page:
        keys = _keys(page)
        _add(page, keys[DR], keys[BUILD])
        got = page.evaluate(_CLASH, list(_TOKENS))
    assert got["view"] == view, got
    assert {k: len(v) for k, v in got["inks"].items()} == {"shaft": 1, "head": 1, "legend": 1}, got
    for (ink,) in got["inks"].values():
        assert ink not in ("", "none", "rgba(0, 0, 0, 0)"), got
    assert len(set(got["tokens"].values())) == 3 and got["clash"] == [], got


@pytest.mark.parametrize("token", _TOKENS)
def test_mutation_a_link_stroked_in_a_status_colour_is_caught_by_name(
    browser: Any, token: str
) -> None:
    """Mutation: stroke the link in each status token in turn — the check names exactly it."""
    with _open(browser) as page:
        keys = _keys(page)
        _add(page, keys[DR], keys[BUILD])
        page.add_style_tag(content=f".lss-shaft{{stroke:var({token}) !important}}")
        assert page.evaluate(_CLASH, list(_TOKENS))["clash"] == [token]


# ── the legend ────────────────────────────────────────────────────────────────────────────────

_LEGEND = """() => {
  const L = LSStudio.state().layout, entry = L.legend.find(e => e.kind === 'link');
  const q = s => [...document.querySelectorAll('#lsSlide ' + s)];
  const own = q('.lss-legend[data-kind=link]'), g = own[0];
  const swatch = e => /^var\\(--lane-/.test(e.getAttribute('fill') || '');
  return {
    entry: !!entry && own.length === 1 && g.querySelector('text').textContent === entry.label,
    parts: g ? [g.querySelectorAll('line').length, g.querySelectorAll('polygon').length] : [],
    at_entry: !!g && !!g.querySelector('line')
      && Number(g.querySelector('line').getAttribute('x1')) === entry.x,
    swatch_on_link: g ? [...g.querySelectorAll('rect')].filter(swatch).length : -1,
    swatches_match_lanes: q('.lss-legend > rect').filter(swatch).length === L.lanes.length,
  };
}"""


def test_the_legend_draws_the_link_as_a_line_and_head_never_a_lane_swatch(browser: Any) -> None:
    """The legend's link entry is a line and an arrowhead at the entry's own x, no lane swatch,
    and the lane swatches still match the swimlanes one for one."""
    with _open(browser) as page:
        keys = _keys(page)
        _add(page, keys[DR], keys[BUILD])
        assert page.evaluate(_LEGEND) == {
            "entry": True,
            "parts": [1, 1],
            "at_entry": True,
            "swatch_on_link": 0,
            "swatches_match_lanes": True,
        }


def test_mutation_a_lane_swatch_on_the_link_entry_is_caught(browser: Any) -> None:
    """Mutation: the painter served with its branch for a link gone — the link entry falls
    through to a lane swatch, and the legend check sees it."""
    patch = ((_SLIDE_JS, 'else if (e.kind === "link") {', 'else if (e.kind === "no-link") {'),)
    with _open(browser, patch=patch) as page:
        keys = _keys(page)
        _add(page, keys[DR], keys[BUILD])
        got = page.evaluate(_LEGEND)
    assert got["swatch_on_link"] == 1 and got["swatches_match_lanes"] is False, got


# ── width: a long name never scrolls the page sideways ────────────────────────────────────────

#: What leaves the page sideways: the page's own scrollers, and every visible element of the page
#: whose right edge is past the window's — the slide's svg aside, and the header and the status
#: line, which hold no name (the header's width: ``test_onepager_browser.py``).
_SIDEWAYS = """() => {
  const roots = [document.documentElement, document.body, document.getElementById('lsMain')];
  const out = roots.filter(e => e.scrollWidth > e.clientWidth + 1).map(e => e.id || e.tagName);
  document.querySelectorAll('body *').forEach(e => {
    if (e.closest('svg, .ls-header, .ls-status') || !e.checkVisibility()) return;
    if (e.getBoundingClientRect().right > innerWidth + 1) out.push(e.id || e.className);
  });
  return out;
}"""


def _sideways_after_adding(page: Any, first: str, css: str = "") -> list[str]:
    """Add ``first`` -> Build in the lists, and read what leaves the page sideways with the pane
    open on the link just made and the sentence that names the long item in sight."""
    keys = _keys(page)
    (long_label,) = [label for label in keys if first in label]
    reveal(page, "#lsFrom")
    page.select_option("#lsFrom", keys[long_label])
    page.select_option("#lsTo", keys[BUILD])
    page.click("#lsAddLink")
    page.wait_for_function("() => LSStudio.state().links.length === 1")
    said = str(page.locator("#lsToasts .aismat-toast__msg").last.text_content())
    assert said.startswith("Link added: ") and first in said, said
    assert page.is_visible("#lsPaneLinks")
    if css:
        page.add_style_tag(content=css)
    return list(page.evaluate(_SIDEWAYS))


def _long_rows(name: str) -> tuple[tuple[object, ...], ...]:
    return (*ROWS[:2], ("Alpha", name, "2/1/2027", "3/15/2027", ""), *ROWS[2:])


@pytest.mark.parametrize("width", [1440, 1024])
@pytest.mark.parametrize("name", list(LONG))
def test_a_120_character_name_never_scrolls_the_page_sideways(
    browser: Any, name: str, width: int
) -> None:
    """A 120-character name, in words and with no space to break at, linked (so the sentence names
    it in full): nothing of the page is wider than the window at 1440 px or at 1024 px."""
    assert len(LONG[name]) == 120
    with _open(browser, rows=_long_rows(LONG[name]), width=width) as page:
        assert _sideways_after_adding(page, LONG[name]) == []


def test_mutation_an_unbounded_list_and_an_unbroken_sentence_are_caught_leaving_the_page(
    browser: Any,
) -> None:
    """Mutation: the From list as wide as its longest option, and the sentence kept on one line in
    a box as wide as it — the same measure names both."""
    css = (
        "#lsFrom{width:max-content!important;min-width:1200px!important;max-width:none!important}"
        ".aismat-toast__msg{white-space:nowrap!important;min-width:1300px!important}"
    )
    with _open(browser, rows=_long_rows(LONG["words"]), width=1024) as page:
        found = _sideways_after_adding(page, LONG["words"], css)
    assert "lsFrom" in found and "aismat-toast__msg" in found, found


# ── landing: an action's result is in sight where the operator is ─────────────────────────────

#: Hit-test the newest message: its corners and centre must each be the message itself (or inside
#: it), not something drawn over it.
_LANDED = """() => {
  const n = [...document.querySelectorAll('#lsToasts .aismat-toast__msg')].pop();
  if (!n) return {said: null};
  const r = n.getBoundingClientRect();
  const pts = [[r.left + 2, r.top + 2], [r.left + r.width / 2, r.top + r.height / 2],
               [r.right - 2, r.bottom - 2]];
  return {said: n.textContent, points: pts.map(([x, y]) => {
    if (x < 0 || y < 0 || x > innerWidth || y > innerHeight) return 'off-screen';
    const h = document.elementFromPoint(x, y);
    return h && (h === n || n.contains(h)) ? 'visible' : (h ? h.id || h.tagName : null);
  })};
}"""
_SAID = {
    "add": "Link added: ",
    "remove": "Link removed: ",
    "clear": "All 1 logic link(s) removed.",
}


def _landing_after(page: Any, action: str) -> dict[str, Any]:
    """Add Design Review -> Build through the form; for ``remove`` / ``clear`` then press that
    link's Remove / "Remove all links". The message as it stands where the operator is."""
    _add_through_the_lists(page)
    if action != "add":
        button = "#lsLinks button" if action == "remove" else "button:has-text('Remove all links')"
        reveal(page, f"#lsPaneLinks {button}" if action == "remove" else "#lsFrom")
        page.click(f"#lsPaneLinks {button}")
        page.wait_for_function("() => LSStudio.state().links.length === 0")
    page.wait_for_timeout(400)  # the message rises in
    return dict(page.evaluate(_LANDED))


@PAGES
@pytest.mark.parametrize("width", [1440, 1024])
@pytest.mark.parametrize("action", list(_SAID))
def test_an_actions_result_is_never_under_anything_else(
    browser: Any, kind: str, width: int, action: str
) -> None:
    """ADR-0539: what an action did is said where the operator is, and can be read: after Add,
    Remove and Remove all, on both pages, the message's corners and centre are the message — no
    header, pane or marking bar lies over it."""
    with _open(browser, kind, width=width, view="bright") as page:
        got = _landing_after(page, action)
    assert got["said"] and got["said"].startswith(_SAID[action]), got
    assert got["points"] == ["visible"] * 3, got


def test_mutation_a_message_under_the_page_is_named(browser: Any) -> None:
    """Mutation: the messages' box under the page — the same measure finds it covered."""
    with _open(browser, view="bright") as page:
        _landing_after(page, "add")
        page.add_style_tag(content=".ls-toasts{z-index:-1!important}")
        got = page.evaluate(_LANDED)
    assert got["said"] and "visible" not in got["points"], got


# ── the z-order (ADR-0543): shafts under the items, heads and tags over them ──────────────────

#: Every type tag of a link as computed, and the slide's ground.
_TAGS = """() => { const svg = document.querySelector('#lsSlide svg');
  const ground = getComputedStyle(svg.querySelector('.lss-bg')).fill;
  const items = [...svg.querySelectorAll('.lss-item')], dd = svg.querySelector('.lss-dd');
  const before = (a, b) => !!(a.compareDocumentPosition(b) & Node.DOCUMENT_POSITION_FOLLOWING);
  return [...svg.querySelectorAll('.lss-tag')].map(t => { const s = getComputedStyle(t);
    return {text: t.textContent, haloed: s.paintOrder.startsWith('stroke') && s.stroke === ground,
      over: items.every(i => before(i, t)), under_dd: !!dd && before(t, dd)}; }); }"""


def _two_links(page: Any) -> None:
    """An FS and an SS link (only the SS one carries a type tag)."""
    keys = _keys(page)
    _add(page, keys[DR], keys[BUILD])
    _add(page, keys[TEST], keys[SHIP], "SS")
    assert page.locator("#lsSlide .lss-shaft").count() == 2


def _zorder_errors(page: Any, kind: str) -> list[str]:
    """What the z-order and the halos require of a painted slide (the studio's own two judges:
    a Compare row with a prior side never carries its label inside its bar; the Timeline's Build
    does, so the "no halo inside a bar" clause is exercised there)."""
    out = sb._order_problems(page.evaluate(sb._ORDER))
    out += sb._halo_problems(page.evaluate(sb._HALO), inside_label=kind == "timeline")
    tags = page.evaluate(_TAGS)
    if [t["text"] for t in tags] != ["SS"]:
        out.append(f"tags: {tags}")
    out += [f"tag: {t}" for t in tags if not (t["haloed"] and t["over"] and t["under_dd"])]
    return out


@PAGES
@pytest.mark.parametrize("view", VIEWS)
def test_shafts_paint_under_the_items_and_heads_tags_over_them_with_haloed_labels(
    browser: Any, kind: str, view: str
) -> None:
    """On both pages, in each view: every link SHAFT is painted under every item, every arrowhead
    and type tag over every item and under the data-date line; every label and date outside its bar
    carries a halo in the slide's own ground (0.42 x its size) and every one inside its bar none;
    the tags are haloed too."""
    with _open(browser, kind, view=view) as page:
        _two_links(page)
        assert _zorder_errors(page, kind) == []


@pytest.mark.parametrize(
    ("patch", "css", "named"),
    [
        (
            (
                _SLIDE_JS,
                "    svg.appendChild(items);\n",
                "    svg.appendChild(items);\n    svg.appendChild(shafts);\n",
            ),
            "",
            "shafts:",
        ),
        (
            (_SLIDE_JS, "svg.appendChild(heads);", "svg.insertBefore(heads, items);"),
            "",
            "heads:",
        ),
        (None, ".lss-label{paint-order:normal!important}", "halo:"),
        (None, ".lss-date{paint-order:normal!important}", "halo:"),
        (None, ".lss-tag{paint-order:normal!important}", "tag:"),
    ],
    ids=["shafts-last", "heads-first", "no-label-halo", "no-date-halo", "no-tag-halo"],
)
def test_mutation_the_zorder_and_halo_checks_name_the_broken_layer(
    browser: Any, patch: tuple[str, str, str] | None, css: str, named: str
) -> None:
    """Teeth, in the browser: the painter served with its layers moved, or a halo stripped by an
    injected style — the SAME checker names what broke."""
    with _open(browser, patch=(patch,) if patch else ()) as page:
        _two_links(page)
        if css:
            page.add_style_tag(content=css)
        errors = _zorder_errors(page, "timeline")
        close_panes(page)
    assert any(e.startswith(named) for e in errors), errors
