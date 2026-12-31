"""LODESTAR 2.9: a task whose work stopped, as LODESTAR's page really paints it, in Chromium.

The elements are read off the page (each box of a path by its own ``getBBox``, each finished run by
its clip) and judged by ``split_paint.problems`` against MPXJ's reading of the ``.mpp`` and the raw
Start, Finish, Stop and percent, by the ruler that is on the slide — as the PowerPoint and the PDF
are in ``tests/reports/test_onepager_split_exports.py``, by the same function. The twins serve a
painter that breaks one rule, in memory."""

from __future__ import annotations

import datetime as dt
from collections.abc import Iterator
from dataclasses import replace
from typing import Any

import pytest
from lodestar_probe import HEAD, twin_xlsx
from schedule_page import Server, map_slot
from test_lodestar_progress_browser import _INK, _PAINT, _served
from test_lodestar_stopped_tasks import plan_xml

import route_layer
from reports import split_paint as sp
from reports import test_onepager_split_exports as exports
from reports import test_onepager_splits as layout
from schedule_forensics.reports import onepager as op
from schedule_forensics.reports import onepager_compare as oc
from web.browser_chrome import chrome_kwargs

VIEWS = ("bright", "dark", "contrast", "console")
LTF, LTF2 = layout.LTF, layout.LTF2
SLIDE = "lodestar_slide.js"


@pytest.fixture(scope="module")
def browser() -> Iterator[Any]:
    pytest.importorskip("playwright", reason="playwright not installed (runtime stays stdlib-only)")
    from playwright.sync_api import sync_playwright

    pw = sync_playwright().start()
    b = pw.chromium.launch(**chrome_kwargs())
    yield b
    b.close()
    pw.stop()


#: Every item: its title and its parts in document order, each with the x extents of its boxes. A
#: path's subpaths are measured one by one by the browser; a clipped copy gives its clip's bands.
_READ = r"""() => {
  const svg = document.querySelector('#lsSlide svg'), NS = 'http://www.w3.org/2000/svg';
  const boxes = e => {
    if (e.tagName === 'rect') {
      const x = +e.getAttribute('x'); return [[x, x + +e.getAttribute('width')]]; }
    return (e.getAttribute('d') || '').split(/(?=M)/).filter(Boolean).map(d => {
      const p = document.createElementNS(NS, 'path'); p.setAttribute('d', d); svg.appendChild(p);
      const b = p.getBBox(); p.remove(); return [b.x, b.x + b.width]; });
  };
  const runs = e => {
    const m = /^url\(#(.+)\)$/.exec(e.getAttribute('clip-path') || '');
    if (!m) return boxes(e);
    const own = boxes(e), clip = document.getElementById(m[1]);
    return [...clip.querySelectorAll('rect')].flatMap(boxes).flatMap(([a, b]) =>
      own.map(([u, v]) => [Math.max(a, u), Math.min(b, v)]).filter(([u, v]) => v - u > 1e-6));
  };
  const kind = e => e.matches('.lss-ghost') ? 'ghost' : e.matches('.lss-stop') ? 'stop'
    : e.matches('.lss-done-span') ? 'done' : e.matches('.lss-done-mark') ? 'mark' : 'bar';
  const read = '.lss-ghost,.lss-stop,.lss-done-span,.lss-done-mark,.lss-shape';
  return {items: [...svg.querySelectorAll('g.lss-item')].map(g => ({
      title: g.querySelector('title').textContent,
      hit: g.querySelector('.lss-hit').getBBox().width,
      parts: [...g.querySelectorAll(read)].map(e => ({kind: kind(e), runs: runs(e),
        cls: e.getAttribute('class'), style: e.getAttribute('style'),
        stroke: getComputedStyle(e).stroke, dash: getComputedStyle(e).strokeDasharray,
        fill: getComputedStyle(e).fill, name: getComputedStyle(e).animationName}))})),
    legend: [...svg.querySelectorAll('.lss-legend-text')].map(t => t.textContent),
    glyph: [...svg.querySelectorAll('.lss-legend[data-kind=split]')].flatMap(g =>
      [...g.querySelectorAll('.lss-legend-sym,.lss-stop')]
        .map(e => [e.matches('.lss-stop'), boxes(e).length]))};
}"""
_WHERE = {"bar": "pieces", "stop": "dots", "done": "shaded", "mark": "mark", "ghost": "ghost"}


def _json(deck: Any) -> dict[str, Any]:
    page = deck.pages[0]
    if isinstance(page, oc.CompareLayout):
        return oc.compare_layout_json(page)
    return op.layout_json(page)


def _read(page: Any, L: dict[str, Any]) -> tuple[sp.Painted, dict[str, Any]]:
    page.evaluate(_PAINT, L)
    got = page.evaluate(_READ)
    bars: dict[str, sp.Bar] = {}
    for item in got["items"]:
        bar = bars.setdefault(item["title"].split(" — ")[0].split(" · ")[0], sp.Bar())
        for part in item["parts"]:
            where = _WHERE[part["kind"]]
            assert not getattr(bar, where), f"{item['title']}: {where} painted twice"
            setattr(bar, where, [tuple(run) for run in part["runs"]])
            bar.order.append(part["kind"])
    pieces = sum(n for dots, n in got["glyph"] if not dots)
    dots = sum(n for dots, n in got["glyph"] if dots)
    return sp.Painted(bars, got["legend"], (pieces, dots)), got


def test_the_page_draws_every_split_bar_as_the_files_record_it(browser: Any) -> None:
    """Pieces, stops, finished runs, marks and their order, every split task of four files."""
    seen = {}
    with _served(browser) as page:
        for name in layout.FILES:
            tasks, stops, found = 0, 0, []
            for uids in exports._batches(name):
                got, _raw = _read(page, _json(exports._timeline(name, uids)))
                split = [b for b in got.bars.values() if len(b.pieces) > 1]
                tasks += len(split)
                stops += sum(len(b.pieces) - 1 for b in split)
                now = {u: t for u, t in sp.truth(name).items() if u in uids}
                found += sp.problems(got, now, ends=sp.ends_of(name))
            assert found == [], name
            seen[name] = (tasks, stops)
    print(seen)
    assert seen == {name: want[1:] for name, want in layout.FILES.items()}


def test_the_compare_page_draws_each_side_in_its_own_pieces(browser: Any) -> None:
    deck, now, was, ends = exports._compare()
    with _served(browser) as page:
        got, raw = _read(page, _json(deck))
        hue = page.evaluate(_INK, "var(--lane-1)")
    assert sp.problems(got, now, was, ends=ends) == []
    # V2-6: dashed, in the swimlane's hue, with nothing in it: filled it would read as a bar
    outlines = [p for i in raw["items"] for p in i["parts"] if p["kind"] == "ghost"]
    assert len(outlines) == 24
    assert {(p["fill"], p["stroke"], p["dash"]) for p in outlines} == {
        ("none", hue, "1.6px, 1.2px")
    }
    split = sum(len(b.pieces) > 1 for b in got.bars.values())
    ghosts = sum(len(b.ghost) > 1 for b in got.bars.values())
    assert split == len(now) == 20 and ghosts == len(was) == 24


#: The rule -> (the painter's own words, what the twin says instead, the rules that name it).
FAULTS: dict[str, tuple[str, str, set[str]]] = {
    "drawn solid": ("} else if (p.pieces) splitBar(", "} else if (false) splitBar(", {"pieces"}),
    "no dots": ("if (p.dots.length) g.appendChild", "if (false) g.appendChild", {"dots"}),
    "no finished part": ("if (p.shaded.length) copy(", "if (false) copy(", {"shading"}),
    "finished across the stops": (
        "copy(id, p.shaded, {",
        "copy(id, [[p.x0, p.x1]], {",
        {"shading"},
    ),
    # lead note: the same two faults, in the script's new words (R-A196-7)
    "no mark": ("if (mark.length) copy(", "if (false) copy(", {"mark"}),
    "a mark at the bar's end": (
        'copy(id + "-m", mark,',
        'copy(id + "-m", [[p.x1 - 1, p.x1]],',
        {"mark"},
    ),
    "no legend symbol": ('} else if (e.kind === "split") {', "} else if (false) {", {"legend"}),
}


@pytest.mark.parametrize("fault", FAULTS)
def test_mutation_a_page_that_breaks_a_rule_is_named_by_it(browser: Any, fault: str) -> None:
    old, new, want = FAULTS[fault]
    uids = exports._batches(LTF)[1]
    now = {u: t for u, t in sp.truth(LTF).items() if u in uids}
    with _served(browser, patch={SLIDE: (old, new)}) as page:
        got, _raw = _read(page, _json(exports._timeline(LTF, uids)))
    said = sp.problems(got, now, ends=sp.ends_of(LTF))
    assert want <= sp.rules(said), said


def test_mutation_a_whole_prior_outline_on_the_page_is_named(browser: Any) -> None:
    deck, now, was, ends = exports._compare()
    with _served(
        browser, patch={SLIDE: ("else if (p.ghost_pieces) {", "else if (false) {")}
    ) as page:
        got, _raw = _read(page, _json(deck))
    assert sp.rules(sp.problems(got, now, was, ends=ends)) == {"ghost"}


# ── a window wholly inside a stop ─────────────────────────────────────────────────────────────


def test_a_window_inside_a_stop_shows_the_dots_and_can_still_be_hovered(browser: Any) -> None:
    with _served(browser) as page:
        got, raw = _read(page, _json(exports._inside()))
        pumps = next(i for i in raw["items"] if i["title"].startswith("Pumps"))
        assert [p["kind"] for p in pumps["parts"]] == ["stop"] and got.bars["Pumps"].dots
        assert "Dotted: work stopped" in got.legend and pumps["hit"] > 600
        got, raw = _read(page, _json(exports._inside(removed=True)))
        pumps = next(i for i in raw["items"] if i["title"].startswith("Pumps"))
        assert pumps["parts"] == [] and pumps["hit"] > 600
        assert "Dotted: work stopped" not in got.legend and got.glyph == (0, 0)


# ── the hover ─────────────────────────────────────────────────────────────────────────────────


def _said(runs: list[tuple[dt.date, dt.date]]) -> str:
    return ", ".join(f"{a} → {b}" if a != b else f"{a}" for a, b in runs)


def test_the_hover_gives_every_pieces_own_dates(browser: Any) -> None:
    """The file's dates, not those a stop inside one date is drawn at, and those a date window hides
    too. On Compare, each side's."""
    uids = [str(u) for u in layout.so.SCREEN]
    want = {
        i.uid: f" · worked {_said([(max(a, i.start), min(b, i.finish)) for a, b in i.pieces])}"
        for i in layout._split(LTF)
        if i.uid in uids
    }
    table = layout.so.MPXJ_W["00_REFERENCE_INTAKE/mpp/Large_Test_File.mpp"].segments
    for uid in uids:  # what is asked is MPXJ's table, date for date
        for run in table[int(uid)]:
            a, b = (end[:10] for end in run.split("/"))
            assert (f"{a} → {b}" if a != b else a) in want[uid]
    with _served(browser) as page:
        _got, raw = _read(page, _json(exports._timeline(LTF, uids)))
        titles = {i["title"].split(" — ")[0]: i["title"] for i in raw["items"]}
        assert len(titles) == 5 and "worked" not in titles[sp.RULER]
        for uid in uids:
            # lead note: LODESTAR 2.10 says the file's % complete after them, and nothing more
            number = f" · {layout._raw(LTF)[uid]['percent']}% complete in the file"
            assert titles[f"T{uid}"].endswith(want[uid] + number), titles[f"T{uid}"]
        # a window hides two of the three pieces: the hover still says all of them
        split = layout._item("Pumps", layout.LONG)
        deck = op.build_deck(
            [split],
            layout.TODAY,
            "T",
            window=(dt.date(2025, 4, 1), dt.date(2025, 6, 30)),
            derived=op.FROM_SCHEDULE,
        )
        _got, raw = _read(page, _json(deck))
        assert raw["items"][0]["title"].endswith(f" · worked {_said(layout.LONG)}")
        # Compare: both sides split; the same stops on both; a stop on one side only
        later = [*layout.LONG[:2], (dt.date(2025, 9, 1), dt.date(2025, 10, 31))]
        for prior, current, words in (
            (
                layout.LONG,
                later,
                [f"prior worked {_said(layout.LONG)}", f"current worked {_said(later)}"],
            ),
            (layout.LONG, layout.LONG, [f"worked {_said(layout.LONG)}"]),
        ):
            doc = layout._compared([layout._item("P", prior)], [layout._item("P", current)])
            _got, raw = _read(page, _json(oc.build_compare_deck(doc, layout.TODAY, "T")))
            parts = raw["items"][0]["title"].split(" · ")
            assert [p for p in parts if "worked" in p] == words


# ── the ink, and the reveal ───────────────────────────────────────────────────────────────────


@pytest.mark.parametrize("view", VIEWS)
def test_the_dots_are_the_views_muted_ink_and_the_pieces_its_hue_and_the_one_look(
    browser: Any, view: str
) -> None:
    """lead note: RENAMED, WAS ``..._and_the_pieces_its_two_tones``: until LODESTAR 2.10 the
    finished part was a tone of the bar's own colour (``--lane-1-done``). It is one colour in every
    swimlane now (``--done-part``, R-A196-1), and that is what the finished pieces are held to."""
    with _served(browser, view=view) as page:
        _got, raw = _read(page, _json(exports._timeline(LTF, exports._batches(LTF)[1])))
        ink = {
            k: page.evaluate(_INK, f"var(--{k})")
            for k in ("text-muted", "lane-1", "done-part", "bg-panel", "text-secondary")
        }
    parts = [p for i in raw["items"] if i["title"].startswith("T") for p in i["parts"]]
    by = {
        k: {p[f] for p in parts if p["kind"] == k} for k, f in (("bar", "fill"), ("done", "fill"))
    }
    assert by == {"bar": {ink["lane-1"]}, "done": {ink["done-part"]}}
    stops = [p for p in parts if p["kind"] == "stop"]
    assert len(stops) == 7 and {p["stroke"] for p in stops} == {ink["text-muted"]}
    assert {p["dash"] for p in stops} == {"1px, 1.6px"}
    assert ink["text-muted"] not in (ink["bg-panel"], ink["text-secondary"])  # nor a link's ink


def test_a_split_bar_grows_with_the_reveal_as_a_bar_does_and_stands_still_when_asked(
    browser: Any,
) -> None:
    """Every part of it, the dots too, from the bar's own left end; none under reduced motion."""
    L = _json(exports._timeline(LTF, exports._batches(LTF)[1]))
    play = "L => LSSlide.paint(document.getElementById('lsSlide'), L, {reveal: true})"
    with _served(browser) as page:
        for motion, name in (("no-preference", "ls-grow"), ("reduce", "none")):
            page.emulate_media(reduced_motion=motion)
            page.evaluate(play, L)
            items = [i for i in page.evaluate(_READ)["items"] if i["title"].startswith("T")]
            assert len(items) == 7
            for item in items:
                assert {p["name"] for p in item["parts"]} == {name}, item["title"]
                assert len({p["style"] for p in item["parts"]}) == 1


# ── the whole way through the program ─────────────────────────────────────────────────────────


def test_a_dropped_schedule_shows_its_stops_on_the_page_and_prints_them(browser: Any) -> None:
    """The real file through the real routes; then the same slide on paper, marked."""
    xml = layout._bytes(LTF)
    s = Server.start()
    try:
        s.drop("Large_Test_File.xml", xml)
        s.press("/onepager/mapping", {"lane": "std:WBS", "include": "std:Active"})
        doc = s.state.onepager
        assert doc is not None
        s.state.onepager = replace(  # the four bars on one slide, chosen by hand here
            doc,
            items=tuple(replace(i, lane="L") for i in doc.items if int(i.uid) in layout.so.SCREEN),
        )
        ctx = browser.new_context(viewport={"width": 1500, "height": 950}, reduced_motion="reduce")
        page = ctx.new_page()
        page.goto(f"http://127.0.0.1:{s.port}/onepager")
        page.wait_for_function("() => document.querySelector('#lsSlide svg .lss-stop')")
        got = page.evaluate(_READ)
        assert [len(p["runs"]) for i in got["items"] for p in i["parts"] if p["kind"] == "bar"] == [
            3,
            3,
            2,
            2,
        ]
        assert got["legend"].count("Dotted: work stopped") == 1
        page.emulate_media(media="print")
        dash = "() => getComputedStyle(document.querySelector('.lss-stop')).stroke"
        assert page.evaluate(dash) == "rgb(83, 98, 118)"
        ctx.close()
    finally:
        s.close()


# ── POLARIS² ──────────────────────────────────────────────────────────────────────────────────


def test_polaris2_never_draws_a_split_bar_and_is_never_handed_one() -> None:
    """Its One-Pager reads Excel lists alone. A LODESTAR export of a slide with stops is refused at
    each of its doors, and nothing in its pages' layouts names a piece."""
    from fastapi.testclient import TestClient

    from schedule_forensics.web import app as app_mod

    s = Server.start()
    try:
        s.drop("plan.xml", plan_xml())
        map_slot(s, "list")
        made = {fmt: s.export(fmt, "timeline") for fmt in ("xlsx", "pptx", "pdf")}
    finally:
        s.close()
    assert any(
        b.dots for slide in sp.slides(made["pptx"]) for b in sp.from_pptx(slide).bars.values()
    )
    st = app_mod.SessionState()
    client = TestClient(app_mod.create_app(st))
    for fmt, data in made.items():
        for path, more in (
            ("/onepager/upload", {}),
            ("/onepager-compare/upload", {"slot": "prior"}),
            ("/onepager-compare/upload", {"slot": "current"}),
        ):
            client.post(path, files={"file": (f"x.{fmt}", data)}, data=more)
    assert (st.onepager, st.onepager_prior, st.onepager_current) == (None, None, None)
    listed = twin_xlsx([HEAD, ("Lane", "Pumps", 45700, 45760)])
    client.post("/onepager/upload", files={"file": ("list.xlsx", listed)})  # it does read a list
    assert st.onepager is not None and not any(i.pieces for i in st.onepager.items)
    # ...and the names that hold a piece are named nowhere in the program that serves its pages
    source = route_layer.text()  # app.py and every file its routes moved to (ADR-0599)
    assert "/onepager/upload" in source  # the One-Pager's own routes are in what is read
    for word in ("restore_export", "lodestar_schedule", "lodestar_slide", "session_payload"):
        assert word not in source, word
