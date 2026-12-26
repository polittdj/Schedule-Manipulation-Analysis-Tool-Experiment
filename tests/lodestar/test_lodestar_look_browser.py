"""The one look of the % complete as Chromium PAINTS it (LODESTAR 2.10, R-A196-1 to 3): the third
painter, read back by ``percent_look`` (computed colours, ``getExtentOfChar``) in the four views and
in print, on the ten-colour decks of ``look_kit`` and the real ones of ``percent_kit``.

The page measures ONE thing, the number's ground, and each case in which a measure goes wrong is
here: a slide painted while its box is hidden (full screen), a slide printed, a slide painted before
the fonts are in, a label anchored at its end, a run after the number, a name written right to
left.

Each check of the painter has a ``test_mutation_*`` twin: the script or the sheet the browser gets
is broken in memory, never on disk, and the same check is red by name."""

from __future__ import annotations

import copy
from collections.abc import Iterator
from functools import cache
from typing import Any

import look_kit as lk
import percent_kit as pk
import pytest
from test_lodestar_look_exports import TEN, _deck
from test_lodestar_page_space_browser import _PAINT, SVG
from test_lodestar_timescale_browser import SCRIPT, SHEET, VIEWS, served

from reports import percent_look as look
from schedule_forensics.lodestar.server import LodestarState
from schedule_forensics.reports import onepager as op
from web.browser_chrome import chrome_kwargs

#: The finished part and its opposite in each view, typed: one light neutral in each dark view and
#: that view's darkest ground; in Bright and in print the exports' two (R-A196-1).
LOOKS = {
    "bright": ("1A1A1A", "FFFFFF"),
    "print": ("1A1A1A", "FFFFFF"),
    "dark": ("E9EDF3", "0A0F17"),
    "contrast": ("FFFFFF", "000000"),
    "console": ("E9EDF3", "02110F"),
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


@cache
def _state(name: str) -> tuple[LodestarState, str]:
    """The session, never changed by a test, and its page."""
    if name in TEN:
        return lk.MAKERS[name][0](), name.rsplit(" ", 1)[1]
    return pk.made(name), pk.DECKS[name].page


def _read(page: Any, sel: str = SVG) -> list[look.Bar]:
    return look.from_page(page.evaluate(look.PAGE, sel))


def _wrong(bars: list[look.Bar], want: Any, view: str = "bright") -> list[str]:
    done, opposite = LOOKS[view]
    return look.problems(bars, want, done=done, opposite=opposite, paper=False)


def _all(page: Any, layouts: list[dict[str, Any]]) -> list[look.Bar]:
    bars = []
    for k, layout in enumerate(layouts):
        if k:
            page.evaluate(_PAINT, layout)
        bars += _read(page)
    return bars


def _numbers(layout: dict[str, Any]) -> list[str]:
    return [p["percent_label"] for p in layout["items"] if p.get("percent_label")]


@pytest.mark.parametrize("name", [*TEN, *pk.DECKS])
def test_every_finished_part_every_letter_and_every_number_is_the_one_look(
    browser: Any, name: str
) -> None:
    """Red on the tree before: on the ten colours 63 parts, 15 marks, 61 numbers and 10 letters."""
    state, which = _state(name)
    with served(browser, state, which) as (page, layouts):
        assert _wrong(_all(page, layouts), _deck(name)[2]) == []


@pytest.mark.parametrize("view", [*VIEWS, "print"])
@pytest.mark.parametrize("name", TEN)
def test_it_is_the_one_look_in_the_four_views_and_in_print(
    browser: Any, name: str, view: str
) -> None:
    """In print from a DARK view: the sheet turns every colour, and the paper must be the same."""
    state, which = _state(name)
    with served(browser, state, which, view="dark" if view == "print" else view) as (page, layouts):
        if view == "print":
            page.emulate_media(media="print")
        assert _wrong(_all(page, layouts), _deck(name)[2], view) == []


# ── what is measured, where a measure can go wrong ────────────────────────────────────────────


def test_a_slide_painted_while_its_box_is_hidden_is_right_when_it_opens(browser: Any) -> None:
    """Full screen is filled before it is shown; nothing in a hidden box can be measured."""
    state, which = _state("ten colours, timeline")
    with served(browser, state, which) as (page, layouts):
        page.evaluate(
            """(L) => { const f = document.getElementById('lsFull');
              if (!f.hidden) throw new Error('open already');
              LSSlide.paint(document.getElementById('lsFullBox'), L, {}); }""",
            layouts[0],
        )
        page.evaluate("() => { document.getElementById('lsFull').hidden = false; }")
        assert _wrong(_read(page, "#lsFullBox svg"), _numbers(layouts[0])) == []
        assert page.locator(".lss-stage").count() == 0


def test_every_sheet_a_deck_prints_is_the_one_look(browser: Any) -> None:
    """The sheets are built for the print, beside the window, and read as printed."""
    state, which = _state("ten colours, timeline")
    with served(browser, state, which, view="console") as (page, layouts):
        page.emulate_media(media="print")
        page.evaluate("() => window.dispatchEvent(new Event('beforeprint'))")
        for n, layout in enumerate(layouts, 1):
            sel = f"#lsPrintPages .ls-print-page:nth-child({n}) svg"
            assert _wrong(_read(page, sel), _numbers(layout), "print") == []


def test_a_slide_painted_before_its_fonts_are_in_is_measured_again(browser: Any) -> None:
    """The slide's face is on its way: the slide is painted in another one, then it arrives."""
    state, which = _state("ten colours, timeline")
    with served(browser, state, which) as (page, layouts):
        held: list[Any] = []
        page.route("**/*.woff2?later*", lambda route: held.append(route))
        page.evaluate(
            """() => { const s = document.createElement('style');
              s.textContent = [400, 700].map(w => `@font-face{font-family:Later;font-weight:${w};` +
                `src:url(/static/fonts/ibm-plex-sans-latin-${w}-normal.woff2?later)}`).join('') +
                `:root{--font-sans:Later,monospace!important}`;
              document.head.append(s); }"""
        )
        page.evaluate(  # never _PAINT here: it waits for the fonts
            "(L) => { LSSlide.paint(document.getElementById('lsSlide'), L, {}); }", layouts[0]
        )
        box = f"() => document.querySelector('{SVG} .lss-number-bg').getAttribute('x')"
        page.wait_for_function("() => document.fonts.status === 'loading'")
        page.wait_for_timeout(100)
        before = page.evaluate(box)
        assert len(held) == 2, "both weights are asked for by the first paint"
        for route in held:
            route.continue_()
        page.wait_for_function(f"(was) => ({box})() !== was", arg=before)
        assert _wrong(_read(page), _numbers(layouts[0])) == []


def _changed(layout: dict[str, Any], change: Any) -> dict[str, Any]:
    out = copy.deepcopy(layout)
    for p in out["items"]:
        change(p)
    return out


@pytest.mark.parametrize("name", TEN[:2])
def test_a_run_after_the_number_and_a_label_anchored_at_its_end(browser: Any, name: str) -> None:
    """A delta and a slack run follow the number, inside a bar and beside it; and every label that
    stands beside its bar is turned to end there."""
    state, which = _state(name)

    def runs(p: dict[str, Any]) -> None:
        p["delta"], p["slack"] = "+30 cal d", "DS 4.00 d"
        p["label_w"] += 120
        if not p["inside"] and not p.get("lines"):
            p["label_anchor"], p["label_x"] = "end", 700

    with served(browser, state, which) as (page, layouts):
        for layout in layouts:
            page.evaluate(_PAINT, _changed(layout, runs))
            bars = _read(page)
            assert _wrong(bars, _numbers(layout)) == []
            assert all(t.after is not None for b in bars if b.name != look.LEGEND for t in b.tags)


def test_a_name_held_to_its_cell_is_held_alike_over_the_finished_part(browser: Any) -> None:
    """A face wider than the layout's is squeezed to the cell, and so is the copy over the finished
    part: two lengths of one name would tear every letter."""
    state, which = _state("ten colours, timeline")

    def narrow(p: dict[str, Any]) -> None:
        p["label_w"] *= 0.8 if p["inside"] else 1

    with served(browser, state, which) as (page, layouts):
        page.evaluate(_PAINT, _changed(layouts[0], narrow))
        held = page.locator(f"{SVG} .lss-over[textLength]").count()
        assert held > 10 and _wrong(_read(page), _numbers(layouts[0])) == []


def test_a_name_written_right_to_left_keeps_its_number_whole(browser: Any) -> None:
    """A name read from the right would draw the number's digits to its left and leave the "%" on
    its right (measured): the number is set apart from it, whole and in one piece."""
    state, which = _state("ten colours, timeline")

    def arabic(p: dict[str, Any]) -> None:
        if p.get("percent_label") and not p.get("lines"):
            p["name"] = "\u0645\u0631\u0627\u062c\u0639\u0629"
            p["label"] = f"{p['name']} {p['percent_label']}"

    with served(browser, state, which) as (page, layouts):
        page.evaluate(_PAINT, _changed(layouts[0], arabic))
        assert _wrong(_read(page), _numbers(layouts[0])) == []


def test_the_page_finds_the_number_as_the_exports_do(browser: Any) -> None:
    """``numberAt`` and ``number_at`` give the same place on every kind of blank and name."""
    names = [
        "Build",
        "58% of 58%",
        "A  B\tC ",
        "  ",
        "Zwei\u00a0Teile",
        "a\ufeffb",
        "a\x1cb\x85c",
        "\U0001f680 x",
    ]
    asks = [(n, "58%", [f"{n.rstrip()} 58%".strip()]) for n in names]
    asks += [("Reach 58%", "58%", ["Reach", "58% 58%"]), ("Reach 58%", "58%", ["Reach 58%"])]
    asks += [("Unbreakable", "7%", ["Unbrea", "kabl", "e 7%"]), ("Build", "", ["Build"])]
    want = []
    for name, number, lines in asks:
        at = op.number_at(name, number, lines)
        # the script counts in UTF-16, where a rocket is two
        want.append(at and [at[0], len(lines[at[0]][: at[1]].encode("utf-16-le")) // 2])
    state, which = _state("his 18 tasks")
    patch = (SCRIPT, "window.LSSlide = {", "window.numberAt = numberAt; window.LSSlide = {")
    with served(browser, state, which, patch=patch) as (page, _layouts):
        got = page.evaluate(
            "(asks) => asks.map(([name, percent_label, lines]) =>"
            " window.numberAt({name, percent_label}, lines))",
            asks,
        )
    assert got == want


def test_what_reads_a_label_reads_it_once(browser: Any) -> None:
    """The copies over a finished part are no labels and no dates; a screen reader skips them."""
    state, which = _state("ten colours, timeline")
    with served(browser, state, which) as (page, layouts):
        copies = page.evaluate(
            f"""() => [...document.querySelectorAll('{SVG} .lss-over')].map(t =>
              [t.getAttribute('aria-hidden'), t.matches('.lss-label, .lss-date'),
               [...t.children].some(c => c.matches('.lss-number, .lss-delta, .lss-slack'))])"""
        )
        labels = page.locator(f"{SVG} .lss-label").count()
    assert len(copies) > 20 and all(c == ["true", False, False] for c in copies)
    assert labels == sum(len(p.get("lines") or [1]) for p in layouts[0]["items"])


# ── the mutants ───────────────────────────────────────────────────────────────────────────────

#: ``what is broken -> (asset, old, new, the rule it breaks)``.
BROKEN = {
    "a part in the bar's own colour": (
        SCRIPT,
        'if (p.shaded.length) copy(id, p.shaded, { fill: "var(--done-part)"',
        'if (p.shaded.length) copy(id, p.shaded, { fill: "var(--lane-" + hue + ")"',
        "part",
    ),
    "a mark in the bar's ink": (
        SHEET,
        ".lss-done-mark{fill:var(--done-opposite)}",
        ".lss-done-mark{fill:var(--bar-ink)}",
        "mark",
    ),
    "no copy over the finished part": (
        SCRIPT,
        "if (!runs.length) return;\n      var c",
        "return;\n      var c",
        "faint",
    ),
    "the copy in the bar's ink": (
        SHEET,
        ".lss-over{fill:var(--done-opposite)",
        ".lss-over{fill:var(--bar-ink)",
        "faint",
    ),
    "the mark's copy in the opposite": (
        SHEET,
        ".lss-over.is-mark{fill:var(--done-part)}",
        "",
        "faint",
    ),
    "the copy cut a point too far": (
        SCRIPT,
        "cp.appendChild(band(q[0], q[1]));",
        "cp.appendChild(band(q[0], q[1] + 1));",
        "torn",
    ),
    "a date with no copy": (SCRIPT, "if (inside) over(t, runSpan(p, side), side);", "", "faint"),
    "the text left whole under its copy": (
        SCRIPT,
        'else t.setAttribute("clip-path", url);',
        "",
        "torn",
    ),
    "a number cut away with its name": (
        SCRIPT,
        "(tag[3] ? [tag[0], tag[3][2]] : [tag[0]])",
        "[tag[0]]",
        "count",
    ),
    "a number in the name's ink": (
        SHEET,
        ".lss-number{fill:var(--done-part);",
        ".lss-number{",
        "number",
    ),
    "a number that is not bold": (
        SHEET,
        "font-weight:700;stroke:var(--done-opposite)",
        "stroke:var(--done-opposite)",
        "number",
    ),
    "a number as large as the name": (
        SCRIPT,
        "return Math.max(0.85 * pt, Math.min(pt, 5));",
        "return pt;",
        "number",
    ),
    "a ground that is not placed": (SCRIPT, "    placeTags(tags);\n", "", "number"),
    "a ground over the letters beside it": (
        SCRIPT,
        "number, 0.1 * pt]);",
        "number, 0.6 * pt]);",
        "close",
    ),
    "a legend's part in a tone": (
        SCRIPT,
        'e.x, e.x + 6, { fill: "var(--done-part)"',
        'e.x, e.x + 6, { fill: "var(--lane-2)"',
        "part",
    ),
}


#: The mark of R-A196-7 broken, on the bars done for a day or two: ``what -> (old, new, the rule)``.
ENDS = {
    "the mark a whole point on every run": (
        "[Math.max(m[0], (q[0] + q[1]) / 2), q[1]]",
        "[Math.max(m[0], q[0]), q[1]]",
        "hidden",
    ),
    "the mark half of every run": (
        "[Math.max(m[0], (q[0] + q[1]) / 2), q[1]]",
        "[(q[0] + q[1]) / 2, q[1]]",
        "mark",
    ),
    "a split bar's mark as its layout has it": (
        'copy(id + "-m", mark, {',
        'copy(id + "-m", [p.mark], {',
        "hidden",
    ),
    "the bar's edge over a short part": (
        '" is-short" : "")',
        '"" : "")',
        "hidden",
    ),
}


@pytest.mark.parametrize("what", list(ENDS))
def test_mutation_an_end_mark_that_hides_the_finished_part_is_named(
    browser: Any, what: str
) -> None:
    old, new, rule = ENDS[what]
    state, which = _state("short parts, timeline")
    with served(browser, state, which, patch=(SCRIPT, old, new)) as (page, layouts):
        assert rule in look.rules(_wrong(_all(page, layouts), _deck("short parts, timeline")[2]))


def test_only_a_short_part_goes_without_the_bars_edge(browser: Any) -> None:
    """Every finished part of the ten colours has room for the bar's edge and keeps it."""
    count = f"() => [...document.querySelectorAll('{SVG} .lss-done-span')]"
    count += ".map(e => getComputedStyle(e).stroke === 'none')"
    for name, bare in (("ten colours, timeline", False), ("short parts, timeline", True)):
        state, which = _state(name)
        with served(browser, state, which) as (page, _layouts):
            got = page.evaluate(count)
        assert len(got) > 20 and set(got) == {bare}, name


def _name_over_it(p: dict[str, Any]) -> None:
    """A name inside its bar moved to the bar's very start: the layout leaves room there, so no text
    of a real slide stands on so short a part."""
    if p["inside"]:
        p["label_x"] = p["x0"]


def test_a_text_over_a_short_part_is_cut_at_its_narrow_mark(browser: Any) -> None:
    state, which = _state("short parts, timeline")
    with served(browser, state, which) as (page, layouts):
        moved = _changed(layouts[0], _name_over_it)
        page.evaluate(_PAINT, moved)
        assert sum(p["inside"] for p in moved["items"]) > 10
        assert _wrong(_read(page), _numbers(moved)) == []


def test_mutation_a_text_cut_where_the_wide_mark_was_is_named(browser: Any) -> None:
    state, which = _state("short parts, timeline")
    patch = (
        SCRIPT,
        "done = doneRuns(p), mark = markRun(p),",
        "done = doneRuns(p), mark = done.map(function (q) { return [q[1] - 1, q[1]]; }),",
    )
    with served(browser, state, which, patch=patch) as (page, layouts):
        moved = _changed(layouts[0], _name_over_it)
        page.evaluate(_PAINT, moved)
        assert "faint" in look.rules(_wrong(_read(page), _numbers(moved)))


@pytest.mark.parametrize("what", list(BROKEN))
def test_mutation_a_look_that_is_not_the_one_is_named(browser: Any, what: str) -> None:
    asset, old, new, rule = BROKEN[what]
    state, which = _state("ten colours, timeline")
    with served(browser, state, which, patch=(asset, old, new)) as (page, layouts):
        assert rule in look.rules(_wrong(_all(page, layouts), _deck("ten colours, timeline")[2]))


def test_mutation_a_hidden_box_measured_as_it_stands_is_named(browser: Any) -> None:
    state, which = _state("ten colours, timeline")
    patch = (SCRIPT, "if (home && !svg.getBoundingClientRect().width) {", "if (false) {")
    with served(browser, state, which, patch=patch) as (page, layouts):
        page.evaluate(
            "(L) => LSSlide.paint(document.getElementById('lsFullBox'), L, {})", layouts[0]
        )
        page.evaluate("() => { document.getElementById('lsFull').hidden = false; }")
        said = look.rules(_wrong(_read(page, "#lsFullBox svg"), _numbers(layouts[0])))
    assert "number" in said


def test_an_unplaced_number_can_still_be_read(browser: Any) -> None:
    """Where nothing can be measured at all, the number keeps a halo of its own ground: 0.1 em of
    the opposite on each side of every digit, on any bar."""
    state, which = _state("ten colours, timeline")
    patch = (SCRIPT, "    placeTags(tags);\n", "")
    with served(browser, state, which, patch=patch) as (page, _layouts):
        got = page.evaluate(
            f"""() => [...document.querySelectorAll('{SVG} .lss-label .lss-number')].map(n => {{
              const s = getComputedStyle(n);
              return [s.fill, s.stroke, s.paintOrder.split(' ')[0],
                parseFloat(s.strokeWidth) / parseFloat(s.fontSize)]; }})"""
        )
    assert got and all(
        g[:3] == ["rgb(26, 26, 26)", "rgb(255, 255, 255)", "stroke"] and abs(g[3] - 0.2) < 0.01
        for g in got
    )
