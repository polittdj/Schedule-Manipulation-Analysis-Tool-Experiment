"""DATES AT THE BAR (LODESTAR 2.4) — the LAYOUT's side of the operator's ruling of 2026-12-01:

    "The task name can go either on the right or the left of bar but the start day for a task
    should always be to the left and the finish to the right of the bar, or inside the bar
    extents if necessary."

An activity's label was ONE string, its name and then both dates in a parenthesis. It is now
THREE runs — the start date at the bar's left end, the finish date at its right end, the name —
placed by ``reports.onepager.place_runs`` on both slides, behind ONE switch,
``reports.onepager.DATE_RUNS``.

What this module proves, each claim seen red before it was trusted (the red / green pairs are in
the unit's build notes):

* the SWITCH: off, every slide of the seeded population (324 Timeline + 324 Compare, through the
  real intake) is 2.2's key for key once the new keys are taken off — against a PRISTINE checkout
  when ``LODESTAR_PRISTINE_SRC`` names its ``src`` (skipped by name otherwise), and against a
  pinned digest of that same list always;
* PLACEMENT, branch by branch, on bars whose every expected x is derived by hand from the advance
  tables (a date is digits at 0.600 em and slashes at 0.383 em in the widest face a painter sets
  it in);
* NOTHING OVERLAPS on the population with the switch on — by this module's OWN box arithmetic
  (``date_run_problems``), not the page-space oracle's: that one is another author's, written
  apart from the layout;
* ``place_runs`` itself keeps the ruling's invariants on 40,000 seeded random rows of every kind
  either slide can hand it (``random_row``, ``row_faults``) — the corners no seeded slide holds;
* the operator's RULING 5 (2026-12-02): a bar whose date has no place keeps ONE label, its name
  with both dates, BESIDE the bar on whichever side holds it — never inside it — and a line of
  its own under the bar only when neither side does (``place_label(..., inside=False)``);
* A NAME STANDS BY ITS OWN ITEM (the D1 attack's F5, 2026-12-02): a name that stands beyond its
  bar's outside date is nearer that date than any other item's shape in EVERY face a painter
  sets it in — a date's cell is sized in the widest face, and in a narrower one its ink ends
  short of the cell, so the name keeps that much air beyond itself (``name_air``);
* the layout TELLS the painters whether its dates are at the bar (flag G20): one field of the
  slide itself, ``date_runs``, among ``ADDED_2_4``;
* Python 3.10: the two layout modules lay ten slides out under a real 3.10 exactly as here
  (skipped by name when the machine has none).

Both slides are here: the Timeline's branches first, then the Compare slide's own (the PRIOR
ghost, the move's connector, a REMOVED row, a NEW row with its tag).
"""

from __future__ import annotations

import dataclasses
import datetime as dt
import hashlib
import json
import math
import os
import pickle
import random
import shutil
import subprocess
import sys
from collections import Counter, defaultdict
from collections.abc import Callable, Iterator
from itertools import pairwise
from pathlib import Path
from typing import Any

import pytest

from schedule_forensics.reports import onepager as op
from schedule_forensics.reports import onepager_compare as oc
from schedule_forensics.reports import onepager_links as ol
from schedule_forensics.reports import onepager_metrics as om

TESTS = Path(__file__).resolve().parents[1]
#: The dash 2.2's one label sets between its two dates (U+2013).
DASH = chr(0x2013)
#: The chart of a Timeline slide whose swimlane names fit the default column.
CHART = (112.0, 944.0)
PT = 10.0
#: At 10 pt, by hand from the advance tables: a digit is 0.600 em and a slash 0.383 em in IBM
#: Plex Sans 400 (Helvetica and Helvetica-Bold set both narrower: 0.556 and 0.278), so
#: ``9/1/26`` — four digits, two slashes — is 4 x 6.00 + 2 x 3.83 = 31.66 pt, and ``12/5/26`` —
#: five digits, two slashes — is 5 x 6.00 + 2 x 3.83 = 37.66 pt. Inside a bar the bolder face is
#: reserved too; for a date it is the narrower one, so an inside date is as wide as an outside one.
S_TEXT, S_W = "9/1/26", 31.66
F_TEXT, F_W = "12/5/26", 37.66
#: The run fields of an item that draws no date run, in ``ADDED_2_4_ITEMS``' order.
NOTHING = ["", None, "", False, "", None, "", False, 0.0, 0.0]


def runs(
    bar: tuple[float, float], name: str = "Test", chart: tuple[float, float] = CHART, **kw: Any
) -> op.LabelSpot | None:
    return op.place_runs(name, S_TEXT, F_TEXT, bar, chart, PT, **kw)


def placed(spot: op.LabelSpot | None) -> op.LabelSpot:
    assert spot is not None, "the dates have a place: the bar must draw its three runs"
    return spot


def dates(spot: op.LabelSpot) -> tuple[op.DateRun, op.DateRun]:
    assert spot.start is not None and spot.finish is not None
    return spot.start, spot.finish


# ── the constants and the fields ──────────────────────────────────────────────────────────────


def test_the_hand_derived_date_widths_are_the_advance_tables() -> None:
    """The two numbers every expected x below is derived from."""
    assert om.advance_units("0", om.SANS_400) == 600 and om.advance_units("/", om.SANS_400) == 383
    assert op.label_width(S_TEXT, PT) == pytest.approx(S_W, abs=1e-9)
    assert op.label_width(F_TEXT, PT) == pytest.approx(F_W, abs=1e-9)
    # the bolder face an inside text is set in is the narrower one for a date
    assert om.text_width(F_TEXT, PT, om.HELVETICA_BOLD) < F_W
    assert op.inside_width(S_TEXT, PT) == pytest.approx(S_W, abs=1e-9)
    assert op.inside_width(F_TEXT, PT) == pytest.approx(F_W, abs=1e-9)
    # ... and for a text it is the WIDER one: an inside reserve is never under a painter's face
    bold = om.text_width("Test", PT, om.HELVETICA_BOLD)  # 20.56 pt, against 19.59 regular
    assert op.inside_width("Test", PT) == pytest.approx(bold) and bold > op.label_width("Test", PT)


def test_the_switch_is_on_and_the_constants_are_the_contracts() -> None:
    assert op.DATE_RUNS is True
    assert (op.DATE_GAP, op.DATE_PAD, op.DATE_SPLIT) == (5.0, 2.0, 4.0)
    # why 5.0: a link's arrowhead (its tip ON the bar's edge) stands in the gap, 0.8 pt clear of
    # the date; at a label's 3-pt gap it lay on 1.2 pt of the text
    head, date_gap, label_gap, air = ol.HEAD, op.DATE_GAP, op.LABEL_GAP, op.DATE_AIR
    assert head == 4.2
    assert date_gap - head == pytest.approx(0.8)
    assert label_gap - head == pytest.approx(-1.2)
    # the air beyond a date that ends an item's extent: a neighbour (4 pt off the extent) is then
    # one point further from the date than the date's own bar — the margin a label has (4 to 3)
    assert air == pytest.approx(2.0)
    assert (4.0 + air) - date_gap == pytest.approx(4.0 - label_gap) == pytest.approx(1.0)


#: The fields of the two placed items as 2.2 shipped them — typed here, so that whatever a later
#: edit adds is new BY NAME (the tuple under test is the product's own list of what 2.4 added).
PLACED_2_2 = (
    *("name", "lane", "row", "milestone", "start", "finish", "x0", "x1", "y", "label"),
    *("label_x", "label_anchor", "label_w", "inside", "done", "done_x", "done_r", "key", "ms"),
    *("kind", "prob", "impact", "lines", "label_y", "uid"),
)
PLACED_COMPARE_2_2 = (
    *("name", "lane", "row", "status", "milestone", "x0", "x1", "ghost_milestone", "ghost_x0"),
    *("ghost_x1", "arrow_x0", "arrow_x1", "arrow_y", "y", "label", "delta", "badge", "label_x"),
    *("label_anchor", "label_w", "badge_x", "badge_w", "inside", "prior_start", "prior_finish"),
    *("current_start", "current_finish", "start_delta_days", "finish_delta_days", "done"),
    *("done_x", "done_r", "key", "ms", "ghost_ms", "kind", "prob", "impact", "lines", "label_y"),
    *("uid", "prior_name", "prior_lane"),
)
CONTRACT_EIGHT = (
    *("start_label", "start_x", "start_anchor", "start_inside"),
    *("finish_label", "finish_x", "finish_anchor", "finish_inside"),
)


def added_fields(cls: type, shipped: tuple[str, ...]) -> tuple[str, ...]:
    names = tuple(f.name for f in dataclasses.fields(cls))
    assert names[: len(shipped)] == shipped, "a 2.2 field moved, was renamed or was dropped"
    return names[len(shipped) :]


#: The fields of the two SLIDES (``Layout``, ``CompareLayout``) as 2.2 shipped them, typed here.
LAYOUT_2_2 = (
    *("w", "h", "title", "subtitle", "title_y", "sub_y", "x0", "x1", "year_y0", "year_y1"),
    *("mon_y1", "lanes_y0", "lanes_y1", "lane_col_x0", "lane_col_x1", "t0", "t1", "row_h"),
    *("bar_h", "ms", "label_pt", "month_pt", "lanes", "items", "months", "years", "today_iso"),
    *("today_x", "today_label", "today_label_x", "today_label_y", "today_label_anchor"),
    *("today_note", "legend", "legend_y0", "legend_pt", "notes", "links", "link_notes"),
    *("status_label", "title_pt", "title_lines", "sub_pt", "subtitle_lines", "today_gaps"),
    *("left_off", "legend_note"),
)
COMPARE_LAYOUT_2_2 = (
    *("w", "h", "title", "subtitle", "title_y", "sub_y", "x0", "x1", "year_y0", "year_y1"),
    *("mon_y1", "lanes_y0", "lanes_y1", "lane_col_x0", "lane_col_x1", "summary_x0"),
    *("summary_x1", "t0", "t1", "row_h", "bar_h", "ms", "label_pt", "month_pt", "arrow_head"),
    *("lanes", "items", "summaries", "months", "years", "today_iso", "today_x", "today_label"),
    *("today_label_x", "today_label_y", "today_label_anchor", "today_note", "legend"),
    *("legend_y0", "legend_pt", "prior_source", "current_source", "notes", "links"),
    *("link_notes", "status_label", "title_pt", "title_lines", "sub_pt", "subtitle_lines"),
    *("today_gaps", "left_off", "legend_note"),
)


def test_added_2_4_is_exactly_what_both_placed_items_gained_after_their_last_field() -> None:
    assert len(PLACED_2_2) == 25 and len(PLACED_COMPARE_2_2) == 43
    # LODESTAR 2.5 (D2a) adds its own four after 2.4's, named by ``ADDED_2_5_ITEMS``
    after_2_2 = set(op.ADDED_2_4_ITEMS) | set(op.ADDED_2_5_ITEMS)
    # MOVED BY NAME (LODESTAR 2.8, build 3, item 8): the Timeline's item gained ``manual`` and
    # ``dashed`` (``ADDED_2_8_ITEMS``) too; the compared row did not. Was: ``== after_2_2``
    # lead note: LODESTAR 2.9 adds a split bar's five to both, and the ghost's two to the compared
    # row (``ADDED_2_9_ITEMS``, ``ADDED_2_9_GHOST``). Was: each without them
    split, ghost = set(op.ADDED_2_9_ITEMS), set(op.ADDED_2_9_GHOST)
    assert split == {"pieces", "dots", "shaded", "mark", "worked"}
    assert ghost == {"ghost_pieces", "ghost_worked"}
    # lead note: LODESTAR 2.10 adds the % complete after a name to both (``ADDED_2_10_ITEMS``)
    assert op.ADDED_2_10_ITEMS == ("percent_label",)
    now = after_2_2 | split | set(op.ADDED_2_10_ITEMS)
    assert set(added_fields(op.Placed, PLACED_2_2)) == now | set(op.ADDED_2_8_ITEMS)
    assert set(added_fields(oc.PlacedCompare, PLACED_COMPARE_2_2)) == now | ghost
    assert len(set(op.ADDED_2_4)) == len(op.ADDED_2_4)
    # the contract's eight lead the items' tuple, in its order; the two reserved widths follow
    assert op.ADDED_2_4_ITEMS[:8] == CONTRACT_EIGHT
    assert op.ADDED_2_4_ITEMS[8:] == ("start_w", "finish_w")
    # ... and ONE tuple names every key the unit added, the slide's own among them (flag G20)
    assert (*op.ADDED_2_4_ITEMS, *op.ADDED_2_4_SLIDE) == op.ADDED_2_4
    assert op.ADDED_2_4_SLIDE == ("date_runs",)


def test_the_slide_itself_gained_exactly_the_one_field_that_says_where_its_dates_are() -> None:
    """Flag G20: what the browser painters read to know whether the dates are at the bar."""
    assert len(LAYOUT_2_2) == 47 and len(COMPARE_LAYOUT_2_2) == 53
    # lead note: ``== op.ADDED_2_4_SLIDE`` until LODESTAR 2.9, which adds ``dividers`` after it (the
    # lines between the swimlanes, ``ADDED_2_9_SLIDE``) to both slides and nothing else
    assert op.ADDED_2_9_SLIDE == ("dividers",)
    # lead note: LODESTAR 2.10 adds ``tiers`` after it (the chosen timeline rows,
    # ``ADDED_2_10_SLIDE``) to both slides, in no JSON where nothing is chosen, and nothing else
    assert op.ADDED_2_10_SLIDE == ("tiers",)
    want = (*op.ADDED_2_4_SLIDE, *op.ADDED_2_9_SLIDE, *op.ADDED_2_10_SLIDE)
    assert added_fields(op.Layout, LAYOUT_2_2) == want
    assert added_fields(oc.CompareLayout, COMPARE_LAYOUT_2_2) == want


def test_the_slide_says_whether_its_dates_are_at_the_bar_as_the_switch_says(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Flag G20: ``date_runs`` is the switch as it stood when the slide was laid out — on BOTH
    slides, in their JSON (what a browser painter is handed) — so a painter can set a NAME
    inside its bar in the bar's contrast ink exactly while the switch is on."""
    items = [item("Mid", 300, 400, 2), item("Gate", 600, 600, 3)]
    on = (timeline(items), compare(PRIOR, CURRENT))
    assert [lay.date_runs for lay in on] == [True, True]
    assert op.layout_json(on[0])["date_runs"] is True
    assert oc.compare_layout_json(on[1])["date_runs"] is True
    monkeypatch.setattr(op, "DATE_RUNS", False)
    off = (timeline(items), compare(PRIOR, CURRENT))
    assert [lay.date_runs for lay in off] == [False, False]
    assert op.layout_json(off[0])["date_runs"] is False
    assert oc.compare_layout_json(off[1])["date_runs"] is False
    # ... and off, nothing of the slide draws a date run (the switch the field reports)
    assert not any(p.start_label for lay in off for p in lay.items)


def test_every_added_field_defaults_to_something_that_draws_nothing() -> None:
    nothing: dict[str, Any] = {"label": "", "x": None, "anchor": "", "inside": False, "w": 0.0}
    for cls in (op.Placed, oc.PlacedCompare):
        defaults = {f.name: f.default for f in dataclasses.fields(cls)}
        for name in op.ADDED_2_4_ITEMS:
            want = nothing[name.split("_")[1]]
            assert defaults[name] == want and type(defaults[name]) is type(want), (cls, name)
    # a slide that says nothing of its dates is 2.2's: the painters then paint what main paints
    for slide in (op.Layout, oc.CompareLayout):
        default = {f.name: f.default for f in dataclasses.fields(slide)}["date_runs"]
        assert default is False, slide


def test_slide_label_is_the_one_function_for_the_name_run_too() -> None:
    a, b = dt.date(2027, 4, 20), dt.date(2027, 6, 20)
    assert op.slide_label("Campaign", a, b) == f"Campaign (4/20/27 {DASH} 6/20/27)"
    assert op.slide_label("Campaign", a, b, runs=True) == "Campaign"
    assert op.slide_label("Boots 2", b, b) == "Boots 2 (6/20/27)"


# ── placement, branch by branch (every x derived by hand) ─────────────────────────────────────


def test_both_dates_stand_beside_a_bar_that_has_the_chart_room() -> None:
    spot = placed(runs((300.0, 400.0)))
    start, finish = dates(spot)
    # START: end-anchored 5 pt left of the bar's start, 300 - 5 = 295; it runs back to 295 - 31.66
    assert (start.text, start.anchor, start.inside) == (S_TEXT, "end", False)
    assert start.x == 295.0 and start.width == pytest.approx(S_W)
    assert start.span == pytest.approx((263.34, 295.0))
    # FINISH: start-anchored 5 pt right of the bar's end, 400 + 5 = 405; it runs to 405 + 37.66
    assert (finish.text, finish.anchor, finish.inside) == (F_TEXT, "start", False)
    assert finish.x == 405.0 and finish.width == pytest.approx(F_W)
    assert finish.span == pytest.approx((405.0, 442.66))


def test_the_name_goes_right_of_the_finish_date_first() -> None:
    spot = placed(runs((300.0, 400.0)))
    # the name's shape is the bar PLUS its outside dates: 3 pt after the finish date's end,
    # 442.66 + 3 = 445.66
    assert (spot.anchor, spot.inside, spot.lines) == ("start", False, ())
    assert spot.x == pytest.approx(445.66)
    assert spot.width == pytest.approx(op.label_width("Test", PT))
    # the extent: the start date ENDS it on the left and keeps 2 pt of air, 263.34 - 2; the name
    # ends it on the right and keeps the NAME'S AIR (D1c, 2026-12-02; was none): in Helvetica
    # the finish date's ink is 5 x 5.56 + 2 x 2.78 = 33.36 of its 37.66-pt cell (4.30 short)
    # and the name's 19.45 of its 19.59 (0.14 short) — so the next item stands 4.30 - 0.14 =
    # 4.16 pt further than the four (in Plex both are their cells: nothing to add)
    assert spot.ext0 == pytest.approx(261.34)
    assert op.label_width("Test", PT) == pytest.approx(19.59)
    assert spot.ext1 == pytest.approx(445.66 + 19.59 + 4.16)


def test_the_name_goes_left_of_the_start_date_when_the_right_has_no_room() -> None:
    name = "Qualification Review"  # 91.56 pt: wider than what is left right of the finish date
    assert op.label_width(name, PT) == pytest.approx(91.56)
    spot = placed(runs((850.0, 860.0), name))
    start, finish = dates(spot)
    # the finish date still fits right of the bar: 860 + 5 + 37.66 = 902.66 <= 945 ...
    assert not finish.inside and finish.span == pytest.approx((865.0, 902.66))
    # ... but the name would end at 902.66 + 3 + 91.56 = 997.22, off the chart: so LEFT, end-
    # anchored 3 pt before the start date, (850 - 5 - 31.66) - 3 = 810.34
    assert not start.inside and start.span == pytest.approx((813.34, 845.0))
    assert (spot.anchor, spot.inside) == ("end", False)
    assert spot.x == pytest.approx(810.34)
    # the name ends the extent on the left and keeps the NAME'S AIR (D1c, 2026-12-02; was none):
    # in Helvetica the start date is 4 x 5.56 + 2 x 2.78 = 27.80 of its 31.66 (3.86 short) and
    # the name 90.58 of its 91.56 (0.98 short): 2.88 pt; the finish date ends it on the right
    # (2 pt, its own air)
    assert spot.ext0 == pytest.approx(810.34 - 91.56 - 2.88)
    assert spot.ext1 == pytest.approx(902.66 + 2.0)


def test_the_start_date_goes_inside_at_the_charts_left_edge() -> None:
    # a bar that begins at the chart's left edge: 112 - 5 - 31.66 = 75.34 is off the chart
    spot = placed(runs((112.0, 300.0)))
    start, finish = dates(spot)
    # INSIDE the bar at its left end: start-anchored 2 pt in, 112 + 2 = 114, to 114 + 31.66
    assert (start.anchor, start.inside, start.x) == ("start", True, 114.0)
    assert start.span == pytest.approx((114.0, 145.66))
    assert not finish.inside and finish.x == 305.0
    # the extent begins with the BAR (nothing stands left of it): no air there
    assert spot.ext0 == 112.0


def test_the_start_date_is_outside_exactly_while_it_stays_in_the_chart() -> None:
    # outside while b0 - 5 - 31.66 >= 112 - 1, i.e. b0 >= 147.66
    assert not dates(placed(runs((147.67, 400.0))))[0].inside
    assert dates(placed(runs((147.65, 400.0))))[0].inside


def test_the_finish_date_goes_inside_at_the_charts_right_edge() -> None:
    # a bar that ends at the chart's right edge: 944 + 5 + 37.66 = 986.66 is off the chart
    spot = placed(runs((700.0, 944.0)))
    start, finish = dates(spot)
    # INSIDE the bar at its right end: end-anchored 2 pt in, 944 - 2 = 942, back to 942 - 37.66
    assert (finish.anchor, finish.inside, finish.x) == ("end", True, 942.0)
    assert finish.span == pytest.approx((904.34, 942.0))
    assert not start.inside and start.x == 695.0
    assert spot.ext1 == 944.0


def test_the_finish_date_is_outside_exactly_while_it_stays_in_the_chart() -> None:
    # outside while b1 + 5 + 37.66 <= 944 + 1, i.e. b1 <= 902.34
    assert not dates(placed(runs((500.0, 902.33))))[1].inside
    assert dates(placed(runs((500.0, 902.35))))[1].inside


def test_both_dates_are_inside_a_bar_that_spans_the_chart_and_the_name_between_them() -> None:
    spot = placed(runs(CHART, inside_first=True))
    start, finish = dates(spot)
    assert start.inside and start.span == pytest.approx((114.0, 145.66))
    assert finish.inside and finish.span == pytest.approx((904.34, 942.0))
    # the name is inside FIRST where the slide always put it there — in the room the dates
    # leave: 4 pt after the start date's end, 145.66 + 4 = 149.66
    assert (spot.anchor, spot.inside) == ("start", True)
    assert spot.x == pytest.approx(149.66)
    assert (spot.ext0, spot.ext1) == CHART


def test_two_dates_inside_one_bar_keep_four_points_between_them_or_the_item_is_2_2s() -> None:
    # both inside need 2 + 31.66 + 4 + 37.66 + 2 = 77.32 pt of bar
    chart = (112.0, 189.33)
    start, finish = dates(placed(runs(chart, chart=chart)))
    assert start.inside and finish.inside
    assert finish.span[0] - start.span[1] == pytest.approx(4.01)
    tight = (112.0, 189.31)
    assert runs(tight, chart=tight) is None


def test_a_short_bar_at_an_edge_has_no_place_for_its_date_and_is_drawn_as_2_2_drew_it() -> None:
    """G2, all or nothing: no chart room beside the bar AND the bar cannot hold the date."""
    # at the left edge an inside start date needs 2 + 31.66 + 2 = 35.66 pt of bar
    assert runs((112.0, 147.65)) is None
    assert placed(runs((112.0, 147.67))).start is not None
    # at the right edge an inside finish date needs 2 + 37.66 + 2 = 41.66 pt
    assert runs((902.35, 944.0)) is None
    assert placed(runs((902.33, 944.0))).finish is not None
    # ... while a 3-pt bar with chart room either side draws both dates beside it
    start, finish = dates(placed(runs((500.0, 503.0))))
    assert not start.inside and not finish.inside


def test_the_name_is_inside_first_between_two_outside_dates() -> None:
    spot = placed(runs((300.0, 600.0), inside_first=True))
    start, finish = dates(spot)
    assert not start.inside and not finish.inside
    # where the slide always put an inside label: 2 pt in from the bar's own left end
    assert (spot.anchor, spot.inside, spot.x) == ("start", True, 302.0)
    # both dates end the extent: 2 pt of air beyond each — 300 - 5 - 31.66 - 2, 600 + 5 + 37.66 + 2
    assert spot.ext0 == pytest.approx(261.34) and spot.ext1 == pytest.approx(644.66)


def test_a_name_that_fits_no_side_takes_rows_of_its_own_under_the_bar_not_under_its_date() -> None:
    name = " ".join(["Environmental qualification campaign"] * 2) + " of the flight unit"
    width = op.label_width(name, PT)
    # right of the finish date there are 945 - (520 + 5 + 37.66 + 3) = 379.34 pt, left of the
    # start date (500 - 5 - 31.66 - 3) - 111 = 349.34 pt, and the bar is 20 pt wide
    assert 379.34 < width <= 443.0
    spot = placed(runs((500.0, 520.0), name))
    start, finish = dates(spot)
    assert not start.inside and not finish.inside
    assert spot.lines == (name,) and not spot.inside
    # ONE line, begun under the BAR's left end (500) — not under its start date (463.34)
    assert spot.x == 500.0 and spot.below == pytest.approx((500.0, 500.0 + width))
    # the dates stay on the bar's row, and each ends its extent
    assert spot.ext0 == pytest.approx(463.34 - 2.0) and spot.ext1 == pytest.approx(562.66 + 2.0)


def test_a_complete_bars_check_stays_with_its_name() -> None:
    r = 5.5  # the check's radius at 10 pt (0.55 em)
    spot = placed(runs((300.0, 400.0), done_r=r))
    # after the finish date (442.66): 3 pt, the disc (centre 442.66 + 3 + 5.5 = 451.16), 1.5 pt,
    # the name at 442.66 + 3 + 11 + 1.5 = 458.16
    assert spot.done_x == pytest.approx(451.16)
    assert (spot.anchor, spot.x) == ("start", pytest.approx(458.16))
    # a complete bar's NAME is never inside-first (the caller's rule, ADR-0526) — but its DATE
    # goes inside when the chart has no room beside the bar: the operator's "if necessary"
    edge = placed(runs((112.0, 300.0), done_r=r))
    assert dates(edge)[0].inside and not edge.inside
    assert edge.done_x == pytest.approx(300.0 + 5.0 + F_W + 3.0 + r)


def test_a_check_with_no_room_but_on_the_bar_never_lands_on_a_date() -> None:
    """The check's last resort is ON the bar, at its left end — where an inside start date is.
    Then the room the dates leave holds it, or the item is 2.2's."""
    r = 5.5
    chart = (112.0, 400.0)
    wide = placed(runs(chart, "Go", chart=chart, done_r=r))
    start, finish = dates(wide)
    assert start.inside and finish.inside and wide.inside
    # in the room the dates leave: the disc begins 4 pt after the start date's end (145.66), as
    # a name there would — its centre at 145.66 + 4 + 5.5 = 155.16 — and the name follows it
    assert wide.done_x == pytest.approx(155.16)
    assert wide.x == pytest.approx(155.16 + r + 1.5)
    assert wide.done_x - r >= start.span[1] and wide.done_x + r <= finish.span[0]
    # a bar that holds its two dates and nothing more: the check would stand on the finish date
    snug = (112.0, 192.0)
    assert op.place_runs("Go", S_TEXT, F_TEXT, snug, snug, PT) is not None
    assert op.place_runs("Go", S_TEXT, F_TEXT, snug, snug, PT, done_r=r) is None


def test_a_date_is_never_set_inside_a_bar_across_a_low_connector() -> None:
    """Compare's ``shaft`` — the span of a move's connector where it runs too low for a text
    inside the bar (small rows) — applied to a date as to a label."""
    bar = (700.0, 944.0)  # the finish date must be inside: its span is 904.34 .. 942
    assert dates(placed(runs(bar)))[1].inside
    assert runs(bar, shaft=(800.0, 944.0)) is None  # the connector runs over that end
    assert runs(bar, shaft=(800.0, 904.0)) is not None  # ... or ends short of the date
    left = (112.0, 400.0)  # the start date must be inside: 114 .. 145.66
    assert runs(left, shaft=(100.0, 120.0)) is None
    assert runs(left, shaft=(146.0, 400.0)) is not None


def test_a_ghost_only_bar_takes_its_dates_beside_it_or_not_at_all() -> None:
    """A REMOVED row's only shape is its ghost — an outline: nothing is set inside one."""
    spot = placed(runs((300.0, 400.0), solid=False, inside_first=True))
    start, finish = dates(spot)
    assert not start.inside and not finish.inside and not spot.inside
    assert runs((112.0, 400.0), solid=False) is None  # no chart room on the left
    assert runs((700.0, 944.0), solid=False) is None  # ... or on the right


def test_beside_a_ghost_a_date_takes_only_the_span_between_ghost_and_bar() -> None:
    """Compare's rules for a label, applied to a date: a side only where the row ENDS with the
    bar; where a ghost ends it, the free span between ghost and bar — ``gap`` — 5 pt from the
    bar and ``max(GHOST_CLEAR, label_pt)`` = 10 pt clear of the ghost; else inside."""
    bar = (400.0, 600.0)
    # a ghost 200 .. 300 left of the bar: the gap 300 .. 400 holds the start date (it needs
    # 400 - 5 - 31.66 = 363.34 >= 300 + 10)
    start, _finish = dates(placed(runs(bar, left=200.0, gap=(300.0, 400.0))))
    assert not start.inside and start.span == pytest.approx((363.34, 395.0))
    # a gap of 46.65 pt does not (5 + 31.66 + 10 = 46.66): inside the bar's left end instead
    start, _finish = dates(placed(runs(bar, left=200.0, gap=(353.35, 400.0))))
    assert start.inside and start.x == 402.0
    assert not dates(placed(runs(bar, left=200.0, gap=(353.33, 400.0))))[0].inside
    # no gap at all (the ghost overlaps the bar, or its connector runs too low there): inside
    assert dates(placed(runs(bar, left=200.0)))[0].inside
    # the same on the right, for the finish date: 600 + 5 + 37.66 = 642.66 <= 700 - 10
    _start, finish = dates(placed(runs(bar, right=800.0, gap=(600.0, 700.0))))
    assert not finish.inside and finish.span == pytest.approx((605.0, 642.66))
    assert dates(placed(runs(bar, right=800.0, gap=(600.0, 652.65))))[1].inside
    assert dates(placed(runs(bar, right=800.0)))[1].inside


def test_a_date_in_the_gap_leaves_the_name_the_rest_of_it() -> None:
    bar = (400.0, 600.0)
    # the row ends on the right with a ghost too, so the name has neither side: it goes between
    # the left ghost and the start date — 3 pt before the date (363.34 - 3), clear of the ghost
    spot = placed(runs(bar, "Go", left=100.0, right=800.0, gap=(200.0, 400.0)))
    start, finish = dates(spot)
    assert not start.inside and finish.inside
    assert (spot.anchor, spot.inside) == ("end", False)
    assert spot.x == pytest.approx(360.34)
    assert spot.x - spot.width >= 200.0 + 10.0


def test_with_the_switch_off_no_bar_draws_date_runs(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(op, "DATE_RUNS", False)
    assert runs((300.0, 400.0)) is None and runs(CHART, inside_first=True) is None


# ── a name stands by its OWN item, in every face (the D1 attack's F5 / P2-F1, 2026-12-02) ─────


def test_a_names_air_is_what_its_date_lacks_of_its_cell_less_what_the_name_lacks() -> None:
    """A date's cell is sized in the widest face a painter sets it in — IBM Plex Sans 400 for
    digits and slashes (0.600 / 0.383 em; Helvetica 0.556 / 0.278) — so in Helvetica (the PDF,
    a Polaris² page in Arial) its INK ends short of the cell. A name set 3 pt beyond the cell
    stands 3 pt PLUS that shortfall from its own date, while the next item of the row stands
    4 pt beyond the name's reserve plus what the NAME's own ink lacks of it. The name keeps the
    difference as air beyond itself: the next item is then one point further than the name's
    own date in every face, as a label's neighbour always was (4 against 3)."""
    finish = op.DateRun(F_TEXT, 405.0, "start", False, F_W)
    start = op.DateRun(S_TEXT, 295.0, "end", False, S_W)
    # 12/5/26: 5 x 5.56 + 2 x 2.78 = 33.36 pt of ink in Helvetica, its cell 37.66 (4.30 short);
    # "Test": T 6.11, e 5.56, s 5.00, t 2.78 = 19.45 of its 19.59 (0.14 short)
    assert om.text_width(F_TEXT, PT, om.HELVETICA) == pytest.approx(33.36)
    assert om.text_width("Test", PT, om.HELVETICA) == pytest.approx(19.45)
    assert op.name_air("Test", finish, PT) == pytest.approx(4.30 - 0.14)
    # a TAG after the name ends its run at a fixed x: the name's shortfall buys nothing there
    assert op.name_air("Test", finish, PT, tag_far=True) == pytest.approx(4.30)
    # 9/1/26: 4 x 5.56 + 2 x 2.78 = 27.80 of 31.66 (3.86 short); "Qualification Review" 90.58
    # of 91.56 (0.98 short)
    assert op.name_air("Qualification Review", start, PT) == pytest.approx(3.86 - 0.98)
    # a name whose own ink lacks MORE than its date's — "lift tilt lift tilt": l 2.72, i 2.50,
    # f 3.24, t 3.51, space 2.36 in Plex (55.50 pt), 2.22 / 2.22 / 2.78 / 2.78 / 2.78 in
    # Helvetica (48.34): 7.16 short — needs none, and the air is never negative
    assert op.label_width("lift tilt lift tilt", PT) == pytest.approx(55.50)
    assert op.name_air("lift tilt lift tilt", start, PT) == 0.0


def test_a_name_beside_its_bar_keeps_no_air_and_a_tag_after_a_name_takes_its_shortfall() -> None:
    # the finish date has no room beside the bar (910 + 5 + 37.66 > 945): INSIDE; "Go" (13.34)
    # stands 3 pt right of the BAR itself, whose box no face changes — no air: 913 + 13.34
    spot = placed(runs((700.0, 910.0), "Go"))
    assert dates(spot)[1].inside and (spot.anchor, spot.inside, spot.x) == ("start", False, 913.0)
    assert spot.ext1 == pytest.approx(913.0 + 13.34)
    # a NEW tag (20 pt) after a name right of the finish date: name 445.66 .. 465.25, 2 pt, the
    # tag to 487.25 — and the air of a run that ENDS with the tag: 4.30, the date's whole shortfall
    tagged = placed(runs((300.0, 400.0), tag_w=20.0))
    assert tagged.x == pytest.approx(445.66) and tagged.tag_x == pytest.approx(467.25)
    assert tagged.ext1 == pytest.approx(487.25 + 4.30)
    # a tag sits between an END-anchored name and its date (on the shape's side): the run ends
    # with the name, whose shortfall counts — 810.34 - 91.56 - 2 - 20, then 2.88 of air
    left = placed(runs((850.0, 860.0), "Qualification Review", tag_w=20.0))
    assert (left.anchor, left.x) == ("end", pytest.approx(810.34))
    assert left.tag_x == pytest.approx(790.34)
    assert left.ext0 == pytest.approx(810.34 - 91.56 - 22.0 - 2.88)


def test_a_name_between_its_date_and_its_ghost_keeps_the_ghost_one_point_further_off() -> None:
    """Compare: a name set in the free span between the PRIOR ghost and the bar, beyond the date
    that stands there, holds that ghost ``max(GHOST_CLEAR, label_pt)`` off — and, where its date
    lacks more of its cell than that clearance gives, LABEL_GAP + 1 + its air: the ghost (its
    own, but where it WAS) never stands nearer it than its own date does."""
    pt, at = 5.0, (400.0, 600.0)
    # 10/28/26 at 5 pt: cell 21.83, ink 19.46 in Helvetica (2.37 short); "GO" 7.78 in both its
    # cell and Helvetica (0 short): the name's air 2.37, so the ghost must stand 3 + 1 + 2.37 =
    # 6.37 pt off, more than the 6 of GHOST_CLEAR
    assert op.label_width("10/28/26", pt) == pytest.approx(21.83)
    assert om.text_width("10/28/26", pt, om.HELVETICA) == pytest.approx(19.46)
    assert op.label_width("GO", pt) == om.text_width("GO", pt, om.HELVETICA) == 7.78

    def go(ghost_end: float) -> op.LabelSpot:
        # ghosts end the row on both sides; the start date stands in the left span (it ends 5
        # pt off the bar, 373.17, and begins 21.83 earlier — 6 pt clear of a ghost up to 357.34)
        spot = op.place_runs(
            "GO", "10/28/26", F_TEXT, at, CHART, pt, left=200.0, right=800.0, gap=(ghost_end, 400.0)
        )
        return placed(spot)

    # the name ends 3 pt before the date (370.17) and begins 7.78 earlier, at 362.39
    held = go(355.8)  # 6.59 pt off the ghost: room
    assert (held.anchor, held.inside, held.x) == ("end", False, pytest.approx(370.17))
    gone = go(356.2)  # 6.19: enough for GHOST_CLEAR, not for the name's air — inside the bar
    assert not dates(gone)[0].inside and gone.inside and gone.x == pytest.approx(402.0)


# ── the operator's RULING 5 (2026-12-02): a bar whose dates have no place ─────────────────────


def test_ruling_5_a_label_kept_out_of_its_bar_stands_beside_it_or_on_a_line_of_its_own() -> None:
    """THE OPERATOR: "for the roughly 8% of bars that have no room for the start date on the left
    or inside put the start and finish next to the title one whichever side works": such a bar
    keeps 2.2's ONE label — its name and both dates — BESIDE the bar (right first, then left:
    2.2's order), never inside it; a line of its own under the bar only when neither side holds
    it."""
    label = f"Test (9/1/26 {DASH} 12/5/26)"
    width = op.label_width(label, PT)
    # a bar from 500 to the chart's right edge: the right has no room (944 + 3 + width > 945)
    assert 944.0 + 3.0 + width > 945.0 and 500.0 - 3.0 - width >= 111.0
    # 2.2 sets the label INSIDE FIRST, 2 pt in ...
    old = op.place_label(label, 500.0, 944.0, (500.0, 944.0), CHART, PT, inside_first=True)
    assert old.inside and old.x == 502.0
    # ... ruling 5: beside it — the left, end-anchored 3 pt before the bar
    new = op.place_label(
        label, 500.0, 944.0, (500.0, 944.0), CHART, PT, inside_first=True, inside=False
    )
    assert (new.anchor, new.inside, new.lines, new.x) == ("end", False, (), 497.0)
    # a bar across the whole chart: no side has room. 2.2 sets it inside (its step 3); ruling 5
    # a line of its own under the bar, begun at the chart's edge + 1 (max(112 + 1, 112))
    assert op.place_label(label, 112.0, 944.0, CHART, CHART, PT).inside
    under = op.place_label(label, 112.0, 944.0, CHART, CHART, PT, inside=False)
    assert not under.inside and under.lines == (label,) and under.x == 113.0
    assert under.below == pytest.approx((113.0, 113.0 + width))


def test_ruling_5_the_attacks_witness_keeps_its_one_label_out_of_its_bar(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """The one bar of the seeded population whose 2.2 label went INSIDE (the D1 attack's F7):
    compare-161's 'Safety'. Its bar runs to the chart's right edge (no room for the finish date
    beside it), its PRIOR ghost overlaps it from the left (none for the start date either), and
    the move's connector runs LOW over the bar's right end — so an inside finish date would
    stand across it: no place for a date (G2). 2.2 then set the label inside, clear of the
    connector; ruling 5 never does."""
    from reports import page_space_population as pop

    case = pop.compare_cases()[161]
    assert case.ident.startswith("compare-161-")

    def safety() -> Any:
        lay, _expect = pop.build(case)
        (p,) = [q for q in lay.items if q.label.startswith("Safety (")]
        return lay, p

    lay, p = safety()
    assert p.label == f"Safety (2/25/28 {DASH} 7/28/28)" and not p.start_label
    finish_w = op.label_width("7/28/28", lay.label_pt)
    assert p.x1 + op.DATE_GAP + finish_w > lay.x1 + 1.0  # no room right of the bar
    assert p.ghost_x0 < p.x0 < p.ghost_x1  # the ghost overlaps it from the left: no gap there
    assert p.arrow_x0 < p.x1 - 2.0 - op.inside_width("7/28/28", lay.label_pt)  # under the shaft
    # ruling 5: never inside — and neither side holds it here, so a line of its own under the
    # BAR (the current shape), not under its ghost
    assert not p.inside
    assert p.lines == [p.label] and p.label_x == pytest.approx(p.x0)
    # with the switch off it is 2.2's slide: INSIDE, as main draws it
    monkeypatch.setattr(op, "DATE_RUNS", False)
    _lay, old = safety()
    assert old.inside and not old.lines


# ── place_runs under seeded random rows (invariants from the ruling, not from the code) ───────

_WORDS = (
    *("Qualification", "Review", "Lander", "Campaign", "Test", "Flight", "Readiness"),
    *("Static", "Fire", "Go", "CDR", "of", "the"),
)
_Row = tuple[tuple[float, float], tuple[float, float], float, str, str, str, dict[str, Any]]
FUZZ_ROWS, FUZZ_SEED = 40_000, 20261202


def random_row(rng: random.Random) -> _Row:
    """One bar as either slide may hand it to ``place_runs`` — ``(bar, chart, label size, name,
    start text, finish text, keywords)``: alone on its row (the Timeline; a NEW or UNCHANGED
    compared row), a REMOVED row's ghost, or a compared bar with its PRIOR ghost left or right
    of it, apart or overlapping, with or without a free gap, a low connector, a tag, a check, a
    trailing run. Inside-first is asked only for a bar alone on its row with no check — both
    packers' rule (``place_label`` decides it before it looks at a connector)."""
    pt = rng.choice([3.4, 4.2, 5.0, 7.0, 10.0, 14.0])
    x0, x1 = rng.choice([112.0, 129.0, 214.0]), rng.choice([944.0, 821.0])
    width = rng.choice([3.0, rng.uniform(3, 30), rng.uniform(30, 120), rng.uniform(120, x1 - x0)])
    b0 = rng.choice([x0, rng.uniform(x0, x1 - width), x1 - width])
    b1 = b0 + width
    name = " ".join(rng.choice(_WORDS) for _ in range(rng.choice([1, 1, 2, 3, 6, 14])))
    start, finish = (
        f"{rng.randint(1, 12)}/{rng.randint(1, 28)}/{rng.randint(25, 30)}" for _ in range(2)
    )
    kw: dict[str, Any] = {}
    kinds = ("alone", "alone", "ghost only", "left apart", "left over", "right apart", "right over")
    kind = rng.choice(kinds)
    if kind == "ghost only":
        kw["solid"] = False
    elif kind != "alone":
        apart = kind.endswith("apart")
        if kind.startswith("left"):
            g0 = max(x0, b0 - rng.uniform(5, 200))
            g1 = max(g0, b0 - rng.uniform(1, 150)) if apart else rng.uniform(b0, b1)
            kw["left"] = min(g0, b0)
            if g1 < b0 and rng.random() < 0.7:
                kw["gap"] = (g1, b0)
        else:
            g1 = min(x1, b1 + rng.uniform(5, 200))
            g0 = min(g1, b1 + rng.uniform(1, 150)) if apart else rng.uniform(b0, b1)
            kw["right"] = max(g1, b1)
            if g0 > b1 and rng.random() < 0.7:
                kw["gap"] = (b1, g0)
        if rng.random() < 0.4:  # the move's connector, prior finish to current finish, run LOW
            kw["shaft"] = (min(g1, b1), max(g1, b1))
        if rng.random() < 0.3:
            kw["tag_w"] = oc.tag_width("REMOVED", pt)
    if rng.random() < 0.3:
        kw["done_r"] = 0.55 * pt
    if rng.random() < 0.15:
        kw["extra_w"] = 11 * 0.6 * pt  # " +100 cal d" in the monospace face
    kw["inside_first"] = kind == "alone" and "done_r" not in kw and rng.random() < 0.5
    return (b0, b1), (x0, x1), pt, name, start, finish, kw


def _shared(a: tuple[float, float], b: tuple[float, float]) -> float:
    """How much two spans share (negative: how far apart they are)."""
    return min(a[1], b[1]) - max(a[0], b[0])


def row_faults(row: _Row, spot: op.LabelSpot) -> list[str]:
    """Every invariant of the ruling a placed row breaks (``[]``: none) — each derived from the
    contract's sentences, by arithmetic on what ``place_runs`` returned."""
    (b0, b1), (x0, x1), pt, _name, _start, _finish, kw = row
    out: list[str] = []
    solid, gap, shaft = kw.get("solid", True), kw.get("gap"), kw.get("shaft")
    left, right = kw.get("left", b0), kw.get("right", b1)
    tag_w, done_r = kw.get("tag_w", 0.0), kw.get("done_r", 0.0)
    eps = 1e-6
    start, finish = dates(spot)
    for side, run, edge in (("start", start, b0), ("finish", finish, b1)):
        a, b = run.span
        if a < x0 - 1 - eps or b > x1 + 1 + eps:
            out.append(f"the {side} date leaves the chart")
        if run.width < _ink(run.text, pt, run.inside) - eps:
            out.append(f"the {side} date's reserve is under its ink")
        if run.inside:
            want = ("start", edge + 2.0) if side == "start" else ("end", edge - 2.0)
            if not solid or (run.anchor, run.x) != want or a < b0 + 2 - eps or b > b1 - 2 + eps:
                out.append(f"the {side} date is not inside its solid bar's own end")
            if shaft is not None and _shared((a, b), shaft) > eps:
                out.append(f"the {side} date is inside across the low connector")
            continue
        want = ("end", edge - 5.0) if side == "start" else ("start", edge + 5.0)
        if (run.anchor, run.x) != want:
            out.append(f"the {side} date is not 5 pt beside its bar's own end")
        beyond = b0 - left if side == "start" else right - b1
        if beyond > eps:  # the row holds a ghost or a connector on that side of the bar
            if gap is None or _shared((a, b), gap) < (b - a) - eps:
                out.append(f"the {side} date stands beside the row's ghost, outside the gap")
            elif (a - gap[0] if side == "start" else gap[1] - b) < max(6.0, pt) - eps:
                out.append(f"the {side} date is not clear of the ghost")
    if start.inside and finish.inside and finish.span[0] - start.span[1] < 4.0 - eps:
        out.append("two inside dates are under 4 pt apart")
    marks: list[tuple[str, float, float]] = []
    if spot.below is None:
        if spot.anchor == "end":  # ... and its tag before it, on the shape's side
            marks.append(("name", spot.x - spot.width - (tag_w + 2 if tag_w else 0.0), spot.x))
        else:
            marks.append(("name", spot.x, spot.x + spot.width))
        _kind, n0, n1 = marks[0]
        if n0 < x0 - 1 - eps or n1 > x1 + 1 + eps:
            out.append("the name leaves the chart")
        if spot.inside:
            if not solid or n0 < b0 + 2 - eps or n1 > b1 - 2 + eps:
                out.append("an inside name leaves its bar")
            if any(r.inside and -_shared((n0, n1), r.span) < 4.0 - eps for r in (start, finish)):
                out.append("an inside name is under 4 pt from an inside date")
    elif spot.below[0] < x0 - eps or spot.below[1] > x1 + eps:
        out.append("the name's own rows leave the chart")
    if spot.done_x is not None:
        marks.append(("check", spot.done_x - done_r, spot.done_x + done_r))
    if tag_w:
        marks.append(("tag", spot.tag_x, spot.tag_x + tag_w))
    for kind, m0, m1 in marks:
        for side, run in (("start", start), ("finish", finish)):
            if _shared((m0, m1), run.span) > eps:
                out.append(f"the {kind} stands on the {side} date")
    drawn = [(b0, b1), (left, right), start.span, finish.span, *((m0, m1) for _k, m0, m1 in marks)]
    if min(a for a, _b in drawn) < spot.ext0 - eps or max(b for _a, b in drawn) > spot.ext1 + eps:
        out.append("the extent does not hold everything the row draws")
    return out


def test_place_runs_keeps_the_rulings_invariants_on_seeded_random_rows() -> None:
    rng = random.Random(FUZZ_SEED)
    found: Counter[str] = Counter()
    seen: Counter[str] = Counter()
    for _ in range(FUZZ_ROWS):
        row = random_row(rng)
        bar, chart, pt, name, start_text, finish_text, kw = row
        spot = op.place_runs(name, start_text, finish_text, bar, chart, pt, **kw)
        if spot is None:
            seen["drawn as 2.2 drew it"] += 1
            continue
        start, finish = dates(spot)
        seen["three runs"] += 1
        seen["start inside" if start.inside else "start beside"] += 1
        seen["finish inside" if finish.inside else "finish beside"] += 1
        # a date BESIDE the bar on the side where the row holds its ghost: it took the gap
        seen["a date in the gap"] += (kw.get("left", bar[0]) < bar[0] and not start.inside) or (
            kw.get("right", bar[1]) > bar[1] and not finish.inside
        )
        seen["an inside date on a row with a low connector"] += "shaft" in kw and (
            start.inside or finish.inside
        )
        where = "inside" if spot.inside else "on rows of its own" if spot.lines else "beside"
        seen[f"name {where}"] += 1
        seen["tagged"] += "tag_w" in kw
        seen["checked"] += spot.done_x is not None
        found.update(row_faults(row, spot))
    assert not found, dict(found)
    # the rows really are of every kind (counted on this seed; a thinner mix proves less)
    least = {
        "three runs": 19000,
        "drawn as 2.2 drew it": 19000,
        "start inside": 7000,
        "finish inside": 7500,
        "a date in the gap": 1900,
        "an inside date on a row with a low connector": 2400,
        "name inside": 4000,
        "name on rows of its own": 1800,
        "name beside": 12000,
        "tagged": 2800,
        "checked": 5300,
    }
    short = {k: (seen[k], n) for k, n in least.items() if seen[k] < n}
    assert not short, f"(found, wanted at least): {short} of {dict(seen)}"


def test_ruling_5_has_nothing_to_move_on_a_timeline_row_2_2_never_set_such_a_label_inside() -> None:
    """Why ruling 5 is proved on the COMPARE slide (compare-161) and not on the Timeline: a bar
    alone on its row whose dates have no place never had its 2.2 label inside it. That label
    holds both dates and more, so a bar that holds it inside holds its dates inside too — and a
    check that would stand on a date leaves no room for the longer label either. On every
    Timeline-shaped row of the seed (no ghost, no tag, no connector) that ``place_runs``
    refuses, 2.2's own placement (``inside`` allowed) sets the label beside the bar or under it.
    If a change ever makes such a row reachable, this goes red and the Timeline's
    ``inside=False`` needs a witness of its own."""
    rng = random.Random(FUZZ_SEED)
    refused = 0
    for _ in range(FUZZ_ROWS):
        bar, chart, pt, name, start, finish, kw = random_row(rng)
        if {"left", "right", "solid", "gap", "shaft", "tag_w"} & set(kw):
            continue  # a compared row: the Compare slide's own (compare-161 is its witness)
        if op.place_runs(name, start, finish, bar, chart, pt, **kw) is not None:
            continue
        refused += 1
        label = f"{name} ({start} {DASH} {finish})"
        old = op.place_label(
            label,
            *bar,
            bar,
            chart,
            pt,
            extra_w=kw.get("extra_w", 0.0),
            done_r=kw.get("done_r", 0.0),
            inside_first=kw["inside_first"],
        )
        assert not old.inside, (bar, chart, pt, label, kw)
    assert refused >= 3000, "the seed must refuse Timeline rows for this to say anything"


# ── through the Timeline's own layout ─────────────────────────────────────────────────────────

D0 = dt.date(2026, 1, 1)
#: 832 days on the 832-pt chart: ONE DAY IS ONE POINT, and day ``k`` stands at ``x = 112 + k``.
WINDOW = (D0, D0 + dt.timedelta(days=831))
OUTSIDE = D0 - dt.timedelta(days=40)  # a data date the window does not hold: no line drawn


def day(k: int) -> dt.date:
    return D0 + dt.timedelta(days=k)


def item(
    name: str, start: int, finish: int, row: int, complete: bool | None = None, lane: str = "A"
) -> op.OnePagerItem:
    return op.OnePagerItem(lane, name, day(start), day(finish), row, complete)


def timeline(items: list[op.OnePagerItem], today: dt.date = OUTSIDE, **kw: Any) -> op.Layout:
    lay = op.build_layout(items, today, "T", window=WINDOW, **kw)
    assert (lay.x0, lay.x1, lay.label_pt) == (112.0, 944.0, 14.0), "the hand arithmetic's slide"
    return lay


def by_name(lay: Any, name: str) -> Any:
    return next(p for p in lay.items if p.name == name)


def run_fields(p: Any) -> list[Any]:
    return [getattr(p, name) for name in op.ADDED_2_4_ITEMS]


def test_the_timeline_emits_the_three_runs_of_a_bar() -> None:
    lay = timeline([item("Mid", 300, 400, 2), item("Gate", 600, 600, 3)])
    mid = by_name(lay, "Mid")
    # day 300 is 2026-10-28 at x = 412, day 400 is 2027-02-05 at x = 512
    assert (mid.x0, mid.x1) == pytest.approx((412.0, 512.0))
    # at 14 pt: 10/28/26 (six digits, two slashes: 4.366 em) is 61.124 pt, 2/5/27 (3.166 em) 44.324
    assert (mid.start_label, mid.start_anchor, mid.start_inside) == ("10/28/26", "end", False)
    assert mid.start_x == pytest.approx(407.0) and mid.start_w == pytest.approx(61.124)
    assert (mid.finish_label, mid.finish_anchor, mid.finish_inside) == ("2/5/27", "start", False)
    assert mid.finish_x == pytest.approx(517.0) and mid.finish_w == pytest.approx(44.324)
    # the label is the NAME alone, inside first where the slide always put it (2 pt in)
    assert mid.label == "Mid" and mid.inside and mid.label_x == pytest.approx(414.0)
    # a milestone keeps ONE label with its one date, and draws no run
    gate = by_name(lay, "Gate")
    assert gate.label == "Gate (8/24/27)" and run_fields(gate) == NOTHING


def test_the_layout_json_carries_the_new_keys_on_every_item() -> None:
    lay = timeline([item("Mid", 300, 400, 2), item("Gate", 600, 600, 3)])
    as_json = op.layout_json(lay)
    assert all(set(op.ADDED_2_4_ITEMS) <= set(p) for p in as_json["items"])
    assert len(as_json["items"][0]) == (
        len(PLACED_2_2) + len(op.ADDED_2_4_ITEMS) + len(op.ADDED_2_5_ITEMS)  # 2.5's too (D2a)
    )
    # ... and the slide's own one (flag G20)
    assert as_json["date_runs"] is True
    json.dumps(as_json)  # and it is JSON


def test_a_complete_bar_keeps_its_check_beside_it_with_its_name() -> None:
    lay = timeline([item("Done", 300, 400, 2, True), item("Gate", 600, 600, 3, False)])
    done = by_name(lay, "Done")
    r = 0.55 * 14.0
    # the name is NOT inside (its check stands beside the shape): after the finish date, which
    # ends at 512 + 5 + 44.324 = 561.324 — 3 pt, the disc, 1.5 pt, the name
    assert not done.inside and done.done and done.done_r == pytest.approx(r)
    assert done.done_x == pytest.approx(561.324 + 3.0 + r)
    assert done.label_x == pytest.approx(561.324 + 3.0 + 2 * r + 1.5)
    assert done.label == "Done"


def test_a_bar_cut_at_the_windows_edge_keeps_its_true_dates() -> None:
    """ADR-0527: a bar that runs past the window is CUT at the edge — and its dates stay TRUE."""
    lay = timeline([item("Early", -200, 300, 2), item("Late", 500, 1500, 3)])
    early, late = by_name(lay, "Early"), by_name(lay, "Late")
    # day -200 is 2025-06-15, before the window: the bar is cut at x = 112, where there is no
    # chart room beside it — so the TRUE start date stands inside its left end
    assert (early.x0, early.x1) == pytest.approx((112.0, 412.0))
    assert (early.start_label, early.start_inside, early.start_anchor) == ("6/15/25", True, "start")
    assert early.start_x == pytest.approx(114.0)
    assert (early.finish_label, early.finish_inside) == ("10/28/26", False)
    # day 1500 is 2030-02-09, after it: cut at x = 944, the TRUE finish date inside its right end
    assert (late.x0, late.x1) == pytest.approx((612.0, 944.0))
    assert (late.finish_label, late.finish_inside, late.finish_anchor) == ("2/9/30", True, "end")
    assert late.finish_x == pytest.approx(942.0)
    assert (late.start_label, late.start_inside) == ("5/16/27", False)


def test_a_bar_whose_date_has_no_place_is_exactly_2_2s_item() -> None:
    lay = timeline([item("Stub", 0, 5, 2), item("Mid", 300, 400, 3)])
    stub = by_name(lay, "Stub")
    assert (stub.x0, stub.x1) == pytest.approx((112.0, 117.0))
    assert stub.label == f"Stub (1/1/26 {DASH} 1/6/26)" and run_fields(stub) == NOTHING


def test_the_data_date_line_is_broken_at_a_date_run_as_at_a_label() -> None:
    # the start date of "Mid" spans x 345.876 .. 407: a data date on day 260 stands at x = 372
    lay = timeline([item("Mid", 300, 400, 2), item("Gate", 600, 600, 3)], today=day(260))
    mid = by_name(lay, "Mid")
    assert lay.today_x == pytest.approx(372.0)
    assert mid.start_x - mid.start_w < 372.0 < mid.start_x
    box = (mid.y - 0.55 * 14.0, mid.y + 0.65 * 14.0)  # a one-line text's box about its centre
    assert any(g0 <= box[0] + 1e-9 and g1 >= box[1] - 1e-9 for g0, g1 in lay.today_gaps)
    # ... and a line that crosses no run of that row is not broken there
    clear = timeline([item("Mid", 300, 400, 2), item("Gate", 600, 600, 3)], today=day(150))
    assert clear.today_x == pytest.approx(262.0)
    assert not any(g0 < mid.y < g1 for g0, g1 in clear.today_gaps)


def spied(module: Any, build: Callable[[], Any]) -> tuple[Any, list[ol.Obstacle]]:
    """``build()``'s slide, and every obstacle the link router of ``module`` was handed."""
    seen: list[ol.Obstacle] = []
    real = module.route_links

    def spy(links: Any, anchors: Any, names: Any, grid: ol.Grid, absent: Any = None) -> Any:
        seen.extend(grid.items)
        return real(links, anchors, names, grid, absent)

    with pytest.MonkeyPatch.context() as patched:
        patched.setattr(module, "route_links", spy)
        return build(), seen


def linked(items: list[op.OnePagerItem], kind: str = "FS") -> tuple[op.Layout, list[ol.Obstacle]]:
    """The slide with ONE link from its first item to its second, and what the router saw."""
    keyed = op.keyed(items)
    link = ol.Link(keyed[0].key, keyed[1].key, kind)
    return spied(op, lambda: timeline(items, links=[link]))


def test_a_links_head_stands_in_the_gap_before_a_start_date() -> None:
    lay, _seen = linked([item("First", 100, 200, 2), item("Next", 300, 400, 3)])
    nxt = by_name(lay, "Next")
    (link,) = lay.links
    xs = [x for x, _y in link.head]
    # the head's tip is ON the successor's start edge (412) and its base 4.2 pt back (407.8);
    # the start date ends 5 pt back (407): the head stands in the gap, 0.8 pt clear of the date
    assert max(xs) == pytest.approx(412.0) and max(xs) == nxt.x0
    assert not nxt.start_inside and nxt.start_x == pytest.approx(407.0)
    assert min(xs) - nxt.start_x == pytest.approx(0.8)
    # the SHAFT is another matter, and no rule moves it (ADR-0543): its vertical leg stands at
    # the stand-off column, 6 pt before the edge (406) — ONE POINT INSIDE the date's end (407) —
    # and runs under the date like under any label
    assert ol.STUB_IN == 6.0
    leg_x = link.shaft[-2][0]
    assert leg_x == link.shaft[-3][0] == pytest.approx(406.0)
    assert nxt.start_x - leg_x == pytest.approx(1.0)


def test_the_link_router_sees_a_date_run_exactly_as_it_sees_a_label() -> None:
    lay, seen = linked([item("First", 100, 200, 2), item("Next", 300, 400, 3)])
    nxt = by_name(lay, "Next")
    (obstacle,) = [o for o in seen if o.key == nxt.key]
    # the shape is the obstacle's extent; the label and the two date runs are its NAMES — a leg
    # passes behind each of them (ADR-0543); nothing is nudged
    assert (obstacle.x0, obstacle.x1) == (nxt.x0, nxt.x1)
    assert obstacle.names == (
        (nxt.label_x, nxt.label_x + nxt.label_w),
        (nxt.start_x - nxt.start_w, nxt.start_x),
        (nxt.finish_x, nxt.finish_x + nxt.finish_w),
    )


def test_a_link_never_moves_an_item_or_its_dates() -> None:
    items = [item("First", 100, 200, 2), item("Next", 300, 400, 3)]
    assert linked(items)[0].items == timeline(items).items


# ── through the Compare slide's own layout ────────────────────────────────────────────────────

#: 709 days on the Compare slide's 709-pt chart (112 .. 821): one day is one point there too.
CWINDOW = (D0, D0 + dt.timedelta(days=708))


def doc(items: list[op.OnePagerItem], source: str) -> op.OnePagerDoc:
    return op.OnePagerDoc(source, "S", tuple(op.keyed(items)), (), ())


def compared(prior: list[op.OnePagerItem], current: list[op.OnePagerItem]) -> oc.CompareDoc:
    return oc.compare_onepager_docs(doc(prior, "p.xlsx"), doc(current, "c.xlsx"))


def compare(
    prior: list[op.OnePagerItem], current: list[op.OnePagerItem], today: dt.date = OUTSIDE
) -> oc.CompareLayout:
    lay = oc.build_compare_layout(compared(prior, current), today, "T", window=CWINDOW)
    assert (lay.x0, lay.x1, lay.label_pt) == (112.0, 821.0, 14.0), "the hand arithmetic's slide"
    return lay


#: One row a swimlane, so no row packs against another: every case of the Compare slide.
PRIOR = [
    item("Slip", 100, 200, 2, lane="A"),
    item("Jump", 100, 150, 3, lane="B"),
    item("Tight", 100, 150, 4, lane="C"),
    item("Pull", 300, 500, 5, lane="D"),
    item("Gone", 300, 400, 6, lane="E"),
    item("Same", 300, 400, 7, lane="F"),
    item("Lost", 0, 30, 8, lane="G"),
]
CURRENT = [
    item("Slip", 150, 300, 2, lane="A"),
    item("Jump", 300, 400, 3, lane="B"),
    item("Tight", 190, 400, 4, lane="C"),
    item("Pull", 300, 400, 5, lane="D"),
    item("Same", 300, 400, 7, lane="F"),
    item("Fresh", 300, 400, 9, lane="H"),
    item("Brief", 300, 360, 10, lane="I"),
]


@pytest.fixture(scope="module")
def pair() -> oc.CompareLayout:
    return compare(PRIOR, CURRENT)


def test_the_hand_built_pair_is_the_seven_statuses_it_is_meant_to_be(
    pair: oc.CompareLayout,
) -> None:
    assert {p.name: p.status for p in pair.items} == {
        "Slip": oc.SLIPPED,
        "Jump": oc.SLIPPED,
        "Tight": oc.SLIPPED,
        "Pull": oc.PULLED_IN,
        "Gone": oc.REMOVED,
        "Same": oc.UNCHANGED,
        "Lost": oc.REMOVED,
        "Fresh": oc.ADDED,
        "Brief": oc.ADDED,
    }
    assert date_run_problems(oc.compare_layout_json(pair)) == []


def test_a_slipped_row_keeps_its_start_date_off_its_ghost(pair: oc.CompareLayout) -> None:
    slip = by_name(pair, "Slip")
    # prior days 100 .. 200: the ghost at 212 .. 312; current 150 .. 300: the bar at 262 .. 412
    assert (slip.ghost_x0, slip.ghost_x1) == pytest.approx((212.0, 312.0))
    assert (slip.x0, slip.x1) == pytest.approx((262.0, 412.0))
    # the row's LEFT end is the ghost's and the two overlap (no gap): the CURRENT start date
    # (5/31/26: five digits, two slashes, 3.766 em = 52.724 pt) goes INSIDE the bar's left end
    assert (slip.start_label, slip.start_inside, slip.start_anchor) == ("5/31/26", True, "start")
    assert slip.start_x == pytest.approx(264.0) and slip.start_w == pytest.approx(52.724)
    # the row's RIGHT end is the bar's own: the finish date stands beside it, 412 + 5
    assert (slip.finish_label, slip.finish_inside) == ("10/28/26", False)
    assert slip.finish_x == pytest.approx(417.0)
    # the name, alone, after the finish date (417 + 61.124 = 478.124, + 3)
    assert slip.label == "Slip" and not slip.inside
    assert slip.label_x == pytest.approx(481.124)


def test_a_start_date_takes_the_gap_between_ghost_and_bar_when_it_holds_it(
    pair: oc.CompareLayout,
) -> None:
    jump = by_name(pair, "Jump")
    # ghost 212 .. 262, bar 412 .. 512: a gap of 150 pt, the move's connector running above it
    assert (jump.ghost_x1, jump.x0) == pytest.approx((262.0, 412.0))
    # the start date (10/28/26, 61.124 pt) ends 5 pt before the bar: 345.876 .. 407 — more than
    # an em (14 pt) clear of the ghost's end
    assert (jump.start_label, jump.start_inside, jump.start_anchor) == ("10/28/26", False, "end")
    assert jump.start_x == pytest.approx(407.0)
    assert jump.start_x - jump.start_w - jump.ghost_x1 == pytest.approx(83.876)
    # ... and the connector passes ABOVE the date's box (its line's lower edge over the text's top)
    assert jump.arrow_x0 == pytest.approx(262.0) and jump.arrow_x1 == pytest.approx(512.0)
    assert jump.arrow_y + 0.45 < jump.y - 0.45 * 14.0


def test_a_gap_that_cannot_hold_the_date_sends_it_inside(pair: oc.CompareLayout) -> None:
    tight = by_name(pair, "Tight")
    # ghost 212 .. 262, bar 302 .. 512: a gap of 40 pt; the date (7/10/26, 52.724 pt) would
    # need 5 + 52.724 + 14 — so it goes inside the bar's left end, 302 + 2
    assert (tight.ghost_x1, tight.x0) == pytest.approx((262.0, 302.0))
    assert (tight.start_label, tight.start_inside, tight.start_anchor) == ("7/10/26", True, "start")
    assert tight.start_x == pytest.approx(304.0)
    assert not tight.finish_inside


def test_a_pulled_in_row_keeps_its_finish_date_off_its_ghost(pair: oc.CompareLayout) -> None:
    pull = by_name(pair, "Pull")
    # prior 300 .. 500: the ghost at 412 .. 612; current 300 .. 400: the bar at 412 .. 512
    assert (pull.ghost_x0, pull.ghost_x1) == pytest.approx((412.0, 612.0))
    assert (pull.x0, pull.x1) == pytest.approx((412.0, 512.0))
    # the row's RIGHT end is the ghost's: the finish date goes INSIDE the bar's right end,
    # end-anchored at 512 - 2
    assert (pull.finish_label, pull.finish_inside, pull.finish_anchor) == ("2/5/27", True, "end")
    assert pull.finish_x == pytest.approx(510.0)
    # the row's LEFT end is the bar's (the ghost starts with it): the start date beside it
    assert (pull.start_label, pull.start_inside) == ("10/28/26", False)
    assert pull.start_x == pytest.approx(407.0)
    # the name cannot follow the ghost: LEFT of the start date, (407 - 61.124) - 3
    assert pull.label == "Pull" and pull.label_anchor == "end"
    assert pull.label_x == pytest.approx(342.876)


def test_a_removed_rows_dates_hug_its_ghost(pair: oc.CompareLayout) -> None:
    gone = by_name(pair, "Gone")
    assert gone.x0 is None and (gone.ghost_x0, gone.ghost_x1) == pytest.approx((412.0, 512.0))
    # its only shape is its ghost: the PRIOR dates stand beside it, never inside
    assert (gone.start_label, gone.start_inside, gone.start_anchor) == ("10/28/26", False, "end")
    assert gone.start_x == pytest.approx(407.0)
    assert (gone.finish_label, gone.finish_inside) == ("2/5/27", False)
    assert gone.finish_x == pytest.approx(517.0)
    # the name follows the finish date (517 + 44.324 + 3) and its REMOVED tag follows the name
    assert gone.label == "Gone" and gone.badge == "REMOVED" and not gone.inside
    assert gone.label_x == pytest.approx(564.324)
    assert gone.badge_x == pytest.approx(gone.label_x + gone.label_w + 2.0)


def test_a_removed_row_with_no_room_beside_its_ghost_is_2_2s(pair: oc.CompareLayout) -> None:
    lost = by_name(pair, "Lost")
    # prior days 0 .. 30: a ghost at the chart's left edge — no room beside it, nothing inside it
    assert (lost.ghost_x0, lost.ghost_x1) == pytest.approx((112.0, 142.0))
    assert lost.label == f"Lost (1/1/26 {DASH} 1/31/26)" and run_fields(lost) == NOTHING


def test_a_new_row_carries_its_name_and_its_tag_between_its_dates(pair: oc.CompareLayout) -> None:
    fresh = by_name(pair, "Fresh")
    assert (fresh.x0, fresh.x1) == pytest.approx((412.0, 512.0)) and fresh.ghost_x0 is None
    assert (fresh.start_inside, fresh.finish_inside) == (False, False)
    assert (fresh.start_x, fresh.finish_x) == pytest.approx((407.0, 517.0))
    # a row with no prior side has always carried its label inside its bar: the name 2 pt in,
    # its NEW tag 2 pt after the name, both within the bar
    assert fresh.label == "Fresh" and fresh.badge == "NEW" and fresh.inside
    assert fresh.label_x == pytest.approx(414.0)
    assert fresh.badge_x == pytest.approx(fresh.label_x + fresh.label_w + 2.0)
    assert fresh.badge_x + fresh.badge_w <= fresh.x1 - 2.0


def test_a_tag_is_reserved_with_the_name_it_follows(pair: oc.CompareLayout) -> None:
    brief = by_name(pair, "Brief")
    # a NEW bar of 60 pt (412 .. 472): it would hold its name (31.89 pt in the bolder face, + 4)
    # but not the name AND its tag (35.86 pt, + 2) — so both go right of the finish date
    # (12/27/26, 61.124 pt, ends at 472 + 5 + 61.124 = 538.124), the tag after the name
    assert (brief.x0, brief.x1) == pytest.approx((412.0, 472.0))
    assert brief.badge == "NEW" and brief.badge_w == pytest.approx(35.86, abs=0.01)
    assert brief.label == "Brief" and not brief.inside and brief.label_anchor == "start"
    assert brief.finish_label == "12/27/26" and brief.label_x == pytest.approx(538.124 + 3.0)
    assert brief.badge_x == pytest.approx(brief.label_x + brief.label_w + 2.0)


def test_an_unchanged_row_is_the_timelines_bar(pair: oc.CompareLayout) -> None:
    same = by_name(pair, "Same")
    assert same.ghost_x0 is None and same.status == oc.UNCHANGED
    assert (same.start_label, same.finish_label) == ("10/28/26", "2/5/27")
    assert (same.start_x, same.finish_x) == pytest.approx((407.0, 517.0))
    assert same.label == "Same"


def test_a_row_whose_current_side_is_beyond_the_window_keeps_one_label() -> None:
    """Its current shape is not on the slide — only its ghost and a connector to the edge: the
    CURRENT dates beside the PRIOR ghost would be a false statement, so the item is 2.2's."""
    lay = compare([item("Away", 500, 600, 2)], [item("Away", 800, 900, 2)])
    away = by_name(lay, "Away")
    assert away.x0 is None and away.ghost_x0 is not None and away.arrow_x1 == pytest.approx(821.0)
    assert away.label == f"Away (3/11/28 {DASH} 6/19/28)" and run_fields(away) == NOTHING


def test_a_complete_compared_bar_keeps_its_check_with_its_name() -> None:
    lay = compare([item("Done", 300, 400, 2, False)], [item("Done", 300, 400, 2, True)])
    done = by_name(lay, "Done")
    r = 0.55 * 14.0
    # after the finish date (ends 517 + 44.324 = 561.324): 3 pt, the disc, 1.5 pt, the name
    assert done.done and not done.inside and done.label == "Done"
    assert done.done_x == pytest.approx(561.324 + 3.0 + r)
    assert done.label_x == pytest.approx(561.324 + 3.0 + 2 * r + 1.5)


def test_the_variance_run_follows_the_name_when_flag_f1_is_reversed(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """FLAG F1 (ADR-0545) keeps the variance run off the labels; reversed, the run is the NAME's
    trailing run, as it was the label's — the dates stay at the bar."""
    monkeypatch.setattr(oc, "LABEL_VARIANCE", True)
    lay = compare(PRIOR, CURRENT)
    slip = by_name(lay, "Slip")
    # the finish slipped 100 days: "+100 cal d" and its leading space are eleven monospace
    # glyphs, 0.6 em each — 11 x 0.6 x 14 = 92.4 pt reserved after the name
    assert (slip.label, slip.delta) == ("Slip", "+100 cal d")
    assert slip.label_w == pytest.approx(op.label_width("Slip", 14.0) + 92.4)
    assert (slip.start_label, slip.finish_label) == ("5/31/26", "10/28/26")
    assert date_run_problems(oc.compare_layout_json(lay)) == []


def test_the_compare_slides_data_date_line_is_broken_at_a_date_run() -> None:
    lay = compare(PRIOR, CURRENT, today=day(260))  # x = 372, inside Jump's start date
    jump = by_name(lay, "Jump")
    assert lay.today_x == pytest.approx(372.0)
    assert jump.start_x - jump.start_w < 372.0 < jump.start_x
    box = (jump.y - 0.55 * 14.0, jump.y + 0.65 * 14.0)
    assert any(g0 <= box[0] + 1e-9 and g1 >= box[1] - 1e-9 for g0, g1 in lay.today_gaps)
    assert date_run_problems(oc.compare_layout_json(lay)) == []


def test_the_compare_link_router_sees_the_date_runs_too() -> None:
    both = compared(PRIOR, CURRENT)
    keys = {r.name: r.key for r in both.rows}
    link = ol.Link(keys["Same"], keys["Fresh"], "FS")
    lay, seen = spied(
        oc, lambda: oc.build_compare_layout(both, OUTSIDE, "T", window=CWINDOW, links=[link])
    )
    assert len(lay.links) == 1
    for name in ("Fresh", "Gone"):
        p = by_name(lay, name)
        (obstacle,) = [o for o in seen if o.y == p.y]
        start = (p.start_x - p.start_w, p.start_x)
        finish = (p.finish_x, p.finish_x + p.finish_w)
        assert start in obstacle.names and finish in obstacle.names, name
        assert len(obstacle.names) == 4  # the label, its tag, the two dates


# ── the checker: this module's OWN box arithmetic over a laid-out slide ───────────────────────

_Mark = tuple[str, float, float]


def _span(x: float, anchor: str, width: float) -> tuple[float, float]:
    return (x - width, x) if anchor == "end" else (x, x + width)


def _ink(text: str, pt: float, inside: bool) -> float:
    """The widest a painter sets ``text``: IBM Plex Sans 400 or Helvetica — and, inside a bar,
    Helvetica-Bold (the two exporters and the Polaris² pages set an inside text bold)."""
    faces = (om.SANS_400, om.HELVETICA, *((om.HELVETICA_BOLD,) if inside else ()))
    return max(om.text_width(text, pt, face) for face in faces)


def _apart(a: tuple[float, float], b: tuple[float, float]) -> float:
    """How far apart two spans are; negative: how much they share."""
    return max(b[0] - a[1], a[0] - b[1])


#: The faces a painter sets a label in that the layout sizes its cells for: IBM Plex Sans 400
#: (LODESTAR) and Helvetica (the PDF; Arial's widths — a Polaris² page where Calibri is missing).
FACES = (om.SANS_400, om.HELVETICA)


def _shapes(lay: dict[str, Any], p: dict[str, Any]) -> list[_Mark]:
    """An item's SHAPES on its row — a reader takes a name for the item whose shape it stands
    nearest: its bar or diamond, its PRIOR ghost, its check."""
    return [m for m in _marks(lay, p) if m[0] in ("bar", "diamond", "ghost", "check")]


def name_whose(lay: dict[str, Any], i: int, face: str) -> tuple[float, float, str, bool]:
    """Item ``i`` (it draws date runs, its name BESIDE its shape) with its texts set in ``face``
    from their anchors: ``(own, other, whom, beyond)`` — how far its name's RUN (the name's ink,
    its tag, its check) stands from its own bar and outside dates (their ink in that face), how
    far from the nearest shape that is not its own on its row (another item's bar, diamond, ghost
    or check — or its own PRIOR ghost), whose that is, and whether the name stands beyond an
    outside date. This module's own arithmetic, from the fields the layout emits (``own`` is
    ``inf`` for an item with no bar of its own — a fault its date runs are named for already)."""
    p, pt = lay["items"][i], lay["label_pt"]
    short = op.label_width(p["label"], pt) - om.text_width(p["label"], pt, face)
    x, badge = p["label_x"], p.get("badge", "")
    if p["label_anchor"] == "end":
        x -= (p["badge_w"] + 2) if badge else 0.0
        run = [(x - (p["label_w"] - short), x)]
    else:
        run = [(x, x + p["label_w"] - short)]
    if badge:
        run.append((p["badge_x"], p["badge_x"] + p["badge_w"]))
    mine = _shapes(lay, p)
    run += [(a, b) for kind, a, b in mine if kind == "check"]
    span = (min(a for a, _b in run), max(b for _a, b in run))
    body = [(a, b) for kind, a, b in mine if kind == "bar"]
    ghosts = [(a, b) for kind, a, b in mine if kind == "ghost"]
    own = list(body or ghosts)  # a REMOVED row: its ghost is its shape
    beyond = False
    for side in ("start", "finish"):
        text, sx, anchor = p[f"{side}_label"], p[f"{side}_x"], p[f"{side}_anchor"]
        if text and sx is not None and not p[f"{side}_inside"]:
            own.append(_span(sx, anchor, om.text_width(text, pt, face)))
            cell = _span(sx, anchor, p[f"{side}_w"])
            if side == "start":
                beyond = beyond or (p["label_anchor"] == "end" and p["label_x"] <= cell[0] + 1e-6)
            else:
                beyond = beyond or (p["label_anchor"] == "start" and p["label_x"] >= cell[1] - 1e-6)
    others = [(a, b, "its own PRIOR ghost") for a, b in ghosts if body]
    for j, q in enumerate(lay["items"]):
        if j != i and (q["lane"], q["row"]) == (p["lane"], p["row"]):
            others += [(a, b, f"item {j} {q['name']!r}'s {kind}") for kind, a, b in _shapes(lay, q)]
    near = min((max(_apart(span, o), 0.0) for o in own), default=math.inf)
    other, whom = min(
        ((max(_apart(span, (a, b)), 0.0), who) for a, b, who in others),
        default=(math.inf, "nothing"),
    )
    return near, other, whom, beyond


def _name_problems(lay: dict[str, Any], i: int, who: str) -> list[str]:
    """A name with date runs, BESIDE its shape, stands by its OWN item in every face: never
    nearer a shape not its own than its own bar and dates — and, beyond an outside date, one
    point further (the margin a label always had: its neighbour 4 pt off, its shape 3)."""
    out: list[str] = []
    for face in FACES:
        near, other, whom, beyond = name_whose(lay, i, face)
        if near < math.inf and other < near + (1.0 if beyond else 0.0) - 1e-6:
            mine = "date" if beyond else "shape"
            out.append(
                f"{who}: its name, set in {face}, stands {other:.2f} pt from {whom} and "
                f"{near:.2f} from its own {mine}"
            )
    return out


def _marks(lay: dict[str, Any], p: dict[str, Any]) -> list[_Mark]:
    """Everything an item draws on its SHAPE's row but its date runs, as ``(kind, x0, x1)``."""
    out: list[_Mark] = []
    if p["x0"] is not None:
        if p["milestone"]:
            half = (p["ms"] or lay["ms"]) / 2
            out.append(("diamond", p["x0"] - half, p["x0"] + half))
        else:
            out.append(("bar", p["x0"], p["x1"]))
    if p.get("ghost_x0") is not None:
        if p["ghost_milestone"]:
            half = (p["ghost_ms"] or lay["ms"]) / 2
            out.append(("ghost", p["ghost_x0"] - half, p["ghost_x0"] + half))
        else:
            out.append(("ghost", p["ghost_x0"], p["ghost_x1"]))
    if p.get("arrow_x0") is not None:
        ends = (p["arrow_x0"], p["arrow_x1"])
        out.append(("connector", min(ends), max(ends)))
    if p["done"] and p["done_x"] is not None:
        out.append(("check", p["done_x"] - p["done_r"], p["done_x"] + p["done_r"]))
    badge = p.get("badge", "")
    if not p["lines"]:  # a label on rows of its own is not on the shape's row
        x = p["label_x"]
        if p["label_anchor"] == "end":
            x -= (p["badge_w"] + 2) if badge else 0.0
            out.append(("name", x - p["label_w"], x))
        else:
            out.append(("name", x, x + p["label_w"]))
    if badge:
        out.append(("tag", p["badge_x"], p["badge_x"] + p["badge_w"]))
    return out


def _dates_of(p: dict[str, Any]) -> tuple[str | None, str | None]:
    """The dates an item's label or runs must read (ISO): its CURRENT ones — a Compare row with
    no current side its prior ones."""
    if "current_finish" in p:
        if p["current_finish"] is None:
            return p["prior_start"], p["prior_finish"]
        return p["current_start"], p["current_finish"]
    return p["start"], p["finish"]


def _mdy(iso: str | None) -> str | None:
    if iso is None:
        return None
    d = dt.date.fromisoformat(iso)
    # two digits for 2000-2099, four otherwise (LODESTAR 2.7, debt B — the operator's rule)
    year = f"{d.year % 100:02d}" if 2000 <= d.year <= 2099 else f"{d.year:04d}"
    return f"{d.month}/{d.day}/{year}"


def _under_connector(lay: dict[str, Any], p: dict[str, Any], span: tuple[float, float]) -> bool:
    """Whether a one-line text on the row at ``span`` meets the ink of the row's own move
    connector — a 0.9-pt line and, at its far end, a head as tall as it is long. In TWO
    dimensions: a connector that runs clear ABOVE a text does not cross it."""
    top = p["y"] - 0.45 * lay["label_pt"]  # a text's ink: 0.45 em above its centre line
    head = lay.get("arrow_head", 0.0)
    tip = p["arrow_x1"]
    back = tip - head if tip >= p["arrow_x0"] else tip + head
    line = (min(p["arrow_x0"], tip), max(p["arrow_x0"], tip), 0.45)
    point = (min(tip, back), max(tip, back), head / 2)
    return any(
        _apart(span, (c0, c1)) < -1e-6 and p["arrow_y"] + half > top + 1e-6
        for c0, c1, half in (line, point)
    )


def _run_problems(
    lay: dict[str, Any], p: dict[str, Any], who: str, marks: list[_Mark]
) -> list[str]:
    """One item's two date runs against its own bar, the chart and its own other marks."""
    out: list[str] = []
    pt, x0, x1 = lay["label_pt"], lay["x0"], lay["x1"]
    cur = next(((a, b) for kind, a, b in marks if kind == "bar"), None)
    ghost = next(((a, b) for kind, a, b in marks if kind == "ghost"), None)
    solid = cur is not None
    bar = cur if solid else ghost
    if bar is None or (not solid and (p["ghost_milestone"] or p["x0"] is not None)):
        out.append(f"{who}: date runs on an item with no bar of its own")
        bar = None
    if not solid and p.get("current_finish") is not None:
        out.append(f"{who}: CURRENT dates beside the PRIOR ghost")
    if p["label"] != p["name"]:
        out.append(f"{who}: with date runs the label {p['label']!r} is not the name alone")
    spans: dict[str, tuple[float, float]] = {}
    for side, iso in zip(("start", "finish"), _dates_of(p), strict=True):
        text, x, anchor = p[f"{side}_label"], p[f"{side}_x"], p[f"{side}_anchor"]
        inside, width = p[f"{side}_inside"], p[f"{side}_w"]
        run = f"{who}: its {side} date {text!r}"
        if text != _mdy(iso):
            out.append(f"{run} is not the item's own {_mdy(iso)!r}")
        if x is None or anchor not in ("start", "end"):
            out.append(f"{run} has no place (x {x!r}, anchor {anchor!r})")
            continue
        if width < _ink(text, pt, inside) - 1e-9:
            out.append(f"{run} reserves {width:.3f} pt, its ink is {_ink(text, pt, inside):.3f}")
        span = spans[side] = _span(x, anchor, width)
        if span[0] < x0 - 1 - 1e-6 or span[1] > x1 + 1 + 1e-6:
            out.append(f"{run} leaves the chart: x {span[0]:.2f}..{span[1]:.2f}")
        if bar is None:
            continue
        edge = bar[0] if side == "start" else bar[1]
        if inside:
            want = ("start", edge + 2.0) if side == "start" else ("end", edge - 2.0)
            if not solid:
                out.append(f"{run} is set inside a ghost")
            if span[0] < bar[0] + 2 - 1e-6 or span[1] > bar[1] - 2 + 1e-6:
                out.append(f"{run} passes its bar's other end: x {span[0]:.2f}..{span[1]:.2f}")
        else:
            want = ("end", edge - 5.0) if side == "start" else ("start", edge + 5.0)
            if ghost is not None and solid and _apart(span, ghost) < 5.0 - 1e-6:
                out.append(f"{run} is {_apart(span, ghost):.2f} pt from its PRIOR ghost")
        if anchor != want[0] or abs(x - want[1]) > 1e-6:
            said = f"{anchor} at {x:.2f}, not {want[0]} at {want[1]:.2f}"
            out.append(f"{run} is not {'inside' if inside else 'beside'} its bar's own end: {said}")
        # nothing else of the item stands on it: its name, its check, its tag, its connector
        for kind, a, b in marks:
            if kind == "connector":
                if _under_connector(lay, p, span):
                    out.append(f"{run} lies under its move's connector")
            elif kind not in ("bar", "ghost") and _apart(span, (a, b)) < -1e-6:
                out.append(f"{run} lies on the item's own {kind}")
    both_inside = len(spans) == 2 and p["start_inside"] and p["finish_inside"]
    if both_inside and spans["finish"][0] - spans["start"][1] < 4.0 - 1e-6:
        out.append(f"{who}: its two inside dates are under 4 pt apart")
    return out


def date_run_problems(lay: dict[str, Any]) -> list[str]:
    """Every way the date runs of a laid-out slide (its JSON) break the ruling — ``[]`` is the
    pass. Geometry only, from the fields the layout EMITS; a run's width is recomputed from the
    advance tables and the layout's reserve held to it, not trusted."""
    out: list[str] = []
    pt = lay["label_pt"]
    rows: dict[tuple[int, int], list[tuple[str, list[_Mark]]]] = defaultdict(list)
    for i, p in enumerate(lay["items"]):
        who = f"item {i} {p['name']!r}"
        marks = _marks(lay, p)
        dated: list[_Mark] = []
        start_iso, finish_iso = _dates_of(p)
        if bool(p["start_label"]) != bool(p["finish_label"]):
            out.append(f"{who}: one date run without the other")
        elif not p["start_label"]:
            # no runs: every run field at its default, and ONE label carries the dates
            if [p[name] for name in op.ADDED_2_4_ITEMS] != NOTHING:
                out.append(f"{who}: no date run, but a run field is set")
            ranged = p.get("kind", "item") != "risk" and start_iso != finish_iso
            if ranged and start_iso and finish_iso:
                want = f"{p['name']} ({_mdy(start_iso)} {DASH} {_mdy(finish_iso)})"
                if p["label"] != want:
                    out.append(f"{who}: no date runs, and the label {p['label']!r} is not {want!r}")
            # RULING 5 (2026-12-02), with the dates at the bar: a BAR whose dates have no place
            # keeps that one label beside it or on a line of its own — never inside it
            bar = any(kind == "bar" for kind, _a, _b in marks)
            if lay.get("date_runs") and bar and p["inside"]:
                out.append(f"{who}: its dates have no place, and its one label is INSIDE its bar")
        else:
            out += _run_problems(lay, p, who, marks)
            if not p["inside"] and not p["lines"]:  # its name beside its shape: whose is it?
                out += _name_problems(lay, i, who)
            for side in ("start", "finish"):
                x, anchor = p[f"{side}_x"], p[f"{side}_anchor"]
                if x is not None and anchor in ("start", "end"):
                    dated.append((f"{side} date", *_span(x, anchor, p[f"{side}_w"])))
        rows[(p["lane"], p["row"])].append((who, [*marks, *dated]))
        # the data-date line through a date run needs a gap that covers the run's ink
        today_x = lay["today_x"]
        for what, a, b in dated:
            if today_x is not None and a - 1.0 < today_x < b + 1.0:
                top, foot = p["y"] - 0.45 * pt, p["y"] + 0.55 * pt
                if not any(g0 <= top + 1e-9 and g1 >= foot - 1e-9 for g0, g1 in lay["today_gaps"]):
                    out.append(f"{who}: the data-date line crosses its {what} with no gap")
    for group in rows.values():
        group.sort(key=lambda g: min(a for _k, a, _b in g[1]))
        ends = [
            (who, min(a for _k, a, _b in els), max(b for _k, _a, b in els)) for who, els in group
        ]
        for (a_who, _a0, a1), (b_who, b0, _b1) in pairwise(ends):
            if b0 - a1 < 4.0 - 1e-6:
                out.append(f"{a_who} and {b_who}: {b0 - a1:.2f} pt apart on one row, not 4")
        # an OUTSIDE date run is nearer its own bar (5 pt) than anything of another item (6)
        for who, els in group:
            bars = [(c, d) for k, c, d in els if k == "bar"]
            bars = bars or [(c, d) for k, c, d in els if k == "ghost"]
            for kind, a, b in els:
                if not kind.endswith(" date") or not bars:
                    continue
                if a >= bars[0][0] - 1e-6 and b <= bars[0][1] + 1e-6:
                    continue  # inside its own bar
                for other, theirs in group:
                    near = min(_apart((a, b), (c, d)) for _k, c, d in theirs)
                    if other != who and near < 6.0 - 1e-6:
                        out.append(
                            f"{who}: its {kind} is {near:.2f} pt from {other}, its own bar 5"
                        )
    return out


def strip_added(as_json: dict[str, Any]) -> dict[str, Any]:
    """A layout's JSON without the keys 2.4 added — to its items and to the slide itself
    (``ADDED_2_4``) — and the four 2.5 added to its items (``ADDED_2_5``, D2a) — and the two 2.8
    added to the Timeline's (``ADDED_2_8_ITEMS``, item 8: taken off BY NAME, the pinned digest
    unchanged) — and the one 2.8.1 added to both slides' lanes (``ADDED_2_8_1_LANES``, a chosen
    background: taken off BY NAME, the pinned digest unchanged; a lane that HAS one keeps it, and
    so moves the digest) — and the one 2.9 added to both slides (``ADDED_2_9_SLIDE``, the lines
    between the swimlanes: 2.8.1's painters worked theirs out) — and the five of a split bar
    (``ADDED_2_9_ITEMS``, ``ADDED_2_9_GHOST``: only where not set, so a slide that draws a stop
    moves its digest) — and the one 2.10 added to both slides (``ADDED_2_10_SLIDE``, the chosen
    timeline rows: only where none is drawn, so a slide with one moves its digest) — and the one it
    added to both items (``ADDED_2_10_ITEMS``, the % complete: only where a name has none)."""
    drop = {*op.ADDED_2_4, *op.ADDED_2_5, *op.ADDED_2_8_ITEMS, *op.ADDED_2_9_SLIDE}
    unset = {*op.ADDED_2_9_ITEMS, *op.ADDED_2_9_GHOST, *op.ADDED_2_10_ITEMS}
    items = [
        {k: v for k, v in p.items() if k not in drop and (k not in unset or v)}
        for p in as_json["items"]
    ]
    lanes = [
        {k: v for k, v in ln.items() if k not in op.ADDED_2_8_1_LANES or v}
        for ln in as_json["lanes"]
    ]
    kept = {
        k: v for k, v in as_json.items() if k not in drop and (k not in op.ADDED_2_10_SLIDE or v)
    }
    return {**kept, "items": items, "lanes": lanes}


def digest(as_json: dict[str, Any]) -> str:
    text = json.dumps(as_json, sort_keys=True, ensure_ascii=True, separators=(",", ":"))
    return hashlib.sha256(text.encode("ascii")).hexdigest()


def list_digest(digests: dict[str, str]) -> str:
    text = "\n".join(f"{ident} {digests[ident]}" for ident in sorted(digests))
    return hashlib.sha256(text.encode("ascii")).hexdigest()


# ── the checker has teeth: one clean slide, broken one way at a time ──────────────────────────


def clean() -> dict[str, Any]:
    """A slide the checker passes: a bar with both dates beside it and a neighbour on its row, a
    bar at each edge with a date inside, a milestone, a bar with no place for its date (drawn as
    2.2 drew it), a bar across the whole chart with BOTH dates inside — and the data date through
    a date run. (Lead note, LODESTAR 2.9: so small a list draws one task per row, so a test of what
    stands BESIDE what on a row asks for ``two_per_row``; the slide is then the one it was.)"""
    lay = timeline(
        [
            item("Mid", 300, 400, 2),
            item("After", 560, 700, 3),
            item("Edge", 0, 150, 4, lane="B"),
            item("End", 700, 831, 5, lane="B"),
            item("Gate", 400, 400, 6, lane="B"),
            item("Stub", 0, 5, 7, lane="C"),
            item("Span", 0, 831, 8, lane="D"),
        ],
        today=day(260),
    )
    return op.layout_json(lay)


def broken(change: dict[str, Any]) -> list[str]:
    lay = clean()
    for path, value in change.items():
        name, _, field = path.partition("__")
        if field:
            next(p for p in lay["items"] if p["name"] == name)[field] = value
        else:
            lay[name] = value
    return date_run_problems(lay)


def test_the_clean_slide_is_clean_and_holds_every_case_the_breaks_need(two_per_row: None) -> None:
    lay = clean()
    assert date_run_problems(lay) == []
    cases = {p["name"]: p for p in lay["items"]}
    assert not cases["Mid"]["start_inside"] and not cases["Mid"]["finish_inside"]
    assert cases["Edge"]["start_inside"] and cases["End"]["finish_inside"]
    assert cases["Gate"]["start_label"] == "" and cases["Gate"]["milestone"]
    assert cases["Stub"]["start_label"] == "" and not cases["Stub"]["milestone"]
    # Span, days 0 .. 831 (x 112 .. 943): 1/1/26 (44.324 pt) inside from 114, 4/11/28 (52.724 pt)
    # inside back from 941
    span = cases["Span"]
    assert span["start_inside"] and span["finish_inside"]
    assert (span["start_x"], span["start_w"]) == pytest.approx((114.0, 44.324))
    assert (span["finish_x"], span["finish_w"]) == pytest.approx((941.0, 52.724))
    assert cases["Mid"]["row"] == cases["After"]["row"]  # neighbours on one row
    assert any(g0 < cases["Mid"]["y"] < g1 for g0, g1 in lay["today_gaps"])


#: One way of breaking the clean slide, and the sentence that must name it.
BREAKS: list[tuple[dict[str, Any], str]] = [
    ({"Mid__finish_label": ""}, "one date run without the other"),
    ({"Mid__label": f"Mid (10/28/26 {DASH} 2/5/27)"}, "is not the name alone"),
    ({"Mid__start_label": "10/29/26"}, "is not the item's own '10/28/26'"),
    ({"Mid__start_x": 409.0}, "is not beside its bar's own end"),  # 3 pt from the bar, not 5
    ({"Mid__finish_anchor": "end"}, "is not beside its bar's own end"),
    ({"Mid__start_w": 30.0}, "reserves 30.000 pt"),
    ({"Edge__start_x": 110.0}, "is not inside its bar's own end"),
    ({"Edge__x1": 150.0}, "passes its bar's other end"),
    ({"Gate__start_label": "2/5/27", "Gate__finish_label": "2/5/27"}, "no bar of its own"),
    ({"Mid__label_x": 500.0, "Mid__inside": False}, "lies on the item's own name"),
    ({"Stub__label": "Stub"}, "no date runs, and the label 'Stub' is not"),
    # Mid's finish date ends at 512 + 5 + 44.324 = 561.324: a bar begun at 564 is 2.68 pt off it
    ({"After__x0": 564.0}, "2.68 pt apart on one row, not 4"),
    # ... and After's start date (7/15/27, 52.724 pt) ending at 618.728 begins 4.68 pt after it
    ({"After__start_x": 618.728}, "its start date is 4.68 pt from item 0 'Mid', its own bar 5"),
    ({"today_gaps": []}, "the data-date line crosses its start date with no gap"),
    ({"x0": 360.0}, "leaves the chart"),
    ({"Mid__start_x": None}, "has no place (x None, anchor 'end')"),
    ({"Gate__start_w": 5.0}, "no date run, but a run field is set"),
    # Span's start date ends at 114 + 44.324 = 158.324: a finish date (52.724 pt, end-anchored)
    # moved to end at 158.324 + 3 + 52.724 = 214.048 begins 3 pt after it
    ({"Span__finish_x": 214.048}, "its two inside dates are under 4 pt apart"),
    # RULING 5: Stub (no place for its dates) set its one label INSIDE its 5-pt bar
    ({"Stub__inside": True}, "its dates have no place, and its one label is INSIDE its bar"),
    # WHOSE NAME: Mid's name taken out of its bar, 3 pt after its finish date's cell (517 +
    # 44.324 + 3 = 564.324, 22.988 pt of Plex), and After's bar begun 4.5 pt after that (591.812).
    # In Helvetica the name's ink is 22.554 (564.324 .. 586.878) and the date's 4 x 7.784 + 2 x
    # 3.892 = 38.92 (517 .. 555.92): 8.40 pt from its own date, 4.93 from After's bar
    (
        {
            "Mid__inside": False,
            "Mid__label_x": 564.324,
            "Mid__label_w": 22.988,
            "After__x0": 591.812,
        },
        "its name, set in helvetica, stands 4.93 pt from item 1 'After''s bar and 8.40 from its "
        "own date",
    ),
]


@pytest.mark.parametrize(("change", "said"), BREAKS, ids=[said for _change, said in BREAKS])
def test_mutation_each_way_of_breaking_a_date_run_is_named(
    change: dict[str, Any], said: str, two_per_row: None
) -> None:
    found = broken(change)
    assert any(said in problem for problem in found), (said, found)


def test_with_the_switch_off_a_label_inside_its_bar_is_2_2s_and_no_break(
    two_per_row: None,
) -> None:
    """Ruling 5's rule reads the slide's own ``date_runs``: with the switch off a bar's one label
    inside it is 2.2's slide, not a fault — and the whose-name rule is held to IBM Plex Sans too
    (the same break, set where Plex's own margin is not met)."""
    assert not any(
        "INSIDE its bar" in f for f in broken({"date_runs": False, "Stub__inside": True})
    )
    # In Plex the name ends at 587.312 and its date's ink fills its cell (561.324): 3.00 pt; a
    # bar 3.5 pt after the name is 0.5 pt short of the one point a name beyond its date keeps
    found = broken(
        {
            "Mid__inside": False,
            "Mid__label_x": 564.324,
            "Mid__label_w": 22.988,
            "After__x0": 590.812,
        }
    )
    said = "its name, set in sans-400, stands 3.50 pt from item 1 'After''s bar and 3.00"
    assert any(said in f for f in found), found


#: The ways of breaking a COMPARED row's date runs, each by the sentence that must name it.
COMPARE_BREAKS = (
    "lies under its move's connector",
    "from its PRIOR ghost",
    "is set inside a ghost",
    "CURRENT dates beside the PRIOR ghost",
)


def compare_break(pair: oc.CompareLayout, said: str) -> dict[str, Any]:
    """The hand-built Compare slide cut down to ONE row, broken the way ``said`` names."""
    lay = oc.compare_layout_json(pair)
    rows = {p["name"]: p for p in lay["items"]}
    if said == "lies under its move's connector":
        jump = rows["Jump"]  # its start date stands in the gap, the connector above it ...
        row = {**jump, "arrow_y": jump["y"]}  # ... lowered onto the row's centre line
    elif said == "from its PRIOR ghost":
        slip = rows["Slip"]
        # the start date moved out of the bar, beside its left end — where the ghost is
        row = {**slip, "start_inside": False, "start_anchor": "end", "start_x": slip["x0"] - 5.0}
    elif said == "is set inside a ghost":
        gone = rows["Gone"]
        row = {**gone, "start_inside": True, "start_anchor": "start"}
        row["start_x"] = gone["ghost_x0"] + 2
    else:
        # a row whose CURRENT side is beyond the window draws only its PRIOR ghost (and a
        # connector to the edge): its current dates (3/11/28, 6/19/28 — 52.724 pt each at
        # 14 pt) set beside that ghost
        lay = oc.compare_layout_json(
            compare([item("Away", 500, 600, 2)], [item("Away", 800, 900, 2)])
        )
        (away,) = lay["items"]
        assert away["x0"] is None and away["current_finish"] == "2028-06-19"
        row = {
            **away,
            "label": "Away",
            **{"start_label": "3/11/28", "start_anchor": "end", "start_w": 52.724},
            **{"finish_label": "6/19/28", "finish_anchor": "start", "finish_w": 52.724},
            "start_x": away["ghost_x0"] - 5.0,
            "finish_x": away["ghost_x1"] + 5.0,
        }
    return {**lay, "items": [row]}


@pytest.mark.parametrize("said", COMPARE_BREAKS)
def test_mutation_a_date_under_its_own_connector_or_on_its_ghost_is_named(
    pair: oc.CompareLayout, said: str
) -> None:
    found = date_run_problems(compare_break(pair, said))
    assert any(said in problem for problem in found), (said, found)


# ── the seeded population: switch off is 2.2's, switch on nothing overlaps ────────────────────

#: sha256 over the lines ``"<case> <sha256 of its layout JSON, ADDED_2_4 stripped>"`` of the 648
#: slides laid out with the switch OFF — the list that was compared, line for line, with the one
#: a PRISTINE checkout of 2.2.1 (main @ 78685917) produced on 2026-12-01. It moves only when
#: 2.2's own layout moves; the comparison itself is ``test_switch_off_is_the_pristine_checkout``
#: (re-run 2026-12-18 against ``git archive 78685917 src``: 648 of 648 equal, this digest).
#: RE-PINNED for LODESTAR 2.6 (the operator's request of 2026-12-18: the CHANGE SUMMARY names each
#: task once, its start before its finish): was ``e20e78d6…a01681``. Measured 2026-12-19 by laying
#: the population out on origin/main 4dc85376 and on this tree, each slide's digest taken with and
#: without its ``summaries``: 302 of the 324 Compare slides differ, NONE of the 648 differs with
#: the summaries taken off — the boxes' text is the only thing that moved. Against 2.2.1 the
#: pristine-checkout comparison below now differs on those 302 slides' boxes, by design.
SWITCH_OFF_POPULATION_SHA256 = "a4b991684d59eb0529eff5cad9335fd78c009fa7ff356a83bcb2631089943152"
#: The same list with each slide's ``summaries`` (the CHANGE SUMMARY boxes) left out — what
#: ``test_switch_off_is_the_pristine_checkout`` compares since LODESTAR 2.6 (lead ruling, build 1).
#: Printed 2026-12-19 by 2.2.1's OWN code (``git archive 78685917 src``, run by this test's worker
#: with ``summaries`` left out): 648 slides, each equal to this tree's. Red first: the comparison
#: WITH the boxes reported "302 of 648 slides differ from 2.2" against the same archive.
SWITCH_OFF_NO_SUMMARIES_SHA256 = "70ff1c04112a667e107d8d8b98e430e62b27edbf488879d75d2631d8155cb1db"
PRISTINE_ENV = "LODESTAR_PRISTINE_SRC"

#: Run by a process whose ``schedule_forensics`` is the PRISTINE checkout's: the same population
#: (this tree's instrument, ``argv[1]``), laid out by that code, digested as ``digest`` does.
_WORKER = r"""
import dataclasses, hashlib, importlib.abc, importlib.machinery, json, sys, types
sys.path.insert(0, sys.argv[1])
import schedule_forensics


# The population's helper module imports three modules of THIS tree that 2.2.1 does not have
# (``reports.schedule_read``, ``reports.schedule_slack``, ``web.lodestar_schedule`` — E-17-F1,
# E-18-F1: the comparison below failed with an ImportError against ``main @ 78685917`` for
# that alone). The 648 cases are Excel lists and use none of them: a finder placed LAST in
# ``sys.meta_path`` gives only a name the real code cannot find an empty module.
class _Empty(types.ModuleType):
    def __getattr__(self, name):
        if name.startswith("__"):
            raise AttributeError(name)
        return type(name, (), {})


class _Missing(importlib.abc.MetaPathFinder, importlib.abc.Loader):
    def find_spec(self, name, path, target=None):
        if name.startswith("schedule_forensics."):
            return importlib.machinery.ModuleSpec(name, self)

    def create_module(self, spec):
        return _Empty(spec.name)

    def exec_module(self, module):
        module.__path__ = []


sys.meta_path.append(_Missing())
from reports import page_space_population as pop
from schedule_forensics.reports import onepager as op
drop = set(getattr(op, "ADDED_2_4", ())) | set(getattr(op, "ADDED_2_5", ()))
drop |= set(getattr(op, "ADDED_2_8_ITEMS", ()))  # LODESTAR 2.8 (item 8), by name
drop |= set(getattr(op, "ADDED_2_9_SLIDE", ()))  # LODESTAR 2.9 (the lines), by name
unset = {*getattr(op, "ADDED_2_9_ITEMS", ()), *getattr(op, "ADDED_2_9_GHOST", ())}  # a split bar's
unset |= set(getattr(op, "ADDED_2_10_ITEMS", ()))  # LODESTAR 2.10 (the % complete), by name
drop |= set(sys.argv[2].split(",")) if len(sys.argv) > 2 else set()  # the slide keys left out
if hasattr(op, "DATE_RUNS"):
    op.DATE_RUNS = False
out = {"__file__": schedule_forensics.__file__}
for case in (*pop.timeline_cases(), *pop.compare_cases()):
    lay, _expect = pop.build(case)
    rows = getattr(op, "ADDED_2_10_SLIDE", ())  # LODESTAR 2.10, by name, where not set
    whole = dataclasses.asdict(lay).items()
    as_json = {k: v for k, v in whole if k not in drop and (k not in rows or v)}
    as_json["items"] = [
        {k: v for k, v in p.items() if k not in drop and (k not in unset or v)}
        for p in as_json["items"]
    ]
    lane_drop = getattr(op, "ADDED_2_8_1_LANES", ())  # LODESTAR 2.8.1, by name, where not set
    as_json["lanes"] = [
        {k: v for k, v in ln.items() if k not in lane_drop or v} for ln in as_json["lanes"]
    ]
    text = json.dumps(as_json, sort_keys=True, ensure_ascii=True, separators=(",", ":"))
    out[case.ident] = hashlib.sha256(text.encode("ascii")).hexdigest()
json.dump(out, sys.stdout)
"""


def _cases() -> list[Any]:
    from reports import page_space_population as pop

    return [*pop.timeline_cases(), *pop.compare_cases()]


def _layouts() -> Iterator[tuple[str, dict[str, Any]]]:
    from reports import page_space_population as pop

    for case in _cases():
        lay, _expect = pop.build(case)
        yield case.ident, dataclasses.asdict(lay)


@pytest.fixture(scope="module")
def switched_on() -> dict[str, dict[str, Any]]:
    assert op.DATE_RUNS is True
    return dict(_layouts())


@pytest.fixture(scope="module")
def switched_off(old_rules: Callable[..., Any]) -> dict[str, str]:
    """``{case: digest}`` of the population laid out with the switch OFF, the new keys stripped."""
    with old_rules() as patched:  # 2.2's order and packing too (LODESTAR 2.9 changed both)
        patched.setattr(op, "DATE_RUNS", False)
        return {ident: digest(strip_added(lay)) for ident, lay in _layouts()}


def test_switch_off_is_the_pinned_2_2_population(switched_off: dict[str, str]) -> None:
    assert len(switched_off) == 648
    assert list_digest(switched_off) == SWITCH_OFF_POPULATION_SHA256


def test_switch_off_is_the_pristine_checkout(switched_off: dict[str, str]) -> None:
    """THE comparison: every slide of the population, laid out here with the switch off and the
    new keys taken off, against the SAME population laid out by a pristine checkout's code in a
    process of its own. Set ``LODESTAR_PRISTINE_SRC`` to that checkout's ``src`` directory — e.g.
    ``git archive 78685917 src | tar -x -C <folder>`` (2.2.1's ``main``).

    E-17-F1 / E-18-F1 (WP-3): this test could not run any more — against 2.2.1's ``src`` the
    worker died on an ImportError (the population's helpers import three modules 2.2.1 lacks;
    red first, measured), and unset it skips. The worker now lays the population out with those
    three stood in by empty modules (they are used by no Excel case), and it PASSED on 2026-12-18
    against a ``git archive`` of 78685917: 648 slides, every digest equal, the list digest equal
    to :data:`SWITCH_OFF_POPULATION_SHA256` — so that pin is what 2.2.1's own code writes, not a
    figure this tree made of itself. It still SKIPS where no pristine ``src`` is given (CI)."""
    src = os.environ.get(PRISTINE_ENV)
    if not src:
        pytest.skip(
            f"{PRISTINE_ENV} is not set: no pristine checkout to compare with — the pinned "
            "digest of the same list (test_switch_off_is_the_pinned_2_2_population) holds it"
        )
    pristine = Path(src).resolve()
    assert (pristine / "schedule_forensics" / "reports" / "onepager.py").is_file(), pristine
    here = Path(op.__file__).resolve()
    assert pristine not in here.parents, "the pristine checkout would be compared with itself"
    env = {**os.environ, "PYTHONPATH": str(pristine), "PYTHONDONTWRITEBYTECODE": "1"}
    # LODESTAR 2.6 (lead ruling, build 1): the comparison leaves out each slide's CHANGE SUMMARY
    # boxes (``summaries``) on BOTH sides. 2.6 changed only the boxes' text, by design (the
    # operator's request of 2026-12-18, item 1: each task named once, its start before its
    # finish), so against 2.2.1 the 302 Compare slides whose boxes changed differ there and
    # nowhere else; everything else on every slide must still be 2.2's.
    left_out = ("summaries",)
    done = subprocess.run(
        [sys.executable, "-c", _WORKER, str(TESTS), ",".join(left_out)],
        capture_output=True,
        text=True,
        env=env,
        cwd=str(pristine.parent),
        check=False,
    )
    assert done.returncode == 0, done.stderr[-2000:]
    theirs = json.loads(done.stdout)
    ran = Path(theirs.pop("__file__")).resolve()
    assert pristine in ran.parents, f"the worker imported {ran}, not the pristine checkout"
    assert set(theirs) == set(switched_off)
    with pytest.MonkeyPatch.context() as patched:
        patched.setattr(op, "DATE_RUNS", False)
        ours = {
            ident: digest({k: v for k, v in strip_added(lay).items() if k not in left_out})
            for ident, lay in _layouts()
        }
    differ = sorted(ident for ident in theirs if theirs[ident] != ours[ident])
    assert not differ, f"{len(differ)} of {len(theirs)} slides differ from 2.2: {differ[:8]}"
    # was: assert list_digest(theirs) == SWITCH_OFF_POPULATION_SHA256 (that pin holds the boxes)
    assert list_digest(theirs) == SWITCH_OFF_NO_SUMMARIES_SHA256


def test_switch_on_no_date_run_breaks_the_ruling_anywhere(
    switched_on: dict[str, dict[str, Any]],
) -> None:
    found = [(ident, p) for ident, lay in switched_on.items() for p in date_run_problems(lay)]
    slides = sorted({ident for ident, _problem in found})
    assert not found, f"{len(found)} problem(s) on {len(slides)} slides: {found[:6]}"


#: What the population must HOLD for the proof above to say anything: at least this many of each.
#: LEAD NOTE (LODESTAR 2.9): four floors came down with the packing: with at most two bars on a row,
#: fewer dates and names have to stand inside a bar (found 788, 1,688 and 1,510 of the 800, 1,700
#: and 1,900 wanted), and 134 bars, not 150, are a ghost alone with its dates beside it.
AT_LEAST = {
    "bars with three runs": 12000,
    "start beside": 11000,
    "start inside": 750,
    "finish beside": 10000,
    "finish inside": 1600,
    "both inside": 190,
    "name inside": 1450,
    "name on rows of its own": 250,
    "name left": 2800,
    "complete with an inside date": 400,
    "ghost-only bar with runs": 125,
    "bar with runs beside its ghost": 1500,
    "tagged": 600,
    "under a data-date line": 600,
    "bars drawn as 2.2 drew them": 1000,
    # ruling 5: such a bar's one label beside it, and on a line of its own (never inside)
    "2.2's label beside its bar": 800,
    "2.2's label on a line of its own": 140,
    # a name beyond an outside date with another item's shape on its row: what the whose-name
    # rule (and the name's air) is about
    "a name beyond its date with a neighbour on its row": 1500,
}


def test_switch_on_the_population_really_exercises_every_branch(
    switched_on: dict[str, dict[str, Any]],
) -> None:
    count: dict[str, int] = defaultdict(int)
    for lay in switched_on.values():
        for p in lay["items"]:
            bar = p["x0"] is not None and not p["milestone"]
            ghost_only = p["x0"] is None and p.get("ghost_x0") is not None
            if not p["start_label"]:
                fallback = bar or (
                    ghost_only and not p["ghost_milestone"] and p["current_finish"] is None
                )
                count["bars drawn as 2.2 drew them"] += fallback
                if fallback and p.get("kind", "item") != "risk":
                    where = "on a line of its own" if p["lines"] else "beside its bar"
                    count[f"2.2's label {where}"] += not p["inside"]
                continue
            beside = not p["inside"] and not p["lines"]
            spans = [_span(p[f"{s}_x"], p[f"{s}_anchor"], p[f"{s}_w"]) for s in ("start", "finish")]
            today_x = lay["today_x"]
            count["bars with three runs"] += 1
            count["start inside" if p["start_inside"] else "start beside"] += 1
            count["finish inside" if p["finish_inside"] else "finish beside"] += 1
            count["both inside"] += p["start_inside"] and p["finish_inside"]
            count["name inside"] += bool(p["inside"])
            count["name on rows of its own"] += bool(p["lines"])
            count["name left"] += beside and p["label_anchor"] == "end"
            count["complete with an inside date"] += bool(
                p["done"] and (p["start_inside"] or p["finish_inside"])
            )
            count["ghost-only bar with runs"] += ghost_only
            count["bar with runs beside its ghost"] += bar and p.get("ghost_x0") is not None
            count["tagged"] += bool(p.get("badge"))
            count["under a data-date line"] += today_x is not None and any(
                a - 1.0 < today_x < b + 1.0 for a, b in spans
            )
            if beside:
                i = lay["items"].index(p)
                _near, other, _whom, beyond = name_whose(lay, i, om.HELVETICA)
                count["a name beyond its date with a neighbour on its row"] += bool(
                    beyond and other < math.inf
                )
    short = {k: (count[k], least) for k, least in AT_LEAST.items() if count[k] < least}
    assert not short, f"(found, wanted at least): {short}"


#: The D1 attack's F5 / P2-F1 witnesses: names that stood nearer ANOTHER item's shape than their
#: own date in a face narrower than the cell's (Arial in the Polaris² census, Helvetica in the
#: PDF) — ``(slide, its index in the population, the name)``. compare-084's was a hair from it.
F5_WITNESSES = [
    ("timeline", 238, "COMMUNICATIONS"),
    ("timeline", 251, "Mission Review Harness Fire MRR"),
    ("timeline", 282, "Procurement SRR"),
    ("compare", 253, "Subsystem Design Navigation"),
    ("compare", 84, "Structures Mechanism for Control"),
]


@pytest.mark.parametrize(
    ("kind", "index", "name"), F5_WITNESSES, ids=[f"{k}-{i:03d}" for k, i, _n in F5_WITNESSES]
)
def test_the_attacks_witnesses_now_stand_by_their_own_items(
    kind: str, index: int, name: str
) -> None:
    from reports import page_space_population as pop

    case = (pop.compare_cases() if kind == "compare" else pop.timeline_cases())[index]
    lay, _expect = pop.build(case)
    as_json = json.loads(json.dumps(dataclasses.asdict(lay)))
    (i,) = [j for j, p in enumerate(as_json["items"]) if p["name"] == name and p["start_label"]]
    p = as_json["items"][i]
    assert not p["inside"] and not p["lines"], "the witness's name stands beside its shape"
    for face in FACES:
        near, other, whom, beyond = name_whose(as_json, i, face)
        assert beyond, "the witness's name stands beyond its outside date"
        assert other >= near + 1.0 - 1e-6, (face, near, other, whom)
    assert date_run_problems(as_json) == []


# ── Python 3.10 (LODESTAR carries the two layout modules verbatim) ────────────────────────────

#: Run by the OTHER interpreter, which has nothing but the standard library: the two layout
#: modules of this tree, handed the pickled arguments of ``argv[1]``.
_REPLAY = r"""
import dataclasses, hashlib, json, pickle, sys
from schedule_forensics.reports import onepager as op
from schedule_forensics.reports import onepager_compare as oc
out = {"python": list(sys.version_info[:2]), "file": op.__file__}
with open(sys.argv[1], "rb") as fh:
    calls = pickle.load(fh)
for ident, kind, args, kwargs in calls:
    build = op.build_layout if kind == "timeline" else oc.build_compare_layout
    as_json = dataclasses.asdict(build(*args, **kwargs))
    text = json.dumps(as_json, sort_keys=True, ensure_ascii=True, separators=(",", ":"))
    out[ident] = hashlib.sha256(text.encode("ascii")).hexdigest()
json.dump(out, sys.stdout)
"""
PY310_ENV = "LODESTAR_PYTHON310"
_Call = tuple[str, str, tuple[Any, ...], dict[str, Any]]


def _recorder(real: Callable[..., Any], last: list[Any]) -> Callable[..., Any]:
    def call(*args: Any, **kwargs: Any) -> Any:
        last[:] = [(args, kwargs)]
        return real(*args, **kwargs)

    return call


def recorded_calls(idents: list[str]) -> list[_Call]:
    """The arguments the two PAGES hand the two layout functions for these cases — the last
    call of each (a Timeline page lays out twice: once to count its swimlanes)."""
    from reports import page_space_population as pop
    from schedule_forensics.web import onepager as page_timeline
    from schedule_forensics.web import onepager_compare as page_compare

    out: list[_Call] = []
    wanted = [c for c in _cases() if c.ident in idents]
    assert len(wanted) == len(idents)
    for case in wanted:
        last: list[Any] = []
        with pytest.MonkeyPatch.context() as patched:
            patched.setattr(page_timeline, "build_layout", _recorder(op.build_layout, last))
            patched.setattr(
                page_compare, "build_compare_layout", _recorder(oc.build_compare_layout, last)
            )
            pop.build(case)
        ((args, kwargs),) = last
        out.append((case.ident, case.kind, args, kwargs))
    return out


def test_python_3_10_lays_ten_slides_of_the_population_out_exactly_as_this_python(
    tmp_path: Path,
) -> None:
    exe = os.environ.get(PY310_ENV) or shutil.which("python3.10")
    if not exe:
        pytest.skip(f"no Python 3.10 here ({PY310_ENV} is not set and no python3.10 is on PATH)")
    cases = _cases()
    by_kind = [[c.ident for c in cases if c.kind == kind] for kind in ("timeline", "compare")]
    # five of each slide, across the profiles: the template, typical, dense, edge, capacity
    picked = [ids[i] for ids in by_kind for i in (0, 1, 5, 7, 17)]
    calls = recorded_calls(picked)
    assert [c[0] for c in calls] == picked
    (tmp_path / "calls.pkl").write_bytes(pickle.dumps(calls, protocol=4))
    src = Path(op.__file__).resolve().parents[2]
    env = {"PYTHONPATH": str(src), "PYTHONDONTWRITEBYTECODE": "1"}
    done = subprocess.run(
        [exe, "-c", _REPLAY, str(tmp_path / "calls.pkl")],
        capture_output=True,
        text=True,
        env=env,
        check=False,
    )
    assert done.returncode == 0, done.stderr[-2000:]
    theirs = json.loads(done.stdout)
    assert theirs.pop("python") == [3, 10], "the interpreter named is not a Python 3.10"
    assert Path(theirs.pop("file")).resolve() == Path(op.__file__).resolve()
    mine, dated = {}, 0
    for ident, kind, args, kwargs in calls:
        build = op.build_layout if kind == "timeline" else oc.build_compare_layout
        as_json = dataclasses.asdict(build(*args, **kwargs))
        mine[ident] = digest(as_json)
        dated += sum(1 for p in as_json["items"] if p["start_label"])
    assert len(mine) == 10 and theirs == mine
    assert dated >= 250, "the ten slides must really draw date runs"
