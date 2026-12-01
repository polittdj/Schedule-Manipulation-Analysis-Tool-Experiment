"""LODESTAR's template and its two examples carry the Unique-ID column (ADR-0545, LODESTAR 2.2).

The operator (2026-11-30): "add a column after A for the task's Unique ID" to the template. The
template is also the program's example list, and — against last month's version of the same rows
— its example pair; so all three are lists WITH the column now, the pair is matched by id, and
the same task carries the same id in both of its lists.

Red-first (2026-11-30): run with ``PYTHONPATH`` at the pristine tree f9b2a466's ``src`` — every
test below is red there (the five-column template: no id is read, nothing is paired by id).
"""

from __future__ import annotations

import datetime as dt

import pytest

from schedule_forensics.lodestar.server import LodestarState
from schedule_forensics.reports.onepager_compare import compare_onepager_docs
from schedule_forensics.reports.xlsx import render_xlsx
from schedule_forensics.reports.xlsx_read import read_xlsx
from schedule_forensics.web import lodestar_actions as la
from schedule_forensics.web import onepager as wop
from schedule_forensics.web import onepager_actions as actions

_CAP = 10 * 1024 * 1024
TODAY = dt.date(2027, 3, 1)


def test_the_template_is_the_six_columns_the_operator_asked_for() -> None:
    assert wop.TEMPLATE_HEADER == (
        "Swimlane Name",
        "Unique ID",
        "Task",
        "Start",
        "Finish",
        "Complete",
    )
    assert actions._TEMPLATE_HEAD == wop.TEMPLATE_HEADER  # the one header, both places
    assert all(len(row) == 6 for row in wop.TEMPLATE_ROWS)
    # the sample rows are the operator's own six (three swimlanes), each with a whole-number id
    assert [(r[0], r[2]) for r in wop.TEMPLATE_ROWS] == [
        ("Flight Manifests", "Boots 1"),
        ("Flight Manifests", "Boots 2"),
        ("Dallas", "Uncrewed Lander Campaign"),
        ("Dallas", "CDR"),
        ("Crew Life", "MET Testing"),
        ("Crew Life", "MET On-Dock"),
    ]
    assert [r[1] for r in wop.TEMPLATE_ROWS] == [101, 102, 103, 104, 105, 106]
    # the downloaded workbook, read back cell for cell
    (rows,) = read_xlsx(render_xlsx(wop.onepager_template())).values()
    assert rows[0] == list(wop.TEMPLATE_HEADER)
    assert rows[1] == ["Flight Manifests", "101", "Boots 1", "6/27/2027", "6/27/2027", ""]
    assert rows[5] == ["Crew Life", "105", "MET Testing", "12/1/2026", "4/30/2027", "Complete"]


def test_the_downloaded_template_dropped_back_reads_every_row_with_its_id() -> None:
    doc = actions.read_list(render_xlsx(wop.onepager_template()), "template.xlsx", max_bytes=_CAP)
    assert not isinstance(doc, str), doc
    assert [(i.uid, i.name) for i in doc.items] == [
        ("101", "Boots 1"),
        ("102", "Boots 2"),
        ("103", "Uncrewed Lander Campaign"),
        ("104", "CDR"),
        ("105", "MET Testing"),
        ("106", "MET On-Dock"),
    ]
    assert doc.problems == () and doc.notes == () and doc.completion_notes == ()
    assert (doc.uid_column, doc.status_column) == ("B", "F")
    assert [i.complete for i in doc.items] == [False, False, False, False, True, True]


def test_the_example_list_is_the_template_and_carries_its_ids() -> None:
    st = LodestarState()
    la.example_session(st, "timeline", max_bytes=_CAP)
    assert st.onepager is not None and st.onepager.source == la.EXAMPLE_LIST
    assert [i.uid for i in st.onepager.items] == ["101", "102", "103", "104", "105", "106"]
    assert st.onepager.uid_column == "B" and not st.onepager_is_error


def test_the_example_pair_is_matched_by_unique_id_and_tells_the_story_it_always_told() -> None:
    st = LodestarState()
    la.example_session(st, "compare", max_bytes=_CAP)
    prior, current = st.onepager_prior, st.onepager_current
    assert prior is not None and current is not None
    assert prior.uid_column == current.uid_column == "B"
    # the same task carries the same id in both lists
    assert {i.name: i.uid for i in prior.items if i.name != "Crew Readiness Review"} == {
        i.name: i.uid for i in current.items if i.name != "CDR"
    }
    doc = compare_onepager_docs(prior, current)
    assert doc.uid_pairs == 5 and doc.problems == () and doc.notes == ()
    assert [(r.status, r.name, r.uid) for r in doc.rows] == [
        ("slipped", "Boots 1", "101"),
        ("unchanged", "Boots 2", "102"),
        ("pulled in", "Uncrewed Lander Campaign", "103"),
        ("new", "CDR", "104"),
        ("slipped", "MET Testing", "105"),
        ("unchanged", "MET On-Dock", "106"),
        ("removed", "Crew Readiness Review", "107"),
    ]
    t = doc.totals
    assert (t.slipped, t.pulled_in, t.unchanged, t.new, t.removed) == (2, 1, 2, 1, 1)
    assert (t.renamed, t.rehomed) == (0, 0)  # the example renames nothing


def test_mutation_an_example_prior_without_ids_is_no_longer_matched_by_id(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """MUTATION: the prior example left as LODESTAR 2.1 shipped it (five columns under the new
    six-column header — its names would sit in the id column)."""
    old = tuple((r[0], *r[2:]) for r in la.EXAMPLE_PRIOR_ROWS)
    monkeypatch.setattr(la, "EXAMPLE_PRIOR_ROWS", old)
    st = LodestarState()
    la.example_session(st, "compare", max_bytes=_CAP)
    assert st.onepager_prior is not None and st.onepager_current is not None
    assert compare_onepager_docs(st.onepager_prior, st.onepager_current).uid_pairs == 0
    with pytest.raises(AssertionError):
        test_the_example_pair_is_matched_by_unique_id_and_tells_the_story_it_always_told()
