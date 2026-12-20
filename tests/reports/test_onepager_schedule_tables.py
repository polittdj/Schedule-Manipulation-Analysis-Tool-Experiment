"""LODESTAR 2.5, sub-stage B6: the tables of a schedule document (CONTRACT G34, G38, G39, G40).

The operator's rulings 2, 3, 8 and 11 put a schedule's data into the TABLES — the two shared
tablesets the Excel export writes (``onepager_tableset``, ``compare_tableset``) and LODESTAR's DATA
drawer — and nothing else of the schedule with it:

* driving slack, in three columns after the existing Compare ones — the prior's, the current's and
  the change, each "(working days)" — whenever a target is set, whether or not "show driving slack"
  is on, and none with no target. Values AS SHOWN (two decimals, half up, never ``-0.00``), the
  change the difference of the two SHOWN values; plain floats in Excel and an EMPTY cell where a
  value is missing; in the drawer an em dash, and the change always signed (``+``, U+2212,
  ``+0.00``). Missing across two day lengths, with a note naming both;
* each selected field, in the order the CURRENT slot selects them: a "Prior <label>" /
  "Current <label>" pair per field, the prior's value only where the prior selects the same field
  KEY; one "<label>" column per field on a Timeline; where a task holds no value, an EMPTY cell in
  Excel and an em dash in the drawer;
* no row column for a schedule (it has no sheet the operator saw), the Unique ID kept; an Excel
  list keeps every column it had;
* a complete column answers from the stored percent, as the slide's check does.

The oracles are independent of the code under test: stage A's replica (``SlackTable.days``) read
here for every slack cell of the committed SSI pair, the change subtracted HERE from two replica
values; hand-built MSPDI files whose slack is worked out by hand in each builder's docstring; the
headers typed out in this module. Every test was seen RED on the tree before this sub-stage (or
under the mutant its docstring names, run in a scratch copy of ``src``).
"""

from __future__ import annotations

import datetime as dt
import gzip
import html
import io
import json
import math
import re
import zipfile
from dataclasses import replace
from decimal import Decimal
from functools import cache
from pathlib import Path
from typing import Any

from schedule_forensics.lodestar.server import LodestarState
from schedule_forensics.reports import onepager as op
from schedule_forensics.reports import onepager_compare as oc
from schedule_forensics.reports import schedule_read as sr
from schedule_forensics.reports import schedule_slack as ss
from schedule_forensics.reports.tableset import Table, TableSet
from schedule_forensics.reports.xlsx import render_xlsx
from schedule_forensics.web import lodestar_schedule as ls
from schedule_forensics.web import lodestar_studio as studio
from schedule_forensics.web import onepager_actions as act
from schedule_forensics.web.lodestar_history import History
from web.onepager_twin import twin_xlsx

FIXTURES = Path(__file__).resolve().parents[1] / "fixtures"
SSI_PAIR = (
    "golden/ssi_uid152/Large_Test_File.mspdi.xml.gz",
    "golden/ssi_uid152_leveled/Large_Test_File_Leveled.mspdi.xml.gz",
)
TODAY = dt.date(2026, 3, 1)
MINUS = "\u2212"
DASH = "—"

# --- the headers, typed here (never read from the module under test) ---------------------------

SLACK = (
    "Prior driving slack (working days)",
    "Current driving slack (working days)",
    "Driving slack change (working days)",
)
#: The Compare tableset's "Compared items" columns as LODESTAR 2.4.0 writes them.
COMPARED = (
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
LOG = ("Unique ID", "Swimlane", "Item", "Status", "Change", "Prior row", "Current row")
TIMELINE = ("Swimlane", "Item", "Type", "Start", "Finish", "Source row", "Unique ID")
#: LODESTAR's DATA drawer, the same columns (a list with Unique IDs).
DRAWER_COMPARED = (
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
)
DRAWER_TIMELINE = ("Swimlane", "Unique ID", "Item", "Type", "Start", "Finish", "Complete", "Row")


#: LODESTAR 2.6 (the operator's request of 2026-12-18): every table that lists tasks ENDS with
#: the file each task came from — appended after every column above, so none of them moves
FILES = ("Prior schedule", "Current schedule")
#: LODESTAR 2.7 (item 2): a pair of SCHEDULES' compared tables END with these, after FILES
#: (a pair with a list in it has none) — appended, so every older column keeps its letter
PUSH = ("Pushed by (Unique ID)", "Why")
FILE = ("Schedule",)


def _without(head: tuple[str, ...], *gone: str) -> tuple[str, ...]:
    return tuple(h for h in head if h not in gone)


ROWS = ("Prior row", "Current row")

# --- hand-built schedules (2026-03-02 is a Monday) ----------------------------------------------

NS = 'xmlns="http://schemas.microsoft.com/project"'
TEXT1, TEXT2, TEXT3, TEXT4, FLAG1 = 188743731, 188743734, 188743737, 188743740, 188743752
LANE, PHASE, STAGE, OWNER, FLAG = (f"ext:{n}" for n in (TEXT1, TEXT2, TEXT3, TEXT4, FLAG1))
#: The label both PHASE and STAGE carry: the file defines two fields under one name (crafted, so
#: that only the field KEY can tell the two apart).
SAME_LABEL = "Phase (Text2)"
#: Text the file holds that may never leave: an UNSELECTED field's value (G7) and the name of a
#: flagged task ``select()`` leaves out (G35).
UNSELECTED = "SENTINEL-UNSELECTED-FIELD-VALUE"
LEFT_OUT = "SENTINEL-LEFT-OUT-TASK-NAME"
EIGHT = (("08:00:00", "12:00:00"), ("13:00:00", "17:00:00"))  # 480 minutes a day
TEN = (("07:00:00", "12:00:00"), ("13:00:00", "18:00:00"))  # 600 minutes a day


def _calendar(blocks: tuple[tuple[str, str], ...]) -> str:
    day = "".join(
        f"<WorkingTime><FromTime>{a}</FromTime><ToTime>{b}</ToTime></WorkingTime>"
        for a, b in blocks
    )
    week = "".join(
        f"<WeekDay><DayType>{d}</DayType><DayWorking>{int(2 <= d <= 6)}</DayWorking>"
        + (f"<WorkingTimes>{day}</WorkingTimes>" if 2 <= d <= 6 else "")
        + "</WeekDay>"
        for d in range(1, 8)
    )
    return f"<Calendar><UID>1</UID><Name>Standard</Name><WeekDays>{week}</WeekDays></Calendar>"


def _defs(*fields: tuple[int, str, str]) -> str:
    """The file's field definitions, one ``(field ID, field name, alias)`` each."""
    return "".join(
        f"<ExtendedAttribute><FieldID>{fid}</FieldID><FieldName>{raw}</FieldName>"
        f"<Alias>{alias}</Alias></ExtendedAttribute>"
        for fid, raw, alias in fields
    )


_DEFS = _defs(
    (TEXT1, "Text1", "Swimlane"),
    (TEXT2, "Text2", "Phase"),
    (TEXT3, "Text2", "Phase"),  # the crafted twin: another field, the same name
    (TEXT4, "Text4", "Owner"),
    (FLAG1, "Flag1", "One Pager"),
)
#: The same five fields with Text3 under a name of its own: where a test pins the ORDER of the
#: extras' columns, the headers themselves must tell the two fields apart.
APART = _defs(
    (TEXT1, "Text1", "Swimlane"),
    (TEXT2, "Text2", "Phase"),
    (TEXT3, "Text3", "Stage"),
    (TEXT4, "Text4", "Owner"),
    (FLAG1, "Flag1", "One Pager"),
)
PHASE_LABEL, STAGE_LABEL = "Phase (Text2)", "Stage (Text3)"


def _ext(field_id: int, stored: str) -> str:
    return (
        f"<ExtendedAttribute><FieldID>{field_id}</FieldID><Value>{stored}</Value>"
        "</ExtendedAttribute>"
    )


def _at(day: int, time: str = "08:00:00") -> str:
    return f"2026-03-{day:02d}T{time}"


def _task(
    uid: int,
    day: int,
    *,
    last: int | None = None,
    after: int | None = None,
    start: str = "08:00:00",
    finish: str = "17:00:00",
    percent: float | None = None,
    name: str | None = None,
    lane: str = "Lane A",
    tag: str = "",
    stores: tuple[int, ...] = (TEXT2, TEXT3),
) -> str:
    """One flagged task in ``lane`` from ``day`` to ``last`` (the same day by default), Finish-to-
    Start after ``after``; its Phase / Stage values ``P<uid><tag>`` / ``S<uid><tag>`` — of the
    fields in ``stores``, both by default: a task stores NO value for any other — and an
    UNSELECTED Owner value on every task."""
    parts = [
        f"<UID>{uid}</UID><Name>{f'Activity {uid}' if name is None else name}</Name>",
        f"<Start>{_at(day, start)}</Start><Finish>{_at(last or day, finish)}</Finish>",
    ]
    if percent is not None:
        parts.append(f"<PercentComplete>{percent}</PercentComplete>")
    if lane:
        parts.append(_ext(TEXT1, lane))
    parts.append(_ext(FLAG1, "1"))
    values = {TEXT2: f"P{uid}{tag}", TEXT3: f"S{uid}{tag}"}
    parts += [_ext(field, values[field]) for field in stores]
    parts.append(_ext(TEXT4, UNSELECTED))
    if after is not None:
        parts.append(
            f"<PredecessorLink><PredecessorUID>{after}</PredecessorUID><Type>1</Type>"
            "<LinkLag>0</LinkLag><LagFormat>7</LagFormat></PredecessorLink>"
        )
    return f"<Task>{''.join(parts)}</Task>"


def _mspdi(tasks: str, blocks: tuple[tuple[str, str], ...] = EIGHT, defs: str = _DEFS) -> bytes:
    return (
        f'<?xml version="1.0" encoding="UTF-8"?><Project {NS}><StartDate>{_at(2)}</StartDate>'
        f"<CalendarUID>1</CalendarUID><ExtendedAttributes>{defs}</ExtendedAttributes>"
        f"<Calendars>{_calendar(blocks)}</Calendars><Tasks>{tasks}</Tasks></Project>"
    ).encode()


def _doc(data: bytes, extras: tuple[str, ...] = (), source: str = "plan.xml") -> op.OnePagerDoc:
    mapping = sr.FieldMapping(lane=LANE, include=FLAG, extras=extras)
    return ls.document(sr.read_mspdi(data, source), mapping, source=source, digest=ls.digest(data))


def _pair(
    prior: bytes,
    current: bytes,
    target: int | None,
    *,
    show: bool = False,
    prior_extras: tuple[str, ...] = (),
    current_extras: tuple[str, ...] = (),
) -> tuple[op.OnePagerDoc, op.OnePagerDoc]:
    p = ls.adopt(_doc(prior, prior_extras, "prior.xml"), None)
    c = ls.adopt(_doc(current, current_extras, "current.xml"), p)
    pp, cc = ls.retarget(p, c, target)
    assert pp is not None and cc is not None
    pp, cc = ls.switch(pp, cc, show=show, change=show)
    assert pp is not None and cc is not None
    return pp, cc


def _chain_tasks(
    second: int = 3, *, target_day: int = 6, last_finish: str = "17:00:00", tag: str = ""
) -> str:
    """1 → 2 → 3 → 4, Finish-to-Start, 4 the target: 1 on Monday, 2 on ``second``, 3 on Thursday,
    4 on ``target_day`` (Friday). By hand, with 2 on Tuesday: 4 and 3 slip nothing, 2 a day
    (Wednesday is free), 1 a day (through 2). With 2 on Wednesday: 2 nothing, 1 a day (Tuesday is
    free). With 4 on the next Monday every slack grows by a day (Friday is free). 1 is 100 %
    complete, 2 half, 3 not started, 4 stores none; ``last_finish`` moves 3's finish
    (``"16:58:00"``: it may slip 2 minutes). ``tag`` marks the file's Phase / Stage values."""
    return (
        _task(1, 2, percent=100, tag=tag)
        + _task(2, second, after=1, percent=50, tag=tag)
        + _task(3, 5, after=2, percent=0, finish=last_finish, tag=tag)
        + _task(4, target_day, after=3, tag=tag)
    )


def _chain(
    second: int = 3, *, target_day: int = 6, last_finish: str = "17:00:00", tag: str = ""
) -> bytes:
    return _mspdi(_chain_tasks(second, target_day=target_day, last_finish=last_finish, tag=tag))


def _excel(rows: tuple[tuple[object, ...], ...]) -> op.OnePagerDoc:
    doc = act.read_list(twin_xlsx(rows), "list.xlsx", max_bytes=1 << 24)
    assert not isinstance(doc, str), doc
    return doc


HEAD6 = ("Swimlane Name", "Unique ID", "Task", "Start", "Finish", "Complete")
EXCEL_ROWS: tuple[tuple[object, ...], ...] = (
    HEAD6,
    ("Lane A", "1", "Activity 1", "2026-03-02", "2026-03-02", ""),
    ("Lane A", "2", "Activity 2", "2026-03-03", "2026-03-03", ""),
)

# --- reading what the tables say ---------------------------------------------------------------


def _first(ts: TableSet) -> Table:
    return ts.tables[0]


def _table(ts: TableSet, head: str) -> Table:
    (found,) = [t for t in ts.tables if t.title.split(" — ")[0] == head]
    return found


def _by_uid(table: Table) -> dict[str, dict[str, Any]]:
    col = table.headers.index("Unique ID")
    return {str(r[col]): dict(zip(table.headers, r, strict=True)) for r in table.rows}


def _column(index: int) -> str:
    """A sheet's letters for the 0-based column ``index`` (A … Z, AA, …)."""
    letters = ""
    index += 1
    while index:
        index, rem = divmod(index - 1, 26)
        letters = chr(ord("A") + rem) + letters
    return letters


def _sheet_cells(ts: TableSet, heads: tuple[str, ...]) -> dict[str, tuple[str | None, ...]]:
    """What the sheet ``render_xlsx`` writes for ``ts``'s first table holds under ``heads``, by
    Unique ID: each cell's text (``""`` for an empty one), or ``None`` where the sheet holds NO
    cell — no ``<c>`` element — at all."""
    table = _first(ts)
    with zipfile.ZipFile(io.BytesIO(render_xlsx(ts))) as z:
        sheet = z.read("xl/worksheets/sheet1.xml").decode()
    # every <c> element, self-closing or not; then the content of each that has one
    cells = dict.fromkeys(re.findall(r'<c r="([A-Z]+[0-9]+)"', sheet), "")
    cells.update(re.findall(r'<c r="([A-Z]+[0-9]+)"[^>/]*>(.*?)</c>', sheet, re.S))
    uid = table.headers.index("Unique ID")
    out: dict[str, tuple[str | None, ...]] = {}
    for at, row in enumerate(table.rows, start=2):
        held = [cells.get(f"{_column(table.headers.index(h))}{at}") for h in heads]
        out[str(row[uid])] = tuple(None if cell is None else _text(cell) for cell in held)
    return out


def _compare(prior: op.OnePagerDoc, current: op.OnePagerDoc) -> TableSet:
    return oc.compare_tableset(oc.compare_onepager_docs(prior, current))


def _text(fragment: str) -> str:
    return html.unescape(re.sub(r"<[^>]+>", "", fragment))


def _drawer(st: LodestarState, page: str) -> dict[str, tuple[str, list[str], list[list[str]]]]:
    """Every table of LODESTAR's DATA drawer, by its caption's first words: ``(caption, head,
    rows)``."""
    main = studio.studio_state(st, History(), page, TODAY, TODAY)["regions"]["main"]
    start = main.index("id=lsData")
    drawer = main[start : main.index("</table></div>", start) + len("</table></div>")]
    out = {}
    for table in re.findall(r"<table[^>]*>.*?</table>", drawer, re.S):
        found = re.search(r"<caption>(.*?)</caption>", table, re.S)
        assert found is not None
        caption = _text(found.group(1))
        head = [_text(c) for c in re.findall(r"<th>(.*?)</th>", table)]
        body = table.split("<tbody>")[1]
        rows = [
            [_text(c) for c in re.findall(r"<td[^>]*>(.*?)</td>", row, re.S)]
            for row in re.findall(r"<tr>(.*?)</tr>", body, re.S)
        ]
        out[caption.split(" — ")[0]] = (caption, head, rows)
    return out


def _compare_drawer(prior: op.OnePagerDoc, current: op.OnePagerDoc) -> Any:
    st = LodestarState()
    st.onepager_prior, st.onepager_current = prior, current
    return _drawer(st, "compare")


def _timeline_drawer(doc: op.OnePagerDoc) -> Any:
    st = LodestarState()
    st.onepager = doc
    return _drawer(st, "timeline")


def _drawn_by_uid(head: list[str], rows: list[list[str]]) -> dict[str, dict[str, str]]:
    col = head.index("Unique ID")
    return {r[col]: dict(zip(head, r, strict=True)) for r in rows}


def _shown(value: Decimal | None) -> Decimal | None:
    """A replica value as the program must show it: a zero is ``0.00`` (G40)."""
    return None if value is None else (Decimal("0.00") if value == 0 else value)


def _float(value: Decimal | None) -> float | None:
    return None if value is None else float(value)


@cache
def _ssi() -> tuple[op.OnePagerDoc, op.OnePagerDoc, ss.SlackTable, ss.SlackTable]:
    mapping = sr.FieldMapping(lane="std:WBS", include="std:Active")
    read = [sr.read_mspdi(gzip.decompress((FIXTURES / rel).read_bytes()), rel) for rel in SSI_PAIR]
    docs = [
        ls.adopt(ls.document(s, mapping, source=Path(rel).name, digest="d"), None)
        for s, rel in zip(read, SSI_PAIR, strict=True)
    ]
    prior, current = ls.retarget(docs[0], docs[1], 152)
    assert prior is not None and current is not None
    return prior, current, ss.driving_slack(read[0], 152), ss.driving_slack(read[1], 152)


# --- the three slack columns -------------------------------------------------------------------


def test_the_three_slack_columns_follow_the_existing_ones_and_name_their_unit() -> None:
    """A Compare pair of schedules with a target: the Excel tableset's compared items and the
    DATA drawer's compared rows carry the three slack columns, in G34's order and words, right
    after the existing columns (a schedule's row columns dropped) and before the extras' pairs —
    on a hand-built pair, through the export action, and on the committed SSI pair.

    Seen red: on the tree before this sub-stage no table has a slack column."""
    prior, current = _pair(_chain(3), _chain(4), 4, current_extras=(PHASE,))
    pair = ("Prior " + SAME_LABEL, "Current " + SAME_LABEL)
    want = (*_without(COMPARED, *ROWS), *SLACK, *pair, *FILES, *PUSH)
    assert _first(_compare(prior, current)).headers == want
    st = LodestarState()
    st.onepager_prior, st.onepager_current = prior, current
    book = act.compare_workbook(st, TODAY, TODAY, "LODESTAR")
    assert not isinstance(book, str), book
    assert _first(book).headers == want
    _caption, head, _rows = _compare_drawer(prior, current)["Compared tasks"]
    assert tuple(head) == (*_without(DRAWER_COMPARED, *ROWS), *SLACK, *pair, *FILES, *PUSH)
    ssi_prior, ssi_current, _p, _c = _ssi()
    assert _first(_compare(ssi_prior, ssi_current)).headers == (
        *_without(COMPARED, *ROWS),
        *SLACK,
        *FILES,
        *PUSH,
    )


def test_on_the_ssi_pair_each_slack_cell_is_the_replicas_and_each_change_its_difference() -> None:
    """Law 2 on the committed SSI pair (every task drawn but the project summary, Unique ID 0,
    which ``select()`` leaves out — ruling 13; target 152): each slack cell of the Excel tableset
    is stage A's ``SlackTable.days`` for its row's Unique ID, as a float (a zero ``0.0``, never
    ``-0.0``), and each change cell the difference of the two replica values — subtracted HERE —
    so prior + change = current; the DATA drawer shows the same figures to two decimals, and on
    every row its prior plus its change IS its current, as written.

    Seen red: on the tree before this sub-stage there is no slack cell to read (KeyError). Its
    count was 2126 rows before stage G51 left task 0 out: that tree is red here."""
    prior, current, before, after = _ssi()
    table = _first(_compare(prior, current))
    valued = changed = 0
    for uid, cells in _by_uid(table).items():
        assert cells["Prior start"] is not None and cells["Current start"] is not None, uid
        was, now = _shown(before.days(int(uid))), _shown(after.days(int(uid)))
        assert cells[SLACK[0]] == _float(was) and cells[SLACK[1]] == _float(now), uid
        want = None if was is None or now is None else now - was
        assert cells[SLACK[2]] == _float(want), uid
        for cell in cells.values():
            if isinstance(cell, float) and cell == 0:
                assert math.copysign(1.0, cell) > 0, uid
        valued += now is not None
        changed += want is not None and want != 0
    assert (len(table.rows), valued, changed) == (2125, 783, 731)
    assert "0" not in _by_uid(table)  # the project summary (ruling 13): no compared row
    _caption, head, rows = _compare_drawer(prior, current)["Compared tasks"]
    seen = 0
    for uid, cells in _drawn_by_uid(head, rows).items():
        was_text, now_text, change_text = (cells[h] for h in SLACK)
        now = _shown(after.days(int(uid)))
        if now is None:
            assert (was_text, now_text, change_text) == (DASH, DASH, DASH), uid
            continue
        assert now_text == f"{now:.2f}" and "-" not in change_text, uid
        signed = Decimal(change_text.replace(MINUS, "-"))
        assert change_text[0] in "+" + MINUS and Decimal(was_text) + signed == now, uid
        seen += 1
    assert seen == 783


def test_the_comparison_as_plain_data_dumps_whole_with_each_slack_a_float() -> None:
    """``compare_json`` — the comparison as plain data (dates ISO) — stays plain data with a
    target set: ``json.dumps`` takes it whole, each slack a float as its Excel cell holds it (a
    zero ``0.0``, never ``-0.0``) and a missing one ``None``. On the SSI pair each is stage A's
    replica value and each change the difference of two, subtracted HERE (Law 2); on a hand-built
    pair with a field selected each is the value worked out by hand; an Excel pair's are ``None``.

    Seen red: on the tree before this sub-stage (no slack key: KeyError); and on this
    sub-stage's first cut, which left each row's ``Decimal`` in it (``TypeError``)."""
    prior, current, before, after = _ssi()
    whole = json.dumps(oc.compare_json(oc.compare_onepager_docs(prior, current)))
    rows = json.loads(whole)["rows"]
    # every task but the project summary, Unique ID 0 (ruling 13: 2126 before stage G51)
    assert len(rows) == 2125 and "0" not in {row["uid"] for row in rows}
    for row in rows:
        uid = int(row["uid"])
        was, now = _shown(before.days(uid)), _shown(after.days(uid))
        want = None if was is None or now is None else now - was
        got = (row["prior_slack_days"], row["current_slack_days"], row["slack_change_days"])
        assert got == (_float(was), _float(now), _float(want)), uid
        assert all(math.copysign(1.0, v) > 0 for v in got if v == 0), uid
    # by hand (_chain): 2 Tuesday -> Wednesday: 2 slips 1.00 -> 0.00, 1 stays 1.00, 3 and 4 0.00
    p, c = _pair(
        _chain(3, tag="a"), _chain(4, tag="b"), 4, prior_extras=(PHASE,), current_extras=(PHASE,)
    )
    data = json.loads(json.dumps(oc.compare_json(oc.compare_onepager_docs(p, c))))
    by_uid = {r["uid"]: r for r in data["rows"]}
    assert {
        u: (r["prior_slack_days"], r["current_slack_days"], r["slack_change_days"])
        for u, r in by_uid.items()
    } == {
        "1": (1.0, 1.0, 0.0),
        "2": (1.0, 0.0, -1.0),
        "3": (0.0, 0.0, 0.0),
        "4": (0.0, 0.0, 0.0),
    }
    assert (by_uid["2"]["prior_extras"], by_uid["2"]["current_extras"]) == (
        [[PHASE, "P2a"]],
        [[PHASE, "P2b"]],
    )
    excel = oc.compare_onepager_docs(_excel(EXCEL_ROWS), _excel(EXCEL_ROWS))
    plain = json.loads(json.dumps(oc.compare_json(excel)))
    assert [
        (r["prior_slack_days"], r["current_slack_days"], r["slack_change_days"])
        for r in plain["rows"]
    ] == [(None, None, None)] * 2


def test_they_are_filled_with_the_switch_off_and_absent_with_no_target() -> None:
    """G38: with a target set the columns are there and FILLED whether "show driving slack" is
    on or off — the switch governs the painting alone — and the cells do not move with it. G39:
    with no target there is no slack column in any table. In a pair of one schedule and one Excel
    list — the schedule in either slot — the schedule's own column is filled and the other side's
    and the change are missing.

    Seen red: on the tree before this sub-stage (no column at all); under the mutant that shows
    the columns only while the switch is on; and under one that reads the state from the CURRENT
    slot alone."""
    off = _pair(_chain(3), _chain(4), 4, show=False)
    on = _pair(_chain(3), _chain(4), 4, show=True)
    assert off[1].slack is not None and not off[1].slack.show_slack
    assert on[1].slack is not None and on[1].slack.show_slack
    table = _first(_compare(*off))
    assert table.headers[-7:-4] == SLACK and table.headers[-4:] == (*FILES, *PUSH)
    cells = _by_uid(table)
    # by hand (_chain): 2 Tuesday -> Wednesday: 2 slips 1.00 -> 0.00, 1 stays 1.00, 3 and 4 0.00
    assert {u: (c[SLACK[0]], c[SLACK[1]], c[SLACK[2]]) for u, c in cells.items()} == {
        "1": (1.0, 1.0, 0.0),
        "2": (1.0, 0.0, -1.0),
        "3": (0.0, 0.0, 0.0),
        "4": (0.0, 0.0, 0.0),
    }
    assert _first(_compare(*on)) == table
    _caption, head, rows = _compare_drawer(*off)["Compared tasks"]
    drawn = _drawn_by_uid(head, rows)
    assert (drawn["2"][SLACK[0]], drawn["2"][SLACK[1]], drawn["2"][SLACK[2]]) == (
        "1.00",
        "0.00",
        f"{MINUS}1.00",
    )
    # no target: no column anywhere
    none = _pair(_chain(3), _chain(4), None)
    assert none[0].slack is not None and none[0].slack.target is None
    tables = _compare(*none)
    assert _first(tables).headers == (*_without(COMPARED, *ROWS), *FILES, *PUSH)
    assert not [h for t in tables.tables for h in t.headers if "slack" in h.lower()]
    _caption, head, _rows = _compare_drawer(*none)["Compared tasks"]
    assert tuple(head) == (*_without(DRAWER_COMPARED, *ROWS), *FILES, *PUSH)
    # a mixed pair: the schedule keeps the state (G39), its side filled, the other side missing
    mixed = _first(_compare(_excel(EXCEL_ROWS), off[1]))
    assert mixed.headers[-5:-2] == SLACK and mixed.headers[-2:] == FILES
    got = {u: (c[SLACK[0]], c[SLACK[1]], c[SLACK[2]]) for u, c in _by_uid(mixed).items()}
    assert got == {
        "1": (None, 1.0, None),
        "2": (None, 0.0, None),
        "3": (None, 0.0, None),
        "4": (None, 0.0, None),
    }
    # ... and the other way round: the schedule in the PRIOR slot (its 3 and 4 the list lacks:
    # REMOVED rows, their prior value shown)
    mixed = _first(_compare(off[0], _excel(EXCEL_ROWS)))
    assert mixed.headers[-5:-2] == SLACK and mixed.headers[-2:] == FILES
    got = {u: (c[SLACK[0]], c[SLACK[1]], c[SLACK[2]]) for u, c in _by_uid(mixed).items()}
    assert got == {
        "1": (1.0, None, None),
        "2": (1.0, None, None),
        "3": (0.0, None, None),
        "4": (0.0, None, None),
    }


def test_excel_holds_floats_and_an_empty_cell_and_the_drawer_a_sign_and_a_dash() -> None:
    """Excel: each slack cell a plain number under the workbook's one body style (General: no
    number format, ``1.0`` shows "1"), a negative with its minus, a zero ``0.0``, and a MISSING
    value no cell at all — never an empty text cell. The drawer: two decimals, an em dash where a
    value is missing, the change always signed — ``+``, U+2212 (never the ASCII hyphen), ``+0.00``
    when there is none. A slack that rounds to zero from BELOW (the replica's ``-0.00``) is
    ``0.0`` / ``0.00`` / ``+0.00`` (G40). ``format_signed_days`` writes the slide's form beside
    ``format_days``, whose own output is unchanged.

    Seen red: on the tree before this sub-stage; under a number format added to the slack cells
    (``s`` differs from the row's text cells), an ASCII minus in the drawer, a missing value
    written as an empty string, or the zero left unnormalised (at the item AND at the cell)."""
    # by hand: the prior is _chain (1 and 2 a day, 3 and 4 nothing). In the current 2 is on
    # Wednesday and 3 finishes on Friday, a day after 4 starts: 3 and 2 slip -1 day, 1 nothing
    # (Tuesday is free, then -1); 5 is linked to nothing, off the trace
    current = _mspdi(
        _task(1, 2, percent=100)
        + _task(2, 4, after=1)
        + _task(3, 5, last=6, after=2)
        + _task(4, 6, after=3)
        + _task(5, 2, lane="Lane B")
    )
    prior = _mspdi(
        _task(1, 2, percent=100)
        + _task(2, 3, after=1)
        + _task(3, 5, after=2)
        + _task(4, 6, after=3)
        + _task(5, 2, lane="Lane B")
    )
    p, c = _pair(prior, current, 4)
    ts = _compare(p, c)
    table = _first(ts)
    cells = _by_uid(table)
    assert {u: tuple(v[h] for h in SLACK) for u, v in cells.items()} == {
        "1": (1.0, 0.0, -1.0),
        "2": (1.0, -1.0, -2.0),
        "3": (0.0, -1.0, -1.0),
        "4": (0.0, 0.0, 0.0),
        "5": (None, None, None),
    }
    book = zipfile.ZipFile(io.BytesIO(render_xlsx(ts)))
    assert "numFmt" not in book.read("xl/styles.xml").decode()
    sheet = book.read("xl/worksheets/sheet1.xml").decode()
    letters = {h: chr(ord("A") + i) for i, h in enumerate(table.headers)}
    uid_col = table.headers.index("Unique ID")
    for at, row in enumerate(table.rows, start=2):
        lane = re.search(rf'<c r="A{at}" s="(\d+)" t="inlineStr">', sheet)
        assert lane is not None
        for head in SLACK:
            got = re.search(rf'<c r="{letters[head]}{at}"[^>]*>.*?</c>', sheet)
            value = row[table.headers.index(head)]
            if value is None:
                assert got is None, (row[uid_col], head)
                continue
            assert got is not None
            assert got.group(0) == (
                f'<c r="{letters[head]}{at}" s="{lane.group(1)}"><v>{value!r}</v></c>'
            ), (row[uid_col], head)
            assert "<v>-0.0</v>" not in got.group(0)
    _caption, head, rows = _compare_drawer(p, c)["Compared tasks"]
    drawn = {u: tuple(v[h] for h in SLACK) for u, v in _drawn_by_uid(head, rows).items()}
    assert drawn == {
        "1": ("1.00", "0.00", f"{MINUS}1.00"),
        "2": ("1.00", f"{MINUS}1.00", f"{MINUS}2.00"),
        "3": ("0.00", f"{MINUS}1.00", f"{MINUS}1.00"),
        "4": ("0.00", "0.00", "+0.00"),
        "5": (DASH, DASH, DASH),
    }
    # -1 working minute (1 finishes at 08:01 on the Friday 2 starts at 08:00): the replica's
    # days() answers -0.00 — every table writes a zero
    nudge = _mspdi(_task(1, 2, last=6, finish="08:01:00") + _task(2, 6, after=1))
    below = ss.driving_slack(sr.read_mspdi(nudge, "nudge.xml"), 2).days(1)
    assert below is not None and below == 0 and below.is_signed()
    zp, zc = _pair(nudge, nudge, 2)
    zts = _compare(zp, zc)
    zero = _by_uid(_first(zts))["1"]
    assert all(zero[h] == 0 and math.copysign(1.0, zero[h]) > 0 for h in SLACK), zero
    with zipfile.ZipFile(io.BytesIO(render_xlsx(zts))) as z:
        assert "<v>-0.0</v>" not in z.read("xl/worksheets/sheet1.xml").decode()
    _caption, head, rows = _compare_drawer(zp, zc)["Compared tasks"]
    assert tuple(_drawn_by_uid(head, rows)["1"][h] for h in SLACK) == ("0.00", "0.00", "+0.00")
    # the slide's form, beside format_days (which still writes an ASCII minus and no plus)
    signed = {"3": "+3.00 d", "-3.5": f"{MINUS}3.50 d", "-0.001": "+0.00 d", "0.005": "+0.01 d"}
    assert {k: ss.format_signed_days(Decimal(k)) for k in signed} == signed
    plain = {"3": "3.00 d", "-3.5": "-3.50 d", "-0.001": "0.00 d", "0.005": "0.01 d"}
    assert {k: ss.format_days(Decimal(k)) for k in plain} == plain


def test_a_signed_zero_slack_reaches_excel_and_the_json_block_as_a_plain_zero() -> None:
    """E-11-F4 (G40): :func:`~schedule_forensics.reports.onepager_compare.slack_cell` writes a zero
    ``0.0``, never ``-0.0`` — a minus before a zero is a sign the number does not have, and Excel
    would show "-0". Upstream (``_shown``) never lets a negative zero through, so the clause is
    reached only by a value handed to it directly: here a row of a REAL compared pair (the one
    whose first task finishes a working minute short of its successor's start, a driving slack of
    -0.00 on the replica) carrying ``Decimal("-0.00")`` in all three slack fields, written through
    the workbook (``render_xlsx``) and the page's JSON block (``compare_json``). The cells and
    the numbers are the test's own: ``0.0``, with the sign bit CLEAR, and ``<v>0.0</v>`` in the
    sheet's XML where a ``-0.0`` would read ``<v>-0.0</v>``.

    Red under the mutant that drops the zero clause (``return float(value)``): every one of these
    reads ``-0.0`` — and 1,069 tests of the area still pass it, for no test hands the writer a
    negative zero."""
    nudge = _mspdi(_task(1, 2, last=6, finish="08:01:00") + _task(2, 6, after=1))
    zp, zc = _pair(nudge, nudge, 2)
    cd = oc.compare_onepager_docs(zp, zc)
    assert oc.has_slack(cd)
    minus_zero = Decimal("-0.00")
    assert minus_zero == 0 and minus_zero.is_signed()  # the value under test IS a signed zero
    rows = tuple(
        replace(
            r,
            prior_slack_days=minus_zero,
            current_slack_days=minus_zero,
            slack_change_days=minus_zero,
        )
        for r in cd.rows
    )
    assert rows, "the pair has rows"
    signed = replace(cd, rows=rows)
    for v in (minus_zero, Decimal("-0"), Decimal("0"), Decimal("0.00")):
        cell = oc.slack_cell(v)
        assert cell == 0.0 and isinstance(cell, float) and math.copysign(1.0, cell) > 0, v
    assert oc.slack_cell(None) is None
    assert oc.slack_cell(Decimal("-1.5")) == -1.5 and oc.slack_cell(Decimal("2")) == 2.0
    table = _first(oc.compare_tableset(signed))
    for row in table.rows:
        for head in SLACK:
            cell = row[table.headers.index(head)]
            assert cell == 0.0 and math.copysign(1.0, cell) > 0, (head, cell)
    with zipfile.ZipFile(io.BytesIO(render_xlsx(oc.compare_tableset(signed)))) as z:
        sheet = z.read("xl/worksheets/sheet1.xml").decode()
    assert "<v>-0.0</v>" not in sheet
    assert sheet.count("<v>0.0</v>") == 3 * len(rows)
    for row in oc.compare_json(signed)["rows"]:
        for key in ("prior_slack_days", "current_slack_days", "slack_change_days"):
            assert row[key] == 0.0 and math.copysign(1.0, row[key]) > 0, (key, row[key])
    assert "-0.0" not in json.dumps(oc.compare_json(signed))


def test_a_removed_row_shows_its_prior_slack_and_an_added_row_no_was() -> None:
    """A REMOVED row (prior only) shows its prior value, its current and change missing; an ADDED
    row its current value and no "was" — in Excel and in the drawer. Prior: 1 → 2 → 3 → 4; current
    1 → 5 → 3 → 4 (2 gone, 5 new, each on Tuesday): by hand both slip a day.

    Seen red: on the tree before this sub-stage (no slack column)."""
    prior = _mspdi(_task(1, 2) + _task(2, 3, after=1) + _task(3, 5, after=2) + _task(4, 6, after=3))
    current = _mspdi(
        _task(1, 2) + _task(5, 3, after=1) + _task(3, 5, after=5) + _task(4, 6, after=3)
    )
    p, c = _pair(prior, current, 4)
    cd = oc.compare_onepager_docs(p, c)
    status = {r.uid: r.status for r in cd.rows}
    assert (status["2"], status["5"]) == (oc.REMOVED, oc.ADDED)
    cells = _by_uid(_first(oc.compare_tableset(cd)))
    assert tuple(cells["2"][h] for h in SLACK) == (1.0, None, None)
    assert tuple(cells["5"][h] for h in SLACK) == (None, 1.0, None)
    _caption, head, rows = _compare_drawer(p, c)["Compared tasks"]
    drawn = _drawn_by_uid(head, rows)
    assert tuple(drawn["2"][h] for h in SLACK) == ("1.00", DASH, DASH)
    assert tuple(drawn["5"][h] for h in SLACK) == (DASH, "1.00", DASH)


def test_a_change_of_slack_alone_is_not_a_change_log_entry() -> None:
    """Only the target moves (Friday to the next Monday): 1, 2 and 3 keep their dates while each
    slack grows by a day. They are UNCHANGED, and no change log — the engine's, the Excel
    tableset's, the drawer's — lists them; the target alone is there (D6).

    Seen red: under a mutant that writes a slack change into ``row_changes``."""
    prior, current = _pair(_chain(3), _chain(3, target_day=9), 4)
    cd = oc.compare_onepager_docs(prior, current)
    cells = _by_uid(_first(oc.compare_tableset(cd)))
    for uid, was in (("1", 1.0), ("2", 1.0), ("3", 0.0)):
        row = next(r for r in cd.rows if r.uid == uid)
        assert row.status == oc.UNCHANGED and oc.row_changes(row) == (), uid
        assert tuple(cells[uid][h] for h in SLACK) == (was, was + 1, 1.0), uid
    assert {e.uid for e in oc.change_log(cd)} == {"4"}
    log = _table(oc.compare_tableset(cd), "Change log")
    assert [r[0] for r in log.rows] == ["4"]
    _caption, _head, rows = _compare_drawer(prior, current)["Change log"]
    assert [r[0] for r in rows] == ["4"]


def test_the_change_is_the_difference_of_the_shown_values_where_rounding_differs() -> None:
    """3 may slip 2 minutes in the prior (it finishes 16:58) and 4 in the current (16:56): shown,
    0.00 and 0.01 — so the change is 0.01, the difference of the two SHOWN values, never the
    change in minutes shown (2 minutes: 0.00), and prior + change = current on the page.

    Seen red: under a mutant that computes the change from the minutes."""
    prior, current = _pair(_chain(3, last_finish="16:58:00"), _chain(3, last_finish="16:56:00"), 4)
    cells = _by_uid(_first(_compare(prior, current)))
    assert tuple(cells["3"][h] for h in SLACK) == (0.0, 0.01, 0.01)
    _caption, head, rows = _compare_drawer(prior, current)["Compared tasks"]
    assert tuple(_drawn_by_uid(head, rows)["3"][h] for h in SLACK) == ("0.00", "0.01", "+0.01")


def test_across_two_day_lengths_the_change_is_missing_and_the_note_names_both() -> None:
    """The prior file's calendar works 480 minutes a day, the current's 600: a working day is not
    one unit across them, so no change is computed — every change cell missing — and the Excel
    Notes table and the drawer's caption say so, naming both day lengths. Each side's own value is
    still there (Law 2: two units).

    Seen red: on the tree before this sub-stage; and under a mutant that subtracts across days."""
    prior = _mspdi(_task(1, 2) + _task(2, 4, after=1), EIGHT)
    current = _mspdi(
        _task(1, 2, start="07:00:00", finish="18:00:00")
        + _task(2, 4, after=1, start="07:00:00", finish="18:00:00"),
        TEN,
    )
    p, c = _pair(prior, current, 2)
    assert p.slack is not None and c.slack is not None
    assert (p.slack.per_day, c.slack.per_day) == (480, 600)
    ts = _compare(p, c)
    cells = _by_uid(_first(ts))
    assert {u: tuple(v[h] for h in SLACK) for u, v in cells.items()} == {
        "1": (1.0, 1.0, None),
        "2": (0.0, 0.0, None),
    }
    notes = [r[0] for r in _table(ts, "Notes").rows if "480" in str(r[0])]
    assert len(notes) == 1 and "600" in str(notes[0])
    caption, head, rows = _compare_drawer(p, c)["Compared tasks"]
    assert [r[head.index(SLACK[2])] for r in rows] == [DASH, DASH]
    assert "480 minutes" in caption and "600 minutes" in caption
    # one day on both sides: the change is there, and no note
    same = _compare(*_pair(prior, prior, 2))
    assert [r[0] for r in _table(same, "Notes").rows if "480" in str(r[0])] == []
    assert all(v[SLACK[2]] == 0.0 for v in _by_uid(_first(same)).values())


# --- the extras ----------------------------------------------------------------------------------


def test_each_selected_field_is_a_prior_and_current_pair_matched_by_key() -> None:
    """The CURRENT slot selects Phase then Stage — two fields under ONE label; the prior selects
    Stage alone. The Compare tables get a "Prior <label>" / "Current <label>" pair per current
    field, in selection order, after the slack columns: the Phase pair's prior is MISSING (the
    prior does not select that KEY) and the Stage pair's prior is the prior's Stage value. A
    Timeline gets one "<label>" column per field. Nothing else of the file leaves: an UNSELECTED
    field's value (G7) and the name of a flagged task left out (G35) are in no table, no workbook
    and no drawer table.

    Seen red: on the tree before this sub-stage (no extra column); and under a mutant that pairs
    the fields by LABEL (the Phase pair's prior then shows the prior's Stage)."""
    left_out = _task(9, 2, name=LEFT_OUT, lane="")  # flagged, no swimlane: left out by select()
    p, c = _pair(
        _mspdi(_chain_tasks(3, tag="p") + left_out),
        _mspdi(_chain_tasks(4) + left_out),
        4,
        prior_extras=(STAGE,),
        current_extras=(PHASE, STAGE),
    )
    assert c.extra_fields == ((PHASE, SAME_LABEL), (STAGE, SAME_LABEL))
    assert p.left_out == ((9, "lane"),) and c.left_out == ((9, "lane"),)
    ts = _compare(p, c)
    table = _first(ts)
    pairs = ("Prior " + SAME_LABEL, "Current " + SAME_LABEL) * 2
    # the pairs, then (LODESTAR 2.6) the two file columns, then (LODESTAR 2.7) the two push
    # columns, last
    assert table.headers[-8:-4] == pairs and table.headers[-11:-8] == SLACK
    assert table.headers[-4:] == (*FILES, *PUSH)
    at = len(table.headers) - 8
    got = {str(r[table.headers.index("Unique ID")]): r[at : at + 4] for r in table.rows}
    assert got == {u: (None, f"P{u}", f"S{u}p", f"S{u}") for u in ("1", "2", "3", "4")}
    _caption, head, rows = _compare_drawer(p, c)["Compared tasks"]
    assert tuple(head[-8:-4]) == pairs and tuple(head[-4:]) == (*FILES, *PUSH)
    drawn = {r[head.index("Unique ID")]: tuple(r[-8:-4]) for r in rows}
    assert drawn == {u: (DASH, f"P{u}", f"S{u}p", f"S{u}") for u in ("1", "2", "3", "4")}
    # a Timeline: one column per field, the same order
    timeline = _first(op.onepager_tableset(c))
    # the fields, then (LODESTAR 2.6) the file, last
    assert timeline.headers[-3:-1] == (SAME_LABEL, SAME_LABEL) and timeline.headers[-1:] == FILE
    assert {str(r[-4]): r[-3:-1] for r in timeline.rows} == {
        u: (f"P{u}", f"S{u}") for u in ("1", "2", "3", "4")
    }
    _caption, head, rows = _timeline_drawer(c)["Selected tasks"]
    assert tuple(head[-3:-1]) == (SAME_LABEL, SAME_LABEL) and tuple(head[-1:]) == FILE
    assert {r[1]: tuple(r[-3:-1]) for r in rows} == {
        u: (f"P{u}", f"S{u}") for u in ("1", "2", "3", "4")
    }
    # nothing else of the file leaves (G7, G35): not in the tables, the workbooks, the drawers
    st = LodestarState()
    st.onepager, st.onepager_prior, st.onepager_current = c, p, c
    books = [act.compare_workbook(st, TODAY, TODAY, "L"), act.onepager_workbook(st, TODAY)]
    shown = [repr(t.rows) for t in (*ts.tables, *op.onepager_tableset(c).tables)]
    for book in books:
        assert not isinstance(book, str), book
        shown.append(repr([t.rows for t in book.tables]))
        with zipfile.ZipFile(io.BytesIO(render_xlsx(book))) as z:
            shown += [z.read(n).decode("utf-8", "replace") for n in z.namelist()]
    for page in ("compare", "timeline"):
        main = studio.studio_state(st, History(), page, TODAY, TODAY)["regions"]["main"]
        start = main.index("id=lsData")
        shown.append(main[start : main.index("</table></div>", start)])
    for text in shown:
        assert UNSELECTED not in text and LEFT_OUT not in text


#: the tasks of :func:`_extras_pair` that store both selected fields
BOTH = ("1", "2", "3", "4")
#: a Timeline's columns for the fields the CURRENT slot of :func:`_extras_pair` selects ...
ONE = (STAGE_LABEL, PHASE_LABEL)
#: ... and a Compare table's
PAIRS = (
    f"Prior {STAGE_LABEL}",
    f"Current {STAGE_LABEL}",
    f"Prior {PHASE_LABEL}",
    f"Current {PHASE_LABEL}",
)


def _extras_pair() -> tuple[op.OnePagerDoc, op.OnePagerDoc]:
    """Two schedules whose fields each have a name of their own (``APART``), target 4. The
    CURRENT slot selects Stage THEN Phase — not the fields' key order, in which Text2 comes
    first — and the prior Phase then Stage. 1-4 are ``_chain``'s and store both fields (the
    prior's values tagged ``p``); 5 stores NEITHER; 6 stores Phase alone — on both sides, in a
    lane of their own, linked to nothing."""

    def tasks(second: int, tag: str) -> str:
        return (
            _chain_tasks(second, tag=tag)
            + _task(5, 2, lane="Lane B", tag=tag, stores=())
            + _task(6, 3, lane="Lane B", tag=tag, stores=(TEXT2,))
        )

    return _pair(
        _mspdi(tasks(3, "p"), defs=APART),
        _mspdi(tasks(4, ""), defs=APART),
        4,
        prior_extras=(PHASE, STAGE),
        current_extras=(STAGE, PHASE),
    )


def test_the_extras_keep_the_current_slots_selection_order_not_the_key_order() -> None:
    """The CURRENT slot selects Stage THEN Phase, the reverse of the fields' key order, and every
    table keeps the selection's order, headers and cells alike: one column per field after the
    Unique ID in the Timeline tableset and the Timeline drawer, a "Prior" / "Current" pair per
    field after the slack columns in the Compare tableset and the Compare drawer — whatever order
    the prior selects them in. 1-4 store both fields, so each column's values name its field.

    Seen red: under a mutant that sorts the fields by key in all four tables (the fixtures above
    select in key order, under one label, so they cannot tell), and under each of its six sites
    alone — a table's headers or its cells."""
    p, c = _extras_pair()
    assert c.extra_fields == ((STAGE, STAGE_LABEL), (PHASE, PHASE_LABEL))
    assert p.extra_fields == ((PHASE, PHASE_LABEL), (STAGE, STAGE_LABEL))
    one = {u: (f"S{u}", f"P{u}") for u in BOTH}
    timeline = _first(op.onepager_tableset(c))
    # LODESTAR 2.6: then the file, last
    assert timeline.headers[-4:] == ("Unique ID", *ONE, *FILE)
    tail = {str(r[-4]): tuple(r[-3:-1]) for r in timeline.rows}
    assert {u: tail[u] for u in BOTH} == one
    _caption, head, rows = _timeline_drawer(c)["Selected tasks"]
    assert tuple(head[-3:]) == (*ONE, *FILE)
    drawn = {r[head.index("Unique ID")]: tuple(r[-3:-1]) for r in rows}
    assert {u: drawn[u] for u in BOTH} == one
    pairs = {u: (f"S{u}p", f"S{u}", f"P{u}p", f"P{u}") for u in BOTH}
    compared = _first(_compare(p, c))
    assert compared.headers[-11:] == (*SLACK, *PAIRS, *FILES, *PUSH)
    tail = {str(r[compared.headers.index("Unique ID")]): tuple(r[-8:-4]) for r in compared.rows}
    assert {u: tail[u] for u in BOTH} == pairs
    _caption, head, rows = _compare_drawer(p, c)["Compared tasks"]
    assert tuple(head[-11:]) == (*SLACK, *PAIRS, *FILES, *PUSH)
    drawn = {r[head.index("Unique ID")]: tuple(r[-8:-4]) for r in rows}
    assert {u: drawn[u] for u in BOTH} == pairs


def test_a_field_a_task_stores_no_value_for_is_an_empty_excel_cell() -> None:
    """5 stores neither selected field and 6 no Stage: where a task holds no value the sheet holds
    NO cell — no ``<c>`` element, never an empty text cell (G34) — and the table ``None``, in the
    Timeline and the Compare tablesets and in the workbooks the export actions write from them;
    the prior's side too (it selects both fields, and its 5 and 6 hold no more). A value a task
    holds is written in its column, each column found by its header.

    Seen red: under a mutant that writes a missing value as an empty string in both tablesets
    (every task of the fixtures above stores every field, so they cannot tell), and under each
    of its two sites alone."""
    p, c = _extras_pair()
    st = LodestarState()
    st.onepager, st.onepager_prior, st.onepager_current = c, p, c
    one = {u: (f"S{u}", f"P{u}") for u in BOTH} | {"5": (None, None), "6": (None, "P6")}
    pairs = {u: (f"S{u}p", f"S{u}", f"P{u}p", f"P{u}") for u in BOTH} | {
        "5": (None, None, None, None),
        "6": (None, None, "P6p", "P6"),
    }
    for name, ts, heads, want in (
        ("the Timeline tableset", op.onepager_tableset(c), ONE, one),
        ("the Timeline workbook", act.onepager_workbook(st, TODAY), ONE, one),
        ("the Compare tableset", _compare(p, c), PAIRS, pairs),
        ("the Compare workbook", act.compare_workbook(st, TODAY, TODAY, "L"), PAIRS, pairs),
    ):
        assert not isinstance(ts, str), (name, ts)
        assert _sheet_cells(ts, heads) == want, name
        cells = _by_uid(_first(ts))
        assert {u: tuple(v[h] for h in heads) for u, v in cells.items()} == want, name


def test_a_field_a_task_stores_no_value_for_is_an_em_dash_in_the_drawers() -> None:
    """5 stores neither selected field and 6 no Stage: where a task holds no value LODESTAR's DATA
    drawer shows an em dash — never a blank cell — in the Timeline drawer's column and on both
    sides of the Compare drawer's pair (the prior selects both fields, and its 5 and 6 hold no
    more); a value a task holds stands in its column, each column found by its header.

    Seen red: under a mutant that leaves a missing value blank in both drawers (every task of the
    fixtures above stores every field, so they cannot tell), and under each of its two sites
    alone."""
    p, c = _extras_pair()
    _caption, head, rows = _timeline_drawer(c)["Selected tasks"]
    drawn = _drawn_by_uid(head, rows)
    assert {u: tuple(v[h] for h in ONE) for u, v in drawn.items()} == {
        u: (f"S{u}", f"P{u}") for u in BOTH
    } | {"5": (DASH, DASH), "6": (DASH, "P6")}
    _caption, head, rows = _compare_drawer(p, c)["Compared tasks"]
    drawn = _drawn_by_uid(head, rows)
    assert {u: tuple(v[h] for h in PAIRS) for u, v in drawn.items()} == {
        u: (f"S{u}p", f"S{u}", f"P{u}p", f"P{u}") for u in BOTH
    } | {"5": (DASH,) * 4, "6": (DASH, DASH, "P6p", "P6")}


# --- the row column and the complete column ------------------------------------------------------


def test_a_schedules_tables_carry_no_row_column_and_an_excel_lists_keep_theirs() -> None:
    """A schedule document has no sheet the operator saw: its tables drop the row columns —
    "Source row" in the Timeline tableset, "Prior row" / "Current row" in the Compare tableset's
    compared items and change log, "Row" / "Prior row" / "Current row" in the drawers — and keep
    the Unique ID. An Excel list keeps every column it had; in a mixed pair each side keeps or
    drops its own.

    Seen red: on the tree before this sub-stage every row column is there; and under a mutant
    that keeps the row column for a schedule."""
    sched = _doc(_chain(3))
    excel = _excel(EXCEL_ROWS)
    assert _first(op.onepager_tableset(sched)).headers == (
        *_without(TIMELINE, "Source row"),
        *FILE,
    )
    assert _first(op.onepager_tableset(excel)).headers == (*TIMELINE, *FILE)
    _c, head, _r = _timeline_drawer(sched)["Selected tasks"]
    assert tuple(head) == (*_without(DRAWER_TIMELINE, "Row"), *FILE)
    _c, head, _r = _timeline_drawer(excel)["Parsed rows"]
    assert tuple(head) == (*DRAWER_TIMELINE, *FILE)
    # a pair of schedules, a pair of lists, and each mixed pair: the side decides its own column
    schedule_pair = _pair(_chain(3), _chain(4), None)
    moved = _excel((*EXCEL_ROWS[:2], ("Lane A", "2", "Activity 2", "2026-03-04", "2026-03-04", "")))
    for (prior, current), gone in (
        (schedule_pair, ROWS),
        ((excel, moved), ()),
        ((excel, schedule_pair[1]), ("Current row",)),
        ((schedule_pair[0], moved), ("Prior row",)),
    ):
        ts = _compare(prior, current)
        # LODESTAR 2.7 (item 2): a pair of schedules' tables end with the push columns too
        ends = (*FILES, *PUSH) if gone is ROWS else FILES
        assert _first(ts).headers == (*_without(COMPARED, *gone), *ends), gone
        assert _table(ts, "Change log").headers == (*_without(LOG, *gone), *ends), gone
        drawer = _compare_drawer(prior, current)
        # the drawer's caption: "Compared tasks" of a PAIR of schedules only — an Excel pair
        # and a mixed pair keep "Compared rows" (a KeyError here is that rule broken)
        named = "Compared tasks" if gone is ROWS else "Compared rows"
        assert tuple(drawer[named][1]) == (*_without(DRAWER_COMPARED, *gone), *ends), gone
        assert tuple(drawer["Change log"][1]) == (*_without(LOG, *gone), *ends), gone
        assert all(len(r) == len(t.headers) for t in ts.tables[:2] for r in t.rows), gone
        _caption, head, rows = drawer[named]
        assert rows and all(len(r) == len(head) for r in rows), gone


def test_a_complete_column_answers_from_the_percent() -> None:
    """A schedule has no status column: where a table HAS a complete column — LODESTAR's two
    drawers and the Compare tableset — it answers from the stored percent (complete at 100 %, as
    the slide's check), never an em dash beside a drawn check. The shared Timeline tableset has
    no complete column and gains none. An Excel list without a status column still says nothing.

    Seen red: on the tree before this sub-stage the Timeline drawer says "—" for a 100 % task;
    and under a mutant that reads the Compare rows' ``complete`` instead of the percent."""
    current = _doc(_chain(3))  # 1 at 100 %, 2 at 50 %, 3 at 0 %, 4 stores none (0 %)
    assert [it.percent for it in current.items] == [100.0, 50.0, 0.0, 0.0]
    _c, head, rows = _timeline_drawer(current)["Selected tasks"]
    assert {r[1]: r[head.index("Complete")] for r in rows} == {
        "1": "yes",
        "2": "no",
        "3": "no",
        "4": "no",
    }
    assert "Complete" not in " ".join(_first(op.onepager_tableset(current)).headers)
    _c, head, rows = _timeline_drawer(_excel(EXCEL_ROWS))["Parsed rows"]
    assert [r[head.index("Complete")] for r in rows] == [DASH, DASH]
    prior = _mspdi(
        _task(1, 2, percent=50) + _task(2, 3, after=1, percent=100) + _task(3, 5, after=2)
    )
    p, c = _pair(prior, _chain(3), None)
    cells = _by_uid(_first(_compare(p, c)))
    assert {u: (v["Prior complete"], v["Current complete"]) for u, v in cells.items()} == {
        "1": ("no", "yes"),
        "2": ("yes", "no"),
        "3": ("no", "no"),
        "4": (None, "no"),
    }
    _c, head, rows = _compare_drawer(p, c)["Compared tasks"]
    drawn = _drawn_by_uid(head, rows)
    assert {u: (v["Prior done"], v["Current done"]) for u, v in drawn.items()} == {
        "1": ("no", "yes"),
        "2": ("yes", "no"),
        "3": ("no", "no"),
        "4": (DASH, "no"),
    }
