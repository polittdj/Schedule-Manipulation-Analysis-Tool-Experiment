"""LODESTAR 2.5 — how the two slides read a schedule's task (stage B3; CONTRACT G8, G28, G41-G43).

A task the schedule marks Milestone (``OnePagerItem.shape == "milestone"``) IS its finish for the
layout, whatever its stored start — a Summary too (the operator's ruling 7). Wherever either
layout asks WHEN such an item is, the answer is its stored FINISH (G42): its diamond stands
there, its label states that one date (``Name (m/d/yy)``), a date window holds it when it holds
the finish (and so does a logic link's end), it sorts and packs by it, the timescale is drawn
around it, and on Compare a row with such a task on EITHER side has no start delta — finish only,
missing in every table — and is never "start moved". The ITEM keeps its stored dates: every
table, ``Placed`` / ``PlacedCompare`` and a deck's alt text state them (G28; the alt text is what
a deck that lost its record is rebuilt from). A one-day task the file does NOT mark Milestone is a
bar at the 3-pt minimum carrying its date twice (G41: the contract's stated default; the operator
has not ruled). A schedule's task has no status column (``complete`` is ``None``, G29): its check
is drawn at ``percent >= 100`` (G8), and the slide's check, its legend and a deck's alt text
answer through ONE helper, ``onepager.item_done`` — on both slides. G43: none of it adds a layout
field (``Placed.milestone`` and ``Placed.done`` carry it). An Excel list (``shape == ""``) is drawn
exactly as before — B0's export pins and 2.4.0's census pins hold that; the controls here show
the Excel rule beside each schedule rule.

The oracle for WHERE is the slide's own axis — its ``t0``..``t1`` across ``x0``..``x1``, the
timescale's definition — read at the STORED dates of the item as built here, never at a position
the layout chose; for WHAT a deck says, the bytes of the deck and the PDF, read back here. Each
test was seen RED on the unchanged layout (stage B3's notes: ``62bb8c55``, the commands and the
summary lines) — but ``test_a_one_day_task_is_a_bar_that_carries_both_dates``, which pins what the
released layout already draws once the model says "not a milestone" (G41), and is red under the
dates-only mutant (``OnePagerItem.milestone`` as ``start == finish``).
"""

from __future__ import annotations

import datetime as dt
import gzip
import io
import json
import re
import xml.etree.ElementTree as ET
import zipfile
import zlib
from dataclasses import dataclass
from functools import cache
from pathlib import Path
from typing import Any

import pytest

from schedule_forensics.reports import onepager as op
from schedule_forensics.reports import onepager_compare as oc
from schedule_forensics.reports import schedule_read as sr
from schedule_forensics.reports.onepager import OnePagerDoc, OnePagerItem
from schedule_forensics.reports.onepager_links import Link
from schedule_forensics.reports.pdf import render_onepager_compare_pdf, render_onepager_pdf
from schedule_forensics.reports.pptx import (
    ITEM_DESCR,
    render_onepager_compare_pptx,
    render_onepager_pptx,
)

D = dt.date
TODAY = D(2027, 3, 15)
EMU = 12700
PAGE_H = 540.0
_P = "{http://schemas.openxmlformats.org/presentationml/2006/main}"
_A = "{http://schemas.openxmlformats.org/drawingml/2006/main}"
#: Two committed MSPDI files of one project, a day apart in the operator's history: the later
#: one marks two SUMMARY tasks Milestone (Unique IDs 45 and 142), each finishing a later day
#: than it starts; the earlier one has 142 as a plain summary task.
_HARD = Path(__file__).resolve().parents[1] / "fixtures" / "golden" / "fuse_hardfile"
_HARD_PRIOR, _HARD_CURRENT = (
    "Hard_File_updated3.mspdi.xml.gz",
    "Hard_File_updated3_24hr.mspdi.xml.gz",
)


def _task(
    name: str,
    start: dt.date,
    finish: dt.date,
    uid: str,
    *,
    shape: str = "task",
    percent: float = 0.0,
    lane: str = "Lane",
) -> OnePagerItem:
    """A schedule's task as its document carries it: its stored dates, ``complete`` ``None``,
    its % complete and the file's own Milestone field as ``shape`` (CONTRACT G29, G28)."""
    return OnePagerItem(
        lane, name, start, finish, int(uid) + 1, None, "", uid, percent=percent, shape=shape
    )


def _doc(items: list[OnePagerItem], source: str = "schedule.mpp") -> OnePagerDoc:
    """A schedule's document as far as the layout and the comparison read one (G30: its rows
    carry the Unique ID in column B; it has no status column)."""
    return OnePagerDoc(source, "Schedule", tuple(items), (), (), uid_column="B", derived="schedule")


def _x(lay: Any, day: dt.date) -> float:
    """Where the slide's axis puts ``day``: ``t0``..``t1`` across ``x0``..``x1``."""
    t0, t1 = D.fromisoformat(lay.t0), D.fromisoformat(lay.t1)
    return float(lay.x0 + (day - t0).days / (t1 - t0).days * (lay.x1 - lay.x0))


def _placed(lay: Any, name: str) -> Any:
    (p,) = [p for p in lay.items if p.name == name]
    return p


def _compare(prior: list[OnePagerItem], current: list[OnePagerItem]) -> oc.CompareDoc:
    return oc.compare_onepager_docs(_doc(prior, "prior.mpp"), _doc(current, "current.mpp"))


@dataclass(frozen=True)
class _Risk:
    lane: str
    name: str
    date: dt.date
    prob: str
    row: int
    key: str


@cache
def _hard(name: str) -> sr.Schedule:
    return sr.read_mspdi(gzip.decompress((_HARD / name).read_bytes()), name)


def _hard_items(name: str, uids: tuple[int, ...]) -> list[OnePagerItem]:
    """The tasks ``uids`` of one of the two files, each as a schedule's item: the file's stored
    dates, its % complete, and ``shape`` by the file's own Milestone field (G4, G28)."""
    by_uid = {t.uid: t for t in _hard(name).tasks}
    out = []
    for uid in uids:
        t = by_uid[uid]
        assert t.start is not None and t.finish is not None
        out.append(
            _task(
                t.name,
                t.start.date(),
                t.finish.date(),
                str(uid),
                shape="milestone" if t.milestone else "task",
                percent=t.percent,
                lane="Launch",
            )
        )
    return out


# ── reading the exports back ──────────────────────────────────────────────────────────────────


def _deck_shapes(deck: bytes) -> dict[str, ET.Element]:
    """Every shape of the deck's slide by its name (each name here is drawn once)."""
    with zipfile.ZipFile(io.BytesIO(deck)) as zf:
        root = ET.fromstring(zf.read("ppt/slides/slide1.xml"))
    out: dict[str, ET.Element] = {}
    for sp in root.iter(f"{_P}sp"):
        c = sp.find(f".//{_P}cNvPr")
        if c is not None:
            out[c.get("name", "")] = sp
    return out


def _centre(sp: ET.Element) -> tuple[float, float]:
    """A deck shape's centre, in slide points."""
    off, ext = sp.find(f".//{_A}xfrm/{_A}off"), sp.find(f".//{_A}xfrm/{_A}ext")
    assert off is not None and ext is not None
    x, y = int(off.get("x", "0")), int(off.get("y", "0"))
    return (x + int(ext.get("cx", "0")) / 2) / EMU, (y + int(ext.get("cy", "0")) / 2) / EMU


def _record(sp: ET.Element) -> dict[str, Any]:
    """The item record a deck's shape carries in its alt text (``ITEM_DESCR`` then JSON)."""
    c = sp.find(f".//{_P}cNvPr")
    assert c is not None
    descr = c.get("descr", "")
    assert descr.startswith(ITEM_DESCR), descr[:40]
    record: dict[str, Any] = json.loads(descr[len(ITEM_DESCR) :])
    return record


def _pdf_ops(pdf: bytes) -> str:
    """Every content stream of the PDF, inflated here — not by the module under test."""
    out = []
    for m in re.finditer(rb"/Filter /FlateDecode /Length (\d+) >>\nstream\n", pdf):
        out.append(zlib.decompress(pdf[m.end() : m.end() + int(m.group(1))]).decode("latin-1"))
    return "\n".join(out)


_NUM = r"(-?[\d.]+)"
_DIAMOND = re.compile(rf"{_NUM} {_NUM} m {_NUM} {_NUM} l {_NUM} {_NUM} l {_NUM} {_NUM} l h")


def _pdf_diamond(ops: str, name: str) -> tuple[float, float]:
    """The centre of the diamond the PDF painted under the mark ``% name``, in slide points."""
    head = f"% {name}\n"
    assert ops.count(head) == 1, (name, ops.count(head))
    line = ops.split(head, 1)[1].split("\n", 1)[0]
    m = _DIAMOND.search(line)
    assert m is not None, line[:120]
    top_x, _top_y, _rx, mid_y = (float(m.group(i)) for i in (1, 2, 3, 4))
    return top_x, PAGE_H - mid_y


# ── where it stands ───────────────────────────────────────────────────────────────────────────


def test_a_marked_milestone_that_started_earlier_stands_at_its_finish_with_one_date() -> None:
    """The finding stage B3 started from (map M1, hazard 3): with G28's rule on the property
    alone, the released layout drew this diamond at its START (x 254.5 against its finish's
    672.8) labelled with both dates. Now: at its finish, one date — on both slides, its prior
    ghost and a REMOVED row's ghost too, the move's arrow ending at the diamond, and a logic link
    naming it by that one date."""
    gate = _task("Gate", D(2027, 2, 1), D(2027, 5, 3), "3", shape="milestone")
    lay = op.build_layout([_task("Build", D(2027, 1, 4), D(2027, 6, 30), "1"), gate], TODAY, "T")
    p = _placed(lay, "Gate")
    assert p.milestone and p.x0 == p.x1
    assert p.x0 == pytest.approx(_x(lay, gate.finish))
    assert abs(_x(lay, gate.start) - _x(lay, gate.finish)) > 100  # the two are told apart
    assert p.label == "Gate (5/3/27)"
    assert (p.start_label, p.finish_label) == ("", "")  # a milestone draws no date runs (G1)

    cd = _compare(
        [
            _task("Gate", D(2027, 2, 1), D(2027, 4, 26), "10"),  # a TASK in the prior list
            _task("Review", D(2027, 1, 4), D(2027, 3, 1), "11", shape="milestone"),
            _task("Gone", D(2027, 1, 11), D(2027, 2, 15), "12", shape="milestone"),
        ],
        [
            _task("Gate", D(2027, 2, 8), D(2027, 5, 3), "10", shape="milestone"),
            _task("Review", D(2027, 1, 20), D(2027, 3, 8), "11", shape="milestone"),
        ],
    )
    cl = oc.build_compare_layout(cd, TODAY, "C")
    now, review, gone = (_placed(cl, name) for name in ("Gate", "Review", "Gone"))
    assert now.milestone and now.x0 == now.x1 == pytest.approx(_x(cl, D(2027, 5, 3)))
    assert now.label == "Gate (5/3/27)"
    # its prior shape was a bar over its two dates; the slip's arrow runs to the diamond
    assert (now.ghost_x0, now.ghost_x1) == pytest.approx(
        (_x(cl, D(2027, 2, 1)), _x(cl, D(2027, 4, 26)))
    )
    assert (now.arrow_x0, now.arrow_x1) == pytest.approx((now.ghost_x1, now.x0))
    assert review.x0 == pytest.approx(_x(cl, D(2027, 3, 8))) and review.label == "Review (3/8/27)"
    assert review.ghost_milestone and review.ghost_x0 == pytest.approx(_x(cl, D(2027, 3, 1)))
    # a REMOVED milestone's only shape is its ghost: at its prior finish, its one date
    assert gone.x0 is None and gone.ghost_x0 == pytest.approx(_x(cl, D(2027, 2, 15)))
    assert gone.label == "Gone (2/15/27)"
    # how a logic link names the row
    (row,) = [r for r in cd.rows if r.name == "Gate"]
    assert oc.row_label(row) == "Lane · Gate (5/3/27)"


# ── when it is: the window, the timescale, the order ──────────────────────────────────────────


def test_it_is_in_the_window_and_in_the_order_its_finish_gives_it() -> None:
    """A date window holds a marked milestone when it holds its FINISH — by its stored span the
    released layout kept one whose finish lies past the window ("drawn cut at the edge", with
    nowhere to stand) and drew one that started before the window at that start, 174.6 pt LEFT
    of the chart, off the slide. The timescale is drawn around its finish, it sorts and packs by
    it, a logic link's end at it is on the slide when its finish is, and a risk dated before it
    is outside the list's own span. The same on Compare, side by side."""
    win = (D(2027, 1, 1), D(2027, 3, 31))
    straddler = _task("Straddler", D(2026, 12, 15), D(2027, 1, 20), "1")
    out_by_finish = _task("Out by finish", D(2027, 2, 1), D(2027, 5, 3), "2", shape="milestone")
    in_by_finish = _task("In by finish", D(2026, 12, 1), D(2027, 3, 15), "3", shape="milestone")
    kept, omitted = op.window_items([straddler, out_by_finish, in_by_finish], win)
    assert [i.name for i in kept] == ["Straddler", "In by finish"]
    assert [i.name for i in omitted] == ["Out by finish"]
    wdoc, said = op.windowed_doc(_doc([straddler, out_by_finish, in_by_finish]), win)
    # a schedule's task is named by its Unique ID, never by a row of a sheet the operator never
    # saw (stage B11, CONTRACT G48: this line read "(5/3/27, row 3)")
    assert said == ["Lane · Out by finish (5/3/27, Unique ID 2)"]
    with pytest.raises(ValueError, match="outside the window"):
        op.build_layout([out_by_finish], TODAY, "T", window=win)
    keys = {it.name: it.key for it in op.keyed(wdoc.items)}
    link = Link(keys["Straddler"], keys["In by finish"], "FS")
    wl = op.build_layout(wdoc.items, TODAY, "T", window=win, links=[link])
    inside = _placed(wl, "In by finish")
    assert wl.x0 <= inside.x0 <= wl.x1 and inside.x0 == pytest.approx(_x(wl, in_by_finish.finish))
    assert inside.label == "In by finish (3/15/27)"
    (cut,) = [n for n in wl.notes if "run past the date window" in n]
    assert "Straddler" in cut and "In by finish" not in cut
    assert len(wl.links) == 1 and not wl.link_notes  # its end, at 3/15, is on the slide

    # the order a swimlane is packed in, the timescale, and the list's own span
    alpha = _task("Alpha bar", D(2027, 1, 4), D(2027, 1, 30), "4")
    mark = _task("Mark", D(2026, 12, 1), D(2027, 4, 1), "5", shape="milestone")
    beta = _task("Beta bar", D(2027, 2, 1), D(2027, 2, 20), "6")
    risk = _Risk("Lane", "Early risk", D(2026, 12, 20), "high", 9, "risk-1")
    lay = op.build_layout([alpha, mark, beta], TODAY, "T")
    assert [p.name for p in lay.items] == ["Alpha bar", "Beta bar", "Mark"]
    # ... on the last row: its finish, 4/1, is the last of the three (lead note: row 0 until
    # LODESTAR 2.9, which shares no row of so small a slide)
    assert _placed(lay, "Mark").row == 2
    assert lay.t0 == "2027-01-01"  # never widened to its stored start's month
    rl = op.build_layout([alpha, mark, beta], TODAY, "T", risks=[risk])
    assert any("dated outside the list's own span (1/4/27 to 4/1/27)" in n for n in rl.notes)

    cd = _compare(
        [
            _task("Late gate", D(2027, 2, 1), D(2027, 4, 20), "20", shape="milestone"),
            _task("Early gate", D(2026, 11, 2), D(2027, 2, 1), "21", shape="milestone"),
            _task("Plain", D(2027, 1, 18), D(2027, 2, 26), "22"),
        ],
        [
            _task("Late gate", D(2027, 2, 15), D(2027, 4, 27), "20", shape="milestone"),
            _task("Early gate", D(2026, 11, 2), D(2027, 2, 8), "21", shape="milestone"),
            _task("Plain", D(2027, 1, 25), D(2027, 3, 5), "22"),
        ],
    )
    full = oc.build_compare_layout(cd, TODAY, "C")
    assert full.t0 == "2027-01-01"  # not widened to 11/2/26, where no diamond stands
    # lead note: by the finish since LODESTAR 2.9 (Plain, the first to start, came first before)
    assert [p.name for p in full.items] == ["Early gate", "Plain", "Late gate"]
    wcd, gone = oc.window_compare(cd, win)
    assert [r.name for r in wcd.rows] == ["Early gate", "Plain"]
    assert gone == ["Lane · Late gate — slipped (prior 4/20/27, current 4/27/27)"]
    ckeys = {r.name: r.key for r in wcd.rows}
    cl = oc.build_compare_layout(
        wcd, TODAY, "C", window=win, full=cd, links=[Link(ckeys["Plain"], ckeys["Early gate"])]
    )
    early = _placed(cl, "Early gate")
    assert early.x0 == pytest.approx(_x(cl, D(2027, 2, 8)))
    assert early.ghost_x0 == pytest.approx(_x(cl, D(2027, 2, 1)))
    assert not [n for n in cl.notes if "Early gate" in n]  # not "cut at the window's edge"
    assert len(cl.links) == 1 and not cl.link_notes


# ── a one-day TASK (G41) ──────────────────────────────────────────────────────────────────────


def test_a_one_day_task_is_a_bar_that_carries_both_dates() -> None:
    """G41, the contract's stated default (the operator has not ruled): a task the file does NOT
    mark Milestone whose dates fall on one day is a BAR at the layout's 3-pt minimum, and a bar
    carries its start date on the left and its finish date on the right — the same date twice.
    The released layout already draws it so once the model says "not a milestone": this pins
    it, so a change is a decision, never a drift. RED under the dates-only mutant (the model's
    ``milestone`` as ``start == finish``: a diamond with one date). An Excel list's one-day row
    stays a milestone, as before."""
    day = D(2027, 3, 1)
    excel = OnePagerItem("Lane", "Excel one-day row", D(2027, 5, 20), D(2027, 5, 20), 9)
    lay = op.build_layout(
        [
            _task("Build", D(2027, 1, 4), D(2027, 6, 30), "1"),
            _task("One day", day, day, "2"),
            excel,
        ],
        TODAY,
        "T",
    )
    p = _placed(lay, "One day")
    assert not p.milestone and p.x0 == pytest.approx(_x(lay, day))
    assert p.x1 - p.x0 == pytest.approx(3.0)
    assert (p.label, p.start_label, p.finish_label) == ("One day", "3/1/27", "3/1/27")
    row = _placed(lay, "Excel one-day row")
    assert row.milestone and row.label == "Excel one-day row (5/20/27)"

    week_on = D(2027, 3, 8)
    cl = oc.build_compare_layout(
        _compare([_task("One day", day, day, "2")], [_task("One day", week_on, week_on, "2")]),
        TODAY,
        "C",
    )
    c = _placed(cl, "One day")
    assert not c.milestone and c.x1 - c.x0 == pytest.approx(3.0)
    assert c.x0 == pytest.approx(_x(cl, D(2027, 3, 8)))
    assert (c.start_label, c.finish_label) == ("3/8/27", "3/8/27")
    assert c.ghost_milestone is False and c.ghost_x1 - c.ghost_x0 == pytest.approx(3.0)


# ── a Summary the file marks Milestone (ruling 7) ─────────────────────────────────────────────


def test_a_summary_the_file_marks_milestone_is_drawn_as_a_milestone() -> None:
    """The operator's ruling 7 on REAL files: two SUMMARY tasks of a committed schedule the file
    also marks Milestone, each finishing a later day than it starts (stage A's reader says so),
    are milestones — diamonds at their finishes with one date, the one that is 100 % complete
    with its check — and on Compare the one the earlier file had as a plain summary task gets
    no start delta. (A summary's own span is its children's: the released layout drew it at its
    start with both dates.)"""
    current = _hard(_HARD_CURRENT)
    by_uid = {t.uid: t for t in current.tasks}
    for uid in (45, 142):
        t = by_uid[uid]
        assert t.summary and t.milestone and t.start and t.finish
        assert t.start.date() < t.finish.date()
    assert by_uid[45].percent == 100.0
    uids = (45, 141, 142, 143)
    items = _hard_items(_HARD_CURRENT, uids)
    lay = op.build_layout(items, D(2026, 11, 1), "T")
    for it in items:
        if it.uid in ("45", "142"):
            p = _placed(lay, it.name)
            assert p.milestone and p.x0 == p.x1 == pytest.approx(_x(lay, it.finish)), it.name
            assert p.label == f"{it.name} ({op.mdy(it.finish)})"
            assert p.done is (it.uid == "45")
    prior = _hard_items(_HARD_PRIOR, uids)
    assert [it.shape for it in prior if it.uid == "142"] == ["task"]
    cd = oc.compare_onepager_docs(_doc(prior, "prior.mpp"), _doc(items, "current.mpp"))
    (row,) = [r for r in cd.rows if r.uid == "142"]
    assert row.current_milestone and not row.prior_milestone and row.start_delta_days is None
    cl = oc.build_compare_layout(cd, D(2026, 11, 1), "C")
    c = _placed(cl, row.name)
    assert c.milestone and c.x0 == pytest.approx(_x(cl, D(2026, 11, 15)))
    assert c.label == f"{row.name} (11/15/26)"


# ── no start delta ────────────────────────────────────────────────────────────────────────────


def test_a_row_with_a_marked_milestone_on_either_side_has_no_start_delta() -> None:
    """G42 on Compare: a row with a task the file marks Milestone on EITHER side has no start
    delta — finish only, missing in every table — and is never START_MOVED: a stored start
    moving under a kept finish moves no diamond. The released comparison gave a start delta to
    every pair (a task that became a milestone: "start +7 cal d"; a milestone whose start moved
    under its finish: START_MOVED). A task's start move is still its own status, and an Excel
    list's milestone (a one-day row) keeps 2.4's rule."""
    marked = ("Became a milestone", "Stopped being one", "Start moved, finish kept", "Both moved")
    cd = _compare(
        [
            _task("Became a milestone", D(2027, 2, 1), D(2027, 4, 26), "1"),
            _task("Stopped being one", D(2027, 1, 4), D(2027, 3, 1), "2", shape="milestone"),
            _task("Start moved, finish kept", D(2027, 1, 4), D(2027, 3, 1), "3", shape="milestone"),
            _task("Both moved", D(2027, 1, 4), D(2027, 3, 1), "4", shape="milestone"),
            _task("Plain task", D(2027, 1, 4), D(2027, 3, 1), "5"),
        ],
        [
            _task("Became a milestone", D(2027, 2, 8), D(2027, 5, 3), "1", shape="milestone"),
            _task("Stopped being one", D(2027, 1, 20), D(2027, 3, 8), "2"),
            _task("Start moved, finish kept", D(2027, 2, 1), D(2027, 3, 1), "3", shape="milestone"),
            _task("Both moved", D(2027, 1, 20), D(2027, 3, 8), "4", shape="milestone"),
            _task("Plain task", D(2027, 1, 11), D(2027, 3, 1), "5"),
        ],
    )
    rows = {r.name: r for r in cd.rows}
    for name in marked:
        r = rows[name]
        assert r.start_delta_days is None, name
        assert r.status != oc.START_MOVED, name
        assert not [c for c in oc.row_changes(r) if c.startswith("start ")], name
    assert rows["Start moved, finish kept"].status == oc.UNCHANGED
    assert oc.row_changes(rows["Became a milestone"]) == ("finish +7 cal d (4/26/27 to 5/3/27)",)
    assert oc.row_changes(rows["Both moved"]) == ("moved +7 cal d (3/1/27 to 3/8/27)",)
    assert (rows["Plain task"].start_delta_days, rows["Plain task"].status) == (7, oc.START_MOVED)
    assert cd.totals.start_moved == 1
    # missing in every table: the change log, the Excel tableset, the layout, the JSON
    log = {e.name: e for e in oc.change_log(cd)}
    assert all(log[name].start_delta_days is None for name in marked if name in log)
    (table, *_rest) = oc.compare_tableset(cd).tables
    col = table.headers.index("Start delta (calendar days)")
    cells = {cells[1]: cells[col] for cells in table.rows}
    assert [cells[name] for name in marked] == [None] * 4 and cells["Plain task"] == 7
    cl = oc.build_compare_layout(cd, TODAY, "C")
    assert [_placed(cl, name).start_delta_days for name in marked] == [None] * 4
    as_json = {row["name"]: row for row in oc.compare_json(cd)["rows"]}
    assert [as_json[name]["start_delta_days"] for name in marked] == [None] * 4
    # an Excel list: an activity that became a one-day row keeps its start delta (2.4's rule)
    was = OnePagerItem("L", "Ex", D(2027, 2, 1), D(2027, 3, 1), 2)  # an activity ...
    now = OnePagerItem("L", "Ex", D(2027, 3, 8), D(2027, 3, 8), 2)  # ... a one-day row now
    excel = oc.compare_onepager_docs(
        OnePagerDoc("p.xlsx", "S", (was,), (), ()), OnePagerDoc("c.xlsx", "S", (now,), (), ())
    )
    (er,) = excel.rows
    assert er.start_delta_days == 35 and "start +35 cal d (2/1/27 to 3/8/27)" in oc.row_changes(er)


# ── the check ─────────────────────────────────────────────────────────────────────────────────


def test_the_check_the_legend_and_the_alt_text_answer_from_the_percent() -> None:
    """G8 / G29: a schedule's task carries no status column, so its check is drawn at
    ``percent >= 100`` — and the three readers of completion (the slide's check, the legend's
    entry for it, a deck's alt text) answer through ONE helper, so they cannot disagree: on the
    released code the 100 % task drew no check, the legend had no entry and the record said
    ``null``. Both slides; on Compare the check is the CURRENT shape's (a prior ghost's record
    says nothing), the comparison's flags and counts read the same answer. An Excel list's
    answer is its status column, as before."""
    items = [
        _task("Done", D(2027, 1, 4), D(2027, 2, 1), "1", percent=100.0),
        _task("Nearly", D(2027, 2, 1), D(2027, 3, 1), "2", percent=99.5),
        _task("Not begun", D(2027, 3, 1), D(2027, 4, 1), "3", percent=0.0),
        _task("Done gate", D(2027, 3, 20), D(2027, 4, 12), "4", percent=100.0, shape="milestone"),
    ]
    want = {"Done": True, "Nearly": False, "Not begun": False, "Done gate": True}
    lay = op.build_layout(items, TODAY, "T")  # a schedule document's status column is ""
    assert {p.name: p.done for p in lay.items} == want
    assert {it.name: op.item_done(it) for it in items} == want
    assert "done" in [e.kind for e in lay.legend]
    shapes = _deck_shapes(render_onepager_pptx(lay, marking="CUI", source="s", settings={}))
    records = {
        name.split(": ", 1)[1]: _record(sp)
        for name, sp in shapes.items()
        if name.startswith(("Activity: ", "Milestone: "))
    }
    assert {name: records[name]["complete"] for name in want} == want

    cd = _compare(
        [
            _task("Finished now", D(2027, 1, 4), D(2027, 2, 1), "1", percent=50.0),
            _task("Reopened", D(2027, 2, 1), D(2027, 3, 1), "2", percent=100.0),
            _task("Done and dropped", D(2027, 1, 11), D(2027, 1, 29), "3", percent=100.0),
        ],
        [
            _task("Finished now", D(2027, 1, 4), D(2027, 2, 8), "1", percent=100.0),
            _task("Reopened", D(2027, 2, 1), D(2027, 3, 1), "2", percent=80.0),
            _task("New and done", D(2027, 3, 1), D(2027, 3, 12), "4", percent=100.0),
        ],
    )
    rows = {r.name: r for r in cd.rows}
    assert {n: (r.prior_complete, r.current_complete) for n, r in rows.items()} == {
        "Finished now": (False, True),
        "Reopened": (True, False),
        "New and done": (None, True),
        "Done and dropped": (True, None),
    }
    assert cd.completion and cd.totals.complete == 2
    assert [f for f in cd.flags if "Reopened" in f and "not complete in the current" in f]
    cl = oc.build_compare_layout(cd, TODAY, "C")
    done = {"Finished now": True, "Reopened": False, "New and done": True}
    assert {n: _placed(cl, n).done for n in done} == done
    assert "done" in [e.kind for e in cl.legend]
    cshapes = _deck_shapes(render_onepager_compare_pptx(cl, marking="CUI", source="s", settings={}))
    current = {
        n.split(": ", 1)[1]: _record(sp)["complete"]
        for n, sp in cshapes.items()
        if n.startswith(("Activity: ", "Milestone: "))
    }
    assert current == done
    ghosts = [_record(sp) for n, sp in cshapes.items() if n.startswith("Prior activity: ")]
    assert ghosts and all(g["complete"] is None for g in ghosts)

    # an Excel list: its status column decides, as before; with none, nothing is said
    excel = [
        OnePagerItem("L", "Closed", D(2027, 1, 4), D(2027, 2, 1), 2, True),
        OnePagerItem("L", "Open", D(2027, 2, 1), D(2027, 3, 1), 3, False),
    ]
    el = op.build_layout(excel, TODAY, "T", status_column="E")
    assert {p.name: p.done for p in el.items} == {"Closed": True, "Open": False}
    erec = _deck_shapes(render_onepager_pptx(el, marking="CUI", source="s", settings={}))
    said = [_record(erec[f"Activity: {name}"])["complete"] for name in ("Closed", "Open")]
    assert said == [True, False]
    bare = [OnePagerItem("L", "Unsaid", D(2027, 1, 4), D(2027, 2, 1), 2)]
    nl = op.build_layout(bare, TODAY, "T")
    assert "done" not in [e.kind for e in nl.legend]
    nrec = _deck_shapes(render_onepager_pptx(nl, marking="CUI", source="s", settings={}))
    assert _record(nrec["Activity: Unsaid"])["complete"] is None


# ── the exports ───────────────────────────────────────────────────────────────────────────────


def test_both_exports_put_the_diamond_where_the_layout_did() -> None:
    """Both exporters draw from the layout: the diamond of a marked milestone that started
    earlier stands, in the PowerPoint's shape and in the PDF's path read back out of the bytes,
    exactly where the layout put it — at its FINISH — on both slides, the prior ghost's too."""
    gate = _task("Gate", D(2027, 2, 1), D(2027, 5, 3), "3", shape="milestone")
    lay = op.build_layout([_task("Build", D(2027, 1, 4), D(2027, 6, 30), "1"), gate], TODAY, "T")
    p = _placed(lay, "Gate")
    assert p.x0 == pytest.approx(_x(lay, gate.finish))
    deck = _deck_shapes(render_onepager_pptx(lay, marking="CUI", source="s"))
    assert _centre(deck["Milestone: Gate"]) == pytest.approx((p.x0, p.y), abs=1e-3)
    ops = _pdf_ops(render_onepager_pdf(lay, marking="CUI", source="s", made=TODAY))
    assert _pdf_diamond(ops, "Milestone: Gate") == pytest.approx((p.x0, p.y), abs=1e-3)

    cl = oc.build_compare_layout(
        _compare(
            [_task("Review", D(2027, 1, 4), D(2027, 3, 1), "11", shape="milestone")],
            [_task("Review", D(2027, 1, 20), D(2027, 3, 8), "11", shape="milestone")],
        ),
        TODAY,
        "C",
    )
    c = _placed(cl, "Review")
    assert c.x0 == pytest.approx(_x(cl, D(2027, 3, 8)))
    assert c.ghost_x0 == pytest.approx(_x(cl, D(2027, 3, 1)))
    cdeck = _deck_shapes(render_onepager_compare_pptx(cl, marking="CUI", source="s"))
    assert _centre(cdeck["Milestone: Review"]) == pytest.approx((c.x0, c.y), abs=1e-3)
    assert _centre(cdeck["Prior milestone: Review"]) == pytest.approx((c.ghost_x0, c.y), abs=1e-3)
    cops = _pdf_ops(render_onepager_compare_pdf(cl, marking="CUI", source="s", made=TODAY))
    assert _pdf_diamond(cops, "Milestone: Review") == pytest.approx((c.x0, c.y), abs=1e-3)
    assert _pdf_diamond(cops, "Prior milestone: Review") == pytest.approx(
        (c.ghost_x0, c.y), abs=1e-3
    )


# ── what it says its dates are ────────────────────────────────────────────────────────────────


def test_a_marked_milestone_keeps_its_stored_start_in_placed_and_in_the_alt_text() -> None:
    """Attack SK1-01's corollary: the layout moves where a marked milestone is DRAWN, never what
    ``Placed`` says its dates are — the alt text writes ``Placed.start`` / ``finish``, and a deck
    that lost its record restores the stored start from them (stage B5). RED on the released
    layout by its diamond (at the start); RED under the mutant ``Placed.start`` = the finish."""
    gate = _task("Gate", D(2027, 2, 1), D(2027, 5, 3), "3", shape="milestone")
    lay = op.build_layout([_task("Build", D(2027, 1, 4), D(2027, 6, 30), "1"), gate], TODAY, "T")
    p = _placed(lay, "Gate")
    assert p.x0 == pytest.approx(_x(lay, gate.finish))  # drawn at its finish ...
    assert (p.start, p.finish) == ("2027-02-01", "2027-05-03")  # ... its stored dates kept
    deck = _deck_shapes(render_onepager_pptx(lay, marking="CUI", source="s", settings={}))
    record = _record(deck["Milestone: Gate"])
    assert (record["start"], record["finish"]) == ("2027-02-01", "2027-05-03")

    cl = oc.build_compare_layout(
        _compare(
            [_task("Review", D(2027, 1, 4), D(2027, 3, 1), "11", shape="milestone")],
            [_task("Review", D(2027, 1, 20), D(2027, 3, 8), "11", shape="milestone")],
        ),
        TODAY,
        "C",
    )
    c = _placed(cl, "Review")
    assert c.x0 == pytest.approx(_x(cl, D(2027, 3, 8)))
    assert (c.prior_start, c.prior_finish) == ("2027-01-04", "2027-03-01")
    assert (c.current_start, c.current_finish) == ("2027-01-20", "2027-03-08")
    cdeck = _deck_shapes(render_onepager_compare_pptx(cl, marking="CUI", source="s", settings={}))
    now, was = _record(cdeck["Milestone: Review"]), _record(cdeck["Prior milestone: Review"])
    assert (now["side"], now["start"], now["finish"]) == ("current", "2027-01-20", "2027-03-08")
    assert (was["side"], was["start"], was["finish"]) == ("prior", "2027-01-04", "2027-03-01")
