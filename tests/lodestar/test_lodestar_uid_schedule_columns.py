"""Every table and Excel sheet that lists tasks ends with the task's Unique ID and its SCHEDULE
— the FILE it came from (LODESTAR 2.6, the operator's request of 2026-12-18).

The operator's answer 5 (``docs/STATE/lodestar-2.4-build/wip/notes/session20/
NEXT-BUILD-REQUEST.md``): the Unique ID and the schedule name go in the tables and the Excel
export, NOT in the bar labels. Lead default 4: "Schedule" is the FILE name, never the project
title inside the file (``web/lodestar_schedule.py``: G23 / G51).

* **Appended, never inserted.** The house rule (ADR-0545's comments): a column an older export
  had keeps its letter — so every header here is pinned as the OLD header, column for column,
  followed by the new columns.
* **Timeline** ("One-Pager items — <file>"): a list read with its Unique-ID column already has
  one (it stays where it was) and gains "Schedule"; a list without one gains an EMPTY "Unique ID"
  (it has no id to give) and "Schedule".
* **Compare** ("Compared items", "Change log"): a row belongs to TWO files, so it gains "Prior
  schedule" and "Current schedule" — each the file that side is in, empty where the row has no
  such side (a new row has no prior side, a removed one no current side) — for a pair of
  schedules too, whose tables carry no row column.
* **The DATA drawer** shows the same columns at the end of its tables.
* **Restore**: an export carrying the new columns still restores (the restore reads its own
  ``(restore)`` sheets, not these tables) — proved on the real export bytes.

Red-first (2026-12-19, against ``origin/main`` 4dc85376's ``src``, this file unchanged): every
header test fails BY VALUE (the old header has no "Schedule" / "Prior schedule" column), the row
tests on the missing cells, the drawer tests by value; the derived-schedule test fails on the
missing name ``SCHEDULE_HEADERS``. The restore test is red there only on its premise (the
export's "Compared items" sheet has no file columns yet); its restore half is the CONTROL that
the new columns break nothing the restore reads (it holds on both trees).
"""

from __future__ import annotations

import datetime as dt
import html
import re
from typing import Any

from schedule_forensics.lodestar.server import LodestarState
from schedule_forensics.reports import onepager as op
from schedule_forensics.reports import onepager_compare as oc
from schedule_forensics.reports.onepager import OnePagerDoc, OnePagerItem
from schedule_forensics.reports.session_payload import Restored
from schedule_forensics.reports.xlsx import render_xlsx
from schedule_forensics.reports.xlsx_read import read_xlsx
from schedule_forensics.web import lodestar_studio as studio
from schedule_forensics.web import onepager_actions as actions
from schedule_forensics.web.lodestar_history import History
from web.onepager_twin import twin_xlsx

TODAY = dt.date(2027, 5, 1)
HEAD6 = ("Swimlane Name", "Unique ID", "Task", "Start", "Finish", "Complete")
PRIOR6: tuple[tuple[object, ...], ...] = (
    HEAD6,
    ("Flight", 1, "Boots 1", "6/1/2027", "6/1/2027", ""),
    ("Flight", 2, "Boots 2", "3/28/2028", "3/28/2028", ""),
    ("Crew", 7, "Readiness", "2/1/2027", "2/1/2027", ""),
)
CURRENT6: tuple[tuple[object, ...], ...] = (
    HEAD6,
    ("Flight", 1, "Boots 1", "6/1/2027", "6/1/2027", ""),
    ("Flight", 2, "Boots 2", "5/15/2028", "5/15/2028", ""),
    ("Dallas", 4, "CDR", "9/25/2027", "9/25/2027", ""),
)

#: The tables' headers as LODESTAR 2.5.0 wrote them (``origin/main`` 4dc85376) — every column
#: here keeps its letter.
OLD_ITEMS_IDS = ("Swimlane", "Item", "Type", "Start", "Finish", "Source row", "Unique ID")
OLD_ITEMS_NO_IDS = ("Swimlane", "Item", "Type", "Start", "Finish", "Source row")
OLD_COMPARED = (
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
    "Unique ID",
    "Prior name",
    "Prior swimlane",
)
OLD_LOG = ("Unique ID", "Swimlane", "Item", "Status", "Change", "Prior row", "Current row")
FILES = ("Prior schedule", "Current schedule")


def _book(rows: tuple[tuple[object, ...], ...]) -> bytes:
    return twin_xlsx(rows, omit_blank=True)


def _pair() -> LodestarState:
    st = LodestarState()
    actions.load_compare(st, "prior", "prior.xlsx", _book(PRIOR6), max_bytes=10**7)
    actions.load_compare(st, "current", "current.xlsx", _book(CURRENT6), max_bytes=10**7)
    return st


def _list(rows: tuple[tuple[object, ...], ...]) -> LodestarState:
    st = LodestarState()
    actions.load_list(st, "list.xlsx", _book(rows), max_bytes=10**7)
    return st


def _table(ts: Any, title: str) -> Any:
    return next(t for t in ts.tables if t.title.startswith(title))


# ── the Excel export ──────────────────────────────────────────────────────────────────────────


def test_a_timeline_list_with_ids_keeps_its_id_column_and_ends_with_the_file() -> None:
    st = _list(CURRENT6)
    assert st.onepager is not None and st.onepager.uid_column
    items = _table(op.onepager_tableset(st.onepager), "One-Pager items")
    assert items.headers == (*OLD_ITEMS_IDS, "Schedule")
    assert [r[-1] for r in items.rows] == ["list.xlsx"] * 3
    assert [r[6] for r in items.rows] == ["1", "2", "4"]  # the id where it always was


def test_a_timeline_list_without_ids_gains_an_empty_id_column_and_the_file() -> None:
    st = _list(tuple((r[0], *r[2:]) for r in CURRENT6))
    assert st.onepager is not None and not st.onepager.uid_column
    items = _table(op.onepager_tableset(st.onepager), "One-Pager items")
    assert items.headers == (*OLD_ITEMS_NO_IDS, "Unique ID", "Schedule")
    assert [r[-2:] for r in items.rows] == [(None, "list.xlsx")] * 3


def test_the_compared_items_and_the_change_log_end_with_each_sides_file() -> None:
    st = _pair()
    doc = actions.onepager_compare_doc(st)
    assert doc is not None
    ts = oc.compare_tableset(doc)
    rows = _table(ts, "Compared items")
    assert rows.headers == (*OLD_COMPARED, *FILES)
    files = {r[1]: r[-2:] for r in rows.rows}
    assert files == {
        "Boots 1": ("prior.xlsx", "current.xlsx"),
        "Boots 2": ("prior.xlsx", "current.xlsx"),
        "CDR": (None, "current.xlsx"),  # new: no prior side
        "Readiness": ("prior.xlsx", None),  # removed: no current side
    }
    log = _table(ts, "Change log")
    assert log.headers == (*OLD_LOG, *FILES)
    assert {r[2]: r[-2:] for r in log.rows} == {
        "Boots 2": ("prior.xlsx", "current.xlsx"),
        "CDR": (None, "current.xlsx"),
        "Readiness": ("prior.xlsx", None),
    }


def test_an_empty_change_log_row_spans_the_new_columns_too() -> None:
    st = LodestarState()
    actions.load_compare(st, "prior", "prior.xlsx", _book(PRIOR6), max_bytes=10**7)
    actions.load_compare(st, "current", "current.xlsx", _book(PRIOR6), max_bytes=10**7)
    doc = actions.onepager_compare_doc(st)
    assert doc is not None
    log = _table(oc.compare_tableset(doc), "Change log")
    assert len(log.rows) == 1 and len(log.rows[0]) == len(log.headers) == len(OLD_LOG) + 2


def _derived(source: str, finish: dt.date) -> OnePagerDoc:
    # numbered from row 2, as ``web.lodestar_schedule.document`` numbers a schedule's tasks
    items = [
        OnePagerItem("Ops", "Build", dt.date(2027, 3, 1), finish, 2, uid="11"),
        OnePagerItem("Ops", "Review", dt.date(2027, 4, 1), dt.date(2027, 4, 1), 3, uid="12"),
    ]
    return OnePagerDoc(
        source, "", tuple(op.keyed(items)), (), (), uid_column="B", derived="schedule"
    )


def test_a_schedule_pair_names_each_sides_file_without_a_row_column() -> None:
    """A pair of SCHEDULES: its tables carry no row column (CONTRACT G34), and carry the two file
    columns, filled — followed, since LODESTAR 2.7 (item 2), by the two push columns that END a
    pair of schedules' tables: every older column keeps its letter."""
    prior = _derived("Oct.mpp", dt.date(2027, 3, 20))
    current = _derived("Nov.mpp", dt.date(2027, 3, 30))
    doc = oc.compare_onepager_docs(prior, current)
    rows = _table(oc.compare_tableset(doc), "Compared items")
    assert "Prior row" not in rows.headers and rows.headers[-4:-2] == oc.SCHEDULE_HEADERS == FILES
    assert rows.headers[-2:] == oc.PUSH_HEADERS == ("Pushed by (Unique ID)", "Why")
    assert rows.headers[:-2] == tuple(h for h in OLD_COMPARED if "row" not in h) + FILES
    assert [r[-4:-2] for r in rows.rows] == [("Oct.mpp", "Nov.mpp")] * 2


# ── the DATA drawer ───────────────────────────────────────────────────────────────────────────


def _text(fragment: str) -> str:
    return html.unescape(re.sub(r"<[^>]+>", "", fragment))


def _tables(st: LodestarState, page: str) -> dict[str, tuple[list[str], list[list[str]]]]:
    main = studio.studio_state(st, History(), page, TODAY, TODAY)["regions"]["main"]
    start = main.index("id=lsData")
    drawer = main[start : main.index("</table></div>", start) + len("</table></div>")]
    out = {}
    for table in re.findall(r"<table[^>]*>.*?</table>", drawer, re.S):
        caption = _text(re.search(r"<caption>(.*?)</caption>", table, re.S).group(1))  # type: ignore[union-attr]
        head = [_text(c) for c in re.findall(r"<th>(.*?)</th>", table)]
        body = table.split("<tbody>")[1]
        rows = [
            [_text(c) for c in re.findall(r"<td[^>]*>(.*?)</td>", row, re.S)]
            for row in re.findall(r"<tr>(.*?)</tr>", body, re.S)
        ]
        out[caption.split(" — ")[0]] = (head, rows)
    return out


def test_the_timeline_drawer_ends_with_the_file() -> None:
    head, rows = _tables(_list(CURRENT6), "timeline")["Parsed rows"]
    assert head[-1] == "Schedule" and head[:-1] == [
        "Swimlane",
        "Unique ID",
        "Item",
        "Type",
        "Start",
        "Finish",
        "Complete",
        "Row",
    ]
    assert [r[-1] for r in rows] == ["list.xlsx"] * 3


def test_the_compare_drawer_ends_each_table_with_each_sides_file() -> None:
    tables = _tables(_pair(), "compare")
    head, rows = tables["Compared rows"]
    assert head[-2:] == list(FILES) and head[:-2] == [
        "Swimlane",
        "Item",
        "Status",
        "Prior start",
        "Prior finish",
        "Current start",
        "Current finish",
        "Start Δ",
        "Finish Δ",
        "Prior row",
        "Current row",
        "Prior done",
        "Current done",
        "Unique ID",
        "Prior name",
        "Prior swimlane",
    ]
    assert {r[1]: r[-2:] for r in rows}["CDR"] == ["—", "current.xlsx"]
    assert {r[1]: r[-2:] for r in rows}["Readiness"] == ["prior.xlsx", "—"]
    head, rows = tables["Change log"]
    assert head == [*OLD_LOG, *FILES]
    assert {r[2]: r[-2:] for r in rows} == {
        "Boots 2": ["prior.xlsx", "current.xlsx"],
        "CDR": ["—", "current.xlsx"],
        "Readiness": ["prior.xlsx", "—"],
    }


# ── restore ───────────────────────────────────────────────────────────────────────────────────


def test_an_export_with_the_new_columns_still_restores() -> None:
    """CONTROL: the real Compare export's bytes — the new columns in its sheets — restore into a
    fresh session, the two lists as they were."""
    st = _pair()
    ts = actions.compare_workbook(st, TODAY)
    assert not isinstance(ts, str)
    data = render_xlsx(ts)
    sheets = read_xlsx(data)
    compared = next(rows for name, rows in sheets.items() if name.startswith("Compared items"))
    assert compared[0][-2:] == list(FILES)
    back = LodestarState()
    got = actions.restore_export(back, "compare", "export.xlsx", data, max_bytes=10**7)
    assert isinstance(got, Restored), got
    assert back.onepager_prior == st.onepager_prior
    assert back.onepager_current == st.onepager_current
