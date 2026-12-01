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

Red-first: every test here was run on 4b37d70c's ``src`` before the fix it pins (the stage note
S4a-fix-data holds the per-test record); the mutation twins restore the as-found rule in memory
and name what turns red.
"""

from __future__ import annotations

import datetime as dt
import io
import zipfile
from collections.abc import Sequence
from typing import Any

import pytest

import schedule_forensics.reports.onepager as op
import schedule_forensics.reports.onepager_compare as oc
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
        "finish +203 cal d (5/1/27 to 11/20/27); start +184 cal d (5/1/27 to 11/1/27)"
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
