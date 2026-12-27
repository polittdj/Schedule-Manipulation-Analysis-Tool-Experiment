"""The DATA findings of LODESTAR 2.2's adversarial review (ADR-0545, 2026-12-01) — the reader,
the matching, the change log and the CHANGE SUMMARY's counts — each reproduced on the tree the
reviewers read (4b37d70c) before it was fixed, and pinned here.

Three reviewers attacked the Unique-ID work with real uploads and two seeded fuzzers. What they
found, and the rule each finding left behind:

1. **A placeholder is not an id.** ``N/A``, ``TBD``, a dash — the reader's own neutral words —
   or an Excel error value (``#N/A`` from a failed lookup) in the Unique-ID column fused two
   unrelated tasks into one "renamed, re-homed, slipped +203 days" item. Such a cell reads as
   BLANK: the row is named, and matched by its swimlane and name.
2. **One date-like task NAME must not flip the whole list.** A task called "May 2027" made the
   reader drop the column and draw the Unique ID as the task. The decision is by MAJORITY now —
   and a sheet with no name in column C at all is never a Unique-ID list (LODESTAR 2.1 drew it
   as a finish-only list, so 2.2 must).
3. **A list LODESTAR 2.1 drew never reads as nothing.** The reviewers' 6,000-sheet fuzz found
   sheets 2.1 drew that 2.2 took for Unique-ID lists and drew nothing from. The majority rule
   alone made that WORSE (measured: 36 sheets before, 129 with it), so the reader also tries
   both readings: a Unique-ID reading that draws no row where the plain one draws some is not
   taken, and the sheet says why.
4. **A sheet whose header is not taken for a Unique-ID header is told so.** Headed "Task Unique
   ID" or "WBS" in column B, or "End Item" in column C, a Unique-ID list read as nothing and no
   sentence was about the column — the remedy was only for a sheet with no header row at all.
   The sheet now names the row read as its header, why it declares no such column, and what
   the row must read.
5. **A heading that says column C holds DATES is believed.** The re-check of the fixes above
   found the majority rule (2) had turned a 2.1 list headed "Task ID · Planned · Forecast" with
   half its starts unreadable into a Unique-ID list of items NAMED after its dates, and that one
   stray word in a blank "Actual" column still did the same. The content rules were never meant
   to be asked: the heading says what the column is. Planned, Plan, Forecast, Actual, Baseline
   and Target are date headings now, as Start, Date, End and Due always were — three of them
   already were for the reader's own layout detector in column D.

Red-first: every test here was run on the ``src`` before the fix it pins — rule 1 on 4b37d70c,
rules 2 and 3 on 85871bdd, rule 4 on e262a73c, rule 5 on a6162e25 (the stage notes S4a-fix-data,
S4a1-fix-reader and S4c-fix-recheck hold the per-test records); the mutation twins restore the
as-found rule in memory and name what turns red.
"""

from __future__ import annotations

import datetime as dt
import io
import re
import sys
import zipfile
from collections.abc import Sequence
from typing import Any

import pytest

import schedule_forensics.reports.onepager as op
import schedule_forensics.reports.onepager_compare as oc
from schedule_forensics.reports import session_payload
from schedule_forensics.web import onepager_actions as actions
from web.onepager_twin import twin_xlsx

D = dt.date
_Row = tuple[object, ...]
_CAP = 10 * 1024 * 1024
HEAD6: _Row = ("Swimlane Name", "Unique ID", "Task", "Start", "Finish", "Complete")
#: Four honest rows — the same four tasks, with the same ids, in both lists.
KEEP: tuple[_Row, ...] = (
    ("Flight Manifests", 101, "Boots 1", "6/27/2027", "6/27/2027", ""),
    ("Flight Manifests", 102, "Boots 2", "3/28/2028", "3/28/2028", ""),
    ("Dallas", 103, "Uncrewed Lander Campaign", "4/20/2027", "6/20/2027", ""),
    ("Dallas", 104, "CDR", "9/25/2027", "9/25/2027", ""),
)


def _read(rows: Sequence[_Row], name: str = "list.xlsx", **kw: Any) -> op.OnePagerDoc:
    """``rows`` through the path an upload takes: a real workbook, the numbered reader, the cap."""
    layout = kw.pop("layout", "auto")
    got = actions.read_list(twin_xlsx(rows, **kw), name, max_bytes=_CAP, layout=layout)
    assert not isinstance(got, str), got
    return got


def _cmp(prior: Sequence[_Row], current: Sequence[_Row]) -> oc.CompareDoc:
    return oc.compare_onepager_docs(_read(prior, "prior.xlsx"), _read(current, "current.xlsx"))


def _counts(doc: oc.CompareDoc) -> dict[str, int]:
    t = doc.totals
    return {
        "slipped": t.slipped,
        "pulled in": t.pulled_in,
        "start moved": t.start_moved,
        "unchanged": t.unchanged,
        "new": t.new,
        "removed": t.removed,
        "ambiguous": t.ambiguous,
        "renamed": t.renamed,
        "rehomed": t.rehomed,
    }


def _error_cells(data: bytes, sentinel: int, error: str) -> bytes:
    """``data`` (a workbook from :func:`twin_xlsx`) with every numeric cell holding ``sentinel``
    rewritten as a real Excel ERROR cell — ``<c t="e"><v>#N/A</v></c>``, the encoding a failed
    VLOOKUP leaves — so the path under test is the one a real workbook takes."""
    out = io.BytesIO()
    hits = 0
    with zipfile.ZipFile(io.BytesIO(data)) as src, zipfile.ZipFile(out, "w") as dst:
        for name in src.namelist():
            blob = src.read(name)
            if name.endswith("sheet1.xml"):
                was = f' s="1"><v>{sentinel}</v>'.encode()
                hits += blob.count(was)
                blob = blob.replace(was, f' t="e"><v>{error}</v>'.encode())
            dst.writestr(name, blob)
    assert hits, "the sentinel was not in the sheet — the helper rewrote nothing"
    return out.getvalue()


# ── 1. a placeholder or an error value in the Unique-ID column is no id ───────────────────────

_NOT_IDS = ("N/A", "n/a", "NA", "TBD", "tba", "None", "-", "\u2013", "\u2014", "--", "?")
_ERRORS = ("#N/A", "#REF!", "#VALUE!", "#NAME?", "#DIV/0!", "#NULL!", "#NUM!")


@pytest.mark.parametrize("cell", [*_NOT_IDS, *_ERRORS])
def test_a_placeholder_or_an_error_value_in_the_id_column_is_not_an_id(cell: str) -> None:
    """The cell is read as BLANK — the item carries no id, nothing can be paired on it — and the
    sheet names the row AND what its cell holds, so the operator sees why it has no id."""
    doc = _read((HEAD6, *KEEP, ("Crew Life", cell, "Suit fit check", "5/1/2027", "5/1/2027", "")))
    assert [i.uid for i in doc.items] == ["101", "102", "103", "104", ""]
    assert op.usable_uids(doc.items) == frozenset({"101", "102", "103", "104"})
    assert doc.uid_column == "B" and doc.problems == ()
    assert doc.notes == (
        f"row 6: column B holds “{cell}” — a placeholder or an error value, not a Unique ID; "
        "followed by swimlane and name",
    )
    # the item is keyed as a row without an id is: by its swimlane and name
    assert doc.items[-1].key == op.name_keys(doc.items)[-1]


def test_placeholders_are_named_once_with_every_value_and_apart_from_blank_cells() -> None:
    doc = _read(
        (
            HEAD6,
            ("A", "TBD", "One", "5/1/2027", "5/1/2027", ""),
            ("A", "", "Two", "5/2/2027", "5/2/2027", ""),
            ("A", "#N/A", "Three", "5/3/2027", "5/3/2027", ""),
            ("A", 7, "Four", "5/4/2027", "5/4/2027", ""),
            ("A", "tbd", "Five", "5/5/2027", "5/5/2027", ""),
        )
    )
    assert [i.uid for i in doc.items] == ["", "", "", "7", ""]
    assert doc.notes == (
        "row 3: no Unique ID in column B — followed by swimlane and name",
        "rows 2, 4 and 6: column B holds “TBD”, “#N/A”, “tbd” — a placeholder or an error "
        "value, not a Unique ID; followed by swimlane and name",
    )


def test_a_column_of_nothing_but_placeholders_says_so_and_names_them() -> None:
    doc = _read(
        (
            HEAD6,
            ("A", "#N/A", "One", "5/1/2027", "5/1/2027", ""),
            ("A", "#N/A", "Two", "5/2/2027", "5/2/2027", ""),
        )
    )
    assert [i.uid for i in doc.items] == ["", ""] and doc.uid_column == "B"
    assert doc.notes == (
        "column B is headed “Unique ID” but holds no Unique ID on any row read — every row is "
        "followed by its swimlane and name",
        "rows 2 and 3: column B holds “#N/A” — a placeholder or an error value, not a Unique "
        "ID; followed by swimlane and name",
    )


#: The reviewer's realistic case: an id column filled by a lookup, ONE failed lookup in each
#: list — on two tasks that have nothing to do with one another.
_PRIOR_LOOKUP: tuple[_Row, ...] = (
    HEAD6,
    *KEEP,
    ("Crew Life", 999001, "Suit fit check (added in May)", "5/1/2027", "5/1/2027", ""),
)
_CURRENT_LOOKUP: tuple[_Row, ...] = (
    HEAD6,
    *KEEP,
    ("Dallas", 999001, "Hot fire test (added in June)", "11/1/2027", "11/20/2027", ""),
)


def _lookup_pair() -> oc.CompareDoc:
    docs = []
    for rows, name in ((_PRIOR_LOOKUP, "prior.xlsx"), (_CURRENT_LOOKUP, "current.xlsx")):
        got = actions.read_list(_error_cells(twin_xlsx(rows), 999001, "#N/A"), name, max_bytes=_CAP)
        assert not isinstance(got, str), got
        docs.append(got)
    return oc.compare_onepager_docs(docs[0], docs[1])


def test_two_unrelated_tasks_with_a_failed_lookup_are_one_new_and_one_removed() -> None:
    """As found, the two ``#N/A`` cells were ONE Unique ID: the slide's takeaway read "1 slipped,
    0 new, 0 removed — worst slip: Hot fire test +203 cal d", a slip that never happened."""
    doc = _lookup_pair()
    assert _counts(doc) == {
        "slipped": 0,
        "pulled in": 0,
        "start moved": 0,
        "unchanged": 4,
        "new": 1,
        "removed": 1,
        "ambiguous": 0,
        "renamed": 0,
        "rehomed": 0,
    }
    assert doc.totals.worst_slip_name is None and doc.uid_pairs == 4
    assert [(e.uid, e.lane, e.name, e.text) for e in oc.change_log(doc)] == [
        ("", "Dallas", "Hot fire test (added in June)", "new"),
        ("", "Crew Life", "Suit fit check (added in May)", "removed"),
    ]
    assert not any("was named" in n or "was under the swimlane" in n for n in doc.notes)
    # each list says which row carries the error value
    assert [n for n in doc.sheet_notes if "#N/A" in n] == [
        "prior.xlsx: row 6: column B holds “#N/A” — a placeholder or an error value, not a "
        "Unique ID; followed by swimlane and name",
        "current.xlsx: row 6: column B holds “#N/A” — a placeholder or an error value, not a "
        "Unique ID; followed by swimlane and name",
    ]


def test_a_task_with_a_placeholder_id_is_followed_by_its_name_never_by_the_word() -> None:
    """Blank means blank: a task whose id cell holds a placeholder pairs by its swimlane and
    name, so its slip is measured — and ANOTHER task that happens to carry the same word in the
    other list is not its partner (as found, ``TBD`` paired the fit check with the hot fire)."""
    prior = (HEAD6, *KEEP, ("Crew Life", "TBD", "Suit fit check", "5/1/2027", "5/1/2027", ""))
    current = (
        HEAD6,
        *KEEP,
        ("Crew Life", "N/A", "Suit fit check", "5/1/2027", "5/15/2027", ""),
        ("Dallas", "TBD", "Hot fire test", "11/1/2027", "11/20/2027", ""),
    )
    doc = _cmp(prior, current)
    assert [(r.name, r.status, r.finish_delta_days, r.prior_name) for r in doc.rows[4:]] == [
        ("Suit fit check", oc.SLIPPED, 14, ""),
        ("Hot fire test", oc.ADDED, None, ""),
    ]
    assert doc.uid_pairs == 4


def test_mutation_a_reader_that_takes_any_text_for_an_id_fuses_the_two_tasks(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """MUTATION: the as-found reader (the cell's text IS the id). The two failed lookups pair,
    the +203-day slip returns as the slide's headline, and the guards above are red by name."""
    monkeypatch.setattr(op, "read_uid", op.uid_text)
    doc = _lookup_pair()
    assert (doc.totals.slipped, doc.totals.new, doc.totals.removed) == (1, 0, 0)
    assert (doc.totals.worst_slip_name, doc.totals.worst_slip_days) == (
        "Hot fire test (added in June)",
        203,
    )
    assert [e.text for e in oc.change_log(doc)] == [
        "renamed (was “Suit fit check (added in May)”); swimlane was “Crew Life”; "
        # LODESTAR 2.6: the START first (the operator's request of 2026-12-18)
        "start +184 cal d (5/1/27 to 11/1/27); finish +203 cal d (5/1/27 to 11/20/27)"
    ]
    with pytest.raises(AssertionError):
        test_two_unrelated_tasks_with_a_failed_lookup_are_one_new_and_one_removed()
    with pytest.raises(AssertionError):
        test_a_placeholder_or_an_error_value_in_the_id_column_is_not_an_id("#N/A")
    with pytest.raises(AssertionError):
        test_a_placeholder_or_an_error_value_in_the_id_column_is_not_an_id("TBD")


def test_a_list_with_a_placeholder_id_reads_the_same_from_its_own_rows_again() -> None:
    """The session record stores the rows AS READ (the cell still says ``#N/A``) and a restore
    reads them through the same parser: the same document, item for item and note for note."""
    doc = _read((HEAD6, *KEEP, ("Crew Life", "#N/A", "Suit fit check", "5/1/2027", "", "")))
    assert doc.items[-1].uid == "" and [c[1] for _n, c in doc.rows][-1] == "#N/A"
    again = op.parse_numbered_workbook(
        {doc.sheet: [(n, list(cells)) for n, cells in doc.rows]}, doc.source, doc.forced_layout
    )
    assert again == doc


# ── 2. the legacy-or-Unique-ID decision: by majority, and never against a list 2.1 drew ───────

#: Lists LODESTAR 2.1 DREW whose name column is headed like an id — the reviewer's finish-only
#: lists (column C blank on every row), and two lists that name no task in column C at all.
#:
#: RE-DERIVED 2026-12-01 (ADR-0545, the re-check's fix — section 4): two of these sheets headed
#: their start column "Planned", which is a date heading now, so the HEADING decided them and
#: the content rules they pin were never asked (the placeholder twin below went red: its mutant
#: was no longer felt). Their start column is headed "ATP" (authority to proceed — a start
#: heading the reader does not know) so that column C's content decides again; what 2.1 drew
#: from them was read again on the 2.1 tree, and is what it drew before. The first sheet keeps
#: "Actual": it is the reviewer's own, and is drawn as 2.1 drew it either way.
#: :func:`test_the_sheets_that_pin_the_content_rules_are_not_decided_by_their_heading` holds
#: the others to a heading that says nothing about dates.
DRAWN_BY_2_1: dict[str, tuple[tuple[str, ...], ...]] = {
    "finish-only, names headed Activity ID": (
        ("Swimlane", "Activity ID", "Actual", "Forecast", "Complete"),
        ("A", "A1000", "", "5/1/2027", "Complete"),
        ("A", "A1010", "", "6/1/2027", ""),
        ("B", "A1020", "", "7/1/2027", ""),
    ),
    "finish-only, names headed ID": (
        ("Swimlane", "ID", "", "Finish"),
        ("A", "Kickoff", "", "5/1/2027"),
        ("A", "PDR", "", "6/1/2027"),
    ),
    "finish-only, names headed Task ID": (
        ("Lane", "Task ID", "ATP", "Forecast"),
        ("A", "T-1", "", "5/1/2027"),
        ("A", "T-2", "", "6/1/2027"),
    ),
    "starts not yet decided": (
        ("Swimlane", "Activity ID", "ATP", "Forecast"),
        ("A", "A1000", "TBD", ""),
        ("A", "A1010", "4/1/2027", "6/1/2027"),
        ("A", "A1020", "TBD", ""),
        ("A", "A1030", "N/A", ""),
    ),
    "one name in column C, and it cannot be drawn": (
        ("Lane", "ID", "Task", "Finish"),
        ("A", "T-1", "", "5/1/2027"),
        ("A", "T-2", "Review", "soon"),
    ),
}


#: DERIVED 2026-12-01 on the pristine tree f9b2a466 (LODESTAR 2.1.0) by reading each sheet there
#: with ``parse_workbook``: the names of the items 2.1 drew — the oracle is the 2.1 reader
#: itself, never this change. (The two sheets re-headed "ATP" were read there again the same
#: day: the same names.)
PRISTINE_2_1: dict[str, list[str]] = {
    "finish-only, names headed Activity ID": ["A1000", "A1010", "A1020"],
    "finish-only, names headed ID": ["Kickoff", "PDR"],
    "finish-only, names headed Task ID": ["T-1", "T-2"],
    "starts not yet decided": ["A1010"],
    "one name in column C, and it cannot be drawn": ["T-1"],
}


def _plain(doc: op.OnePagerDoc) -> tuple[Any, ...]:
    """A document as LODESTAR 2.1 knew one: its items (with their link keys), skipped rows,
    layout and status column — everything but the notes and the fields 2.2 added."""
    return (
        [(i.lane, i.name, i.start, i.finish, i.row, i.complete, i.key) for i in doc.items],
        doc.problems,
        doc.completion_notes,
        doc.layout,
        doc.status_column,
        doc.layout_note,
    )


def _as_2_1(rows: Sequence[Sequence[str]], monkeypatch: pytest.MonkeyPatch) -> op.OnePagerDoc:
    """The sheet read with the Unique-ID decision switched off — LODESTAR 2.1's reading. (Checked
    2026-12-01 against the 2.1 tree itself on the reviewers' 6,000 fuzz sheets: 0 differ.)"""
    with monkeypatch.context() as m:
        m.setattr(op, "_uid_header", lambda stripped, numbers=None: (None, ""))
        return op.parse_workbook({"Sheet1": [list(r) for r in rows]}, "legacy.xlsx")


@pytest.mark.parametrize("what", list(DRAWN_BY_2_1))
def test_a_list_2_1_drew_whose_names_are_headed_like_an_id_is_still_drawn(
    what: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    rows = DRAWN_BY_2_1[what]
    doc = op.parse_workbook({"Sheet1": [list(r) for r in rows]}, "legacy.xlsx")
    assert [i.name for i in doc.items] == PRISTINE_2_1[what]
    assert doc.uid_column == "" and all(i.uid == "" for i in doc.items)
    assert _plain(doc) == _plain(_as_2_1(rows, monkeypatch))
    # ...and through the upload: a real workbook, read at the width LODESTAR 2.1 read it
    up = _read(rows)
    assert [i.name for i in up.items] == PRISTINE_2_1[what] and up.uid_column == ""


def test_the_pristine_pins_are_what_this_file_says_2_1_drew() -> None:
    """The pins and the sheets are one set — a sheet added without its 2.1 answer fails here."""
    assert set(PRISTINE_2_1) == set(DRAWN_BY_2_1) and len(PRISTINE_2_1) == 5
    assert all(PRISTINE_2_1.values())  # every one of them is a list 2.1 DREW


def test_a_sheet_with_no_name_in_column_c_is_never_a_unique_id_list() -> None:
    """Column C blank (or a placeholder) on every row: there is no task to name, so the sheet
    cannot be a Unique-ID list — it reads exactly as 2.1 read it, and nothing is said."""
    # the third sheet joined on 2026-12-01: the first is decided by its heading now ("Actual"),
    # so two sheets under headings that say nothing about dates carry the rule
    for what in (
        "finish-only, names headed Activity ID",
        "finish-only, names headed ID",
        "finish-only, names headed Task ID",
    ):
        doc = _read(DRAWN_BY_2_1[what])
        assert doc.uid_column == "" and doc.notes == () and doc.problems == (), what
        assert not op.has_uid_column([list(r) for r in DRAWN_BY_2_1[what]])
    undecided = _read(DRAWN_BY_2_1["starts not yet decided"])
    assert undecided.uid_column == "" and undecided.notes == ()
    assert [p.split(":")[0] for p in undecided.problems] == [
        "row 2 (A · A1000)",
        "row 4 (A · A1020)",
        "row 5 (A · A1030)",
    ]


def test_a_unique_id_reading_that_draws_nothing_gives_way_to_the_reading_that_draws() -> None:
    """Column C names ONE task and that row cannot be drawn; read without the column the sheet
    has a row LODESTAR 2.1 drew. The reader takes the reading that draws, and says why."""
    doc = _read(DRAWN_BY_2_1["one name in column C, and it cannot be drawn"])
    assert [(i.name, i.start, i.uid) for i in doc.items] == [("T-1", D(2027, 5, 1), "")]
    assert doc.uid_column == "" and doc.status_column == ""
    assert doc.problems == ("row 3 (A · T-2): unreadable start date “Review” — skipped",)
    assert doc.notes == (
        "column B is headed “ID”, but read with a Unique ID column no row of the sheet can be "
        "drawn, and read without one 1 can — read WITHOUT a Unique ID column (B the task, C its "
        "start or its date); if column B is the Unique ID, name each task in column C",
    )


def test_a_six_column_list_that_gave_way_is_read_and_stored_as_2_1_read_it() -> None:
    """The upload reads a sheet whose header declares the column SIX columns wide. When that
    reading gives way, the plain one reads A to E of the same rows — the status in column E, as
    2.1 read it — and the document reads the same from its own stored rows again (what a restore
    does; a 2.1 program restores this record's rows to the same item: probed 2026-12-01)."""
    doc = _read(
        (
            ("Lane", "ID", "Task", "Finish", "Complete", "Notes"),
            ("A", "T-1", "", "5/1/2027", "Complete", "n1"),
            ("A", "T-2", "Review", "soon", "", "n2"),
        )
    )
    assert [(i.name, i.finish, i.complete, i.uid) for i in doc.items] == [
        ("T-1", D(2027, 5, 1), True, "")
    ]
    assert (doc.uid_column, doc.status_column) == ("", "E")
    assert {len(cells) for _n, cells in doc.rows} == {6}
    again = op.parse_numbered_workbook(
        {doc.sheet: [(n, list(cells)) for n, cells in doc.rows]}, doc.source, doc.forced_layout
    )
    assert again == doc


#: The operator's template with two tasks whose NAMES read as dates: "May 2027" (a month) and
#: "45120" (a whole number in Excel's date-serial range).
_DATE_NAMED: tuple[_Row, ...] = (
    HEAD6,
    *KEEP,
    ("Dallas", 105, "May 2027", "5/1/2027", "5/20/2027", ""),
    ("Crew Life", 106, "45120", "10/15/2026", "10/15/2026", "Complete"),
)


def test_a_task_whose_name_reads_as_a_date_does_not_cost_the_list_its_unique_ids() -> None:
    """As found, ONE such name flipped the whole list: "Loaded 1 item(s); 4 row(s) skipped", the
    one item drawn was "105 (5/1/27)" — its NAME the Unique ID, its date the row's START."""
    doc = _read(_DATE_NAMED)
    assert [(i.uid, i.name, i.start, i.finish) for i in doc.items] == [
        ("101", "Boots 1", D(2027, 6, 27), D(2027, 6, 27)),
        ("102", "Boots 2", D(2028, 3, 28), D(2028, 3, 28)),
        ("103", "Uncrewed Lander Campaign", D(2027, 4, 20), D(2027, 6, 20)),
        ("104", "CDR", D(2027, 9, 25), D(2027, 9, 25)),
        ("105", "May 2027", D(2027, 5, 1), D(2027, 5, 20)),
        ("106", "45120", D(2026, 10, 15), D(2026, 10, 15)),
    ]
    assert (doc.uid_column, doc.status_column, doc.problems) == ("B", "F", ())
    assert doc.items[-1].complete is True
    assert doc.notes == (
        "rows 6 and 7: the task name in column C reads as a date (“May 2027”, “45120”) — kept "
        "as the name, because column B is headed “Unique ID” and no more than half of column C "
        "reads as dates; if column B is the task and column C its date, head column B “Task”",
    )


def test_a_list_mostly_dated_in_column_c_is_the_2_1_list_it_always_was_and_says_why() -> None:
    """The other side of the majority: a 2.1 list whose NAME column is headed "ID" and whose
    start column holds one word that is no date. Read without the column, the dated rows named."""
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


def test_half_and_half_is_a_unique_id_list_and_the_date_like_rows_are_named() -> None:
    """Exactly half of column C reads as dates: the heading decides (the reviewers' rule — the
    2.1 reading needs MORE than half), and the row whose name reads as a date is named."""
    doc = _read(
        (
            ("Lane", "ID", "Milestone", "Finish"),
            ("Design", "A1000", "9/1/2026", "9/30/2026"),
            ("Design", "A1001", "Review", "9/30/2026"),
        )
    )
    assert doc.uid_column == "B"
    assert [(i.uid, i.name, i.finish) for i in doc.items] == [
        ("A1000", "9/1/2026", D(2026, 9, 30)),
        ("A1001", "Review", D(2026, 9, 30)),
    ]
    assert doc.notes == (
        "row 2: the task name in column C reads as a date (“9/1/2026”) — kept as the name, "
        "because column B is headed “ID” and no more than half of column C reads as dates; if "
        "column B is the task and column C its date, head column B “Task”",
    )


# ── the seeded fuzz: no sheet LODESTAR 2.1 drew reads as nothing ──────────────────────────────

_A_HEADS = ("Swimlane", "Swimlane Name", "Lane", "Group", "Area")
_B_HEADS = (
    *("Task", "Activity ID", "ID", "Task ID", "UID", "Unique ID"),
    *("Name", "Milestone", "Item", "Activity"),
)
_C_HEADS = (
    *("Start", "Date", "", "Actual", "Planned", "Baseline", "Target", "Task", "Name"),
    *("Forecast", "When", "Description", "Title"),
)
_D_HEADS = ("Finish", "Status", "Forecast", "End", "", "Start", "Complete", "Due")
_E_HEADS = ("Complete", "", "Status", "Finish", "Notes")
_F_HEADS = ("", "Complete", "Notes")
_POOLS: dict[str, tuple[str, ...]] = {
    "lane": ("A", "B", "", "Dallas"),
    "name": ("CDR", "PDR", "A1000", "Kickoff", "Boots 1", "101", "45000", "May 2027", ""),
    "date": (
        *("5/1/2027", "6/1/2027", "2027-07-04", "Mar 2027", "1/1/27 - 2/1/27", "46150"),
        *("", "", "TBD", "soon"),
    ),
    "stat": ("Complete", "", "In Progress", "50%", "Done", "x"),
}
_SHAPES: dict[str, tuple[str, ...]] = {
    "start-finish": ("lane", "name", "date", "date", "stat"),
    "date-status": ("lane", "name", "date", "stat"),
    "unique-id": ("lane", "name", "name", "date", "date", "stat"),
    "mixed": ("lane", "any", "any", "any", "any", "any"),
}


def _fuzz_sheets(seed: int, n: int) -> list[tuple[tuple[str, ...], ...]]:
    """``n`` random sheets — the reviewers' generator (V1-matching, ``fuzz_legacy.py``: the same
    headings, cell pools, shapes and odds; its cells are strings here, where the reviewer also
    typed half the all-digit ones as numbers, so a seed does not give the reviewer's sheets):
    every shape of list, most under a header row drawn from headings a real list carries, cells
    from names, dates, placeholders and status words in any column for the ``mixed`` shape.

    The reviewer's own run — real workbooks through the upload, read by the 2.1 tree and by this
    one — is the stage's record (S4a1-fix-reader, 2026-12-01): seeds 7, 20261201 and 99, 6,000
    sheets each, 0 sheets that 2.1 drew read as nothing."""
    import random

    rng = random.Random(seed)
    every = tuple(c for pool in _POOLS.values() for c in pool)
    sheets = []
    for _ in range(n):
        kinds = _SHAPES[
            rng.choice(("start-finish", "start-finish", "date-status", "unique-id", "mixed"))
        ]
        rows: list[tuple[str, ...]] = []
        if rng.random() < 0.85:
            heads = (_A_HEADS, _B_HEADS, _C_HEADS, _D_HEADS, _E_HEADS, _F_HEADS)
            rows.append(tuple(rng.choice(h) for h in heads)[: len(kinds)])
        for _row in range(rng.randint(1, 6)):
            rows.append(tuple(rng.choice(_POOLS.get(k, every)) for k in kinds))
        sheets.append(tuple(rows))
    return sheets


#: How many sheets the standing fuzz reads (the mutation twin below reads fewer, to stay quick).
_FUZZ_N = 6000
#: The six words the re-check of 2026-12-01 added to the headings that say "dates" (section 4).
_DATE_WORDS = ("Planned", "Plan", "Forecast", "Actual", "Baseline", "Target")


def _ids_over_a_date_heading(rows: Sequence[Sequence[str]]) -> bool:
    """A fuzz sheet whose first row heads column B like a Unique ID and column C with one of
    :data:`_DATE_WORDS` (a data row never does: no cell pool holds such a word)."""
    b, c = [*rows[0], "", ""][1:3]
    return re.sub(r"[^a-z0-9]", "", b.casefold()) in op._UID_HEADS and c in _DATE_WORDS


def _fuzz_verdicts(
    sheets: Sequence[Sequence[Sequence[str]]], monkeypatch: pytest.MonkeyPatch
) -> dict[str, list[int]]:
    """Each sheet read as 2.2 reads it and as 2.1 read it; the sheets by what came of them."""
    book = [{"S": [list(r) for r in rows]} for rows in sheets]
    now = [op.parse_workbook(b, "f.xlsx") for b in book]
    with monkeypatch.context() as m:
        m.setattr(op, "_uid_header", lambda stripped, numbers=None: (None, ""))
        then = [op.parse_workbook(b, "f.xlsx") for b in book]
    out: dict[str, list[int]] = {"lost": [], "changed": [], "with ids": [], "said": []}
    for n, (got, was) in enumerate(zip(now, then, strict=True)):
        if was.items and not got.items:
            out["lost"].append(n)
        if got.uid_column:
            out["with ids"].append(n)
        elif _plain(got) != _plain(was):
            out["changed"].append(n)
        elif got.notes != was.notes:
            out["said"].append(n)
    return out


def test_no_sheet_lodestar_2_1_drew_reads_as_nothing_on_six_thousand_random_sheets(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """The reviewers' fuzz as a standing guard. On the tree they read, 36 of their 6,000 sheets
    that 2.1 drew read as nothing; the majority rule alone made it 129. Now: none — and a sheet
    read WITHOUT the column is, item for item and skipped row for skipped row, 2.1's reading."""
    sheets = _fuzz_sheets(20261201, _FUZZ_N)
    seen = _fuzz_verdicts(sheets, monkeypatch)
    assert seen["lost"] == [], [sheets[n] for n in seen["lost"][:3]]
    assert seen["changed"] == [], [sheets[n] for n in seen["changed"][:3]]
    # the population is not vacuous: one sheet in twenty IS read with the column, and the
    # reading that gives way to 2.1's is exercised too
    assert len(seen["with ids"]) * 20 > len(sheets) and len(seen["said"]) * 300 > len(sheets)
    # the re-check (section 4): no sheet whose column C is HEADED for dates is read with ids —
    # so each of them is among the sheets held to 2.1's reading just above (as found, 339 of
    # these 1,029 were Unique-ID lists)
    headed = [n for n, rows in enumerate(sheets) if _ids_over_a_date_heading(rows)]
    assert len(headed) > 100 and sorted(set(headed) & set(seen["with ids"])) == []


def test_mutation_the_majority_rule_alone_loses_lists_2_1_drew(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """MUTATION: the decision without the two readings tried (the reviewers' rule as proposed).
    Sheets 2.1 drew read as nothing again, and the guards are red by name."""
    real = op.read_sheet

    def one_reading(rows: Any, numbers: Any = None, layout: Any = None) -> Any:
        stripped = [[c.strip() for c in row] for row in rows]
        at, note = op._uid_header(stripped, numbers)
        if at is None:
            return real(rows, numbers, layout)
        return op._read_sheet(rows, stripped, numbers, layout, at, note)

    monkeypatch.setattr(op, "read_sheet", one_reading)
    monkeypatch.setattr(sys.modules[__name__], "_FUZZ_N", 1500)
    assert len(_fuzz_verdicts(_fuzz_sheets(20261201, 1500), monkeypatch)["lost"]) > 5
    with pytest.raises(AssertionError):
        test_a_unique_id_reading_that_draws_nothing_gives_way_to_the_reading_that_draws()
    with pytest.raises(AssertionError):
        test_no_sheet_lodestar_2_1_drew_reads_as_nothing_on_six_thousand_random_sheets(monkeypatch)


def test_mutation_a_reader_that_drops_the_column_for_one_dated_name_is_caught(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """MUTATION: the as-found rule (ANY column-C cell that reads as a date makes it a 2.1 list).
    The template with a task named "May 2027" is drawn as ONE item named by its Unique ID."""
    real = op._uid_header

    def any_date(stripped: list[list[str]], numbers: Sequence[int] | None = None) -> Any:
        at, note = real(stripped, numbers)
        content = [k for k, cells in enumerate(stripped) if any(cells[:3])]
        dated = [k for k in content[1:] if len(stripped[k]) > 2 and op.parse_span(stripped[k][2])]
        return (None, "") if at is not None and dated else (at, note)

    monkeypatch.setattr(op, "_uid_header", any_date)
    doc = _read(_DATE_NAMED)
    assert doc.uid_column == "" and [i.name for i in doc.items] == ["105", "106"]
    with pytest.raises(AssertionError):
        test_a_task_whose_name_reads_as_a_date_does_not_cost_the_list_its_unique_ids()
    with pytest.raises(AssertionError):
        test_half_and_half_is_a_unique_id_list_and_the_date_like_rows_are_named()


def test_mutation_a_rule_that_counts_a_placeholder_for_a_name_misreads_undecided_starts(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """MUTATION: the majority rule as first proposed — every FILLED column-C cell counted, a
    placeholder included. A 2.1 list whose starts are not yet decided ("TBD" on three rows of
    four) is then a Unique-ID list, and draws an item NAMED "4/1/2027" where 2.1 drew A1010."""
    real = op._uid_header

    def placeholder_is_a_name(
        stripped: list[list[str]], numbers: Sequence[int] | None = None
    ) -> Any:
        worded = [
            [*r[:2], "word" if r[2].casefold() in op._NEUTRAL else r[2], *r[3:]]
            if len(r) > 2
            else r
            for r in stripped
        ]
        return real(worded, numbers)

    monkeypatch.setattr(op, "_uid_header", placeholder_is_a_name)
    doc = _read(DRAWN_BY_2_1["starts not yet decided"])
    assert doc.uid_column == "B" and [i.name for i in doc.items] == ["4/1/2027"]
    with pytest.raises(AssertionError):
        test_a_list_2_1_drew_whose_names_are_headed_like_an_id_is_still_drawn(
            "starts not yet decided", monkeypatch
        )
    with pytest.raises(AssertionError):
        test_a_sheet_with_no_name_in_column_c_is_never_a_unique_id_list()


def test_mutation_a_reader_that_takes_a_sheet_with_no_name_for_a_unique_id_list_is_caught(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """MUTATION: the as-found rule for a column C that names nothing (declared a Unique-ID
    list). With the two readings tried the items still come back — but the sheet is then TOLD it
    was read without the column, a sentence 2.1's own list never needed: red by name."""
    real = op._uid_header

    def no_name_is_fine(stripped: list[list[str]], numbers: Sequence[int] | None = None) -> Any:
        at, note = real(stripped, numbers)
        if at is not None or note:
            return at, note
        content = [k for k, cells in enumerate(stripped) if any(cells[:3])]
        head = [*stripped[content[0]], "", "", ""] if content else ["", "", ""]
        declared = bool(content) and op._is_header(stripped[content[0]])
        declared = (
            declared and "".join(ch for ch in head[1].casefold() if ch.isalnum()) in op._UID_HEADS
        )
        named = any(len(stripped[k]) > 2 and stripped[k][2] for k in content[1:])
        return (
            (content[0], "")
            if declared and not named and not op._DATE_HEAD_RE.search(head[2])
            else (at, note)
        )

    monkeypatch.setattr(op, "_uid_header", no_name_is_fine)
    doc = _read(DRAWN_BY_2_1["finish-only, names headed ID"])
    assert [i.name for i in doc.items] == ["Kickoff", "PDR"] and len(doc.notes) == 1
    with pytest.raises(AssertionError):
        test_a_sheet_with_no_name_in_column_c_is_never_a_unique_id_list()


# ── 3. a Unique-ID sheet whose HEADER is not taken for one is told what the header must read ──

_NOT_A_HEAD = "which is not one of Unique ID, UID, ID, Task ID or Activity ID"
_DATE_HEAD = (
    "which reads as a heading for dates, where a list with a Unique ID column names the task"
)
#: (header B, header C, why the header row declares no Unique ID column) — the reviewer's cases.
_REJECTED_HEADERS: tuple[tuple[str, str, str], ...] = (
    ("Task Unique ID", "Task", f"column B is headed “Task Unique ID”, {_NOT_A_HEAD}"),
    ("Unique ID (MSP)", "Task", f"column B is headed “Unique ID (MSP)”, {_NOT_A_HEAD}"),
    ("WBS", "Task", f"column B is headed “WBS”, {_NOT_A_HEAD}"),
    ("", "Task", "column B has no heading"),
    ("Unique ID", "End Item", f"column C is headed “End Item”, {_DATE_HEAD}"),
    ("Unique ID", "Task (due)", f"column C is headed “Task (due)”, {_DATE_HEAD}"),
    ("Unique ID", "Key Date / Event", f"column C is headed “Key Date / Event”, {_DATE_HEAD}"),
    # the six words of the re-check (section 4): the price of believing them is SAID
    ("Unique ID", "Planned", f"column C is headed “Planned”, {_DATE_HEAD}"),
    ("UID", "Plan", f"column C is headed “Plan”, {_DATE_HEAD}"),
    ("ID", "Forecast", f"column C is headed “Forecast”, {_DATE_HEAD}"),
    ("Task ID", "Actual", f"column C is headed “Actual”, {_DATE_HEAD}"),
    ("Activity ID", "Baseline", f"column C is headed “Baseline”, {_DATE_HEAD}"),
    ("Unique ID", "Target", f"column C is headed “Target”, {_DATE_HEAD}"),
)


def _headed_remedy(row: int, why: str) -> str:
    return (
        f"no row could be read and row {row} was read as the header row, which declares no "
        f"Unique ID column ({why}) — if column B holds each task's Unique ID, the header row "
        "must read Swimlane Name · Unique ID · Task · Start · Finish · Complete (or download "
        "the template) so the other columns are read one to the right"
    )


def test_the_headings_the_sentence_names_are_the_headings_the_reader_takes() -> None:
    """The remedy names the accepted headings in words; the reader holds them folded. One set."""
    named = re.split(r", | or ", op.UID_HEADS_TEXT)
    assert len(named) == 5 and all(n in _NOT_A_HEAD for n in named)
    assert {re.sub(r"[^a-z0-9]", "", n.casefold()) for n in named} == op._UID_HEADS


@pytest.mark.parametrize(("head_b", "head_c", "why"), _REJECTED_HEADERS)
def test_a_unique_id_sheet_whose_header_is_not_taken_for_one_is_told_what_it_must_read(
    head_b: str, head_c: str, why: str
) -> None:
    """As found, such a sheet read as nothing — every row "unreadable start date “Boots 1”" —
    and not one sentence was about the column: the remedy was said only to a sheet with NO
    header row. The sheet now says which row it took for the header, why that row declares no
    Unique ID column, and what the row must read."""
    doc = _read((("Swimlane Name", head_b, head_c, "Start", "Finish", "Complete"), *KEEP))
    assert doc.items == () and doc.uid_column == "" and len(doc.problems) == 4
    assert doc.problems[0] == (
        "row 2 (Flight Manifests · 101): unreadable start date “Boots 1” — skipped"
    )
    assert doc.notes == (_headed_remedy(1, why),)
    assert op.uid_remedy_of(doc.notes) == doc.notes[0]


#: A six-column list with NO header row whose first task's name holds a header word: the reader
#: takes row 1 for the header, so as found the row vanished without a word.
_FIRST_ROW_TAKEN: tuple[_Row, ...] = (
    ("Flight Manifests", 101, "PDR Milestone", "6/27/2027", "6/27/2027", ""),
    *KEEP[1:],
)


def test_a_first_row_taken_for_the_header_is_named_when_nothing_reads() -> None:
    doc = _read(_FIRST_ROW_TAKEN)
    assert doc.items == () and len(doc.problems) == 3 and doc.uid_column == ""
    assert doc.notes == (_headed_remedy(1, f"column B is headed “101”, {_NOT_A_HEAD}"),)


class _Slide:
    """The session fields an upload writes (the Timeline's)."""

    onepager: Any = None
    onepager_title = ""
    onepager_links: tuple[Any, ...] = ()
    onepager_msg: str | None = None
    onepager_is_error = False
    onepager_window = None


def test_the_upload_message_repeats_the_remedy_for_a_sheet_with_a_header() -> None:
    """The empty page lists only the skipped rows, so the message itself carries the remedy —
    for a sheet WITH a header row as it always did for one without."""
    st = _Slide()
    rows = (("Swimlane Name", "WBS", "Task", "Start", "Finish", "Complete"), *KEEP)
    actions.load_list(st, "list.xlsx", twin_xlsx(rows), max_bytes=_CAP)
    said = _headed_remedy(1, f"column B is headed “WBS”, {_NOT_A_HEAD}")
    assert st.onepager_is_error and st.onepager_msg == (
        f"No usable rows in list.xlsx — 4 row(s) skipped; see the list below. N{said[1:]}."
    )


def test_a_sheet_with_a_header_that_reads_or_has_no_such_shape_is_told_nothing() -> None:
    """The remedy is for a sheet that read as NOTHING and has the shape of a Unique-ID list (a
    name in C, then a date, on most rows). A list that reads, a list that fails for another
    reason and a report that is no list are told nothing about Unique IDs."""
    head5 = ("Swimlane Name", "Task", "Start", "Finish", "Complete")
    reads = _read((head5, *((r[0], *r[2:]) for r in KEEP)))
    assert len(reads.items) == 4 and reads.notes == ()
    no_dates = (("Alpha", "Kickoff", "soon", "later", ""), ("Alpha", "Build", "TBD", "", ""))
    other = _read((head5, *no_dates))
    assert other.items == () and other.problems and other.notes == ()
    report = _read(
        (
            ("Metric", "Name", "Note", "Value", ""),
            *((f"Metric {n}", "value", f"note {n}", "n/a", "") for n in range(28)),
            ("Created", "by", "the scheduler", "9/1/2026", ""),
            ("Printed", "on", "the server", "9/2/2026", ""),
        )
    )
    assert report.items == () and len(report.problems) == 30 and report.notes == ()
    # a column declared and READ that draws nothing has its rows named; the header is not at fault
    declared = _read((HEAD6, ("A", 1, "One", "soon", "", ""), ("A", 2, "Two", "later", "", "")))
    assert declared.items == () and declared.uid_column == "B" and declared.notes == ()


def test_mutation_a_remedy_said_only_without_a_header_row_leaves_the_sheet_untold(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """MUTATION: the as-found condition (the remedy only for a sheet with no header row). The
    reviewer's sheets read as nothing with no sentence, and the guards are red by name."""

    def only_without_a_header(
        stripped: list[list[str]],
        content: Sequence[int],
        header: int | None,
        numbers: Sequence[int] | None,
    ) -> str:
        return op.UID_REMEDY if header is None and op._uid_shaped(stripped, content) else ""

    monkeypatch.setattr(op, "_uid_remedy", only_without_a_header)
    doc = _read((("Swimlane Name", "WBS", "Task", "Start", "Finish", "Complete"), *KEEP))
    assert doc.items == () and doc.notes == ()
    with pytest.raises(AssertionError):
        test_a_unique_id_sheet_whose_header_is_not_taken_for_one_is_told_what_it_must_read(
            *_REJECTED_HEADERS[2]
        )
    with pytest.raises(AssertionError):
        test_a_first_row_taken_for_the_header_is_named_when_nothing_reads()
    with pytest.raises(AssertionError):
        test_the_upload_message_repeats_the_remedy_for_a_sheet_with_a_header()


def test_mutation_a_remedy_said_whatever_the_shape_speaks_to_a_report(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """MUTATION: the remedy for ANY headed sheet that read as nothing. A report dropped on the
    list slot by mistake is then told about Unique IDs: the control is red by name."""
    monkeypatch.setattr(op, "_uid_shaped", lambda stripped, content: True)
    with pytest.raises(AssertionError):
        test_a_sheet_with_a_header_that_reads_or_has_no_such_shape_is_told_nothing()


# ── 4. the re-check: a heading that says column C holds DATES is believed ─────────────────────

#: The forms a real list carries the six words in.
_DATE_HEADINGS = (*_DATE_WORDS, "BASELINE", "Plan / Actual", "Target (T1)")
#: Every accepted Unique-ID heading over every word, and the three forms under one of them.
_HEADED_FOR_DATES = [
    *((b, c) for b in ("Unique ID", "UID", "ID", "Task ID", "Activity ID") for c in _DATE_WORDS),
    *(("Task ID", c) for c in _DATE_HEADINGS[len(_DATE_WORDS) :]),
]
#: The re-check's case B: four tasks, the starts of two not yet readable ("Q3", "Q4").
_TIE_ROWS: tuple[tuple[str, ...], ...] = (
    ("A", "T-1", "4/1/2027", "5/1/2027", "Complete"),
    ("A", "T-2", "Q3", "6/1/2027", ""),
    ("A", "T-3", "Q4", "7/1/2027", ""),
    ("A", "T-4", "3/1/2027", "8/1/2027", ""),
)
#: The re-check's case A: a finish-only list with ONE word in its blank start column.
_STRAY_ROWS: tuple[tuple[str, ...], ...] = (
    ("A", "A1000", "", "5/1/2027", "Complete"),
    ("A", "A1010", "slipped", "6/1/2027", ""),
    ("A", "A1020", "", "7/1/2027", ""),
)
RECHECK_B = (("Swimlane", "Task ID", "Planned", "Forecast", "Complete"), *_TIE_ROWS)
RECHECK_A = (("Swimlane", "Activity ID", "Actual", "Forecast", "Complete"), *_STRAY_ROWS)
#: DERIVED 2026-12-01 on the pristine tree f9b2a466 (LODESTAR 2.1.0) with ``parse_workbook``
#: there, under EACH of the 33 heading pairs of :data:`_HEADED_FOR_DATES` and under the
#: re-check's own two headers — one reading per body, whatever the headings: the items 2.1 drew
#: (name, start, finish, Excel row, complete) and the rows it skipped. The oracle is the 2.1
#: reader itself, never this change.
_TIE_2_1: tuple[list[tuple[Any, ...]], tuple[str, ...]] = (
    [
        ("T-1", D(2027, 4, 1), D(2027, 5, 1), 2, True),
        ("T-4", D(2027, 3, 1), D(2027, 8, 1), 5, False),
    ],
    (
        "row 3 (A · T-2): unreadable start date “Q3” — skipped",
        "row 4 (A · T-3): unreadable start date “Q4” — skipped",
    ),
)
_STRAY_2_1: tuple[list[tuple[Any, ...]], tuple[str, ...]] = (
    [
        ("A1000", D(2027, 5, 1), D(2027, 5, 1), 2, True),
        ("A1020", D(2027, 7, 1), D(2027, 7, 1), 4, False),
    ],
    ("row 3 (A · A1010): unreadable start date “slipped” — skipped",),
)


def _is_2_1s_list(
    rows: Sequence[Sequence[str]],
    drawn: tuple[list[tuple[Any, ...]], tuple[str, ...]],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """``rows`` through the upload read exactly as LODESTAR 2.1 read them: the pinned items and
    skipped rows, no Unique-ID column, NOTHING said about one — and, field for field, the
    reading with the Unique-ID decision switched off."""
    doc = _read(rows)
    assert [(i.name, i.start, i.finish, i.row, i.complete) for i in doc.items] == drawn[0]
    assert doc.problems == drawn[1]
    assert (doc.uid_column, doc.status_column, doc.notes) == ("", "E", ())
    assert all(i.uid == "" for i in doc.items)
    assert not op.has_uid_column([list(r) for r in rows])  # the upload keeps A to E, as 2.1 did
    plain = op.parse_workbook({"Sheet1": [list(r) for r in rows]}, "legacy.xlsx")
    assert _plain(plain) == _plain(_as_2_1(rows, monkeypatch))


def test_the_rechecks_two_lists_are_drawn_as_lodestar_2_1_drew_them(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """As found (a6162e25): case B drew FOUR milestones named "4/1/2027", "Q3", "Q4" and
    "3/1/2027" — a regression the majority rule introduced, 4b37d70c still drew T-1 and T-4 —
    and case A drew ONE item named "slipped" with not a sentence about the column."""
    _is_2_1s_list(RECHECK_B, _TIE_2_1, monkeypatch)
    _is_2_1s_list(RECHECK_A, _STRAY_2_1, monkeypatch)


@pytest.mark.parametrize(("head_b", "head_c"), _HEADED_FOR_DATES)
def test_a_list_whose_start_column_is_headed_for_dates_is_2_1s_list_at_a_tie(
    head_b: str, head_c: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Half of column C reads as dates: the content rule keeps a Unique-ID reading there (rule
    2). Under a heading that SAYS dates the content is never asked."""
    _is_2_1s_list(
        (("Swimlane", head_b, head_c, "Finish", "Complete"), *_TIE_ROWS), _TIE_2_1, monkeypatch
    )


@pytest.mark.parametrize(("head_b", "head_c"), _HEADED_FOR_DATES)
def test_a_list_whose_start_column_is_headed_for_dates_is_2_1s_list_with_a_stray_word(
    head_b: str, head_c: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    """One word in an otherwise blank start column: no date in column C at all, so the content
    rules saw a Unique-ID list naming one task. The heading says it is a start column."""
    _is_2_1s_list(
        (("Swimlane", head_b, head_c, "Finish", "Complete"), *_STRAY_ROWS), _STRAY_2_1, monkeypatch
    )


def test_a_six_column_list_headed_for_dates_is_read_and_stored_at_2_1s_width() -> None:
    """The upload keeps A to F only for a header that DECLARES the column. Under a date heading
    it keeps A to E, as 2.1 did: the status is read from column E, the sixth column is not
    stored, the session record is written in 2.1's format (a 2.1 program opens it) and the
    document reads the same from its own stored rows again. As found the sheet was kept six
    wide and its record was format 2."""
    head = ("Swimlane", "Task ID", "Planned", "Forecast", "Complete", "Notes")
    doc = _read((head, *((*row, f"note {k}") for k, row in enumerate(_TIE_ROWS))))
    assert [(i.name, i.start, i.finish, i.row, i.complete) for i in doc.items] == _TIE_2_1[0]
    assert (doc.uid_column, doc.status_column, doc.notes) == ("", "E", ())
    assert max(len(cells) for _n, cells in doc.rows) == 5
    assert session_payload.record_format([doc]) == 1
    again = op.parse_numbered_workbook(
        {doc.sheet: [(n, list(cells)) for n, cells in doc.rows]}, doc.source, doc.forced_layout
    )
    assert again == doc


@pytest.mark.parametrize("head_c", ["Explanation", "Planning task", "Targeted milestone"])
def test_a_name_heading_that_only_holds_the_letters_of_a_date_word_keeps_the_unique_ids(
    head_c: str,
) -> None:
    """CONTROL: the words are whole words. "Explanation" holds "plan", "Planning task" and
    "Targeted milestone" begin with one — none says dates, and the list keeps its ids."""
    doc = _read((("Swimlane Name", "Unique ID", head_c, "Start", "Finish", "Complete"), *KEEP))
    assert doc.uid_column == "B" and [i.uid for i in doc.items] == ["101", "102", "103", "104"]
    assert [i.name for i in doc.items][:2] == ["Boots 1", "Boots 2"] and doc.notes == ()


def test_a_heading_the_layout_takes_for_a_date_in_column_d_says_dates_in_column_c_too() -> None:
    """ONE vocabulary. The root of the re-check's two findings: the layout detector (2.1) took
    "Target", "Forecast" and "Planned" for date headings in column D while the Unique-ID
    decision did not know them in column C. Every word of the detector's is a date heading for
    the decision — but "by", which says WHO as often as when ("Led by") and decides nothing
    alone in column D either ("Complete By" is read by its content)."""
    words = set(re.findall(r"[a-z]+", op._FINISH_HEAD_RE.pattern)) - {"b"}
    assert {"finish", "due", "target", "forecast", "planned", "by"} <= words
    assert all(op._FINISH_HEAD_RE.search(w) for w in words)  # the words ARE the detector's
    assert sorted(w for w in words - {"by"} if not op._DATE_HEAD_RE.search(w)) == []
    assert all(op._DATE_HEAD_RE.search(w) for w in _DATE_HEADINGS)


#: The sheets of section 2 that pin the CONTENT rules — no name in column C, placeholders are no
#: names, the reading that draws nothing gives way. Each must reach those rules.
_CONTENT_DECIDED = (
    "finish-only, names headed ID",
    "finish-only, names headed Task ID",
    "starts not yet decided",
    "one name in column C, and it cannot be drawn",
)


def test_the_sheets_that_pin_the_content_rules_are_not_decided_by_their_heading() -> None:
    """A sheet whose column C is HEADED for dates never reaches the content rules, so a test of
    those rules built on one passes whatever the rules do. (Found 2026-12-01: three of this
    file's sheets were headed "Actual" or "Planned" — the day those became date headings their
    tests stayed green and one mutation twin lost its mutant; a census of every test that reads
    such a sheet found them, stage note S4c-fix-recheck.)"""
    for what in _CONTENT_DECIDED:
        head_b, head_c = DRAWN_BY_2_1[what][0][1:3]
        assert re.sub(r"[^a-z0-9]", "", head_b.casefold()) in op._UID_HEADS, what
        assert not op._DATE_HEAD_RE.search(head_c), (what, head_c)


#: ``_DATE_HEAD_RE`` as the re-check found it (a6162e25).
_AS_FOUND_DATE_HEADS = re.compile(
    r"\b(?:start|begin|date|dates|finish|end|due|deadline|when|ecd|eta)\b", re.IGNORECASE
)


def test_mutation_the_date_headings_as_found_draw_items_named_after_their_dates(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """MUTATION: the vocabulary as found. Case B is FOUR milestones named after its start
    cells, case A one item named "slipped" — and every guard of this section is red by name."""
    monkeypatch.setattr(op, "_DATE_HEAD_RE", _AS_FOUND_DATE_HEADS)
    b, a = _read(RECHECK_B), _read(RECHECK_A)
    assert b.uid_column == "B" and [i.name for i in b.items] == ["4/1/2027", "Q3", "Q4", "3/1/2027"]
    assert a.uid_column == "B" and [i.name for i in a.items] == ["slipped"] and a.notes == ()
    with pytest.raises(AssertionError):
        test_the_rechecks_two_lists_are_drawn_as_lodestar_2_1_drew_them(monkeypatch)
    for head_b, head_c in (("Task ID", "Planned"), ("UID", "Plan"), ("ID", "Target (T1)")):
        with pytest.raises(AssertionError):
            test_a_list_whose_start_column_is_headed_for_dates_is_2_1s_list_at_a_tie(
                head_b, head_c, monkeypatch
            )
        with pytest.raises(AssertionError):
            test_a_list_whose_start_column_is_headed_for_dates_is_2_1s_list_with_a_stray_word(
                head_b, head_c, monkeypatch
            )
    with pytest.raises(AssertionError):
        test_a_heading_the_layout_takes_for_a_date_in_column_d_says_dates_in_column_c_too()
    with pytest.raises(AssertionError):
        test_a_six_column_list_headed_for_dates_is_read_and_stored_at_2_1s_width()
    with pytest.raises(AssertionError):  # the list is DRAWN, with ids: no remedy to tell
        test_a_unique_id_sheet_whose_header_is_not_taken_for_one_is_told_what_it_must_read(
            "Unique ID", "Target", f"column C is headed “Target”, {_DATE_HEAD}"
        )
    monkeypatch.setattr(sys.modules[__name__], "_FUZZ_N", 1500)
    with pytest.raises(AssertionError):
        test_no_sheet_lodestar_2_1_drew_reads_as_nothing_on_six_thousand_random_sheets(monkeypatch)


def test_mutation_date_words_matched_inside_longer_words_cost_a_list_its_unique_ids(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """MUTATION: the six words matched anywhere in a heading. A Unique-ID list whose task column
    is headed "Explanation" reads as nothing, and the control is red by name."""
    loose = re.compile(op._DATE_HEAD_RE.pattern.replace("\\b", ""), re.IGNORECASE)
    assert loose.search("Explanation") and not op._DATE_HEAD_RE.search("Explanation")
    monkeypatch.setattr(op, "_DATE_HEAD_RE", loose)
    doc = _read(
        (("Swimlane Name", "Unique ID", "Explanation", "Start", "Finish", "Complete"), *KEEP)
    )
    assert doc.items == () and doc.uid_column == ""
    for head_c in ("Explanation", "Planning task", "Targeted milestone"):
        with pytest.raises(AssertionError):
            test_a_name_heading_that_only_holds_the_letters_of_a_date_word_keeps_the_unique_ids(
                head_c
            )


def test_mutation_an_upload_that_keeps_six_columns_whatever_the_header_says_is_caught(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """MUTATION: the upload's width decision answered "six" for every sheet. The list still
    READS as 2.1 read it — the reader decides the column for itself — but its sixth column is
    stored with it, which 2.1 never kept: the width guard is red by name."""
    monkeypatch.setattr(actions, "has_uid_column", lambda rows: True)
    head = ("Swimlane", "Task ID", "Planned", "Forecast", "Complete", "Notes")
    doc = _read((head, *((*row, f"note {k}") for k, row in enumerate(_TIE_ROWS))))
    assert [i.name for i in doc.items] == ["T-1", "T-4"] and doc.uid_column == ""
    assert max(len(cells) for _n, cells in doc.rows) == 6
    with pytest.raises(AssertionError):
        test_a_six_column_list_headed_for_dates_is_read_and_stored_at_2_1s_width()


def test_mutation_a_content_rule_pinned_on_a_sheet_headed_for_dates_has_no_teeth(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """MUTATION of the FIXTURE: "starts not yet decided" under its heading of 2026-12-01
    ("Planned"). The placeholder mutant of section 2 then reads the sheet RIGHT — the heading
    decides before the mutated rule is asked — so the twin built on that sheet would catch
    nothing; the guard names the sheet."""
    as_found = (
        ("Swimlane", "Activity ID", "Planned", "Forecast"),
        *DRAWN_BY_2_1["starts not yet decided"][1:],
    )
    monkeypatch.setitem(DRAWN_BY_2_1, "starts not yet decided", as_found)
    with pytest.raises(AssertionError, match="starts not yet decided"):
        test_the_sheets_that_pin_the_content_rules_are_not_decided_by_their_heading()
    with pytest.raises(AssertionError):  # the twin's own first assertion: its mutant is not felt
        test_mutation_a_rule_that_counts_a_placeholder_for_a_name_misreads_undecided_starts(
            monkeypatch
        )
