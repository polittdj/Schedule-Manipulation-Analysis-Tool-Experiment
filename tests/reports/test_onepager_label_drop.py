"""A label on rows of its own stands JUST UNDER its shape's row (ADR-0545).

The lead's finding of 2026-12-01, on a render of the operator's own six rows: "Boots 2
(5/15/28)" was set about 70 pt under its diamond with 50 pt of empty slide between them. The
rows FILL the slide (ADR-0540), and a label "on the next row" was centred one row PITCH under
its shape — 848 such labels in the seeded population, every one exactly a pitch under, up to
138.8 pt. Every box was apart and the label stood under the right shape; nobody could say
whose it was.

The rulings this module pins, rule by rule (the independent oracle's class
``label_far_under_shape`` holds the whole seeded population to them in
``test_onepager_page_space.py``, where it was watched RED on the tree before the fix — 161
faults on 75 Timeline slides, 486 on 197 Compare slides):

1. the first line stands just under the ink of its shape's row: the tallest thing a row can
   hold (:func:`row_ink`), the label gap, the label's halo and the rise of its text;
2. never further than the row pitch it stood at; on rows too small for that NOTHING moves —
   so a slide at capacity is the slide it was;
3. it moves inside the rows already reserved for it: nothing is packed differently (rows, label
   size, rows left off and logic links are the same), a wrapped label keeps its pitch and its
   last line ends no lower than before;
4. both slides — the Timeline and the Compare — by the one function.

Every list is synthetic (the product's own template rows moved, and seeded population cases).
The load-bearing rules have MUTATION twins at the end, in memory — the tree is never edited.
"""

from __future__ import annotations

import dataclasses
import datetime as dt
from typing import Any

import pytest

from reports import page_space_population as pop
from reports.page_space_oracle import by_kind, faults
from reports.test_onepager_label_ghost import OP6, _op6_current
from schedule_forensics.reports import onepager as op
from schedule_forensics.reports import onepager_compare as oc
from schedule_forensics.reports.xlsx import render_xlsx
from schedule_forensics.web import onepager as page_timeline
from schedule_forensics.web import onepager_actions as act
from schedule_forensics.web import onepager_compare as page_compare
from schedule_forensics.web.lodestar_desk import LodestarState

D = dt.date
#: The halo and the rise of an outside label, in em, as every painter draws it: a stroke 0.42
#: em wide in the slide's ground (half of it outside the ink), and a centred run's ink reaching
#: 0.45 em above its centre line. Written down HERE, not read from the layout.
HALO, RISE, GAP = 0.21, 0.45, 3.0


def _slide(kind: str, index: int) -> Any:
    cases = pop.compare_cases() if kind == "compare" else pop.timeline_cases()
    return pop.build(cases[index])[0]


def _op6() -> Any:
    """The lead's slide: the operator's six rows, the CDR renamed and slipped, Boots 2 seven
    weeks late, the sheet in reverse order — through the real intake."""
    files = ("prior.xlsx", "current.xlsx")
    case = pop.Case("drop-op6", "compare", (), D(2027, 5, 15), files, _op6_current(OP6), OP6)
    lay, expect = pop.build(case)
    assert faults(lay, expect=expect) == []
    return lay


def _own(lay: Any) -> list[Any]:
    return [p for p in lay.items if p.lines]


# ── the two functions, rule by rule ───────────────────────────────────────────────────────────


def test_a_rows_ink_is_the_tallest_thing_it_draws_under_its_centre_line() -> None:
    # a roomy slide: 27.2-pt bars, 24.8-pt diamonds, a 7.7-pt check, 14-pt labels — the bar
    assert op.row_ink(27.2, 12.4, 7.7, 14.0) == 13.6
    assert op.row_ink(27.2, 12.4, 7.7, 14.0, tags=True) == 13.6
    # a diamond drawn taller than half the bar (the 3-pt minimum on a 7-pt row): the diamond
    assert op.row_ink(4.76, 3.0, 2.75, 5.0) == 3.0
    # the complete-check's disc, where it is the tallest
    assert op.row_ink(4.0, 2.0, 3.3, 5.0) == 3.3
    # a label set beside a shape on that row: its ink reaches 0.55 em under the centre line
    assert op.row_ink(2.0, 1.0, 1.0, 10.0) == pytest.approx(5.5)
    # ... and on the Compare slide a NEW / REMOVED tag's box, 1.2 em tall about the line
    assert op.row_ink(2.0, 1.0, 1.0, 10.0, tags=True) == pytest.approx(6.0)
    assert (op.TAG_HALF, op.TEXT_DOWN) == (0.6, 0.55)


def test_the_label_stands_the_gap_its_halo_and_its_rise_under_that_ink() -> None:
    # 13.6 + 3 + (0.21 + 0.45) x 14 = 25.84 — whatever the pitch, once the pitch holds it
    for row_h in (26.0, 44.7, 67.1, 138.8):
        assert op.label_drop(row_h, 13.6, 14.0) == pytest.approx(13.6 + GAP + (HALO + RISE) * 14)
    assert op.label_drop(67.1, 13.6, 14.0) == pytest.approx(25.84)
    assert (op.LABEL_GAP, op.LABEL_HALO, op.TEXT_UP) == (GAP, HALO, RISE)
    # NEVER further than the row pitch, where it stood before
    assert op.label_drop(25.0, 13.6, 14.0) == 25.0
    assert op.label_drop(3.6, 2.04, 3.4) == 3.6


def test_on_rows_too_small_for_the_gap_nothing_moves() -> None:
    """Every size the fit steps down to — the three floors and the emergency sizes — is a row
    pitch under the drop: there the label stays one pitch under its shape. And the pitch at
    which a label first moves is 11.4 pt on the Timeline, 12.3 on the Compare slide."""
    for row_h, label_pt in (*op.FLOORS, op.EMERGENCY):
        bar_h, ms_w = row_h * op.BAR_F, row_h * op.MS_F
        reach = op.row_reach(row_h, label_pt)
        ms_half = op.diamond_reserve(ms_w, row_h, label_pt)
        for tags in (False, True):
            ink = op.row_ink(bar_h, ms_half, min(label_pt * op.DONE_F, reach), label_pt, tags=tags)
            assert op.label_drop(row_h, ink, label_pt) == row_h, (row_h, label_pt, tags)

    def moves(row_h: float, tags: bool) -> bool:
        label_pt = min(op.LABEL_MAX, row_h * op.LABEL_F)
        glyph = min(row_h, op.GLYPH_MAX)
        reach = op.row_reach(row_h, label_pt)
        ink = op.row_ink(
            glyph * op.BAR_F,
            op.diamond_reserve(glyph * op.MS_F, row_h, label_pt),
            min(label_pt * op.DONE_F, reach),
            label_pt,
            tags=tags,
        )
        return op.label_drop(row_h, ink, label_pt) < row_h

    assert not moves(11.3, False) and moves(11.5, False)
    assert not moves(12.2, True) and moves(12.4, True)
    assert all(moves(r / 2, t) for r in range(25, 400) for t in (False, True))


# ── the slides ────────────────────────────────────────────────────────────────────────────────


def test_the_operators_boots_2_stands_just_under_its_diamond() -> None:
    """The lead's own slide. One row pitch is 57.5 pt here; the label stood a pitch under its
    diamond's centre, 38.8 pt of empty slide between the diamond's tip and the label's ink.
    (Lead note: 67.083 and 48.383 until LODESTAR 2.9 — one task per row is one row more.)"""
    lay = _op6()
    (p,) = (q for q in lay.items if q.name == "Boots 2")
    assert p.lines == ["Boots 2 (5/15/28)"] and lay.row_h == pytest.approx(57.5)
    assert (lay.bar_h, lay.ms, lay.label_pt) == (pytest.approx(27.2), pytest.approx(24.8), 14.0)
    assert p.label_y - p.y == pytest.approx(13.6 + GAP + (HALO + RISE) * 14.0)  # 25.84
    # between the diamond's lowest point and the label's ink: 7.14 pt (the bar a row can hold is
    # 1.2 pt taller than the diamond; 3 pt of air; the 2.94-pt halo) — it was 38.8
    tip, ink = p.y + p.ms / 2, p.label_y - RISE * lay.label_pt
    assert ink - tip == pytest.approx(7.14) and ink - tip < lay.row_h / 8
    assert (p.y + lay.row_h - RISE * lay.label_pt) - tip == pytest.approx(38.8)
    # every OTHER label of the slide is on its shape's own row, where it was
    assert all(q.label_y == q.y for q in lay.items if not q.lines)


def test_the_timeline_takes_the_same_rule() -> None:
    lay = _slide("timeline", 33)  # rows 45 pt apart (50 until 2.9), a label wrapped on two lines
    (p,) = _own(lay)
    assert len(p.lines) == 2 and lay.row_h == pytest.approx(44.7222, abs=1e-4)
    assert p.label_y - p.y == pytest.approx(25.84)
    # a wrapped label keeps its pitch, and its LAST line ends no lower than it did when the
    # first stood a row pitch under the shape
    last = p.label_y + op.LABEL_PITCH * lay.label_pt
    assert last < p.y + lay.row_h + op.LABEL_PITCH * lay.label_pt
    # ... the data-date line is broken where the label now stands
    box = op.label_box("start", p.label_x, p.label_w, p.label_y, 2, lay.label_pt)
    if lay.today_x is not None and box[0] - 1 < lay.today_x < box[1] + 1:
        assert any(g0 <= box[2] + 1e-6 and g1 >= box[3] - 1e-6 for g0, g1 in lay.today_gaps)


def test_every_label_of_a_slide_drops_by_the_one_amount_and_clears_its_rows_ink() -> None:
    """ONE drop per slide, not one per shape: under a diamond (smaller than the bar a row can
    hold) and under a bar the labels of a row stand on one line."""
    lay = _slide("compare", 51)  # four labels on rows of their own, all under diamonds
    own = _own(lay)
    assert len(own) == 4 and all(p.milestone or p.ghost_milestone for p in own)
    drops = {round(p.label_y - p.y, 9) for p in own}
    assert len(drops) == 1 and drops.pop() == pytest.approx(lay.bar_h / 2 + GAP + 0.66 * 14.0)
    assert lay.bar_h / 2 > max(p.ms for p in own) / 2, (
        "the bar is the taller: the drop is the bar's"
    )
    assert max(len(p.lines) for p in own) == 2 and faults(lay) == []


#: Slides of the seeded population, by name: roomy ones whose labels move, ones with logic links
#: routed past a moved label, a wrapped label, and three AT CAPACITY (rows left off the slide).
#:
#: WITNESSES MOVED BY NAME (LODESTAR 2.4, D1, 2026-12-02 — dates at the bar). A bar's label is
#: its name alone now, so fewer labels need rows of their own: compare-0 (rows 80.5 pt apart)
#: sets none any more, and on compare-305 the two that remain are no longer pushed onto a
#: neighbour by the mutation below. compare-47 (rows 104 pt apart, one such label) takes
#: compare-0's place among the roomy slides, and compare-68 (rows 3.6 pt apart, 26 rows left
#: off) compare-305's in the pitch-cap mutation. The two old witnesses are KEPT, as what they
#: are — slides of the switch-off layout (``_AS_2_2``: laid out with ``DATE_RUNS`` off).
#:
#: Lead note (LODESTAR 2.9): with one task per row timeline-193 sets no label on rows of its own;
#: timeline-267 (six of them, a logic link, rows 25 pt apart) takes its place. compare-47's rows
#: are 83 pt apart now.
_MOVING = (
    ("timeline", 33),
    ("timeline", 267),
    ("compare", 47),
    ("compare", 27),
    ("compare", 245),
)
_AT_CAPACITY = (("compare", 68), ("compare", 86), ("compare", 305))
_AS_2_2 = (("compare", 0),)


def _old_and_new(monkeypatch: pytest.MonkeyPatch, kind: str, index: int) -> tuple[Any, Any]:
    new = _slide(kind, index)
    with monkeypatch.context() as m:
        m.setattr(op, "label_drop", lambda row_h, _ink, _pt: row_h)
        m.setattr(oc, "label_drop", lambda row_h, _ink, _pt: row_h)
        old = _slide(kind, index)
    return old, new


@pytest.mark.parametrize(
    ("kind", "index", "date_runs"),
    [*((k, i, True) for k, i in (*_MOVING, *_AT_CAPACITY)), *((k, i, False) for k, i in _AS_2_2)],
)
def test_nothing_is_packed_differently(
    monkeypatch: pytest.MonkeyPatch, kind: str, index: int, date_runs: bool
) -> None:
    """The slide with the label a row pitch under (the rule as it was, in memory) and the slide
    as it is: the SAME rows, sizes, rows left off and logic links — every field but the labels'
    ``label_y`` and the data-date line's gaps about them."""
    monkeypatch.setattr(op, "DATE_RUNS", date_runs)
    old, new = _old_and_new(monkeypatch, kind, index)
    assert [ln.rows for ln in old.lanes] == [ln.rows for ln in new.lanes]
    assert (old.row_h, old.label_pt, old.bar_h, old.ms) == (
        new.row_h,
        new.label_pt,
        new.bar_h,
        new.ms,
    )
    assert old.left_off == new.left_off and old.links == new.links
    strip = [dataclasses.replace(p, label_y=None) for p in old.items]
    assert strip == [dataclasses.replace(p, label_y=None) for p in new.items]
    same = dataclasses.replace(old, items=new.items, today_gaps=new.today_gaps)
    assert same == new, "a field other than label_y / today_gaps moved"
    moved = [(a.label_y, b.label_y) for a, b in zip(old.items, new.items, strict=True) if a.lines]
    assert moved and all(b <= a for a, b in moved), "a label only ever moves UP"
    if (kind, index) in _AT_CAPACITY:
        assert new.left_off and old == new, "a slide at capacity is the slide it was"
    else:
        assert all(b < a for a, b in moved), "on a roomy slide every such label rose"


@pytest.mark.parametrize("what", ["pptx", "pdf", "xlsx"])
@pytest.mark.parametrize("kind", ["compare", "timeline"])
def test_an_export_restored_is_the_same_slide(kind: str, what: str) -> None:
    """Export -> restore, in each of the three formats: the record carries the lists and the
    slide is laid out again from them — the restored slide IS the exported one, every field,
    the label on rows of its own where it was."""
    if kind == "compare":
        files = ("prior.xlsx", "current.xlsx")
        case = pop.Case("drop-op6", kind, (), D(2027, 5, 15), files, _op6_current(OP6), OP6)
        layout: Any = page_compare.onepager_compare_layout
        exports = {"pptx": act.compare_pptx, "pdf": act.compare_pdf}
        book: Any = act.compare_workbook
    else:
        case = pop.timeline_cases()[267]  # six such labels, a logic link
        layout = page_timeline.onepager_layout
        exports = {"pptx": act.onepager_pptx, "pdf": act.onepager_pdf}
        book = act.onepager_workbook
    st = pop.session(case)
    before = layout(st, case.today)
    assert _own(before) and all(p.label_y < p.y + before.row_h for p in _own(before))
    if what == "xlsx":
        data = render_xlsx(book(st, case.today, None, "LODESTAR 2.2.0"))
    else:
        data = bytes(exports[what](st, case.today, "CUI", "LODESTAR 2.2.0").content)
    restored = LodestarState()
    got = act.restore_export(restored, kind, f"slide.{what}", data, max_bytes=pop.MB)
    assert not isinstance(got, str), got
    assert layout(restored, case.today) == before


def test_the_slides_this_module_names_are_what_it_says() -> None:
    lay = _slide("compare", 245)
    assert lay.row_h == pytest.approx(138.833, abs=1e-3), "the population's largest row pitch"
    roomy = _slide("compare", 47)  # the witness that took compare-0's place (dates at the bar)
    assert roomy.row_h == pytest.approx(83.3) and len(_own(roomy)) == 1
    assert not _own(_slide("compare", 0)), "compare-0 sets no label on rows of its own now"
    assert _slide("timeline", 267).links and _slide("compare", 27).links
    for kind, index in _AT_CAPACITY:
        lay = _slide(kind, index)
        assert lay.left_off and _own(lay) and lay.row_h < 4


# ── MUTATION twins: each rule broken in memory, red BY NAME ───────────────────────────────────


def test_mutation_a_label_left_a_row_pitch_under_is_named(monkeypatch: pytest.MonkeyPatch) -> None:
    """The rule as it was. The oracle names the lead's label by its words and by the distance."""
    monkeypatch.setattr(op, "label_drop", lambda row_h, _ink, _pt: row_h)
    monkeypatch.setattr(oc, "label_drop", lambda row_h, _ink, _pt: row_h)
    files = ("prior.xlsx", "current.xlsx")
    case = pop.Case("twin-drop-op6", "compare", (), D(2027, 5, 15), files, _op6_current(OP6), OP6)
    found = faults(pop.build(case)[0])
    assert [f.kind for f in found] == ["label_far_under_shape"]
    assert "'Boots 2 (5/15/28)'" in found[0].detail
    assert "begins 37.6 pt under the ink of its shape's row" in found[0].detail
    assert "at most 6.9 pt of empty slide" in found[0].detail
    # ... and on the Timeline: the wrapped label, by its first line
    lay = _slide("timeline", 33)
    found = faults(lay)
    assert [f.kind for f in found] == ["label_far_under_shape"]
    assert repr(_own(lay)[0].lines[0][:20])[:-1] in found[0].detail
    assert "begins 24.8 pt under" in found[0].detail


def test_mutation_a_label_pulled_onto_its_rows_shapes_is_named(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """The row's ink ignored (as if nothing stood under a row's centre line): the label is set
    INTO the shapes of its row — at their height, on its own shape, on its neighbours' labels."""

    def none(*_args: float, **_kw: bool) -> float:
        return 0.0

    monkeypatch.setattr(op, "row_ink", none)
    monkeypatch.setattr(oc, "row_ink", none)
    # MOVED BY NAME (LODESTAR 2.4, D1, 2026-12-02 — dates at the bar): the Compare witness was
    # compare-0, which sets no label on rows of its own any more (compare-47 does); and the
    # classes were the first three — a label pulled into its row now also lands on that row's
    # DATE RUNS, which the oracle names by the run's own class, ``date_run_on_text``.
    # Lead note (LODESTAR 2.9): rows hold two items at most, so little stands beside a label pulled
    # into its row. timeline-33 and compare-47 name nothing now; timeline-9 lands on date runs, and
    # compare-9 and -33 on the shapes and labels of their rows.
    for kind, index, says in (
        ("timeline", 9, "date_run_on_text"),
        ("compare", 9, "label_row_shared"),
        ("compare", 33, "label_row_shared"),
    ):
        found = by_kind(faults(_slide(kind, index)))
        assert found.get(says, 0) >= 1, (kind, found)
        assert set(found) <= {
            "label_row_shared",
            "label_on_glyph",
            "text_on_text",
            "date_run_on_text",
        }, found
    # ... and on the switch-off layout (timeline-33 and compare-0 until 2.9): the three classes
    monkeypatch.setattr(op, "DATE_RUNS", False)
    for kind, index in (("timeline", 207), ("timeline", 261), ("compare", 9)):
        found = by_kind(faults(_slide(kind, index)))
        assert found.get("label_row_shared", 0) >= 1, (kind, found)
        assert set(found) <= {"label_row_shared", "label_on_glyph", "text_on_text"}, found


def test_mutation_without_the_pitch_cap_a_label_leaves_its_rows(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """``min(row_h, ...)`` taken away: on a slide at capacity (rows 3.6 pt apart) the gap, the
    halo and the rise are more than a row, and the label lands on the row AFTER its own."""

    def uncapped(_row_h: float, ink: float, label_pt: float) -> float:
        return ink + GAP + (HALO + RISE) * label_pt

    monkeypatch.setattr(op, "label_drop", uncapped)
    monkeypatch.setattr(oc, "label_drop", uncapped)
    # MOVED BY NAME (LODESTAR 2.4, D1, 2026-12-02 — dates at the bar): the witness was
    # compare-305. Its labels are names alone now; the two still on rows of their own land on
    # nothing when pushed a row further. compare-68 — at capacity too, rows 3.6 pt apart — is
    # the witness with the dates at the bar; compare-305 stays the switch-off layout's.
    found = by_kind(faults(_slide("compare", 68)))
    assert found, "a label pushed past its own rows is not a fault the oracle sees"
    assert set(found) & {"label_row_shared", "text_on_text", "label_on_glyph"}, found
    monkeypatch.setattr(op, "DATE_RUNS", False)
    found = by_kind(faults(_slide("compare", 305)))
    assert found, "a label pushed past its own rows is not a fault the oracle sees"
    assert set(found) & {"label_row_shared", "text_on_text", "label_on_glyph"}, found
