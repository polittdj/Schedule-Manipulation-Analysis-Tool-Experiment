"""LODESTAR 2.9: a task whose work stopped is drawn in the pieces it was worked in, with a dotted
line over each stop (rulings R-A193-6 to 11 and 17 to 19) — at the level of the LAYOUT, which every
painter draws from.

THE ORACLES, none of them the program's own output:

* ``splits_oracle.SCREEN``: four bars read off MS Project's own screen.
* ``splits_oracle.MPXJ_W``: where MPXJ, reading the ``.mpp`` itself, finds the work stops.
* the raw MSPDI: the ``TimephasedData`` blocks, ``Start``, ``Finish``, ``Stop`` and
  ``PercentComplete`` of each task, read here with ElementTree and nothing of the reader.
* ``page_space_oracle``: what a slide with a split bar may look like (``SPLIT_FAULT_KINDS``).

A position is turned back into a date with the slide's own scale (``t0``, ``t1``, ``x0``, ``x1``),
computed here. Every test on a real file first says how many split bars and stops it saw."""

from __future__ import annotations

import datetime as dt
import gzip
import random
import xml.etree.ElementTree as ET
from collections import Counter
from collections.abc import Iterator
from dataclasses import replace
from fractions import Fraction
from functools import cache
from itertools import pairwise
from pathlib import Path
from typing import Any

import pytest

from reports import deck_oracle, deck_population
from reports import page_space_oracle as po
from reports import splits_oracle as so
from schedule_forensics.reports import onepager as op
from schedule_forensics.reports import onepager_compare as oc
from schedule_forensics.reports import onepager_splits as sx
from schedule_forensics.reports import schedule_read as sr
from schedule_forensics.web import lodestar_schedule as ls

GOLDEN = Path(__file__).resolve().parents[1] / "fixtures" / "golden"
NS = "{http://schemas.microsoft.com/project}"
D = dt.date
TODAY = D(2025, 2, 7)
ONE = "Build"  # one swimlane: a split bar is judged on a row of its own

#: file -> (the committed ``.mpp`` it was saved from, its split tasks, their stops)
LTF, LTF2 = "ssi_uid152/Large_Test_File", "fuse_ltf/Large_Test_File2"
HARD2 = "fuse_hardfile/Hard_File_updated2"
FILES = {
    LTF: ("Large_Test_File.mpp", 27, 59),
    LTF2: ("Large Test File2.mpp", 100, 142),
    "fuse_hardfile/Hard_File": ("Hard_File.mpp", 1, 2),
    HARD2: ("Hard_File_updated2.mpp", 2, 2),
}


@cache
def _bytes(name: str) -> bytes:
    return gzip.decompress((GOLDEN / f"{name}.mspdi.xml.gz").read_bytes())


@cache
def _doc(name: str) -> op.OnePagerDoc:
    """Every task of a committed schedule, in one swimlane."""
    schedule = sr.read_mspdi(_bytes(name), name)
    mapping = sr.FieldMapping(lane="std:WBS", include="std:Active", extras=())
    doc = ls.document(schedule, mapping, source=f"{name}.xml", digest="d")
    return replace(doc, items=tuple(replace(i, lane=ONE) for i in doc.items))


def _split(name: str) -> list[op.OnePagerItem]:
    return [i for i in _doc(name).items if i.pieces]


@cache
def _raw(name: str) -> dict[str, dict[str, Any]]:
    """Unique ID -> what the raw XML says of the task: its dates, Stop, percent, and the dates of
    every block of recorded or remaining work with work in it."""
    root = ET.fromstring(_bytes(name))
    out: dict[str, dict[str, Any]] = {}
    for task in root.iter(f"{NS}Task"):
        got = {k: task.findtext(NS + k) or "" for k in ("Start", "Finish", "Stop")}
        out[task.findtext(NS + "UID") or ""] = {
            **got,
            "percent": int(task.findtext(NS + "PercentComplete") or 0),
            "work": [],
        }
    for booking in root.iter(f"{NS}Assignment"):
        at = out.get(booking.findtext(NS + "TaskUID") or "")
        for block in booking.iter(f"{NS}TimephasedData"):
            value = block.findtext(NS + "Value") or ""
            if at is None or block.findtext(NS + "Type") not in ("1", "2"):
                continue
            if any(c in "123456789" for c in value):
                a, b = (
                    dt.datetime.fromisoformat(block.findtext(NS + k) or "")
                    for k in ("Start", "Finish")
                )
                at["work"].append((a, b))
    return out


def _deck(items: list[op.OnePagerItem], window: op.Window | None = None) -> list[Any]:
    return op.build_deck(items, TODAY, "T", window=window, derived=op.FROM_SCHEDULE).pages


def _placed(pages: list[Any]) -> Iterator[tuple[Any, Any]]:
    """``(slide, item)`` of every item that shows a stop."""
    return ((lay, p) for lay in pages for p in lay.items if p.pieces is not None)


def _x(lay: Any, day: dt.date) -> float:
    t0, t1 = dt.date.fromisoformat(lay.t0), dt.date.fromisoformat(lay.t1)
    return float(lay.x0 + Fraction((day - t0).days, (t1 - t0).days) * Fraction(lay.x1 - lay.x0))


def _item(
    name: str,
    pieces: list[tuple[dt.date, dt.date]],
    uid: str = "1",
    part: float | None = None,
    percent: float = 0.0,
) -> op.OnePagerItem:
    return op.OnePagerItem(
        ONE,
        name,
        pieces[0][0],
        pieces[-1][1],
        int(uid) + 1,
        None,
        f"u{uid}",
        uid,
        percent=percent,
        shape="task",
        done_part=part,
        pieces=tuple(pieces) if len(pieces) > 1 else (),
    )


def _one(item: op.OnePagerItem, window: op.Window | None = None) -> tuple[Any, Any]:
    (lay,) = _deck([item], window)
    (p,) = lay.items
    assert not po.faults(lay), po.faults(lay)
    return lay, p


# ── the real files: pieces, stops and shading, against the oracles ────────────────────────────


@pytest.mark.parametrize("name", FILES)
def test_every_piece_and_every_stop_stands_at_mpxjs_dates(name: str) -> None:
    """Each piece runs from the day MPXJ says its work began to the day it ended (each drawn at the
    day's start, as every bar's end is), the outer two at the file's own Start and Finish. A piece
    wider than the 3-pt floor stands there exactly; one that was widened covers its true run. No
    stop is closed, and the bar's own two ends never move."""
    mpp, tasks, stops = FILES[name]
    table = so.MPXJ_W[f"00_REFERENCE_INTAKE/mpp/{mpp}"]
    raw, drawn = _raw(name), list(_placed(_deck(_split(name))))
    assert len(drawn) == tasks == len(set(table.segments) - set(table.withheld))
    assert sum(len(p.pieces) - 1 for _lay, p in drawn) == stops
    exact = short = 0
    for lay, p in drawn:
        want = [
            [dt.datetime.fromisoformat(end).date() for end in run.split("/")]
            for run in table.segments[int(p.uid)]
        ]
        want[0][0] = dt.datetime.fromisoformat(raw[p.uid]["Start"]).date()
        want[-1][1] = dt.datetime.fromisoformat(raw[p.uid]["Finish"]).date()
        for one, two in pairwise(want):  # a stop inside one date: the work resumes a day later
            two[0] = max(two[0], one[1] + dt.timedelta(days=1))
        assert (p.x0, p.x1) == (p.pieces[0][0], p.pieces[-1][1]), p.uid
        for (a, b), (s, f) in zip(p.pieces, want, strict=True):
            u, v = _x(lay, s), _x(lay, f)
            if v - u >= 3:
                exact += 1
                assert (a, b) == pytest.approx((u, v), abs=1e-6), (p.uid, s, f)
            else:
                short += 1
                assert a <= u + 1e-6 and v <= b + 1e-6 and b - a <= 3 + 1e-6, (p.uid, s, f)
        for (_a, b), (c, _d) in pairwise(p.pieces):
            assert c > b, (p.uid, "a stop closed")
    assert exact >= tasks and (short or name != LTF2)


def test_the_four_bars_the_operator_showed_are_drawn_as_ms_projects_screen_shows_them() -> None:
    lays = _deck([i for i in _split(LTF) if int(i.uid) in so.SCREEN])
    drawn = {int(p.uid): (lay, p) for lay, p in _placed(lays)}
    assert set(drawn) == set(so.SCREEN) and sum(len(p.pieces) for _l, p in drawn.values()) == 10
    day = (lays[0].x1 - lays[0].x0) / (
        dt.date.fromisoformat(lays[0].t1) - dt.date.fromisoformat(lays[0].t0)
    ).days
    for uid, (lay, p) in drawn.items():
        for (a, b), shown in zip(p.pieces, so.SCREEN[uid], strict=True):
            first, last = (_x(lay, dt.date.fromisoformat(d)) for d in shown)
            wide = max(0.0, 3 - (last - first))  # what a one-day piece was widened by
            assert abs(a - first) <= so.SCREEN_DAYS * day + 1e-6, (uid, shown)
            assert abs(b - last) <= max(wide, so.SCREEN_DAYS * day) + 1e-6, (uid, shown)


@pytest.mark.parametrize("name", FILES)
def test_no_stop_covers_a_day_the_file_records_work_on(name: str) -> None:
    """From the raw time-phased blocks alone: no block of work touches a day wholly inside a stop,
    and every piece holds a block."""
    raw, seen = _raw(name), 0
    for lay, p in _placed(_deck(_split(name))):
        work = raw[p.uid]["work"]
        assert work, p.uid
        for (_a, b), (c, _d) in pairwise(p.pieces):
            seen += 1
            for a_work, b_work in work:
                # its days, each a whole day on the scale, less a day at either end
                u = _x(lay, a_work.date())
                v = _x(lay, b_work.date())
                day = _x(lay, dt.date.fromisoformat(lay.t0) + dt.timedelta(days=1)) - lay.x0
                assert v <= b + day / 2 or u >= c - max(3, day) or v < u, (p.uid, a_work)
        for a, b in p.pieces:
            assert any(
                _x(lay, u.date()) <= b + 1e-6 and _x(lay, v.date()) >= a - 1e-6 for u, v in work
            ), p.uid
    assert seen == FILES[name][2]


def _over(segments: tuple[str, ...], stop: str) -> dt.date | None:
    """The date the last piece but the task's own last ended on that was over by ``stop``: MPXJ's
    instants against the raw Stop's."""
    ends = [dt.datetime.fromisoformat(run.split("/")[1]) for run in segments[:-1]]
    return max((e.date() for e in ends if e <= dt.datetime.fromisoformat(stop)), default=None)


@pytest.mark.parametrize("name", FILES)
def test_the_shading_ends_at_the_files_stop_and_lies_on_the_pieces_alone(name: str) -> None:
    """The done point is worked HERE from the raw Start, Finish, Stop and percent: ruling 24's
    share of the bar, in whole days half up. Every piece that ends on or before it is shaded whole,
    one it falls inside is shaded to it and marked there, and nothing lies on a stop."""
    raw, shaded, inside, between, early = _raw(name), 0, 0, 0, 0
    table = so.MPXJ_W[f"00_REFERENCE_INTAKE/mpp/{FILES[name][0]}"]
    pages = _deck(_split(name))
    for lay, p in _placed(pages):
        at = raw[p.uid]
        start, finish = (dt.datetime.fromisoformat(at[k]) for k in ("Start", "Finish"))
        days, done = (finish.date() - start.date()).days, None
        if at["percent"] >= 100:
            done = finish.date()
        elif at["percent"] > 0 and at["Stop"]:
            share = Fraction((dt.datetime.fromisoformat(at["Stop"]) - start) / (finish - start))
            k = int(share * days + Fraction(1, 2))
            done = start.date() + dt.timedelta(days=min(k, days)) if k > 0 else None
            # lead note: WAS that alone. A piece that ended by the Stop's own instant is finished,
            # whatever the whole days round to (the second verifier's V2-2: File2's 4593, one day
            # of 32 worked, was drawn as not begun)
            over = _over(table.segments[int(p.uid)], at["Stop"])
            done = max((d for d in (done, over) if d is not None), default=None)
            early += k == 0 and over is not None
        if done is None:
            assert p.shaded == [] and p.mark is None and p.progress is None, p.uid
            continue
        shaded += 1
        x = _x(lay, done)
        runs = {a: b for a, b in p.shaded}
        partial = None
        pieces = next(i.pieces for i in _split(name) if i.uid == p.uid)
        for (a, b), (s, f) in zip(p.pieces, pieces, strict=True):
            if f <= done:
                assert runs.pop(a, None) == b, (p.uid, "a finished piece", s, f)
            elif s >= done:
                assert a not in runs, (p.uid, "work that is not done yet", s, f)
            elif b - a > 3 + 1e-6:
                assert runs[a] == pytest.approx(x, abs=1e-6), (p.uid, done)
                partial = (a, runs.pop(a))
            elif a in runs:
                partial = (a, runs.pop(a))
        assert not runs, p.uid
        want = None if partial is None else (max(partial[0], partial[1] - 1), partial[1])
        assert p.mark == want, p.uid
        inside += partial is not None
        between += partial is None
        assert p.progress == min(100, at["percent"]) and p.progress_x is None
    assert early == (name == LTF2)
    counts = {LTF: (25, 11), LTF2: (96, 2), HARD2: (0, 0)}  # lead note: LTF2 WAS 95, and 4593
    if name in counts:
        assert shaded >= counts[name][0] and inside == counts[name][1], (shaded, inside, between)


def test_the_operators_two_kinds_of_shading() -> None:
    """5541 and 5540 stopped where their finished work ends (a whole piece, no mark); the Stop of
    5543 and 6997 lies inside a piece (a mark on it)."""
    drawn = {p.uid: (lay, p) for lay, p in _placed(_deck(_split(LTF)))}
    for uid, pieces in (("5541", 2), ("5540", 2)):
        _lay, p = drawn[uid]
        assert p.shaded == p.pieces[:pieces] and p.mark is None and len(p.pieces) == 3
    for uid in ("5543", "6997"):
        lay, p = drawn[uid]
        assert p.shaded[0] == p.pieces[0] and p.mark is not None
        assert p.mark[1] == pytest.approx(_x(lay, D(2025, 2, 7)))
        assert p.pieces[1][0] < p.mark[0] < p.mark[1] < p.pieces[1][1]


# ── the geometry, by hand ─────────────────────────────────────────────────────────────────────


def _days(*pairs: tuple[int, int]) -> tuple[tuple[dt.date, dt.date], ...]:
    """Pieces given as days of January 2025."""
    return tuple((D(2025, 1, a), D(2025, 1, b)) for a, b in pairs)


def _at(points: float) -> Any:
    """A scale of ``points`` a day, the 1st at x 0."""
    return lambda day: (day - D(2025, 1, 1)).days * points


def _bar(pieces: Any, points: float, window: Any = None) -> sx.SplitBar:
    at = _at(points)
    got = sx.split_x(pieces, (at(pieces[0][0]), at(pieces[-1][1])), at, window)
    assert got is not None
    return got


def _runs(bar: sx.SplitBar) -> list[tuple[bool, float, float]]:
    return [(c.worked, *c.drawn) for c in bar.cells]


def test_a_stop_inside_one_date_is_one_day_wide_and_the_ends_stay() -> None:
    """The work resumes one day later (R-A193-6); a piece with no day left ends where it resumes;
    where that would pass the finish, the work before the stop ends a day sooner instead."""
    assert _runs(_bar(_days((1, 8), (8, 20)), 10)) == [
        (True, 0, 70),
        (False, 70, 80),
        (True, 80, 190),
    ]
    # Hard_File_updated2's UID 269: the last piece has no day left, and widens back into the stop
    assert _runs(_bar(_days((1, 2), (2, 3)), 10)) == [
        (True, 0, 10),
        (False, 10, 17),
        (True, 17, 20),
    ]
    # a middle piece of no width between two such stops, pushed on
    assert [r[1:] for r in _runs(_bar(_days((1, 5), (5, 5), (5, 20)), 10))] == [
        (0, 40),
        (40, 50),
        (50, 53),
        (53, 60),
        (60, 190),
    ]
    # the finish leaves no day after the stop: the work before it ends a day sooner
    last = _bar(_days((1, 5), (5, 5)), 10)
    assert [r[1:] for r in _runs(last)] == [(0, 30), (30, 37), (37, 40)]


def test_a_bar_with_fewer_days_than_stops_shares_itself_out() -> None:
    at = _at(10)
    got = sx.split_x(_days((1, 1), (1, 1)), (0.0, 3.0), at)
    assert got is not None and _runs(got) == [(True, 0, 1), (False, 1, 2), (True, 2, 3)]


def test_a_short_piece_takes_from_the_wider_stop_and_no_stop_closes() -> None:
    """R-A193-17, each case worked by hand at 1 pt a day."""
    # a one-day piece (width 0) between a 4-day and a 10-day stop: 3 pt out of the wider
    assert [r[1:] for r in _runs(_bar(_days((1, 6), (10, 10), (20, 30)), 1))] == [
        (0, 5),
        (5, 9),
        (9, 12),
        (12, 19),
        (19, 29),
    ]
    # ... mirrored: into the stop BEFORE it
    assert _runs(_bar(_days((1, 6), (16, 16), (20, 30)), 1))[2] == (True, 12, 15)
    # a stop keeps half its true width: of 4 pt it gives 2, so the piece is 2 wide, not 3
    assert [r[1:] for r in _runs(_bar(_days((1, 1), (5, 20)), 1))] == [(0, 2), (2, 4), (4, 19)]
    # ... and never less than 1 pt: of 1.5 it gives 0.5
    assert [r[1:] for r in _runs(_bar(_days((1, 1), (4, 30)), 0.5))] == [
        (0, 0.5),
        (0.5, 1.5),
        (1.5, 14.5),
    ]
    # ... and one under 1 pt gives nothing
    assert _runs(_bar(_days((1, 1), (4, 30)), 0.3))[0] == (True, 0, 0)
    # two short pieces ask one stop of 6 pt (it gives 3) for 3 each: half each, in either order
    assert [r[1:] for r in _runs(_bar(_days((1, 1), (7, 7)), 1))] == [
        (0, 1.5),
        (1.5, 4.5),
        (4.5, 6),
    ]


def test_a_dotted_run_that_would_be_a_speck_is_not_drawn() -> None:
    """By hand, at 10 pt a day: worked to x 100, stopped to x 200, worked on. A text in the stop
    breaks the dots, with 2 pt of air either side. What is left of them beside a text is drawn from
    0.75 pt on; shorter, it would be a speck."""
    bar = _bar(_days((1, 11), (21, 31)), 10)
    assert _runs(bar) == [(True, 0, 100), (False, 100, 200), (True, 200, 300)]
    right = (152, 200)
    # before a text: 100 to 100.75 is drawn, 100 to 100.5 is not
    assert bar.dots([(102.75, 150)], 2) == [(100, 100.75), right]
    assert bar.dots([(102.5, 150)], 2) == [right]
    # after it: 199.25 to 200 is drawn, 199.5 to 200 is not
    assert bar.dots([(150, 197.25)], 2) == [(100, 148), (199.25, 200)]
    assert bar.dots([(150, 197.5)], 2) == [(100, 148)]
    # between two texts: 142 to 142.75 is drawn, 142 to 142.5 is not
    assert bar.dots([(110, 140), (144.75, 150)], 2) == [(100, 108), (142, 142.75), right]
    assert bar.dots([(110, 140), (144.5, 150)], 2) == [(100, 108), right]


def test_any_split_bar_keeps_its_ends_its_order_and_its_stops() -> None:
    """4,000 made-up bars at scales from 0.05 to 20 pt a day, a third under a date window: the
    stretches stand side by side from end to end; no stop closes and each keeps what it must; a
    piece is as wide as at its dates or, widened, at most 3 pt; none is ever narrower."""
    rng = random.Random(290)
    seen: Counter[str] = Counter()
    for _ in range(4000):
        day, pieces = D(2025, 1, 1), []
        for _n in range(rng.randint(2, 7)):
            end = day + dt.timedelta(days=rng.choice([0, 0, 1, 3, 12, 60]))
            pieces.append((day, end))
            day = end + dt.timedelta(days=rng.choice([0, 1, 2, 5, 40]))
        if (pieces[-1][1] - pieces[0][0]).days < len(pieces):
            continue
        points = rng.choice([0.05, 0.2, 0.5, 2.0, 20.0])
        at, window, lo, hi = _at(points), None, pieces[0][0], pieces[-1][1]
        if rng.random() < 0.34:
            a = lo + dt.timedelta(days=rng.randint(0, (hi - lo).days))
            window = (a, a + dt.timedelta(days=rng.randint(0, 40)))
        bar = (at(lo), at(hi))
        if window is not None:
            bar = (max(bar[0], at(window[0])), min(bar[1], at(window[1]) + points))
        bar = (bar[0], max(bar[1], bar[0] + 3))
        got = sx.split_x(tuple(pieces), bar, at, window)
        if got is None:
            assert window is not None, pieces
            seen["solid"] += 1
            continue
        seen["split"] += 1
        cells = got.cells
        assert (cells[0].drawn[0], cells[-1].drawn[1]) == bar
        assert all(a.worked != b.worked and a.drawn[1] == b.drawn[0] for a, b in pairwise(cells))
        for c in cells:
            true, wide = c.true[1] - c.true[0], c.drawn[1] - c.drawn[0]
            if c.worked:
                assert true - 1e-9 <= wide <= max(true, 3) + 1e-9
                seen["widened"] += wide > true + 1e-9
            else:
                keep = max(1.0, true / 2) if true > 1 else true
                assert wide >= keep - 1e-9 and wide > 0, (pieces, points)
                seen["stop"] += 1
                seen["alone"] += len(cells) == 1
    assert seen["split"] > 2500 and seen["widened"] > 1500, seen
    assert seen["solid"] > 100 and seen["alone"] > 30, seen


# ── a date window ─────────────────────────────────────────────────────────────────────────────

LONG = [
    (D(2025, 1, 6), D(2025, 2, 14)),
    (D(2025, 4, 7), D(2025, 5, 16)),
    (D(2025, 8, 4), D(2025, 9, 12)),
]


def test_a_window_wholly_inside_a_stop_shows_the_dotted_line_the_name_and_both_dates() -> None:
    window = (D(2025, 6, 1), D(2025, 6, 30))
    lay, p = _one(_item("Install the pumps", LONG, part=0.4, percent=40), window)
    assert p.pieces == [] and p.shaded == [] and p.mark is None and p.progress is None
    assert (p.x0, p.x1) == (lay.x0, lay.x1) and p.uid == "1" and p.key == "u1"
    # lead note: LODESTAR 2.10 writes the task's 40 % after its name
    named = "Install the pumps 40%"
    assert [p.start_label, p.label, p.finish_label] == ["1/6/25", named, "9/12/25"]
    assert not (p.start_inside or p.finish_inside or p.inside or p.lines)
    assert lay.x0 < p.start_x < p.label_x < p.finish_x < lay.x1
    assert len(p.dots) == 2 and p.dots[0][0] > p.start_x and p.dots[-1][1] < p.finish_x
    assert p.worked == [(a.isoformat(), b.isoformat()) for a, b in LONG]  # every one, uncut
    assert "progress" not in {e.kind for e in lay.legend}


def test_a_window_inside_one_piece_draws_the_solid_bar_it_drew() -> None:
    """No stop is in view: every field but none is a plain bar's, byte for byte."""
    item = _item("Install the pumps", LONG, part=0.4, percent=40)
    window = (D(2025, 4, 14), D(2025, 4, 30))
    with_stops, solid = (
        op.layout_json(_deck([i], window)[0]) for i in (item, replace(item, pieces=()))
    )
    assert with_stops == solid and with_stops["items"][0]["progress_x"] is not None


@pytest.mark.parametrize(
    ("window", "entry", "runs"),
    [
        # the done point is 4/16/25 (0.4 of 249 days, half up: day 100)
        ((D(2025, 1, 1), D(2025, 12, 31)), True, 2),
        ((D(2025, 2, 1), D(2025, 3, 31)), True, 1),  # the first piece's end, all of it done
        ((D(2025, 2, 20), D(2025, 4, 10)), True, 1),  # the second piece, begun and done so far
        ((D(2025, 4, 16), D(2025, 6, 30)), False, 0),  # a piece in view, all of it after the point
        ((D(2025, 5, 1), D(2025, 6, 30)), False, 0),
        ((D(2025, 6, 1), D(2025, 9, 30)), False, 0),  # the last piece alone: not begun
    ],
)
def test_the_legend_says_shaded_only_where_a_shaded_piece_is_in_view(
    window: op.Window, entry: bool, runs: int
) -> None:
    lay, p = _one(_item("Install the pumps", LONG, part=0.4, percent=40), window)
    assert p.pieces and p.done_part == 0.4
    assert (op.PROGRESS_LEGEND in {e.label for e in lay.legend}) is entry
    assert len(p.shaded) == runs and (p.progress == 40) is entry
    assert op.shade_shows(LONG[0][0], LONG[-1][1], 0.4, window, tuple(LONG)) is entry


def test_no_shaded_entry_where_the_done_point_lies_in_the_stop_the_window_opens_in() -> None:
    """Done through 3/9/25 (0.25 of 249 days: 62.25, day 62), in the first stop; the window opens in
    that stop on 3/1, so the only pieces in view are not begun. As one solid bar it would be shaded
    to 3/9, on both slides."""
    window = (D(2025, 3, 1), D(2025, 6, 30))
    item = _item("Install the pumps", LONG, part=0.25, percent=30)
    assert op.shade_shows(item.start, item.finish, 0.25, window) is True  # the solid bar's answer
    lay, p = _one(item, window)
    assert p.pieces and p.shaded == [] and p.progress is None
    assert "progress" not in {e.kind for e in lay.legend}
    lay = _slide(_compared([replace(item, pieces=())], [item]), window)
    assert [q.shaded for q in lay.items] == [[]] and "progress" not in {e.kind for e in lay.legend}


#: The day work resumed on, to a day the same piece was still worked, and to one past a later stop.
RESUMED = [(D(2025, 4, 7), D(2025, 5, 10)), (D(2025, 4, 7), D(2025, 8, 20))]
#: The same start and finish with one stop, on other days: at work on every day of both windows.
ELSEWHERE = [(LONG[0][0], D(2025, 3, 10)), (D(2025, 3, 24), LONG[-1][1])]


@pytest.mark.parametrize("window", RESUMED)
@pytest.mark.parametrize("page", ["timeline", "compare", "compare, the PRIOR stopped elsewhere"])
def test_a_window_that_opens_on_the_day_work_resumed_shows_no_stop_there_and_no_date_at_the_piece(
    page: str, window: op.Window
) -> None:
    """The stop ended as the window begins (V2-4): no dot, no part of the bar is given up to it, and
    no legend entry for it. And the task's start date does not head the piece that begins there
    (V2-3; R-A193-9 as ruled: a date never stands at the end of a piece that is not the task's own):
    the bar has one label, with both dates, off the bar."""
    item = _item("Pumps", LONG)
    if page == "timeline":
        lay, p = _one(item, window)
    else:
        prior = item if page == "compare" else _item("Pumps", ELSEWHERE)
        lay = _slide(_compared([prior], [item]), window)
        (p,) = lay.items
    split = window == RESUMED[1]
    assert p.x0 == lay.x0 and (p.pieces is not None) is split
    if split:
        assert len(p.pieces) == 2 and p.pieces[0] == pytest.approx((lay.x0, _x(lay, LONG[1][1])))
        assert len(p.dots) and all(a >= p.pieces[0][1] for a, _b in p.dots)
    assert ("split" in {e.kind for e in lay.legend}) is split
    said = " ".join(p.lines) or p.label
    assert said == "Pumps (1/6/25 \u2013 9/12/25)" and not p.inside
    assert p.start_label == p.finish_label == ""


@pytest.mark.parametrize("window", RESUMED)
def test_the_day_only_the_priors_work_resumed_takes_no_date_off_the_current_bar(
    window: op.Window,
) -> None:
    """The bar is the CURRENT's, at work before that day and after it: a plain bar's dates."""
    lay = _slide(_compared([_item("Pumps", LONG)], [_item("Pumps", ELSEWHERE)]), window)
    (p,) = lay.items
    assert p.x0 == lay.x0 and p.pieces is None and p.label == "Pumps"
    assert (p.start_label, p.finish_label) == ("1/6/25", "9/12/25") and p.start_inside


@pytest.mark.parametrize("last", [D(2026, 8, 17), D(2026, 8, 30)])
@pytest.mark.parametrize("page", ["timeline", "compare"])
def test_a_stop_inside_one_date_resumes_the_day_after_and_no_start_date_heads_the_piece_there(
    page: str, last: dt.date
) -> None:
    """Hard_File_updated, UID 187: no work on 8/12/26 from 08:00 to 17:00, so its two pieces share
    that date and the second is drawn from the 13th. The day that counts is the one DRAWN: a window
    from the 13th shows the second piece alone, under one label with both dates. The day after it
    cuts the piece, as it cuts any bar, and the dates stand at the bar's ends."""
    name = "fuse_hardfile/Hard_File_updated"
    (item,) = (i for i in _split(name) if i.uid == "187")
    stopped, resumed = D(2026, 8, 12), D(2026, 8, 13)
    assert item.pieces == ((D(2026, 8, 5), stopped), (stopped, D(2026, 8, 17)))
    hours = [(a.isoformat(), b.isoformat()) for a, b in _raw(name)["187"]["work"]]
    assert hours[-2][1] == "2026-08-12T08:00:00" and hours[-1][0] == "2026-08-12T17:00:00"

    def drawn(first: dt.date) -> tuple[Any, Any]:
        if page == "timeline":
            return _one(item, (first, last))
        lay = _slide(_compared([item], [item]), (first, last))
        return lay, lay.items[0]

    lay, p = drawn(resumed)
    assert p.x0 == lay.x0 and p.pieces is None and not p.dots
    # lead note: LODESTAR 2.10 writes the file's % complete after the name, before the dates
    named = f"{item.name} {_raw(name)['187']['percent']}%"
    assert (" ".join(p.lines) or p.label) == f"{named} (8/5/26 \u2013 8/17/26)"
    assert p.start_label == p.finish_label == "" and not p.inside
    lay, p = drawn(resumed + dt.timedelta(days=1))
    assert p.x0 == lay.x0 and p.label == named
    assert (p.start_label, p.finish_label) == ("8/5/26", "8/17/26") and p.start_inside


def test_a_window_that_opens_a_day_later_or_a_day_sooner_keeps_the_dates_as_they_were() -> None:
    """A day sooner the stop's last day is in view; a day later the window cuts the piece, as it
    cuts any bar, and the bar is the plain one's."""
    lay, p = _one(_item("Pumps", LONG), (D(2025, 4, 6), D(2025, 5, 10)))
    assert p.pieces and p.dots and p.pieces[0][0] > lay.x0
    window = (D(2025, 4, 8), D(2025, 5, 10))
    lay, p = _one(_item("Pumps", LONG), window)
    assert p.pieces is None and p.start_label == "1/6/25" and p.start_inside
    # ... and so does one on the task's own first day
    lay, p = _one(_item("Pumps", LONG), (LONG[0][0], D(2025, 2, 10)))
    assert p.start_label == "1/6/25"


def test_no_start_date_heads_a_piece_on_any_day_work_resumed() -> None:
    """Every day a task of File2 resumed on as the first day of a window of 60 days, with the tasks
    that did."""
    days: dict[dt.date, list[op.OnePagerItem]] = {}
    for item in _split(LTF2):
        for (_a, stopped), (resumed, _b) in pairwise(item.pieces):
            if resumed > stopped:  # inside one date it is drawn resuming the day after
                days.setdefault(resumed, []).append(item)
    seen = 0
    for day, items in days.items():
        for lay in _deck(items, (day, day + dt.timedelta(days=59))):
            assert not po.faults(lay), (day, po.faults(lay)[:3])
            for p in lay.items:
                seen += 1
                assert p.x0 == lay.x0 and p.start_label == "" and not p.inside, (day, p.uid)
    assert len(days) >= 40 and seen >= 130, (len(days), seen)


def test_a_piece_is_in_view_when_a_day_of_it_is() -> None:
    """One that ends on the window's first day is there (3 pt of it, as a bar would be), and
    one that begins the day after its last is not."""
    lay, p = _one(_item("Pumps", LONG), (D(2025, 2, 14), D(2025, 4, 6)))
    assert p.pieces == [(lay.x0, lay.x0 + 3)] and p.dots[-1][1] <= lay.x1
    lay, p = _one(_item("Pumps", LONG), (D(2025, 2, 15), D(2025, 4, 7)))
    assert len(p.pieces) == 1 and p.pieces[0][0] == pytest.approx(_x(lay, D(2025, 4, 7)))


def test_a_one_day_piece_on_the_done_day_is_finished() -> None:
    """It has no width at its date, so nothing but its own end says that it is done."""
    day = D(2025, 1, 8).toordinal()
    one = next(s for s in sx.stretches(_days((1, 2), (8, 8), (20, 30))) if s.start == day)
    assert one.worked and [sx.piece_done(one, day + n) for n in (-1, 0, 1)] == [0.0, 1.0, 1.0]


def test_the_least_done_part_shades_a_one_day_first_piece_and_nothing_else() -> None:
    """One day worked and over, and of the 249 days of the bar none is whole (V2-2): the first piece
    is finished, no mark stands anywhere, and the legend says so where that piece is in view."""
    item = _item("Pumps", [(D(2025, 1, 6), D(2025, 1, 6)), *LONG[1:]], part=0.000001, percent=1)
    lay, p = _one(item)
    assert p.shaded == p.pieces[:1] and p.mark is None and p.progress == 1
    assert "progress" in {e.kind for e in lay.legend}
    for window in ((D(2025, 1, 7), D(2025, 4, 30)), (D(2025, 4, 8), D(2025, 4, 30))):
        lay, p = _one(item, window)  # that day is out of view: the stop and a piece, or a piece
        assert not p.shaded and p.progress is None and p.progress_x is None, window
        assert "progress" not in {e.kind for e in lay.legend}, window


def test_a_widened_piece_is_shaded_by_its_share_as_a_short_bar_is() -> None:
    """Two days at half a point each, one of them done: half of the 3 pt it is drawn at."""
    bar = _bar(_days((1, 11), (21, 23)), 0.5)
    assert bar.pieces == [(0, 5), (8, 11)]
    shaded, mark = bar.shade(D(2025, 1, 22).toordinal())
    assert shaded == [(0, 5), (8, 9.5)] and mark == (8.5, 9.5)


def test_a_date_never_stands_at_the_end_of_a_piece_that_is_not_the_tasks_own_end() -> None:
    """The view ends in a stop: the finish date stands at the view's edge, in the stop, as an
    outside text. Inside the piece it would read as the day that piece ended."""
    lay, p = _one(_item("Pumps", LONG), (D(2025, 4, 1), D(2025, 6, 30)))
    (piece,) = p.pieces
    assert p.finish_label == "9/12/25" and not p.finish_inside and p.finish_anchor == "end"
    assert p.finish_x == lay.x1 - 2 and p.finish_x - p.finish_w > piece[1]
    assert p.start_label == "1/6/25" or p.label == "Pumps (1/6/25 \u2013 9/12/25)"


# ── where a text stands ───────────────────────────────────────────────────────────────────────


def _around(p: Any) -> tuple[float, float]:
    return (
        (p.label_x - p.label_w, p.label_x)
        if p.label_anchor == "end"
        else (
            p.label_x,
            p.label_x + p.label_w,
        )
    )


def test_a_name_stands_in_the_first_piece_that_holds_it_whole() -> None:
    year = (D(2025, 1, 1), D(2025, 12, 31))
    item = _item("Fit pumps", [(D(2025, 2, 3), D(2025, 2, 14)), *LONG[1:]])
    _lay, p = _one(item, year)
    a, b = _around(p)
    assert p.inside and p.pieces[1][0] < a < b < p.pieces[1][1], (p.pieces, a, b)
    assert a == p.pieces[1][0] + 2 and p.start_label == "2/3/25" and not p.start_inside
    # a name no piece holds stands beside the bar, though a stop would hold it
    long = _item("Install the four big pumps", LONG)
    _lay, q = _one(long, year)
    assert not q.inside and not q.lines
    assert _around(q)[0] > q.finish_x + q.finish_w or _around(q)[1] < q.start_x - q.start_w
    assert q.pieces[2][0] - q.pieces[1][1] > q.label_w + 6


def test_a_name_with_no_room_beside_the_bar_stands_in_a_stop_with_the_dots_broken_under_it() -> (
    None
):
    """The bar fills the slide: the name goes into the first stop that holds it, in the outside
    ink, and the dots go on at both sides of it. With no such stop it takes a row of its own."""
    edge = (D(2025, 1, 6), D(2025, 9, 12))
    lay, p = _one(_item("Install the four big pumps", LONG), edge)
    a, b = _around(p)
    assert not p.inside and not p.lines
    at = next(n for n, (one, two) in enumerate(pairwise(p.pieces)) if one[1] < a and b < two[0])
    stop = (p.pieces[at][1], p.pieces[at + 1][0])
    assert a - stop[0] >= 3 and stop[1] - b >= 3
    here = [d for d in p.dots if stop[0] <= d[0] and d[1] <= stop[1]]
    assert len(here) == 2 and here[0][1] < a and b < here[1][0], (here, a, b)
    assert len(p.dots) == 3  # the other stop's, whole
    lay, p = _one(_item("Install the four big pumps in the south hall " * 3, LONG), edge)
    assert p.lines and p.label_x == lay.x0 + 1 and len(p.dots) == 2


def test_a_text_in_a_piece_breaks_no_dots() -> None:
    """Not even one that ends nearer the stop than the air a text in the stop is given."""
    bar = _bar(_days((1, 11), (21, 31)), 10)
    assert bar.dots([(20, 98)], 5) == [(100, 200)]
    assert bar.dots([(20, 98), (130, 160)], 5) == [(100, 125), (165, 200)]
    assert bar.dots([(105, 160)], 5) == [(165, 200)]  # nothing of a speck's width before it


@pytest.mark.parametrize("label_pt", [5.0, 8.0, 9.6, 14.0])
def test_a_text_that_fills_a_stop_still_leaves_dots_on_each_side(label_pt: float) -> None:
    """At every size of type: a stop with a text in it and no dot would read as a gap in the
    program, and the legend would name a dotted line that is not there."""
    bar = _bar(_days((1, 11), (21, 31)), 10)
    ((_in, a, b),) = [room for room in op.SplitRow(bar, label_pt).rooms() if not room[0]]
    (left, right) = bar.dots([(a, b)], op.dots_air(label_pt))
    assert left[0] == 100 and right[1] == 200
    assert min(left[1] - left[0], right[1] - right[0]) >= sx.DOTS_MIN - 1e-9
    # ... and between two texts in it
    taken = (a, a + 30)
    ((_in, c, _d),) = [room for room in op.SplitRow(bar, label_pt).rooms([taken]) if not room[0]]
    assert len(bar.dots([taken, (c, b)], op.dots_air(label_pt))) == 3


def test_text_is_measured_against_true_widths() -> None:
    """A one-day piece is drawn 3 pt wide and gives no text room; a stop has only the room the
    widening left it."""
    cells = _bar(_days((1, 1), (11, 30)), 1).cells
    row = op.SplitRow(sx.SplitBar(cells), 7.0)
    assert cells[0].drawn == (0, 3) and cells[0].true == (0, 0)
    assert row.rooms() == [(False, 6, 7), (True, 12, 27)]


def test_a_complete_split_bars_check_stands_beside_it_or_wholly_on_one_piece() -> None:
    item = _item("Install the pumps", LONG, part=1.0, percent=100)
    lay, p = _one(item, (D(2025, 1, 1), D(2025, 12, 31)))
    assert p.done and (p.done_x - p.done_r > p.x1 or p.done_x + p.done_r < p.x0)
    assert p.shaded == p.pieces and p.mark is None
    # its name keeps beside the check, though a piece would hold it: as on any complete bar
    _lay, q = _one(replace(item, name="Pumps"), (D(2025, 1, 1), D(2025, 12, 31)))
    assert q.pieces[0][1] - q.pieces[0][0] > q.label_w + 4 and not q.inside and q.done
    # the bar fills the slide and ends in a stop: no side has room, so it stands on a piece
    window = (D(2025, 3, 1), D(2025, 6, 30))
    lay, p = _one(item, window)
    assert (p.x0, p.x1) == (lay.x0, lay.x1) and p.done
    assert [q for q in p.pieces if q[0] <= p.done_x - p.done_r and p.done_x + p.done_r <= q[1]]


def test_the_check_with_no_room_beside_the_bar_is_moved_off_the_stop() -> None:
    """The room rule itself: the bar's left end is a stop, which is where a solid bar would carry
    its check."""
    bar = _bar(_days((1, 2), (12, 40 - 9)), 20, (D(2025, 1, 5), D(2025, 1, 31)))
    row = op.SplitRow(bar, 7.0)
    lo, hi = bar.cells[0].drawn[0], bar.cells[-1].drawn[1]
    chart = (lo, hi)
    below = op.LabelSpot("start", lo, lo, hi, False, lo + 6, 0.0, 9.0, ("x",), (lo, hi))
    got = row.settle(below, "x" * 300, lo, hi, chart, chart, done_r=3.0)
    piece = next(c.drawn for c in bar.cells if c.worked)
    assert not bar.cells[0].worked and got.done_x is not None
    assert piece[0] <= got.done_x - 3 and got.done_x + 3 <= piece[1]


JUNE = (D(2025, 6, 1), D(2025, 6, 30))


def _clear_of(p: Any, a: float, b: float, air: float) -> None:
    """No dot under ``a..b`` nor within ``air`` of it, and dots go on at both sides of it."""
    assert all(v <= a - air + 1e-6 or u >= b + air - 1e-6 for u, v in p.dots), (p.dots, a, b)
    assert any(v <= a for _u, v in p.dots) and any(u >= b for u, _v in p.dots), (p.dots, a, b)


def test_the_dots_break_under_a_check_that_stands_in_a_stop() -> None:
    """A complete task in a window wholly inside its stop: there is no piece to stand on (V2-5)."""
    lay, p = _one(_item("Install the pumps", LONG, part=1.0, percent=100), JUNE)
    assert p.done and p.pieces == [] and p.done_r > 0
    _clear_of(p, p.done_x - p.done_r, p.done_x + p.done_r, op.dots_air(lay.label_pt))


# ── Compare ───────────────────────────────────────────────────────────────────────────────────


def _compared(prior: list[op.OnePagerItem], current: list[op.OnePagerItem]) -> oc.CompareDoc:
    def doc(items: list[op.OnePagerItem], name: str) -> op.OnePagerDoc:
        return replace(_doc(LTF), items=tuple(items), source=name, schedule=None, slack=None)

    return oc.compare_onepager_docs(doc(prior, "p"), doc(current, "c"))


def _slide(doc: oc.CompareDoc, window: op.Window | None = None) -> Any:
    view, _left = oc.window_compare(doc, window)
    (lay,) = oc.build_compare_deck(view, TODAY, "T", window=window).pages
    assert not po.faults(lay), po.faults(lay)
    return lay


def test_the_prior_ghost_is_drawn_in_the_priors_own_pieces() -> None:
    later = [*LONG[:2], (D(2025, 9, 1), D(2025, 10, 31))]
    lay = _slide(_compared([_item("Pumps", LONG)], [_item("Pumps", later)]))
    (p,) = lay.items
    assert len(p.pieces) == len(p.ghost_pieces) == 3
    assert (p.ghost_x0, p.ghost_x1) == (p.ghost_pieces[0][0], p.ghost_pieces[-1][1])
    for got, want in ((p.pieces, later), (p.ghost_pieces, LONG)):
        for run, (s, f) in zip(got, want, strict=True):
            assert run == pytest.approx((_x(lay, s), _x(lay, f)))
    # a prior worked in one run is one outline beside a split bar, and the other way round
    solid = [replace(_item("Pumps", LONG), pieces=())]
    (p,) = _slide(_compared(solid, [_item("Pumps", later)])).items
    assert p.pieces and p.ghost_pieces is None and p.ghost_x0 is not None
    (p,) = _slide(_compared([_item("Pumps", later)], solid)).items
    assert p.pieces is None and len(p.ghost_pieces) == 3 and p.dots == [] == p.shaded


def test_a_removed_split_task_is_outlined_in_its_pieces_and_shaded_nowhere() -> None:
    gone = _item("Pumps", LONG, part=0.4, percent=40)
    kept = _item("Valves", [(D(2025, 1, 6), D(2025, 9, 12))], "2")
    lay = _slide(_compared([gone, kept], [kept]))
    (p,) = [i for i in lay.items if i.status == oc.REMOVED]
    assert len(p.ghost_pieces) == 3 and p.pieces is None and p.x0 is None
    assert p.shaded == [] and p.dots == [] and p.progress is None
    inside = _slide(_compared([gone, kept], [kept]), (D(2025, 6, 1), D(2025, 6, 30)))
    (p,) = [i for i in inside.items if i.status == oc.REMOVED]
    assert p.ghost_pieces == [] and p.badge == "REMOVED"  # no outline: it was not worked on then


def test_a_removed_rows_own_label_row_begins_under_an_outline() -> None:
    """The window opens in the prior's stop, where nothing is drawn."""
    window = (D(2025, 3, 1), D(2025, 5, 10))
    kept = _item("Valves", [(D(2025, 1, 6), D(2025, 9, 12))], "2")
    lay = _slide(_compared([_item("Pumps", LONG), kept], [kept]), window)
    (p,) = [i for i in lay.items if i.status == oc.REMOVED]
    assert p.lines and p.ghost_x0 == lay.x0 and p.ghost_pieces[0][0] > lay.x0 + 50
    assert p.label_x == p.ghost_pieces[0][0]


def test_a_stop_that_changed_while_the_dates_did_not_is_unchanged() -> None:
    """R-A193-11: Compare compares dates. The row is drawn once, as the current file has it."""
    moved = [(LONG[0][0], D(2025, 3, 3)), (D(2025, 6, 2), LONG[-1][1])]
    doc = _compared([_item("Pumps", LONG)], [_item("Pumps", moved)])
    assert [r.status for r in doc.rows] == [oc.UNCHANGED] and oc.change_log(doc) == ()
    (p,) = _slide(doc).items
    assert len(p.pieces) == 2 and p.ghost_x0 is None and p.ghost_pieces is None


def test_a_name_in_a_stop_stands_beside_the_prior_ghost_that_lies_in_it() -> None:
    """On the slide itself: the middle of the long stop is where the prior was worked; the name
    takes the part before it."""
    was = _item("Fit the four big pumps", [LONG[0], (D(2025, 5, 15), D(2025, 6, 10))])
    now = _item("Fit the four big pumps", [LONG[0], (D(2025, 8, 25), D(2025, 9, 12))])
    rest = [_item(f"V{n}", [(D(2025, 1, 6), D(2025, 1, 20 + n % 9))], str(n)) for n in range(2, 26)]
    (p,) = [i for i in _slide(_compared([was, *rest], [now, *rest])).items if i.uid == "1"]
    a, b = _around(p)
    ghost = p.ghost_pieces[1]
    assert p.pieces[0][1] < ghost[0] < ghost[1] < p.pieces[1][0]
    middle = (p.pieces[0][1] + p.pieces[1][0]) / 2
    assert ghost[0] - p.label_w / 2 < middle < ghost[1] + p.label_w / 2  # where it would stand
    assert not p.lines and p.pieces[0][1] < a and b <= ghost[0] - 6


def _under_a_move(rows: int) -> tuple[Any, Any]:
    """A split bar as wide as the slide, slipped past its second stop: the connector runs over
    that stop, the only one that holds the name. ``rows - 1`` other rows set the size."""
    was = _item("Fit the four big pumps in hall 2", LONG[:2])
    now = _item("Fit the four big pumps in hall 2", LONG)
    rest = [
        _item(f"V{n}", [(D(2025, 1, 6), D(2025, 1, 20 + n % 9))], str(n)) for n in range(2, rows)
    ]
    lay = _slide(_compared([was, *rest], [now, *rest]))
    (p,) = [i for i in lay.items if i.uid == "1"]
    assert p.arrow_x0 is not None and p.arrow_x0 <= p.pieces[1][1] + 1e-6 < p.pieces[2][0]
    return lay, p


def test_a_name_stands_in_a_stop_under_the_move_only_where_the_connector_still_shows() -> None:
    """R-A193-19, as in the approved picture (d): under the connector where the name's halo leaves
    half of its line, and on a row of its own where it would hide more."""
    lay, p = _under_a_move(26)
    a, b = _around(p)
    assert not p.lines and p.pieces[1][1] < a < b < p.pieces[2][0], lay.label_pt
    assert p.y - p.arrow_y >= 0.66 * lay.label_pt
    lay, p = _under_a_move(20)
    assert p.lines and lay.label_pt > 11.8, lay.label_pt


def test_the_tag_of_a_name_on_a_row_of_its_own_stands_on_one_piece() -> None:
    """A NEW split task that fills the slide, its first piece in view shorter than its tag."""
    kept = _item("Valves", [(D(2025, 1, 6), D(2025, 9, 12))], "2")
    long = _item("Install the four big pumps in the south hall " * 4, LONG)
    lay = _slide(_compared([kept], [long, kept]), (D(2025, 2, 10), D(2025, 8, 20)))
    (p,) = [i for i in lay.items if i.status == oc.ADDED]
    first, second = p.pieces[0], p.pieces[1]
    assert p.lines and p.badge == "NEW" and first[0] == lay.x0 and first[1] - first[0] < p.badge_w
    assert second[0] <= p.badge_x and p.badge_x + p.badge_w <= second[1]


def test_the_dots_break_under_a_tag_that_stands_in_a_stop() -> None:
    """A NEW task in a window wholly inside its stop: its name and its tag stand in it (V2-5)."""
    kept = _item("Valves", [(D(2025, 1, 6), D(2025, 9, 12))], "2")
    lay = _slide(_compared([kept], [_item("Install the pumps", LONG), kept]), JUNE)
    (p,) = [i for i in lay.items if i.status == oc.ADDED]
    assert p.badge == "NEW" and p.pieces == [] and not p.lines
    assert lay.x0 < p.badge_x < p.badge_x + p.badge_w < lay.x1
    _clear_of(p, p.badge_x, p.badge_x + p.badge_w, op.dots_air(lay.label_pt))


def test_a_text_in_a_stop_keeps_clear_of_the_prior_ghost() -> None:
    """R-A193-19: the part of a stop that is clear of the ghost may hold a text."""
    bar = _bar(_days((1, 2), (22, 30)), 20)
    stop = bar.cells[1].drawn
    free = op.SplitRow(bar, 7.0).rooms()
    held = op.SplitRow(bar, 7.0, ghosts=((stop[0] + 100, stop[0] + 200),)).rooms()
    assert [r for r in free if not r[0]] == [(False, stop[0] + 3, stop[1] - 3)]
    assert [r for r in held if not r[0]] == [
        (False, stop[0] + 3, stop[0] + 93),
        (False, stop[0] + 207, stop[1] - 3),
    ]
    assert [r for r in free if r[0]] == [r for r in held if r[0]]  # a piece covers the ghost
    # a connector too low for an outside text takes its part of the stop too
    low = op.SplitRow(bar, 7.0, low=(stop[0] - 50, stop[0] + 40)).rooms()
    assert [r for r in low if not r[0]] == [(False, stop[0] + 40, stop[1] - 3)]


# ── every other item is what it was ───────────────────────────────────────────────────────────


def test_an_item_that_shows_no_stop_carries_no_key_of_one() -> None:
    kept = _item("Valves", [(D(2025, 1, 6), D(2025, 9, 12))], "2", part=0.4, percent=40)
    late = replace(kept, finish=D(2025, 9, 30))
    names = {*op.ADDED_2_9_ITEMS, *op.ADDED_2_9_GHOST}
    # lead note: the two ``worked`` keys came with the painters: the pieces' dates, for the hover
    assert names == {"pieces", "dots", "shaded", "mark", "worked", "ghost_pieces", "ghost_worked"}
    split = _item("Pumps", LONG)
    page = op.layout_json(_deck([split, kept])[0])
    by = {i["uid"]: set(i) for i in page["items"]}
    assert by["1"] & names == set(op.ADDED_2_9_ITEMS) and not by["2"] & names
    page = oc.compare_layout_json(_slide(_compared([split, kept], [replace(split), late])))
    by = {i["uid"]: set(i) for i in page["items"]}
    assert by["1"] & names == set(op.ADDED_2_9_ITEMS) and not by["2"] & names
    # a window inside a stop keeps the key: a painter must not take the item for a solid bar
    page = op.layout_json(_deck([split], (D(2025, 6, 1), D(2025, 6, 30)))[0])
    assert page["items"][0]["pieces"] == []
    rows = oc.compare_json(_compared([split, kept], [split, late]))["rows"]
    assert {r["uid"]: "current_pieces" in r for r in rows} == {"1": True, "2": False}


# ── the whole of it, under windows, by the page-space oracle ──────────────────────────────────


def _quarters(items: list[op.OnePagerItem], months: int) -> Iterator[op.Window]:
    at, last = min(i.start for i in items).replace(day=1), max(i.finish for i in items)
    while at <= last:
        end = (at + dt.timedelta(days=31 * months)).replace(day=1)
        yield at, end - dt.timedelta(days=1)
        at = end


def test_no_slide_of_the_real_files_breaks_a_rule_of_the_page_under_any_quarter() -> None:
    items = _split(LTF)
    seen: Counter[str] = Counter()
    for window in (None, *_quarters(items, 3)):
        held = [i for i in items if window is None or op.overlaps(i.start, i.finish, window)]
        if not held:
            continue
        for lay in _deck(held, window):
            assert not po.faults(lay), (window, po.faults(lay)[:3])
            for p in lay.items:
                if p.pieces is not None:
                    seen["split"] += 1
                    seen["no piece"] += not p.pieces
                    seen["own row"] += bool(p.lines)
                    a, b = _around(p)
                    seen["name in a stop"] += not p.inside and not p.lines and p.x0 < a < b < p.x1
    assert seen["split"] >= 80 and seen["no piece"] >= 8 and seen["name in a stop"] >= 12, seen
    assert seen["own row"] <= 6, seen


def test_no_compare_slide_of_the_real_pair_breaks_a_rule_of_the_page_in_any_year() -> None:
    """Large_Test_File to Large_Test_File2: every task either file splits, every third gone from
    the current one."""
    prior, current = _doc(LTF), _doc(LTF2)
    uids = {i.uid for name in (LTF, LTF2) for i in _split(name)}
    gone = set(sorted(i.uid for i in _split(LTF))[::3])
    one = replace(prior, items=tuple(i for i in prior.items if i.uid in uids))
    two = replace(current, items=tuple(i for i in current.items if i.uid in uids - gone))
    doc = oc.compare_onepager_docs(one, two)
    seen: Counter[str] = Counter()
    for window in (None, *((D(y, 1, 1), D(y, 12, 31)) for y in range(2024, 2028))):
        view, _left = oc.window_compare(doc, window)
        if not view.rows:
            continue
        for lay in oc.build_compare_deck(view, TODAY, "T", window=window).pages:
            assert not po.faults(lay), (window, po.faults(lay)[:3])
            for p in lay.items:
                seen["split"] += p.pieces is not None
                seen["ghost"] += p.ghost_pieces is not None
                seen["removed"] += p.ghost_pieces is not None and p.status == oc.REMOVED
    assert seen["split"] >= 150 and seen["ghost"] >= 40 and seen["removed"] >= 15, seen


# ── the oracle's own teeth ────────────────────────────────────────────────────────────────────


def _broken(lay: Any, **changes: Any) -> set[str]:
    kinds = {f.kind for f in po.faults(replace(lay, items=[replace(lay.items[0], **changes)]))}
    return kinds & set(po.SPLIT_FAULT_KINDS)


def test_the_page_oracle_names_each_way_a_split_bar_can_be_wrong() -> None:
    lay, p = _one(
        _item("Install the pumps", LONG, part=0.4, percent=40), (D(2025, 1, 1), D(2025, 12, 31))
    )
    (a0, a1), (b0, b1), (c0, c1) = p.pieces
    assert _broken(lay) == set()
    # split_field: a stop closed; an end moved; two pieces swapped; dots on a piece; a bare stop
    assert _broken(lay, pieces=[(a0, b0), (b0, b1), (c0, c1)]) >= {"split_field"}
    assert _broken(lay, pieces=[(a0 + 1, a1), (b0, b1), (c0, c1)]) >= {"split_field"}
    assert _broken(lay, pieces=[(b0, b1), (a0, a1), (c0, c1)]) >= {"split_field"}
    assert _broken(lay, dots=[(a1 - 5, b0), *p.dots[1:]]) == {"split_field"}
    assert _broken(lay, dots=p.dots[1:]) == {"split_field"}
    # split_legend: no entry for the dots; an entry in other words; an entry and no dots
    split = next(e for e in lay.legend if e.kind == "split")
    for legend in ([], [replace(split, label="Dotted")], [split, split]):
        rest = [e for e in lay.legend if e.kind != "split"]
        kinds = {f.kind for f in po.faults(replace(lay, legend=[*rest, *legend]))}
        assert "split_legend" in kinds, legend
    assert "split_legend" in _broken(lay, dots=[])
    assert _broken(lay, pieces=None) == {"split_field"}
    # split_text: across an edge; in a stop in the inside ink; in a piece in the outside ink
    assert _broken(lay, label_x=a1 - 5, inside=True) >= {"split_text"}
    assert _broken(lay, label_x=a1 + 5, label_anchor="start", inside=True) >= {"split_text"}
    assert "split_text" in _broken(lay, label="x", label_w=4.0, label_x=a0 + 9, inside=False)
    # split_shade: over a stop; past the Stop; a finished piece left light; no mark; a mark too wide
    assert _broken(lay, shaded=[(a0, b0), *p.shaded[1:]]) == {"split_shade"}
    assert _broken(lay, shaded=[*p.shaded, (c0, c1)]) == {"split_shade"}
    assert _broken(lay, shaded=p.shaded[1:]) == {"split_shade"}
    assert _broken(lay, mark=None) == {"split_shade"}
    assert _broken(lay, mark=(p.mark[0] - 1, p.mark[1])) == {"split_shade"}


def test_the_deck_oracle_counts_a_split_bars_shading_as_shading() -> None:
    """A page whose only shaded bars are split ones needs its "Shaded" entry, and a page that shades
    none may not have it: the oracle asks both kinds of field."""
    (case,) = [c for c in deck_population.deck_cases() if c.ident == "t3-ssi-timeline-window"]
    st = deck_population.session(case)
    expect = deck_population.deck_expect(case, st, deck_population.old_layout(case))
    pages = _deck_of(st, case)
    at = next(n for n, lay in enumerate(pages) if any(p.shaded for p in lay.items))
    entry = {e.label for e in pages[at].legend}
    assert op.PROGRESS_LEGEND in entry

    def faults(keep: bool) -> list[str]:
        items = [
            replace(p, progress_x=None, **({} if keep else {"shaded": [], "mark": None}))
            for p in pages[at].items
        ]
        deck = {"pages": [*pages[:at], replace(pages[at], items=items), *pages[at + 1 :]]}
        d = deck_oracle._Deck(deck, expect)
        deck_oracle._d13_legend_not_page(d)
        return [str(f) for f in d.out if "'progress'" in str(f)]

    assert faults(keep=True) == [] and len(faults(keep=False)) == 1


def _deck_of(st: Any, case: Any) -> list[Any]:
    from schedule_forensics.web.onepager import onepager_deck

    today = deck_population.today(case)
    deck = onepager_deck(st, today, today)
    assert deck is not None
    return list(deck.pages)
