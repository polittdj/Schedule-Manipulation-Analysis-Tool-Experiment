"""The legend, the year label and the data-date caption (ADR-0545, review of 2026-12-01).

Three findings the page-space population passed with ZERO faults — every text box was apart
from every other, and the slide was still wrong:

* F4 — the legend repeated every swimlane's name as a colour chip, and past two legend rows
  every further row of chips came out of the swimlanes: 34 swimlanes drew 33 and left the last
  one OFF the slide, 32 with long names drew 27. Nothing but the chips cost the operator a
  swimlane, and the swimlane column already carries every name on its colour;
* F3 — LODESTAR heads the data-date line with a triangle in the year row. The layout broke the
  LINE where a year label stood under it; the triangle stayed, its tip in the digits;
* F5 — the dated caption under the last swimlane stood with its slashes on the legend's rule on
  every slide, and on the legend's own "Data date" symbol whenever it was over it.

The lead's rulings, pinned here rule by rule (the independent oracle's two new classes,
``marker_on_text`` and ``caption_on_legend``, hold the whole seeded population to F3 and F5 in
``test_onepager_page_space.py``):

1. the swimlane chips LEAVE the legend when keeping them would leave a row off the slide — and
   only then; the slide says so in its notes, a deck in its speaker notes, a PDF on the page
   after the slide (flag F6, ``LEGEND_CHIPS_YIELD``);
2. a year label is placed by the LAYOUT clear of the data-date marker (``years[].label_x``,
   read by all five painters) — moved beside it, or not drawn where its band has no room;
3. the caption's zone holds the caption clear of the rule and of that symbol.

Every list is built here in code (synthetic; the reviewer's cases rebuilt, not copied). RED
FIRST: this module was run against the tree the stage started from (9d0e7da3) and the handover
note records how each test failed there; the load-bearing rules have MUTATION twins (in memory
— the tree is never edited).
"""

from __future__ import annotations

import datetime as dt
import random
from typing import Any

import pytest

from reports.page_space_oracle import PAGES, Expect, by_kind, faults, scene
from schedule_forensics.reports import onepager as op
from schedule_forensics.reports import onepager_compare as oc
from schedule_forensics.reports import pptx as pp
from schedule_forensics.web.onepager import left_off_notice

D = dt.date
TODAY = D(2027, 9, 1)

# ── the reviewer's two many-swimlane cases, rebuilt ───────────────────────────────────────────

_WORDS = [
    "Avionics",
    "Propulsion",
    "Structures",
    "Thermal",
    "Power",
    "Software",
    "Ground",
    "Flight",
    "Mission",
    "Operations",
    "Integration",
    "Verification",
]


def _many_lanes(
    n: int, per: int, caps: bool
) -> tuple[list[op.OnePagerItem], list[op.OnePagerItem]]:
    """``(prior, current)``: ``n`` swimlanes of ``per`` rows each — names of two to four words,
    or (``caps``) ALL CAPITALS of 60 to 90 characters; every finish slipped 0, 21 or 45 days."""
    rng = random.Random(f"ADR-0545 legend {n} {per} {caps}")
    prior: list[op.OnePagerItem] = []
    current: list[op.OnePagerItem] = []
    for i in range(n):
        if caps:
            words = " ".join(rng.choice(_WORDS).upper() for _ in range(12))
            lane = f"LANE {i + 1:02d} {words}"[: rng.choice([60, 75, 90])].rstrip()
        else:
            lane = f"Lane {i + 1:02d} " + " ".join(
                rng.choice(_WORDS) for _ in range(rng.choice([2, 3, 4]))
            )
        for j in range(per):
            start = D(2027, 2, 1) + dt.timedelta(days=rng.randrange(0, 500))
            finish = start + dt.timedelta(days=rng.choice([0, 30, 120]))
            later = finish + dt.timedelta(days=rng.choice([0, 21, 45]))
            name, row = f"Deliverable {i + 1}.{j + 1}", len(prior) + 2
            prior.append(op.OnePagerItem(lane, name, start, finish, row))
            current.append(
                op.OnePagerItem(lane, name, start if start != finish else later, later, row)
            )
    return prior, current


def _doc(items: list[op.OnePagerItem], name: str) -> op.OnePagerDoc:
    return op.OnePagerDoc(name, "S", tuple(op.keyed(items)), (), ())


def _slides(n: int, per: int, caps: bool) -> dict[str, Any]:
    prior, current = _many_lanes(n, per, caps)
    cd = oc.compare_onepager_docs(_doc(prior, "p.xlsx"), _doc(current, "c.xlsx"))
    return {
        "timeline": op.build_layout(current, TODAY, "T"),
        "compare": oc.build_compare_layout(cd, TODAY, "T"),
    }


def _chips(lay: Any) -> list[str]:
    return [e.label for e in lay.legend if e.kind == "lane"]


def _expect(lay: Any, n: int, per: int, caps: bool) -> Expect:
    _prior, current = _many_lanes(n, per, caps)
    lanes = tuple(dict.fromkeys(i.lane for i in current))
    return Expect(lanes, tuple((i.lane, i.name) for i in current), "T", page=PAGES["16x9"])


# ── F4: the chips give way before a row does ──────────────────────────────────────────────────


@pytest.mark.parametrize("slide", ["timeline", "compare"])
@pytest.mark.parametrize(("n", "per", "caps"), [(34, 2, False), (32, 1, True)])
def test_review_f4_every_swimlane_is_drawn_and_the_legend_gives_up_its_chips(
    slide: str, n: int, per: int, caps: bool
) -> None:
    """34 swimlanes drew 33 (two rows left off, five legend rows); 32 with long names drew 27
    (five left off, ten legend rows). Now: every swimlane, no row off, a legend of two rows at
    most — and not one chip."""
    lay = _slides(n, per, caps)[slide]
    assert len(lay.lanes) == n and len(lay.items) == n * per
    assert lay.left_off == [] and "left off" not in lay.subtitle
    assert _chips(lay) == []
    assert lay.legend_y0 == op.LEGEND_Y0 and len({e.y for e in lay.legend}) <= 2
    assert faults(lay, expect=_expect(lay, n, per, caps)) == []


@pytest.mark.parametrize("slide", ["timeline", "compare"])
def test_the_slide_says_its_legend_left_the_chips_out_and_how_many_rows_that_drew(
    slide: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    lay = _slides(34, 2, False)[slide]
    monkeypatch.setattr(op, "LEGEND_CHIPS_YIELD", False)
    kept = _slides(34, 2, False)[slide]
    saved = len(lay.items) - len(kept.items)
    assert saved == len(kept.left_off) >= 2  # the rows the chips used to cost
    assert lay.legend_note == op.legend_chips_note(saved)
    assert lay.notes.count(lay.legend_note) == 1
    assert kept.legend_note == "" and not any("colour chips" in note for note in kept.notes)
    assert op.legend_chips_note(2) == (
        "The legend leaves out the swimlane colour chips on this slide: with them 2 more rows "
        "would be left off it. Every swimlane's name stands on its own colour in the swimlane "
        "column."
    )
    assert "with them 1 more row would be left off it" in op.legend_chips_note(1)


@pytest.mark.parametrize("slide", ["timeline", "compare"])
def test_mutation_with_the_flag_off_the_chips_stay_and_a_swimlane_is_left_off_by_name(
    slide: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    """FLAG F6 is one constant, read by BOTH slides: off, the reviewer's finding is back."""
    monkeypatch.setattr(op, "LEGEND_CHIPS_YIELD", False)
    lay = _slides(34, 2, False)[slide]
    drawn = len(lay.lanes)
    assert drawn < 34 and _chips(lay) == [ln.name for ln in lay.lanes]
    assert len(lay.left_off) == 2 * (34 - drawn)
    assert all(row.startswith("Lane 34 ") for row in lay.left_off[-2:])  # the last swimlane
    assert lay.legend_y0 < op.LEGEND_Y0 and len({e.y for e in lay.legend}) >= 4


@pytest.mark.parametrize("slide", ["timeline", "compare"])
def test_a_slide_that_holds_its_list_with_the_chips_keeps_them_however_many_rows_they_take(
    slide: str,
) -> None:
    """The chips leave ONLY to save a row: 24 swimlanes of one row each need a third legend
    row, the slide still holds every row — and every chip is there."""
    lay = _slides(24, 1, False)[slide]
    assert lay.left_off == [] and lay.legend_note == ""
    assert _chips(lay) == [ln.name for ln in lay.lanes] and len(lay.lanes) == 24
    assert len({e.y for e in lay.legend}) >= 3 and lay.legend_y0 < op.LEGEND_Y0


def _stack(lanes: int, per_lane: int) -> list[op.OnePagerItem]:
    """``per_lane`` activities per swimlane that all overlap: each needs a row of its own."""
    t0 = D(2027, 1, 4)
    return [
        op.OnePagerItem(
            f"Lane {i % lanes}",
            f"Row {i:03d}",
            t0 + dt.timedelta(days=i % 3),
            t0 + dt.timedelta(days=60 + i % 3),
            i + 2,
        )
        for i in range(lanes * per_lane)
    ]


def test_chips_that_cost_no_row_stay_on_a_slide_that_leaves_rows_off() -> None:
    """Three swimlanes, 150 rows: the slide is over capacity, but a legend of one row takes
    nothing from the swimlanes — dropping its chips would draw no more rows, so they stay."""
    lay = op.build_layout(_stack(3, 50), TODAY, "T")
    assert lay.left_off and lay.legend_note == ""
    assert _chips(lay) == ["Lane 0", "Lane 1", "Lane 2"] and lay.legend_y0 == op.LEGEND_Y0


def _crowded(named: str = "Swimlane number {:02d} with a long descriptive name") -> list[Any]:
    """Sixty swimlanes of one row each — more than any legend leaves room for."""
    return [
        op.OnePagerItem(named.format(i), f"Item {i:02d}", D(2027, 1, 4), D(2027, 2, 4), i + 2)
        for i in range(60)
    ]


def test_over_capacity_the_chips_leave_when_that_draws_more_rows_and_the_count_is_exact(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Sixty long-named swimlanes of one row: not even the bare legend's slide holds them all.
    The chips still leave — the slide draws MORE swimlanes without them — and the sentence
    counts exactly the rows that drew; the rows left off are still the END of the sheet."""
    items = _crowded()
    lay = op.build_layout(items, TODAY, "T")
    monkeypatch.setattr(op, "LEGEND_CHIPS_YIELD", False)
    kept = op.build_layout(items, TODAY, "T")
    assert len(lay.lanes) > len(kept.lanes) and _chips(lay) == [] and _chips(kept)
    assert lay.legend_note == op.legend_chips_note(len(lay.lanes) - len(kept.lanes))
    assert [ln.name for ln in lay.lanes] == [i.lane for i in items[: len(lay.lanes)]]
    first = items[len(lay.lanes)]
    assert len(lay.left_off) == 60 - len(lay.lanes)
    assert lay.left_off[0].startswith(f"{first.lane} · {first.name} ")
    assert faults(lay) == []


def test_over_capacity_chips_that_would_draw_no_more_rows_stay() -> None:
    """Sixty SHORT-named swimlanes: the chips of the swimlanes that fit take a third legend
    row, and the slide draws the same 39 swimlanes with them as without — so they stay."""
    lay = op.build_layout(_crowded("Swimlane {:02d}"), TODAY, "T")
    assert lay.left_off and lay.legend_note == ""
    assert _chips(lay) == [ln.name for ln in lay.lanes] and len({e.y for e in lay.legend}) == 3


def test_one_decision_serves_both_slides() -> None:
    """The capacity decision is ONE function (``settle_capacity``): neither layout carries a
    copy of the rule, so the flag and the rule cannot drift apart between the two slides."""
    assert oc.settle_capacity is op.settle_capacity
    assert "LEGEND_CHIPS_YIELD" not in vars(oc)


# ── F4: where it is said — the notice, the deck's notes, the PDF's text ───────────────────────


def test_the_notice_carries_the_sentence_and_never_takes_it_for_the_left_off_lead() -> None:
    lay = _slides(34, 2, False)["compare"]
    lead, gone, rest = left_off_notice(lay)
    assert (lead, gone) == ("", ()) and lay.legend_note in rest
    crowded = op.build_layout(_crowded(), TODAY, "T")
    lead, gone, rest = left_off_notice(crowded)
    assert "does not fit one slide" in lead and "colour chips" not in lead
    assert gone == tuple(crowded.left_off) and crowded.legend_note in rest


def test_the_exports_text_says_it_with_the_rows_left_off_or_alone() -> None:
    alone = _slides(34, 2, False)["timeline"]
    assert pp.left_off_text(alone) == [alone.legend_note]
    crowded = op.build_layout(_crowded(), TODAY, "T")
    text = pp.left_off_text(crowded)
    assert text[0].startswith(f"{len(crowded.left_off)} rows are left off this slide")
    assert text[0].endswith(crowded.legend_note) and text[1:] == crowded.left_off
    plain = op.build_layout(_stack(3, 50), TODAY, "T")  # rows off, the chips in the legend
    assert "colour chips" not in pp.left_off_text(plain)[0]
    assert pp.left_off_text(_slides(24, 1, False)["timeline"]) == []


# ── F3: the year label, clear of the data-date marker ─────────────────────────────────────────

#: Half a four-digit year label as LODESTAR sets it — 7 pt mono (0.6 em a digit), tracked
#: 0.8 — and the least distance from the data-date line to the label's centre: that half, the
#: marker's head (3 pt either side of the line) and 2 pt of air. Written out, not read from the
#: product: the two tests below are what tie them to it.
HALF, CLEAR = 10.0, 15.0


def test_a_year_label_is_its_digits_wide_in_the_widest_face_a_painter_sets_it_in() -> None:
    assert op.year_label_half("2027") == pytest.approx(4 * (7.0 * 0.6 + 0.8) / 2) == HALF
    assert op.year_label_half("2027") + op.TODAY_MARK_HALF + op.YEAR_MARK_GAP == CLEAR


def test_a_year_label_stays_in_the_middle_of_its_band_when_the_marker_is_not_there() -> None:
    band = op.Band(100.0, 400.0, "2027", 0)
    for today_x in (None, 100.0, 250.0 - CLEAR, 250.0 + CLEAR, 399.0):
        assert op.year_labels([band], today_x)[0].label_x == 250.0, today_x
    assert op.year_labels([band], None)[0] == op.Band(100.0, 400.0, "2027", 0, 250.0)


def test_a_year_label_moves_to_the_nearer_side_of_the_marker_that_holds_it() -> None:
    band = op.Band(100.0, 400.0, "2027", 0)
    # the marker just left of the middle: the label goes right of it (the shorter move) ...
    assert op.year_labels([band], 248.0)[0].label_x == pytest.approx(248.0 + CLEAR)
    # ... just right of it: left
    assert op.year_labels([band], 253.0)[0].label_x == pytest.approx(253.0 - CLEAR)
    # and the label's box then stands YEAR_MARK_GAP from the marker's head
    moved = op.year_labels([band], 248.0)[0].label_x
    assert moved is not None and (moved - HALF) - (248.0 + op.TODAY_MARK_HALF) == pytest.approx(2.0)


def test_a_year_label_moved_aside_stays_inside_its_own_band() -> None:
    # a band 60 wide, the marker 12 right of its middle: only the LEFT side holds the label
    band = op.Band(100.0, 160.0, "2027", 0)
    got = op.year_labels([band], 142.0)[0].label_x
    assert got == pytest.approx(142.0 - CLEAR) and got - HALF >= 100.0 + op.YEAR_EDGE
    # the marker 12 left of the middle: only the right side
    got = op.year_labels([band], 118.0)[0].label_x
    assert got == pytest.approx(118.0 + CLEAR) and got + HALF <= 160.0 - op.YEAR_EDGE


def test_a_band_with_no_room_beside_the_marker_draws_no_year_label() -> None:
    narrow = op.Band(100.0, 140.0, "2026", 0)  # 40 wide: the label is 20, the marker's head 6
    assert op.year_labels([narrow], 120.0)[0].label_x is None
    assert op.year_labels([narrow], None)[0].label_x == 120.0  # no marker: it is drawn
    # and a band too narrow for any label draws none, as before (the 18-pt rule)
    assert op.year_labels([op.Band(100.0, 118.0, "2026", 0)], None)[0].label_x is None
    assert op.year_labels([op.Band(100.0, 118.5, "2026", 0)], None)[0].label_x == 109.25


def test_only_the_band_the_marker_stands_in_moves_its_label() -> None:
    bands = [op.Band(100.0, 400.0, "2027", 0), op.Band(400.0, 700.0, "2028", 1)]
    got = op.year_labels(bands, 251.0)
    assert got[0].label_x == pytest.approx(251.0 - CLEAR) and got[1].label_x == 550.0


def _midyear() -> list[op.OnePagerItem]:
    """The reviewer's case: three rows inside 2027, the data date in the middle of the year."""
    return [
        op.OnePagerItem("Ops", "Kickoff", D(2027, 1, 4), D(2027, 1, 4), 2),
        op.OnePagerItem("Ops", "Closeout", D(2027, 12, 28), D(2027, 12, 28), 3),
        op.OnePagerItem("Ops", "Mid work", D(2027, 5, 1), D(2027, 8, 1), 4),
    ]


def _midyear_slides() -> dict[str, Any]:
    items = _midyear()
    cd = oc.compare_onepager_docs(_doc(items, "p.xlsx"), _doc(items, "c.xlsx"))
    today = D(2027, 7, 2)
    return {
        "timeline": op.build_layout(items, today, "T"),
        "compare": oc.build_compare_layout(cd, today, "T"),
    }


@pytest.mark.parametrize("slide", ["timeline", "compare"])
def test_review_f3_the_year_label_stands_beside_the_marker_and_the_line_is_whole_there(
    slide: str,
) -> None:
    lay = _midyear_slides()[slide]
    (band,) = lay.years
    middle = (band.x0 + band.x1) / 2
    assert abs(middle - lay.today_x) < CLEAR  # the marker stands where the label used to be
    assert band.label_x is not None and abs(band.label_x - lay.today_x) == pytest.approx(CLEAR)
    assert band.x0 < band.label_x - HALF and band.label_x + HALF < band.x1
    # nothing breaks the line in the year row any more: the label is not under it
    assert not any(y0 < lay.year_y1 and y1 > lay.year_y0 for y0, y1 in lay.today_gaps)
    assert faults(lay) == []


@pytest.mark.parametrize("slide", ["timeline", "compare"])
def test_mutation_a_year_label_left_in_the_middle_is_named_by_the_oracle(
    slide: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Twin: the layout places every year label as if there were no marker. The line is still
    broken across the label (``today_gaps``) — which is why the old oracle saw nothing — and
    the new class names the triangle that stays."""

    def centred(years: Any, today_x: float | None) -> list[op.Band]:
        return real(years, None)

    real = op.year_labels
    monkeypatch.setattr(op, "year_labels", centred)
    monkeypatch.setattr(oc, "year_labels", centred)
    lay = _midyear_slides()[slide]
    assert any(y0 <= lay.year_y0 and y1 >= lay.year_y1 for y0, y1 in lay.today_gaps)
    found = faults(lay)
    assert [f.kind for f in found] == ["marker_on_text"]
    assert "year:0 '2027'" in found[0].detail


def test_the_oracle_reads_the_year_label_where_the_layout_put_it_or_by_the_old_rule() -> None:
    lay = op.layout_json(_midyear_slides()["timeline"])
    (year,) = [t for t in scene(lay).texts if t.role == "year"]
    assert (year.x0 + year.x1) / 2 == pytest.approx(lay["years"][0]["label_x"])
    del lay["years"][0]["label_x"]  # a layout from before the field: centred in its band
    (year,) = [t for t in scene(lay).texts if t.role == "year"]
    band = lay["years"][0]
    assert (year.x0 + year.x1) / 2 == pytest.approx((band["x0"] + band["x1"]) / 2)
    lay["years"][0]["label_x"] = None  # the layout says: no label
    assert [t for t in scene(lay).texts if t.role == "year"] == []


# ── F5: the caption, clear of the legend's rule and of its data-date symbol ───────────────────


def _caption_over_the_symbol() -> Any:
    """A Compare slide whose data date falls where the legend's "Data date" entry stands: the
    caption is then directly over that entry's symbol."""
    items = _midyear()
    cd = oc.compare_onepager_docs(_doc(items, "p.xlsx"), _doc(items, "c.xlsx"))
    probe = oc.build_compare_layout(cd, D(2027, 7, 2), "T")
    entry = next(e for e in probe.legend if e.kind == "today")
    span = dt.date.fromisoformat(probe.t1) - dt.date.fromisoformat(probe.t0)
    # the day whose x is just left of the symbol, so the caption (3 pt right of the line) covers it
    days = (entry.x - 20.0 - probe.x0) / (probe.x1 - probe.x0) * span.days
    today = dt.date.fromisoformat(probe.t0) + dt.timedelta(days=round(days))
    return oc.build_compare_layout(cd, today, "T")


def test_review_f5_the_caption_clears_the_rule_and_the_legends_own_data_date_symbol() -> None:
    lay = _caption_over_the_symbol()
    entry = next(e for e in lay.legend if e.kind == "today")
    mid = entry.x + 5.0  # the symbol: a stroke at the middle of the 10-pt symbol cell
    assert lay.today_label_anchor == "start" and lay.today_label_x < mid < lay.today_label_x + 50
    foot = lay.today_label_y + 0.2 * 6.0  # the 6-pt caption's box, where its slashes reach
    assert foot <= (entry.y - 2.5 - 4.0) - 0.3 + 1e-6  # 0.3 pt above the symbol's top
    assert foot <= lay.legend_y0 - 0.35 - 0.4  # and above the rule's stroke
    assert lay.today_label_y - 0.8 * 6.0 > lay.lanes_y1  # still clear of the last band
    assert faults(lay) == []


def test_mutation_the_old_zone_puts_the_caption_on_the_rule_and_on_the_symbol(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Twin: the zone as it was (6.3). The oracle names the rule on any slide with a data date
    and, where the caption is over it, the legend's own data-date symbol."""
    monkeypatch.setattr(op, "CAPTION_ZONE", 6.3)
    monkeypatch.setattr(oc, "CAPTION_ZONE", 6.3)
    found = faults(_caption_over_the_symbol())
    assert by_kind(found) == {"caption_on_legend": 2}
    assert "on the legend's rule" in found[0].detail or "on the legend's rule" in found[1].detail
    assert any("on the symbol of legend:" in f.detail for f in found)
    plain = faults(_midyear_slides()["timeline"])
    assert [f.kind for f in plain] == ["caption_on_legend"] and "rule" in plain[0].detail


def test_the_oracle_models_the_data_date_symbol_as_the_stroke_it_is() -> None:
    """Every painter draws the "Data date" entry's symbol ``cy - 4 .. cy + 4`` — 8 pt, where a
    chip is 6 — and it is the only legend symbol that reaches above the rule."""
    lay = _midyear_slides()["compare"]
    sc = scene(lay)
    tops = {
        e.kind: next(g for g in sc.glyphs if g.owner == f"legend:{i}").y0
        for i, e in enumerate(lay.legend)
    }
    assert tops["today"] == pytest.approx(lay.legend_y0 - 0.5)
    assert all(
        top == pytest.approx(lay.legend_y0 + 0.5) for kind, top in tops.items() if kind != "today"
    )
    (rule,) = [g for g in sc.glyphs if g.kind == "rule"]
    assert (rule.x0, rule.x1) == (lay.lane_col_x0, lay.summary_x1)
    assert (rule.y0, rule.y1) == pytest.approx((lay.legend_y0 - 0.35, lay.legend_y0 + 0.35))
    (marker,) = [g for g in sc.glyphs if g.kind == "marker"]
    assert (marker.x0, marker.x1) == pytest.approx((lay.today_x - 3.0, lay.today_x + 3.0))
    assert (marker.y0, marker.y1, marker.form) == (lay.year_y0, lay.year_y0 + 4.0, "tip")


def test_the_markers_ink_is_a_triangle_apex_down_not_its_box() -> None:
    """A text beside the triangle's empty lower corner is not on it; one under its top edge is."""
    lay = op.layout_json(_midyear_slides()["timeline"])
    band = lay["years"][0]
    half = HALF
    # the label's box 2.5 pt from the line: inside the marker's BOX (3 pt), outside its ink at
    # the height of the label's top (the triangle is 0.8 pt wide either side there)
    band["label_x"] = lay["today_x"] + 2.5 + half
    assert "marker_on_text" not in by_kind(faults(lay))
    band["label_x"] = lay["today_x"] + 0.5 + half
    assert by_kind(faults(lay)).get("marker_on_text") == 1
