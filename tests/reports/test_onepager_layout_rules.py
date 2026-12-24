"""The layout engine's page-space rules, one at a time (ADR-0545, 2026-11-30).

The operator's four asks of 2026-11-30 — swimlane names never abbreviated, both dates on every
task, variance in the Change Summary, nothing off the page and nothing on anything else — are
proven over a seeded population by ``test_onepager_page_space.py`` (the independent oracle). That
proof says THAT every slide keeps the page; this module pins HOW, rule by rule, on small lists
built in code (synthetic — no row is, or is derived from, an operator's schedule), so that a rule
that stops working is named by its own test and not only by a fault count:

* D5 — the swimlane ladder: size, a wider name column, smaller sizes in the NARROWEST column
  that holds them, blank rows, and only then a broken word (``frame_lanes``);
* D6 — where a label goes: right, left, inside its bar, rows of its own (``place_label``); the
  slide's capacity in rows and what is left off by name (``capacity_prefix``); the legend's
  rows inside that capacity and its size; the title and subtitle inside their zone; the
  data-date line's gaps; every shape inside its own row at the smallest sizes;
* D3 — the CHANGE SUMMARY box's lines, their order and its never-an-ellipsis forms.

RED FIRST: every test here was run against the tree this stage started from (098b8b51) and
failed there; the stage's handover note records how each failed. Each load-bearing rule also has
a MUTATION twin below it: the rule is broken in memory (monkeypatch — the tree is never edited)
and the oracle, or the rule's own assertion, must name the break.
"""

from __future__ import annotations

import dataclasses
import datetime as dt
import math
import re
from itertools import pairwise

import pytest

from reports import page_space_population
from reports.page_space_oracle import Expect, by_kind, faults
from schedule_forensics.reports import onepager as op
from schedule_forensics.reports import onepager_compare as oc
from schedule_forensics.reports import onepager_metrics as om
from schedule_forensics.reports.onepager import OnePagerDoc, OnePagerItem

D = dt.date
T0 = D(2027, 1, 4)
TODAY = D(2027, 3, 1)
LANE_25 = "Integrated Propulsion Sys"
LANE_45 = "Ground Systems Integration and Launch Support"
LANE_90 = (
    "Integrated Avionics and Flight Software Verification and Validation for the Cruise Stage 2"
)
WORD_40 = "Electrohydrodynamicmagnetoplasmatronicsy"


def _it(
    lane: str, name: str, start: int, days: int, row: int, done: bool | None = None
) -> OnePagerItem:
    """An item ``start`` days after :data:`T0`, ``days`` long (0: a milestone)."""
    a = T0 + dt.timedelta(days=start)
    return OnePagerItem(lane, name, a, a + dt.timedelta(days=days), row, done)


def _expect(items: list[OnePagerItem], title: str = "T") -> Expect:
    return Expect(tuple(i.lane for i in items), tuple((i.lane, i.name) for i in items), title)


def _doc(items: list[OnePagerItem], source: str) -> OnePagerDoc:
    return OnePagerDoc(source, "S", tuple(op.keyed(items)), (), ())


def _moved(items: list[OnePagerItem], days: int = 12) -> list[OnePagerItem]:
    return [dataclasses.replace(i, finish=i.finish + dt.timedelta(days=days)) for i in items]


def _name_is_whole(lane: op.Lane) -> None:
    """The lines ARE the name: joined by spaces — or, where a word was broken, end to end."""
    assert "…" not in "".join(lane.lines) and "..." not in "".join(lane.lines)
    assert "".join("".join(lane.lines).split()) == "".join(lane.name.split()), lane.lines


def _name_fits(lay: op.Layout | oc.CompareLayout, lane: op.Lane) -> None:
    cell = lay.lane_col_x1 - lay.lane_col_x0 - 8.0  # text starts 7 pt in, ends 1 pt short
    for line in lane.lines:
        assert om.text_width(line, lane.name_pt, om.SANS_600) <= cell + 0.01, (line, lane.name_pt)
    block = (len(lane.lines) - 1) * 1.2 * lane.name_pt + lane.name_pt
    assert block <= lane.y1 - lane.y0 + 0.01, (lane.name, len(lane.lines), lane.name_pt)


# ── D5: swimlane names are set whole ──────────────────────────────────────────────────────────


def _named(*names: str, per_lane: int = 2) -> list[OnePagerItem]:
    out = []
    for li, lane in enumerate(names):
        for k in range(per_lane):
            out.append(
                _it(lane, f"Task {li}-{k}", 20 * k + 7 * li, 30 if k % 2 else 0, len(out) + 2)
            )
    return out


def test_a_swimlane_name_is_never_abbreviated_whatever_its_length() -> None:
    """The operator's first ask. On the tree this stage started from, "Integrated Propulsion Sys"
    was drawn ``['Integrated', 'Propulsion…']`` in an 83-pt-tall band, and the 90-character name
    was cut at every size (recon R3, probe 1)."""
    items = _named("Dallas", LANE_25, LANE_45, LANE_90, WORD_40)
    for lay in (
        op.build_layout(items, TODAY, "T"),
        oc.build_compare_layout(
            oc.compare_onepager_docs(_doc(_moved(items), "p.xlsx"), _doc(items, "c.xlsx")),
            TODAY,
            "T",
        ),
    ):
        assert [ln.name for ln in lay.lanes] == ["Dallas", LANE_25, LANE_45, LANE_90, WORD_40]
        for lane in lay.lanes:
            _name_is_whole(lane)
            _name_fits(lay, lane)
        assert faults(lay, expect=_expect(items)) == []


def test_the_ladder_takes_a_smaller_size_before_anything_else() -> None:
    """Step 1: in the column as it is, a long name takes more lines at a smaller size (never
    under 6 pt here) — the column does not move for it."""
    lay = op.build_layout(_named("Dallas", LANE_25, LANE_45), TODAY, "T")
    assert lay.lane_col_x1 == op.GUTTERS[0] == 108.0 and lay.x0 == 112.0
    by = {ln.name: ln for ln in lay.lanes}
    assert by["Dallas"].lines == ["Dallas"] and by["Dallas"].name_pt == op.LANE_NAME_MAX
    assert len(by[LANE_45].lines) >= 3 and op.NAME_FLOOR <= by[LANE_45].name_pt <= 12.0
    assert " ".join(by[LANE_25].lines) == LANE_25  # the name R3 saw cut, whole


def test_a_word_no_line_holds_widens_the_name_column_and_the_chart_follows() -> None:
    """Step 2: a 40-character single word fits no line of the 108-pt column at 6 pt, so the
    column widens to the NARROWEST step that holds it unbroken — and the chart, the timescale
    and every shape begin right of the column the layout reports (never at a constant 112)."""
    items = _named("Dallas", WORD_40)
    lay = op.build_layout(items, TODAY, "T")
    word = next(ln for ln in lay.lanes if ln.name == WORD_40)
    assert word.lines == [WORD_40] and word.name_pt >= op.NAME_FLOOR
    gutter = lay.lane_col_x1
    assert gutter in op.GUTTERS and gutter > 108.0
    width_6 = om.text_width(WORD_40, op.NAME_FLOOR, om.SANS_600)
    narrower = [g for g in op.GUTTERS if g < gutter]
    assert all(g - op.LANE_COL_X0 - 10.0 < width_6 for g in narrower)  # none narrower holds it
    assert lay.x0 == gutter + op.CHART_GAP and lay.months[0].x == pytest.approx(lay.x0)
    assert lay.years[0].x0 == pytest.approx(lay.x0) and lay.x1 == op.X1
    for p in lay.items:
        assert p.x0 >= lay.x0 - op.MS_OVERHANG and p.x1 <= lay.x1 + 0.01
        left = p.label_x - p.label_w if p.label_anchor == "end" else p.label_x
        assert left >= lay.x0 - 1.01
    assert lay.legend[0].x == op.LEGEND_X0 == 108.0  # the legend does not move with the column
    assert faults(lay, expect=_expect(items)) == []


def test_mutation_without_the_wider_columns_the_long_word_is_broken(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Twin of the test above: with the column held at 108 the same word can only be BROKEN
    (the ladder's last step) — so it is the widening that kept it whole, and a break is the last
    resort it is meant to be."""
    monkeypatch.setattr(op, "GUTTERS", (108.0,))
    lay = op.build_layout(_named("Dallas", WORD_40), TODAY, "T")
    word = next(ln for ln in lay.lanes if ln.name == WORD_40)
    assert lay.lane_col_x1 == 108.0 and len(word.lines) > 1
    assert "".join(word.lines) == WORD_40 and " ".join(word.lines) != WORD_40
    assert word.name_pt == op.NAME_MIN  # ... and only at the smallest size
    assert faults(lay) == []  # a word wider than its cell MAY break; no mark was added


def test_the_smallest_name_size_is_tried_before_the_widest_column() -> None:
    """Step 3 (plan attack A6): thirty one-row swimlanes with 71-character names. No column
    holds such a name at 6 pt (one line is too wide, two too tall for a one-row band), so the
    names go under 6 pt — in the NARROWEST column that then holds them, not the widest."""
    names = [
        f"Qualification Readiness and Certification Review Board for Subsystem {n:02d}"
        for n in range(30)
    ]
    assert all(len(n) == 71 for n in names)
    items = [_it(n, f"M{i}", 9 * i, 0, i + 2) for i, n in enumerate(names)]
    lay = op.build_layout(items, TODAY, "T")
    assert len(lay.lanes) == 30 and not lay.left_off
    assert all(ln.rows == 1 for ln in lay.lanes)  # no blank row was needed
    sizes = {ln.name_pt for ln in lay.lanes}
    assert max(sizes) < op.NAME_FLOOR and min(sizes) >= op.NAME_MIN
    assert 108.0 < lay.lane_col_x1 < op.GUTTERS[-1]
    for lane in lay.lanes:
        _name_is_whole(lane)
        _name_fits(lay, lane)
        assert " ".join(lane.lines) == lane.name  # and no word was broken
    assert faults(lay, expect=_expect(items)) == []


def _tall_name_case(name: str) -> list[OnePagerItem]:
    """One swimlane of 88 simultaneous activities (rows about 4.5 pt) and one swimlane of a
    single milestone under ``name``."""
    crowd = [_it("Crowd", f"Activity {i:02d}", i % 5, 60, i + 2) for i in range(88)]
    return [*crowd, _it(name, "Lonely milestone", 30, 0, 100)]


def test_a_name_taller_than_its_rows_is_given_blank_rows() -> None:
    """Step 4: on a dense slide a one-item swimlane's band is a single small row; a name that
    needs three lines even at the smallest size in the widest column gets the rows it needs —
    its band grows, everyone's rows shrink a little, and the slide still fits."""
    name = " ".join(["Verification"] * 22)  # 285 characters
    items = _tall_name_case(name)
    lay = op.build_layout(items, TODAY, "T")
    lane = next(ln for ln in lay.lanes if ln.name == name)
    assert not lay.left_off and lay.lane_col_x1 > 108.0 and lay.row_h < 5.0
    assert lane.name_pt == op.NAME_MIN and len(lane.lines) >= 3
    assert lane.rows > 1 == len([p for p in lay.items if p.lane == lane.index])  # blank rows
    assert sum(ln.rows for ln in lay.lanes) * lay.row_h == pytest.approx(
        lay.lanes_y1 - lay.lanes_y0 - 2 * 5.0 - 2.0
    )  # the rows still FILL the slide: two bands' padding and one gap
    _name_is_whole(lane)
    _name_fits(lay, lane)
    assert " ".join(lane.lines) == name
    assert faults(lay, expect=_expect(items)) == []


def test_a_word_wider_than_the_widest_column_is_broken_with_no_mark() -> None:
    """Step 5, the last: a 90-character single word fits no line at 4.5 pt in the 210-pt
    column. It is broken where each line ends — nothing added, nothing dropped."""
    word = (
        "Hyperconnectedmultidisciplinaryqualification"
        + "andverificationreadinessreviewboardsubcommittee"
    )
    items = _tall_name_case(word)
    lay = op.build_layout(items, TODAY, "T")
    lane = next(ln for ln in lay.lanes if ln.name == word)
    assert len(lane.lines) > 1 and "".join(lane.lines) == word and lane.name_pt == op.NAME_MIN
    cell = lay.lane_col_x1 - lay.lane_col_x0 - 8.0
    assert om.text_width(word, op.NAME_MIN, om.SANS_600) > cell  # it really fits no line
    _name_fits(lay, lane)
    assert faults(lay, expect=_expect(items)) == []


def test_mutation_the_two_line_cap_restored_is_named(monkeypatch: pytest.MonkeyPatch) -> None:
    """The contract's first mutation twin: the old rule — two lines at most, the second cut with
    an ellipsis — put back in memory. The oracle must name the cut swimlane names."""
    real = op.name_lines

    def capped(name: str, pt: float, gutter: float, *, break_words: bool) -> list[str] | None:
        lines = real(name, pt, gutter, break_words=break_words)
        if lines is None or len(lines) <= 2:
            return lines
        return [lines[0], lines[1][: max(1, len(lines[1]) - 1)] + "…"]

    items = _named("Dallas", LANE_25, LANE_45, LANE_90)
    assert faults(op.build_layout(items, TODAY, "T")) == []
    monkeypatch.setattr(op, "name_lines", capped)
    found = faults(op.build_layout(items, TODAY, "T"))
    assert {"lane_name_cut", "ellipsis"} <= set(by_kind(found)), by_kind(found)
    assert any(f.kind == "lane_name_cut" and "Cruise Stage 2" in f.detail for f in found)


# ── D4 / D6: labels — both dates, and never clipped ───────────────────────────────────────────


def test_the_compare_label_shows_the_current_dates_and_a_removed_rows_prior_dates(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """MOVED BY NAME (LODESTAR 2.4, D1, 2026-12-02 — dates at the bar). The pin was each row's
    ONE label: "Moves (1/9/27 to 2/18/27)", "Added (4/4/27 to 4/14/27)", "Dropped activity
    (3/25/27 to 4/14/27)" (en dashes). A bar now draws its name and its two dates as three
    runs — the same dates: the CURRENT ones, and a removed row's PRIOR ones beside its ghost —
    and a milestone keeps its one label (flag G1). The one-string labels are the switch-off
    pin at the end, unchanged."""
    prior = [
        _it("A", "Moves", 0, 30, 2),
        _it("A", "Gate", 50, 0, 3),
        _it("A", "Dropped activity", 80, 20, 4),
    ]
    current = [
        _it("A", "Moves", 5, 40, 2),
        _it("A", "Gate", 50, 0, 3),
        _it("A", "Added", 90, 10, 5),
    ]
    doc = oc.compare_onepager_docs(_doc(prior, "p.xlsx"), _doc(current, "c.xlsx"))
    lay = oc.build_compare_layout(doc, TODAY, "T")
    shown = {p.name: (p.label, p.start_label, p.finish_label) for p in lay.items}
    assert shown == {
        "Moves": ("Moves", "1/9/27", "2/18/27"),  # CURRENT start and finish, not the prior's
        "Gate": ("Gate (2/23/27)", "", ""),  # a milestone: its one label, its one date
        "Added": ("Added", "4/4/27", "4/14/27"),
        "Dropped activity": ("Dropped activity", "3/25/27", "4/14/27"),  # its PRIOR dates
    }
    assert all(p.delta == "" for p in lay.items)
    monkeypatch.setattr(op, "DATE_RUNS", False)
    was = oc.build_compare_layout(doc, TODAY, "T")
    labels = {p.name: p.label for p in was.items}
    assert labels == {
        "Moves": "Moves (1/9/27 \u2013 2/18/27)",  # CURRENT start and finish, not the prior's
        "Gate": "Gate (2/23/27)",  # a milestone: its one date
        "Added": "Added (4/4/27 \u2013 4/14/27)",
        "Dropped activity": "Dropped activity (3/25/27 \u2013 4/14/27)",  # its PRIOR dates
    }
    assert not any(p.start_label or p.finish_label for p in was.items)


def _placement_items() -> list[OnePagerItem]:
    long_name = "Environmental qualification campaign for the propulsion module flight unit"
    return [
        _it("A", "Early bar", 0, 20, 2),  # room on the right
        _it("A", "Late bar", 330, 20, 3),  # no room on the right: left of it
        _it("B", "Complete span of nearly everything", 2, 346, 4, True),  # neither side: inside
        _it("C", long_name, 170, 0, 5),  # a milestone mid-chart, a label longer than either side
        _it("D", "Anchor", 0, 350, 6),
    ]


def test_a_label_goes_right_then_left_then_inside_then_under_its_shape() -> None:
    """D6, as rewritten by the plan attack (A7): no label is clipped and none leaves the chart.
    On the tree this stage started from the last two labels ran left, over the swimlane names
    (``clipped``, a flag no painter read)."""
    items = _placement_items()
    lay = op.build_layout(items, TODAY, "T")
    by = {p.name: p for p in lay.items}
    right, left, inside, under = (by[i.name] for i in items[:4])
    assert right.label_anchor == "start" and right.label_x > right.x1 and not right.lines
    assert left.label_anchor == "end" and left.label_x < left.x0 and not left.inside
    # inside ANY bar when neither side has the room — a complete one too, its check BESIDE it
    assert inside.inside and inside.done and inside.x0 < inside.label_x
    assert inside.label_x + inside.label_w <= inside.x1
    assert inside.done_x is not None and inside.done_x - inside.done_r >= inside.x1
    # rows of its own, directly under the shape: lines INSTEAD of the label, a row lower
    assert under.lines == [under.label] and not under.inside and under.label_anchor == "start"
    # RE-DERIVED 2026-12-01 (ADR-0545, the lead's finding): it stood one row PITCH under its
    # shape (under.y + lay.row_h, 66 pt on this slide of six rows; 79 on five until LODESTAR 2.9,
    # when two of its items shared one); now just under the ink of
    # its row — half the 27.2-pt bar, the 3-pt label gap, the label's halo and its rise
    assert lay.row_h > 65 and lay.bar_h == pytest.approx(27.2) and lay.label_pt == 14.0
    assert under.label_y == pytest.approx(under.y + 13.6 + 3.0 + (0.21 + 0.45) * 14.0)
    assert lay.lanes[under.lane].rows == 2  # its swimlane took the row
    for p in lay.items:
        assert p.label_y == pytest.approx(p.y) or p.lines, p.name  # only such a label moves
        x0 = p.label_x - p.label_w if p.label_anchor == "end" else p.label_x
        assert lay.x0 - 1.01 <= x0 and x0 + p.label_w <= lay.x1 + 1.01, p.name
        assert p.label_w >= om.text_width(p.label, lay.label_pt, om.SANS_400) - 0.01 or p.lines
    assert faults(lay, expect=_expect(items)) == []


def test_a_label_wider_than_the_chart_is_wrapped_onto_rows_of_its_own_whole() -> None:
    name = " ".join(f"word{n:02d}" for n in range(60))  # 419 characters
    items = [
        _it("A", name, 100, 0, 2),
        _it("A", "Other", 0, 200, 3),
        _it("B", "Below it", 90, 30, 4),
    ]
    lay = op.build_layout(items, TODAY, "T")
    p = next(q for q in lay.items if q.name == name)
    assert len(p.lines) >= 2 and " ".join(p.lines) == p.label and p.label.startswith(name)
    assert lay.label_pt == op.LABEL_MAX  # no slide-wide cap: one long label shrinks nothing
    width = max(om.text_width(line, lay.label_pt, om.SANS_400) for line in p.lines)
    assert width <= lay.x1 - lay.x0 and p.label_w >= width - 0.01
    assert lay.x0 <= p.label_x and p.label_x + p.label_w <= lay.x1
    # the rows it takes hold all its lines: the last line no lower than a row's own label
    last = p.label_y + (len(p.lines) - 1) * 1.2 * lay.label_pt
    rows = lay.lanes[p.lane].rows
    assert last <= lay.lanes[p.lane].y0 + 2.5 + (rows - 0.5) * lay.row_h + 0.01
    assert faults(lay, expect=_expect(items)) == []


def test_mutation_without_rows_of_its_own_the_label_is_back_on_the_swimlane_names(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """The contract's second twin, in the form the attack left it (there is no label cap to
    remove): the last resort taken away — the label end-anchored left of its shape whatever
    room there is, as the old rule did. The oracle names what it lands on."""
    real = op.place_label

    def clipped(label: str, left: float, right: float, *args: object, **kw: object) -> op.LabelSpot:
        spot = real(label, left, right, *args, **kw)  # type: ignore[arg-type]
        if spot.below is None:
            return spot
        return op.LabelSpot(
            "end", left - 3, left - 3 - spot.width, right, False, None, 0.0, spot.width
        )

    items = _placement_items()
    monkeypatch.setattr(op, "place_label", clipped)
    found = faults(op.build_layout(items, TODAY, "T"))
    assert found and {f.kind for f in found} & {"off_slide", "text_on_text", "label_on_glyph"}
    assert any("Environmental qualification" in f.detail for f in found)


def test_a_removed_rows_tag_stays_on_its_shapes_row_when_its_label_goes_under() -> None:
    long_name = "Environmental qualification campaign for the propulsion module flight unit two"
    prior = [_it("A", long_name, 170, 0, 2), _it("A", "Anchor", 0, 350, 3)]
    current = [_it("A", "Anchor", 0, 350, 3)]
    doc = oc.compare_onepager_docs(_doc(prior, "p.xlsx"), _doc(current, "c.xlsx"))
    lay = oc.build_compare_layout(doc, TODAY, "T")
    gone = next(p for p in lay.items if p.status == oc.REMOVED)
    # RE-DERIVED 2026-12-01 (ADR-0545, the lead's finding): one row PITCH under the ghost was
    # 138.8 pt on this slide of two rows — the largest drop of the whole seeded population. Now
    # just under the row's ink: half the 27.2-pt bar, 3 pt, the halo and rise of a 14-pt label
    assert lay.row_h > 138 and lay.bar_h == pytest.approx(27.2) and lay.label_pt == 14.0
    assert gone.lines and gone.label_y == pytest.approx(gone.y + 13.6 + 3.0 + 0.66 * 14.0)
    assert gone.badge == "REMOVED" and gone.badge_x >= gone.ghost_x0  # beside the ghost, on ITS row
    assert lay.x0 <= gone.badge_x and gone.badge_x + gone.badge_w <= lay.x1 + 1.01
    assert faults(lay) == []


# ── D6: capacity is rows; the last rows of the sheet are left off, by name ─────────────────────


def _stack(lanes: int, per_lane: int) -> list[OnePagerItem]:
    """``per_lane`` activities per swimlane that all overlap: each needs a row of its own."""
    return [
        _it(f"Lane {i % lanes}", f"Row {i:03d}", i % 3, 60, i + 2) for i in range(lanes * per_lane)
    ]


# RE-DERIVED ON PURPOSE (ADR-0545, review of 2026-12-01, V2's F5): one swimlane holds 115 rows,
# where it held 116. The data-date caption's zone grew 6.3 -> 7.5 so that the caption clears the
# legend's rule and its "Data date" symbol (it lay on the rule on every slide); the 1.2 pt come
# out of the lane area, and floor(416.5 / 3.6) is 115 where floor(417.7 / 3.6) was 116. Eight
# swimlanes (102) and sixteen (86) did not move.
@pytest.mark.parametrize(("lanes", "capacity"), [(1, 115), (8, 102), (16, 86)])
def test_capacity_is_the_rows_the_lane_area_holds_at_the_smallest_size(
    lanes: int, capacity: int
) -> None:
    """Plan attack A8, reproduced on the new tree: floor(lane area / 3.6) — 115 rows for one
    swimlane, 102 for eight, 86 for sixteen (the first was 116 until the caption's zone,
    ``CAPTION_ZONE``, had to clear the legend: see above). One row more is one row left off,
    never an overflow. (A8's fourth figure, 40 one-row swimlanes, is gone on purpose: forty
    legend chips needed a third row, and the legend's rows come out of the same sum — the test
    after next.)"""
    area = (op.LANES_Y1 - op.LANES_Y0) - lanes * 5.0 - (lanes - 1) * 2.0
    assert math.floor((area + 0.01) / op.EMERGENCY[0]) == capacity
    per_lane = capacity // lanes
    exact = _stack(lanes, per_lane)
    lay = op.build_layout(exact, TODAY, "T")
    assert lay.left_off == [] and len(lay.items) == lanes * per_lane
    over = [*exact, *(_it(f"Lane {k}", f"Extra {k}", 1, 60, 900 + k) for k in range(lanes))]
    lay = op.build_layout(over, TODAY, "T")
    assert len(lay.items) + len(lay.left_off) == len(over) and lay.left_off
    assert len(lay.items) <= capacity
    assert max(ln.y1 for ln in lay.lanes) <= lay.legend_y0 - op.CAPTION_ZONE + 0.01
    assert max(p.y for p in lay.items) < lay.lanes_y1
    assert faults(lay, expect=_expect(over)) == []


def test_what_is_left_off_is_the_end_of_the_sheet_named_counted_and_kept_out_of_the_links() -> None:
    items = _stack(8, 16)  # 128 rows; eight swimlanes hold 102
    links = [op.Link(op.keyed(items)[0].key, op.keyed(items)[-1].key)]
    lay = op.build_layout(items, TODAY, "T", "Prepared 2027-03-01", links=links)
    kept = len(lay.items)
    assert [p.name for p in sorted(lay.items, key=lambda p: p.name)] == [
        i.name for i in items[:kept]
    ]
    assert [s.split(" · ")[1].split(" (")[0] for s in lay.left_off] == [
        i.name for i in items[kept:]
    ]
    first = items[kept]
    assert lay.left_off[0] == (
        f"{first.lane} · {first.name} ({op.mdy(first.start)} to {op.mdy(first.finish)}, "
        f"row {first.row})"
    )
    n = len(lay.left_off)
    assert lay.subtitle == f"Prepared 2027-03-01 · {n} rows left off (does not fit one slide)"
    assert lay.subtitle_lines == [lay.subtitle]
    assert sum("does not fit one slide" in note for note in lay.notes) == 1
    listed = next(note for note in lay.notes if note.startswith("left off the slide"))
    assert all(line in listed for line in lay.left_off)
    assert lay.links == [] and "is left off the slide" in lay.link_notes[0]


def test_whole_swimlanes_are_left_off_and_the_risks_before_any_item() -> None:
    items = [_it(f"Swimlane {i:02d}", f"Item {i:02d}", 3 * i, 20, i + 2) for i in range(60)]
    lay = op.build_layout(items, TODAY, "T")
    assert len(lay.lanes) < 60 and [ln.name for ln in lay.lanes] == [
        i.lane for i in items[: len(lay.lanes)]
    ]
    assert len(lay.left_off) == 60 - len(lay.lanes)
    assert all(e.label != items[-1].lane for e in lay.legend)  # no chip for a band not drawn

    @dataclasses.dataclass(frozen=True)
    class Risk:
        lane: str
        name: str
        date: dt.date
        prob: str
        row: int
        key: str

    full = _stack(1, 115)  # one swimlane's capacity (116 until 2026-12-01: see the test above)
    risks = [
        Risk("Lane 0", f"Risk {k}", T0 + dt.timedelta(days=10 + k), "high", k + 2, f"r{k}")
        for k in range(3)
    ]
    lay = op.build_layout(full, TODAY, "T", risks=risks, risk_impacts={})
    assert len(lay.items) == 115 and not any(p.kind == "risk" for p in lay.items)
    assert lay.left_off == [
        f"risk: Lane 0 · Risk {k} (1/{14 + k}/27, row {k + 2})" for k in range(3)
    ]


def test_mutation_a_legend_left_out_of_the_capacity_sum_puts_bands_under_it(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """The legend takes the rows it needs and the swimlanes get what is left — the trial layout
    counts both. Twin: the zone sized as if the legend were one row. The oracle names the bands
    (or the texts) that then meet the legend."""
    names = [f"Swimlane number {i:02d} with a long descriptive name" for i in range(34)]
    items = [_it(n, f"Item {i:02d}", 5 * i, 20, i + 2) for i, n in enumerate(names)]
    lay = op.build_layout(items, TODAY, "T")
    rows = sorted({e.y for e in lay.legend})
    assert len(rows) > 2 and lay.legend_y0 < op.LEGEND_Y0  # the zone grew upward
    assert lay.lanes_y1 <= lay.legend_y0 - op.CAPTION_ZONE + 0.01
    assert faults(lay, expect=_expect(items)) == []
    monkeypatch.setattr(op, "legend_zone", lambda entries, x_right: (5.0, op.LEGEND_Y0))
    found = by_kind(faults(op.build_layout(items, TODAY, "T")))
    assert set(found) & {"off_slide", "shape_off_slide"}, found  # rows run off the bottom again


def test_capacity_prefix_returns_the_longest_prefix_that_was_tried_and_fits() -> None:
    for total, limit in ((1, 0), (1, 1), (10, 3), (117, 116), (500, 0), (500, 499), (64, 64)):
        calls: list[int] = []

        def fits(k: int, limit: int = limit, calls: list[int] = calls) -> bool:
            calls.append(k)
            return k <= limit

        assert op.capacity_prefix(total, fits) == min(limit, total)
        assert len(calls) <= 2 + math.ceil(math.log2(total + 1))
        assert limit == 0 or min(limit, total) in calls  # the answer itself was tried


# ── D6: the legend, the title and the data-date line ──────────────────────────────────────────


def test_the_legends_size_is_the_size_its_positions_were_computed_at() -> None:
    """The legend bug of the recon (X3): past two rows the entries were placed at 5.0 pt and the
    layout returned 4.25 — and the rows ran off the bottom of the slide. The size returned is
    the size used; the rows are pitched by it; the last row's ink stays above the footer."""
    names = [f"Swimlane number {i:02d} with a long descriptive name" for i in range(24)]
    items = [_it(n, f"Item {i:02d}", 5 * i, 20, i + 2) for i, n in enumerate(names)]
    for lay in (
        op.build_layout(items, TODAY, "T"),
        oc.build_compare_layout(
            oc.compare_onepager_docs(_doc(_moved(items), "p.xlsx"), _doc(items, "c.xlsx")),
            TODAY,
            "T",
        ),
    ):
        pt, rows = lay.legend_pt, sorted({e.y for e in lay.legend})
        assert pt == op.LEGEND_SIZES[-1] == 5.0 and len(rows) > 2
        assert rows[0] == pytest.approx(lay.legend_y0 + 6.0)
        assert all(b - a == pytest.approx(pt + 4.5) for a, b in pairwise(rows))
        assert rows[-1] + 0.2 * pt <= op.LEGEND_FLOOR + 0.01 < lay.h
        right = getattr(lay, "summary_x1", lay.x1)
        by_row: dict[float, list[op.LegendEntry]] = {}
        for e in lay.legend:
            by_row.setdefault(e.y, []).append(e)
        for entries in by_row.values():
            for a, b in pairwise(entries):
                ink = om.text_width(a.label, pt, om.SANS_400)
                assert a.x + 13 + ink <= b.x - 5, (
                    a.label,
                    b.label,
                )  # the text ends before the next symbol
            assert entries[-1].x + 13 + om.text_width(entries[-1].label, pt, om.SANS_400) <= right
        assert [e.label for e in lay.legend if e.kind == "lane"] == names


def test_mutation_a_legend_placed_at_another_size_than_the_one_returned_is_caught(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    real = op.place_legend
    monkeypatch.setattr(op, "place_legend", lambda e, pt, y0, x: real(e, pt + 0.75, y0, x))
    names = [f"Swimlane number {i:02d} with a long descriptive name" for i in range(24)]
    lay = op.build_layout([_it(n, "x", 5 * i, 20, i + 2) for i, n in enumerate(names)], TODAY, "T")
    rows = sorted({e.y for e in lay.legend})
    assert rows[1] - rows[0] != pytest.approx(lay.legend_pt + 4.5)  # what the test above pins


def _file_title(chars: int) -> str:
    words = "Integrated_Master_Schedule_Propulsion_Avionics_Ground_Systems_Qualification_Rev"
    stem = (words * 4)[: chars // 2 - 2]
    return f"{stem} → {stem}"


def test_the_title_steps_down_then_wraps_and_the_subtitle_fits_under_it() -> None:
    """LODESTAR's default Compare title is two file names: 148 characters measured 1,228 pt
    wide on a 960-pt slide (recon X3). The title steps down to stay on one line, then wraps; the
    subtitle wraps under it; nothing is cut and nothing leaves the zone above the year band."""
    items = _named("Dallas", "Crew Life")
    short = op.build_layout(items, TODAY, "Program review", "Prepared 2027-03-01")
    assert (short.title_pt, short.title_lines, short.title_y) == (15.0, ["Program review"], 24.0)
    assert (short.sub_pt, short.subtitle_lines, short.sub_y) == (6.2, ["Prepared 2027-03-01"], 35.0)
    subtitle = (
        "Prior " + "p" * 100 + ".xlsx → current " + "c" * 100 + ".xlsx · " + "3 slipped · " * 12
    )
    seen = set()
    for chars in (100, 148, 190, 250):
        title = _file_title(chars)
        lay = op.build_layout(items, TODAY, title, subtitle)
        seen.add((len(lay.title_lines), lay.title_pt < 15.0))
        assert "".join("".join(lay.title_lines).split()) == "".join(title.split())
        assert "".join("".join(lay.subtitle_lines).split()) == "".join(subtitle.split())
        for line in lay.title_lines:
            assert 14.0 + om.text_width(line, lay.title_pt, om.DISPLAY_600) <= 944.0 + 0.01
        for line in lay.subtitle_lines:
            assert 14.0 + len(line) * 0.6 * lay.sub_pt <= 944.0 + 0.01
        last_title = lay.title_y + (len(lay.title_lines) - 1) * 1.2 * lay.title_pt
        assert (
            last_title + 0.2 * lay.title_pt < lay.sub_y - 0.8 * lay.sub_pt
        )  # title above subtitle
        end = lay.sub_y + ((len(lay.subtitle_lines) - 1) * 1.2 + 0.2) * lay.sub_pt
        assert end <= op.YEAR_Y0 and lay.title_y - 0.8 * lay.title_pt >= 9.0  # inside the zone
        assert faults(lay, expect=_expect(items, title)) == []
    assert seen >= {(1, True), (2, True)}  # one line stepped down, and two lines


def test_mutation_an_unfitted_title_runs_off_the_slide_and_is_named(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def unfitted(title: str, subtitle: str) -> op.Header:
        return op.Header(15.0, [title], 24.0, 6.2, [subtitle], 35.0)

    monkeypatch.setattr(op, "fit_header", unfitted)
    lay = op.build_layout(_named("Dallas"), TODAY, _file_title(148), "s")
    found = faults(lay)
    assert [f.kind for f in found] == ["off_slide"] and "title:0" in found[0].detail


def _crossing_items() -> list[OnePagerItem]:
    return [
        _it("A", "Crossed by the line", 0, 10, 2),  # its label spans the data date
        _it("B", "Far right", 300, 20, 3),
        _it("C", "Also crossed", 20, 0, 4),
        _it("D", "Clear of it", 200, 0, 5),
    ]


def test_the_data_date_line_is_broken_where_it_would_cross_a_text() -> None:
    """The line was painted OVER the labels (critic 1f: through the E of "MET On-Dock" on the
    operator's own six rows). The layout now says where it must not be drawn."""
    items = _crossing_items()
    lay = op.build_layout(items, T0 + dt.timedelta(days=45), "T")
    today_x = lay.today_x
    assert today_x is not None

    def crossed(p: op.Placed) -> bool:
        x0 = p.label_x - p.label_w if p.label_anchor == "end" else p.label_x
        return x0 - 0.5 < today_x < x0 + p.label_w + 0.5

    hit = [p for p in lay.items if crossed(p)]
    assert {p.name for p in hit} == {"Crossed by the line", "Also crossed"}
    for p in hit:  # a gap covers the label's whole box: 0.45 em above its centre, 0.55 below
        top, bottom = p.y - 0.45 * lay.label_pt, p.y + 0.55 * lay.label_pt
        assert any(a <= top and b >= bottom for a, b in lay.today_gaps), (p.name, lay.today_gaps)
    for p in lay.items:  # each of these is on a row of its own: no gap where nothing is crossed
        if not crossed(p):
            assert not any(a < p.y < b for a, b in lay.today_gaps), p.name
    # the line also crosses a month's label in the header: that row of the header is a gap too
    assert (lay.year_y1, lay.mon_y1) in lay.today_gaps and len(lay.today_gaps) == 3
    assert lay.today_gaps == sorted(lay.today_gaps)
    assert all(b0 > a1 for (_a0, a1), (b0, _b1) in pairwise(lay.today_gaps))
    assert all(lay.year_y0 <= a < b <= lay.lanes_y1 for a, b in lay.today_gaps)
    assert faults(lay, expect=_expect(items)) == []


def test_mutation_without_the_gaps_the_line_on_a_label_is_named(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(op, "line_gaps", lambda x, boxes: [])
    found = faults(op.build_layout(_crossing_items(), T0 + dt.timedelta(days=45), "T"))
    assert {f.kind for f in found} == {"today_line_on_label", "today_line_on_text"}
    assert sum(f.kind == "today_line_on_label" for f in found) == 2
    assert any("Crossed by the line" in f.detail for f in found)


def test_the_caption_clears_the_legend_and_the_last_band() -> None:
    """RE-DERIVED ON PURPOSE (ADR-0545, review of 2026-12-01, V2's F5). This test measured the
    caption against a 6-pt CHIP and passed at 6.3 — while the caption's slashes lay on the
    legend's rule on every slide, and on the "Data date" entry's symbol whenever the caption
    stood over it: that symbol is a stroke 8 pt tall, the only one that reaches above the rule.
    It now measures against what is drawn — the rule's stroke and that symbol."""
    lay = op.build_layout(_named("Dallas", "Crew Life"), TODAY, "T")
    top, bottom = lay.today_label_y - 0.8 * 6.0, lay.today_label_y + 0.2 * 6.0  # a 6-pt caption
    assert lay.lanes_y1 < top  # clear of the last band
    today = next(e for e in lay.legend if e.kind == "today")
    symbol_top = today.y - 2.5 - 4.0  # its stroke: 8 tall, centred 2.5 above the text's baseline
    assert symbol_top == pytest.approx(lay.legend_y0 - 0.5)  # half a point ABOVE the rule
    assert bottom == pytest.approx(symbol_top - 0.3)  # 0.3 pt of air (it was 0.9 INSIDE it)
    assert bottom < lay.legend_y0 - 0.35  # and above the rule's own stroke (0.7 pt wide)
    assert pytest.approx(op.LEGEND_Y0 - op.CAPTION_ZONE) == op.LANES_Y1 and op.CAPTION_ZONE == 7.5


# ── D6: every shape stays in its own row at the smallest sizes ────────────────────────────────


def _dense_pair() -> oc.CompareDoc:
    """Eight swimlanes of twelve rows — every item overlaps every other, so each needs a row
    and the rows are at the smallest sizes — of milestones that moved (a ghost diamond, a move
    arrow), complete items (a check) and bars: the shapes that used to reach the labels of the
    rows above and below them (oracle stage, finding 1)."""
    current, prior = [], []
    for i in range(96):
        days = 0 if i % 3 == 0 else 45
        it = _it(f"Lane {i % 8:02d}", f"Item {i:03d}", 100 + i % 7, days, i + 2, i % 4 == 0)
        current.append(it)
        shift = dt.timedelta(days=(i % 5) * 6 - 9)
        prior.append(dataclasses.replace(it, start=it.start - shift, finish=it.finish - shift))
    return oc.compare_onepager_docs(_doc(prior, "p.xlsx"), _doc(current, "c.xlsx"))


def test_at_the_smallest_sizes_every_shape_stays_inside_its_own_row() -> None:
    lay = oc.build_compare_layout(_dense_pair(), TODAY, "T")
    assert lay.row_h < 4.5 and lay.label_pt == pytest.approx(op.EMERGENCY[1]) and not lay.left_off
    reach = lay.row_h - 0.55 * lay.label_pt  # the label of the row above ends there
    assert any(p.ghost_milestone for p in lay.items) and any(p.done for p in lay.items)
    arrows = [p for p in lay.items if p.arrow_x0 is not None]
    assert len(arrows) > 20 and lay.arrow_head < oc.ARROW_HEAD
    for p in lay.items:
        assert p.ms <= 2 * reach and p.ghost_ms <= 2 * reach, p.name  # was 6 pt in a 3.6-pt row
        assert not p.done or p.done_r <= reach, p.name
        if p.arrow_x0 is not None:
            assert p.y - p.arrow_y + max(lay.arrow_head, oc.MOVE_W) / 2 <= reach + 1e-6, p.name
    assert faults(lay) == []


def test_on_a_roomy_slide_the_shapes_are_the_sizes_they_always_were() -> None:
    prior = [_it("A", "Slips", 0, 30, 2), _it("A", "Gate", 100, 0, 3, True)]
    current = [_it("A", "Slips", 0, 60, 2), _it("A", "Gate", 130, 0, 3, True)]
    lay = oc.build_compare_layout(
        oc.compare_onepager_docs(_doc(prior, "p.xlsx"), _doc(current, "c.xlsx")), TODAY, "T"
    )
    slips, gate = (next(p for p in lay.items if p.name == n) for n in ("Slips", "Gate"))
    assert lay.arrow_head == oc.ARROW_HEAD == 1.8
    assert slips.arrow_y == pytest.approx(slips.y - lay.bar_h / 2 - oc.ARROW_LIFT)
    assert gate.ms == pytest.approx(lay.ms) and gate.done_r == pytest.approx(0.55 * lay.label_pt)


def test_mutation_shapes_let_out_of_their_rows_land_on_the_labels_beside_them(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(op, "row_reach", lambda row_h, label_pt: 10.0)
    monkeypatch.setattr(oc, "row_reach", lambda row_h, label_pt: 10.0)
    # lead note (LODESTAR 2.9): the pair was ``_dense_pair``; with two items a row at most none of
    # its shapes is nearer a date run than the run's own bar any more. The population's dense pair
    # names all four kinds
    dense = page_space_population.compare_cases()[167]
    assert dense.ident == "compare-167-dense"

    def broken() -> dict[str, int]:
        return by_kind(faults(page_space_population.build(dense)[0]))

    found = broken()
    # RE-DERIVED (ADR-0545, review of 2026-12-01): the oracle gained ``label_not_by_own_shape``
    # (a label is nearest its own CURRENT shape). A diamond let out of its row is also NEARER
    # the label beside it than that label's own shape, so the same break is now named twice —
    # it was ``{"label_on_glyph"}`` alone while the oracle had no such rule. Still nothing else.
    assert found.get("label_on_glyph", 0) > 10, found
    # MOVED BY NAME (LODESTAR 2.4, D1, 2026-12-02 — dates at the bar): the set was
    # ``{"label_on_glyph", "label_not_by_own_shape"}``. A bar's two dates are texts beside it
    # now, so a shape let out of its row lands on THEM as it lands on a label, and the oracle
    # names that by the date run's own two classes — the twins of the two above. Still nothing
    # else; with the switch off the set is the one it was (asserted below).
    assert found.get("date_run_on_glyph", 0) > 10, found
    assert set(found) == {
        "label_on_glyph",
        "label_not_by_own_shape",
        "date_run_on_glyph",
        "date_run_nearer_other_shape",
    }, found
    monkeypatch.setattr(op, "DATE_RUNS", False)
    was = broken()
    assert was.get("label_on_glyph", 0) > 10, was
    assert set(was) == {"label_on_glyph", "label_not_by_own_shape"}, was


def test_past_the_last_floor_the_label_follows_the_row_instead_of_dropping_to_the_minimum() -> None:
    """With both dates on every label more lists pass the last floor (5.5-pt rows, 4.2-pt
    labels). There the sizes used to restart from the cap and land on the 3.4-pt minimum
    whatever the rows turned out to be (this list: 3.4-pt labels in 6.3-pt rows); they now
    carry on from the last floor, the label in the last floor's proportion to its row. (Lead note:
    11 swimlanes of ten; 14 of 14 until LODESTAR 2.9, which now leave rows off.)"""
    items: list[OnePagerItem] = []
    for li in range(11):
        for k in range(10):
            start = (k * 37 + li * 11) % 600
            days = 0 if (k + li) % 4 == 0 else 20 + (k * 13) % 90
            name = f"Item {li}-{k} work"
            items.append(_it(f"Lane {li}", name, start, days, len(items) + 2, k % 5 == 0))
    lay = op.build_layout(items, TODAY, "T")
    assert not lay.left_off and op.EMERGENCY[0] <= lay.row_h < op.FLOORS[-1][0]
    assert op.EMERGENCY[1] < lay.label_pt < op.FLOORS[-1][1]
    ratio = op.FLOORS[-1][1] / op.FLOORS[-1][0]
    # (the label is sized from the height the rows were packed at, a few percent under the pitch)
    assert 0.95 * lay.row_h * ratio <= lay.label_pt <= lay.row_h * ratio + 0.01
    assert faults(lay, expect=_expect(items)) == []


# ── D3: the CHANGE SUMMARY box ────────────────────────────────────────────────────────────────


def _row(name: str, status: str, finish_delta: int | None = None, **over: object) -> oc.CompareRow:
    ms = bool(over.pop("milestone", False))
    a, b = D(2027, 3, 1), D(2027, 3, 1) if ms else D(2027, 4, 1)
    moved = dt.timedelta(days=finish_delta or 0)
    base = oc.CompareRow(
        "L",
        name,
        status,
        None if status == oc.ADDED else a - (moved if ms else dt.timedelta(0)),
        None if status == oc.ADDED else b - moved,
        None if status == oc.REMOVED else a,
        None if status == oc.REMOVED else b,
        None if status in (oc.ADDED, oc.REMOVED) else (finish_delta or 0 if ms else 0),
        None if status in (oc.ADDED, oc.REMOVED) else finish_delta or 0,
        None if status == oc.ADDED else 2,
        None if status == oc.REMOVED else 2,
        None if status == oc.ADDED else ms,
        None if status == oc.REMOVED else ms,
        None,
        None,
    )
    return dataclasses.replace(base, **over)  # type: ignore[arg-type]


def test_a_change_line_is_the_change_logs_sentence_without_its_dates() -> None:
    cases = {
        "Boots 2: finish +48 cal d": _row("Boots 2", oc.SLIPPED, 48),
        "CDR: moved +46 cal d": _row("CDR", oc.SLIPPED, 46, milestone=True),
        "Early: finish \u22127 cal d": _row("Early", oc.PULLED_IN, -7),
        "Shift: start +5 cal d": _row(
            "Shift", oc.START_MOVED, 0, start_delta_days=5, prior_start=D(2027, 2, 24)
        ),
        "New name (was “Old name”)": _row("New name", oc.UNCHANGED, prior_name="Old name", uid="7"),
        "BOOTS (was “boots”)": _row("BOOTS", oc.UNCHANGED, prior_name="boots", uid="8"),
        "Renamed (was “Before”): finish +3 cal d": _row(
            "Renamed", oc.SLIPPED, 3, prior_name="Before", uid="9"
        ),
        "Rehomed: swimlane was “Dallas”": _row(
            "Rehomed", oc.UNCHANGED, prior_lane="Dallas", uid="10"
        ),
        "Fresh: new": _row("Fresh", oc.ADDED),
        "Gone: removed": _row("Gone", oc.REMOVED),
        "Twin: duplicate name": _row("Twin", oc.AMBIGUOUS),
    }
    for line, row in cases.items():
        assert oc.summary_line(row) == line, oc.row_changes(row)
        assert oc.row_changes(row), line  # each IS an entry of the change log
        assert not re.search(r"\d+/\d+/\d+", line)  # the dates stay with the label and the table
    assert (
        oc.summary_line(_row("Steady", oc.UNCHANGED))
        == ""
        == "".join(oc.row_changes(_row("Steady", oc.UNCHANGED)))
    )


def _lane_rows() -> list[oc.CompareRow]:
    return [
        _row("Small slip", oc.SLIPPED, 4),
        _row("Big slip", oc.SLIPPED, 90),
        _row("Fresh", oc.ADDED),
        _row("Pulled", oc.PULLED_IN, -30),
        _row("New name", oc.UNCHANGED, prior_name="Old name", uid="7"),
        _row("Steady", oc.UNCHANGED),
        _row("Rehomed", oc.SLIPPED, 2, prior_lane="Dallas", uid="9"),
    ]


def test_the_box_lists_renames_first_then_the_largest_finish_move() -> None:
    rows = _lane_rows()
    assert oc.summary_lines(rows) == [
        "New name (was “Old name”)",  # a rename, though its dates did not move at all
        "Rehomed: swimlane was “Dallas”, finish +2 cal d",
        "Big slip: finish +90 cal d",
        "Pulled: finish \u221230 cal d",
        "Small slip: finish +4 cal d",
        "Fresh: new",
    ]
    box = oc._summary_box(oc._summary("L", rows), rows, 0, 100.0, 300.0)
    text = "\n".join(box.lines)
    assert box.pt == 6.0 and (box.x0, box.x1) == (oc.SUMMARY_X0, oc.SUMMARY_X1)
    assert box.lines[0].startswith("slipped 3 · pulled in 1") and "renamed 1" in text
    # LODESTAR 2.6 (the operator's request of 2026-12-18): the counts keep the worst slip AS its
    # own change line, and the task is named once — it is not listed again among the lines (was
    # "worst slip: Big slip (+90 cal d)" in the counts and "Big slip: finish +90 cal d" below)
    assert "worst slip: Big slip: finish +90 cal d" in " ".join(box.lines)
    assert text.count("Big slip") == 1
    order = [
        text.index(key)
        for key in ("worst slip:", "New name (was", "Rehomed:", "Pulled:", "Small slip:", "Fresh:")
    ]
    assert order == sorted(order)
    assert all(len(line) * 0.6 * box.pt <= 113.0 + 0.01 for line in box.lines)
    assert not any(
        line.strip() == "d" or line.endswith(" cal") for line in box.lines
    )  # a figure is whole


def _box_at(rows: list[oc.CompareRow], height: float) -> oc.SummaryBox:
    box = oc._summary_box(oc._summary("L", rows), rows, 0, 100.0, 100.0 + height)
    assert (
        box.pt >= oc.SUMMARY_MIN
        and "…" not in "".join(box.lines)
        and "..." not in "".join(box.lines)
    )
    assert len(box.lines) * box.pt * 1.25 <= height - 1.5 + 0.01  # the lines fit the box's height
    assert all(len(line) * 0.6 * box.pt <= 113.0 + 0.01 for line in box.lines)  # and its width
    return box


def test_a_box_too_small_for_every_line_says_how_many_more_never_an_ellipsis() -> None:
    rows = [*_lane_rows(), *(_row(f"Slip number {n:02d}", oc.SLIPPED, 10 + n) for n in range(20))]
    whole = _box_at(rows, 400.0)
    assert len(oc.summary_lines(rows)) == 26
    assert all(line in " ".join(whole.lines) for line in oc.summary_lines(rows))  # every one
    partial = _box_at(rows, 60.0)
    text = " ".join(partial.lines)
    assert partial.pt == oc.SUMMARY_MIN and partial.lines[-1].endswith("more in the change log")
    more = int(re.fullmatch(r"\+(\d+) more in the change log", partial.lines[-1]).group(1))  # type: ignore[union-attr]
    shown = [line for line in oc.summary_lines(rows) if line in text]
    assert more + len(shown) == len(oc.summary_lines(rows)) and 0 < more < 26
    assert shown == oc.summary_lines(rows)[: len(shown)]  # a prefix of the order: renames first
    assert "New name (was “Old name”)" in text  # the rename is not among the lines dropped
    one = _box_at(rows, 9.0)  # a one-row band at the smallest sizes: a single line
    assert len(one.lines) == 1 and one.lines[0].endswith("+26 in the change log")
    assert _box_at([_row("Steady", oc.UNCHANGED)], 9.0).lines == ["unchanged 1 · no slip"]


def test_a_token_longer_than_a_line_of_the_box_is_broken_not_cut() -> None:
    long_name = "Hyperconnected" * 6  # 84 characters, no space: longer than any line of the box
    rows = [_row(long_name, oc.SLIPPED, 12)]
    box = _box_at(rows, 200.0)
    assert "".join("".join(box.lines).split()).count(long_name) >= 1  # whole, across lines


def test_the_legend_says_what_an_arrow_means_now_that_no_label_shows_a_figure() -> None:
    prior, current = [_it("A", "Slips", 0, 30, 2)], [_it("A", "Slips", 0, 60, 2)]
    lay = oc.build_compare_layout(
        oc.compare_onepager_docs(_doc(prior, "p.xlsx"), _doc(current, "c.xlsx")), TODAY, "T"
    )
    words = {e.kind: e.label for e in lay.legend}
    assert words["slip"] == "Slipped (arrow to the later finish)"
    assert words["pull"] == "Pulled in (arrow to the earlier finish)"
    assert not any("→" in e.label or "←" in e.label for e in lay.legend)  # no glyph a face lacks
