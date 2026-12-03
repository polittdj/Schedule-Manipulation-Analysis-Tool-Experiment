"""A bar's two date runs, rule by rule (LODESTAR 2.4, D1) — the page-space oracle's own twins.

The operator's ruling of 2026-12-01: "The task name can go either on the right or the left of
bar but the start day for a task should always be to the left and the finish to the right of
the bar, or inside the bar extents if necessary." A layout may therefore emit a bar's two dates
as RUNS of their own (eight fields an item, ``start_label`` ... ``finish_inside``) and its name
alone as the label; ``page_space_oracle.py`` holds those runs to twelve rules
(``DATE_FAULT_KINDS``). This module is the rules' proof, and it is written — like the oracle —
from the ruling and the build contract, by a hand that did not write the layout.

NO LAYOUT IS BUILT HERE. Every slide below is a dict typed by hand in the JSON a browser
receives, with its arithmetic beside it (10-pt labels; a digit is 0.600 em in IBM Plex Sans 400
and a slash 0.383, so ``6/1/27`` is 31.66 pt, ``6/27/27`` 37.66 and ``10/20/27`` 43.66). One
slide the oracle passes (:func:`dated` — and :func:`timeline`, the same in a Timeline's keys),
then one break at a time, each named by its class: a rule that has never been seen red has
proven nothing. What judging the LAYOUT's own slides says is another module's business
(``test_onepager_page_space.py`` runs every class of the oracle over the seeded population).

RED FIRST, twice over (the commands and the counts are in the stage's notes): this module was
run against the oracle as it stood in LODESTAR 2.2.1 — which has none of these rules — and
failed test by test, not at import (that is why the classes are typed out in
:data:`DATE_KINDS` rather than read off the oracle); and each rule was then broken on its own in
a scratch copy of the new oracle, and the twin that names it went red.
"""

from __future__ import annotations

import copy
from collections import Counter
from collections.abc import Callable
from types import SimpleNamespace
from typing import Any

import pytest

from reports import page_space_oracle as oracle
from reports.page_space_oracle import Expect, advisories, by_kind, faults

#: The en dash of a 2.2 label — ``Name (start, en dash, finish)`` — and its middle dot.
DASH, DOT = chr(0x2013), chr(0xB7)

#: The twelve classes a date run is held to. Typed here, not read off the oracle: against an
#: oracle that lacks them this module must fail TEST BY TEST, on an assertion.
DATE_KINDS = (
    "date_run_without_bar",
    "date_runs_not_both",
    "date_run_wrong_date",
    "dates_not_once",
    "date_run_not_beside_bar",
    "date_run_outside_bar",
    "date_runs_too_close",
    "date_run_outside_chart",
    "date_run_on_text",
    "date_run_on_glyph",
    "date_run_by_ghost",
    "date_run_nearer_other_shape",
)
#: The eight fields at the defaults that draw nothing (the contract's own).
NO_RUNS: dict[str, Any] = {
    "start_label": "",
    "start_x": None,
    "start_anchor": "",
    "start_inside": False,
    "finish_label": "",
    "finish_x": None,
    "finish_anchor": "",
    "finish_inside": False,
}


def _item(**over: Any) -> dict[str, Any]:
    """One placed item of a COMPARE layout, every key a browser receives."""
    base: dict[str, Any] = {
        "name": "",
        "lane": 0,
        "row": 0,
        "status": "unchanged",
        "milestone": False,
        "x0": None,
        "x1": None,
        "ghost_milestone": None,
        "ghost_x0": None,
        "ghost_x1": None,
        "arrow_x0": None,
        "arrow_x1": None,
        "arrow_y": 0.0,
        "y": 0.0,
        "label": "",
        "delta": "",
        "badge": "",
        "label_x": 0.0,
        "label_anchor": "start",
        "label_w": 400.0,
        "badge_x": 0.0,
        "badge_w": 0.0,
        "inside": False,
        "prior_start": None,
        "prior_finish": None,
        "current_start": None,
        "current_finish": None,
        "done": False,
        "done_x": None,
        "done_r": 5.5,
        "ms": 0.0,
        "ghost_ms": 0.0,
        "kind": "item",
        "prob": "",
        "impact": "",
        "lines": [],
        "label_y": None,
        **NO_RUNS,
    }
    return {**base, **over}


def dated() -> dict[str, Any]:
    """A Compare slide laid out by hand, its bars' dates set as RUNS: seven items on six rows,
    24-pt bars and 10-pt labels in a chart x 112..821 — and nothing touching anything.

    Every run is centred on its item's row: at 10 pt its baseline is y + 3.5 and its ink box
    y - 4.5 .. y + 5.5 (0.8 em above the baseline, 0.2 below)."""
    items = [
        # 0 — a bar x 300..400 with BOTH RUNS OUTSIDE and its name after the finish.
        #   start  "6/1/27"  31.66 wide, END-anchored 5 pt left of 300:  263.34 .. 295
        #   finish "6/27/27" 37.66 wide, START-anchored 5 pt right of 400:  405 .. 442.66
        #   name   "Boots 1" 34.47 wide, 3 pt after the finish run:  445.66 .. 480.13
        _item(
            name="Boots 1",
            x0=300.0,
            x1=400.0,
            y=110.0,
            label="Boots 1",
            label_x=445.66,
            prior_start="2027-06-01",
            prior_finish="2027-06-27",
            current_start="2027-06-01",
            current_finish="2027-06-27",
            start_label="6/1/27",
            start_x=295.0,
            start_anchor="end",
            start_inside=False,
            finish_label="6/27/27",
            finish_x=405.0,
            finish_anchor="start",
            finish_inside=False,
        ),
        # 1 — a milestone: a diamond 590..610 and ONE string, as it always was (flag G1).
        #   "CDR (9/25/27)" 66.04 wide from 614
        _item(
            name="CDR",
            milestone=True,
            x0=600.0,
            x1=600.0,
            y=170.0,
            ms=20.0,
            label="CDR (9/25/27)",
            label_x=614.0,
            prior_start="2027-09-25",
            prior_finish="2027-09-25",
            current_start="2027-09-25",
            current_finish="2027-09-25",
        ),
        # 2 — a bar x 150..700 with BOTH RUNS INSIDE and its name inside, between them.
        #   start  "1/15/27"  37.66 wide, START-anchored 2 pt inside 150:  152 .. 189.66
        #   finish "10/20/27" 43.66 wide, END-anchored 2 pt inside 700:  654.34 .. 698
        #   name   "Long haul" 43.35 wide, 4 pt after the start run:  193.66 .. 237.01
        _item(
            name="Long haul",
            row=2,
            x0=150.0,
            x1=700.0,
            y=230.0,
            label="Long haul",
            label_x=193.66,
            inside=True,
            prior_start="2027-01-15",
            prior_finish="2027-10-20",
            current_start="2027-01-15",
            current_finish="2027-10-20",
            start_label="1/15/27",
            start_x=152.0,
            start_anchor="start",
            start_inside=True,
            finish_label="10/20/27",
            finish_x=698.0,
            finish_anchor="end",
            finish_inside=True,
        ),
        # 3 — a SLIPPED bar x 300..480; its PRIOR ghost x 150..250; the move's connector from
        #   250 to 480, 18 pt above the row's centre line (a 0.9-pt stroke: y 311.55 .. 312.45).
        #   start  "12/1/26" 37.66 wide, END-anchored at 295:  257.34 .. 295 — 5 pt from its
        #          bar, 7.34 pt from its ghost, its ink (y 325.5 .. 335.5) under the connector
        #   finish "4/30/27" 37.66 wide, START-anchored at 485:  485 .. 522.66
        #   the check (r 5.5) 3 pt after the finish run:  525.66 .. 536.66, centre 531.16
        #   name   "MET Testing" 55.08 wide, 1.5 pt after the check:  538.16 .. 593.24
        _item(
            name="MET Testing",
            lane=1,
            status="slipped",
            x0=300.0,
            x1=480.0,
            ghost_milestone=False,
            ghost_x0=150.0,
            ghost_x1=250.0,
            arrow_x0=250.0,
            arrow_x1=480.0,
            arrow_y=312.0,
            y=330.0,
            label="MET Testing",
            label_x=538.16,
            done=True,
            done_x=531.16,
            prior_start="2026-10-01",
            prior_finish="2027-03-01",
            current_start="2026-12-01",
            current_finish="2027-04-30",
            start_label="12/1/26",
            start_x=295.0,
            start_anchor="end",
            start_inside=False,
            finish_label="4/30/27",
            finish_x=485.0,
            finish_anchor="start",
            finish_inside=False,
        ),
        # 4 — a REMOVED milestone: its ghost diamond 290..310, one string and its tag.
        #   "Crew Readiness Review (2/1/27)" 147.41 wide from 314; the tag's text 471.6 .. 516.4
        _item(
            name="Crew Readiness Review",
            lane=1,
            row=2,
            status="removed",
            milestone=True,
            ghost_milestone=True,
            ghost_x0=300.0,
            ghost_x1=300.0,
            ghost_ms=20.0,
            y=450.0,
            label="Crew Readiness Review (2/1/27)",
            label_x=314.0,
            badge="REMOVED",
            badge_x=470.0,
            badge_w=50.0,
            prior_start="2027-02-01",
            prior_finish="2027-02-01",
        ),
        # 5 — a REMOVED bar: where it WAS, x 200..320, is all the slide draws of it — that
        #   ghost is its bar, and its runs read the PRIOR dates.
        #   start  "3/1/27"  31.66 wide, END-anchored at 195:  163.34 .. 195
        #   finish "5/15/27" 37.66 wide, START-anchored at 325:  325 .. 362.66
        #   name   "Old rig" 29.41 wide from 365.66:  .. 395.07; the tag's text 398.67 .. 443.47
        _item(
            name="Old rig",
            lane=1,
            row=1,
            status="removed",
            ghost_milestone=False,
            ghost_x0=200.0,
            ghost_x1=320.0,
            y=390.0,
            label="Old rig",
            label_x=365.66,
            badge="REMOVED",
            badge_x=397.07,
            badge_w=50.0,
            prior_start="2027-03-01",
            prior_finish="2027-05-15",
            start_label="3/1/27",
            start_x=195.0,
            start_anchor="end",
            start_inside=False,
            finish_label="5/15/27",
            finish_x=325.0,
            finish_anchor="start",
            finish_inside=False,
        ),
        # 6 — a bar with NO room for a date: 3 pt wide at the chart's left edge (113 - 5 - 31.66
        #   is left of the chart, and 3 pt hold nothing). It is drawn as it always was (flag
        #   G2): one string, both dates, 126.73 wide from 119:  .. 245.73
        _item(
            name="Short hop",
            row=1,
            x0=113.0,
            x1=116.0,
            y=170.0,
            label=f"Short hop (1/2/27 {DASH} 1/3/27)",
            label_x=119.0,
            prior_start="2027-01-02",
            prior_finish="2027-01-03",
            current_start="2027-01-02",
            current_finish="2027-01-03",
        ),
    ]
    return {
        "w": 960.0,
        "h": 540.0,
        "title": "Program review",
        "subtitle": "Prior a.xlsx to current b.xlsx, prepared 2026-11-30",
        "title_y": 24.0,
        "sub_y": 35.0,
        "x0": 112.0,
        "x1": 821.0,
        "year_y0": 48.0,
        "year_y1": 60.0,
        "mon_y1": 72.0,
        "lanes_y0": 75.0,
        "lanes_y1": 495.0,
        "lane_col_x0": 14.0,
        "lane_col_x1": 108.0,
        "summary_x0": 826.0,
        "summary_x1": 944.0,
        "row_h": 60.0,
        "bar_h": 24.0,
        "ms": 20.0,
        "label_pt": 10.0,
        "month_pt": 6.5,
        "arrow_head": 1.8,
        "lanes": [
            {
                "name": "Flight Manifests",
                "lines": ["Flight", "Manifests"],
                "name_pt": 10.0,
                "index": 0,
                "y0": 75.0,
                "y1": 280.0,
            },
            {
                "name": "Crew Life",
                "lines": ["Crew Life"],
                "name_pt": 10.0,
                "index": 1,
                "y0": 282.0,
                "y1": 495.0,
            },
        ],
        "items": items,
        "summaries": [
            {"lane": 0, "x0": 826.0, "x1": 944.0, "y0": 75.0, "y1": 280.0, "pt": 6.0}
            | {"lines": ["unchanged 4"]},
            {"lane": 1, "x0": 826.0, "x1": 944.0, "y0": 282.0, "y1": 495.0, "pt": 6.0}
            | {"lines": ["slipped 1, removed 2", "MET Testing: finish +60 cal d"]},
        ],
        "months": [
            {"x": 112.0, "label": "Jan", "label_x": 140.0},
            {"x": 170.0, "label": "Feb", "label_x": 198.0},
        ],
        "years": [{"x0": 112.0, "x1": 821.0, "label": "2027", "shade": 0}],
        "today_iso": "2026-11-30",
        "today_x": 760.0,
        "today_label": "DATA DATE 11/30/26",
        "today_label_x": 763.0,
        "today_label_y": 500.5,
        "today_label_anchor": "start",
        "legend": [
            {"kind": "activity", "label": "Current (solid)", "x": 108.0, "y": 513.0, "w": 80.0},
            {"kind": "lane", "label": "Flight Manifests", "x": 190.0, "y": 513.0, "w": 80.0},
            {"kind": "lane", "label": "Crew Life", "x": 272.0, "y": 513.0, "w": 60.0},
        ],
        "legend_y0": 504.0,
        "legend_pt": 6.5,
        "links": [],
    }


EXPECT = Expect(
    lanes=("Flight Manifests", "Crew Life"),
    items=(
        ("Flight Manifests", "Boots 1"),
        ("Flight Manifests", "CDR"),
        ("Flight Manifests", "Long haul"),
        ("Crew Life", "MET Testing"),
        ("Crew Life", "Crew Readiness Review"),
        ("Crew Life", "Old rig"),
        ("Flight Manifests", "Short hop"),
    ),
    title="Program review",
)


def kinds(layout: Any, **kw: Any) -> set[str]:
    return {f.kind for f in faults(layout, **kw)}


def named(layout: Any, kind: str, **kw: Any) -> list[str]:
    """The details of every fault of ``kind``, each led by the item it was raised on."""
    return [f"{f.where}: {f.detail}" for f in faults(layout, **kw) if f.kind == kind]


# ── the breaks, as moves on that slide ────────────────────────────────────────────────────────


def _shift_boots(lay: dict[str, Any], dx: float) -> dict[str, Any]:
    """Item 0 moved ``dx`` along its row, WHOLE: its bar, both runs and its name."""
    it = lay["items"][0]
    it.update(x0=300.0 + dx, x1=400.0 + dx, label_x=445.66 + dx)
    it.update(start_x=295.0 + dx, finish_x=405.0 + dx)
    return lay


def _cdr_at(lay: dict[str, Any], x: float, y: float, **label: Any) -> dict[str, Any]:
    """The CDR's 20-pt diamond centred at ``(x, y)``, its label as ``label`` says."""
    lay["items"][1].update(x0=x, x1=x, y=y, **label)
    return lay


def _narrow_haul(lay: dict[str, Any], x1: float, *, finish_inside: bool) -> dict[str, Any]:
    """Item 2's bar cut to x 150..``x1``. Its start run stays inside at 152 .. 189.66; its
    finish run is INSIDE the new end (end-anchored ``x1 - 2``) or OUTSIDE it (start-anchored
    ``x1 + 5``); and its name leaves the bar for the row's end, 3 pt after what is there."""
    it = lay["items"][2]
    if finish_inside:
        it.update(finish_x=x1 - 2.0, finish_anchor="end", finish_inside=True, label_x=x1 + 3.0)
    else:
        it.update(finish_x=x1 + 5.0, finish_anchor="start", finish_inside=False)
        it.update(label_x=x1 + 5.0 + 43.66 + 3.0)
    it.update(x1=x1, inside=False)
    return lay


def _red_without_bar() -> dict[str, Any]:
    lay = dated()  # the CDR's diamond is 590..610: a run END-anchored 5 pt left of it
    lay["items"][1].update(start_label="9/25/27", start_x=585.0, start_anchor="end")
    return lay


def _red_not_both() -> dict[str, Any]:
    lay = dated()
    lay["items"][0].update(finish_label="", finish_x=None, finish_anchor="")
    return lay


def _red_wrong_date() -> dict[str, Any]:
    lay = dated()
    lay["items"][0]["start_label"] = "6/2/27"  # the item starts 2027-06-01; as wide as 6/1/27
    return lay


def _red_not_once() -> dict[str, Any]:
    lay = dated()  # 123.45 wide from 445.66: nothing else on that row
    lay["items"][0]["label"] = f"Boots 1 (6/1/27 {DASH} 6/27/27)"
    return lay


def _red_not_beside() -> dict[str, Any]:
    lay = dated()
    lay["items"][0]["start_x"] = 296.0  # 4 pt from the bar's start edge at 300
    return lay


def _red_outside_bar() -> dict[str, Any]:
    lay = dated()
    lay["items"][2]["start_x"] = 153.0  # 3 pt inside the bar's left end at 150
    return lay


def _red_too_close() -> dict[str, Any]:
    # the bar x 150..237.32: start 152 .. 189.66, finish END-anchored 235.32 so 191.66 ..
    # 235.32 — the two 2.00 pt apart; the name after the bar, 240.32 .. 283.67
    return _narrow_haul(dated(), 237.32, finish_inside=True)


def _red_outside_chart() -> dict[str, Any]:
    # the bar from 147.5: its start run ends 142.5 and begins 110.84, 1.16 pt left of the chart
    # (x 112) — more than the 1 pt of overhang a label has always been placed with
    return _shift_boots(dated(), -152.5)


def _red_on_text() -> dict[str, Any]:
    # the CDR on Boots 1's row, its diamond 190..210 and its label 214 .. 280.04: over the
    # start run (263.34 .. 295) by 16.7 pt, 19.96 pt short of Boots 1's bar
    return _cdr_at(dated(), 200.0, 110.0, label_x=214.0)


def _red_on_glyph() -> dict[str, Any]:
    # the CDR's diamond 275..295 ON the start run; its label on a row of its own under it
    # (from x 250, its ink y 127.5 .. 137.5: 5.5 pt under the row's 24-pt bars)
    return _cdr_at(dated(), 285.0, 110.0, lines=["CDR (9/25/27)"], label_x=250.0, label_y=132.0)


def _red_by_ghost() -> dict[str, Any]:
    lay = dated()  # the ghost now ends 270: the start run (from 257.34) lies across it
    lay["items"][3].update(ghost_x1=270.0, arrow_x0=270.0)
    return lay


def _red_nearer_other() -> dict[str, Any]:
    # the CDR's diamond 239.34..259.34, 4 pt before Boots 1's start run (which is 5 pt from
    # its own bar); its label END-anchored 3 pt left of it, 170.3 .. 236.34
    return _cdr_at(dated(), 249.34, 110.0, label_x=236.34, label_anchor="end")


#: One break per class: a slide on which the oracle must raise THAT class and no other.
RED: dict[str, Callable[[], dict[str, Any]]] = {
    "date_run_without_bar": _red_without_bar,
    "date_runs_not_both": _red_not_both,
    "date_run_wrong_date": _red_wrong_date,
    "dates_not_once": _red_not_once,
    "date_run_not_beside_bar": _red_not_beside,
    "date_run_outside_bar": _red_outside_bar,
    "date_runs_too_close": _red_too_close,
    "date_run_outside_chart": _red_outside_chart,
    "date_run_on_text": _red_on_text,
    "date_run_on_glyph": _red_on_glyph,
    "date_run_by_ghost": _red_by_ghost,
    "date_run_nearer_other_shape": _red_nearer_other,
}


# ── the clean slide, and the census of the rules ──────────────────────────────────────────────


def test_the_hand_built_slide_with_date_runs_is_clean() -> None:
    assert faults(dated(), expect=EXPECT) == []
    assert advisories(dated()) == []
    # ... and not by being empty, nor by the runs going unseen: four bars carry two runs each
    sc = oracle.scene(dated())
    assert Counter(t.role for t in sc.texts) == {
        "title": 1,
        "subtitle": 1,
        "year": 1,
        "month": 2,
        "summary-head": 1,
        "lane-name": 3,
        "summary": 3,
        "label": 7,
        "badge": 2,
        "start-date": 4,
        "finish-date": 4,
        "caption": 1,
        "legend": 3,
    }
    assert Counter(g.kind for g in sc.glyphs) == {
        "bar": 4,
        "diamond": 1,
        "ghost": 3,
        "connector": 2,
        "check": 1,
        "legend": 3,
        "marker": 1,
        "rule": 1,
    }
    assert sc.chart == (112.0, 821.0)
    # whose bar, and which dates: the current bar's, a REMOVED row's ghost, or none at all
    assert [(d.what, d.bar, d.start, d.finish, len(d.runs)) for d in sc.dated] == [
        ("bar", (300.0, 400.0), "6/1/27", "6/27/27", 2),
        ("a milestone", None, None, None, 0),
        ("bar", (150.0, 700.0), "1/15/27", "10/20/27", 2),
        ("bar", (300.0, 480.0), "12/1/26", "4/30/27", 2),
        ("a milestone", None, None, None, 0),
        ("ghost bar", (200.0, 320.0), "3/1/27", "5/15/27", 2),
        ("bar", (113.0, 116.0), "1/2/27", "1/3/27", 0),
    ]


@pytest.mark.parametrize("kind", DATE_KINDS)
def test_mutation_each_date_rule_is_named_by_its_own_class_and_no_other(kind: str) -> None:
    """ONE break a class, and the oracle answers with that class alone — on a slide that was
    clean a line above (so the break is the break)."""
    assert faults(dated(), expect=EXPECT) == []
    found = faults(RED[kind]())
    assert {f.kind for f in found} == {kind}, [str(f) for f in found]


def test_every_date_rule_the_oracle_holds_has_a_red_twin_here() -> None:
    """The census: a class added to the oracle without a break in :data:`RED` fails here, by
    name — a rule that has never been seen red is not delivered."""
    assert set(RED) == set(DATE_KINDS) and len(DATE_KINDS) == 12
    assert getattr(oracle, "DATE_FAULT_KINDS", ()) == DATE_KINDS
    assert set(DATE_KINDS) <= set(oracle.FAULT_KINDS)
    assert "date_run_near_other_shape" in oracle.ADVISORY_KINDS
    assert not set(oracle.FAULT_KINDS) & set(oracle.ADVISORY_KINDS)
    # no class is raised that is not registered (every break above, and the clean slide)
    raised = {f.kind for make in RED.values() for f in faults(make())}
    assert raised == set(DATE_KINDS)


def test_a_date_run_is_a_text_of_its_item_boxed_on_the_items_own_row() -> None:
    """Its box is its advance wide in LODESTAR's face and one em tall about a baseline 0.35 em
    under the ROW's centre line; its role and ordinal are what a painter's class is matched by."""
    boxes = {(t.role, t.n): t for t in oracle.text_boxes(dated())}
    start = boxes[("start-date", 0)]  # "6/1/27" END-anchored at 295, on the row y 110
    assert (start.text, start.owner) == ("6/1/27", "item:0")
    assert (start.x0, start.x1) == pytest.approx((295.0 - 31.66, 295.0))
    assert (start.y0, start.y1) == pytest.approx((110.0 + 3.5 - 8.0, 110.0 + 3.5 + 2.0))
    assert (start.pt, start.face) == (10.0, oracle.om.SANS_400)
    finish = boxes[("finish-date", 1)]  # "10/20/27" END-anchored at 698, inside item 2's bar
    assert (finish.x0, finish.x1) == pytest.approx((698.0 - 43.66, 698.0))
    assert finish.owner == "item:2"
    # the ordinals are the items' order: a milestone and a bar drawn the old way take none
    runs = [(t.role, t.n, t.owner) for t in oracle.text_boxes(dated()) if t.role.endswith("date")]
    assert runs == [
        ("start-date", 0, "item:0"),
        ("finish-date", 0, "item:0"),
        ("start-date", 1, "item:2"),
        ("finish-date", 1, "item:2"),
        ("start-date", 2, "item:3"),
        ("finish-date", 2, "item:3"),
        ("start-date", 3, "item:5"),
        ("finish-date", 3, "item:5"),
    ]
    assert oracle.DATE_ROLES == ("start-date", "finish-date")
    # a run stays on its SHAPE's row when the name goes to rows of its own under the bar
    lay = dated()
    lay["items"][0].update(lines=["Boots 1"], label_x=300.0, label_y=132.0)
    low = {(t.role, t.n): t for t in oracle.text_boxes(lay)}
    assert low[("label", 0)].y0 == pytest.approx(132.0 - 4.5)
    assert low[("start-date", 0)].y0 == pytest.approx(110.0 - 4.5)
    assert faults(lay) == []
    # the item's own size is the run's too
    lay["items"][0]["label_pt"] = 8.0
    small = {(t.role, t.n): t for t in oracle.text_boxes(lay)}[("start-date", 0)]
    assert (small.pt, small.x1 - small.x0) == pytest.approx((8.0, 3.166 * 8.0))


# ── whose bar; all or nothing; the item's own date; written once ──────────────────────────────


def test_mutation_a_run_on_an_item_with_no_bar_of_its_own_is_named() -> None:
    """Flag G1: the runs are a BAR's. A milestone keeps its one string."""
    (found,) = named(_red_without_bar(), "date_run_without_bar")
    assert found == "item:1: 'CDR' is a milestone and carries the start-date run '9/25/27'"
    # a risk's triangle is no bar either
    lay = _red_without_bar()
    lay["items"][1].update(kind="risk", label=f"RISK {DOT} CDR (9/25/27)")
    (found,) = named(lay, "date_run_without_bar")
    assert "'CDR' is a risk" in found and kinds(lay) == {"date_run_without_bar"}
    # nor is a REMOVED milestone's ghost diamond (290..310, on the row y 450)
    lay = dated()
    lay["items"][4].update(start_label="2/1/27", start_x=285.0, start_anchor="end")
    assert kinds(lay) == {"date_run_without_bar"}
    assert "'Crew Readiness Review' is a milestone" in named(lay, "date_run_without_bar")[0]
    # a REMOVED bar's ghost IS its bar (item 5 of the clean slide: runs, and no fault) ...
    assert oracle.scene(dated()).dated[5].what == "ghost bar"
    # ... but a ghost is NOT the bar of a row that still has current dates: under a date window
    # its current side lies beyond the edge, and the dates it states are not the ghost's
    lay = dated()
    lay["items"][5].update(current_start="2027-09-01", current_finish="2027-11-15")
    assert kinds(lay) == {"date_run_without_bar"}
    said = named(lay, "date_run_without_bar")
    assert len(said) == 2 and "is a row whose current side is not on the slide" in said[0]


def test_mutation_a_row_beyond_a_date_windows_edge_carries_no_run() -> None:
    """Under a date window a row whose current side lies beyond the edge is drawn as its ghost
    and a connector to that edge. It has no bar on the slide: it is drawn the old way."""

    def beyond(**runs: Any) -> dict[str, Any]:
        lay = dated()  # MET Testing: no current shape, the connector from its ghost to x 821
        lay["items"][3].update(x0=None, x1=None, arrow_x1=821.0, done=False, done_x=None)
        # the old label, END-anchored 3 pt short of the edge: 150.06 wide, 667.94 .. 818
        lay["items"][3].update(label=f"MET Testing (12/1/26 {DASH} 4/30/27)", label_x=818.0)
        lay["items"][3].update(label_anchor="end", **{**NO_RUNS, **runs})
        lay["today_x"], lay["today_label_x"] = 605.0, 608.0  # the line at 760 would cross it
        return lay

    assert faults(beyond()) == [] and advisories(beyond()) == []
    lay = beyond(  # ... and with runs beside the ghost it left (x 150..250)
        start_label="12/1/26",
        start_x=145.0,
        start_anchor="end",
        finish_label="4/30/27",
        finish_x=255.0,
        finish_anchor="start",
    )
    assert kinds(lay) == {"date_run_without_bar"}
    assert len(named(lay, "date_run_without_bar")) == 2
    # ... whether or not the item carries its dates: the CONNECTOR says its current side lies
    # beyond that ghost, so the ghost is not its bar (a row with no dates at all is not REMOVED)
    for key in ("prior_start", "prior_finish", "current_start", "current_finish"):
        del lay["items"][3][key]
    assert kinds(lay) == {"date_run_without_bar"}


def test_mutation_a_bar_with_one_run_only_is_named() -> None:
    """Flag G2's fallback is ALL OR NOTHING: both dates beside the bar, or the old label."""
    (found,) = named(_red_not_both(), "date_runs_not_both")
    assert found == "item:0: 'Boots 1' carries its start-date run '6/1/27', no finish-date"
    lay = dated()
    lay["items"][2].update(start_label="", start_x=None, start_anchor="", start_inside=False)
    (found,) = named(lay, "date_runs_not_both")
    assert "its finish-date run '10/20/27', no start-date" in found
    assert kinds(lay) == {"date_runs_not_both"}
    # a REMOVED bar is held to it too
    lay = dated()
    lay["items"][5].update(finish_label="", finish_x=None, finish_anchor="")
    assert kinds(lay) == {"date_runs_not_both"}


def test_mutation_a_run_that_is_not_its_items_own_date_is_named() -> None:
    (found,) = named(_red_wrong_date(), "date_run_wrong_date")
    assert found == "item:0: 'Boots 1': its start-date run reads '6/2/27', not '6/1/27'"
    # m/d/yy exactly: not padded, not a four-digit year (each is 43.66 wide, ending at 295)
    for text in ("06/01/27", "6/1/2027", "1 Jun 27"):
        lay = dated()
        lay["items"][0]["start_label"] = text
        assert kinds(lay) == {"date_run_wrong_date"}, text
    # the two swapped: each is the other's date
    lay = dated()
    lay["items"][0].update(start_label="6/27/27", finish_label="6/1/27")
    assert len(named(lay, "date_run_wrong_date")) == 2 and kinds(lay) == {"date_run_wrong_date"}
    # on a Compare row the dates are the CURRENT ones — never the ghost's (10/1/26 .. 3/1/27)
    lay = dated()
    lay["items"][3]["start_label"] = "10/1/26"
    (found,) = named(lay, "date_run_wrong_date")
    assert "reads '10/1/26', not '12/1/26'" in found and kinds(lay) == {"date_run_wrong_date"}
    # ... and a REMOVED row's are the PRIOR ones, the only dates it has
    lay = dated()
    lay["items"][5]["finish_label"] = "5/16/27"
    assert named(lay, "date_run_wrong_date") == [
        "item:5: 'Old rig': its finish-date run reads '5/16/27', not '5/15/27'"
    ]
    # a run on an item that carries no date cannot be held to one: named, never waved through
    lay = dated()
    lay["items"][0]["current_start"] = None
    (found,) = named(lay, "date_run_wrong_date")
    assert "reads '6/1/27', the item carries no date to hold it to" in found
    lay["items"][0]["current_start"] = "not a date"
    assert kinds(lay) == {"date_run_wrong_date"}


def test_mutation_dates_written_twice_or_not_at_all_are_named() -> None:
    """The dates are written exactly ONCE: beside the bar, or in the label."""
    (found,) = named(_red_not_once(), "dates_not_once")
    assert "still carries 6/1/27, 6/27/27 beside its date runs" in found
    lay = dated()
    lay["items"][0]["label"] = "Boots 1 (6/27/27)"  # the finish alone, a second time
    (found,) = named(lay, "dates_not_once")
    assert "still carries 6/27/27 beside" in found and kinds(lay) == {"dates_not_once"}
    # a date the OPERATOR typed into the task's name is the name, not a second date
    lay = dated()
    lay["items"][0].update(name="Boots 1 (6/1/27)", label="Boots 1 (6/1/27)")
    assert faults(lay) == []
    # WITHOUT runs a bar keeps the old label, and that label carries both dates
    lay = dated()
    lay["items"][6]["label"] = "Short hop"
    (found,) = named(lay, "dates_not_once")
    assert found.startswith("item:6: a bar with no date runs, and 'Short hop' does not end")
    assert f"'(1/2/27 {DASH} 1/3/27)'" in found and kinds(lay) == {"dates_not_once"}
    for label in ("Short hop (1/3/27)", "Short hop (1/2/27 - 1/3/27)", "Short hop (1/2/27)"):
        lay["items"][6]["label"] = label  # one date, a hyphen for the en dash, the other date
        assert kinds(lay) == {"dates_not_once"}, label
    # a REMOVED bar drawn the old way states its PRIOR dates (118.39 wide from 323: .. 441.39)
    lay = dated()
    lay["items"][5].update(**NO_RUNS, label_x=323.0, badge_x=443.39)
    lay["items"][5]["label"] = f"Old rig (3/1/27 {DASH} 5/15/27)"
    assert faults(lay) == []
    lay["items"][5]["label"] = f"Old rig (3/1/27 {DASH} 5/16/27)"
    assert kinds(lay) == {"dates_not_once"}
    # a bar whose two dates are ONE day (a one-day task drawn as a bar) may write that day once
    # in its old label, or twice about the dash — and never not at all
    lay = dated()
    lay["items"][6].update(current_start="2027-01-03", prior_start="2027-01-03")
    one_day = (
        ("Short hop (1/3/27)", True),
        (f"Short hop (1/3/27 {DASH} 1/3/27)", True),
        ("Short hop", False),
    )
    for label, clean in one_day:
        lay["items"][6]["label"] = label
        assert (faults(lay) == []) is clean, label
    # a milestone's one string is no business of this rule, whatever it reads
    lay = dated()
    lay["items"][1]["label"] = "CDR"
    assert faults(lay) == []


# ── where a run stands ────────────────────────────────────────────────────────────────────────


def test_mutation_an_outside_run_not_beside_its_bar_at_the_gap_is_named() -> None:
    """END-anchored 5 pt left of the bar's start edge; START-anchored 5 pt right of its end."""
    (found,) = named(_red_not_beside(), "date_run_not_beside_bar")
    assert found.startswith("item:0: start-date:0 '6/1/27' x 264.3..296.0")
    assert found.endswith("its bar x 300.0..400.0: 4.00 pt left of it, not 5")
    # the tolerance is a tenth of a point, either way
    for x, clean in ((294.95, True), (295.05, True), (294.8, False), (295.2, False)):
        lay = dated()
        lay["items"][0]["start_x"] = x
        assert (faults(lay) == []) is clean, x
    # the finish mirrors it
    lay = dated()
    lay["items"][0]["finish_x"] = 404.0
    (found,) = named(lay, "date_run_not_beside_bar")
    assert "4.00 pt right of it, not 5" in found and kinds(lay) == {"date_run_not_beside_bar"}
    # the ANCHOR is part of the rule. The same ink in this face, START-anchored: a narrower
    # face (the PDF's Helvetica sets it 27.8 wide) would leave it 8.9 pt from the bar
    lay = dated()
    lay["items"][0].update(start_x=263.34, start_anchor="start")
    (found,) = named(lay, "date_run_not_beside_bar")
    assert found.endswith("its bar x 300.0..400.0: anchored 'start', not 'end'")
    lay = dated()
    lay["items"][0].update(finish_x=442.66, finish_anchor="end")
    assert named(lay, "date_run_not_beside_bar")[0].endswith("anchored 'end', not 'start'")
    # a run with no x at all is painted nowhere a layout decided
    lay = dated()
    lay["items"][0]["start_x"] = None
    assert named(lay, "date_run_not_beside_bar") == [
        "item:0: the start-date run '6/1/27' of 'Boots 1' has no x"
    ]
    # a REMOVED row's runs stand beside its GHOST bar (x 200..320)
    lay = dated()
    lay["items"][5]["start_x"] = 190.0
    (found,) = named(lay, "date_run_not_beside_bar")
    assert found.endswith("its ghost bar x 200.0..320.0: 10.00 pt left of it, not 5")
    # ... and 10 pt INTO it is the same class and no other: that ghost is the row's bar, not
    # a PRIOR ghost its dates must keep away from
    lay = dated()
    lay["items"][5]["start_x"] = 210.0
    assert kinds(lay) == {"date_run_not_beside_bar"}
    # ... and on the wrong side of the bar is not beside it
    lay = dated()
    lay["items"][5].update(start_x=362.66 + 5.0 + 31.66)  # after its own finish run
    assert "date_run_not_beside_bar" in kinds(lay)


def test_mutation_an_inside_run_not_at_its_bars_own_end_or_past_the_other_is_named() -> None:
    """START-anchored 2 pt inside the bar's left end; END-anchored 2 pt inside its right end;
    and the whole of it within the bar ("inside the bar extents")."""
    (found,) = named(_red_outside_bar(), "date_run_outside_bar")
    assert found.startswith("item:2: start-date:1 '1/15/27' x 153.0..190.7")
    assert found.endswith("its bar x 150.0..700.0: 3.00 pt inside its left end, not 2")
    for x, clean in ((152.05, True), (151.95, True), (152.2, False), (151.8, False)):
        lay = dated()
        lay["items"][2]["start_x"] = x
        assert (faults(lay) == []) is clean, x
    lay = dated()
    lay["items"][2]["finish_x"] = 697.0  # 3 pt inside the right end
    (found,) = named(lay, "date_run_outside_bar")
    assert "3.00 pt inside its right end, not 2" in found
    # the anchor: END-anchored at 189.66 is the same ink here and grows the wrong way elsewhere
    lay = dated()
    lay["items"][2].update(start_x=189.66, start_anchor="end")
    (found,) = named(lay, "date_run_outside_bar")
    assert found.endswith("anchored 'end', not 'start'")
    lay = dated()
    lay["items"][2]["start_x"] = None
    assert named(lay, "date_run_outside_bar") == [
        "item:2: the start-date run '1/15/27' of 'Long haul' has no x"
    ]
    # PAST THE OTHER END: the bar x 150..185 cannot hold a run 152 .. 189.66. (Its finish run
    # is outside, 190 .. 233.66 — 0.34 pt after it — and its name after that.)
    lay = _narrow_haul(dated(), 185.0, finish_inside=False)
    (found,) = named(lay, "date_run_outside_bar")
    assert found.endswith("its ink x 152.0..189.7 passes the bar's other end")
    assert kinds(lay) == {"date_run_outside_bar"}
    assert faults(_narrow_haul(dated(), 190.0, finish_inside=False)) == []  # 0.34 pt to spare
    # the finish mirrors it: END-anchored 2 pt inside the end of a bar x 160..203, a run 43.66
    # wide begins 157.34 — 2.66 pt before the bar does. (Its start run is outside, 117.34 ..
    # 155, and its name after the bar.)
    lay = dated()
    lay["items"][2].update(x0=160.0, x1=203.0, inside=False, label_x=206.0, finish_x=201.0)
    lay["items"][2].update(start_x=155.0, start_anchor="end", start_inside=False)
    (found,) = named(lay, "date_run_outside_bar")
    assert "finish-date:1 '10/20/27' x 157.3..201.0" in found
    assert found.endswith("its ink x 157.3..201.0 passes the bar's other end")
    assert kinds(lay) == {"date_run_outside_bar"}


def test_an_inside_run_is_judged_in_the_widest_face_a_painter_sets_it_in() -> None:
    """A PDF sets ``1/15/27`` in Helvetica-Bold, 33.36 pt wide; LODESTAR in IBM Plex Sans,
    37.66. A run that fits its bar as the PDF measured it and not as LODESTAR paints it does
    not fit: the layout feeds every painter, so the widest face is the one that is judged."""
    faces = oracle.INSIDE_FACES
    assert faces == (oracle.om.SANS_400, oracle.om.HELVETICA_BOLD)
    wide = [oracle.om.text_width("1/15/27", 10.0, face) for face in faces]
    assert wide == pytest.approx([37.66, 33.36])
    pdf = {("start-date", 1): (152.0, 152.0 + 33.36)}  # item 2's start run, as a PDF sets it
    lay = _narrow_haul(dated(), 188.0, finish_inside=False)  # ends 185.36 there, 189.66 here
    (found,) = named(lay, "date_run_outside_bar", measured=pdf)
    assert "x 152.0..185.4" in found and "its ink x 152.0..189.7 passes the bar's" in found
    lay = _narrow_haul(dated(), 190.0, finish_inside=False)
    assert faults(lay, measured=pdf) == []


def test_mutation_two_runs_inside_one_bar_that_read_as_one_string_are_named() -> None:
    """The contract's "4 pt between two inside runs": nearer, ``1/15/2710/20/27`` is one string."""
    (found,) = named(_red_too_close(), "date_runs_too_close")
    assert "'1/15/27' x 152.0..189.7" in found and "'10/20/27' x 191.7..235.3" in found
    assert found.endswith("are 2.00 pt apart in one bar, not 4")
    # 150 + 2 + 37.66 + GAP + 43.66 + 2: the bar that leaves the two runs GAP apart
    for gap, clean in ((4.0, True), (3.95, True), (3.8, False), (0.5, False)):
        lay = _narrow_haul(dated(), 235.32 + gap, finish_inside=True)
        assert (faults(lay) == []) is clean, gap
    # ... and across each other they are a text on a text as well
    lay = _narrow_haul(dated(), 230.0, finish_inside=True)  # finish 184.34 .. 228
    assert kinds(lay) == {"date_run_on_text", "date_runs_too_close"}
    # one inside and one outside are a bar apart: no rule of two
    assert faults(_narrow_haul(dated(), 190.0, finish_inside=False)) == []


def test_mutation_a_run_outside_the_chart_or_off_the_slide_is_named() -> None:
    (found,) = named(_red_outside_chart(), "date_run_outside_chart")
    assert found.startswith("item:0: start-date:0 '6/1/27' x 110.8..142.5")
    assert found.endswith("its ink x 110.8..142.5, the chart 112.0..821.0")
    # the 1 pt of overhang a label has always been placed with: a bar from 147.66 puts the run
    # at 111.0 .. 142.66, on that bound
    assert faults(_shift_boots(dated(), 147.66 - 300.0)) == []
    # judged in the WIDEST face: as a PDF sets it (Helvetica, 27.8 wide: 114.7 .. 142.5) that
    # run is inside the chart; END-anchored and painted by LODESTAR it begins 110.84, outside
    pdf = {("start-date", 0): (142.5 - 27.8, 142.5)}
    (found,) = named(_red_outside_chart(), "date_run_outside_chart", measured=pdf)
    assert "x 114.7..142.5" in found and "its ink x 110.8..142.5" in found
    # past the chart's RIGHT edge (x 821) — and off the slide (x 960): the bar x 860..960, its
    # start run 823.34 .. 855, its finish run 965 .. 1002.66, its name from 1005.66
    lay = _shift_boots(dated(), 560.0)
    assert kinds(lay) == {"off_slide", "date_run_outside_chart"}
    out = named(lay, "date_run_outside_chart")
    assert len(out) == 2 and "start-date:0" in out[0] and "finish-date:0" in out[1]
    assert len(named(lay, "off_slide")) == 2  # the finish run, and the name after it


# ── on nothing ────────────────────────────────────────────────────────────────────────────────


def test_mutation_a_run_on_another_text_is_named() -> None:
    (found,) = named(_red_on_text(), "date_run_on_text")
    assert found.startswith("item:0: start-date:0 '6/1/27' x 263.3..295.0")
    assert "label:1 'CDR (9/25/27)' x 214.0..280.0" in found
    # abutting is not crossing: that label ending where the run begins (263.34 - 66.04)
    lay = _cdr_at(dated(), 183.3, 110.0, label_x=197.3)
    assert faults(lay) == []
    # its OWN name on it is a text on a text all the same (the name from 440: 2.66 pt over)
    lay = dated()
    lay["items"][0]["label_x"] = 440.0
    (found,) = named(lay, "date_run_on_text")
    assert "finish-date:0 '6/27/27'" in found and "label:0 'Boots 1'" in found
    assert kinds(lay) == {"date_run_on_text"}
    # a name set INSIDE the bar, over an inside run
    lay = dated()
    lay["items"][2]["label_x"] = 180.0  # 180 .. 223.35, over the start run's last 9.66 pt
    assert kinds(lay) == {"date_run_on_text"}
    # another item's TAG is a text too: the REMOVED tag of item 4 moved onto item 5's row
    lay = dated()
    lay["items"][4].update(y=390.0, ghost_x0=640.0, ghost_x1=640.0, label_x=654.0)
    lay["items"][4].update(badge_x=330.0)  # its text 331.6 .. 376.4, on the run 325 .. 362.66
    assert "date_run_on_text" in kinds(lay)
    assert any("badge:0 'REMOVED'" in d for d in named(lay, "date_run_on_text"))
    # a SWIMLANE's name: Short hop given runs, its start run END-anchored at x 50 — 18.34 .. 50,
    # in the name column, over the line "Flight" (x 21 .. 46.28, its ink y 167 .. 177)
    lay = dated()
    lay["items"][6].update(label="Short hop", label_x=155.66)
    lay["items"][6].update(start_label="1/2/27", start_x=50.0, start_anchor="end")
    lay["items"][6].update(finish_label="1/3/27", finish_x=121.0, finish_anchor="start")
    assert any("lane-name:0 'Flight'" in d for d in named(lay, "date_run_on_text"))
    assert {"date_run_on_text", "date_run_outside_chart"} <= kinds(lay)


def _two_bars_on_a_row() -> dict[str, Any]:
    """:func:`timeline` with Pad B drawn as a bar x 480..520 on Pad A's row, with runs of its
    own — start "2/1/27" 443.34 .. 475 (0.68 pt after Pad A's finish run), finish "2/3/27"
    525 .. 556.66, its name from 559.66 — and Pad A's name END-anchored left of its start run."""
    lay = timeline()
    lay["items"][0].update(label_x=260.34, label_anchor="end")
    lay["items"][2].update(x0=480.0, x1=520.0, y=150.0, label="Pad B", label_x=559.66)
    lay["items"][2].update(start_label="2/1/27", start_x=475.0, start_anchor="end")
    lay["items"][2].update(finish_label="2/3/27", finish_x=525.0, finish_anchor="start")
    return lay


def test_mutation_a_run_on_another_items_run_or_check_is_named() -> None:
    assert faults(_two_bars_on_a_row()) == [] and advisories(_two_bars_on_a_row()) == []
    # ANOTHER item's run: Pad B 10 pt further left, its start run 433.34 .. 465 over the last
    # 9.32 pt of Pad A's finish run (405 .. 442.66)
    lay = _two_bars_on_a_row()
    lay["items"][2].update(x0=470.0, x1=510.0, start_x=465.0, finish_x=515.0, label_x=549.66)
    (found,) = named(lay, "date_run_on_text")
    assert found.startswith("item:0: finish-date:0 '6/27/27' x 405.0..442.7")
    assert "start-date:1 '2/1/27' x 433.3..465.0" in found
    assert kinds(lay) == {"date_run_on_text"}
    # ANOTHER item's check: Pad B complete, its check (r 5.5) centred 424 — on that finish run
    lay = _two_bars_on_a_row()
    lay["items"][2].update(done=True, done_x=424.0)
    (found,) = named(lay, "date_run_on_glyph")
    assert "finish-date:0 '6/27/27'" in found and found.endswith("on check of item:2")
    assert kinds(lay) == {"date_run_on_glyph"}


def test_mutation_a_run_on_a_timescale_label_or_on_the_legend_is_named() -> None:
    """No layout puts an item there — which is the point: whatever text a run's ink reaches,
    the class is the same one. (Both slides below are broken in other ways as well.)"""
    # Pad A lifted into the timescale (y 66), its bar from x 180: the start run 143.34 .. 175,
    # its ink y 61.5 .. 71.5, over the month label "Jan" (134.15 .. 145.85, y 63.3 .. 69.8)
    lay = timeline()
    lay["items"][0].update(y=66.0, x0=180.0, x1=280.0, start_x=175.0, finish_x=285.0)
    lay["items"][0].update(label_x=325.66)
    assert any("month:0 'Jan'" in d for d in named(lay, "date_run_on_text"))
    # ... and dropped into the legend (y 511), its bar from x 225: the start run 188.34 .. 220
    # over the entry "Pad" (its text 183 .. 194.18, y 507.8 .. 514.3)
    lay = timeline()
    lay["items"][0].update(y=511.0, x0=225.0, x1=325.0, start_x=220.0, finish_x=330.0)
    lay["items"][0].update(label_x=370.66)
    assert any("legend:1 'Pad'" in d for d in named(lay, "date_run_on_text"))


def test_mutation_a_run_on_a_shape_is_named_and_the_bar_it_is_set_inside_is_not() -> None:
    (found,) = named(_red_on_glyph(), "date_run_on_glyph")
    assert found.startswith("item:0: start-date:0 '6/1/27'") and "on diamond of item:1" in found
    # INSIDE its own bar is the design (item 2 of the clean slide), not an overlap — and an
    # OUTSIDE run that reaches its own bar is "not beside it", named once, by that class
    lay = dated()
    lay["items"][0]["start_x"] = 310.0  # 10 pt INTO its own bar
    assert kinds(lay) == {"date_run_not_beside_bar"}
    assert "-10.00 pt left of it, not 5" in named(lay, "date_run_not_beside_bar")[0]
    # its OWN check is a shape on it: the check (r 5.5) centred 500, on the finish run 485 ..
    lay = dated()
    lay["items"][3]["done_x"] = 500.0
    (found,) = named(lay, "date_run_on_glyph")
    assert "finish-date:2 '4/30/27'" in found and found.endswith("on check of item:3 (its own)")
    assert kinds(lay) == {"date_run_on_glyph"}
    # ANOTHER item's bar: Short hop's 3-pt bar x 280..283 on Boots 1's row, in the start run
    # (263.34 .. 295); its own label on a row of its own under it, from 280
    lay = dated()
    lay["items"][6].update(x0=280.0, x1=283.0, y=110.0, label_x=280.0, label_y=132.0)
    lay["items"][6]["lines"] = [lay["items"][6]["label"]]
    (found,) = named(lay, "date_run_on_glyph")
    assert "start-date:0 '6/1/27'" in found and found.endswith("on bar of item:6")
    assert kinds(lay) == {"date_run_on_glyph"}


def test_links_over_a_date_run_are_reported_never_failed() -> None:
    """Flag G3 / F5: shafts under a run, heads and type tags over it stay advisories — and at
    5 pt from the bar a link's 4.2-pt head stands 0.8 pt CLEAR of the date it points past."""
    lay = dated()
    lay["links"] = [
        {
            "pred": "a",
            "succ": "b",
            "kind": "SS",
            # along Boots 1's row, under its start run (263.34 .. 295), to a head whose tip is
            # ON the bar's start edge (x 300) and whose base is 4.2 pt back, at 295.8
            "shaft": [[200.0, 110.0], [294.0, 110.0]],
            "head": [[300.0, 110.0], [295.8, 107.9], [295.8, 112.1]],
            "tag": "SS",
            "tag_x": 270.0,  # a 5-pt mono tag, 6 pt wide, on the run
            "tag_y": 112.0,
            "tag_anchor": "start",
            "tag_pt": 5.0,
        }
    ]
    assert faults(lay) == []
    assert by_kind(advisories(lay)) == {"link_shaft_on_text": 1, "link_tag_on_text": 1}
    seen = [str(f) for f in advisories(lay)]
    assert all("start-date:0 '6/1/27'" in line for line in seen), seen
    # the same head against a run only 3 pt from its bar (a label's gap): 1.2 pt of it lies on
    # the date — what ADR-0543 measured on a label, and why the contract set 5
    lay["items"][0]["start_x"] = 297.0
    assert by_kind(advisories(lay)).get("link_head_on_text") == 1
    assert kinds(lay) == {"date_run_not_beside_bar"}
    # a head drawn INTO a run is reported too, never failed
    lay = dated()
    lay["links"] = [{"shaft": [], "head": [[290.0, 110.0], [285.8, 107.9], [285.8, 112.1]]}]
    assert faults(lay) == [] and by_kind(advisories(lay)) == {"link_head_on_text": 1}


def test_mutation_the_data_date_line_through_a_run_needs_a_gap(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """ "The data-date line breaks at a date run as at any label": through one, with no gap
    declared, it is ``today_line_on_label`` — the item's own text, not a header's."""
    lay = dated()
    lay["today_x"], lay["today_label_x"] = 280.0, 283.0  # through two start runs
    found = faults(lay)
    assert [f.kind for f in found] == ["today_line_on_label", "today_line_on_label"]
    assert "start-date:0 '6/1/27'" in found[0].detail and found[0].where == "item:0"
    assert "start-date:2 '12/1/26'" in found[1].detail and found[1].where == "item:3"
    # a run's ink is y - 4.5 .. y + 5.5: a gap that covers it (to a tenth of an em) settles it
    lay["today_gaps"] = [(105.5, 115.5), (325.5, 335.5)]
    assert faults(lay) == []
    lay["today_gaps"] = [(106.4, 114.6), (330.0, 335.5)]  # the second covers half its run
    assert [f.where for f in faults(lay)] == ["item:3"]
    # ... and it is not a header's rule: the header flag does not demote it
    monkeypatch.setattr(oracle, "TODAY_LINE_ON_HEADER_IS_FAULT", False)
    del lay["today_gaps"]
    assert kinds(lay) == {"today_line_on_label"} and advisories(lay) == []


# ── whose date ────────────────────────────────────────────────────────────────────────────────


def test_mutation_a_run_across_or_beside_its_prior_ghost_or_under_the_connector_is_named() -> None:
    """A compared row draws where the item WAS as well. Its dates are the CURRENT ones: a run
    across the ghost, nearer the ghost than its own bar, or under the move's connector reads as
    the ghost's date, or cannot be read."""
    (found,) = named(_red_by_ghost(), "date_run_by_ghost")
    assert found.startswith("item:3: start-date:2 '12/1/26' x 257.3..295.0")
    assert found.endswith("lies across its PRIOR ghost (x 150.0..270.0)")
    # NEARER the ghost than its own bar: the ghost ending 255, 2.34 pt before the run
    lay = dated()
    lay["items"][3].update(ghost_x1=255.0, arrow_x0=255.0)
    (found,) = named(lay, "date_run_by_ghost")
    assert "is 2.3 pt from its PRIOR ghost (x 150.0..255.0)" in found
    assert found.endswith("and 5.0 pt from its own bar") and kinds(lay) == {"date_run_by_ghost"}
    # as near as its own bar is not nearer (252.34: 5 pt each side); a hair more is
    for x, clean in ((252.34, True), (250.0, True), (252.5, False)):
        lay = dated()
        lay["items"][3].update(ghost_x1=x, arrow_x0=x)
        assert (faults(lay) == []) is clean, x
    # UNDER THE CONNECTOR: lowered to 2 pt above the row's centre line (y 327.55 .. 328.45), it
    # runs from 250 to 480 through the start run's ink (y 325.5 .. 335.5)
    lay = dated()
    lay["items"][3]["arrow_y"] = 328.0
    (found,) = named(lay, "date_run_by_ghost")
    assert found.endswith("lies under the move's connector") and "start-date:2" in found
    assert kinds(lay) == {"date_run_by_ghost"}
    # ... and where the clean slide has it, 13 pt above that ink, it is over nothing
    assert dated()["items"][3]["arrow_y"] == 312.0
    # the finish mirrors it: a PULLED-IN bar's ghost runs on past its end. Ghost x 300..560
    # against the bar x 300..480, the connector back from 560 to 480: the finish run (485 ..
    # 522.66) lies across the ghost. (No check here, and the name END-anchored 3 pt left of
    # the start run, 199.26 .. 254.34 — so nothing else on the row is in question.)
    lay = dated()
    lay["items"][3].update(ghost_x0=300.0, ghost_x1=560.0, arrow_x0=560.0, arrow_x1=480.0)
    lay["items"][3].update(done=False, done_x=None, label_x=254.34, label_anchor="end")
    (found,) = named(lay, "date_run_by_ghost")
    assert "finish-date:2 '4/30/27'" in found and "lies across its PRIOR ghost" in found
    assert kinds(lay) == {"date_run_by_ghost"}


def test_an_inside_run_is_over_no_ghost_that_shows_but_is_not_set_under_a_connector() -> None:
    """A ghost that lies UNDER the solid bar is covered by it: a run inside that bar is on the
    bar. The move's connector is not covered — lowered onto the bar (a small row does that),
    it crosses a run set inside."""
    lay = dated()
    # the start moved a little and the finish slipped: ghost x 280..380 under the bar x 300..480
    lay["items"][3].update(ghost_x0=280.0, ghost_x1=380.0, arrow_x0=380.0)
    # ... so the start run goes INSIDE: START-anchored at 302, 302 .. 339.66 — over the ghost
    lay["items"][3].update(start_x=302.0, start_anchor="start", start_inside=True)
    assert faults(lay) == [] and advisories(lay) == []
    # OUTSIDE instead, 257.34 .. 295, the same run lies across that ghost (from 280)
    out = copy.deepcopy(lay)
    out["items"][3].update(start_x=295.0, start_anchor="end", start_inside=False)
    assert kinds(out) == {"date_run_by_ghost"}
    # the connector lowered onto the bar, from 380 to 480 at y 328: clear of the inside run ...
    lay["items"][3]["arrow_y"] = 328.0
    assert faults(lay) == []
    # ... and from 320 to 480 it crosses the run's last 19.66 pt
    lay["items"][3].update(ghost_x1=320.0, arrow_x0=320.0)
    (found,) = named(lay, "date_run_by_ghost")
    assert "start-date:2 '12/1/26' x 302.0..339.7" in found and "under the move's" in found


def test_mutation_another_items_shape_nearer_a_run_than_its_own_bar_is_named(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Every box apart, and the date 4 pt from another item's diamond, 5 pt from its own bar:
    whose date is it? Of the shapes at a run's height the nearest is its own bar."""
    (found,) = named(_red_nearer_other(), "date_run_nearer_other_shape")
    assert found.startswith("item:0: start-date:0 '6/1/27' x 263.3..295.0")
    assert "is 4.0 pt from the diamond of item:1 (x 239.3..259.3)" in found
    assert found.endswith("and 5.0 pt from its own bar")
    # as near as its own bar is not nearer (the diamond ending 258.34); a hair more is
    for x, clean in ((248.34, True), (240.0, True), (248.5, False)):
        lay = _cdr_at(dated(), x, 110.0, label_x=x - 13.0, label_anchor="end")
        assert (faults(lay) == []) is clean, x
    # on ANOTHER row the same diamond is at no run's height
    lay = _cdr_at(dated(), 249.34, 170.0, label_x=236.34, label_anchor="end")
    assert "date_run_nearer_other_shape" not in kinds(lay)
    # the FINISH run and another item's BAR: Short hop's 3-pt bar set 4 pt after Boots 1's
    # finish run (which ends 442.66), and Boots 1's name moved to the left of its start run
    lay = dated()
    lay["items"][0].update(label_x=260.34, label_anchor="end")  # 225.87 .. 260.34
    lay["items"][6].update(x0=446.66, x1=449.66, y=110.0, label_x=452.66)
    (found,) = named(lay, "date_run_nearer_other_shape")
    assert "finish-date:0 '6/27/27'" in found and "4.0 pt from the bar of item:6" in found
    assert kinds(lay) == {"date_run_nearer_other_shape"}
    # THE FLAG (the contract gives no number for this rule): off, it is reported, not failed
    monkeypatch.setattr(oracle, "DATE_NEARER_OTHER_SHAPE_IS_FAULT", False)
    assert faults(_red_nearer_other()) == []
    assert by_kind(advisories(_red_nearer_other())) == {"date_run_near_other_shape": 1}


def test_the_name_stands_beside_its_bar_and_its_outside_dates() -> None:
    """ "With the bar plus its outside dates as the shape": Boots 1's name is 45.66 pt from its
    bar and 3 pt from its own finish run. The rule of 2026-12-01 (``label_not_by_own_shape``)
    counts that run as the item's — or every name after a date would read as its neighbour's."""
    # the CDR's diamond 490.13..510.13, 10 pt after the name (which ends 480.13)
    lay = _cdr_at(dated(), 500.13, 110.0, label_x=514.13)
    assert faults(lay) == [] and advisories(lay) == []
    # 2 pt after it, the diamond IS nearer the name than the name's own run (3 pt)
    lay = _cdr_at(dated(), 492.13, 110.0, label_x=506.13)
    (found,) = faults(lay)
    assert found.kind == "label_not_by_own_shape" and found.where == "item:0"
    assert "2.0 pt from the diamond of item:1" in found.detail
    assert "3.0 pt from its own shape" in found.detail
    # ON ROWS OF ITS OWN the name stands under its bar or under its outside dates (the reading
    # taken — the contract's step 4 says "under the bar"; its shape is "the bar plus its
    # outside dates"): under the start run alone, 263.34 .. 297.81, short of the bar at 300
    lay = dated()
    lay["items"][0].update(lines=["Boots 1"], label_x=263.34, label_y=132.0)
    assert faults(lay) == []
    # ... and under neither it is nobody's: from 210, it ends 244.47 (18.87 pt short of the run)
    lay["items"][0]["label_x"] = 210.0
    assert [f.kind for f in faults(lay)] == ["label_not_by_own_shape"]
    # runs set INSIDE the bar add nothing to it: the bar x 150..700 with its name on a row of
    # its own from 705 (past the bar's end) stands under nothing of its own
    lay = dated()
    lay["items"][2].update(lines=["Long haul"], label_x=705.0, label_y=252.0, inside=False)
    assert [f.kind for f in faults(lay)] == ["label_not_by_own_shape"]


# ── a Timeline's keys, the carrier, and a slide with no run ───────────────────────────────────


def _placed(**over: Any) -> dict[str, Any]:
    """One placed item of a TIMELINE layout: its dates are ``start`` / ``finish``."""
    base: dict[str, Any] = {
        "name": "",
        "lane": 0,
        "row": 0,
        "milestone": False,
        "start": "",
        "finish": "",
        "x0": 0.0,
        "x1": 0.0,
        "y": 0.0,
        "label": "",
        "label_x": 0.0,
        "label_anchor": "start",
        "label_w": 400.0,
        "inside": False,
        "done": False,
        "done_x": None,
        "done_r": 5.5,
        "key": "",
        "ms": 0.0,
        "kind": "item",
        "prob": "",
        "impact": "",
        "lines": [],
        "label_y": None,
        "uid": "",
        **NO_RUNS,
    }
    return {**base, **over}


def timeline() -> dict[str, Any]:
    """A Timeline slide by hand — one swimlane, the chart x 112..944, no summary strip: a bar
    with its dates beside it, a milestone, and a 3-pt bar drawn the old way."""
    items = [
        # start "6/1/27" 263.34 .. 295 | bar 300..400 | finish "6/27/27" 405 .. 442.66 | then
        # the name "Pad A", 25.97 wide from 445.66
        _placed(
            name="Pad A",
            start="2027-06-01",
            finish="2027-06-27",
            x0=300.0,
            x1=400.0,
            y=150.0,
            label="Pad A",
            label_x=445.66,
            start_label="6/1/27",
            start_x=295.0,
            start_anchor="end",
            finish_label="6/27/27",
            finish_x=405.0,
            finish_anchor="start",
        ),
        _placed(
            name="Tower",
            row=1,
            milestone=True,
            start="2027-09-25",
            finish="2027-09-25",
            x0=600.0,
            x1=600.0,
            y=250.0,
            ms=20.0,
            label="Tower (9/25/27)",
            label_x=614.0,
        ),
        _placed(
            name="Pad B",
            row=2,
            start="2027-02-01",
            finish="2027-02-03",
            x0=113.0,
            x1=116.0,
            y=350.0,
            label=f"Pad B (2/1/27 {DASH} 2/3/27)",
            label_x=119.0,
        ),
    ]
    return {
        "w": 960.0,
        "h": 540.0,
        "title": "Launch site",
        "subtitle": "Prepared 2026-11-30",
        "title_y": 24.0,
        "sub_y": 35.0,
        "x0": 112.0,
        "x1": 944.0,
        "year_y0": 48.0,
        "year_y1": 60.0,
        "mon_y1": 72.0,
        "lanes_y0": 75.0,
        "lanes_y1": 495.0,
        "lane_col_x0": 14.0,
        "lane_col_x1": 108.0,
        "row_h": 100.0,
        "bar_h": 24.0,
        "ms": 20.0,
        "label_pt": 10.0,
        "month_pt": 6.5,
        "lanes": [
            {"name": "Pad", "lines": ["Pad"], "name_pt": 10.0, "index": 0, "y0": 75.0, "y1": 495.0}
        ],
        "items": items,
        "months": [{"x": 112.0, "label": "Jan", "label_x": 140.0}],
        "years": [{"x0": 112.0, "x1": 944.0, "label": "2027", "shade": 0}],
        "today_iso": "2026-11-30",
        "today_x": 760.0,
        "today_label": "DATA DATE 11/30/26",
        "today_label_x": 763.0,
        "today_label_y": 500.5,
        "today_label_anchor": "start",
        "legend": [
            {"kind": "activity", "label": "Activity", "x": 108.0, "y": 513.0, "w": 60.0},
            {"kind": "lane", "label": "Pad", "x": 170.0, "y": 513.0, "w": 40.0},
        ],
        "legend_y0": 504.0,
        "legend_pt": 6.5,
        "links": [],
    }


def test_a_timeline_slide_is_judged_by_the_same_rules_from_its_own_keys() -> None:
    assert faults(timeline()) == [] and advisories(timeline()) == []
    sc = oracle.scene(timeline())
    assert sc.chart == (112.0, 944.0)
    assert [(d.what, d.start, d.finish, len(d.runs)) for d in sc.dated] == [
        ("bar", "6/1/27", "6/27/27", 2),
        ("a milestone", None, None, 0),
        ("bar", "2/1/27", "2/3/27", 0),
    ]
    lay = timeline()
    lay["items"][0]["finish_label"] = "6/28/27"  # ``finish`` says 2027-06-27
    assert named(lay, "date_run_wrong_date") == [
        "item:0: 'Pad A': its finish-date run reads '6/28/27', not '6/27/27'"
    ]
    lay = timeline()
    lay["items"][2]["label"] = "Pad B"
    assert kinds(lay) == {"dates_not_once"}
    lay = timeline()
    lay["items"][1].update(start_label="9/25/27", start_x=585.0, start_anchor="end")
    assert kinds(lay) == {"date_run_without_bar"}
    lay = timeline()
    lay["items"][0]["finish_x"] = 408.0
    assert kinds(lay) == {"date_run_not_beside_bar"}
    # the chart ends at 944 on this slide: a bar x 860..908 has its finish run 913 .. 950.66
    lay = timeline()
    lay["items"][0].update(x0=860.0, x1=908.0, start_x=855.0, finish_x=913.0, label_x=820.0)
    lay["items"][0].update(label_anchor="end")  # the name before the start run: .. 820
    assert kinds(lay) == {"date_run_outside_chart"}


def _attrs(value: Any) -> Any:
    """A layout's JSON as OBJECTS with attributes — the other carrier the oracle reads."""
    if isinstance(value, dict):
        return SimpleNamespace(**{k: _attrs(v) for k, v in value.items()})
    if isinstance(value, list):
        return [_attrs(v) for v in value]
    return value


def test_a_run_a_painter_did_not_draw_is_still_judged_by_its_fields() -> None:
    """A painter's proof hands the oracle the boxes it MEASURED. A run that was never painted
    has no box: where it stands cannot be judged (the painter's own census names it), but what
    the layout SAID of it still is."""
    lay = dated()
    lay["items"][0].update(start_label="6/2/27", start_x=296.0)  # a wrong date, 4 pt from its bar
    assert kinds(lay) == {"date_run_wrong_date", "date_run_not_beside_bar"}
    sc = oracle.scene(lay)
    sc.texts = [t for t in sc.texts if (t.role, t.owner) != ("start-date", "item:0")]
    found, notes = oracle.judge(sc)
    assert [f.kind for f in found] == ["date_run_wrong_date"] and notes == []


@pytest.mark.parametrize("make", [dated, timeline, *RED.values()], ids=lambda f: f.__name__)
def test_the_verdict_does_not_depend_on_the_carrier(make: Callable[[], dict[str, Any]]) -> None:
    """A layout is a dataclass on the server and its ``asdict`` JSON in the browser: the eight
    fields are read from attributes and from keys alike."""
    as_json, as_objects = make(), _attrs(make())
    assert faults(as_objects) == faults(as_json)
    assert advisories(as_objects) == advisories(as_json)
    assert oracle.text_boxes(as_objects) == oracle.text_boxes(as_json)


def plain() -> dict[str, Any]:
    """:func:`dated` as LODESTAR 2.2 drew it: no run anywhere, every bar's dates in its label."""
    lay = dated()
    it = lay["items"]
    # 123.45 wide, 3 pt after the bar's end at 400:  403 .. 526.45
    it[0].update(**NO_RUNS, label=f"Boots 1 (6/1/27 {DASH} 6/27/27)", label_x=403.0)
    # 144.33 wide inside the bar, from 152:  .. 296.33
    it[2].update(**NO_RUNS, label=f"Long haul (1/15/27 {DASH} 10/20/27)", label_x=152.0)
    # the check 3 pt after the bar's end at 480 (centre 488.5), the label 1.5 pt after it
    it[3].update(**NO_RUNS, label=f"MET Testing (12/1/26 {DASH} 4/30/27)", label_x=495.5)
    it[3]["done_x"] = 488.5
    # 118.39 wide, 3 pt after the ghost's end at 320:  323 .. 441.39, then its tag
    it[5].update(**NO_RUNS, label=f"Old rig (3/1/27 {DASH} 5/15/27)", label_x=323.0)
    it[5]["badge_x"] = 443.39
    return lay


def test_a_slide_with_no_run_is_judged_as_it_was() -> None:
    """The switch off: no item carries a run, and no rule of this module has anything to say —
    on the old labels, and on a slide built by hand before the fields existed."""
    assert faults(plain(), expect=EXPECT) == [] and advisories(plain()) == []
    sc = oracle.scene(plain())
    assert not [t for t in sc.texts if t.role in ("start-date", "finish-date")]
    assert all(not d.runs for d in sc.dated)
    # the eight fields ABSENT (LODESTAR 2.2's own layouts) read as the eight defaults
    bare = plain()
    for item in bare["items"]:
        for key in NO_RUNS:
            del item[key]
    assert faults(bare, expect=EXPECT) == [] and advisories(bare) == []
    assert oracle.text_boxes(bare) == oracle.text_boxes(plain())
    # ... and an item that carries no DATES either is not held to a date it does not carry
    for item in bare["items"]:
        for key in ("prior_start", "prior_finish", "current_start", "current_finish"):
            del item[key]
        item["label"] = item["name"]
    assert faults(bare, expect=EXPECT) == []
    # the old rule for the name is unchanged where there is no run: Boots 1's old label 3 pt
    # from its bar, a diamond 2 pt after it (528.45..548.45) — nearer than its own shape
    lay = _cdr_at(plain(), 538.45, 110.0, label_x=552.45)
    (found,) = faults(lay)
    assert found.kind == "label_not_by_own_shape" and "3.0 pt from its own shape" in found.detail
