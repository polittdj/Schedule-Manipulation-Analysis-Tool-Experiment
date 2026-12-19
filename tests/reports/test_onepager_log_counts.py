"""The CHANGE SUMMARY's counts and the CHANGE LOG's completeness (ADR-0545; review of 2026-12-01).

Two findings of the adversarial review, both about a slide that shows LESS than the two lists
hold — and both about what the slide then says of the rest:

* **Rows left off at capacity.** A comparison that does not fit one slide leaves its LAST sheet
  rows off it, by name. The swimlane's CHANGE SUMMARY box then recounted itself over the rows
  that were DRAWN: 150 rows that all slipped 7 days, the last two of the sheet 403, read
  ``slipped 57 · worst slip: Work package 000 (+7 cal d)`` beside a per-swimlane table, a
  takeaway and an Excel sheet that said 75 and +403 — and ended ``+8 more in the change log``
  where the log held 26 more for that swimlane. Rows are left off in SHEET order, so the worst
  slip can be exactly the one the box dropped. The box is the SWIMLANE's: its counts, its worst
  slip and its change lines are those of the comparison the slide was given, whether or not a
  row could be drawn, and ``+N more in the change log`` is that swimlane's entries in the
  change log minus the entries the box shows.
* **A date window.** The change log was built from the window's part of the comparison, under
  three sentences that call it the complete record. It is built from the WHOLE comparison
  (``compare_tableset(..., full=)``, ``build_compare_layout(..., full=)``): the Excel sheet
  lists every change, the box's ``+N more`` agrees with it, and the workbook's notes say what
  the window narrows (the compared rows, the per-swimlane counts) and what it does not.

Red-first (2026-12-01, against d15cd034's ``src``): 9 red, 4 green. Green there: the three
tests marked CONTROL and the first mutation twin (it IS the as-found rule). Red by value for the
capacity tests (57 where the list says 75; no line with +403; +7 where the log holds 25 more);
red on the missing ``full=`` / ``logged`` / ``change_log_scope`` for the window tests, whose
by-value red is the surface tests' (``tests/web``, ``tests/lodestar``: the real upload, the real
window, the real export). The mutation twins restore each as-found rule in memory and go red BY
NAME.
"""

from __future__ import annotations

import datetime as dt
import re

import pytest

from reports.page_space_oracle import faults
from schedule_forensics.reports import onepager as op
from schedule_forensics.reports import onepager_compare as oc
from schedule_forensics.reports.onepager import OnePagerDoc, OnePagerItem

D = dt.date
TODAY = D(2027, 4, 15)
LANES = ("Guidance", "Structures")
WORST = {"Guidance": "Flight software release", "Structures": "Primary structure delivery"}


def _doc(items: list[OnePagerItem], source: str) -> OnePagerDoc:
    return OnePagerDoc(source, "S", tuple(op.keyed(items)), (), ())


def _over_capacity() -> oc.CompareDoc:
    """150 activities in two swimlanes, every one slipped 7 calendar days — except the LAST two
    rows of the sheet, one per swimlane, which slipped 403: the rows a full slide leaves off."""
    current = [
        OnePagerItem(LANES[i % 2], f"Work package {i:03d}", D(2027, 2, 1), D(2027, 11, 30), i + 2)
        for i in range(148)
    ]
    current += [
        OnePagerItem(lane, WORST[lane], D(2027, 2, 1), D(2028, 12, 30), 150 + k)
        for k, lane in enumerate(LANES)
    ]
    prior = [OnePagerItem(i.lane, i.name, i.start, D(2027, 11, 23), i.row) for i in current]
    return oc.compare_onepager_docs(_doc(prior, "Oct.xlsx"), _doc(current, "Nov.xlsx"))


@pytest.fixture(scope="module")
def pair() -> oc.CompareDoc:
    return _over_capacity()


@pytest.fixture(scope="module")
def slide(pair: oc.CompareDoc) -> oc.CompareLayout:
    return oc.build_compare_layout(pair, TODAY, "Capacity", oc.compare_subtitle(pair, TODAY))


def _lane_rows(doc: oc.CompareDoc, lane: str) -> list[oc.CompareRow]:
    return [r for r in doc.rows if oc.lane_key(r.lane) == oc.lane_key(lane)]


def _logged(doc: oc.CompareDoc, lane: str) -> int:
    """The swimlane's entries in the change log of ``doc``."""
    return sum(1 for e in oc.change_log(doc) if oc.lane_key(e.lane) == oc.lane_key(lane))


def _box(lay: oc.CompareLayout, lane: str) -> oc.SummaryBox:
    return next(b for b in lay.summaries if lay.lanes[b.lane].name == lane)


def _count(box: oc.SummaryBox, label: str) -> int:
    m = re.search(rf"(?:^| · ){re.escape(label)} (\d+)", " ".join(box.lines))
    return int(m.group(1)) if m else 0


def _more(box: oc.SummaryBox) -> int:
    """The ``N`` of the box's last line ``+N more in the change log`` (0: it has no such line)."""
    m = re.fullmatch(r"\+(\d+) more in the change log", box.lines[-1])
    return int(m.group(1)) if m else 0


def _named(box: oc.SummaryBox, rows: list[oc.CompareRow]) -> list[str]:
    """The change line the box shows AS its worst slip (``worst slip: <line>``) — ``[]`` or one.
    LODESTAR 2.6: that line shows its entry, and the task is not listed again."""
    text = " ".join(box.lines)
    return [line for line in oc.summary_lines(rows) if f"worst slip: {line}" in text]


def _shown(box: oc.SummaryBox, rows: list[oc.CompareRow]) -> list[str]:
    """The swimlane's OTHER change lines the box shows — a prefix of their order, each one whole
    (the worst slip's line, :func:`_named`, is the head's and is not among them)."""
    text = " ".join(box.lines)
    named = _named(box, rows)
    entries = [line for line in oc.summary_lines(rows) if line not in named]
    shown = [line for line in entries if line in text]
    assert shown == entries[: len(shown)], "the lines shown are not a prefix"
    return shown


def _left_off_is_the_worst(pair: oc.CompareDoc, lay: oc.CompareLayout) -> None:
    """The premise of every capacity test: the two 403-day slips are among the rows left off."""
    assert 0 < len(lay.left_off) < 150 and len(lay.items) + len(lay.left_off) == 150
    drawn = {p.name for p in lay.items}
    for lane in LANES:
        assert WORST[lane] not in drawn
        assert any(line.startswith(f"{lane} · {WORST[lane]} — slipped") for line in lay.left_off)
        assert any(p.lane == _box(lay, lane).lane for p in lay.items)  # the band IS drawn


def _states_the_swimlane(pair: oc.CompareDoc, lay: oc.CompareLayout) -> None:
    """The box states the SWIMLANE's counts and its worst slip — the comparison's, not the rows
    the slide had room for — and names the worst slip ONCE, as its own change line.

    LODESTAR 2.6 (the operator's request of 2026-12-18): the worst slip was named in the head
    (``worst slip: X (+403 cal d)``) AND again in a line of its own (``X: finish +403 cal d``);
    the head now carries that line (``worst slip: X: finish +403 cal d``) and the last assertion
    is INVERTED — the task is named exactly once."""
    for summary in pair.lanes:
        box = _box(lay, summary.lane)
        text = " ".join(box.lines)
        assert _count(box, "slipped") == summary.slipped == 75, text[:80]
        assert f"worst slip: {WORST[summary.lane]}: finish +403 cal d" in text, text[:120]
        assert text.count(WORST[summary.lane]) == 1, "the worst slip is named more than once"


def _more_agrees_with_the_log(pair: oc.CompareDoc, lay: oc.CompareLayout) -> None:
    """``+N more in the change log`` = the swimlane's change-log entries minus the entries shown
    (the worst slip's line shows its entry: LODESTAR 2.6)."""
    for lane in LANES:
        box, rows = _box(lay, lane), _lane_rows(pair, lane)
        shown, more, named = _shown(box, rows), _more(box), len(_named(box, rows))
        assert 0 < len(shown) < 75 and more > 0, (len(shown), more)
        assert more + len(shown) + named == _logged(pair, lane) == 75, (more, len(shown), named)


# ── rows left off at capacity ─────────────────────────────────────────────────────────────────


def test_over_capacity_the_box_states_the_swimlanes_counts_and_its_worst_slip(
    pair: oc.CompareDoc, slide: oc.CompareLayout
) -> None:
    _left_off_is_the_worst(pair, slide)
    _states_the_swimlane(pair, slide)


def test_plus_n_more_is_the_swimlanes_change_log_entries_minus_the_lines_shown(
    pair: oc.CompareDoc, slide: oc.CompareLayout
) -> None:
    _left_off_is_the_worst(pair, slide)
    _more_agrees_with_the_log(pair, slide)


def test_the_box_the_summary_table_the_takeaway_and_the_subtitle_agree_when_rows_are_left_off(
    pair: oc.CompareDoc, slide: oc.CompareLayout
) -> None:
    """One comparison, four readings of its counts: the slide's boxes, the Excel export's
    per-swimlane table (the page's table reads the same ``doc.lanes``), the totals the takeaway
    quotes, and the slide's subtitle."""
    _left_off_is_the_worst(pair, slide)
    tables = {t.title: t for t in oc.compare_tableset(pair).tables}
    table = {r[0]: r for r in tables["Per-swimlane summary"].rows}
    for lane in LANES:
        box = _box(slide, lane)
        assert _count(box, "slipped") == table[lane][1] == 75
        assert (table[lane][9], table[lane][10]) == (WORST[lane], 403)
    boxes = sum(_count(b, "slipped") for b in slide.summaries)
    assert boxes == table["Total"][1] == pair.totals.slipped == 150
    assert "150 slipped" in slide.subtitle and "rows left off" in slide.subtitle
    assert pair.totals.worst_slip_days == 403  # what the takeaway's "Worst slip" quotes
    assert len(tables["Change log"].rows) == 150 == sum(_logged(pair, lane) for lane in LANES)


def test_the_slide_says_its_summaries_count_the_rows_it_left_off(
    pair: oc.CompareDoc, slide: oc.CompareLayout
) -> None:
    """A band of 57 drawn rows beside ``slipped 75`` is said, not left to be worked out — in the
    sentence that counts the rows left off (the left-off notice's lead on both pages, a line of
    the workbook's Notes; never a note of its own, which would be filed under "Read with an
    assumption") — and only when rows are left off."""
    said = [n for n in slide.notes if "CHANGE SUMMARY" in n]
    assert len(said) == 1 and said[0].endswith(oc.SUMMARY_COUNTS_ALL)
    assert said[0].startswith(
        "This comparison does not fit one slide even at the smallest size: the last "
        f"{len(slide.left_off)} rows of the sheet are left off the slide (named below)"
    )
    assert "every row of its swimlane" in oc.SUMMARY_COUNTS_ALL
    assert "the rows left off the slide included" in oc.SUMMARY_COUNTS_ALL
    small = oc.build_compare_layout(
        oc.compare_onepager_docs(
            _doc([OnePagerItem("A", "One", D(2027, 2, 1), D(2027, 3, 1), 2)], "p.xlsx"),
            _doc([OnePagerItem("A", "One", D(2027, 2, 1), D(2027, 3, 9), 2)], "c.xlsx"),
        ),
        TODAY,
        "Small",
    )
    assert not small.left_off and not [n for n in small.notes if "CHANGE SUMMARY" in n]


def test_control_a_longer_box_still_keeps_the_page(slide: oc.CompareLayout) -> None:
    """CONTROL (green before and after): the box now lists the whole swimlane's lines, and no
    line of it leaves its box or the slide — the independent page-space oracle's verdict."""
    assert faults(slide) == []
    for box in slide.summaries:
        assert box.pt >= oc.SUMMARY_MIN and "…" not in "".join(box.lines)
        assert len(box.lines) * box.pt * oc.SUMMARY_PITCH <= box.y1 - box.y0 - 1.5 + 0.01


def test_a_slide_that_holds_every_row_is_the_slide_it_was() -> None:
    """CONTROL (green before and after): with nothing left off and no window the boxes are the
    ones the comparison always drew — ``full`` given or not."""
    prior = [OnePagerItem("A", f"Task {i}", D(2027, 2, 1), D(2027, 3, 1), i + 2) for i in range(6)]
    current = [
        OnePagerItem(i.lane, i.name, i.start, i.finish + dt.timedelta(days=3 * k), i.row)
        for k, i in enumerate(prior)
    ]
    doc = oc.compare_onepager_docs(_doc(prior, "p.xlsx"), _doc(current, "c.xlsx"))
    lay = oc.build_compare_layout(doc, TODAY, "T")
    assert not lay.left_off and _more(lay.summaries[0]) == 0
    assert lay.summaries[0].lines[0].startswith("slipped 5 · unchanged 1")
    assert "Task 5: finish +15 cal d" in " ".join(lay.summaries[0].lines)


def _as_found(lay: oc.CompareLayout, real: object) -> object:
    """The as-found rule, in memory: the box recounted over the rows the slide DREW."""
    drawn = {p.name for p in lay.items}

    def box(s: oc.LaneSummary, rows: list[oc.CompareRow], *a: object, **_kw: object) -> object:
        kept = [r for r in rows if r.name in drawn]
        return real(oc._summary(s.lane, kept), kept, *a[:3])  # type: ignore[operator]

    return box


def test_mutation_a_box_recounted_over_the_rows_drawn_hides_the_worst_slip(
    pair: oc.CompareDoc, slide: oc.CompareLayout, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(oc, "_summary_box", _as_found(slide, oc._summary_box))
    broken = oc.build_compare_layout(pair, TODAY, "Capacity")
    _left_off_is_the_worst(pair, broken)  # the same rows are left off: only the boxes differ
    assert _count(_box(broken, "Guidance"), "slipped") == sum(
        1 for p in broken.items if p.lane == _box(broken, "Guidance").lane
    )
    with pytest.raises(AssertionError, match=r"worst slip: Work package"):
        _states_the_swimlane(pair, broken)
    with pytest.raises(AssertionError):
        _more_agrees_with_the_log(pair, broken)


def test_mutation_a_pointer_that_counts_only_the_boxs_own_lines_disagrees_with_the_log(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """``+N more`` taken from the lines the box was handed (the as-found count), under a window
    that keeps a changed row of the swimlane off the slide."""
    full, view, lay = _windowed()
    _window_more_agrees(full, view, lay)
    real = oc._summary_box
    monkeypatch.setattr(oc, "_summary_box", lambda s, rows, *a, **_kw: real(s, rows, *a[:3]))
    broken = oc.build_compare_layout(view, TODAY, "T", window=WIN, full=full)
    with pytest.raises(AssertionError, match="more"):
        _window_more_agrees(full, view, broken)


# ── a date window ─────────────────────────────────────────────────────────────────────────────

WIN = (D(2027, 1, 1), D(2027, 12, 31))


def _it(lane: str, name: str, start: D, finish: D, row: int) -> OnePagerItem:
    return OnePagerItem(lane, name, start, finish, row)


def _window_docs() -> tuple[oc.CompareDoc, oc.CompareDoc, list[str]]:
    """``(the whole comparison, the window's part, the rows the window leaves off)``: swimlane
    Payload has one slip inside 2027 and TWO changed rows wholly in 2028 (a 92-day slip — larger
    than the one on the slide — and a new row); swimlane Bus lies wholly in 2028."""
    prior = [
        _it("Payload", "Sensor fit", D(2027, 3, 1), D(2027, 4, 1), 2),
        _it("Payload", "Sensor test", D(2027, 5, 1), D(2027, 5, 1), 3),
        _it("Payload", "Late delivery", D(2028, 2, 1), D(2028, 3, 1), 4),
        _it("Bus", "Harness", D(2028, 4, 1), D(2028, 5, 1), 5),
    ]
    current = [
        _it("Payload", "Sensor fit", D(2027, 3, 1), D(2027, 4, 20), 2),
        _it("Payload", "Sensor test", D(2027, 5, 1), D(2027, 5, 1), 3),
        _it("Payload", "Late delivery", D(2028, 2, 1), D(2028, 6, 1), 4),
        _it("Payload", "Late addition", D(2028, 7, 1), D(2028, 7, 1), 5),
        _it("Bus", "Harness", D(2028, 4, 1), D(2028, 5, 9), 6),
    ]
    full = oc.compare_onepager_docs(_doc(prior, "March.xlsx"), _doc(current, "April.xlsx"))
    view, omitted = oc.window_compare(full, WIN)
    assert len(omitted) == 3 and [r.name for r in view.rows] == ["Sensor fit", "Sensor test"]
    return full, view, omitted


def _windowed() -> tuple[oc.CompareDoc, oc.CompareDoc, oc.CompareLayout]:
    """``(the whole comparison, the window's part, the windowed slide)`` of :func:`_window_docs`
    — the slide laid out as the page lays it out: WITH the whole comparison."""
    full, view, _omitted = _window_docs()
    return full, view, oc.build_compare_layout(view, TODAY, "T", window=WIN, full=full)


def _window_more_agrees(full: oc.CompareDoc, view: oc.CompareDoc, lay: oc.CompareLayout) -> None:
    box = _box(lay, "Payload")
    shown = _shown(box, _lane_rows(view, "Payload"))
    assert shown == ["Sensor fit: finish +19 cal d"]
    assert not _named(box, _lane_rows(view, "Payload"))  # one changed task: no worst slip
    assert _logged(full, "Payload") == 3 and _logged(view, "Payload") == 1
    assert _more(box) + len(shown) == _logged(full, "Payload"), f"+{_more(box)} more"
    assert box.lines[-1] == "+2 more in the change log"


def test_under_a_date_window_plus_n_more_counts_the_whole_change_log() -> None:
    full, view, lay = _windowed()
    assert [ln.name for ln in lay.lanes] == ["Payload"]  # Bus is wholly outside: no band
    _window_more_agrees(full, view, lay)
    # the COUNTS stay the window's (ADR-0527: the slide, the tables and the takeaway are scoped)
    box = _box(lay, "Payload")
    assert box.lines[0].startswith("slipped 1 · unchanged 1")
    # LODESTAR 2.6: the box holds ONE changed task — no "worst slip" (was "worst slip: Sensor fit
    # (+19 cal d)" beside the task's own line); the task is named once
    assert "worst slip" not in " ".join(box.lines)
    assert " ".join(box.lines).count("Sensor fit") == 1
    assert faults(lay) == []
    # a caller that hands over no whole comparison is taken to have given it: no pointer
    alone = oc.build_compare_layout(view, TODAY, "T", window=WIN)
    assert _more(_box(alone, "Payload")) == 0


def test_a_box_that_shows_every_line_it_was_given_still_points_at_the_rest() -> None:
    """``_summary_box`` itself: ``logged`` is the swimlane's entries in the complete log."""
    # one slip, one unchanged: one line of the box's own
    rows = [r for r in _window_docs()[1].rows if r.lane == "Payload"]
    roomy = oc._summary_box(oc._summary("Payload", rows), rows, 0, 100.0, 300.0, 3)
    assert roomy.lines[-2:] == ["Sensor fit: finish +19 cal d", "+2 more in the change log"]
    assert oc._summary_box(oc._summary("Payload", rows), rows, 0, 100.0, 300.0).lines[-1] == (
        "Sensor fit: finish +19 cal d"
    )
    one_line = oc._summary_box(oc._summary("Payload", rows), rows, 0, 100.0, 105.6, 3)
    assert len(one_line.lines) == 1 and one_line.lines[0].endswith("+3 in the change log")
    # a count below the box's own lines is not a count of the log that holds them
    assert oc._summary_box(oc._summary("Payload", rows), rows, 0, 100.0, 300.0, 0).lines[-1] == (
        "Sensor fit: finish +19 cal d"
    )


def test_the_excel_change_log_is_the_whole_comparisons_under_a_date_window() -> None:
    full, view, omitted = _window_docs()
    tables = {
        t.title.split(" — ")[0]: t
        for t in oc.compare_tableset(view, WIN, omitted, full=full).tables
    }
    log = [(r[2], r[4]) for r in tables["Change log"].rows]
    assert log == [(e.name, e.text) for e in oc.change_log(full)] and len(log) == 4
    assert ("Late delivery", "finish +92 cal d (3/1/28 to 6/1/28)") in log
    assert ("Late addition", "new") in log and (
        "Harness",
        "finish +8 cal d (5/1/28 to 5/9/28)",
    ) in log
    # the compared rows and the per-swimlane counts are the WINDOW's, as they were
    assert [r[1] for r in tables["Compared items"].rows] == ["Sensor fit", "Sensor test"]
    assert [r[0] for r in tables["Per-swimlane summary"].rows] == ["Payload", "Total"]
    notes = [r[0] for r in tables["Notes"].rows]
    head = next(n for n in notes if n.startswith("date window 2027-01-01 to 2027-12-31: 3 item(s)"))
    assert head.endswith(
        "wholly outside it left off the slide and off this workbook's Compared items and "
        "Per-swimlane summary tables — the Change log table is the whole comparison's and is "
        "not cut by the window"
    )
    assert oc.change_log_scope(full, view) in notes
    assert sum(n.startswith("left off (outside the window): ") for n in notes) == 3


def test_the_scope_sentence_counts_the_entries_a_window_leaves_off() -> None:
    full, view, _omitted = _window_docs()
    assert oc.change_log_scope(full, view) == (
        "The date window does not narrow the change log: of its 4 entries, 3 are for items the "
        "window leaves off the slide."
    )
    assert oc.change_log_scope(full, full) == ""  # no window: nothing to reconcile
    one, _ = oc.window_compare(full, (D(2027, 1, 1), D(2028, 6, 30)))
    assert oc.change_log_scope(full, one) == (
        "The date window does not narrow the change log: of its 4 entries, 1 is for an item the "
        "window leaves off the slide."
    )


def test_a_tableset_given_only_the_windows_part_says_the_workbook_is_the_windows() -> None:
    """CONTROL (green before and after): a caller that hands over no whole comparison gets the
    window's log — and the sentence that was always true of it ("left off the slide and this
    workbook"), never the new one."""
    _full, view, omitted = _window_docs()
    tables = {t.title.split(" — ")[0]: t for t in oc.compare_tableset(view, WIN, omitted).tables}
    assert [r[2] for r in tables["Change log"].rows] == ["Sensor fit"]
    notes = [r[0] for r in tables["Notes"].rows]
    assert any(n.endswith("wholly outside it left off the slide and this workbook") for n in notes)
    assert not any("does not narrow" in n for n in notes)
