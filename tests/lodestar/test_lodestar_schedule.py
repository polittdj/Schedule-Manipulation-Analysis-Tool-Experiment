"""LODESTAR 2.5, sub-stage B2: a schedule becomes a One-Pager document (``lodestar_schedule``).

The derivation is held to what it is built FROM, never to itself (CONTRACT G23, G29, G35, G36,
G40):

* stage A's ``select()`` says WHICH tasks are rows — every task it keeps, in its order, and none it
  leaves out;
* an Excel Unique-ID list with the same rows, read through ``onepager_actions.read_list`` (the sheet
  parser), says what each item IS — swimlane, name, dates, row, key and Unique ID — on every MSPDI
  fixture, where that parser reads such rows right; and hand-built twins hold the names it misreads,
  where the document must NOT follow it;
* the product's engine (``compute_driving_slack``) says every slack value an item holds on the
  committed SSI pair (Law 2), beside stage A's replica (``SlackTable.days``);
* arithmetic done by hand says the rest: the day, a zero, an extra's two decimals.

Every test was seen to fail first: before the module existed, and under the mutant its docstring
names (each mutant run in a scratch copy of ``src``).
"""

from __future__ import annotations

import dataclasses
import datetime as dt
import gzip
import hashlib
import inspect
import io
import re
import xml.etree.ElementTree as ET
from functools import cache
from pathlib import Path

import pytest

from schedule_forensics.engine.driving_slack import compute_driving_slack
from schedule_forensics.importers.mspdi import parse_mspdi_text
from schedule_forensics.reports import onepager as op
from schedule_forensics.reports import schedule_read as sr
from schedule_forensics.reports import schedule_slack as ss
from schedule_forensics.web import lodestar_schedule as ls
from schedule_forensics.web import onepager_actions as act
from web.onepager_twin import twin_xlsx

FIXTURES = Path(__file__).resolve().parents[1] / "fixtures"
#: The template's six headings, typed here — never split from the constant the module reads.
HEADINGS = ("Swimlane Name", "Unique ID", "Task", "Start", "Finish", "Complete")
#: Driving slack's eight refusals (CONTRACT G13).
KINDS = ("unknown", "summary", "inactive", "undated", "lag", "cycle", "unsolved", "date")
NS = 'xmlns="http://schemas.microsoft.com/project"'
TEXT1, TEXT2, FLAG1, FLAG2 = 188743731, 188743734, 188743752, 188743753
LANE, PHASE, FLAG, WIDER = f"ext:{TEXT1}", f"ext:{TEXT2}", f"ext:{FLAG1}", f"ext:{FLAG2}"
MAP = sr.FieldMapping(lane=LANE, include=FLAG)
_CAP = 1 << 30
#: The document's own sentences for a schedule with nothing mapped yet (task 4 of the brief).
CHOOSE_BOTH = (
    "Nothing is drawn yet: choose the field that names each task's swimlane and the flag that "
    "marks the tasks to draw."
)
CHOOSE_LANE = "Nothing is drawn yet: choose the field that names each task's swimlane."
CHOOSE_FLAG = "Nothing is drawn yet: choose the flag that marks the tasks to draw."
NONE_FLAGGED = "No task of the schedule is flagged to be drawn."
#: Words no sentence about a schedule may say: it has no sheet, rows or columns the operator saw,
#: and it is no list to load (B11 owns the page's words; these are the document's own).
_FALSE = re.compile(
    r"\b(?:rows?|columns?|sheet|spreadsheet|workbook|Excel|list)\b|No usable|Task \d", re.IGNORECASE
)


# --- the fixtures (every MSPDI under tests/fixtures) ------------------------------------------


def _root_tag(data: bytes) -> str:
    try:
        for _event, element in ET.iterparse(io.BytesIO(data), events=("start",)):
            return str(element.tag).rpartition("}")[2]
    except ET.ParseError:
        pass
    return ""


@cache
def _bytes(relative: str) -> bytes:
    data = (FIXTURES / relative).read_bytes()
    return gzip.decompress(data) if relative.endswith(".gz") else data


@cache
def _read(relative: str) -> sr.Schedule:
    return sr.read_mspdi(_bytes(relative), relative)


def _corpus() -> tuple[str, ...]:
    found = []
    for path in sorted(FIXTURES.rglob("*")):
        if path.name.endswith((".xml", ".xml.gz")) and path.is_file():
            relative = path.relative_to(FIXTURES).as_posix()
            if _root_tag(_bytes(relative)) == "Project":
                found.append(relative)
    return tuple(found)


CORPUS = _corpus()
SSI_PAIR = (
    "golden/ssi_uid152/Large_Test_File.mspdi.xml.gz",
    "golden/ssi_uid152_leveled/Large_Test_File_Leveled.mspdi.xml.gz",
)


def _population(schedule: sr.Schedule) -> sr.FieldMapping:
    """G29's population mapping: include ``std:Active``; the lane the first Text field, else the
    WBS, else the name."""
    text = sr.text_fields(schedule)
    keys = {field.key for field in schedule.fields}
    lane = text[0].key if text else ("std:WBS" if "std:WBS" in keys else "std:Name")
    return sr.FieldMapping(lane=lane, include="std:Active")


# --- small documents (2026-03-02 is a Monday; 08-12 and 13-17 on weekdays) ---------------------

_DAY = (
    "<WorkingTimes><WorkingTime><FromTime>08:00:00</FromTime><ToTime>12:00:00</ToTime>"
    "</WorkingTime><WorkingTime><FromTime>13:00:00</FromTime><ToTime>17:00:00</ToTime>"
    "</WorkingTime></WorkingTimes>"
)
_WEEK = "".join(
    f"<WeekDay><DayType>{day}</DayType><DayWorking>{int(2 <= day <= 6)}</DayWorking>"
    f"{_DAY if 2 <= day <= 6 else ''}</WeekDay>"
    for day in range(1, 8)
)
_CALENDAR = f"<Calendar><UID>1</UID><Name>Standard</Name><WeekDays>{_WEEK}</WeekDays></Calendar>"
_DEFS = "".join(
    f"<ExtendedAttribute><FieldID>{fid}</FieldID><FieldName>{raw}</FieldName><Alias>{alias}"
    "</Alias></ExtendedAttribute>"
    for fid, raw, alias in (
        (TEXT1, "Text1", "Swimlane"),
        (TEXT2, "Text2", "Phase"),
        (FLAG1, "Flag1", "One Pager"),
        (FLAG2, "Flag2", "Wider"),
    )
)


def _on(day: int) -> tuple[str, str]:
    return f"2026-03-{day:02d}T08:00:00", f"2026-03-{day:02d}T17:00:00"


MON, TUE, WED, THU, FRI = (_on(day) for day in range(2, 7))


def _ext(field_id: int, stored: str) -> str:
    return (
        f"<ExtendedAttribute><FieldID>{field_id}</FieldID><Value>{stored}</Value>"
        "</ExtendedAttribute>"
    )


def _link(pred: int, kind: int = 1, lag: int = 0, fmt: int = 7) -> str:
    """A predecessor link: ``kind`` 0 FF, 1 FS, 2 SF, 3 SS; ``lag`` in tenths of a minute."""
    return (
        f"<PredecessorLink><PredecessorUID>{pred}</PredecessorUID><Type>{kind}</Type>"
        f"<LinkLag>{lag}</LinkLag><LagFormat>{fmt}</LagFormat></PredecessorLink>"
    )


def _task(
    uid: int,
    start: str = "",
    finish: str = "",
    *children: str,
    name: str | None = None,
    nameless: bool = False,
    lane: str = "Lane A",
    flagged: bool = True,
) -> str:
    """One task: named ``Activity <uid>`` unless ``name`` says otherwise (``nameless`` writes no
    ``<Name>``); in swimlane ``lane`` (``""``: none) and flagged in Flag1 unless told not."""
    parts = [f"<UID>{uid}</UID>"]
    if not nameless:
        parts.append(f"<Name>{f'Activity {uid}' if name is None else name}</Name>")
    if start:
        parts.append(f"<Start>{start}</Start>")
    if finish:
        parts.append(f"<Finish>{finish}</Finish>")
    if lane:
        parts.append(_ext(TEXT1, lane))
    if flagged:
        parts.append(_ext(FLAG1, "1"))
    return f"<Task>{''.join(parts)}{''.join(children)}</Task>"


def _document(tasks: str, *, head: str = "", start: str = "2026-03-02T08:00:00") -> bytes:
    return (
        f'<?xml version="1.0" encoding="UTF-8"?><Project {NS}>{head}<StartDate>{start}</StartDate>'
        f"<CalendarUID>1</CalendarUID><ExtendedAttributes>{_DEFS}</ExtendedAttributes>"
        f"<Calendars>{_CALENDAR}</Calendars><Tasks>{tasks}</Tasks></Project>"
    ).encode()


def _derive(
    data: bytes, mapping: sr.FieldMapping = MAP, *, source: str = "plan.xml"
) -> op.OnePagerDoc:
    return ls.document(sr.read_mspdi(data, source), mapping, source=source, digest=ls.digest(data))


def _chain(
    second: tuple[str, str] = TUE,
    *,
    flagged: frozenset[int] = frozenset({1, 2, 3, 4}),
    head: str = "",
) -> bytes:
    """1 → 2 → 3 → 4, Finish-to-Start; 1 on Monday, 3 on Thursday, 4 (the target) on Friday, and 2
    on ``second``. Every task flagged in Flag2 too. By hand, with 2 on Tuesday: 4 and 3 slip
    nothing, 2 a day (Wednesday is free), 1 a day (it can take 2's). With 2 on Wednesday: 2 slips
    nothing and 1 a day (Tuesday is free)."""
    wide = _ext(FLAG2, "1")
    return _document(
        _task(1, *MON, wide, flagged=1 in flagged)
        + _task(2, *second, _link(1), wide, flagged=2 in flagged)
        + _task(3, *THU, _link(2), wide, flagged=3 in flagged)
        + _task(4, *FRI, _link(3), wide, flagged=4 in flagged),
        head=head,
    )


def _excel() -> op.OnePagerDoc:
    """An Excel list's document — it holds no schedule and no driving-slack state."""
    rows = (HEADINGS, ("Design", "101", "Draft the plan", "2026-03-02", "2026-03-06", ""))
    doc = act.read_list(twin_xlsx(rows), "list.xlsx", max_bytes=_CAP)
    assert not isinstance(doc, str), doc
    return doc


def _state(doc: op.OnePagerDoc) -> tuple[int | None, bool, bool]:
    assert doc.slack is not None
    return doc.slack.target, doc.slack.show_slack, doc.slack.show_change


def _slack_of(doc: op.OnePagerDoc) -> dict[int, str]:
    return {int(it.uid): str(it.slack_days) for it in doc.items if it.slack_days is not None}


def _carried(doc: op.OnePagerDoc) -> str:
    """Everything a document carries but the schedule it holds: its repr and every field's."""
    shown = [repr(doc)]
    shown += [repr(getattr(doc, f.name)) for f in dataclasses.fields(doc) if f.name != "schedule"]
    return "\n".join(shown)


def _fields_2_4(item: op.OnePagerItem) -> tuple[object, ...]:
    return (
        item.lane,
        item.name,
        item.start,
        item.finish,
        item.row,
        item.complete,
        item.key,
        item.uid,
    )


def _says_nothing_false(doc: op.OnePagerDoc) -> None:
    said = [*doc.problems, *doc.notes]
    assert [s for s in said if _FALSE.search(s)] == [], said


# --- G29: the rows are exactly the tasks select() keeps ---------------------------------------


def test_every_fixture_derives_and_its_rows_are_exactly_the_tasks_select_keeps() -> None:
    """G29's population: the 29 MSPDI fixtures, include ``std:Active``, the lane the first Text
    field (else the WBS, else the name) — 2,141 items, at least one per file. Each document's rows
    are the six headings, then one row per task ``select()`` keeps, in its order: the swimlane as
    ``display()`` gives it, the Unique ID, the reader's name, the stored dates in ISO; and an Excel
    Unique-ID list with THOSE rows, read by the sheet parser, gives the very same items — swimlane,
    name, dates, row, complete, key and Unique ID.

    Seen red: before the module existed; and under a writer that leaves the first kept task out
    (the rows one short), one that writes the dates ``m/d/yy``, a shape read from the dates, and
    items keyed by swimlane and name (the key differs from the Excel list's).

    MOVED BY NAME (LODESTAR 2.5, sub-stage G51, CONTRACT G51, the operator's ruling 13): 2,150
    items became 2,141 — the project summary task (Unique ID 0, named after the Title), flagged by
    ``std:Active`` and drawn in 9 of the 29 (EVM1, EVM2, Hard_File, Hard_File_updated, Project2,
    jacked_up_schedule_1, jacked_up_schedule_2, jacked_up_schedule_2_with_deadline, TP5), is left
    out by ``select()`` (kind ``project``); every other item is unchanged."""
    assert tuple(op.UID_HEADER_TEXT.split(" · ")) == HEADINGS
    total = 0
    for relative in CORPUS:
        schedule = _read(relative)
        mapping = _population(schedule)
        doc = ls.document(schedule, mapping, source=Path(relative).name, digest="d")
        chosen = sr.select(schedule, mapping)
        rows = [(1, HEADINGS)]
        for at, (task, lane) in enumerate(zip(chosen.tasks, chosen.lanes, strict=True)):
            assert task.start is not None and task.finish is not None
            dates = (task.start.date().isoformat(), task.finish.date().isoformat())
            rows.append((at + 2, (lane, str(task.uid), sr.value(task, "std:Name"), *dates, "")))
        assert doc.rows == tuple(rows), relative
        assert (doc.derived, doc.sheet, doc.source) == ("schedule", "Schedule", Path(relative).name)
        assert (doc.uid_column, doc.status_column, doc.layout) == ("B", "", op.START_FINISH)
        assert doc.left_out == tuple((uid, kind) for uid, _name, kind in chosen.left_out)
        assert doc.mapping == mapping and doc.schedule is schedule and doc.slack is None
        assert doc.items, relative
        by_uid = {task.uid: task for task in chosen.tasks}
        for item in doc.items:
            task = by_uid[int(item.uid)]
            assert (item.percent, item.extras, item.slack_days) == (task.percent, (), None)
            assert item.shape == ("milestone" if task.milestone else "task")
        excel = act.read_list(
            twin_xlsx([cells for _n, cells in doc.rows]), "same.xlsx", max_bytes=_CAP
        )
        assert not isinstance(excel, str), excel
        assert excel.uid_column == "B"
        assert [_fields_2_4(it) for it in excel.items] == [_fields_2_4(it) for it in doc.items]
        total += len(doc.items)
    assert (len(CORPUS), total) == (29, 2141)  # MOVED BY NAME (G51): was (29, 2150)


@pytest.mark.parametrize(
    "names",
    [
        ("January 2027", "Kickoff", "March 2027", "May 2027"),
        ("45000", "Kickoff", "45100", "45200"),
        ("TBD", "N/A", "TBD", "-"),
    ],
    ids=["names-read-as-dates-on-most-rows", "five-digit-codes-on-most-rows", "placeholders"],
)
def test_names_the_sheet_parser_misreads_stay_the_tasks_own(names: tuple[str, ...]) -> None:
    """The rows are WRITTEN from ``select()``, never read back through the sheet parser: given
    these rows, the parser reads the list without its Unique-ID column (more than half of column C
    reads as dates, or every row holds a placeholder) and makes other items (G29, refuted v1). The
    document keeps each task's own name, Unique ID and dates.

    Seen red: under a document whose items come from ``parse_numbered_workbook`` over its own rows
    — all three twins; the fixture population stays green under it (the parser reads those rows
    right), which is why the twins exist."""
    data = _document("".join(_task(100 + at, *MON, name=name) for at, name in enumerate(names)))
    doc = _derive(data)
    monday = dt.date(2026, 3, 2)
    assert [(it.name, it.uid, it.start, it.finish) for it in doc.items] == [
        (name, str(100 + at), monday, monday) for at, name in enumerate(names)
    ]
    excel = act.read_list(twin_xlsx([cells for _n, cells in doc.rows]), "twin.xlsx", max_bytes=_CAP)
    assert not isinstance(excel, str), excel
    assert [(it.name, it.uid) for it in excel.items] != [(it.name, it.uid) for it in doc.items]


def test_a_schedule_with_nothing_mapped_is_a_document_of_no_items_that_says_so() -> None:
    """The state every real upload starts in (``guess_mapping`` chooses nothing on 43 of 43 tracked
    files): a schedule document of NO items whose one sentence says what to choose — and nothing a
    spreadsheet's empty document says ("No usable rows", "the sheet has no task or milestone
    rows", "load a one-pager list first": each false of a schedule).

    Seen red: before the module existed; and under a document that says nothing when nothing is
    mapped."""
    data = _chain()
    schedule = sr.read_mspdi(data, "plan.xml")
    for mapping, said in (
        (sr.FieldMapping(), CHOOSE_BOTH),
        (sr.FieldMapping(lane=LANE), CHOOSE_FLAG),
        (sr.FieldMapping(include=FLAG), CHOOSE_LANE),
    ):
        doc = ls.document(schedule, mapping, source="plan.xml", digest=ls.digest(data))
        assert (doc.items, doc.rows, doc.left_out) == ((), ((1, HEADINGS),), ())
        assert (doc.problems, doc.notes) == ((), (said,))
        assert (doc.derived, doc.sheet, doc.uid_column, doc.status_column) == (
            "schedule",
            "Schedule",
            "B",
            "",
        )
        assert doc.mapping == mapping and doc.schedule is schedule
        _says_nothing_false(doc)
    for relative in CORPUS:
        schedule = _read(relative)
        guess = sr.guess_mapping(schedule)
        doc = ls.document(schedule, guess, source="up.xml", digest="d")
        assert doc.items == () and len(doc.notes) == 1, relative
        assert ("swimlane" in doc.notes[0], "flag" in doc.notes[0]) == (
            not guess.lane,
            not guess.include,
        )
        _says_nothing_false(doc)


def test_a_one_day_task_keeps_its_shape_and_a_marked_milestone_its_own() -> None:
    """The file's Milestone field decides the shape, never the dates (G28, ruling 7): a one-day
    task the file does not mark is a ``task``; a marked Milestone whose stored start is two days
    before its finish is a ``milestone`` and keeps both stored dates; a Summary also marked
    Milestone is a ``milestone``.

    Seen red: under a shape read from the dates (``start == finish``)."""
    data = _document(
        _task(1, *MON, name="One day")
        + _task(2, MON[0], WED[1], "<Milestone>1</Milestone>", name="Gate")
        + _task(3, MON[0], WED[1], "<Summary>1</Summary><Milestone>1</Milestone>", name="Roll-up")
        + _task(4, MON[0], WED[1], name="Bar")
    )
    by_uid = {it.uid: it for it in _derive(data).items}
    monday, wednesday = dt.date(2026, 3, 2), dt.date(2026, 3, 4)
    assert (by_uid["1"].shape, by_uid["1"].milestone, by_uid["1"].start) == ("task", False, monday)
    assert by_uid["1"].finish == monday
    assert (by_uid["2"].shape, by_uid["2"].milestone) == ("milestone", True)
    assert (by_uid["2"].start, by_uid["2"].finish) == (monday, wednesday)
    assert (by_uid["3"].shape, by_uid["3"].milestone) == ("milestone", True)
    assert (by_uid["4"].shape, by_uid["4"].milestone) == ("task", False)


def test_a_date_before_2000_is_written_in_iso() -> None:
    """A stored date in 1998 is written ``1998-06-15`` and reads back as 1998; written ``m/d/yy``
    a two-digit year would be read by the pivot (since LODESTAR 2.7, debt B: ``6/15/98`` is 1998,
    but ``6/15/68`` would be 2068) — ISO needs none.

    Seen red: under a writer of ``m/d/yy`` (``onepager.mdy``).

    LEAD NOTE (anti-weakening, ADR-0564): the last assert pinned 2.6's reading of ``6/15/98`` as
    2098 (a two-digit year was always 20xx); the operator's ruling of 2026-12-20 (debt B: pivot
    1969-2068 in every spelling) makes it 1998 — re-pinned BY NAME, and the year the pivot still
    carries into the 2000s (``6/15/68``) pinned beside it. The whole table is
    ``tests/reports/test_onepager_year_digits.py``."""
    data = _document(
        _task(1, "1998-06-15T08:00:00", "1998-07-01T17:00:00"), start="1998-06-01T08:00:00"
    )
    doc = _derive(data)
    assert doc.rows[1][1][3:5] == ("1998-06-15", "1998-07-01")
    assert (doc.items[0].start, doc.items[0].finish) == (dt.date(1998, 6, 15), dt.date(1998, 7, 1))
    excel = act.read_list(twin_xlsx([cells for _n, cells in doc.rows]), "1998.xlsx", max_bytes=_CAP)
    assert not isinstance(excel, str), excel
    assert [(it.start, it.finish) for it in excel.items] == [
        (dt.date(1998, 6, 15), dt.date(1998, 7, 1))
    ]
    assert op.parse_date("6/15/98") == (dt.date(1998, 6, 15), dt.date(1998, 6, 15))
    assert op.parse_date("6/15/68") == (dt.date(2068, 6, 15), dt.date(2068, 6, 15))


# --- G23: the pair's driving-slack state --------------------------------------------------------


def test_a_mapping_change_derives_the_slack_again() -> None:
    """A document is derived again when its mapping changes, its slack with it (G23): tasks 1 and 2
    join the slide when the include flag becomes Flag2, and each holds the slack its path gives it
    (a day each, by hand) — the target and both switches kept.

    Seen red: under a ``remap`` that keeps the state but derives no slack (the new items'
    ``slack_days`` None)."""
    narrow = _chain(flagged=frozenset({3, 4}))
    prior = ls.adopt(_derive(narrow), None)
    current = ls.adopt(_derive(narrow), prior)
    prior, current = ls.switch(*ls.retarget(prior, current, 4), show=True)
    assert _slack_of(current) == {3: "0.00", 4: "0.00"}
    wider = ls.remap(current, sr.FieldMapping(lane=LANE, include=WIDER))
    assert [it.uid for it in wider.items] == ["1", "2", "3", "4"]
    assert _slack_of(wider) == {1: "1.00", 2: "1.00", 3: "0.00", 4: "0.00"}
    assert _state(wider) == (4, True, False)
    assert (wider.source, wider.schedule_digest) == (current.source, current.schedule_digest)
    assert wider.schedule is current.schedule


def test_a_target_with_no_name_is_shown_by_its_unique_id() -> None:
    """A target the file names nothing (no ``<Name>``) is left out by ``select()`` (``nameless``),
    so no document carries a name for it and every carrier says "Unique ID 3"; the page's list of
    left-out tasks gives it the EMPTY name the file stores, never the reader's made-up "Task 3".

    Seen red: under a module that reads ``task.name`` where it reads the stored name (the page's
    list says "Task 3"). The same mutant confined to where a DRAWN target's name is read survives,
    and must: a drawn task always stores a name (``select()`` leaves a nameless one out), and there
    the two reads are the same text."""
    data = _document(
        _task(1, *MON) + _task(2, *TUE, _link(1)) + _task(3, *THU, _link(2), nameless=True)
    )
    pair = ls.retarget(ls.adopt(_derive(data), None), ls.adopt(_derive(data), None), 3)
    for doc in pair:
        assert doc.slack is not None
        assert (doc.slack.target, doc.slack.target_name, doc.slack.refusal) == (3, "", "")
        assert (3, "nameless") in doc.left_out
        assert ls.left_out_named(doc) == ((3, "", "nameless"),)
        assert _slack_of(doc) == {1: "1.00", 2: "1.00"}
        assert "Task 3" not in _carried(doc)


def test_a_targets_name_is_carried_only_while_it_is_drawn() -> None:
    """G49's safe default (attack SK2-01; the operator has not ruled): a document carries its
    target's name only while the target is a DRAWN row of it — drawn, its name is on the slide
    already. Left out by ``select()``, or not in the file, the name is ``""`` and every carrier
    says "Unique ID N"; a remap that stops drawing the target drops its name.

    Seen red: under the name taken whatever the target (the left-out target's sentinel name is
    carried)."""
    undrawn = "SENTINEL-UNDRAWN-TARGET-2c41"
    current_data = _document(_task(1, *MON) + _task(7, *TUE, _link(1), name="Drawn target"))
    prior_data = _document(_task(1, *MON) + _task(7, *TUE, _link(1), name=undrawn, lane=""))
    prior = ls.adopt(_derive(prior_data), None)
    current = ls.adopt(_derive(current_data), prior)
    prior, current = ls.retarget(prior, current, 7)
    assert prior.slack is not None and current.slack is not None
    assert (current.slack.target_name, prior.slack.target_name) == ("Drawn target", "")
    assert (7, "lane") in prior.left_out and undrawn not in _carried(prior)
    assert _slack_of(prior) == {1: "0.00"}
    hidden = ls.remap(current, sr.FieldMapping(lane=LANE, include=WIDER))
    assert hidden.items == () and hidden.slack is not None and hidden.slack.target_name == ""
    for doc in ls.retarget(prior, current, 99):
        assert doc.slack is not None
        assert (doc.slack.target_name, doc.slack.refusal) == ("", "unknown")


def test_the_day_is_the_project_calendars_never_the_declared_one() -> None:
    """The file declares 600 minutes to a day (``MinutesPerDay``) while its project calendar works
    480: driving slack is counted in the CALENDAR's day — ``SlackTable.per_day``, the engine's —
    so task 2's 480 minutes are 1.00 day (0.80 in the declared one).

    Seen red: under ``per_day`` taken from ``declared_minutes_per_day``."""
    data = _chain(head="<MinutesPerDay>600</MinutesPerDay>")
    schedule = sr.read_mspdi(data, "plan.xml")
    assert (schedule.declared_minutes_per_day, schedule.minutes_per_day) == (600, 480)
    doc = ls.document(schedule, MAP, source="plan.xml", digest="d")
    for side in ls.retarget(ls.adopt(doc, None), ls.adopt(doc, None), 4):
        assert side.slack is not None
        assert side.slack.per_day == ss.driving_slack(schedule, 4).per_day == 480
        assert _slack_of(side) == {1: "1.00", 2: "1.00", 3: "0.00", 4: "0.00"}


def test_a_slack_that_rounds_to_zero_is_zero_never_minus_zero() -> None:
    """``SlackTable.days`` answers ``-0.00`` for -1 and -2 minutes (reproduced here, on a table
    and on a file whose tasks 1 and 3 finish one and two minutes after task 2 starts); a document
    holds each as ``0.00`` (G40), the value normalised ONCE where it becomes ``slack_days``.

    Seen red: under the value kept as ``days()`` gives it (``-0.00``)."""
    for minutes in (-1, -2):
        shown = ss.SlackTable(1, ((1, minutes),), 480, ()).days(1)
        assert shown is not None and str(shown) == "-0.00" and shown.is_signed()
    data = _document(
        _task(1, MON[0], "2026-03-03T08:01:00")
        + _task(3, MON[0], "2026-03-03T08:02:00")
        + _task(2, TUE[0], WED[1], _link(1), _link(3))
    )
    table = ss.driving_slack(sr.read_mspdi(data, "late.xml"), 2)
    assert (table.of(1), table.of(3), str(table.days(1)), str(table.days(3))) == (
        -1,
        -2,
        "-0.00",
        "-0.00",
    )
    doc = _derive(data)
    for side in ls.retarget(ls.adopt(doc, None), ls.adopt(doc, None), 2):
        assert _slack_of(side) == {1: "0.00", 2: "0.00", 3: "0.00"}
        assert not any(it.slack_days is not None and it.slack_days.is_signed() for it in side.items)


def test_the_pairs_state_is_the_same_copy_in_both_documents_and_a_new_schedule_adopts_it() -> None:
    """The pair's state — the target and the two switches — is held as IDENTICAL copies in both
    documents (G23); a switch changes the painting only (no value is derived again); each side's
    values are its own file's; a schedule loaded into a slot takes the pair's state from the other
    slot's document, an Excel list holds none, and a slot with none gives the default.

    Seen red: under a ``retarget`` that sets only the current document; a ``switch`` that sets only
    one; an ``adopt`` that drops the switches."""
    prior = ls.adopt(_derive(_chain(TUE)), None)
    current = ls.adopt(_derive(_chain(WED)), prior)
    assert prior.slack == current.slack == op.SlackInfo(None, False, False, "", 0, "", ())
    prior, current = ls.retarget(prior, current, 4)
    assert _state(prior) == _state(current) == (4, False, False)
    assert _slack_of(prior) == {1: "1.00", 2: "1.00", 3: "0.00", 4: "0.00"}
    assert _slack_of(current) == {1: "1.00", 2: "0.00", 3: "0.00", 4: "0.00"}
    derived = (prior, current)
    prior, current = ls.switch(prior, current, show=True)
    assert _state(prior) == _state(current) == (4, True, False)
    prior, current = ls.switch(prior, current, change=True)
    assert _state(prior) == _state(current) == (4, True, True)
    for now, then in zip((prior, current), derived, strict=True):
        assert now.items == then.items and now.slack is not None and then.slack is not None
        assert dataclasses.replace(now.slack, show_slack=False, show_change=False) == then.slack
    third = _derive(_chain(TUE), source="third.xml")
    adopted = ls.adopt(third, current)
    assert _state(adopted) == (4, True, True)
    assert _slack_of(adopted) == _slack_of(prior)
    excel = _excel()
    assert ls.adopt(excel, current) is excel and excel.slack is None
    assert _state(ls.adopt(third, excel)) == _state(ls.adopt(third, None)) == (None, False, False)


@pytest.mark.parametrize("kind", KINDS)
def test_a_refusal_is_kept_as_its_kind_never_as_a_sentence(kind: str) -> None:
    """Each of driving slack's eight refusals (G13) is kept in both documents as its KIND — the page
    renders the sentence from it; no sentence, Unique-ID list or link is stored — and no item
    holds a value. The oracle: stage A's replica refuses the same file as that kind.

    Seen red: under the refusal kept as its sentence (``SlackUnavailable.reason``)."""
    data, target = {
        "unknown": (_document(_task(1, *MON)), 99),
        "summary": (_document(_task(1, *MON, "<Summary>1</Summary>")), 1),
        "inactive": (_document(_task(1, *MON, "<Active>0</Active>")), 1),
        "undated": (_document(_task(1) + _task(2, *WED, _link(1))), 2),
        "lag": (_document(_task(1, *MON) + _task(2, *WED, _link(1, 1, 50, 19))), 2),
        "cycle": (_document(_task(1, *MON, _link(2)) + _task(2, *WED, _link(1))), 2),
        "unsolved": (
            _document(
                _task(1, *MON)
                + _task(2, *WED, _link(1))
                + _task(3)
                + _task(4, *MON, "<Summary>1</Summary>")
                + _task(5, *WED, _link(4))
            ),
            2,
        ),
        "date": (
            _document(_task(1, *MON) + _task(2, "9999-12-31T23:59:45", "9999-12-31T23:59:50")),
            1,
        ),
    }[kind]
    schedule = sr.read_mspdi(data, "refused.xml")
    with pytest.raises(ss.SlackUnavailable) as raised:
        ss.driving_slack(schedule, target)
    assert raised.value.kind == kind
    doc = ls.document(schedule, MAP, source="refused.xml", digest="d")
    for side in ls.retarget(ls.adopt(doc, None), ls.adopt(doc, None), target):
        assert side.slack is not None
        assert (side.slack.target, side.slack.refusal, side.slack.notes) == (target, kind, ())
        assert side.slack.per_day == schedule.minutes_per_day == 480
        assert all(it.slack_days is None for it in side.items)
        assert raised.value.reason not in _carried(side)


# --- G35: what enters a document ----------------------------------------------------------------

_SENTINELS = {
    tag: f"SENTINEL-{tag.upper()}-9b27"
    for tag in (
        "Title",
        "Subject",
        "Author",
        "Company",
        "Manager",
        "Category",
        "Keywords",
        "Comments",
        "Name",
    )
}
_LEFT_OUT = {
    3: "SENTINEL-LEFT-LANE-9b27",
    4: "SENTINEL-LEFT-UNDATED-9b27",
    5: "SENTINEL-LEFT-INACTIVE-9b27",
    6: "SENTINEL-LEFT-REVERSED-9b27",
    7: "SENTINEL-UNDRAWN-TARGET-9b27",
}


def test_no_left_out_name_and_no_property_of_the_file_enters_the_document() -> None:
    """The file's Title, Subject, Author, Company, Manager, Category, Keywords, Comments and
    project-level Name (G35 as amended, attack SK2-05), and the name of every task ``select()``
    leaves out — an undrawn target's too (G49) — enter no document: not a field, not a sentence,
    not the repr. Task 0 is named after the Title, as MPXJ writes the project summary task (19 of
    the 29 fixtures), and is not flagged. The page alone names the left-out tasks
    (``left_out_named``), from the schedule the document holds.

    Seen red: under the left-out names written into ``problems``; the Title put into a sentence;
    and the Author put into a sentence (a reader that keeps it, a document that writes it)."""
    head = "".join(f"<{tag}>{text}</{tag}>" for tag, text in _SENTINELS.items())
    data = _document(
        _task(0, MON[0], FRI[1], "<Summary>1</Summary>", name=_SENTINELS["Title"], flagged=False)
        + _task(1, *MON, name="Drawn one")
        + _task(2, *TUE, _link(1), name="Target task")
        + _task(3, *WED, lane="", name=_LEFT_OUT[3])
        + _task(4, name=_LEFT_OUT[4])
        + _task(5, *WED, "<Active>0</Active>", name=_LEFT_OUT[5])
        + _task(6, THU[0], TUE[1], name=_LEFT_OUT[6])
        + _task(7, *THU, _link(2), lane="", name=_LEFT_OUT[7]),
        head=head,
    )
    schedule = sr.read_mspdi(data, "properties.xml")
    assert schedule.title == _SENTINELS["Title"]  # the file carries what the test guards
    timeline = ls.document(schedule, MAP, source="properties.xml", digest=ls.digest(data))
    assert {name for _uid, name, _kind in ls.left_out_named(timeline)} == set(_LEFT_OUT.values())
    prior, current = ls.adopt(timeline, None), ls.adopt(timeline, None)
    undrawn_pair = ls.retarget(prior, current, 7)
    drawn_pair = ls.retarget(prior, current, 2)
    for doc in (timeline, *undrawn_pair, *drawn_pair):
        text = _carried(doc)
        leaked = [s for s in (*_SENTINELS.values(), *_LEFT_OUT.values()) if s in text]
        assert leaked == []
        assert all(f"Unique ID {uid}" in doc.problems[0] for uid in _LEFT_OUT)
    assert drawn_pair[1].slack is not None and drawn_pair[1].slack.target_name == "Target task"


def test_a_duration_extra_is_shown_by_display_g35s_named_exception() -> None:
    """An extra's value is stage A's ``display()``: 900 minutes on an 8-hour day is ``1.88 d``
    (900 / 480 = 1.875, two decimals, half up) where the product's tables show 1.9 (one decimal, a
    float rounded half to even) — G35's NAMED Law-2 exception (attack SK1-07). Every selected
    field as ``(key, shown value)``, ``""`` where the task stores none; the labels once, in
    ``extra_fields``; the percent the stored one, 0 when the file stores none.

    Seen red: under an extra shown as the file stores it (``value()``: ``PT15H0M0S``)."""
    data = _document(
        _task(
            1,
            *MON,
            "<Duration>PT15H0M0S</Duration><PercentComplete>45</PercentComplete>",
            _ext(TEXT2, "Phase 1"),
        )
        + _task(2, *TUE)
    )
    mapping = sr.FieldMapping(LANE, FLAG, ("std:Duration", "std:% Complete", PHASE))
    doc = _derive(data, mapping)
    # RE-PINNED BY NAME (lane R, R3: E-11-F2, R-91, R-180 Q3 — a duration extra's heading names
    # the day its ``d`` is counted in; the values below do not move). Was:
    #     ("std:Duration", "Duration"),
    assert doc.extra_fields == (
        ("std:Duration", "Duration (d = 8 h)"),
        ("std:% Complete", "% Complete"),
        (PHASE, "Phase (Text2)"),
    )
    assert [it.extras for it in doc.items] == [
        (("std:Duration", "1.88 d"), ("std:% Complete", "45%"), (PHASE, "Phase 1")),
        (("std:Duration", ""), ("std:% Complete", ""), (PHASE, "")),
    ]
    assert [it.percent for it in doc.items] == [45.0, 0.0]
    assert round(900 / 480, 1) == 1.9  # the product's rounding, beside which 1.88 is named


def test_a_documents_problems_and_notes_are_one_function_of_what_the_record_carries() -> None:
    """A schedule document's ``problems`` and ``notes`` are ONE function of what its record carries
    — the mapping's keys, the left-out ``(Unique ID, kind)`` pairs and the number of rows drawn —
    the function a restore calls (B4), so a restored document says what the live one said. Counts
    are of DISTINCT tasks, Unique IDs only, ten spelled out at most; the reader's own
    ``Schedule.notes`` are the page's, never a document's (G23 as amended, attack SK1-02).

    Seen red: under a document that adds the reader's notes to its own; one that builds its
    sentences with a second function (counting a task left out for two reasons twice); and a
    function that counts entries, not tasks."""
    assert list(inspect.signature(ls.schedule_sentences).parameters) == [
        "mapping",
        "left_out",
        "drawn",
    ]
    twelve = "".join(_task(10 + n, *MON, lane="") for n in range(12))
    data = _document(
        _task(1, *MON)
        + _task(3, *TUE, lane="")
        + _task(5, *TUE, "<Active>0</Active>", lane="")
        + _task(6, *WED)
    )
    noted = next(relative for relative in CORPUS if _read(relative).notes)
    docs = [
        _derive(data, sr.FieldMapping()),
        _derive(data, sr.FieldMapping(lane=LANE)),
        _derive(data, sr.FieldMapping(include=FLAG)),
        _derive(data),
        _derive(data, sr.FieldMapping(lane=LANE, include=WIDER)),
        _derive(_chain()),
        _derive(_document(twelve)),
        ls.document(_read(noted), _population(_read(noted)), source="noted.xml", digest="d"),
    ]
    for doc in docs:
        assert (doc.problems, doc.notes) == ls.schedule_sentences(
            doc.mapping, doc.left_out, len(doc.items)
        )
        _says_nothing_false(doc)
    assert docs[3].left_out == ((3, "lane"), (5, "lane"), (5, "inactive"))
    assert docs[3].problems == (
        "2 flagged tasks left out: Unique ID 3 (no swimlane value) and Unique ID 5 "
        "(no swimlane value; inactive).",
    )
    assert docs[4].notes == (NONE_FLAGGED,) and docs[4].problems == ()
    assert (docs[5].problems, docs[5].notes) == ((), ())
    assert docs[6].problems == (
        "12 flagged tasks left out: "
        + ", ".join(f"Unique ID {10 + n} (no swimlane value)" for n in range(10))
        + " and 2 more.",
    )
    reader_notes = set(_read(noted).notes)
    assert reader_notes and not reader_notes & {*docs[7].notes, *docs[7].problems}


# --- G36: the digest and the held schedule ------------------------------------------------------


def test_the_same_bytes_give_the_same_digest_and_the_held_schedule_object() -> None:
    """The digest is the SHA-256 of the uploaded bytes; the same bytes read twice give two
    ``Schedule`` objects whose documents are EQUAL and hash alike (equality never walks the
    schedule); ``find_schedule`` gives the held object of a digest — the first in the order
    given — and never matches a restored document's empty digest.

    Seen red: under a ``find_schedule`` that ignores the digest (the first schedule held), and one
    that matches the empty digest."""
    data, other = _chain(TUE), _chain(WED)
    assert ls.digest(data) == hashlib.sha256(data).hexdigest() != ls.digest(other)
    first, again = _derive(data), _derive(data)
    assert first.schedule is not again.schedule
    assert first == again and hash(first) == hash(again)
    assert first != _derive(other)
    unrelated = _derive(other)
    restored = dataclasses.replace(first, schedule=None, schedule_digest="")
    undigested = ls.document(sr.read_mspdi(other, "x.xml"), MAP, source="x.xml", digest="")
    docs = [None, _excel(), restored, undigested, unrelated, again, first]
    assert ls.find_schedule(docs, ls.digest(data)) is again.schedule
    assert ls.find_schedule(docs, ls.digest(other)) is unrelated.schedule
    assert ls.find_schedule(docs, hashlib.sha256(b"never uploaded").hexdigest()) is None
    assert ls.find_schedule(docs, "") is None


# --- Law 2: the values, on the committed SSI pair -----------------------------------------------


def test_each_drawn_items_slack_is_the_engines_on_the_ssi_pair() -> None:
    """The committed SSI pair (the Large Test File and its leveled version), every task drawn (lane
    the WBS, include ``std:Active``), target 152: each drawn item's ``slack_days`` is the product
    ENGINE's ``driving_slack_days`` for that Unique ID (two decimals, half up; a zero ``0.00``) and
    stage A's ``SlackTable.days`` — 783 values a side, ``None`` off the trace.

    Seen red: under a slack taken by row position, not by Unique ID."""
    mapping = sr.FieldMapping(lane="std:WBS", include="std:Active")
    prior, current = (
        ls.adopt(ls.document(_read(rel), mapping, source=Path(rel).name, digest="d"), None)
        for rel in SSI_PAIR
    )
    for doc, relative in zip(ls.retarget(prior, current, 152), SSI_PAIR, strict=True):
        text = _bytes(relative).decode("utf-8-sig", errors="replace")
        engine = compute_driving_slack(parse_mspdi_text(text), 152)
        table = ss.driving_slack(_read(relative), 152)
        assert doc.slack is not None
        assert (doc.slack.refusal, doc.slack.per_day) == ("", table.per_day)
        valued = 0
        for item in doc.items:
            uid = int(item.uid)
            want = engine[uid].driving_slack_days if uid in engine else None
            assert item.slack_days == want == table.days(uid), uid
            if want is not None:
                valued += 1
                assert str(item.slack_days) == str(abs(want) if want == 0 else want)
        assert (valued, len(engine)) == (783, 783)


# --- what cannot be derived ---------------------------------------------------------------------


def test_what_cannot_be_derived_is_refused_by_name_and_a_clear_never_is() -> None:
    """A mapping naming a field this file does not carry, an include field that is no flag, or an
    extra chosen twice is refused by name, so a document's mapping is either incomplete or one the
    file can answer — the ONE sentence function can then tell the two apart from the record alone.
    An Excel list has no fields to remap; a restored document holds no schedule to derive from, so
    a remap, a target SET on it, and a target set beside an Excel list or an empty slot are
    refused. CLEARING a target needs no schedule and is accepted wherever a document holds the
    state (G39 as amended, attack SK2-07); the switches work after a restore.

    Seen red: under a ``document`` that takes a key this file lacks (the mapping is kept and the
    document says "No task of the schedule is flagged")."""
    data = _chain()
    schedule = sr.read_mspdi(data, "plan.xml")
    for wrong in (
        sr.FieldMapping(lane="ext:1", include=FLAG),
        sr.FieldMapping(lane=LANE, include="ext:2"),
        sr.FieldMapping(lane=LANE, include=PHASE),
        sr.FieldMapping(lane=LANE, include=FLAG, extras=("std:Notes",)),
        sr.FieldMapping(lane=LANE, include=FLAG, extras=(PHASE, PHASE)),
    ):
        with pytest.raises(ls.Refused) as raised:
            ls.document(schedule, wrong, source="plan.xml", digest="d")
        said = str(raised.value)
        assert said.endswith(".") and not any(w in said for w in ("Activity", "Swimlane", "Lane A"))
    live = ls.adopt(_derive(data), None)
    targeted = ls.retarget(live, live, 4)[0]
    restored = dataclasses.replace(targeted, schedule=None, schedule_digest="")
    excel = _excel()
    for refused in (
        lambda: ls.remap(excel, MAP),
        lambda: ls.remap(restored, MAP),
        lambda: ls.retarget(restored, live, 4),
        lambda: ls.retarget(excel, live, 4),
        lambda: ls.retarget(None, live, 4),
        lambda: ls.adopt(restored, targeted),
    ):
        with pytest.raises(ls.Refused):
            refused()
    left, right = ls.retarget(excel, targeted, None)
    assert left is excel and right.slack is not None and _state(right) == (None, False, False)
    assert all(it.slack_days is None for it in right.items)
    shown = ls.switch(restored, None, show=True)[0]
    assert _state(shown) == (4, True, False) and shown.items == restored.items
    assert _state(ls.adopt(restored, None)) == (None, False, False)  # nothing to derive: no target


# --- stage B9: a second Compare slot starts from the other slot's fields (D5) ------------------


def test_a_mapping_is_reused_by_key_only_where_this_file_carries_its_fields() -> None:
    """``reuse_mapping`` (stage B9, D5): the other slot's mapping as far as THIS file carries it —
    by KEY, never by a label or an alias — reused only when the file carries the swimlane field and
    the include field as a Yes / No field, the extras it carries kept in their order, the rest
    dropped; anything less is the unmapped state. Whatever it gives, the file derives (a mapping
    that kept a field the file lacks would be refused). Seen red under a reuse that keeps every
    extra, and under one that does not look at the include field's kind."""
    schedule = sr.read_mspdi(_chain(), "plan.xml")
    assert {LANE, PHASE, FLAG, WIDER} <= {field.key for field in schedule.fields}
    unmapped = sr.FieldMapping()
    for given, want in (
        (None, unmapped),
        (unmapped, unmapped),
        (sr.FieldMapping(LANE, ""), unmapped),
        (sr.FieldMapping("", FLAG, (PHASE,)), unmapped),
        (sr.FieldMapping("ext:1", FLAG), unmapped),
        (sr.FieldMapping(LANE, "ext:2"), unmapped),
        (sr.FieldMapping(LANE, PHASE), unmapped),
        (sr.FieldMapping("Swimlane (Text1)", "One Pager (Flag1)"), unmapped),
        (sr.FieldMapping("Text1", "Flag1"), unmapped),
        (sr.FieldMapping(LANE, FLAG), sr.FieldMapping(LANE, FLAG)),
        (
            sr.FieldMapping(LANE, FLAG, ("ext:1", PHASE, "std:Notes", WIDER, "Phase")),
            sr.FieldMapping(LANE, FLAG, (PHASE, WIDER)),
        ),
        (sr.FieldMapping(PHASE, WIDER, (LANE,)), sr.FieldMapping(PHASE, WIDER, (LANE,))),
    ):
        got = ls.reuse_mapping(schedule, given)
        assert got == want, given
        ls.document(schedule, got, source="plan.xml", digest="d")  # never refused
