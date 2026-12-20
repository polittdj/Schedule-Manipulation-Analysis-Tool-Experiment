"""Matching two One-Pager lists by Unique ID — the COMPARE's half (ADR-0545, LODESTAR 2.2).

The operator (2026-11-30): match the prior and the current list "by Unique ID regardless of row
order. If the name differs, draw the CURRENT name and note the change in the Change Log." The
plan attack then refuted the first matching rule on six real-shaped cases (a blank id cell read
as REMOVED + NEW, a list whose new column was still empty, an id typed under two swimlanes whose
answer depended on row order, ``7`` against ``07``, an exact duplicate row), so the rule pinned
here is the corrected one:

1. identical rows collapse first, as they always did;
2. rows that carry the same Unique ID — one that identifies its row in BOTH lists — are one item,
   whatever its row, name or swimlane; the CURRENT name and swimlane are drawn, the prior ones
   recorded (``prior_name`` / ``prior_lane``) and logged (:func:`change_log`);
3. an id on two different rows of one list identifies neither;
4. EVERY row the ids did not match goes through LODESTAR 2.1's swimlane-and-name rule — except
   that two rows which each carry their own id are two tasks and never pair by name;
5. a list without the column compares exactly as 2.1 compared it (pinned on the pristine tree).

Red-first (2026-11-30): run with ``PYTHONPATH`` at the pristine tree f9b2a466's ``src`` — the
stage note (S0-data) holds the per-test record. :data:`PRISTINE_COMPARES` was DERIVED there.
"""

from __future__ import annotations

import dataclasses
import hashlib
import json
import random
import sys
import types
from collections.abc import Sequence
from pathlib import Path
from typing import Any

import pytest

import schedule_forensics.reports.onepager as op
import schedule_forensics.reports.onepager_compare as oc
from schedule_forensics.web import onepager_actions as actions
from web.onepager_twin import twin_xlsx

_Row = tuple[object, ...]
_CAP = 10 * 1024 * 1024
HEAD6: _Row = ("Swimlane Name", "Unique ID", "Task", "Start", "Finish", "Complete")
HEAD5: _Row = ("Swimlane Name", "Task", "Start", "Finish", "Complete")
#: Last month's list and this month's — the example pair LODESTAR ships, with one task RENAMED
#: (105: "MET Testing" is now "MET Test Campaign"), every row of the current list in another
#: place, the CDR (104) new and the readiness review (107) gone.
PRIOR: tuple[_Row, ...] = (
    HEAD6,
    ("Flight Manifests", 101, "Boots 1", "6/1/2027", "6/1/2027", ""),
    ("Flight Manifests", 102, "Boots 2", "3/28/2028", "3/28/2028", ""),
    ("Dallas", 103, "Uncrewed Lander Campaign", "4/20/2027", "7/15/2027", ""),
    ("Crew Life", 105, "MET Testing", "12/1/2026", "3/31/2027", "In Progress"),
    ("Crew Life", 106, "MET On-Dock", "10/15/2026", "10/15/2026", "Complete"),
    ("Crew Life", 107, "Crew Readiness Review", "2/1/2027", "2/1/2027", ""),
)
CURRENT: tuple[_Row, ...] = (
    HEAD6,
    ("Crew Life", 106, "MET On-Dock", "10/15/2026", "10/15/2026", "Complete"),
    ("Crew Life", 105, "MET Test Campaign", "12/1/2026", "4/30/2027", "Complete"),
    ("Dallas", 104, "CDR", "9/25/2027", "9/25/2027", ""),
    ("Dallas", 103, "Uncrewed Lander Campaign", "4/20/2027", "6/20/2027", ""),
    ("Flight Manifests", 102, "Boots 2", "3/28/2028", "3/28/2028", ""),
    ("Flight Manifests", 101, "Boots 1", "6/27/2027", "6/27/2027", ""),
)


def _doc(rows: Sequence[_Row], name: str) -> op.OnePagerDoc:
    got = actions.read_list(twin_xlsx(rows), name, max_bytes=_CAP)
    assert not isinstance(got, str), got
    return got


def _cmp(prior: Sequence[_Row], current: Sequence[_Row]) -> oc.CompareDoc:
    return oc.compare_onepager_docs(_doc(prior, "prior.xlsx"), _doc(current, "current.xlsx"))


def _seen(doc: oc.CompareDoc) -> list[tuple[str, str, str]]:
    """``(status, swimlane, name)`` per row — what the slide draws, in the order it draws it."""
    return [(r.status, r.lane, r.name) for r in doc.rows]


def _without_b(rows: Sequence[_Row]) -> tuple[_Row, ...]:
    return tuple((*row[:1], *row[2:]) for row in rows)


# ── the operator's case ───────────────────────────────────────────────────────────────────────


def test_a_renamed_task_is_one_item_under_its_current_name_and_the_change_is_logged() -> None:
    doc = _cmp(PRIOR, CURRENT)
    assert _seen(doc) == [
        (oc.UNCHANGED, "Crew Life", "MET On-Dock"),
        (oc.SLIPPED, "Crew Life", "MET Test Campaign"),
        (oc.ADDED, "Dallas", "CDR"),
        (oc.PULLED_IN, "Dallas", "Uncrewed Lander Campaign"),
        (oc.UNCHANGED, "Flight Manifests", "Boots 2"),
        (oc.SLIPPED, "Flight Manifests", "Boots 1"),
        (oc.REMOVED, "Crew Life", "Crew Readiness Review"),
    ]
    renamed = doc.rows[1]
    assert (renamed.name, renamed.prior_name, renamed.uid) == (
        "MET Test Campaign",
        "MET Testing",
        "105",
    )
    assert renamed.renamed and not renamed.respelled and not renamed.rehomed
    assert (renamed.prior_row, renamed.current_row, renamed.finish_delta_days) == (5, 3, 30)
    # ONE item: nothing named "MET Testing" is left over as REMOVED, nothing is NEW but the CDR
    assert "MET Testing" not in [r.name for r in doc.rows]
    t = doc.totals
    assert (t.new, t.removed, t.slipped, t.pulled_in, t.unchanged, t.renamed) == (1, 1, 2, 1, 2, 1)
    assert doc.uid_pairs == 5 and doc.problems == ()
    assert doc.notes == (
        "row 3 (Crew Life · MET Test Campaign): Unique ID 105 was named “MET Testing” in the "
        "prior list (row 5) — one item, drawn under its current name",
    )
    log = {e.uid: e for e in oc.change_log(doc)}
    assert log["105"].changes == (
        "renamed (was “MET Testing”)",
        "finish +30 cal d (3/31/27 to 4/30/27)",
    )
    assert (log["105"].name, log["105"].lane, log["105"].prior_name) == (
        "MET Test Campaign",
        "Crew Life",
        "MET Testing",
    )


def test_the_same_pair_without_the_column_is_the_2_1_answer_one_removed_and_one_new() -> None:
    """The control: with no ids the rename CANNOT be followed — it is what 2.1 said it was."""
    doc = _cmp(_without_b(PRIOR), _without_b(CURRENT))
    assert (oc.ADDED, "Crew Life", "MET Test Campaign") in _seen(doc)
    assert (oc.REMOVED, "Crew Life", "MET Testing") in _seen(doc)
    assert (doc.totals.new, doc.totals.removed, doc.totals.renamed, doc.uid_pairs) == (2, 2, 0, 0)
    assert all(not (r.uid or r.prior_name or r.prior_lane) for r in doc.rows)


@pytest.mark.parametrize("seed", range(8))
def test_the_order_of_the_rows_changes_nothing(seed: int) -> None:
    """ "Regardless of row order": both lists shuffled, the same comparison row for row (the rows
    come out in the current sheet's order, so they are compared by id, not by position)."""
    rnd = random.Random(seed)  # a reproducible shuffle
    p, c = list(PRIOR[1:]), list(CURRENT[1:])
    rnd.shuffle(p)
    rnd.shuffle(c)
    base, got = _cmp(PRIOR, CURRENT), _cmp((HEAD6, *p), (HEAD6, *c))

    def facts(doc: oc.CompareDoc) -> dict[str, tuple[Any, ...]]:
        return {
            r.uid: (r.status, r.lane, r.name, r.prior_name, r.start_delta_days, r.finish_delta_days)
            for r in doc.rows
        }

    assert facts(got) == facts(base) and len(got.rows) == 7
    assert dataclasses.replace(got.totals) == base.totals
    assert {e.uid: e.changes for e in oc.change_log(got)} == {
        e.uid: e.changes for e in oc.change_log(base)
    }


# ── a blank id never makes a row new and removed ──────────────────────────────────────────────


def test_a_current_list_whose_id_column_is_still_blank_compares_by_name() -> None:
    """The month the column is added to the template but not yet filled in: NOT every row
    removed and new again (the plan attack's E2b) — every row matched as 2.1 matched it."""
    blank = tuple(r if r is HEAD6 else (r[0], "", *r[2:]) for r in CURRENT)
    doc = _cmp(PRIOR, blank)
    plain = _cmp(_without_b(PRIOR), _without_b(CURRENT))
    assert [(r.status, r.name) for r in doc.rows] == [(r.status, r.name) for r in plain.rows]
    assert (doc.totals.new, doc.totals.removed, doc.uid_pairs) == (2, 2, 0)  # the rename only
    assert doc.totals.unchanged == 2 and doc.totals.slipped == 1 and doc.totals.pulled_in == 1
    assert doc.notes[-1] == (
        "only the PRIOR list carries Unique IDs (the current list has none) — every row was "
        "matched by its swimlane and name"
    )


def test_one_blank_id_cell_falls_to_the_name_rule_for_that_row_only() -> None:
    cur = list(CURRENT)
    cur[5] = ("Flight Manifests", "", *cur[5][2:])  # Boots 2, its id cell left blank
    doc = _cmp(PRIOR, cur)
    assert _seen(doc) == _seen(_cmp(PRIOR, CURRENT))  # the same picture, the rename included
    boots2 = next(r for r in doc.rows if r.name == "Boots 2")
    assert (boots2.status, boots2.uid, boots2.prior_row) == (oc.UNCHANGED, "", 3)
    assert doc.uid_pairs == 4 and doc.totals.renamed == 1


def test_a_list_without_the_column_against_one_with_it_compares_by_name_and_says_so() -> None:
    doc = _cmp(_without_b(PRIOR), CURRENT)
    assert [(r.status, r.name) for r in doc.rows] == [
        (r.status, r.name) for r in _cmp(_without_b(PRIOR), _without_b(CURRENT)).rows
    ]
    assert doc.uid_pairs == 0 and doc.notes[-1] == (
        "only the CURRENT list carries Unique IDs (the prior list has none) — every row was "
        "matched by its swimlane and name"
    )
    # the current rows still SHOW their id; nothing was renamed, because nothing was followed
    assert [r.uid for r in doc.rows if r.current_row] == ["106", "105", "104", "103", "102", "101"]
    assert all(not r.prior_name for r in doc.rows)


# ── what counts as the same id ────────────────────────────────────────────────────────────────


@pytest.mark.parametrize(
    "prior_id,current_id",
    [(7, "7"), (7, "07"), ("07", 7.0), ("A-12", "a\u201312"), ("1.1000000000000001", "1.1")],
)
def test_one_id_typed_two_ways_is_one_item(prior_id: object, current_id: object) -> None:
    doc = _cmp(
        (HEAD6, ("Flight", prior_id, "Boots 1", "6/1/2027", "6/1/2027", "")),
        (HEAD6, ("Flight", current_id, "Boots One", "6/1/2027", "6/1/2027", "")),
    )
    (row,) = doc.rows
    assert (row.status, row.name, row.prior_name, doc.uid_pairs) == (
        oc.UNCHANGED,
        "Boots One",
        "Boots 1",
        1,
    )


def test_two_outline_ids_are_two_tasks() -> None:
    """``1.1`` and ``1.10`` are different tasks — never folded as numbers."""
    doc = _cmp(
        (HEAD6, ("Flight", "1.1", "Alpha", "6/1/2027", "6/1/2027", "")),
        (HEAD6, ("Flight", "1.10", "Beta", "6/1/2027", "6/1/2027", "")),
    )
    assert _seen(doc) == [(oc.ADDED, "Flight", "Beta"), (oc.REMOVED, "Flight", "Alpha")]


# ── an id that repeats inside one list ────────────────────────────────────────────────────────

_A: _Row = ("Flight", 5, "Boots 1", "6/1/2027", "6/1/2027", "")
_B: _Row = ("Dallas", 5, "Boots 1", "6/1/2027", "6/1/2027", "")


@pytest.mark.parametrize("current", [(HEAD6, _A, _B), (HEAD6, _B, _A)])
def test_an_id_on_two_rows_identifies_neither_whatever_their_order(
    current: tuple[_Row, ...],
) -> None:
    """The plan attack's E1b: with "the first row keeps the id" the re-ordered list read as a
    swimlane move plus a NEW and a REMOVED. Both rows fall to the name rule and stay UNCHANGED."""
    doc = _cmp((HEAD6, _A, _B), current)
    assert sorted(_seen(doc)) == [
        (oc.UNCHANGED, "Dallas", "Boots 1"),
        (oc.UNCHANGED, "Flight", "Boots 1"),
    ]
    assert doc.uid_pairs == 0 and all(not r.prior_lane for r in doc.rows)
    assert sorted(doc.problems) == [
        "current.xlsx rows 2, 3: the Unique ID “5” is on 2 rows that are not the same row — it "
        "identifies none of them, so each is matched by its swimlane and name",
        "prior.xlsx rows 2, 3: the Unique ID “5” is on 2 rows that are not the same row — it "
        "identifies none of them, so each is matched by its swimlane and name",
    ]


def test_a_row_pasted_twice_is_drawn_once_and_still_matched_by_its_id() -> None:
    """Identical rows collapse FIRST (the plan attack's E6: a phantom NEW otherwise)."""
    doc = _cmp(
        (HEAD6, _A),
        (HEAD6, ("Flight", 5, "Boots One", "6/1/2027", "6/9/2027", ""), _A, _A),
    )
    assert doc.problems != ()  # 5 is now on two DIFFERENT current rows: it identifies neither
    doc = _cmp((HEAD6, _A), (HEAD6, _A, _A))
    assert _seen(doc) == [(oc.UNCHANGED, "Flight", "Boots 1")]
    assert doc.uid_pairs == 1 and doc.problems == ()
    assert any("the same swimlane, item and date 2 times — drawn once" in n for n in doc.notes)


def test_two_rows_that_differ_only_in_their_id_are_two_items() -> None:
    twin: _Row = ("Flight", 6, "Boots 1", "6/1/2027", "6/1/2027", "")
    doc = _cmp((HEAD6, _A, twin), (HEAD6, twin, _A))
    assert [(r.status, r.uid) for r in doc.rows] == [(oc.UNCHANGED, "6"), (oc.UNCHANGED, "5")]
    assert doc.uid_pairs == 2 and not any("drawn once" in n for n in doc.notes)


# ── two rows with their own ids are two tasks ─────────────────────────────────────────────────


def test_the_same_name_under_two_different_ids_is_one_removed_and_one_new() -> None:
    """The plan attack's E2d: an id reused for another task must not be laundered into "the
    same task" by its name."""
    doc = _cmp((HEAD6, _A), (HEAD6, ("Flight", 6, "Boots 1", "6/1/2027", "6/1/2027", "")))
    assert _seen(doc) == [(oc.ADDED, "Flight", "Boots 1"), (oc.REMOVED, "Flight", "Boots 1")]
    assert doc.notes == (
        "row 2 (Flight · Boots 1, Unique ID 6) and prior row 2 (Unique ID 5) share a swimlane "
        "and a name but not a Unique ID — two tasks: one new, one removed, never matched by name",
    )
    # ...and it is NOT reported as a swimlane move: both rows sit under the same swimlane
    assert not any("under different swimlanes" in n for n in doc.notes)


def test_two_lists_numbered_differently_say_so_in_one_note_that_names_every_row() -> None:
    """Both lists carry ids but not the SAME ids (last month's column held something else): by
    the rule every row is one removed and one new — so the comparison must say what happened,
    once, naming every row, and how to get the 2.1 match back. Never a silent wall of NEW."""
    renumbered = tuple(r if r is HEAD6 else (r[0], 900 + int(str(r[1])), *r[2:]) for r in PRIOR)
    doc = _cmp(PRIOR, renumbered)
    assert (doc.totals.new, doc.totals.removed, doc.uid_pairs) == (6, 6, 0)
    note, done_gone = doc.notes
    assert done_gone == (
        "1 item(s) marked complete in the prior list are not in the current list: “MET On-Dock”"
    )
    assert note.startswith(
        "6 rows share a swimlane and a name with a prior row but not a Unique ID — two tasks "
        "each: one new, one removed, never matched by name: row 2 (Flight Manifests · Boots 1, "
        "Unique ID 1001) and prior row 2 (Unique ID 101); row 3 ("
    )
    assert note.count(" and prior row ") == 6 and note.endswith(
        " If the two lists number the same tasks differently, the ids cannot be followed: "
        "correct them, or remove the column from both lists to match by swimlane and name."
    )
    # two such rows among many matched ones: named, without the hint
    cur = list(PRIOR)
    cur[1] = ("Flight Manifests", 901, *cur[1][2:])
    cur[2] = ("Flight Manifests", 902, *cur[2][2:])
    (few,) = _cmp(PRIOR, cur).notes
    assert few.startswith("2 rows share a swimlane and a name") and "number the same" not in few
    assert few.endswith(
        "row 3 (Flight Manifests · Boots 2, Unique ID 902) and prior row 3 (Unique ID 102)."
    )


def test_a_repeated_name_whose_copies_each_carry_an_id_is_never_a_duplicate_name() -> None:
    def review(uid: object, day: str) -> _Row:
        return ("Ops", uid, "Monthly Review", day, day, "")

    prior = (HEAD6, review(1, "1/5/2027"), review(2, "2/5/2027"), review(3, "3/5/2027"))
    current = (HEAD6, review(2, "2/9/2027"), review(3, "3/5/2027"), review(4, "4/5/2027"))
    doc = _cmp(prior, current)
    assert [(r.status, r.uid, r.finish_delta_days) for r in doc.rows] == [
        (oc.SLIPPED, "2", 4),  # followed by its id through a date change: no guess needed
        (oc.UNCHANGED, "3", 0),
        (oc.ADDED, "4", None),
        (oc.REMOVED, "1", None),
    ]
    assert doc.problems == () and doc.totals.ambiguous == 0
    # the same four reviews WITHOUT ids are what 2.1 called them: unpaired copies on both sides
    plain = _cmp(_without_b(prior), _without_b(current))
    assert plain.totals.ambiguous == 4 and plain.totals.unchanged == 1


def test_a_copy_without_an_id_beside_copies_with_one_is_still_a_duplicate_name() -> None:
    """Mixed: the leftover copies could be one another (only one side of each pair has an id),
    so they are compared with nothing — 2.1's caution, kept."""
    prior = (
        HEAD6,
        ("Ops", 1, "Monthly Review", "1/5/2027", "1/5/2027", ""),
        ("Ops", "", "Monthly Review", "2/5/2027", "2/5/2027", ""),
    )
    current = (
        HEAD6,
        ("Ops", 1, "Monthly Review", "1/5/2027", "1/5/2027", ""),
        ("Ops", "", "Monthly Review", "3/5/2027", "3/5/2027", ""),
    )
    doc = _cmp(prior, current)
    assert [(r.status, r.uid) for r in doc.rows] == [
        (oc.UNCHANGED, "1"),
        (oc.AMBIGUOUS, ""),
        (oc.AMBIGUOUS, ""),
    ]
    assert len(doc.problems) == 1 and "compared with nothing (ambiguous)" in doc.problems[0]
    assert doc.notes[-1] == (
        "“Monthly Review” (Ops) appears 2 time(s) in the prior list and 2 in the current: 1 "
        "matched by Unique ID, 2 left unpaired (DUPLICATE NAME)"
    )


# ── a swimlane move, a respelling, and a column that is not an id ─────────────────────────────


def test_a_task_moved_to_another_swimlane_is_one_item_drawn_where_it_is_now() -> None:
    doc = _cmp(
        (HEAD6, ("Flight Manifests", 101, "Boots 1", "6/1/2027", "6/1/2027", "")),
        (HEAD6, ("Dallas", 101, "Boots 1", "6/27/2027", "6/27/2027", "")),
    )
    (row,) = doc.rows
    assert (row.status, row.lane, row.prior_lane, row.prior_name) == (
        oc.SLIPPED,
        "Dallas",
        "Flight Manifests",
        "",
    )
    assert row.rehomed and [s.lane for s in doc.lanes] == ["Dallas"]
    assert (doc.lanes[0].rehomed, doc.lanes[0].renamed, doc.totals.rehomed) == (1, 0, 1)
    assert doc.notes == (
        "row 2 (Dallas · Boots 1): Unique ID 101 was under the swimlane “Flight Manifests” in "
        "the prior list (row 2) — one item, drawn in its current swimlane",
    )
    assert oc.change_log(doc)[0].changes == (
        "swimlane was “Flight Manifests”",
        "moved +26 cal d (6/1/27 to 6/27/27)",
    )
    # without ids the same pair is 2.1's "one removed and one new; a move is not inferred"
    plain = _cmp(
        (HEAD5, ("Flight Manifests", "Boots 1", "6/1/2027", "6/1/2027", "")),
        (HEAD5, ("Dallas", "Boots 1", "6/27/2027", "6/27/2027", "")),
    )
    assert (plain.totals.new, plain.totals.removed) == (1, 1)
    assert "a swimlane move is not inferred" in plain.notes[0]


def test_any_difference_between_the_two_name_cells_is_logged_a_respelling_as_one() -> None:
    doc = _cmp(
        (HEAD6, ("Dallas", 103, "Uncrewed Lander Campaign", "4/20/2027", "6/20/2027", "")),
        (HEAD6, ("Dallas", 103, "uncrewed  lander campaign", "4/20/2027", "6/20/2027", "")),
    )
    (row,) = doc.rows
    assert row.status == oc.UNCHANGED and row.respelled and not row.renamed
    assert row.prior_name == "Uncrewed Lander Campaign" and doc.totals.renamed == 0
    assert oc.change_log(doc)[0].changes == ("respelled (was “Uncrewed Lander Campaign”)",)
    assert doc.notes == (
        "row 2 (Dallas · uncrewed  lander campaign): Unique ID 103 was spelled “Uncrewed Lander "
        "Campaign” in the prior list (row 2) — same name, different spacing, case or punctuation",
    )


def test_a_rename_is_never_reported_as_a_spelling_twin() -> None:
    doc = _cmp(PRIOR, CURRENT)
    assert not any("on spelling" in n for n in doc.notes)
    # a pair matched BY NAME keeps 2.1's sentence, and records no prior name (it is the same)
    plain = _cmp(
        (HEAD5, ("Dallas", "Uncrewed Lander Campaign", "4/20/2027", "6/20/2027", "")),
        (HEAD5, ("Dallas", "uncrewed lander campaign", "4/20/2027", "6/20/2027", "")),
    )
    assert "matched prior row 2 (Dallas · Uncrewed Lander Campaign) on spelling" in plain.notes[0]
    assert plain.rows[0].prior_name == "" and oc.change_log(plain) == ()


def test_a_column_of_row_numbers_is_noticed_when_most_matched_rows_changed_name() -> None:
    """The plan attack's E3: column B headed "ID" holding ROW numbers. One inserted row then
    "renames" every row below it — and the comparison says what probably happened."""
    names = ("Alpha", "Bravo", "Charlie", "Delta", "Echo")
    prior = (
        ("Lane", "ID", "Task", "Start", "Finish"),
        *(("Ops", n, name, "3/1/2027", "3/1/2027") for n, name in enumerate(names, start=1)),
    )
    inserted = ("Alpha", "Inserted", *names[1:])
    current = (
        ("Lane", "ID", "Task", "Start", "Finish"),
        *(("Ops", n, name, "3/1/2027", "3/1/2027") for n, name in enumerate(inserted, start=1)),
    )
    doc = _cmp(prior, current)
    assert (doc.totals.renamed, doc.uid_pairs, doc.totals.new) == (4, 5, 1)
    assert doc.notes[-1].startswith("4 of the 5 items matched by Unique ID changed their name — ")
    assert "a row number moves when a row is inserted" in doc.notes[-1]
    # one rename among several is what the operator asked for — no such notice
    assert not any("changed their name" in n for n in _cmp(PRIOR, CURRENT).notes)


# ── the change log ────────────────────────────────────────────────────────────────────────────


def test_the_change_log_has_one_entry_per_row_that_is_not_plainly_unchanged() -> None:
    doc = _cmp(PRIOR, CURRENT)
    log = oc.change_log(doc)
    assert [(e.uid, e.lane, e.name, e.status, e.text) for e in log] == [
        (
            "105",
            "Crew Life",
            "MET Test Campaign",
            oc.SLIPPED,
            "renamed (was “MET Testing”); finish +30 cal d (3/31/27 to 4/30/27)",
        ),
        ("104", "Dallas", "CDR", oc.ADDED, "new"),
        (
            "103",
            "Dallas",
            "Uncrewed Lander Campaign",
            oc.PULLED_IN,
            "finish \u221225 cal d (7/15/27 to 6/20/27)",
        ),
        (
            "101",
            "Flight Manifests",
            "Boots 1",
            oc.SLIPPED,
            "moved +26 cal d (6/1/27 to 6/27/27)",
        ),
        ("107", "Crew Life", "Crew Readiness Review", oc.REMOVED, "removed"),
    ]
    assert [(e.prior_row, e.current_row, e.finish_delta_days) for e in log] == [
        (5, 3, 30),
        (None, 4, None),
        (4, 5, -25),
        (2, 7, 26),
        (7, None, None),
    ]
    # the unchanged rows are NOT in it; and no arrow glyph anywhere (the strip's face has none)
    assert {"MET On-Dock", "Boots 2"}.isdisjoint(e.name for e in log)
    assert not set("".join(e.text for e in log)) & set("←↑→↓⇒⟶")


def test_a_start_that_moved_and_a_duplicate_name_are_logged_too() -> None:
    doc = _cmp(
        (
            HEAD5,
            ("Ops", "Build", "3/1/2027", "3/31/2027", ""),
            ("Ops", "Monthly Review", "1/5/2027", "1/5/2027", ""),
            ("Ops", "Monthly Review", "2/5/2027", "2/5/2027", ""),
        ),
        (
            HEAD5,
            ("Ops", "Build", "2/24/2027", "4/9/2027", ""),
            ("Ops", "Monthly Review", "1/9/2027", "1/9/2027", ""),
            ("Ops", "Monthly Review", "2/9/2027", "2/9/2027", ""),
        ),
    )
    log = oc.change_log(doc)
    # LODESTAR 2.6 (the operator's request of 2026-12-18): the START first (was finish, start)
    assert log[0].changes == (
        "start \u22125 cal d (3/1/27 to 2/24/27)",
        "finish +9 cal d (3/31/27 to 4/9/27)",
    )
    assert {e.text for e in log[1:]} == {"duplicate name — compared with nothing"} and len(log) == 5
    assert all(e.uid == "" for e in log)


def test_mutation_a_change_log_that_reads_only_the_date_status_loses_the_rename() -> None:
    """MUTATION: a log built from the date status alone (2.1 had no other fact about a row). A
    task renamed with its dates unchanged then has no entry at all."""
    doc = _cmp(
        (HEAD6, ("Flight", 5, "Boots 1", "6/1/2027", "6/1/2027", "")),
        (HEAD6, ("Flight", 5, "Boots One", "6/1/2027", "6/1/2027", "")),
    )
    by_status = [r for r in doc.rows if r.status != oc.UNCHANGED]
    assert by_status == []  # the mutant's log: empty
    assert [e.text for e in oc.change_log(doc)] == ["renamed (was “Boots 1”)"]


# ── the Excel tables' data ────────────────────────────────────────────────────────────────────

_OLD_ITEM_HEADERS = (
    "Swimlane",
    "Item",
    "Status",
    "Prior type",
    "Prior start",
    "Prior finish",
    "Current type",
    "Current start",
    "Current finish",
    "Start delta (calendar days)",
    "Finish delta (calendar days)",
    "Prior row",
    "Current row",
    "Prior complete",
    "Current complete",
)


def test_the_compared_items_table_gains_three_columns_at_its_end_and_a_change_log_follows() -> None:
    ts = oc.compare_tableset(_cmp(PRIOR, CURRENT))
    assert [t.title for t in ts.tables] == [
        "Compared items — prior.xlsx → current.xlsx",
        "Change log",
        "Per-swimlane summary",
        "Collisions",
        "Completion changes",
        "Notes",
        "How each list was read",
    ]
    items, log, summary = ts.tables[:3]
    # every column an older export had keeps its place; the three new ones follow
    assert items.headers[:15] == _OLD_ITEM_HEADERS
    # LODESTAR 2.6: then each side's FILE, appended last the same way (was: the table ended here)
    assert items.headers[15:] == (
        "Unique ID",
        "Prior name",
        "Prior swimlane",
        "Prior schedule",
        "Current schedule",
    )
    renamed = next(r for r in items.rows if r[1] == "MET Test Campaign")
    assert renamed[15:] == ("105", "MET Testing", None, "prior.xlsx", "current.xlsx")
    assert renamed[2] == "slipped"
    assert [r[15] for r in items.rows] == ["106", "105", "104", "103", "102", "101", "107"]
    assert log.headers == (
        "Unique ID",
        "Swimlane",
        "Item",
        "Status",
        "Change",
        "Prior row",
        "Current row",
        "Prior schedule",
        "Current schedule",
    )
    assert log.rows[0] == (
        "105",
        "Crew Life",
        "MET Test Campaign",
        "slipped",
        "renamed (was “MET Testing”); finish +30 cal d (3/31/27 to 4/30/27)",
        5,
        3,
        "prior.xlsx",
        "current.xlsx",
    )
    assert len(log.rows) == 5
    assert summary.headers[-2:] == ("Renamed", "Swimlane changed")
    assert [r[-2:] for r in summary.rows] == [(1, 0), (0, 0), (0, 0), (1, 0)]
    assert all(len(r) == len(t.headers) for t in ts.tables for r in t.rows)


def test_a_comparison_with_nothing_changed_has_a_change_log_that_says_none() -> None:
    ts = oc.compare_tableset(_cmp(PRIOR, PRIOR))
    log = ts.tables[1]
    # LODESTAR 2.6: the one row spans the two file columns too (was seven cells)
    assert log.title == "Change log"
    assert log.rows == ((None, None, None, None, "none", None, None, None, None),)


def test_a_logic_links_key_survives_the_rename() -> None:
    """The CURRENT item's key is its id's — the same before and after the rename — so a link
    drawn on last month's Compare slide still finds its row."""
    was = _cmp(PRIOR, PRIOR)
    now = _cmp(PRIOR, CURRENT)
    key_then = next(r.key for r in was.rows if r.uid == "105")
    key_now = next(r.key for r in now.rows if r.uid == "105")
    assert key_then == key_now != ""
    plain_then = next(
        r.key for r in _cmp(_without_b(PRIOR), _without_b(PRIOR)).rows if r.name == "MET Testing"
    )
    plain_now = [r.key for r in _cmp(_without_b(PRIOR), _without_b(CURRENT)).rows]
    assert plain_then not in plain_now  # without ids the link's row is gone


# ── two lists without the column compare exactly as LODESTAR 2.1 compared them ───────────────

_ROW_FIELDS = (
    "lane",
    "name",
    "status",
    "prior_start",
    "prior_finish",
    "current_start",
    "current_finish",
    "start_delta_days",
    "finish_delta_days",
    "prior_row",
    "current_row",
    "prior_milestone",
    "current_milestone",
    "prior_complete",
    "current_complete",
    "key",
)
_LANE_FIELDS = (
    "lane",
    "slipped",
    "pulled_in",
    "start_moved",
    "unchanged",
    "new",
    "removed",
    "ambiguous",
    "worst_slip_name",
    "worst_slip_days",
    "complete",
)
_CMP_FIELDS = (
    "prior_source",
    "current_source",
    "problems",
    "notes",
    "flags",
    "sheet_notes",
    "completion",
    "prior_status_column",
    "current_status_column",
)
_P5, _C5 = _without_b(PRIOR), _without_b(CURRENT)
#: Legacy pairs — every rule 2.1's matcher had: a rename and a swimlane move (removed + new, and
#: the note), spelling twins, a repeated name (paired on identical dates, DUPLICATE NAME, new,
#: removed), identical rows (drawn once, a disagreeing status), a type change, completion flags,
#: the older layout against the current one, whole-number names.
LEGACY_PAIRS: tuple[tuple[str, tuple[_Row, ...], tuple[_Row, ...]], ...] = (
    ("the example pair with a rename, re-ordered", _P5, _C5),
    ("a list against itself reversed", _P5, (_P5[0], *reversed(_P5[1:]))),
    (
        "a swimlane move and a spelling twin",
        (
            HEAD5,
            ("Flight Manifests", "Boots 1", "6/1/2027", "6/1/2027", "Complete"),
            ("Dallas", "Close\u2013out  Review", "7/1/2027", "7/9/2027", ""),
        ),
        (
            HEAD5,
            ("Dallas", "Boots 1", "6/27/2027", "6/27/2027", ""),
            ("DALLAS", "close-out review", "7/1/2027", "7/1/2027", "Complete"),
        ),
    ),
    (
        "a repeated name",
        (
            HEAD5,
            ("Ops", "Monthly Review", "1/5/2027", "1/5/2027", "Complete"),
            ("Ops", "Monthly Review", "2/5/2027", "2/5/2027", ""),
            ("Ops", "Monthly Review", "2/5/2027", "2/5/2027", "Complete"),
            ("Ops", "Monthly Review", "3/5/2027", "3/5/2027", ""),
        ),
        (
            HEAD5,
            ("Ops", "Monthly Review", "1/5/2027", "1/5/2027", ""),
            ("Ops", "Monthly Review", "2/9/2027", "2/9/2027", ""),
            ("Ops", "Monthly Review", "4/5/2027", "4/5/2027", ""),
        ),
    ),
    (
        "a repeated name with leftovers on one side",
        (HEAD5, ("Ops", "Review", "1/5/2027", "1/5/2027", "")),
        (
            HEAD5,
            ("Ops", "Review", "1/5/2027", "1/5/2027", ""),
            ("Ops", "Review", "2/5/2027", "2/5/2027", ""),
        ),
    ),
    (
        "the older layout against the current one",
        (
            ("Swimlane", "Task", "Date", "Status"),
            ("Alpha", "Kickoff", "1/15/2027", "Complete"),
            ("Alpha", "Build", "2/1/2027 - 4/15/2027", "In Progress"),
        ),
        (
            HEAD5,
            ("Alpha", "Kickoff", "1/20/2027", "1/20/2027", ""),
            ("Alpha", "Build", "2/1/2027", "2/1/2027", "Complete"),
        ),
    ),
    (
        "names that are whole numbers",
        (("Alpha", 101, "1/15/2027", "1/20/2027"), ("Alpha", 102, "2/1/2027", "2/1/2027")),
        (("Alpha", 102, "2/1/2027", "2/3/2027"), ("Alpha", 101, "1/15/2027", "1/20/2027")),
    ),
    (
        "a name column headed Activity ID",
        (("WBS", "Activity ID", "Start", "Finish"), ("Design", "A1000", "9/1/2026", "9/30/2026")),
        (("WBS", "Activity ID", "Start", "Finish"), ("Design", "A1000", "9/1/2026", "10/9/2026")),
    ),
)


def _fingerprints() -> dict[str, str]:
    """One short digest per legacy pair over everything 2.1's matcher and its Excel tables said
    — field by field and column by column, so what 2.2 ADDS is not in it and the same function
    runs on the pristine tree, where :data:`PRISTINE_COMPARES` was derived."""
    out: dict[str, str] = {}
    for what, prior, current in LEGACY_PAIRS:
        doc = _cmp(prior, current)
        tables = {t.title.split(" — ")[0]: t for t in oc.compare_tableset(doc).tables}
        seen = {
            "doc": {f: getattr(doc, f) for f in _CMP_FIELDS},
            "rows": [[getattr(r, f) for f in _ROW_FIELDS] for r in doc.rows],
            "lanes": [[getattr(s, f) for f in _LANE_FIELDS] for s in (*doc.lanes, doc.totals)],
            "items": [list(r[:15]) for r in tables["Compared items"].rows],
            "summary": [list(r[:11]) for r in tables["Per-swimlane summary"].rows],
            "said": [
                [list(r) for r in tables[t].rows]
                for t in ("Collisions", "Completion changes", "Notes", "How each list was read")
            ],
        }
        blob = json.dumps(seen, default=str, ensure_ascii=False, sort_keys=True)
        out[what] = hashlib.sha256(blob.encode("utf-8")).hexdigest()[:12]
    return out


#: DERIVED 2026-11-30 on the pristine tree f9b2a466 (LODESTAR 2.1.0) by running
#: :func:`_fingerprints` there — the oracle is the 2.1 matcher itself, never this change.
PRISTINE_COMPARES: dict[str, str] = {
    "the example pair with a rename, re-ordered": "23baff0fca4a",
    "a list against itself reversed": "9f1788b6090c",
    "a swimlane move and a spelling twin": "a50f3fb716db",
    "a repeated name": "b9967f92c461",
    "a repeated name with leftovers on one side": "f730e2eec6bf",
    "the older layout against the current one": "1d5f620397e9",
    "names that are whole numbers": "0fa7440ee96d",
    "a name column headed Activity ID": "ffad90c1ca42",
}


def test_every_legacy_pair_compares_exactly_as_lodestar_2_1_compared_it() -> None:
    assert len(PRISTINE_COMPARES) == len(LEGACY_PAIRS) == 8
    got = _fingerprints()
    assert {k: v for k, v in got.items() if PRISTINE_COMPARES[k] != v} == {}
    # ...and nothing 2.2 added is set on any of their rows
    for _what, prior, current in LEGACY_PAIRS:
        doc = _cmp(prior, current)
        assert doc.uid_pairs == 0 and (doc.totals.renamed, doc.totals.rehomed) == (0, 0)
        assert all((r.uid, r.prior_name, r.prior_lane) == ("", "", "") for r in doc.rows)


def _mutate(monkeypatch: pytest.MonkeyPatch, old: str, new: str) -> None:
    """Swap the matcher for a MUTANT of itself: this module's source with ``old`` (which must
    occur exactly once) replaced by ``new``, compiled in memory — the tree is never touched."""
    src = Path(oc.__file__).read_text(encoding="utf-8")
    assert src.count(old) == 1, old
    mutant = types.ModuleType(f"{oc.__name__}_mutant")
    mutant.__file__ = oc.__file__
    monkeypatch.setitem(sys.modules, mutant.__name__, mutant)
    exec(compile(src.replace(old, new), oc.__file__, "exec"), mutant.__dict__)
    monkeypatch.setattr(oc, "compare_onepager_docs", mutant.compare_onepager_docs)


def test_mutation_a_matcher_that_pairs_a_repeated_name_by_elimination_is_caught(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """MUTATION: a name counted as repeated only among the rows the id pass LEFT. The two
    id-less copies of a monthly review then pair as a +28-day slip that never happened."""
    _mutate(
        monkeypatch,
        "        if n_prior <= 1 and n_current <= 1:\n",
        "        if len(ps) <= 1 and len(cs) <= 1:\n",
    )
    with pytest.raises(AssertionError):
        test_a_copy_without_an_id_beside_copies_with_one_is_still_a_duplicate_name()
    # two lists without ids are untouched by this mutant — which is why the mixed case is pinned
    assert {k: v for k, v in _fingerprints().items() if PRISTINE_COMPARES[k] != v} == {}


def test_mutation_a_matcher_that_lets_two_ids_pair_by_name_is_caught(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """MUTATION: the one exception to the name rule removed. An id reused for another task is
    laundered into "the same task, unchanged", and four reviews with four ids into duplicates."""
    _mutate(
        monkeypatch,
        "        return id(p) in own_p and id(c) in own_c\n",
        "        return False\n",
    )
    with pytest.raises(AssertionError):
        test_the_same_name_under_two_different_ids_is_one_removed_and_one_new()
    with pytest.raises(AssertionError):
        test_a_repeated_name_whose_copies_each_carry_an_id_is_never_a_duplicate_name()


def test_mutation_an_id_that_the_first_row_keeps_makes_the_answer_depend_on_row_order(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """MUTATION: every id treated as identifying a row (the contract's first wording: "the
    first row keeps it"). An id typed under two swimlanes then pairs across them when the rows
    are re-ordered — a swimlane change that never happened."""
    monkeypatch.setattr(
        oc, "usable_uids", lambda items: frozenset(op.uid_key(i.uid) for i in items if i.uid)
    )
    with pytest.raises(AssertionError):
        test_an_id_on_two_rows_identifies_neither_whatever_their_order((HEAD6, _B, _A))


def test_mutation_identical_rows_collapsed_without_their_id_merge_two_tasks(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """MUTATION: 2.1's collapse key (swimlane, name, dates) kept as it was. Two tasks that
    differ only in their id are then drawn once."""
    _mutate(
        monkeypatch,
        "it.start, it.finish, uid_key(it.uid))\n",
        'it.start, it.finish, "")\n',
    )
    with pytest.raises(AssertionError):
        test_two_rows_that_differ_only_in_their_id_are_two_items()


def test_mutation_a_swimlane_note_that_ignores_the_swimlane_misreports_two_ids(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """MUTATION: 2.1's note counted any name that is both removed and new — true only while
    such rows could not share a swimlane. Two ids under ONE swimlane would be called a move."""
    _mutate(
        monkeypatch,
        "            and removed_lanes.get(_name_key(r.name), set()) - {lane_key(r.lane)}\n",
        "            and _name_key(r.name) in removed_lanes\n",
    )
    with pytest.raises(AssertionError):
        test_the_same_name_under_two_different_ids_is_one_removed_and_one_new()
    assert {k: v for k, v in _fingerprints().items() if PRISTINE_COMPARES[k] != v} == {}


def test_mutation_a_matcher_that_no_longer_calls_a_duplicate_name_turns_the_legacy_pin_red(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """MUTATION: the DUPLICATE NAME verdict switched off. The pin on 2.1's own comparisons is
    red BY NAME — on the repeated-name pair and on no other."""
    _mutate(monkeypatch, "        if amb_p and amb_c:\n", "        if amb_p and not amb_c:\n")
    wrong = {k for k, v in _fingerprints().items() if PRISTINE_COMPARES[k] != v}
    assert wrong == {"a repeated name"}
    with pytest.raises(AssertionError):
        test_every_legacy_pair_compares_exactly_as_lodestar_2_1_compared_it()
