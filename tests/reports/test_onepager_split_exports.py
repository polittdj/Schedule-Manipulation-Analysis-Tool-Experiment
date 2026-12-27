"""LODESTAR 2.9: a task whose work stopped, as the PowerPoint and the PDF really draw it.

Everything is read back out of the finished file (``split_paint``) and judged against MPXJ's reading
of the ``.mpp`` and the raw Start, Finish, Stop and percent, by a ruler that is on the slide itself:
never against the layout. Every test first says how many split bars and stops it saw, and on how
many slides. LODESTAR's page is judged by the same :func:`split_paint.problems` in
``tests/lodestar/test_lodestar_splits_browser.py``."""

from __future__ import annotations

import datetime as dt
import json
import xml.etree.ElementTree as ET
from collections.abc import Callable, Sequence
from dataclasses import replace
from pathlib import Path
from typing import Any

import pytest

from reports import page_space_painters as painters
from reports import split_paint as sp
from reports import test_onepager_splits as layout
from reports.test_onepager_progress_exports import _rgb_of
from schedule_forensics.reports import onepager as op
from schedule_forensics.reports import onepager_compare as oc
from schedule_forensics.reports import pdf as pd
from schedule_forensics.reports import pptx as pp

D = dt.date
FMTS = ("pptx", "pdf")
LTF, LTF2, HARD2 = layout.LTF, layout.LTF2, layout.HARD2
#: One slide holds this many split tasks at a readable size; the 100 of File2 take five.
BATCH = 20


def _painted(fmt: str, deck: Any, **kw: Any) -> list[sp.Painted]:
    """A deck exported and read back, a slide at a time."""
    data = _export(fmt, deck, **kw)
    if fmt == "pptx":
        return [sp.from_pptx(slide) for slide in sp.slides(data)]
    return [sp.from_pdf(page) for page in sp.pages(data)]


def _export(fmt: str, deck: Any, marking: str = "CUI", **kw: Any) -> bytes:
    compare = isinstance(deck.pages[0], oc.CompareLayout)
    if fmt == "pptx":
        render: Any = (
            pp.render_onepager_compare_deck_pptx if compare else pp.render_onepager_deck_pptx
        )
    else:
        render = pd.render_onepager_compare_deck_pdf if compare else pd.render_onepager_deck_pdf
    data: bytes = render(deck, marking=marking, source="s", **kw)
    return data


def _batches(name: str) -> list[list[str]]:
    uids = sorted(sp.truth(name), key=int)
    return [uids[n : n + BATCH] for n in range(0, len(uids), BATCH)]


def _timeline(name: str, uids: Sequence[str]) -> Any:
    ends = sp.ends_of(name)
    items = sp.ruled([i for i in layout._split(name) if i.uid in uids], ends)
    deck = op.build_deck(items, layout.TODAY, "T", derived=op.FROM_SCHEDULE)
    assert len(deck.pages) == 1, name
    return deck


def _compare() -> tuple[Any, dict[str, sp.Truth], dict[str, sp.Truth], tuple[dt.date, dt.date]]:
    """Large_Test_File to Large_Test_File2: the 27 tasks the first splits, every fifth gone from the
    current list. ``(deck, current truth, prior truth, the ruler's dates)``."""
    prior = {i.uid: i for i in layout._split(LTF)}
    gone = set(sorted(prior, key=int)[::5])
    later = {i.uid: i for i in layout._doc(LTF2).items if i.uid in set(prior) - gone}
    ends = sp.ends_of(LTF, LTF2)
    doc = layout._compared(sp.ruled(prior.values(), ends), sp.ruled(later.values(), ends))
    pages = oc.build_compare_deck(doc, layout.TODAY, "T")
    assert len(pages.pages) == 1
    moved = {
        u
        for u, was in prior.items()
        if u in gone or (was.start, was.finish) != (later[u].start, later[u].finish)
    }
    now = {u: t for u, t in sp.truth(LTF2).items() if u in later}
    return pages, now, {u: t for u, t in sp.truth(LTF).items() if u in moved}, ends


@pytest.mark.parametrize("name", layout.FILES)
@pytest.mark.parametrize("fmt", FMTS)
def test_every_split_bar_of_the_real_files_is_drawn_as_the_file_records_it(
    fmt: str, name: str
) -> None:
    """Pieces, stops, finished runs, marks and their order, every split task of four files."""
    tasks, stops, found, shaded = 0, 0, [], 0
    for uids in _batches(name):
        (got,) = _painted(fmt, _timeline(name, uids))
        now = {u: t for u, t in sp.truth(name).items() if u in uids}
        split = [b for b in got.bars.values() if len(b.pieces) > 1]
        tasks += len(split)
        stops += sum(len(b.pieces) - 1 for b in split)
        shaded += sum(bool(b.shaded) for b in split)
        found += sp.problems(got, now, ends=sp.ends_of(name))
    print(name, fmt, "split bars", tasks, "stops", stops, "shaded", shaded)
    assert found == []
    assert (tasks, stops) == layout.FILES[name][1:]
    assert shaded >= {LTF: 25, LTF2: 96}.get(name, 0)


@pytest.mark.parametrize("fmt", FMTS)
def test_compare_draws_the_current_bar_and_the_prior_outline_each_in_its_own_pieces(
    fmt: str,
) -> None:
    deck, now, was, ends = _compare()
    (got,) = _painted(fmt, deck)
    split = sum(len(b.pieces) > 1 for b in got.bars.values())
    ghosts = sum(len(b.ghost) > 1 for b in got.bars.values())
    alone = sum(len(b.ghost) > 1 and not b.pieces for b in got.bars.values())
    print(fmt, "split bars", split, "split outlines", ghosts, "of removed tasks", alone)
    assert sp.problems(got, now, was, ends=ends) == []
    assert split == len(now) == 20 and ghosts == len(was) == 24 and alone == 6
    for bar in got.bars.values():  # the outline under the bar, and no dots of its own
        assert bar.order[:1] == ["ghost"] or "ghost" not in bar.order
        assert bar.pieces or not bar.dots


# ── a planted fault for each rule and each painter ────────────────────────────────────────────


def _whole(module: Any) -> Callable[..., Any]:
    """The painter that knows nothing of pieces: 2.8.1's."""
    draw = module._activity

    def solid(at: Any, lay: Any, p: Any, *rest: Any) -> Any:
        return draw(at, lay, replace(p, pieces=None), *rest)

    return solid


def _bent(module: Any, **change: Callable[[Any], Any]) -> Callable[..., Any]:
    """The painter handed other runs than the layout's."""
    draw = module._split_bar

    def other(at: Any, lay: Any, p: Any, pieces: Any, *rest: Any) -> Any:
        now = replace(p, **{k: f(p) for k, f in change.items()})
        return draw(at, lay, now, pieces, *rest)

    return other


def _dots_last(module: Any) -> Callable[..., Any]:
    draw = module._split_bar

    def late(at: Any, lay: Any, p: Any, pieces: Any, *rest: Any) -> None:
        draw(at, lay, replace(p, dots=[]), pieces, *rest)
        at.dotted(p.dots, p.y, name=f"Work stopped: {p.name}")

    return late


def _across(p: Any) -> Any:
    """The finished part from the first piece on, over the stops, as one run."""
    return [(p.shaded[0][0], p.pieces[0][1])] if p.shaded else []


FAULTS: dict[str, tuple[str, Callable[[Any], Callable[..., Any]], set[str]]] = {
    "drawn solid": ("_activity", _whole, {"pieces", "legend"}),
    "no dots": ("_split_bar", lambda m: _bent(m, dots=lambda p: []), {"dots", "legend"}),
    "dots over the bar": ("_split_bar", _dots_last, {"order"}),
    "no finished part": (
        "_split_bar",
        lambda m: _bent(m, shaded=lambda p: [], mark=lambda p: None),
        {"shading"},
    ),
    "only the first piece finished": (
        "_split_bar",
        lambda m: _bent(m, shaded=_across),
        {"shading"},
    ),
    "every piece finished": (
        "_split_bar",
        lambda m: _bent(m, shaded=lambda p: p.pieces),
        {"shading"},
    ),
    "no mark": ("_split_bar", lambda m: _bent(m, mark=lambda p: None), {"mark"}),
    "a mark at the end of every bar": (
        "_split_bar",
        lambda m: _bent(m, mark=lambda p: (p.pieces[-1][1] - 1, p.pieces[-1][1])),
        {"mark"},
    ),
}


@pytest.mark.parametrize("fault", FAULTS)
@pytest.mark.parametrize("fmt", FMTS)
def test_mutation_a_painter_that_breaks_a_rule_is_named_by_it(
    fmt: str, fault: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    module, (name, plant, want) = pp if fmt == "pptx" else pd, FAULTS[fault]
    monkeypatch.setattr(module, name, plant(module))
    (got,) = _painted(fmt, _timeline(LTF, _batches(LTF)[1]))
    now = {u: t for u, t in sp.truth(LTF).items() if u in _batches(LTF)[1]}
    said = sp.problems(got, now, ends=sp.ends_of(LTF))
    assert want <= sp.rules(said), said


@pytest.mark.parametrize("fmt", FMTS)
def test_mutation_a_whole_prior_outline_is_named(fmt: str) -> None:
    deck, now, was, ends = _compare()
    pages = [
        replace(page, items=[replace(p, ghost_pieces=None) for p in page.items])
        for page in deck.pages
    ]
    (got,) = _painted(fmt, replace(deck, pages=pages))
    assert sp.rules(sp.problems(got, now, was, ends=ends)) == {"ghost"}


@pytest.mark.parametrize("fmt", FMTS)
def test_mutation_a_legend_entry_drawn_as_a_swimlane_chip_is_named(fmt: str) -> None:
    deck = _timeline(LTF, _batches(LTF)[1])
    page = deck.pages[0]
    legend = [replace(e, kind="lane", color=0) if e.kind == "split" else e for e in page.legend]
    (got,) = _painted(fmt, replace(deck, pages=[replace(page, legend=legend)]))
    now = {u: t for u, t in sp.truth(LTF).items() if u in _batches(LTF)[1]}
    assert sp.rules(sp.problems(got, now, ends=sp.ends_of(LTF))) == {"legend"}


# ── one shape a task ──────────────────────────────────────────────────────────────────────────


def _shapes(deck: bytes) -> list[tuple[str, str, ET.Element]]:
    return [
        (cnv.get("name", ""), cnv.get("descr", ""), shape)
        for slide in sp.slides(deck)
        for shape in slide.iter(f"{sp.P}sp")
        if (cnv := shape.find(f".//{sp.P}cNvPr")) is not None
    ]


def test_a_split_task_is_one_powerpoint_shape_with_its_alt_text_once() -> None:
    """One click selects the whole task, and a deck that lost its record is rebuilt from it."""
    deck = _timeline(LTF, _batches(LTF)[1])
    shapes = _shapes(_export("pptx", deck, settings={"title": "T"}))
    split = [p.name for p in deck.pages[0].items if p.pieces]
    assert len(split) == 7
    for name in split:
        ((_n, descr, shape),) = [s for s in shapes if s[0] == f"Activity: {name}"]
        assert json.loads(descr.removeprefix(pp.ITEM_DESCR))["name"] == name
        assert len(list(shape.iter(f"{sp.A}close"))) >= 2
        for other in ("Work stopped", "Done part", "Done mark"):
            assert {d for n, d, _s in shapes if n == f"{other}: {name}"} <= {""}


def test_the_pieces_corners_are_a_whole_bars() -> None:
    """DrawingML's own ``roundRect`` corner, 16.667 % of the shorter side, on each piece."""
    deck = _timeline(LTF, _batches(LTF)[1])
    seen = 0
    for name, _descr, shape in _shapes(_export("pptx", deck)):
        bars = shape.findall(f".//{sp.A}arcTo")
        if not name.startswith("Activity: ") or not bars:
            continue
        runs = sp._pptx_runs(shape.find(f"{sp.P}spPr"))  # type: ignore[arg-type]
        assert len(bars) == 4 * len(runs)
        # clockwise from the left edge: each quarter begins where the edge before it ends
        turns = [(int(arc.get("stAng", "")) // 60000, arc.get("swAng")) for arc in bars]
        assert turns == [(at, "5400000") for at in (180, 270, 0, 90)] * len(runs)
        for n, (a, b) in enumerate(runs):
            want = round(min(b - a, deck.pages[0].bar_h) * 0.16667 * sp.EMU)
            assert {
                abs(int(arc.get("wR", "0")) - want) <= 1 for arc in bars[4 * n : 4 * n + 4]
            } == {True}
            seen += 1
    assert seen >= 14


def test_a_prior_outline_in_pieces_is_dashed_empty_and_says_its_task() -> None:
    """V2-6: an outline filled or solid would read as a bar, and its alt text is what a deck that
    lost its record is rebuilt from: PRIOR's own dates, by Unique ID and side."""
    deck, _now, was, _ends = _compare()
    shapes = _shapes(_export("pptx", deck, settings={"title": "T"}))
    outlines = [s for s in shapes if s[0].startswith("Prior activity: ")]
    assert len(outlines) == len(was) == 24
    dates = {i.uid: (i.start.isoformat(), i.finish.isoformat()) for i in layout._split(LTF)}
    for name, descr, shape in outlines:
        uid = name.removeprefix("Prior activity: T")
        body = shape.find(f"{sp.P}spPr")
        assert body is not None and body.find(f"{sp.A}custGeom") is not None  # in pieces
        assert body.find(f"{sp.A}noFill") is not None and body.find(f"{sp.A}solidFill") is None
        line = body.find(f"{sp.A}ln")
        assert line is not None
        assert [e.get("val") for e in line.iter() if e.get("val")] == ["2E5C9A", "dash"]
        assert descr.startswith(pp.ITEM_DESCR), name
        said = json.loads(descr.removeprefix(pp.ITEM_DESCR))
        assert (said["uid"], said["name"], said["side"]) == (uid, f"T{uid}", "prior")
        assert (said["start"], said["finish"]) == dates[uid]
    blocks = [
        ops
        for page in sp.pages(_export("pdf", deck))
        for name, ops in page
        if name.startswith("Prior activity: ")
    ]
    assert len(blocks) == 24
    ink = " ".join(pd._n(int("2E5C9A"[i : i + 2], 16) / 255) for i in (0, 2, 4))
    for ops in blocks:  # stroked, dashed, never filled
        assert ops.split()[:11] == f"q {ink} RG 0.75 w [3 2.25] 0 d".split()
        assert ops.split()[-3:] == ["h", "S", "Q"] and not {"f", "B", "rg"} & set(ops.split())


# ── a window wholly inside a stop ─────────────────────────────────────────────────────────────

STOP = (D(2025, 6, 1), D(2025, 6, 30))


def _inside(removed: bool = False) -> Any:
    kept = layout._item("Valves", [(D(2025, 1, 6), D(2025, 9, 12))], "2")
    split = layout._item("Pumps", layout.LONG, part=0.4, percent=40)
    if not removed:
        return op.build_deck(
            [split, kept], layout.TODAY, "T", window=STOP, derived=op.FROM_SCHEDULE
        )
    view, _left = oc.window_compare(layout._compared([split, kept], [kept]), STOP)
    return oc.build_compare_deck(view, layout.TODAY, "T", window=STOP)


@pytest.mark.parametrize("fmt", FMTS)
def test_a_window_inside_a_stop_draws_the_dots_and_no_bar(fmt: str) -> None:
    (got,) = _painted(fmt, _inside())
    pumps, valves = got.bars["Pumps"], got.bars["Valves"]
    assert pumps.pieces == pumps.shaded == pumps.mark == [] and pumps.order == ["stop"]
    assert pumps.dots and len(valves.pieces) == 1
    assert valves.pieces[0][0] < pumps.dots[0][0] < pumps.dots[-1][1] < valves.pieces[0][1]
    assert "Dotted: work stopped" in got.legend
    # a removed task has no outline there: it was not worked on in June
    (got,) = _painted(fmt, _inside(removed=True))
    assert (
        got.bars.get("Pumps", sp.Bar()) == sp.Bar()
        and got.legend.count("Dotted: work stopped") == 0
    )


def test_a_task_that_shows_no_bar_keeps_its_shape_and_its_alt_text() -> None:
    """Both the current bar and a removed row's outline: a deck that lost its record still knows
    the task."""
    for removed, name, side in (
        (False, "Activity: Pumps", None),
        (True, "Prior activity: Pumps", "prior"),
    ):
        shapes = _shapes(_export("pptx", _inside(removed), settings={"title": "T"}))
        ((_n, descr, shape),) = [s for s in shapes if s[0] == name]
        said = json.loads(descr.removeprefix(pp.ITEM_DESCR))
        assert (said["name"], said["start"], said["finish"]) == (
            "Pumps",
            "2025-01-06",
            "2025-09-12",
        )
        assert said.get("side") == side
        assert not list(shape.iter(f"{sp.A}solidFill")), "nothing of it may show"


# ── the ink ───────────────────────────────────────────────────────────────────────────────────


def test_the_dotted_line_is_no_link_and_no_hand_items_outline() -> None:
    """The muted ink, dotted, at 1 pt: a link is solid and darker, a hand item's outline dashed."""
    deck = _timeline(LTF, _batches(LTF)[1])
    lines = [
        s.find(f"{sp.P}spPr/{sp.A}ln")
        for n, _d, s in _shapes(_export("pptx", deck))
        if n[:4] == "Work"
    ]
    assert len(lines) == 7
    for line in lines:
        assert line is not None and line.get("w") == str(sp.EMU)
        assert [e.get("val") for e in line.iter() if e.get("val")] == ["5B6675", "sysDot"]
    blocks = [ops for page in sp.pages(_export("pdf", deck)) for n, ops in page if n[:4] == "Work"]
    assert len(blocks) == 7
    for ops in blocks:
        ink = " ".join(pd._n(int("5B6675"[i : i + 2], 16) / 255) for i in (0, 2, 4))
        assert f"{ink} RG 1 w [1 1.6] 0 d" in ops
    hand = pp._HAND_LINE
    assert (hand["dash"], hand["line"]) != ("sysDot", pp._MUTED) and pp._SHAFT != pp._MUTED


TASK = ("Activity: T", "Done part: T", "Done mark: T")


@pytest.mark.parametrize("fmt", FMTS)
def test_the_pieces_are_the_swimlanes_colour_and_what_is_finished_the_one_look(fmt: str) -> None:
    """lead note: RENAMED, WAS ``..._take_the_swimlanes_two_tones`` (LODESTAR 2.10, R-A196-1)."""
    deck = _timeline(LTF, _batches(LTF)[1])
    inks: dict[str, set[str]] = {}
    data = _export(fmt, deck)
    if fmt == "pptx":
        for name, _d, s in _shapes(data):
            fill = s.find(f"{sp.P}spPr/{sp.A}solidFill/{sp.A}srgbClr")
            if fill is not None and name.startswith(TASK):
                inks.setdefault(name.split(":")[0], set()).add(fill.get("val", ""))
    else:
        for name, ops in (block for page in sp.pages(data) for block in page):
            if name.startswith(TASK):
                inks.setdefault(name.split(":")[0], set()).add(_rgb_of(ops))
    assert inks == {"Activity": {"2E5C9A"}, "Done part": {"1A1A1A"}, "Done mark": {"FFFFFF"}}


# ── the pixels ────────────────────────────────────────────────────────────────────────────────


@pytest.mark.parametrize("fmt", FMTS)
def test_the_rendered_slide_is_filled_on_every_piece_and_bare_over_every_stop(
    fmt: str, tmp_path: Path
) -> None:
    """The four bars MS Project's screen shows, rendered (the PowerPoint by LibreOffice, the PDF by
    poppler): a third along each piece the hue or the finished part's, at the middle of each stop,
    a quarter of a bar above the dots, the swimlane's ground."""
    pdftoppm = painters.tool("pdftoppm")
    uids = [str(u) for u in layout.so.SCREEN]
    deck = _timeline(LTF, uids)
    path = tmp_path / f"deck.{fmt}"
    path.write_bytes(_export(fmt, deck))
    if fmt == "pptx":
        path = painters.libreoffice_pdf(painters.tool("soffice"), path, tmp_path)
    dpi = 288
    wide, _high, raw = painters.pdf_pixels(pdftoppm, path, dpi)

    def pixel(x: float, y: float) -> tuple[int, ...]:
        at = 3 * (int(y * dpi / 72) * wide + int(x * dpi / 72))
        return tuple(raw[at : at + 3])

    def near(got: tuple[int, ...], hexes: Sequence[str]) -> bool:
        return any(
            all(abs(c - int(h[2 * i : 2 * i + 2], 16)) <= 6 for i, c in enumerate(got))
            for h in hexes
        )

    ground = pp.lane_fill(deck.pages[0].lanes[0], pp.BAND_TINT)
    (got,) = _painted(fmt, deck)
    heights = {p.name: p.y for p in deck.pages[0].items}
    pieces = stops = 0
    for name, bar in got.bars.items():
        if name == sp.RULER:
            continue
        high = heights[name] - deck.pages[0].bar_h * 0.42  # over the text and the dots
        for a, b in bar.pieces:
            pieces += 1
            assert near(pixel((2 * a + b) / 3, high), ("2E5C9A", "1A1A1A")), (name, a, b)
        for (_a, b), (c, _d) in zip(bar.pieces, bar.pieces[1:], strict=False):
            stops += 1
            assert near(pixel((b + c) / 2, high), (ground,)), (name, b, c)
    assert (pieces, stops) == (10, 6)


# ── LAW 1 ─────────────────────────────────────────────────────────────────────────────────────


@pytest.mark.parametrize("marking", ["Controlled Unclassified Information • CUI", "UNCLASSIFIED"])
@pytest.mark.parametrize("fmt", FMTS)
def test_both_markings_stand_on_every_slide_of_a_deck_with_a_split_on_each(
    fmt: str, marking: str
) -> None:
    """File2's 100 split tasks as one deck of several slides."""
    ends = sp.ends_of(LTF2)
    deck = op.build_deck(
        sp.ruled(layout._split(LTF2), ends), layout.TODAY, "T", derived=op.FROM_SCHEDULE
    )
    data = _export(fmt, deck, marking=marking)
    split = [sum(len(b.pieces) > 1 for b in one.bars.values()) for one in _painted(fmt, deck)]
    assert len(split) >= 2 and all(split) and sum(split) == 100, split
    if fmt == "pptx":
        for slide in sp.slides(data):
            said = {}
            for shape in slide.iter(f"{sp.P}sp"):
                cnv = shape.find(f".//{sp.P}cNvPr")
                assert cnv is not None
                said[cnv.get("name")] = "".join(t.text or "" for t in shape.iter(f"{sp.A}t"))
            assert [said[f"CUI marking ({at})"] for at in ("top", "bottom")] == [marking] * 2
    else:
        first = marking.split(" •")[0].encode("cp1252").decode("latin-1")
        for page in sp.pages(data):
            strips = {n: ops for n, ops in page if n.startswith("CUI marking")}
            assert set(strips) == {"CUI marking (top)", "CUI marking (bottom)"}
            assert all(first in ops for ops in strips.values())
