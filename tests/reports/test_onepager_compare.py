"""The One-Pager COMPARE engine: two three-column lists matched on the only key the sheet carries.

Operator request (2026-09-04): drop TWO One-Pager sheets and make it perfectly clear which tasks
slipped and by how much. The ADR-0446 intake carries NO unique id and NO calendar, so the engine
under test here (a) matches rows on the normalised ``(swimlane, item)`` pair and reports an
unmatched row as NEW or REMOVED by name — a rename is one removed plus one new, a swimlane move
the same — and (b) measures every move in CALENDAR days, the only unit the sheet can support.

Red-first (2026-09-05): this module was written before ``reports/onepager_compare.py`` existed
and observed to fail at import; each assertion below then went green only when the engine did
the thing it names. The mutation battery (see the ADR) breaks each rule by name.
"""

from __future__ import annotations

import datetime as dt
import re

import pytest

from schedule_forensics.reports.onepager import OnePagerDoc, parse_rows
from schedule_forensics.reports.onepager_compare import (
    ADDED,
    AMBIGUOUS,
    PULLED_IN,
    REMOVED,
    SLIPPED,
    START_MOVED,
    UNCHANGED,
    CompareDoc,
    compare_onepager_docs,
    item_key,
)

#: The synthetic PRIOR sheet — every case the request names, one row each, plus the ones the
#: intake's own quirks force (a spacing-variant spelling, a swimlane move).
PRIOR_ROWS = [
    ["Swimlane Name", "Task", "Date"],
    ["Lane A", "Slips", "1/10/2027 - 3/1/2027"],
    ["Lane A", "Pulls in", "2/1/2027 - 6/30/2027"],
    ["Lane A", "Steady", "4/1/2027 - 5/1/2027"],
    ["Lane A", "Starts later", "5/1/2027 - 8/1/2027"],
    ["Lane A", "Old name", "7/7/2027"],
    ["Lane B", "Was a milestone", "9/9/2027"],
    ["Lane B", "Gone", "10/1/2027"],
    ["Lane B", "Twin", "11/1/2027"],
    ["Lane B", "Twin", "11/5/2027"],
    ["Lane B", "Moves lane", "12/1/2027"],
    ["Lane  A", "spaced  spelling", "1/1/2028"],
]
CURRENT_ROWS = [
    ["Swimlane Name", "Task", "Date"],
    ["Lane A", "Slips", "1/10/2027 - 3/31/2027"],
    ["Lane A", "Pulls in", "2/1/2027 - 6/15/2027"],
    ["Lane A", "Steady", "4/1/2027 - 5/1/2027"],
    ["Lane A", "Starts later", "5/15/2027 - 8/1/2027"],
    ["Lane A", "New name", "7/7/2027"],
    ["Lane A", "Brand new", "8/8/2027"],
    ["Lane B", "Was a milestone", "9/1/2027 - 9/30/2027"],
    ["Lane B", "Twin", "11/3/2027"],
    ["Lane C", "Moves lane", "12/1/2027"],
    ["Lane A", "Spaced Spelling", "1/1/2028"],
]


def _doc(rows: list[list[str]], source: str) -> OnePagerDoc:
    items, problems, notes = parse_rows(rows)
    return OnePagerDoc(source, "Sheet1", tuple(items), tuple(problems), tuple(notes))


@pytest.fixture(scope="module")
def pair() -> CompareDoc:
    return compare_onepager_docs(_doc(PRIOR_ROWS, "prior.xlsx"), _doc(CURRENT_ROWS, "current.xlsx"))


def _row(doc: CompareDoc, name: str, lane: str | None = None) -> object:
    hits = [r for r in doc.rows if r.name == name and (lane is None or r.lane == lane)]
    assert len(hits) == 1, (name, lane, [(r.lane, r.name, r.status) for r in hits])
    return hits[0]


# ── the key ───────────────────────────────────────────────────────────────────────────────────


def test_the_match_key_is_the_lane_merge_key_and_the_whitespace_collapsed_casefolded_name() -> None:
    assert item_key("Lane  A", "spaced  spelling") == item_key("Lane A", "Spaced Spelling")
    assert item_key("Lane A", "Twin") != item_key("Lane B", "Twin")  # the lane is part of the key
    assert item_key("Lane A", "Boots 1") != item_key("Lane A", "Boots 2")


# ── the statuses, one row each ────────────────────────────────────────────────────────────────


def test_a_later_finish_is_a_slip_measured_in_calendar_days(pair: CompareDoc) -> None:
    r = _row(pair, "Slips")
    assert r.status == SLIPPED
    assert (r.prior_finish, r.current_finish) == (dt.date(2027, 3, 1), dt.date(2027, 3, 31))
    assert r.finish_delta_days == 30 and r.start_delta_days == 0  # 3/1 -> 3/31 is 30 CALENDAR days
    assert (r.prior_row, r.current_row) == (2, 2)


def test_an_earlier_finish_is_a_pull_in_with_a_negative_delta(pair: CompareDoc) -> None:
    r = _row(pair, "Pulls in")
    assert r.status == PULLED_IN and r.finish_delta_days == -15 and r.start_delta_days == 0


def test_identical_dates_read_unchanged(pair: CompareDoc) -> None:
    r = _row(pair, "Steady")
    assert r.status == UNCHANGED and (r.start_delta_days, r.finish_delta_days) == (0, 0)


def test_a_start_that_moves_under_a_fixed_finish_is_its_own_status(pair: CompareDoc) -> None:
    r = _row(pair, "Starts later")
    assert r.status == START_MOVED and r.start_delta_days == 14 and r.finish_delta_days == 0


def test_a_rename_is_one_removed_and_one_new_never_a_guess(pair: CompareDoc) -> None:
    old, new = _row(pair, "Old name"), _row(pair, "New name")
    assert old.status == REMOVED and old.current_row is None and old.current_finish is None
    assert old.prior_finish == dt.date(2027, 7, 7) and old.finish_delta_days is None
    assert new.status == ADDED and new.prior_row is None and new.prior_finish is None
    assert new.current_finish == dt.date(2027, 7, 7) and new.finish_delta_days is None


def test_a_row_only_in_the_current_sheet_is_new_and_only_in_the_prior_is_removed(
    pair: CompareDoc,
) -> None:
    assert _row(pair, "Brand new").status == ADDED
    assert _row(pair, "Gone").status == REMOVED


def test_a_milestone_that_became_an_activity_is_compared_on_its_finish_and_named(
    pair: CompareDoc,
) -> None:
    r = _row(pair, "Was a milestone")
    assert r.status == SLIPPED and r.finish_delta_days == 21 and r.start_delta_days == -8
    assert (r.prior_milestone, r.current_milestone) == (True, False) and r.type_changed
    assert any("Was a milestone" in n and "milestone" in n and "activity" in n for n in pair.notes)


def test_a_duplicate_name_collision_is_reported_and_never_merged(pair: CompareDoc) -> None:
    twins = [r for r in pair.rows if r.name == "Twin"]
    assert len(twins) == 3 and all(r.status == AMBIGUOUS for r in twins)
    # the prior sheet's two rows and the current sheet's one all stay visible, dated from their
    # own sheet, with no delta computed against a guessed partner
    assert sorted(r.prior_row for r in twins if r.prior_row) == [9, 10]
    assert [r.current_row for r in twins if r.current_row] == [9]
    assert all(r.finish_delta_days is None for r in twins)
    assert any("prior.xlsx" in p and "rows 9, 10" in p and "Twin" in p for p in pair.problems)


def test_a_swimlane_move_is_one_removed_and_one_new_and_the_page_is_told(pair: CompareDoc) -> None:
    assert _row(pair, "Moves lane", "Lane B").status == REMOVED
    assert _row(pair, "Moves lane", "Lane C").status == ADDED
    assert any(
        "Moves lane" in n and "different swimlanes" in n and "not inferred" in n for n in pair.notes
    )


def test_spelling_variants_match_and_the_match_is_named(pair: CompareDoc) -> None:
    r = _row(pair, "Spaced Spelling")
    assert r.status == UNCHANGED and r.lane == "Lane A"  # the CURRENT sheet's spelling wins
    assert any("spaced  spelling" in n and "Spaced Spelling" in n for n in pair.notes)


# ── the summaries the slide and the takeaway quote ────────────────────────────────────────────


def test_per_lane_summaries_count_every_status_and_name_the_worst_slip(pair: CompareDoc) -> None:
    by = {ls.lane: ls for ls in pair.lanes}
    assert list(by) == ["Lane A", "Lane B", "Lane C"]  # first-seen order, current sheet first
    a, b, c = by["Lane A"], by["Lane B"], by["Lane C"]
    assert (a.slipped, a.pulled_in, a.start_moved, a.unchanged, a.new, a.removed, a.ambiguous) == (
        1,
        1,
        1,
        2,
        2,
        1,
        0,
    )
    assert (a.worst_slip_name, a.worst_slip_days) == ("Slips", 30)
    assert (b.slipped, b.pulled_in, b.unchanged, b.new, b.removed, b.ambiguous) == (
        1,
        0,
        0,
        0,
        2,
        3,
    )
    assert (b.worst_slip_name, b.worst_slip_days) == ("Was a milestone", 21)
    assert (c.new, c.removed, c.worst_slip_name) == (1, 0, None)


def test_the_totals_are_the_sum_of_the_lanes(pair: CompareDoc) -> None:
    t = pair.totals
    assert (t.slipped, t.pulled_in, t.start_moved, t.unchanged, t.new, t.removed, t.ambiguous) == (
        2,
        1,
        1,
        2,
        3,
        3,
        3,
    )
    assert (t.worst_slip_name, t.worst_slip_days) == ("Slips", 30)
    assert len(pair.rows) == 15  # 10 current rows + 5 prior-only rows (2 removed... see below)
    assert [r.name for r in pair.rows if r.current_row is None] == [
        "Old name",
        "Gone",
        "Twin",
        "Twin",
        "Moves lane",
    ]


def test_the_two_sources_travel_with_the_document(pair: CompareDoc) -> None:
    assert (pair.prior_source, pair.current_source) == ("prior.xlsx", "current.xlsx")


def test_the_same_sheet_twice_is_all_unchanged_with_nothing_to_report() -> None:
    doc = _doc(CURRENT_ROWS, "same.xlsx")
    same = compare_onepager_docs(doc, doc)
    assert {r.status for r in same.rows} == {UNCHANGED}
    assert same.totals.slipped == 0 and same.totals.worst_slip_name is None
    assert same.problems == () and same.notes == ()


def test_an_empty_side_is_all_new_or_all_removed() -> None:
    empty = OnePagerDoc("empty.xlsx", "Sheet1", (), (), ())
    cur = _doc(CURRENT_ROWS, "current.xlsx")
    assert {r.status for r in compare_onepager_docs(empty, cur).rows} == {ADDED}
    assert {r.status for r in compare_onepager_docs(cur, empty).rows} == {REMOVED}


# ── the layout: the ADR-0446 slide with the delta encoded ─────────────────────────────────────

from itertools import pairwise  # noqa: E402

from schedule_forensics.reports import onepager as op  # noqa: E402
from schedule_forensics.reports import onepager_compare as oc  # noqa: E402
from schedule_forensics.reports.onepager_compare import (  # noqa: E402
    CompareLayout,
    PlacedCompare,
    build_compare_layout,
    compare_layout_json,
    compare_subtitle,
    compare_tableset,
    delta_text,
)
from schedule_forensics.reports.xlsx import render_xlsx  # noqa: E402
from schedule_forensics.reports.xlsx_read import read_xlsx  # noqa: E402

TODAY = dt.date(2027, 6, 1)


@pytest.fixture(scope="module")
def lay(pair: CompareDoc) -> CompareLayout:
    return build_compare_layout(pair, TODAY, "Compare", compare_subtitle(pair, TODAY))


def _switched_off(pair: CompareDoc, monkeypatch: pytest.MonkeyPatch) -> CompareLayout:
    """The same slide with ``reports.onepager.DATE_RUNS`` off — 2.2's layout, where a bar's
    label is ONE string with both dates (LODESTAR 2.4, D1: the switch-off pins below)."""
    with monkeypatch.context() as off:
        off.setattr(op, "DATE_RUNS", False)
        return build_compare_layout(pair, TODAY, "Compare", compare_subtitle(pair, TODAY))


def _placed(lay: CompareLayout, name: str, status: str | None = None) -> PlacedCompare:
    hits = [p for p in lay.items if p.name == name and (status is None or p.status == status)]
    assert len(hits) == 1, (name, status, [(p.status, p.lane) for p in hits])
    return hits[0]


def _extents(lay: CompareLayout) -> dict[tuple[int, int], list[tuple[float, float]]]:
    """Each row's horizontal extent — ghost, solid shape, label and badge — re-derived from the
    geometry, never read from a flag."""
    out: dict[tuple[int, int], list[tuple[float, float]]] = {}
    half = lay.ms / 2
    for p in lay.items:
        xs: list[float] = []
        for a, b, ms in ((p.x0, p.x1, p.milestone), (p.ghost_x0, p.ghost_x1, p.ghost_milestone)):
            if a is None or b is None:
                continue
            xs += [a - (half if ms else 0), b + (half if ms else 0)]
        left, right = min(xs), max(xs)
        text_end = p.badge_x + p.badge_w if p.badge else (p.label_x + p.label_w)
        if p.inside:
            ext = (left, right)
        elif p.label_anchor == "start":
            ext = (left, max(right, text_end))
        else:
            full = p.label_w + (p.badge_w + 2 if p.badge else 0)
            ext = (min(left, p.label_x - full), right)
        out.setdefault((p.lane, p.row), []).append(ext)
    return out


def test_the_compare_slide_is_not_overflowed_and_nothing_overlaps_in_a_row(
    lay: CompareLayout,
) -> None:
    assert lay.lanes_y1 <= oc.LANES_Y1 + 0.01
    for (lane, row), exts in _extents(lay).items():
        exts.sort()
        for (_, a1), (b0, _) in pairwise(exts):
            assert a1 <= b0 + 0.01, f"lane {lane} row {row}: extents overlap"
    for p in lay.items:
        ln = lay.lanes[p.lane]
        assert ln.y0 < p.y < ln.y1
        for x in (p.x0, p.x1, p.ghost_x0, p.ghost_x1, p.arrow_x0, p.arrow_x1):
            assert x is None or lay.x0 - 0.01 <= x <= lay.x1 + 0.01


def test_a_slip_draws_an_arrow_from_the_prior_finish_to_the_current_finish(
    lay: CompareLayout, pair: CompareDoc, monkeypatch: pytest.MonkeyPatch
) -> None:
    p = _placed(lay, "Slips")
    assert p.status == SLIPPED and p.ghost_x1 is not None and p.x1 is not None
    assert (p.arrow_x0, p.arrow_x1) == (p.ghost_x1, p.x1) and p.arrow_x1 > p.arrow_x0
    assert p.ghost_x0 == p.x0  # the start did not move: the ghost and the bar share a left edge
    # Re-derived on purpose (ADR-0545, D3 + D4, 2026-11-30): this pinned ``delta == "+30 cal d"``
    # and ``label == "Slips (3/31/27)"``. The label now carries BOTH current dates and no
    # variance run (flag F1, ``LABEL_VARIANCE``); the variance is a line of the swimlane's
    # CHANGE SUMMARY box.
    # MOVED BY NAME (LODESTAR 2.4, D1, 2026-12-02 — dates at the bar): ``label`` was ONE
    # string, "Slips (1/10/27 to 3/31/27)" with an en dash. The same name and the same two
    # CURRENT dates are now three runs; the one string is the switch-off pin.
    assert p.delta == "" and p.label == "Slips"
    assert (p.start_label, p.finish_label) == ("1/10/27", "3/31/27")
    was = _placed(_switched_off(pair, monkeypatch), "Slips")
    assert (was.label, was.start_label, was.finish_label) == (
        "Slips (1/10/27 \u2013 3/31/27)",
        "",
        "",
    )
    assert "Slips: finish +30 cal d" in _box_text(lay, p.lane)
    assert p.arrow_y < p.y - lay.bar_h / 2  # the arrow rides just above the bar


def test_a_pull_in_arrow_points_left_with_a_minus_delta(lay: CompareLayout) -> None:
    p = _placed(lay, "Pulls in")
    assert p.status == PULLED_IN and p.arrow_x1 is not None and p.arrow_x0 is not None
    # the figure left the label for the CHANGE SUMMARY (ADR-0545; re-derived 2026-11-30)
    assert p.arrow_x1 < p.arrow_x0 and p.delta == ""
    assert "Pulls in: finish \u221215 cal d" in _box_text(lay, p.lane)
    assert p.ghost_x1 is not None and p.x1 is not None and p.ghost_x1 > p.x1


def test_an_unchanged_row_is_drawn_once_with_no_ghost_no_arrow_and_no_delta(
    lay: CompareLayout,
) -> None:
    """DELIBERATE re-baseline (ADR-0524, operator 2026-09-22: "only show it once with the single
    date"): ADR-0465 drew a ghost exactly under an unchanged bar. Now nothing is drawn but the
    bar — and its label stays outside the bar, where the ghost had kept it."""
    for name in ("Steady", "Spaced Spelling"):
        p = _placed(lay, name)
        assert p.status == UNCHANGED and p.arrow_x0 is None and p.arrow_x1 is None
        assert p.delta == "" and p.badge == ""
        assert p.ghost_x0 is None and p.ghost_x1 is None and p.ghost_milestone is None
        assert p.x0 is not None and p.inside is False


def test_a_start_only_move_says_so_without_an_arrow(lay: CompareLayout) -> None:
    p = _placed(lay, "Starts later")
    assert p.status == START_MOVED and p.arrow_x0 is None
    # "start +14 cal d" left the label for the CHANGE SUMMARY (ADR-0545; re-derived 2026-11-30)
    assert p.delta == "" and p.ghost_x1 == p.x1 and p.ghost_x0 != p.x0
    assert "Starts later: start +14 cal d" in _box_text(lay, p.lane)


def test_a_new_item_has_no_ghost_and_a_new_badge(lay: CompareLayout) -> None:
    p = _placed(lay, "Brand new")
    assert p.status == ADDED and p.ghost_x0 is None and p.ghost_milestone is None
    assert p.badge == "NEW" and p.badge_w > 0 and p.arrow_x0 is None
    assert p.badge_x >= p.label_x + p.label_w  # the tag follows the text


def test_a_removed_item_is_a_ghost_only_with_a_removed_badge(lay: CompareLayout) -> None:
    p = _placed(lay, "Gone")
    assert p.status == REMOVED and p.x0 is None and p.x1 is None
    assert p.ghost_x0 is not None and p.badge == "REMOVED" and p.label == "Gone (10/1/27)"


def test_a_type_change_draws_a_diamond_ghost_under_a_bar(
    lay: CompareLayout, pair: CompareDoc, monkeypatch: pytest.MonkeyPatch
) -> None:
    p = _placed(lay, "Was a milestone")
    assert p.ghost_milestone is True and p.milestone is False
    assert p.ghost_x0 == p.ghost_x1 and p.x1 is not None and p.x0 is not None and p.x1 > p.x0
    # "+21 cal d" left the label for the CHANGE SUMMARY, which also says what the label never
    # did — the start moved too (ADR-0545; re-derived 2026-11-30).
    # MOVED BY NAME (LODESTAR 2.4, D1, 2026-12-02): ``label`` was ONE string, "Was a milestone
    # (9/1/27 to 9/30/27)"; the CURRENT bar's two dates are runs of their own now, and the one
    # string is the switch-off pin.
    assert p.delta == "" and p.label == "Was a milestone"
    assert (p.start_label, p.finish_label) == ("9/1/27", "9/30/27")
    was = _placed(_switched_off(pair, monkeypatch), "Was a milestone")
    assert (was.label, was.start_label, was.finish_label) == (
        "Was a milestone (9/1/27 \u2013 9/30/27)",
        "",
        "",
    )
    # LODESTAR 2.6 (the operator's request of 2026-12-18): the START first, and the worst slip
    # named ONCE — its own line after ``worst slip:``, not again below (was: "Was a milestone:
    # finish +21 cal d, start -8 cal d" among the lines, after "worst slip: Was a milestone
    # (+21 cal d)")
    text = _box_text(lay, p.lane)
    assert "worst slip: Was a milestone: start \u22128 cal d, finish +21 cal d" in text
    assert text.count("Was a milestone") == 1, text


def test_mutation_the_variance_flag_puts_the_run_back_on_the_labels(
    pair: CompareDoc, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Flag F1 is ONE constant: with ``LABEL_VARIANCE`` on, the four moved rows carry the run
    they carried before ADR-0545 (and its width is reserved again) — so the four ``delta == ""``
    pins above are the flag's doing, not a field that went dead."""
    off = build_compare_layout(pair, TODAY, "Compare")
    monkeypatch.setattr(oc, "LABEL_VARIANCE", True)
    on = build_compare_layout(pair, TODAY, "Compare")
    assert {p.name: p.delta for p in on.items if p.delta} == {
        "Slips": "+30 cal d",
        "Pulls in": "\u221215 cal d",
        "Starts later": "start +14 cal d",
        "Was a milestone": "+21 cal d",
    }
    assert not any(p.delta for p in off.items)
    for name in ("Slips", "Pulls in", "Starts later", "Was a milestone"):
        assert _placed(on, name).label == _placed(off, name).label  # only the run differs
        assert _placed(on, name).label_w > _placed(off, name).label_w + 30
    kinds = {e.kind: e.label for e in on.legend}
    assert kinds["slip"] == "Slipped \u2192 +N cal d"  # ... and the legend shows its form again
    assert {e.kind: e.label for e in off.legend}["slip"] == "Slipped (arrow to the later finish)"


def test_collision_rows_are_tagged_and_never_carry_a_delta(lay: CompareLayout) -> None:
    twins = [p for p in lay.items if p.name == "Twin"]
    assert len(twins) == 3 and all(p.badge == "DUPLICATE NAME" and p.delta == "" for p in twins)
    assert all(p.arrow_x0 is None for p in twins)


_FIGURE = re.compile(r"(finish|start|moved) ([+\u2212]\d+) cal d")


def _box_text(lay: CompareLayout, lane: int) -> str:
    """One swimlane's CHANGE SUMMARY box as running text (its wrapped lines joined)."""
    return " ".join(next(b for b in lay.summaries if b.lane == lane).lines)


def _summary_figures(lay: CompareLayout, doc: CompareDoc) -> list[tuple[str, str, int]]:
    """Every calendar-day figure the CHANGE SUMMARY boxes carry, as ``(item, what, days)`` —
    each ASSERTED to be a cell of the "Compared items" table (the r10 rule: a figure drawn on
    the slide is a figure the table renders), in that item's row and in the right column."""
    table = compare_tableset(doc).tables[0]
    finish_col = table.headers.index("Finish delta (calendar days)")
    start_col = table.headers.index("Start delta (calendar days)")
    cells = {(r[1], r[finish_col], r[start_col]) for r in table.rows}
    found: list[tuple[str, str, int]] = []
    for box in lay.summaries:
        text = " ".join(box.lines)
        lane = lay.lanes[box.lane].name
        rows = [r for r in doc.rows if oc.lane_key(r.lane) == oc.lane_key(lane)]
        for line in oc.summary_lines(rows):
            assert line in text, (line, text)  # the box shows the line whole (nothing dropped)
            name, _colon, facts = line.rpartition(": ")
            for what, days in _FIGURE.findall(facts):
                figure = int(days.replace("\u2212", "-"))
                if what == "start":
                    assert any(n == name and s_ == figure for n, _f, s_ in cells), line
                else:
                    assert any(n == name and f == figure for n, f, _s in cells), line
                found.append((name, what, figure))
        # LODESTAR 2.6: the worst slip is its own change line after "worst slip:" (its finish
        # the slip; was "worst slip: Slips (+30 cal d)") — its figure is still checked here
        worst = re.search(
            r"worst slip: (.+?): (?:start [+\u2212]\d+ cal d, )?finish ([+\u2212]\d+) cal d", text
        )
        if worst:
            figure = int(worst.group(2).replace("\u2212", "-"))
            assert any(n == worst.group(1) and f == figure for n, f, _s in cells), text
            found.append((worst.group(1), "worst", figure))
        # the unit is on every figure the box writes: no bare signed number
        assert len(re.findall(r"[+\u2212]\d+", text)) == len(
            re.findall(r"[+\u2212]\d+ cal d", text)
        )
    return found


def test_every_delta_figure_on_the_slide_is_a_cell_the_table_carries(
    lay: CompareLayout, pair: CompareDoc
) -> None:
    """The r10 rule at the layout: a figure drawn on the slide is a figure the table renders.

    RE-AIMED on purpose (ADR-0545, 2026-11-30): it read the figures off ``PlacedCompare.delta``
    — the variance run that has left the labels — and so would have passed over ZERO figures
    for ever (the loop's ``continue``; the plan attack A1 measured exactly that). The figures now
    live in the CHANGE SUMMARY boxes; it reads them there, and COUNTS them."""
    assert not any(p.delta for p in lay.items)  # nothing left on the labels to check
    found = _summary_figures(lay, pair)
    assert sorted(found) == sorted(
        [
            ("Slips", "finish", 30),
            ("Slips", "worst", 30),
            ("Pulls in", "finish", -15),
            ("Starts later", "start", 14),
            ("Was a milestone", "finish", 21),
            ("Was a milestone", "start", -8),
            ("Was a milestone", "worst", 21),
        ]
    )


def test_mutation_a_summary_figure_the_table_does_not_carry_is_named(
    pair: CompareDoc, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Teeth for the guard above: a strip that writes a figure one day off is refused BY THE
    ITEM'S NAME — so the guard reads real figures, not an empty loop."""
    real = oc.delta_text
    monkeypatch.setattr(oc, "delta_text", lambda days: real(days + 1))
    off_by_one = build_compare_layout(pair, TODAY, "Compare")
    with pytest.raises(AssertionError, match=r"Slips|Pulls in|Starts later|Was a milestone"):
        _summary_figures(off_by_one, pair)


def test_the_summary_column_has_one_box_per_lane_naming_the_worst_slip(
    lay: CompareLayout,
) -> None:
    assert len(lay.summaries) == len(lay.lanes)
    for box, ln in zip(lay.summaries, lay.lanes, strict=True):
        assert (box.y0, box.y1) == (ln.y0, ln.y1) and box.lane == ln.index
        assert (box.x0, box.x1) == (lay.summary_x0, lay.summary_x1) and box.pt >= 3.6
        # DELIBERATE re-baseline (ADR-0524): the strip also counts what did NOT slip, and it
        # shrinks to fit rather than cut — so it takes as many lines as the box holds, not 3
        assert len(box.lines) >= 1 and all(box.lines)
        assert len(box.lines) * box.pt * 1.25 <= (box.y1 - box.y0) - 1.5 + 0.01
        assert "…" not in " ".join(box.lines)
    a = lay.summaries[0].lines
    joined = " ".join(a)
    assert "slipped 1" in joined and "pulled in 1" in joined and "new 2" in joined
    # LODESTAR 2.6: the worst slip named once, as its own line (it may wrap); was a line holding
    # both "Slips" and "+30 cal d" (the task's own line, beside "worst slip: Slips (+30 cal d)")
    assert "worst slip: Slips: finish +30 cal d" in joined and joined.count("Slips") == 1
    c = lay.summaries[2].lines
    assert any("new 1" in line for line in c) and any("no slip" in line for line in c)


def test_the_chart_area_ends_where_the_summary_column_begins(lay: CompareLayout) -> None:
    assert lay.x1 == oc.X1 < lay.summary_x0 < lay.summary_x1 == 944.0
    assert lay.months[0].x == lay.x0 and lay.years[-1].x1 == pytest.approx(lay.x1)
    assert all(lay.x0 <= m.x <= lay.x1 + 0.01 for m in lay.months)


def test_the_legend_carries_the_encoding_then_every_swimlane(lay: CompareLayout) -> None:
    kinds = [e.kind for e in lay.legend]
    assert kinds[:7] == ["activity", "ghost", "slip", "pull", "new", "removed", "today"]
    assert kinds.count("lane") == len(lay.lanes)
    assert all(e.x + e.w <= lay.summary_x1 + 0.01 for e in lay.legend)


def test_today_is_drawn_inside_the_window_and_the_window_is_whole_months(
    lay: CompareLayout,
) -> None:
    assert lay.today_x is not None and lay.x0 <= lay.today_x <= lay.x1
    assert lay.today_label == "DATA DATE 6/1/27"
    assert lay.t0.endswith("-01") and lay.t1.endswith("-01")
    assert lay.t0 == "2027-01-01" and lay.t1 == "2028-02-01"


def test_the_subtitle_names_both_files_and_the_unit(pair: CompareDoc) -> None:
    sub = compare_subtitle(pair, TODAY)
    assert "prior.xlsx" in sub and "current.xlsx" in sub and "calendar days" in sub
    assert "2 slipped" in sub and "1 pulled in" in sub and "3 new" in sub and "3 removed" in sub


def test_delta_text_writes_the_sign_and_the_unit_every_time() -> None:
    assert delta_text(30) == "+30 cal d" and delta_text(-15) == "\u221215 cal d"


def test_compare_layout_json_round_trips(lay: CompareLayout) -> None:
    import json

    back = json.loads(json.dumps(compare_layout_json(lay)))
    assert back["prior_source"] == "prior.xlsx" and len(back["items"]) == 15
    assert back["items"][0]["arrow_y"] is not None and "summaries" in back


def test_the_excel_export_round_trips_with_prior_current_and_delta_columns(
    pair: CompareDoc,
) -> None:
    sheets = read_xlsx(render_xlsx(compare_tableset(pair)))
    items = next(rows for name, rows in sheets.items() if "Compared" in name)
    header = next(r for r in items if r and r[0] == "Swimlane")
    assert "Finish delta (calendar days)" in header and "Prior finish" in header
    slips = next(r for r in items if len(r) > 1 and r[1] == "Slips")
    assert slips[header.index("Finish delta (calendar days)")] == "30"
    assert slips[header.index("Status")] == SLIPPED
    summary = next(rows for name, rows in sheets.items() if "summary" in name.lower())
    assert any(r and r[0] == "Total" for r in summary)
    problems = next(rows for name, rows in sheets.items() if "Collisions" in name)
    assert any("Twin" in c for row in problems for c in row)


def test_nothing_to_lay_out_is_an_error_not_an_empty_slide() -> None:
    from schedule_forensics.reports.onepager_compare import LaneSummary

    empty = CompareDoc(
        "a", "b", (), (), LaneSummary("Total", 0, 0, 0, 0, 0, 0, 0, None, None), (), ()
    )
    with pytest.raises(ValueError):
        build_compare_layout(empty, TODAY, "Empty")


def _dense(lanes: int, per_lane: int) -> CompareDoc:
    """``per_lane`` simultaneous activities per lane, each slipped a little — every one its own
    row, so the packing has to step the floors down."""
    prior = [
        [
            f"Lane {i % lanes}",
            f"Activity number {i} with a long name",
            f"1/{1 + i % 20}/2027 - 3/1/2027",
        ]
        for i in range(lanes * per_lane)
    ]
    current = [[lane, name, span.replace("3/1/2027", "3/15/2027")] for lane, name, span in prior]
    return compare_onepager_docs(_doc(prior, "p.xlsx"), _doc(current, "c.xlsx"))


def test_a_dense_comparison_steps_the_floors_down_and_says_so() -> None:
    lay = build_compare_layout(_dense(8, 8), TODAY, "Dense")
    assert lay.lanes_y1 <= oc.LANES_Y1 + 0.01
    assert oc.FLOORS[-1][0] <= lay.row_h < oc.FLOORS[0][0]
    assert any(n.startswith("Dense comparison") for n in lay.notes)
    for (lane, row), exts in _extents(lay).items():
        exts.sort()
        for (_, a1), (b0, _) in pairwise(exts):
            assert a1 <= b0 + 0.01, f"lane {lane} row {row}: extents overlap"
    # Re-derived on purpose (ADR-0545, D6 capacity, 2026-11-30): this pinned the overflow —
    # ``beyond.lanes_y1 > LANES_Y1``, rows drawn off the page. The 128 rows still do not fit;
    # the slide draws the rows it holds and leaves the LAST rows off it, by name.
    # Re-derived again on purpose (ADR-0545, review finding V3-F3, 2026-12-01): the last line
    # pinned ``counted == len(beyond.items)`` — the summaries recounted over the rows DRAWN, so
    # a swimlane's box understated it (and could drop its worst slip, which
    # tests/reports/test_onepager_log_counts.py pins). Each box now states its SWIMLANE's
    # counts for the lists compared: all 128 rows slipped, 102 of them drawn, 26 left off.
    beyond = build_compare_layout(_dense(8, 16), TODAY, "Beyond")
    assert beyond.lanes_y1 <= oc.LANES_Y1 + 0.01
    assert max(b.y1 for b in beyond.summaries) <= beyond.legend_y0
    assert len(beyond.items) + len(beyond.left_off) == 128 and 0 < len(beyond.left_off) < 64
    assert {p.name for p in beyond.items} == {
        f"Activity number {i} with a long name" for i in range(len(beyond.items))
    }
    assert all("slipped" in line and "current" in line for line in beyond.left_off)
    assert any("does not fit one slide" in n for n in beyond.notes)
    assert any(n.startswith("left off the slide") for n in beyond.notes)
    counted = sum(
        int(m) for b in beyond.summaries for m in re.findall(r"slipped (\d+)", b.lines[0])
    )
    assert counted == 128 == len(beyond.items) + len(beyond.left_off)
    assert len(beyond.summaries) == 8 and len(beyond.items) < 128  # every band drawn, not every row


def test_a_pull_in_ghost_keeps_its_row_to_itself() -> None:
    """The packer must reserve the GHOST's extent too: a prior bar that ran to June still sits on
    the slide after the pull-in to February, and a new mid-April item cannot share its row."""
    prior = [["L", "Pulled back", "1/1/2027 - 6/1/2027"]]
    current = [
        ["L", "Pulled back", "1/1/2027 - 2/1/2027"],
        ["L", "Newcomer", "4/15/2027 - 5/1/2027"],
    ]
    lay = build_compare_layout(
        compare_onepager_docs(_doc(prior, "p.xlsx"), _doc(current, "c.xlsx")), TODAY, "Ghost"
    )
    a, b = _placed(lay, "Pulled back"), _placed(lay, "Newcomer")
    assert a.ghost_x1 is not None and b.x0 is not None and a.ghost_x1 > b.x0  # the ghost overhangs
    assert a.row != b.row, "the newcomer was packed under the ghost"
    for (lane, row), exts in _extents(lay).items():
        exts.sort()
        for (_, a1), (b0, _) in pairwise(exts):
            assert a1 <= b0 + 0.01, f"lane {lane} row {row}: extents overlap"
