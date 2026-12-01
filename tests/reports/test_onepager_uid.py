"""The Unique-ID column of the One-Pager list — the READER's half (ADR-0545, LODESTAR 2.2).

The operator (2026-11-30): "add a column after A for the task's Unique ID" — A swimlane · B Unique
ID · C task · D start · E finish · F complete — so that two months' lists can be matched by that
id "regardless of row order". What this file pins about reading such a sheet:

* the header row DECLARES the column (its column-B cell reads "Unique ID" / "UID" / "ID" / "Task
  ID" / "Activity ID"), and then every other column is read exactly as a list without the column
  reads it, one letter to the right — the items, the skipped rows, the notes, the status column;
* a list WITHOUT that header reads byte-for-byte as LODESTAR 2.1 read it. The plan attack found
  the two ways a header could be mistaken — a legacy list whose NAME column is headed "Activity
  ID" (2.1 drew it), and a header-less sheet (position cannot tell an id from a name) — so both
  are guarded here, and the whole legacy reading is pinned against the PRISTINE tree's output;
* what an id is: the cell's text, compared with case, spacing and dash/quote style folded and an
  all-digit id without leading zeros — a numeric 7, the text "7", 7.0 and "07" are one id, while
  the outline ids 1.1 and 1.10 stay two;
* which ids IDENTIFY a row: an id on two different rows of one list identifies neither (never
  "the first one" — the answer may not depend on row order), and the sheet says so by row;
* the link KEYS: an item with an id of its own is keyed by it — so a logic link survives a rename
  — and still answers to the key it had before the column existed.

Red-first (2026-11-30): this file run with ``PYTHONPATH`` pointing at the pristine tree f9b2a466's
``src`` — see the stage note (S0-data) for the per-test record. The legacy pins
(:data:`PRISTINE_READS`) were DERIVED on that tree by this file's own :func:`_fingerprints`, so
their oracle is the 2.1 reader, not the code under test.
"""

from __future__ import annotations

import dataclasses
import datetime as dt
import hashlib
import json
import re
import sys
import types
from collections.abc import Sequence
from pathlib import Path
from typing import Any

import pytest

import schedule_forensics.reports.onepager as op
from schedule_forensics.web import onepager_actions as actions
from web.onepager_twin import twin_xlsx

D = dt.date
_Row = tuple[object, ...]
_CAP = 10 * 1024 * 1024
HEAD6: _Row = ("Swimlane Name", "Unique ID", "Task", "Start", "Finish", "Complete")
HEAD5: _Row = ("Swimlane Name", "Task", "Start", "Finish", "Complete")
#: The operator's template as 2.2 ships it (six rows, three swimlanes), ids typed as NUMBERS.
TEMPLATE6: tuple[_Row, ...] = (
    HEAD6,
    ("Flight Manifests", 101, "Boots 1", "6/27/2027", "6/27/2027", ""),
    ("Flight Manifests", 102, "Boots 2", "3/28/2028", "3/28/2028", ""),
    ("Dallas", 103, "Uncrewed Lander Campaign", "4/20/2027", "6/20/2027", ""),
    ("Dallas", 104, "CDR", "9/25/2027", "9/25/2027", ""),
    ("Crew Life", 105, "MET Testing", "12/1/2026", "4/30/2027", "Complete"),
    ("Crew Life", 106, "MET On-Dock", "10/15/2026", "10/15/2026", "Complete"),
)


def _without_b(rows: Sequence[_Row]) -> tuple[_Row, ...]:
    """The same sheet with column B lifted out — the list as it was before the column existed."""
    return tuple((*row[:1], *row[2:]) for row in rows)


def _read(rows: Sequence[_Row], name: str = "list.xlsx", **kw: Any) -> op.OnePagerDoc:
    """``rows`` through the path an upload takes: a real workbook, the numbered reader, the cap."""
    layout = kw.pop("layout", "auto")
    got = actions.read_list(twin_xlsx(rows, **kw), name, max_bytes=_CAP, layout=layout)
    assert not isinstance(got, str), got
    return got


def _facts(doc: op.OnePagerDoc) -> list[tuple[str, str, D, D, int, bool | None]]:
    return [(i.lane, i.name, i.start, i.finish, i.row, i.complete) for i in doc.items]


# ── the column is read, and everything else sits one to the right ────────────────────────────


def test_the_template_reads_with_its_unique_ids_and_every_column_one_to_the_right() -> None:
    doc = _read(TEMPLATE6)
    assert [(i.name, i.start, i.finish) for i in doc.items] == [
        ("Boots 1", D(2027, 6, 27), D(2027, 6, 27)),
        ("Boots 2", D(2028, 3, 28), D(2028, 3, 28)),
        ("Uncrewed Lander Campaign", D(2027, 4, 20), D(2027, 6, 20)),
        ("CDR", D(2027, 9, 25), D(2027, 9, 25)),
        ("MET Testing", D(2026, 12, 1), D(2027, 4, 30)),
        ("MET On-Dock", D(2026, 10, 15), D(2026, 10, 15)),
    ]
    assert doc.problems == () and doc.notes == ()
    assert [i.uid for i in doc.items] == ["101", "102", "103", "104", "105", "106"]
    assert [i.complete for i in doc.items] == [False, False, False, False, True, True]
    # the letters: B is the id, the status column is F (never E, which now holds the finish)
    assert (doc.uid_column, doc.status_column, doc.layout) == ("B", "F", op.START_FINISH)
    # column F reached the parser (a row is as wide as its last filled cell, as it always was)
    assert [len(cells) for _n, cells in doc.rows] == [6, 5, 5, 5, 5, 6, 6]


#: Every quirk the reader names, in a list WITH the column: a spacer row, an inherited swimlane,
#: a range in one cell, a month-only date, swapped dates, an unreadable date, a status word in a
#: date column, a status the reader does not know, a row with no name.
QUIRKS6: tuple[_Row, ...] = (
    HEAD6,
    ("Alpha", "A-1", "Design Review", "1/15/2027", "1/15/2027", "Complete"),
    ("", "A-2", "Build", "2/1/2027", "4/15/2027", "In work"),
    (),
    ("Beta", "B-1", "Test", "5/1/2027 - 6/30/2027", "", ""),
    ("Beta", "B-2", "Review", "Jan 2028", "", "Maybe"),
    ("Beta", "B-3", "Swapped", "9/30/2027", "9/1/2027", ""),
    ("Beta", "B-4", "Ship", "soon", "", ""),
    ("Beta", "B-5", "Stuck", "Complete", "10/1/2027", ""),
    ("Beta", "B-6", "", "10/1/2027", "10/1/2027", ""),
)


def test_a_list_with_the_column_reads_as_the_same_list_without_it() -> None:
    """The column is LIFTED OUT: what is left is read by the very rules of a five-column list —
    same items at the same sheet rows, the same rows skipped, the same assumptions stated."""
    with_ids, without = _read(QUIRKS6, omit_blank=True), _read(_without_b(QUIRKS6), omit_blank=True)
    assert _facts(with_ids) == _facts(without) and len(with_ids.items) == 5
    assert with_ids.layout == without.layout == op.START_FINISH
    assert len(with_ids.problems) == len(without.problems) == 3
    assert [i.uid for i in with_ids.items] == ["A-1", "A-2", "B-1", "B-2", "B-3"]
    assert [i.uid for i in without.items] == [""] * 5 and without.uid_column == ""
    # the sentences are the five-column list's, with every column letter moved one to the right
    moved = str.maketrans({"C": "D", "D": "E", "E": "F"})

    def lettered(text: str) -> str:
        return re.sub(
            r"\b(?:column |in |and )?[CDE]\b(?='s)?", lambda m: m.group().translate(moved), text
        )

    assert [lettered(p) for p in without.problems] == list(with_ids.problems)
    assert [lettered(n) for n in without.notes] == list(with_ids.notes)
    assert [lettered(n) for n in without.completion_notes] == list(with_ids.completion_notes)


def test_every_sentence_of_a_list_with_the_column_names_the_letter_the_sheet_uses() -> None:
    doc = _read(QUIRKS6, omit_blank=True)
    assert doc.problems == (
        "row 8 (Beta · Ship): unreadable start date “soon” — skipped",
        "row 9 (Beta · Stuck): column D holds “Complete”, a status word — in this layout column "
        "D is the start date and the status belongs in column F; skipped",
        "row 10 (Beta): no task or milestone name — skipped",
    )
    assert doc.notes == (
        "row 3: no swimlane name — placed under “Alpha”",
        "row 6 (Beta · Review): “Jan 2028” names a month, not a day — drawn across the whole month",
        "row 7 (Beta · Swapped): finish before start — dates swapped",
    )
    assert doc.completion_notes == (
        "column F “Maybe” (row 6): not a status read as complete — drawn as not complete",
    )
    assert op.status_label([doc.status_column]) == "column F"
    assert op.complete_legend(op.status_label([doc.status_column])) == "Complete (column F)"
    forced = _read(QUIRKS6, omit_blank=True, layout=op.START_FINISH)
    assert forced.layout_note == "read as D start · E finish · F complete — chosen at upload"
    assert op.layout_name(op.START_FINISH, "B") == "D start · E finish · F complete"
    # ...and a list WITHOUT the column is named exactly as it always was
    assert {k: op.layout_name(k) for k in op.LAYOUT_NAMES} == op.LAYOUT_NAMES
    assert op.older_layout_note() == op.OLDER_LAYOUT_NOTE


def test_the_older_layout_reads_with_the_column_too_and_says_so_with_its_own_letters() -> None:
    """A swimlane · B id · C item · D a date or a range · E a status word."""
    rows: tuple[_Row, ...] = (
        ("Swimlane", "ID", "Task", "Date", "Status"),
        ("Alpha", 7, "Kickoff", "1/15/2027", "Complete"),
        ("Alpha", 8, "Build", "2/1/2027 - 4/15/2027", "In Progress"),
    )
    doc = _read(rows)
    assert _facts(doc) == _facts(_read(_without_b(rows)))
    assert [(i.uid, i.name, i.complete) for i in doc.items] == [
        ("7", "Kickoff", True),
        ("8", "Build", False),
    ]
    assert (doc.layout, doc.status_column, doc.uid_column) == (op.DATE_STATUS, "E", "B")
    assert doc.layout_note == op.older_layout_note("B") and "column D the date" in doc.layout_note
    assert "the current layout is D start · E finish · F complete" in doc.layout_note


def test_mutation_the_letters_left_where_they_were_turn_the_sentences_red(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """MUTATION: a reader that lifts the column out but keeps saying C, D and E names a column
    that holds something else — the status column would be called E, where the finish now is."""
    monkeypatch.setattr(op, "_UID_COLS", op._COLS)
    doc = _read(QUIRKS6, omit_blank=True)
    assert doc.status_column == "E"
    with pytest.raises(AssertionError):
        test_every_sentence_of_a_list_with_the_column_names_the_letter_the_sheet_uses()


# ── what an id is ─────────────────────────────────────────────────────────────────────────────


@pytest.mark.parametrize(
    "cells",
    [
        (7, "7", "07", 7.0, " 7 ", "007"),  # a number, its text, leading zeros, a float writer
        ("A-12", "a-12", "A\u201312", "A\u201112", " A-12 "),  # case, dashes
        ("WP 4.2", "wp  4.2", "WP\u00a04.2"),  # spacing
        ("1.1000000000000001", "1.1"),  # 1.1 as Excel stores it, and as LibreOffice does
    ],
)
def test_one_id_however_it_is_typed(cells: tuple[object, ...]) -> None:
    keys = {op.uid_key(op.uid_text(str(c))) for c in cells}
    assert len(keys) == 1, keys


@pytest.mark.parametrize(
    "a,b",
    [("1.1", "1.10"), ("7", "70"), ("A-12", "A 12"), ("A-12", "A12"), ("12", "1.2"), ("0", "")],
)
def test_two_ids_stay_two(a: str, b: str) -> None:
    """An outline id is not a number (1.1 and 1.10 are two tasks); a hyphen is not a space."""
    assert op.uid_key(a) != op.uid_key(b)


def test_an_id_prints_as_the_sheet_shows_it() -> None:
    doc = _read(
        (
            HEAD6,
            ("L", 101, "a", "1/1/2027", "1/1/2027", ""),
            ("L", 8.0, "b", "1/2/2027", "1/2/2027", ""),
            ("L", "007", "c", "1/3/2027", "1/3/2027", ""),
            ("L", " WP 4.2 ", "d", "1/4/2027", "1/4/2027", ""),
            ("L", "1.1000000000000001", "e", "1/5/2027", "1/5/2027", ""),
            ("L", "1.10", "f", "1/6/2027", "1/6/2027", ""),
        )
    )
    assert [i.uid for i in doc.items] == ["101", "8", "007", "WP 4.2", "1.1", "1.10"]
    assert doc.notes == ()  # six different ids: 1.1 and 1.10 are two


# ── which ids identify a row ──────────────────────────────────────────────────────────────────


def test_rows_with_a_blank_id_are_named_in_one_note_and_followed_by_name() -> None:
    rows = list(TEMPLATE6)
    for k in (2, 4, 5):
        rows[k] = (rows[k][0], "", *rows[k][2:])
    doc, plain = _read(rows), _read(_without_b(TEMPLATE6))
    assert doc.notes == (
        "rows 3, 5 and 6: no Unique ID in column B — followed by swimlane and name",
    )
    assert [i.uid for i in doc.items] == ["101", "", "103", "", "", "106"]
    # a row with no id keeps the key it has in a list without the column
    assert [a.key == b.key for a, b in zip(doc.items, plain.items, strict=True)] == [
        False,
        True,
        False,
        True,
        True,
        False,
    ]


def test_a_column_headed_unique_id_with_nothing_in_it_is_said_once_and_changes_nothing() -> None:
    """The month the operator ADDS the column, before filling it in: every row reads, and is
    keyed, exactly as last month's five-column list."""
    doc = _read(tuple((r[0], "", *r[2:]) if r is not HEAD6 else r for r in TEMPLATE6))
    plain = _read(_without_b(TEMPLATE6))
    assert doc.notes == (
        "column B is headed “Unique ID” but holds no Unique ID on any row read — every row is "
        "followed by its swimlane and name",
    )
    assert _facts(doc) == _facts(plain) and [i.key for i in doc.items] == [
        i.key for i in plain.items
    ]
    assert doc.uid_column == "B" and doc.status_column == "F"


def test_an_id_on_two_different_rows_identifies_neither_and_both_rows_are_named() -> None:
    rows = list(TEMPLATE6)
    rows[4] = ("Dallas", 101, *rows[4][2:])  # the CDR typed with Boots 1's id
    doc, plain = _read(rows), _read(_without_b(TEMPLATE6))
    assert doc.notes == (
        "rows 2 and 5: the Unique ID “101” is on 2 rows that are not the same row — it identifies "
        "none of them, so each is followed by its swimlane and name",
    )
    assert op.usable_uids(doc.items) == frozenset({"102", "103", "105", "106"})
    # NEITHER row is keyed by the id — not "the first one": the answer may not depend on order
    by_name = [a.key == b.key for a, b in zip(doc.items, plain.items, strict=True)]
    assert by_name == [True, False, False, True, False, False]
    again = _read((rows[0], rows[4], *rows[2:4], rows[1], *rows[5:]))  # the two rows swapped
    assert {i.name: i.key for i in again.items} == {i.name: i.key for i in doc.items}
    assert doc.items[0].uid == doc.items[3].uid == "101"  # the item still says what was typed


def test_the_same_row_typed_twice_keeps_its_id() -> None:
    """Identical rows — swimlane, name, dates AND id — are one row typed twice (the compare
    draws them once): the id still identifies it, and the copies differ only by their order."""
    doc = _read((*TEMPLATE6, TEMPLATE6[1]))
    assert doc.notes == () and "101" in op.usable_uids(doc.items)
    first, copy = doc.items[0], doc.items[-1]
    assert first.uid == copy.uid == "101" and first.key != copy.key
    assert first.key == _read(TEMPLATE6).items[0].key  # the first copy's key is the id's own


def test_mutation_an_id_the_first_row_keeps_gives_two_rows_one_key(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """MUTATION: every id treated as identifying its row. The two rows that share an id are
    then keyed BY it and told apart only by their order — swap the rows and a logic link moves
    to the other task."""
    monkeypatch.setattr(
        op, "usable_uids", lambda items: frozenset(op.uid_key(i.uid) for i in items if i.uid)
    )
    rows = list(TEMPLATE6)
    rows[4] = ("Dallas", 101, *rows[4][2:])
    keys = [i.key for i in _read(rows).items]
    assert keys[0] != keys[3] and len(set(keys)) == 6  # told apart only by "#2": by ORDER
    with pytest.raises(AssertionError):
        test_an_id_on_two_different_rows_identifies_neither_and_both_rows_are_named()


# ── the keys ──────────────────────────────────────────────────────────────────────────────────


def test_an_item_with_its_own_id_keeps_its_key_through_a_rename_a_move_and_a_slip() -> None:
    doc = _read(TEMPLATE6)
    changed = list(TEMPLATE6)
    changed[1] = ("Dallas", 101, "Boots One (renamed)", "7/30/2027", "8/2/2027", "")
    moved = _read((changed[0], *reversed(changed[1:])))  # ...and every row somewhere else
    old = {i.uid: i.key for i in doc.items}
    assert {i.uid: i.key for i in moved.items} == old
    assert len(set(old.values())) == 6
    # a list without the column keys the renamed row afresh — which is why the id is the key
    plain_a, plain_b = _read(_without_b(TEMPLATE6)), _read(_without_b(changed))
    assert plain_a.items[0].key != plain_b.items[0].key


def test_an_id_key_can_never_be_another_items_name_key() -> None:
    """A swimlane called "UID" holding an item called "7" beside an item whose id is 7: the two
    keys are different (the id form starts with a separator no swimlane key can hold)."""
    doc = _read(
        (
            HEAD6,
            ("UID", "", "7", "1/1/2027", "1/1/2027", ""),
            ("Ops", 7, "Seven", "2/1/2027", "2/1/2027", ""),
        )
    )
    named, by_id = doc.items
    assert named.uid == "" and by_id.uid == "7" and named.key != by_id.key
    assert op.name_keys(doc.items)[0] == named.key
    plain = hashlib.sha256(b"uid\x1f7").hexdigest()[:16]
    assert named.key == plain and by_id.key != plain  # the collision the plain form would make


def test_mutation_an_id_key_without_its_leading_separator_collides_with_a_name_key(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """MUTATION: the id form written as the plan first had it (``uid`` + separator + id). It is
    then exactly the name form of an item called "7" under a swimlane called "UID"."""
    src = Path(op.__file__).read_text(encoding="utf-8")
    old = 'ident = f"\\x1fuid\\x1f{u}"'
    assert src.count(old) == 1
    mutant = types.ModuleType(f"{op.__name__}_mutant")
    mutant.__file__ = op.__file__
    monkeypatch.setitem(sys.modules, mutant.__name__, mutant)
    exec(compile(src.replace(old, 'ident = f"uid\\x1f{u}"'), op.__file__, "exec"), mutant.__dict__)
    monkeypatch.setattr(op, "item_keys", mutant.item_keys)
    with pytest.raises(AssertionError):
        test_an_id_key_can_never_be_another_items_name_key()


def test_an_item_with_an_id_still_answers_to_the_key_it_had_before_the_column() -> None:
    doc, plain = _read(TEMPLATE6), _read(_without_b(TEMPLATE6))
    aliases = op.key_aliases(doc.items)
    assert aliases == {a.key: b.key for a, b in zip(plain.items, doc.items, strict=True)}
    assert op.key_aliases(plain.items) == {}  # nothing to alias in a list without ids
    assert op.name_keys(doc.items) == [i.key for i in plain.items]


# ── a header that must NOT be read as declaring the column ───────────────────────────────────


@pytest.mark.parametrize(
    "header,body",
    [
        # the plan attack's counter-example: the NAME column of a 2.1 list headed "Activity ID"
        (("WBS", "Activity ID", "Start", "Finish"), ("Design", "A1000", "9/1/2026", "9/30/2026")),
        (("Lane", "ID", "Date", "Status"), ("Design", "A1000", "9/1/2026", "Complete")),
        (
            ("Lane", "Task ID", "Start Date", "End Date"),
            ("Design", "A1000", "9/1/2026", "9/30/2026"),
        ),
        # RE-AIMED 2026-12-01 (ADR-0545, the re-check's fix): "Baseline" IS a date heading now
        # (``_DATE_HEAD_RE`` gained Planned, Plan, Forecast, Actual, Baseline, Target), so this
        # sheet no longer reaches the rule it was written for — it stays, decided by its heading
        (("Lane", "UID", "Baseline", "Forecast"), ("Design", "A1000", "9/1/2026", "9/30/2026")),
        # ...and the rule keeps a sheet of its own: a date under a heading that is NOT a date
        # word ("ATP", authority to proceed) is still a list without the column, by its content
        (("Lane", "UID", "ATP", "Forecast"), ("Design", "A1000", "9/1/2026", "9/30/2026")),
    ],
)
def test_a_legacy_list_whose_name_column_is_headed_like_an_id_reads_as_it_always_did(
    header: _Row, body: _Row
) -> None:
    doc = _read((header, body))
    same = _read((("Swimlane", "Task", *header[2:]), body))  # the same sheet, plainly headed
    # the last sheet is the one the CONTENT decides: its heading must not say dates
    assert bool(op._DATE_HEAD_RE.search(str(header[2]))) == (header[2] != "ATP")
    assert doc.uid_column == "" and doc.notes == () and doc.problems == ()
    assert [(i.name, i.start, i.uid) for i in doc.items] == [("A1000", D(2026, 9, 1), "")]
    assert dataclasses.replace(doc, rows=()) == dataclasses.replace(same, rows=())


def test_a_sheet_whose_column_c_is_partly_dates_is_read_without_the_column_and_says_why() -> None:
    """Neither plainly a Unique-ID list (C would hold only names) nor plainly a 2.1 list (C
    would hold only dates): with MOST of column C dated the reader keeps the 2.1 reading and
    NAMES the rows that decided it.

    RE-DERIVED 2026-12-01 (ADR-0545, the review's finding that ONE date-like task name flipped
    a whole Unique-ID list): the decision is by majority now — the 2.1 reading needs MORE than
    half of column C to read as dates. This pin's sheet was one dated row of two, exactly half,
    which is a Unique-ID list under the new rule (pinned, with this very sheet, by
    ``test_onepager_review_2_2.py::test_half_and_half_is_a_unique_id_list_...``). It gains a
    third, dated row so that it still pins what its name says; the sentence follows the rows."""
    doc = _read(
        (
            ("Lane", "ID", "Milestone", "Finish"),
            ("Design", "A1000", "9/1/2026", "9/30/2026"),
            ("Design", "A1001", "Review", "9/30/2026"),
            ("Design", "A1002", "10/1/2026", "10/30/2026"),
        )
    )
    assert doc.uid_column == "" and [i.name for i in doc.items] == ["A1000", "A1002"]
    assert doc.problems == ("row 3 (Design · A1001): unreadable start date “Review” — skipped",)
    assert doc.notes == (
        "column B is headed “ID”, but rows 2 and 4 of the sheet hold a date in column C, where a "
        "list with a Unique ID column holds the task's name — read WITHOUT a Unique ID column (B "
        "the task, C its date); if column B is the Unique ID, correct column C on those rows",
    )


def test_mutation_a_reader_that_trusts_the_heading_alone_misreads_a_2_1_list(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """MUTATION: the rule without its two guards (a date heading in C, a date in any C). The
    2.1 list is then drawn as an item NAMED "9/1/2026" — silently — and the guard above is red."""
    real = op._uid_header

    def trusting(stripped: list[list[str]], numbers: Sequence[int] | None = None) -> Any:
        content = [k for k, cells in enumerate(stripped) if any(cells[:3])]
        if content and op._is_header(stripped[content[0]]):
            head = [*stripped[content[0]], "", ""][1]
            if re.sub(r"[^a-z0-9]", "", head.casefold()) in op._UID_HEADS:
                return content[0], ""
        return real(stripped, numbers)

    monkeypatch.setattr(op, "_uid_header", trusting)
    doc = _read(
        (("WBS", "Activity ID", "Start", "Finish"), ("Design", "A1000", "9/1/2026", "9/30/2026"))
    )
    assert [i.name for i in doc.items] == ["9/1/2026"] and doc.problems == ()
    with pytest.raises(AssertionError):
        test_a_legacy_list_whose_name_column_is_headed_like_an_id_reads_as_it_always_did(
            ("WBS", "Activity ID", "Start", "Finish"), ("Design", "A1000", "9/1/2026", "9/30/2026")
        )


def test_a_sheet_with_no_header_never_has_the_column_and_is_told_the_remedy() -> None:
    """Position cannot tell an id in B from a task's name (a whole number is a legal name), so a
    six-column sheet with no header row is read as a 2.1 list — every row refused BY NAME — and
    the sheet is told what to add. Nothing is drawn from a guess."""
    doc = _read(TEMPLATE6[1:])
    assert doc.items == () and doc.uid_column == "" and len(doc.problems) == 6
    assert doc.problems[0] == (
        "row 1 (Flight Manifests · 101): unreadable start date “Boots 1” — skipped"
    )
    assert doc.notes == (op.UID_REMEDY,)
    assert "make its first row Swimlane Name · Unique ID · Task · Start · Finish · Complete" in (
        op.UID_REMEDY
    )

    class _Session:
        onepager: Any = None
        onepager_title = ""
        onepager_links: tuple[Any, ...] = ()
        onepager_msg: str | None = None
        onepager_is_error = False
        onepager_window = None

    st = _Session()
    actions.load_list(st, "list.xlsx", twin_xlsx(TEMPLATE6[1:]), max_bytes=_CAP)
    assert st.onepager_is_error and st.onepager_msg == (
        "No usable rows in list.xlsx — 6 row(s) skipped; see the list below. No row could be read "
        "and the sheet's first row is not a header row — if column B holds each task's Unique ID, "
        "make its first row Swimlane Name · Unique ID · Task · Start · Finish · Complete (or "
        "download the template) so the other columns are read one to the right."
    )


def test_a_headerless_list_that_reads_is_never_told_about_unique_ids() -> None:
    doc = _read(_without_b(TEMPLATE6)[1:])
    assert len(doc.items) == 6 and doc.notes == () and doc.uid_column == ""
    # ...nor is a sheet that reads as nothing for another reason (no name-then-date shape)
    junk = _read((("Alpha", "Kickoff", "soon", "later"), ("Alpha", "Build", "TBD", "")))
    assert junk.items == () and op.UID_REMEDY not in junk.notes


#: A report dropped on the list slot by mistake — no list at all: thirty rows of labels and
#: figures, two of which happen to hold text in C and a date in D (the shape of the six Acumen
#: metric-history workbooks in the committed intake, where 21 to 31 of 763 rows have it).
_REPORT: tuple[_Row, ...] = (
    *((f"Metric {n}", "value", f"note {n}", "n/a", "") for n in range(28)),
    ("Created", "by", "the scheduler", "9/1/2026", ""),
    ("Printed", "on", "the server", "9/2/2026", ""),
)


def test_a_report_that_is_no_list_is_not_told_about_unique_ids() -> None:
    doc = _read(_REPORT)
    assert doc.items == () and len(doc.problems) == 30 and doc.uid_column == ""
    assert op.UID_REMEDY not in doc.notes
    # ...while a real six-column list with no header IS, even with a row or two that will not read
    mostly = _read((*TEMPLATE6[1:], ("Crew Life", 107, "Stray", "soon", "", "")))
    assert mostly.items == () and mostly.notes == (op.UID_REMEDY,)


def test_mutation_a_remedy_said_for_any_one_such_row_speaks_to_a_report(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """MUTATION: the remedy said when ANY row has the shape (this change's first rule — the
    upload-parity run over the committed intake caught it on six reports)."""

    def any_row(stripped: list[list[str]], content: Sequence[int]) -> bool:
        return any(
            len(stripped[k]) > 3
            and stripped[k][2]
            and op.parse_span(stripped[k][2]) is None
            and op.parse_span(stripped[k][3]) is not None
            for k in content
        )

    monkeypatch.setattr(op, "_uid_shaped", any_row)
    assert op.UID_REMEDY in _read(_REPORT).notes
    with pytest.raises(AssertionError):
        test_a_report_that_is_no_list_is_not_told_about_unique_ids()


# ── the upload: column F belongs to a list only when its header declares the column ───────────


def test_column_f_of_a_list_without_the_column_is_never_read() -> None:
    """A 2.1 list with something in column F (a comment, an owner) reads — and is stored in the
    session record — cell for cell as the same list without it."""
    rows = _without_b(TEMPLATE6)
    wide = tuple((*r, "owner: JP") for r in rows)
    assert _read(wide) == _read(rows)
    assert all(len(cells) <= 5 for _n, cells in _read(wide).rows)
    assert actions.ONEPAGER_COLUMNS == 6 and actions.LEGACY_COLUMNS == 5


def test_mutation_an_upload_that_keeps_column_f_for_every_sheet_changes_a_2_1_list(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """MUTATION: every sheet taken from the six-column read. A 2.1 list with something in
    column F is then stored — and exported in its record — with cells LODESTAR 2.1 never read."""
    monkeypatch.setattr(actions, "has_uid_column", lambda rows: True)
    wide = tuple((*r, "owner: JP") for r in _without_b(TEMPLATE6))
    assert max(len(cells) for _n, cells in _read(wide).rows) == 6
    with pytest.raises(AssertionError):
        test_column_f_of_a_list_without_the_column_is_never_read()


def test_mutation_a_reader_capped_at_five_columns_loses_the_complete_column(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """MUTATION: LODESTAR 2.1's cap on the wider read too. Column F never reaches the parser,
    so a list with the Unique-ID column has no status column at all — and nothing says so."""
    monkeypatch.setattr(actions, "ONEPAGER_COLUMNS", 5)
    doc = _read(TEMPLATE6)
    assert doc.status_column == "" and [i.complete for i in doc.items] == [None] * 6
    with pytest.raises(AssertionError):
        test_the_template_reads_with_its_unique_ids_and_every_column_one_to_the_right()


# ── a list without the column reads as LODESTAR 2.1 read it — pinned on the pristine tree ─────

_L5 = _without_b(TEMPLATE6)
#: Legacy sheets — every layout and quirk the 2.1 reader names, and the headings and cells that
#: could be mistaken for the new column. ``(what, rows, forced layout)``; rows are strings, as
#: the workbook reader hands them over.
LEGACY: tuple[tuple[str, tuple[tuple[str, ...], ...], str | None], ...] = (
    ("the 2.1 template", tuple(tuple(str(c) for c in r) for r in _L5), None),
    ("the 2.1 template, no header", tuple(tuple(str(c) for c in r) for r in _L5[1:]), None),
    ("the 2.1 template, forced older", tuple(tuple(str(c) for c in r) for r in _L5), "date-status"),
    (
        "every quirk",
        tuple(tuple(str(c) for c in r) for r in _without_b(QUIRKS6)),
        None,
    ),
    (
        "the older layout",
        (
            ("Swimlane", "Task", "Date", "Status"),
            ("Alpha", "Kickoff", "1/15/2027", "Complete"),
            ("Alpha", "Build", "2/1/2027 - 4/15/2027", "In Progress"),
            ("", "Test", "05/2027", "Blocked"),
        ),
        None,
    ),
    ("three columns", (("Alpha", "Kickoff", "1/15/2027"), ("Beta", "Ship", "46310")), None),
    (
        "names that are whole numbers",
        (("Alpha", "101", "1/15/2027", "1/20/2027"), ("Alpha", "102", "2/1/2027", "2/1/2027")),
        None,
    ),
    (
        "a name column headed Activity ID",
        (
            ("WBS", "Activity ID", "Start", "Finish"),
            ("Design", "A1000", "9/1/2026", "9/30/2026"),
            ("Design", "A1010", "10/1/2026", "10/1/2026"),
        ),
        None,
    ),
    (
        "a name column headed ID, older layout",
        (("Lane", "ID", "Date", "Status"), ("Design", "A1000", "9/1/2026", "Complete")),
        None,
    ),
    # RE-AIMED 2026-12-01 (ADR-0545, the re-check's fix): this sheet was "…over undated
    # headings" until "Baseline" became a date heading; it keeps its place and its 2.1 digest
    # under the name of what it is now, and the sheet after it takes over what it pinned — a
    # list decided by the CONTENT of column C, under a heading the reader does not know
    (
        "a name column headed UID over Baseline and Forecast",
        (("Lane", "UID", "Baseline", "Forecast"), ("Design", "A1000", "9/1/2026", "9/30/2026")),
        None,
    ),
    (
        "a name column headed UID over an undated heading",
        (("Lane", "UID", "ATP", "Forecast"), ("Design", "A1000", "9/1/2026", "9/30/2026")),
        None,
    ),
    (
        "a repeated name and an identical row",
        (
            HEAD5,
            ("Ops", "Monthly Review", "1/5/2027", "1/5/2027", ""),
            ("Ops", "Monthly Review", "2/5/2027", "2/5/2027", "Complete"),
            ("Ops", "Monthly Review", "2/5/2027", "2/5/2027", ""),
            ("Ops", "Close\u2013out", "3/1/2027", "3/9/2027", ""),
        ),
        None,
    ),
    (
        "six columns under the 2.1 header",
        tuple((*(str(c) for c in r), "note") for r in _L5),
        None,
    ),
    (
        "a header-less sheet that reads as nothing",
        (("Alpha", "Kickoff", "soon", "later"), ("Alpha", "Build", "TBD", "")),
        None,
    ),
)
_ITEM_FIELDS = ("lane", "name", "start", "finish", "row", "complete", "key")
_DOC_FIELDS = (
    "source",
    "sheet",
    "problems",
    "notes",
    "completion_notes",
    "layout",
    "status_column",
    "layout_note",
    "rows",
    "forced_layout",
)


def _fingerprints() -> dict[str, str]:
    """One short digest per legacy sheet over everything LODESTAR 2.1's reader produced for it —
    named field by field, so the fields 2.2 ADDS (the id, the column's letter) are not in it and
    the same function runs on the pristine tree, where :data:`PRISTINE_READS` was derived."""
    out: dict[str, str] = {}
    for what, rows, forced in LEGACY:
        doc = op.parse_workbook({"Sheet1": [list(r) for r in rows]}, "legacy.xlsx", forced)
        seen = {
            "doc": {f: getattr(doc, f) for f in _DOC_FIELDS},
            "items": [[getattr(i, f) for f in _ITEM_FIELDS] for i in doc.items],
            "keys": op.item_keys([dataclasses.replace(i, key="") for i in doc.items]),
        }
        blob = json.dumps(seen, default=str, ensure_ascii=False, sort_keys=True)
        out[what] = hashlib.sha256(blob.encode("utf-8")).hexdigest()[:12]
    return out


#: DERIVED 2026-11-30 on the pristine tree f9b2a466 (LODESTAR 2.1.0) by running
#: :func:`_fingerprints` there — the oracle is the 2.1 reader itself, never this change.
PRISTINE_READS: dict[str, str] = {
    "the 2.1 template": "efce1898aec0",
    "the 2.1 template, no header": "947b091a6ae5",
    "the 2.1 template, forced older": "ff0bd3cf0ccb",
    "every quirk": "fbc5d0559f52",
    "the older layout": "17fcae9d2e7f",
    "three columns": "ed3ac6f4af2a",
    "names that are whole numbers": "182192b03922",
    "a name column headed Activity ID": "70ad89e1e735",
    "a name column headed ID, older layout": "7b84b4eae94e",
    "a name column headed UID over Baseline and Forecast": "b155e071d0f8",
    # DERIVED 2026-12-01 on the same pristine tree with a field-for-field copy of
    # ``_fingerprints`` that first reproduced the two digests above this line there
    "a name column headed UID over an undated heading": "2d8266b5ff42",
    "a repeated name and an identical row": "3ced7703912e",
    "six columns under the 2.1 header": "6a6b56136c32",
    "a header-less sheet that reads as nothing": "fad04b7a27e3",
}


def test_every_legacy_sheet_reads_exactly_as_lodestar_2_1_read_it() -> None:
    assert len(PRISTINE_READS) == len(LEGACY) == 14  # 13 until 2026-12-01: one sheet added
    got = _fingerprints()
    assert {k: v for k, v in got.items() if PRISTINE_READS[k] != v} == {}


def test_mutation_a_reader_that_lifts_column_b_out_of_every_headed_sheet_is_caught(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """MUTATION: column B read as the id under ANY header row. Every headed legacy sheet then
    reads differently from 2.1 — and the pin above names each one."""

    def always(stripped: list[list[str]], numbers: Sequence[int] | None = None) -> Any:
        content = [k for k, cells in enumerate(stripped) if any(cells[:3])]
        return (content[0], "") if content and op._is_header(stripped[content[0]]) else (None, "")

    monkeypatch.setattr(op, "_uid_header", always)
    wrong = {k for k, v in _fingerprints().items() if PRISTINE_READS[k] != v}
    assert {"the 2.1 template", "a name column headed Activity ID", "the older layout"} <= wrong
    assert "the 2.1 template, no header" not in wrong  # no header row: untouched either way
    with pytest.raises(AssertionError):
        test_every_legacy_sheet_reads_exactly_as_lodestar_2_1_read_it()
