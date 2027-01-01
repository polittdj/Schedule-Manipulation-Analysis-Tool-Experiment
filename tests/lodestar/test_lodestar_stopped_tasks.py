"""A task whose recorded work STOPPED, and one whose records could not be read: what each one's done
part is, and which drawn bars the studio PAGE — nothing that leaves it — names, and why.

The rule since LODESTAR 2.9 (R-A193-5 to 9; ``web.lodestar_schedule.unshaded_why``, read by
``_done_part`` and by the page): a stopped task keeps its done part, which the slide draws on the
pieces the work was done in (``tests/reports/test_onepager_splits.py``), and the page has nothing to
say of it. A task whose segments the reader WITHHELD (``SchedTask.segments_withheld``) is given NO
done part, and is named.

Lead note: LODESTAR 2.5.0 to 2.8.1 (C'; rulings R-80, R-84 (1), R-86, R-90) drew no stop, so a task
with a segment other than the last ENDING before the DRAWN done point — the bar's start date plus
the ``k`` whole days its shading reaches; the finish date for a complete task — was given no done
part either, and the page named it. ``WANT_2_8_1`` keeps that rule's answers, asked with that
version's rules put back.

The oracles, none of them the module's output:

* hand arithmetic on a hand-written schedule (built here, no fixture file): March 2025, Monday the
  3rd to Friday the 21st, a week worked, a week booked with no work, a week worked; every done
  part and done point below is worked out by hand in the comments;
* ``splits_oracle.MPXJ_W`` — MPXJ's ``getWorkSplits`` on the committed ``.mpp`` — says where each
  task of the reference schedules stops; the file's own Start, Stop, Finish and percent say where
  its done point is (worked here in exact fractions, not by the module's integer arithmetic).

Seen red on 2.8.1's rule: 1, 4 and 12 without a done part, 3 bars named as stopped.
"""

from __future__ import annotations

import dataclasses
import datetime as dt
import gzip
import html
import io
import re
import zipfile
import zlib
from fractions import Fraction
from functools import cache
from pathlib import Path
from xml.sax.saxutils import escape

import pytest
from lodestar_probe import multipart, request, twin_xlsx
from schedule_page import PATH, Server, map_slot
from test_lodestar_studio_schedule_controls import FLAG, FLAG1, LANE, MARKS, NS, TEXT1, TEXT2

from reports import percent_oracle as po
from reports import split_paint
from reports import splits_oracle as so
from reports.test_onepager_progress_exports import _paint_extents, _render, _ssi_c, _ssi_t
from schedule_forensics.lodestar.server import LodestarState
from schedule_forensics.reports import onepager as op
from schedule_forensics.reports import onepager_compare as oc
from schedule_forensics.reports import schedule_read as sr
from schedule_forensics.reports import session_payload as sp
from schedule_forensics.web import lodestar_schedule as ls
from schedule_forensics.web.onepager_compare import onepager_compare_deck

REPO = Path(__file__).resolve().parents[2]
FIXTURES = REPO / "tests" / "fixtures"
#: The committed twin of the operator's schedule (``Large_Test_File.mpp``'s conversion) and the
#: conversion of ``Large Test File.mpp`` the F3 export pins draw (attack PA1, P3).
TWIN_XML = FIXTURES / "golden" / "ssi_uid152" / "Large_Test_File.mspdi.xml.gz"
LTF_XML = FIXTURES / "golden" / "fuse_ltf" / "Large_Test_File.mspdi.xml.gz"
LTF = "00_REFERENCE_INTAKE/mpp/Large Test File.mpp"
#: The conversion of ``Hard_File_updated2.mpp``: its UID 187, 100 % complete, records no work from
#: 08:00 to 17:00 of Wednesday 2026-08-12, a whole working day of its calendar (the first verifier's
#: F1, lead ruling R-99) — split in the table since R-99, so its bar is shaded no more.
HARD2_XML = FIXTURES / "golden" / "fuse_hardfile" / "Hard_File_updated2.mspdi.xml.gz"
HARD2 = "00_REFERENCE_INTAKE/mpp/Hard_File_updated2.mpp"
#: The four bars the operator showed split (MS Project's screenshot, 2026-12-10).
SHOWN = (6997, 5541, 5540, 5543)
MAP = sr.FieldMapping(lane=LANE, include=FLAG)
#: A sentinel in a field nobody selects: it may reach nothing.
SENTINEL = "ZQXREMARKQZX<b>&\"'"
#: The names of a stopped and a withheld task that are NOT drawn (unflagged): never named.
UNDRAWN = ("ZQXUNDRAWNSTOPQZX", "ZQXUNDRAWNHELDQZX")
#: A token in a DRAWN stopped task's name: on the slide (a positive control for every grep).
DRAWN_TOKEN = "ZQXSTOPPEDDRAWNQZX"
#: The page's words (R-90 (3), the default the operator may change at close-out). Lead note: the
#: sentence of the stopped bars ("... LODESTAR does not draw work stoppages yet.") went with
#: LODESTAR 2.9, which draws them.
UNREAD_WORDS = (
    "bars are drawn without shading: the file's records of the work on them could not be read."
)

_HOURS = (
    "<WorkingTimes><WorkingTime><FromTime>08:00:00</FromTime><ToTime>12:00:00</ToTime>"
    "</WorkingTime><WorkingTime><FromTime>13:00:00</FromTime><ToTime>17:00:00</ToTime>"
    "</WorkingTime></WorkingTimes>"
)
_WEEK = "".join(
    f"<WeekDay><DayType>{day}</DayType><DayWorking>{int(2 <= day <= 6)}</DayWorking>"
    f"{_HOURS if 2 <= day <= 6 else ''}</WeekDay>"
    for day in range(1, 8)
)
_DEFS = "".join(
    f"<ExtendedAttribute><FieldID>{fid}</FieldID><FieldName>{raw}</FieldName><Alias>{alias}"
    "</Alias></ExtendedAttribute>"
    for fid, raw, alias in (
        (TEXT1, "Text1", "Swimlane"),
        (TEXT2, "Text2", "Remark"),
        (FLAG1, "Flag1", "One Pager"),
    )
)


def _at(day: int, clock: str = "08:00") -> str:
    """Day ``day`` of March 2025 at ``clock``, as MSPDI writes it (past the 31st: into April,
    May, ...)."""
    return f"{dt.date(2025, 2, 28) + dt.timedelta(days=day)}T{clock}:00"


def _block(kind: int, start: str, finish: str, value: str = "PT40H0M0S") -> str:
    """One time-phased block: ``kind`` 2 actual work, 1 remaining."""
    return (
        f"<TimephasedData><Type>{kind}</Type><UID>1</UID><Start>{start}</Start>"
        f"<Finish>{finish}</Finish><Unit>2</Unit><Value>{value}</Value></TimephasedData>"
    )


#: The 6997 shape: the first week worked, the second booked with no work (no block), the third
#: worked — two segments, 03-03 .. 03-07 and 03-17 .. 03-21: a stop of five working days.
STOPPED = (_block(2, _at(3), _at(7, "17:00")), _block(1, _at(17), _at(21, "17:00")))
#: The same three weeks with no stop: the hole is a weekend (one segment).
WHOLE = (_block(2, _at(3), _at(7, "17:00")), _block(1, _at(10), _at(21, "17:00")))
#: A reversed block (its Finish before its Start): the reader WITHHOLDS the task's segments.
REVERSED = (_block(2, _at(7, "17:00"), _at(3)), _block(1, _at(17), _at(21, "17:00")))
#: Work recorded a week past the task's Finish: WITHHELD too.
OUTSIDE = (_block(2, _at(3), _at(7, "17:00")), _block(1, _at(24), _at(28, "17:00")))
#: Nine weeks later (63 days): a task of May, 05-05 .. 05-23.
LATE = 63

#: The plan: Unique ID -> (name, percent, Stop, blocks, flagged). Every bar runs 2025-03-03 08:00
#: .. 03-21 17:00: drawn over 18 calendar days, 441 hours long (18 days and 9 hours).
PLAN: dict[int, tuple[str, int, str, tuple[str, ...], bool]] = {
    1: (f"{MARKS} {DRAWN_TOKEN}", 50, _at(12, "17:00"), STOPPED, True),  # a stop before it
    2: ("At the done point", 25, _at(7, "17:00"), STOPPED, True),  # the stop BEGINS there
    3: ("Before the stop", 10, _at(5, "17:00"), STOPPED, True),  # the stop comes later
    4: ("Complete, stopped", 100, _at(21, "17:00"), STOPPED, True),
    5: (f"{MARKS} again", 50, _at(12, "17:00"), REVERSED, True),  # withheld
    6: ("No blocks", 50, _at(12, "17:00"), (), True),
    7: ("A weekend only", 50, _at(12, "17:00"), WHOLE, True),
    8: (UNDRAWN[0], 50, _at(12, "17:00"), STOPPED, False),
    9: (UNDRAWN[1], 50, _at(12, "17:00"), REVERSED, False),
    10: ("Complete, withheld", 100, _at(21, "17:00"), OUTSIDE, True),
    11: ("Not started, withheld", 0, "", REVERSED, True),
    12: ("Rounded past the stop", 50, _at(7, "23:00"), STOPPED, True),
}
#: BY HAND, k = floor(18 * hours_done / 441 + 1/2) (half up), the done point 03-03 + k days:
#: 1: Stop 03-12 17:00 is 225 h in: 18 * 225 / 441 = 9.18 -> k = 9, 0.5, done point 03-12.
#: 2: 03-07 17:00, 105 h: 4.29 -> k = 4, 4/18 = 0.222222, done point 03-07.
#: 3: 03-05 17:00, 57 h: 2.33 -> k = 2, 0.111111, done point 03-05.
#: 12: 03-07 23:00, 111 h: 18 * 111 / 441 = 4.53 -> k = 5, 5/18 = 0.277778, done point 03-08 —
#:    the Stop's DATE is 03-07, the drawn done point 03-08 (R-90: the drawn one decides).
#: 4, 10: complete, 1.0, done point 03-21. 5, 6, 7: as 1. 11: not started, nothing.
#: TODAY is each task's answer before C' (one run of work assumed).
TODAY = {
    1: 0.5,
    2: 0.222222,
    3: 0.111111,
    4: 1.0,
    5: 0.5,
    6: 0.5,
    7: 0.5,
    10: 1.0,
    11: None,
    12: 0.277778,
}
#: 5 and 10 are withheld -> None; every other task has its own answer, stopped (1 to 4, 12) or not
#: (6, no blocks; 7, a weekend hole, one segment); 11 had nothing to lose.
WANT = {**TODAY, 5: None, 10: None}
#: ...as LODESTAR 2.5.0 to 2.8.1 answered. The segments are 03-03 .. 03-07 and 03-17 .. 03-21, so
#: the first ENDS 03-07: before the done point of 1 (03-12), 4 (03-21) and 12 (03-08) -> None; not
#: before 2's (03-07: the stop begins there) nor 3's (03-05).
WANT_2_8_1 = {**WANT, 1: None, 4: None, 12: None}
#: Why, for each DRAWN task that loses its shading (and for no other task).
#: Lead note: 1, 4 and 12 were here too, as stopped before their done point.
WHY = {5: sr.SEGMENTS_REVERSED, 10: sr.SEGMENTS_OUTSIDE}
#: ...and the withheld task at 0 % (LODESTAR 2.9, R-A193-13): nothing to lose, but a solid bar now
#: says the file records no stop, which cannot be said of it.
IDLE = {11: sr.SEGMENTS_REVERSED}
IDLE_WORDS = "Marco could not read where work stops on this bar."


def plan_xml(
    plan: dict[int, tuple[str, int, str, tuple[str, ...], bool]] = PLAN,
    may: frozenset[int] = frozenset(),
) -> bytes:
    """The plan as MS Project XML; the tasks of ``may`` run nine weeks later, the rest in March."""

    def task(uid: int, name: str, pct: int, stop: str, flagged: bool) -> str:
        late = LATE if uid in may else 0
        parts = [
            f"<UID>{uid}</UID><ID>{uid}</ID><Name>{escape(name)}</Name>",
            f"<Start>{_at(3 + late)}</Start><Finish>{_at(21 + late, '17:00')}</Finish>",
            f"<PercentComplete>{pct}</PercentComplete>",
            f"<Stop>{stop}</Stop>" if stop else "",
            f"<ExtendedAttribute><FieldID>{TEXT1}</FieldID><Value>Build</Value>"
            "</ExtendedAttribute>",
            f"<ExtendedAttribute><FieldID>{TEXT2}</FieldID><Value>{escape(SENTINEL)}</Value>"
            "</ExtendedAttribute>",
            f"<ExtendedAttribute><FieldID>{FLAG1}</FieldID><Value>1</Value></ExtendedAttribute>"
            if flagged
            else "",
        ]
        return f"<Task>{''.join(parts)}</Task>"

    tasks = "".join(task(u, n, p, s, f) for u, (n, p, s, _b, f) in plan.items())
    bookings = "".join(
        f"<Assignment><UID>{u}</UID><TaskUID>{u}</TaskUID><ResourceUID>-65535</ResourceUID>"
        f"{''.join(blocks)}</Assignment>"
        for u, (*_x, blocks, _f) in plan.items()
        if blocks
    )
    return (
        f'<?xml version="1.0" encoding="UTF-8"?><Project {NS}><Name>stopped</Name>'
        f"<StartDate>{_at(3)}</StartDate><MinutesPerDay>480</MinutesPerDay>"
        f"<CalendarUID>1</CalendarUID><ExtendedAttributes>{_DEFS}</ExtendedAttributes>"
        f"<Calendars><Calendar><UID>1</UID><Name>Standard</Name><IsBaseCalendar>1</IsBaseCalendar>"
        f"<WeekDays>{_WEEK}</WeekDays></Calendar></Calendars><Tasks>{tasks}</Tasks>"
        f"<Assignments>{bookings}</Assignments></Project>"
    ).encode()


#: The plan with no work blocks at all: nothing is stopped, nothing withheld.
QUIET = {uid: (*spec[:3], (), spec[4]) for uid, spec in PLAN.items()}


def _derive(data: bytes) -> op.OnePagerDoc:
    return ls.document(sr.read_mspdi(data, "plan.xml"), MAP, source="plan.xml", digest="d")


# --- the rule, by hand ------------------------------------------------------------------------


def test_the_reader_gives_the_plan_the_segments_the_cases_rest_on() -> None:
    """The premise of every case below, read off the reader (S1): the STOPPED tasks are split
    in two, the reversed and outside ones withheld, 6 and 7 one run of work."""
    tasks = {t.uid: t for t in sr.read_mspdi(plan_xml(), "plan.xml").tasks}
    two = (
        (dt.datetime(2025, 3, 3, 8), dt.datetime(2025, 3, 7, 17)),
        (dt.datetime(2025, 3, 17, 8), dt.datetime(2025, 3, 21, 17)),
    )
    assert {uid for uid, t in tasks.items() if t.segments == two} == {1, 2, 3, 4, 8, 12}
    assert {uid: t.segments_withheld for uid, t in tasks.items() if t.segments_withheld} == {
        5: sr.SEGMENTS_REVERSED,
        9: sr.SEGMENTS_REVERSED,
        10: sr.SEGMENTS_OUTSIDE,
        11: sr.SEGMENTS_REVERSED,
    }
    assert tasks[6].segments == tasks[7].segments == ()


# lead note: RENAMED (LODESTAR 2.9). Was:
#     test_a_bar_whose_work_stops_before_its_drawn_done_point_is_not_shaded
def test_a_stopped_bar_keeps_its_done_part_and_a_withheld_one_has_none() -> None:
    """Each drawn task's done part is the hand-worked WANT: None wherever the segments are withheld
    (5, 10), and the share of the bar everywhere else, wherever the work stopped. A complete task
    keeps its check (4, 10). Red on 2.8.1's rule: 1, 4 and 12 have none."""
    doc = _derive(plan_xml())
    assert {int(it.uid): it.done_part for it in doc.items} == WANT
    assert {int(it.uid) for it in doc.items if op.item_done(it)} == {4, 10}
    for it in doc.items:  # the slide shades exactly the done part, on a schedule's item
        assert op.shade_part(it.milestone, it.percent, it.done_part, True) == WANT[int(it.uid)]


def test_with_the_rules_of_2_8_1_put_back_a_stop_before_the_done_point_unshades(
    as_2_8_1: None,
) -> None:
    """The byte pins' own helper gives 2.8.1's answers, worked by hand — and no stop shows."""
    doc = _derive(plan_xml())
    assert {int(it.uid): it.done_part for it in doc.items} == WANT_2_8_1
    lays = op.build_deck(doc.items, dt.date(2025, 3, 12), "T", derived=doc.derived).pages
    assert [p.pieces for lay in lays for p in lay.items] == [None] * len(WANT)


def test_the_one_helper_answers_why_for_the_slide_and_the_page_alike() -> None:
    """``unshaded_why`` names exactly the tasks whose records could not be read — drawn or not (9
    is flagged off, so no slide draws it; the rule still holds of it) — and ``_done_part`` is None
    for each of them and its own answer for every other task."""
    tasks = {t.uid: t for t in sr.read_mspdi(plan_xml(), "plan.xml").tasks}
    why = {uid: ls.unshaded_why(t) for uid, t in tasks.items() if ls.unshaded_why(t)}
    # lead note: 11 joined with LODESTAR 2.9 (WAS ``{**WHY, 8: …, 9: …}``), its done part unmoved;
    # 1, 4, 8 and 12 (stopped) left with it: a stop is drawn now
    assert why == {**WHY, **IDLE, 9: sr.SEGMENTS_REVERSED}
    for uid, task in tasks.items():
        assert ls._done_part(task) == (None if uid in why else TODAY.get(uid, 0.5)), uid


def test_a_schedule_with_no_stopped_task_keeps_every_done_part() -> None:
    """With no work blocks, nothing is withheld: every task has its own done part."""
    doc = _derive(plan_xml(QUIET))
    assert {int(it.uid): it.done_part for it in doc.items} == TODAY


def test_an_in_progress_bar_shaded_to_its_whole_length_is_done_through_its_finish_date() -> None:
    """The in-progress bar whose shading rounds to EVERY drawn day (k = days): its done part is the
    whole bar, stopped or not. BY HAND: 99 %, Stop 03-21 17:00 = the Finish, 441 of 441 hours: k =
    floor(18 * 441 / 441 + 1/2) = 18 = the bar's 18 calendar days.

    Lead note: a stopped one (1) had none until LODESTAR 2.9 (its first segment ends 03-07, before
    03-21); with 2.8.1's rules put back it has none again."""
    whole = {
        1: ("Whole bar, stopped", 99, _at(21, "17:00"), STOPPED, True),
        2: ("Whole bar, one run", 99, _at(21, "17:00"), WHOLE, True),
    }
    doc = _derive(plan_xml(whole))
    assert {int(it.uid): it.done_part for it in doc.items} == {1: 1.0, 2: 1.0}
    assert [len(it.pieces) for it in doc.items] == [2, 0]
    tasks = {t.uid: t for t in sr.read_mspdi(plan_xml(whole), "plan.xml").tasks}
    assert ls.unshaded_why(tasks[1]) == ls.unshaded_why(tasks[2]) == ""


# --- the reference schedules, against MPXJ's table --------------------------------------------


@cache
def _read(path: Path) -> sr.Schedule:
    return sr.read_mspdi(gzip.decompress(path.read_bytes()), path.name)


def _done_point(task: sr.SchedTask) -> dt.date | None:
    """The DRAWN done point by R-90's words, in exact fractions: complete -> the finish date;
    else the start date plus k = the share (Stop - Start) / (Finish - Start) of the bar's
    calendar days, rounded half up — and None where nothing is shaded today."""
    if task.summary or task.milestone or not task.percent or task.percent <= 0:
        return None
    assert task.start is not None and task.finish is not None
    if task.percent >= 100:
        return task.finish.date()
    stop = sr._parse_datetime(sr.value(task, "std:Stop") or None)
    if stop is None or stop <= task.start or task.finish <= task.start:
        return None
    days = (task.finish.date() - task.start.date()).days
    share = Fraction((stop - task.start) / dt.timedelta(microseconds=1)) / Fraction(
        (task.finish - task.start) / dt.timedelta(microseconds=1)
    )
    if days == 0:
        return task.finish.date() if share >= Fraction(1, 2) else None
    k = int(share * days + Fraction(1, 2))  # floor of a non-negative fraction: half up
    if k <= 0:
        return None
    return task.start.date() + dt.timedelta(days=min(k, days))


def _stopped_before_done(entry: so.OracleFile, task: sr.SchedTask) -> bool:
    """Whether MPXJ's table ENDS a segment of ``task``, other than the last, on a date strictly
    before the drawn done point: its shading then lies on more than one piece."""
    done = _done_point(task)
    if done is None or task.uid in entry.withheld:
        return False
    ends = [
        dt.date.fromisoformat(seg.split("/")[1][:10]) for seg in entry.segments.get(task.uid, ())
    ]
    return any(end < done for end in ends[:-1])


#: table -> the Unique IDs that must be among the bars whose shading crosses a stop
_WITNESSES = {so.TWIN: SHOWN, LTF: (3948,), HARD2: (187,)}


@pytest.mark.parametrize(
    ("path", "table"),
    [(TWIN_XML, so.TWIN), (LTF_XML, LTF), (HARD2_XML, HARD2)],
    ids=["twin", "large-test-file", "hard-file-updated2"],
)
def test_a_reference_schedules_done_parts_are_the_done_points_but_where_the_table_withholds(
    path: Path, table: str
) -> None:
    """On the committed conversions of three reference ``.mpp`` files, every task flagged to be
    drawn: a task has no shading EXACTLY where MPXJ's table withholds it (or nothing is done) —
    and every other one's done part is the done point's own ``k / days``, those among them whose
    work stopped before it: the operator's four bars on the twin, 3948 on ``Large Test File``, 187
    on ``Hard_File_updated2`` (complete; its one-day stop at 08:00 to 17:00 of a Wednesday, R-99).

    Lead note: until LODESTAR 2.9 those stopped ones had none (the test was
    ``..._unshaded_bars_are_the_tables``); WHERE each is shaded is ``test_onepager_splits.py``'s."""
    schedule = _read(path)
    doc = ls.document(
        schedule, sr.FieldMapping(lane="std:Name", include="std:Active"), source="x", digest="d"
    )
    tasks = {str(t.uid): t for t in schedule.tasks}
    black = po.black(gzip.decompress(path.read_bytes()))
    withheld, stopped = [], []
    for it in doc.items:
        task = tasks[it.uid]
        if task.summary:
            # lead note (2026-12-28, ADR-0598): WAS None, as nothing done; since 3.1.0 a summary's
            # part is held to the file's own XML by test_lodestar_summary_black.py
            assert it.uid in black, task.uid
            continue
        done = _done_point(task)
        if done is None or task.uid in so.MPXJ_W[table].withheld:
            withheld += [task.uid] if done is not None else []
            assert it.done_part is None, task.uid
            continue
        assert task.start is not None and task.finish is not None
        days = (task.finish.date() - task.start.date()).days
        k = (done - task.start.date()).days
        assert it.done_part == (1.0 if k >= days else round(k / days, 6)), task.uid
        if _stopped_before_done(so.MPXJ_W[table], task):
            assert len(it.pieces) > 1, task.uid
            stopped.append(task.uid)
    assert set(_WITNESSES[table]) <= set(stopped), stopped
    assert withheld == ([210] if table == HARD2 else []), withheld
    print(table, "stopped before their done point:", sorted(stopped))


def test_the_operator_s_bar_6997_is_shaded_to_its_stop_and_not_across_nine_weeks_with_no_work() -> (
    None
):
    """R-80's witness, by hand: 6997 runs 2024-11-01 08:00 .. 2025-03-14 17:00, 133 calendar
    days; its Stop 2025-02-07 17:00 is 98 days 9 hours in, of 133 days 9 hours: 133 * 2361 /
    3201 = 98.1 -> k = 98: 98/133 = 0.736842, to 2025-02-07. The file records no work 2024-11-04
    .. 2025-01-03, and the slide shades none of it: its first piece whole, then 2025-01-06 .. 02-07.

    Lead note: LODESTAR 2.5.0 to 2.8.1 gave it no done part (the ruling: no gap was drawn)."""
    (task,) = [t for t in _read(TWIN_XML).tasks if t.uid == 6997]
    assert task.segments[0][1].date() == dt.date(2024, 11, 1)
    assert _done_point(task) == dt.date(2025, 2, 7)
    assert ls._done_part(task) == 0.736842 and ls.unshaded_why(task) == ""
    doc = ls.document(
        _read(TWIN_XML),
        sr.FieldMapping(lane="std:Name", include="std:Active"),
        source="x",
        digest="d",
    )
    items = [i for i in doc.items if i.uid == "6997"]
    (lay,) = op.build_deck(items, dt.date(2025, 2, 7), "T", derived=doc.derived).pages
    (p,) = lay.items
    t0, t1 = dt.date.fromisoformat(lay.t0), dt.date.fromisoformat(lay.t1)

    def day(x: float) -> float:
        return (x - lay.x0) / (lay.x1 - lay.x0) * (t1 - t0).days

    assert p.shaded[0] == p.pieces[0] and len(p.shaded) == 2
    assert day(p.pieces[0][0]) == pytest.approx((dt.date(2024, 11, 1) - t0).days)
    assert day(p.shaded[1][0]) == pytest.approx((dt.date(2025, 1, 6) - t0).days)
    assert day(p.shaded[1][1]) == pytest.approx((dt.date(2025, 2, 7) - t0).days)


#: S0's table entry of the CURRENT document the SSI slides of the export tests shade
#: (``reports/test_onepager_progress_exports.py``'s SSI-T and SSI-C: the committed leveled twin,
#: windowed 2025-01-01 .. 06-30).
LEVELED = "00_REFERENCE_INTAKE/mpp/Large Test File Leveled.mpp"
#: The two bars C' took off that file's ``SSI_SPANS`` (lead ruling R-95 (3)) -> the END date of
#: the first segment the table records, BY HAND before the drawn done point 2025-02-07 of each:
#: 3849 (97 %) 2023-01-02 08:00 .. 2025-03-14 11:20, Stop 2025-02-07 17:00: 66301200 / 69304800 *
#: 802 = 767.24 -> k 767, 2023-01-02 + 767 d = 2025-02-07; 3858 (70 %) 2024-09-26 08:00 ..
#: 2025-03-14 11:20, same Stop: 11610000 / 14613600 * 169 = 134.26 -> k 134, 2024-09-26 + 134 d
#: = 2025-02-07.
SSI_STOPPED = {"3849": "2024-09-27", "3858": "2024-11-01"}
#: Two bars those slides still shade AND mark (the positive control of the grep below).
SSI_SHADED = ("6673", "7199")


@pytest.mark.parametrize("case", ["SSI-T", "SSI-C"])
@pytest.mark.parametrize("fmt", ["pptx", "pdf"])
def test_the_ssi_slides_shade_3849_and_3858_on_their_pieces_alone(fmt: str, case: str) -> None:
    """R-95 (3): on the windowed SSI slides — Timeline and Compare, as the export tests draw them
    — 3849 and 3858 are drawn (their ``Activity:`` bar is painted) in pieces, because S0's table
    ends a segment of each strictly before its drawn done point (``SSI_STOPPED``, by hand), and
    carry their ``Done part:`` in the PPTX and in the PDF like 6673 and 7199, which the table does
    not split: one finished run on each piece the work reached, none on a stop. The ``Done mark:``
    stands only where the done point lies inside a piece (3849's lies in a stop).

    Lead note: RENAMED (LODESTAR 2.9). Was ``..._paint_no_done_part_and_no_done_mark_on_3849_and_
    3858``: a stop could not be drawn, so R-95 left both unshaded."""
    for uid, end in SSI_STOPPED.items():
        first_end = so.MPXJ_W[LEVELED].segments[int(uid)][0].split("/")[1]
        assert first_end[:10] == end and dt.date.fromisoformat(end) < dt.date(2025, 2, 7)
    assert not {int(u) for u in SSI_SHADED} & set(so.MPXJ_W[LEVELED].segments)
    lay = (_ssi_t if case == "SSI-T" else _ssi_c)()
    drawn = [p for p in lay.items if p.x0 is not None]
    assert all(p.shaded and p.progress_x is None for p in drawn if p.uid in SSI_STOPPED)
    names = {p.uid: p.name for p in drawn if p.uid in {*SSI_STOPPED, *SSI_SHADED}}
    assert set(names) == {*SSI_STOPPED, *SSI_SHADED}
    assert all(sum(p.name == n for p in drawn) == 1 for n in names.values())  # each name once
    data = _render(lay, fmt)
    bars = {s["name"] for s in _paint_extents(fmt, data, "Activity: ")}
    parts = {s["name"] for s in _paint_extents(fmt, data, "Done part: ")}
    marks = {s["name"] for s in _paint_extents(fmt, data, "Done mark: ")}
    painted = split_paint.from_pptx(split_paint.slides(data)[0]) if fmt == "pptx" else None
    painted = painted or split_paint.from_pdf(split_paint.pages(data)[0])
    for uid, name in names.items():
        assert {f"Activity: {name}"} <= bars and {f"Done part: {name}"} <= parts, uid
        # the table: 3849 worked to 2025-01-10 and again from 02-25, so 02-07 lies in a stop
        assert (f"Done mark: {name}" in marks) == (uid != "3849"), uid
        bar = painted.bars[name]
        assert bool(bar.dots) == (uid in SSI_STOPPED) and bar.pieces, uid
        assert 1 <= len(bar.shaded) <= len(bar.pieces), uid
        for a, b in bar.shaded:
            on = [q for q in bar.pieces if q[0] - 0.02 <= a and b <= q[1] + 0.02]
            assert len(on) == 1 and a == pytest.approx(on[0][0], abs=0.02), (uid, a, b)


# --- the Compare slide, the record, the page, the exports and a restore -----------------------


# lead note: RENAMED (LODESTAR 2.9). Was: ..._does_not_shade_a_stopped_current_bar
def test_the_compare_slide_shades_the_current_bar_by_its_done_part() -> None:
    """The Compare slide shades the CURRENT bar by the current document's done part: a withheld
    task is not shaded there either; the others are as on the Timeline."""
    doc = _derive(plan_xml())
    pair = oc.compare_onepager_docs(_derive(plan_xml(QUIET)), doc)
    assert {int(r.uid): oc.current_part(r, True) for r in pair.rows if r.uid} == WANT


def test_the_record_writes_eleven_cells_on_an_unshaded_row() -> None:
    """The record's row of each item: twelve cells where a done part is drawn, eleven where it
    is not (no format change: an unshaded row is written as any unshaded row is)."""
    doc = _derive(plan_xml())
    keys = tuple(key for key, _label in doc.extra_fields)
    widths = {int(it.uid): len(sp._values_row(it, keys)) for it in doc.items}
    assert widths == {uid: 11 if WANT[uid] is None else 12 for uid in WANT}


#: One day worked, 03-03, and the rest booked from 03-17; the same with work that began at 16:00 and
#: ran through the nights to 01:00 of 03-06.
ONE_DAY = (_block(2, _at(3), _at(3, "17:00")), _block(1, _at(17), _at(21, "17:00")))
NIGHTS = (_block(2, _at(3, "16:00"), _at(6, "01:00")), _block(1, _at(17), _at(21, "17:00")))


def test_the_first_piece_starts_at_the_tasks_start_and_not_at_its_first_work_record() -> None:
    """By hand. The task starts on Monday 03-03 and its first work is recorded on Wednesday 03-05;
    it stops from 03-07 to 03-17. An unsplit bar starts at the stored start, so the first piece
    does too: on the slide, in the dates the bar shows on hover, and in the record."""
    blocks = (_block(2, _at(5), _at(7, "17:00")), _block(1, _at(17), _at(21, "17:00")))
    data = plan_xml({1: ("Dig", 0, "", blocks, True)})
    (task,) = sr.read_mspdi(data, "plan.xml").tasks
    assert task.segments[0][0] == dt.datetime(2025, 3, 5, 8), "the control: work begins later"
    doc = _derive(data)
    march = lambda n: dt.date(2025, 3, n)  # noqa: E731
    assert [it.pieces for it in doc.items] == [((march(3), march(7)), (march(17), march(21)))]
    (page,) = op.build_deck(doc.items, march(1), "T", derived=op.FROM_SCHEDULE).pages
    (drawn,) = page.items
    said = [["2025-03-03", "2025-03-07"], ["2025-03-17", "2025-03-21"]]
    assert [list(run) for run in drawn.worked] == said
    rec = sp.build_payload(LodestarState(onepager=doc), "timeline", program="Marco")["lodestar"]
    assert [entry[2] for entry in rec["lists"]["list"]["pieces"]] == [said]


@pytest.mark.parametrize(
    ("blocks", "stop", "want"),
    [
        # 9 of 441 hours: 18 * 9 / 441 = 0.37, day 0; but the first piece was over by then
        (ONE_DAY, _at(3, "17:00"), 0.000001),
        (ONE_DAY, _at(10), round(7 / 18, 6)),  # a Stop in the stop: 168 h, day 6.86 -> 7
        (ONE_DAY, _at(3, "16:59"), None),  # a minute before its end: it was not over
        # 65 of 441 hours: 2.65, day 3; the piece ended on day 3 as well
        (NIGHTS, _at(6, "01:00"), round(3 / 18, 6)),
    ],
)
def test_a_piece_that_was_over_by_the_stop_is_finished_whatever_the_days_round_to(
    blocks: tuple[str, ...], stop: str, want: float | None
) -> None:
    """The second verifier's V2-2. Hours by hand from the task's Start, 03-03 08:00."""
    doc = _derive(plan_xml({1: ("Dig", 1, stop, blocks, True)}))
    (item,) = doc.items
    assert len(item.pieces) == 2 and item.done_part == want


@pytest.mark.parametrize(
    ("blocks", "stop", "days"),
    [
        # 57 of 433 hours is 2.37 of 18 days, day 2; the first piece ended on day 3
        (NIGHTS, _at(6, "01:00"), 3),
        # the second of three: 225 hours, 9.35, day 9; it ended on day 10
        (
            (
                _block(2, _at(3, "16:00"), _at(3, "17:00")),
                _block(2, _at(10), _at(13, "01:00")),
                _block(1, _at(20), _at(21, "17:00")),
            ),
            _at(13, "01:00"),
            10,
        ),
        # the last piece is drawn to the task's Finish, so it was not over: 393 hours, day 16
        (
            (
                _block(2, _at(3, "16:00"), _at(3, "17:00")),
                _block(2, _at(17), _at(20, "01:00")),
            ),
            _at(20, "01:00"),
            16,
        ),
    ],
)
def test_a_piece_that_ends_a_day_later_than_the_days_say_is_finished(
    blocks: tuple[str, ...], stop: str, days: int
) -> None:
    """The bar begins at 16:00 and a piece ends at 01:00, so the whole days round to the day before.
    It was over by the Stop: the done day is the day it ended."""
    data = plan_xml({1: ("Dig", 90, stop, blocks, True)}).replace(
        f"<Start>{_at(3)}</Start><Finish>".encode(),
        f"<Start>{_at(3, '16:00')}</Start><Finish>".encode(),
        1,
    )
    (item,) = _derive(data).items
    assert len(item.pieces) == len(blocks) and item.done_part == round(days / 18, 6)


@pytest.mark.parametrize("fmt", ["pptx", "pdf", "xlsx"])
def test_the_least_done_part_comes_back_from_every_export(fmt: str) -> None:
    s = Server.start()
    try:
        s.drop("plan.xml", plan_xml({1: ("Dig", 1, _at(3, "17:00"), ONE_DAY, True)}))
        map_slot(s, "list")
        assert s.state.onepager is not None
        live = s.state.onepager.items
        assert [i.done_part for i in live] == [0.000001]
        s.drop(f"export.{fmt}", s.export(fmt, "timeline"), kind="restore")
        back = s.state.onepager
        assert back is not None and back.schedule is None
        assert [(i.done_part, i.pieces) for i in back.items] == [
            (i.done_part, i.pieces) for i in live
        ]
    finally:
        s.close()


def _notice(markup: str, which: str = "unshaded") -> str:
    """The page's notice of unshaded bars — or another — ("" when it has none)."""
    found = re.search(
        rf'<div class="aismat-caveat[^"]*" role=alert data-notice="{which}">.*?</ul>', markup, re.S
    )
    return found.group(0) if found else ""


def _named(notice: str) -> list[str]:
    return [html.unescape(li) for li in re.findall(r"<li>(.*?)</li>", notice, re.S)]


def _members(blob: bytes) -> bytes:
    """Every byte an export carries that a reader could find words in: a package's members, or
    a PDF with each of its streams inflated."""
    if blob[:2] == b"PK":
        with zipfile.ZipFile(io.BytesIO(blob)) as z:
            return b"\n".join(z.read(name) for name in z.namelist())
    out = [blob]
    for raw in re.findall(rb"stream\r?\n(.*?)\r?\nendstream", blob, re.S):
        try:
            out.append(zlib.decompress(raw))
        except zlib.error:
            out.append(raw)
    return b"\n".join(out)


def test_the_timeline_page_names_the_drawn_bars_and_nothing_leaves_it() -> None:
    """Through the real routes. The Timeline page says, once: two bars whose records could not be
    read (5, 10), each by Unique ID and name — the five marks arrive as TEXT — and names no
    other: not a stopped bar, which the slide draws (1, 4, 12 — lead note: named until LODESTAR
    2.9), not one with nothing to lose (11), never a task that is not drawn (8, 9). The
    unselected field reaches nothing. None of the notice's words reach any export (each member,
    each PDF stream inflated); a restore of that deck (no schedule) draws the same done parts, and
    names the same bars without the reader's reason (lead note: it said nothing until R-A193-24)."""
    s = Server.start()
    try:
        s.drop("plan.xml", plan_xml())
        map_slot(s, "list")
        live = s.state.onepager
        assert live is not None
        assert [int(it.uid) for it in live.items] == [1, 2, 3, 4, 5, 6, 7, 10, 11, 12]
        markup = s.page("timeline").text
        notice = _notice(markup)
        assert f"2 {UNREAD_WORDS}" in html.unescape(notice), notice
        assert _named(notice) == [
            f"Unique ID 5 — {MARKS} again — not read: {sr.SEGMENTS_REVERSED}",
            f"Unique ID 10 — Complete, withheld — not read: {sr.SEGMENTS_OUTSIDE}",
        ]
        assert "work stop" not in notice.lower()
        assert "<b>'s" not in notice and html.escape(MARKS) in notice
        # LODESTAR 2.9: the withheld bar at 0 % in a notice of its own, never "without shading"
        idle = _notice(markup, "stops-unread")
        assert _named(idle) == [
            f"Unique ID 11 — Not started, withheld — not read: {sr.SEGMENTS_REVERSED}"
        ]
        assert IDLE_WORDS in html.unescape(idle) and "shading" not in idle
        assert [u for u in (*UNDRAWN, "Unique ID 8", "Unique ID 9") if u in markup] == []
        assert "ZQXREMARKQZX" not in markup
        assert live.notes == ls.schedule_sentences(MAP, live.left_out, len(live.items))[1]
        assert not [n for n in live.notes if "shading" in n or "stopped" in n]
        exports = {fmt: s.export(fmt, "timeline") for fmt in ("pptx", "pdf", "xlsx")}
        for fmt, blob in exports.items():
            text = _members(blob)
            assert DRAWN_TOKEN.encode() in text, fmt  # the grep sees the slide's words
            for words in (
                "drawn without shading",
                "work stoppages",
                # lead note: was "work stopped", which the slide's own legend says since LODESTAR
                # 2.9; the notices' words round it are these
                "where work stopped",
                "Work stops that",
                "Work stops the",
                "not read:",
                "could not read where",
            ):
                assert words.encode() not in text, (fmt, words)
            assert b"ZQXREMARKQZX" not in text and not [u for u in UNDRAWN if u.encode() in text]
        slide = zipfile.ZipFile(io.BytesIO(exports["pptx"])).read("ppt/slides/slide1.xml").decode()
        # lead note: was 4 (2, 3, 6 and 7): LODESTAR 2.9 shades a stopped bar too, on its pieces
        # (1, 2, 3, 4 and 12), and says what the dotted line is
        assert slide.count('name="Done part: ') == 7
        assert slide.count('name="Work stopped: ') == 5 and "Dotted: work stopped" in slide
        s.press("/onepager/clear", {})
        s.drop("export.pptx", exports["pptx"], kind="restore")
        back = s.state.onepager
        assert back is not None and back.schedule is None
        assert {it.uid: it.done_part for it in back.items} == {
            it.uid: it.done_part for it in live.items
        }
        # lead note: WAS "" — a bar that is solid for want of a reading was named by nothing here
        assert _named(_notice(s.page("timeline").text)) == [
            f"Unique ID 5 — {MARKS} again — not read",
            "Unique ID 10 — Complete, withheld — not read",
        ]
    finally:
        s.close()


def _both(markup: str) -> list[tuple[str, list[str]]]:
    """Each of the two notices: its sentence, and its lines without the reader's reason."""
    out = []
    for which in ("unshaded", "stops-unread"):
        notice = html.unescape(_notice(markup, which))
        said = " ".join(re.sub(r"<[^>]+>", " ", notice.split("<ul")[0]).split())
        lines = [line.split(" — not read")[0] + " — not read" for line in _named(notice)]
        out.append((said, lines))
    return out


@pytest.mark.parametrize("fmt", ["pptx", "pdf", "xlsx"])
@pytest.mark.parametrize("page", ["timeline", "several", "compare"])
def test_a_restored_slide_names_the_bars_it_names_live(page: str, fmt: str) -> None:
    """R-A193-24, through every door: the same two notices, the same sentences, the same bars by
    Unique ID and name — a Timeline, one of two schedules (each bar with its file's name) and
    Compare's CURRENT, beside other tasks that ARE split. Only the reader's reason is gone. Swap
    then names the other side's. Red until then: a list with one split task said nothing."""
    first = plan_xml({**PLAN, 11: (*PLAN[11][:4], False)})  # 11 not drawn: two bars, not three
    where = "compare" if page == "compare" else "timeline"
    s = Server.start()
    try:
        if page == "compare":
            for slot, data in (("prior", first), ("current", plan_xml())):
                s.drop(f"{slot}.xml", data, slot)
                map_slot(s, slot)
        else:
            s.drop("first.xml", plan_xml())
            map_slot(s, "list")
        if page == "several":
            body, ctype = multipart({"add": "1"}, "second.xml", first)
            head = [("Content-Type", ctype)]
            got = request(s.port, "POST", "/onepager/upload", body=body, headers=head, timeout=60)
            assert got.status == 303 and len(ls.timeline_parts(s.state)) == 2
        live = _both(s.page(where).text)
        assert [len(lines) for _said, lines in live] == ([4, 1] if page == "several" else [2, 1])
        assert all(said for said, _lines in live)
        export = s.export(fmt, where)
        s.press(f"{PATH[where]}/clear", {})
        s.drop(f"export.{fmt}", export, "x" if page == "compare" else "", kind="restore")
        markup = s.page(where).text
        assert _both(markup) == live
        assert sr.SEGMENTS_REVERSED not in markup and "not read:" not in markup
        assert 'data-notice="restored-stops"' not in markup  # the file says where work stopped
        if page == "compare":
            s.press("/onepager-compare/swap", {})
            assert [len(lines) for _said, lines in _both(s.page(where).text)] == [2, 0]
    finally:
        s.close()


def test_the_hard_files_unread_task_is_named_after_a_restore() -> None:
    """The first verifier's V1-1, on the real file: 210 complete and not read beside 187 and 269,
    split. A date window that leaves it off the slide leaves it unnamed; a schedule the session let
    go names it too, from the document.

    Lead note (2026-12-28, ADR-0598): the live page WAS naming 210 alone; since 3.1.0 it names the
    summary 315 before it (40 %, work left undone from its Start). A restore cannot say that."""
    s = Server.start()
    try:
        s.drop("hard.xml", gzip.decompress(HARD2_XML.read_bytes()))
        map_slot(s, "list", lane="std:Critical", include="std:Active")
        live = _both(s.page("timeline").text)
        doc = s.state.onepager
        assert doc is not None
        (held,) = [it for it in doc.items if it.uid == "210"]
        unread = f"Unique ID 210 — {held.name} — not read"
        assert live[0][1][1:] == [unread] and live[0][1][0].startswith("Unique ID 315 — ")
        assert live[1][1] == []
        s.drop("export.pptx", s.export("pptx", "timeline"), kind="restore")
        assert s.state.onepager is not None and s.state.onepager.schedule is None
        (said, lines), idle = _both(s.page("timeline").text)
        title, sentence = said.split(" 1 bar is ")
        assert live[0][0].startswith(f"{title} 1 bar is ") and live[0][0].endswith(sentence)
        assert "could not be read" in sentence and (lines, idle) == ([unread], live[1])
        late = held.finish + dt.timedelta(days=1)
        s.state.onepager_window = (late, late + dt.timedelta(days=60))
        assert _both(s.page("timeline").text) == [("", []), ("", [])]
        assert ls.unshaded_named(dataclasses.replace(doc, schedule=None), [held.key]) == (
            (210, held.name, ""),
        )
    finally:
        s.close()


def test_a_schedule_let_go_past_the_bound_of_eight_still_names_its_unread_bars() -> None:
    """The plan, then eight other files dropped on the same slot, then Undo back to the plan. Nine
    schedules are one more than the session holds, so the plan's own is let go. Its slide must
    still say which bars could not be read: 5 and 10, which lose their shading, and 11, not started
    (typed from the plan, not read off the program). The page names them, and so does the record an
    export writes. Red with the unread tasks dropped along with the schedule."""
    s = Server.start()
    try:
        s.drop("plan.xml", plan_xml())
        map_slot(s, "list")
        for n in range(8):
            s.drop(f"other{n}.xml", plan_xml(QUIET) + f"<!-- {n} -->".encode())
        while s.state.onepager is not None and s.state.onepager.source != "plan.xml":
            s.undo("timeline")
        doc = s.state.onepager
        assert doc is not None and doc.items and doc.schedule_digest
        assert doc.schedule is None, "the control: the plan's schedule was let go"
        shading, idle = _both(s.page("timeline").text)
        assert [line.split(" — ")[0] for line in shading[1]] == ["Unique ID 5", "Unique ID 10"]
        assert [line.split(" — ")[0] for line in idle[1]] == ["Unique ID 11"]
        assert f"2 {UNREAD_WORDS}" in shading[0] and IDLE_WORDS in idle[0]
        rec = sp.build_payload(s.state, "timeline", program="Marco")["lodestar"]
        assert rec["lists"]["list"]["unread"] == ["5", "10", "11"]
    finally:
        s.close()


@pytest.mark.parametrize("stopped", ["current", "prior"])
def test_compare_names_the_current_schedule_s_bars_only(stopped: str) -> None:
    """On Compare only the CURRENT bar is shaded (a ghost never is), so the page names the
    CURRENT schedule's unshaded bars — and says nothing when only the PRIOR has any."""
    s = Server.start()
    try:
        plain, split = plan_xml(QUIET), plan_xml()
        s.drop("March.xml", split if stopped == "prior" else plain, "prior")
        s.drop("April.xml", split if stopped == "current" else plain, "current")
        map_slot(s, "prior")
        map_slot(s, "current")
        notice = _notice(s.page("compare").text)
        if stopped == "prior":
            assert notice == ""
            return
        assert [n.split(" — ")[0] for n in _named(notice)] == [
            f"Unique ID {uid}" for uid in (5, 10)
        ]
        compare = s.export("pptx", "compare")
        assert b"drawn without shading" not in _members(compare)
    finally:
        s.close()


#: What the page says of the PRIOR's outlines (LODESTAR 2.9, the second verifier's V2-1).
PRIOR_WORDS = (
    "Marco could not read where work stopped on this prior outline, so it is drawn whole. "
    "A stop that looks new beside it may not be."
)


def _prior_named(s: Server) -> list[str]:
    return _named(_notice(s.page("compare").text, "prior-stops-unread"))


def test_the_hard_pairs_prior_outline_that_could_not_be_read_is_named() -> None:
    """The second verifier's V2-1, on the real pair: Hard_File_updated2 as PRIOR, _updated as
    CURRENT. 210 moved, and PRIOR's record of its work cannot be read, so its outline is whole for
    want of a reading: named, with the reason, once; without it after a restore. Swapped, it is a
    CURRENT bar and the other notice's, after the summary 315 (lead note, 2026-12-28, ADR-0598: WAS
    alone there). Red until then: no notice at all."""
    hard1 = HARD2_XML.with_name("Hard_File_updated.mspdi.xml.gz")
    s = Server.start()
    try:
        for slot, path in (("prior", HARD2_XML), ("current", hard1)):
            s.drop(f"{slot}.xml", gzip.decompress(path.read_bytes()), slot)
            map_slot(s, slot, lane="std:Critical", include="std:Active")
        prior = s.state.onepager_prior
        assert prior is not None
        (held,) = [it for it in prior.items if it.uid == "210"]
        line = f"Unique ID 210 — {held.name} — not read"
        notice = html.unescape(_notice(s.page("compare").text, "prior-stops-unread"))
        assert _prior_named(s) == [f"{line}: {sr.SEGMENTS_REVERSED}"] and PRIOR_WORDS in notice
        assert _both(s.page("compare").text) == [("", []), ("", [])]
        deck = s.export("pptx", "compare")
        assert b"prior outline" not in _members(deck)  # the page alone says it
        s.press("/onepager-compare/swap", {})
        assert _prior_named(s) == [] and _both(s.page("compare").text)[0][1][1:] == [line]
        assert _both(s.page("compare").text)[0][1][0].startswith("Unique ID 315 — ")
        s.drop("export.pptx", deck, "x", kind="restore")
        assert _prior_named(s) == [line]
    finally:
        s.close()


@pytest.mark.parametrize("current", ["a schedule", "an Excel list"])
def test_only_a_prior_outline_on_the_slide_is_named(current: str) -> None:
    """PRIOR's 5, 10 and 11 could not be read. In CURRENT 5 is nine weeks later, 10 is gone and 11
    has not moved (drawn once, at its CURRENT dates): 5 and 10 are named, and in a window of May,
    where neither outline is, nothing. The same of a CURRENT Excel list, which has no Unique ID."""
    s = Server.start()
    try:
        s.drop("March.xml", plan_xml(), "prior")
        map_slot(s, "prior")
        if current == "a schedule":
            kept = {uid: spec for uid, spec in QUIET.items() if uid != 10}
            s.drop("April.xml", plan_xml(kept, frozenset({5})), "current")
            map_slot(s, "current")
        else:
            rows = [
                ("Build", PLAN[5][0], "5/5/2025", "5/23/2025"),
                ("Build", PLAN[11][0], "3/3/2025", "3/21/2025"),
            ]
            s.drop(
                "April.xlsx", twin_xlsx([("Swimlane", "Task", "Start", "Finish"), *rows]), "current"
            )
        assert [n.split(" — ")[0] for n in _prior_named(s)] == ["Unique ID 5", "Unique ID 10"]
        notice = html.unescape(_notice(s.page("compare").text, "prior-stops-unread"))
        assert "on these 2 prior outlines, so they are drawn whole." in notice
        s.state.onepager_compare_window = (dt.date(2025, 5, 1), dt.date(2025, 5, 31))
        assert _prior_named(s) == []
    finally:
        s.close()


def test_the_prior_outlines_named_are_capped_and_the_rest_counted() -> None:
    many = {
        uid: (f"Unread {uid}", 50, _at(12, "17:00"), REVERSED, True)
        for uid in range(1, ls.LEFT_OUT_CAP + 4)
    }
    s = Server.start()
    try:
        s.drop("March.xml", plan_xml(many), "prior")
        s.drop("April.xml", plan_xml({7: PLAN[7]}), "current")
        map_slot(s, "prior")
        map_slot(s, "current")
        named = _prior_named(s)
        assert len(named) == ls.LEFT_OUT_CAP + 1 and named[-1] == "And 2 more."
    finally:
        s.close()


def test_the_page_lists_at_most_the_left_out_cap_and_counts_the_rest() -> None:
    """The notice lists at most ``LEFT_OUT_CAP`` bars, as the left-out list does, and counts the
    rest by reason — every drawn unshaded bar still counted in the sentence."""
    many = {
        uid: (f"Unread {uid}", 50, _at(12, "17:00"), REVERSED, True)
        for uid in range(1, ls.LEFT_OUT_CAP + 4)
    }
    s = Server.start()
    try:
        s.drop("plan.xml", plan_xml(many))
        map_slot(s, "list")
        notice = _notice(s.page("timeline").text)
        assert f"{ls.LEFT_OUT_CAP + 3} {UNREAD_WORDS}" in html.unescape(notice)
        named = _named(notice)
        assert len(named) == ls.LEFT_OUT_CAP + 1
        assert named[-1] == f"And more, by reason: 3 not read: {sr.SEGMENTS_REVERSED}."
    finally:
        s.close()


def test_a_bar_a_date_window_leaves_off_the_slide_is_neither_named_nor_counted() -> None:
    """A task of March and a task of May, neither one's records read: with no window both are
    drawn and both named; with a window of March the May bar is not on the slide, and the page
    neither names nor counts it."""
    back = (_block(2, _at(7 + LATE, "17:00"), _at(3 + LATE)),)
    may = ("ZQXMAYSTOPQZX", 50, _at(12 + LATE, "17:00"), back, True)
    s = Server.start()
    try:
        s.drop("plan.xml", plan_xml({5: PLAN[5], 13: may}, frozenset({13})))
        map_slot(s, "list")
        both = _named(_notice(s.page("timeline").text))
        assert [n.split(" — ")[0] for n in both] == ["Unique ID 5", "Unique ID 13"]
        s.state.onepager_window = (dt.date(2025, 3, 1), dt.date(2025, 3, 31))
        notice = _notice(s.page("timeline").text)
        assert [n.split(" — ")[0] for n in _named(notice)] == ["Unique ID 5"]
        assert "ZQXMAYSTOPQZX" not in notice and "1 bar is drawn" in html.unescape(notice)
    finally:
        s.close()


def test_a_current_bar_the_window_leaves_off_is_not_named_for_its_prior_outline() -> None:
    """V3-5 (ADR-0582 §9): on Compare a row stands on the slide by its PRIOR outline alone when the
    window leaves its CURRENT bar off. Three CURRENT bars of May whose records could not be read, a
    window of March: no "this bar" is there, and none is named. Red until LODESTAR 2.10.0, which
    asks the bar's own place."""
    s = Server.start()
    try:
        s.drop("March.xml", plan_xml(QUIET), "prior")
        s.drop("April.xml", plan_xml(PLAN, frozenset({5, 10, 11})), "current")
        map_slot(s, "prior")
        map_slot(s, "current")

        def ids() -> list[list[str]]:
            return [
                [n.split(" — ")[0] for n in lines] for _, lines in _both(s.page("compare").text)
            ]

        every = [["Unique ID 5", "Unique ID 10"], ["Unique ID 11"]]
        assert ids() == every
        s.state.onepager_compare_window = (dt.date(2025, 3, 1), dt.date(2025, 3, 31))
        deck = onepager_compare_deck(s.state, dt.date(2025, 3, 12))
        assert deck is not None
        outlines = {p.uid for lay in deck.pages for p in lay.items if p.x0 is None}
        assert {"5", "10", "11"} <= outlines, "the control: each stands by its outline alone"
        assert ids() == [[], []]
        s.state.onepager_compare_window = (dt.date(2025, 5, 1), dt.date(2025, 5, 31))
        assert ids() == every
    finally:
        s.close()


def test_one_bar_is_one_bar() -> None:
    """The sentence's number agrees with its noun."""
    s = Server.start()
    try:
        s.drop("plan.xml", plan_xml({1: PLAN[1], 5: PLAN[5]}))
        map_slot(s, "list")
        notice = html.unescape(_notice(s.page("timeline").text))
        assert (
            "1 bar is drawn without shading: the file's records of the work on it could not be "
            "read."
        ) in notice
        assert "stop" not in notice.lower()
    finally:
        s.close()


def test_the_withheld_bars_at_0_percent_are_counted_and_only_the_drawn_ones() -> None:
    """Two of them on the slide and one a date window leaves off: "these 2 bars", two named, and no
    word of shading where no bar lost any. Red with ``unshaded_why`` asking for a done point first
    (2.8.1's: none named)."""
    idle = {n: (f"Idle {n}", 0, "", REVERSED, True) for n in (1, 2)}
    late = {3: ("Idle in May", 0, "", (_block(2, _at(7 + LATE, "17:00"), _at(3 + LATE)),), True)}
    s = Server.start()
    try:
        s.drop("plan.xml", plan_xml({**idle, **late}, frozenset({3})))
        map_slot(s, "list")
        assert len(_named(_notice(s.page("timeline").text, "stops-unread"))) == 3
        s.state.onepager_window = (dt.date(2025, 3, 1), dt.date(2025, 3, 31))
        markup = s.page("timeline").text
        notice = _notice(markup, "stops-unread")
        assert [n.split(" — ")[0] for n in _named(notice)] == ["Unique ID 1", "Unique ID 2"]
        assert "Marco could not read where work stops on these 2 bars." in notice
        assert _notice(markup) == ""
    finally:
        s.close()


def test_the_documents_carried_fields_do_not_change_beside_the_done_part() -> None:
    """Beside the done parts, the document of the plan is the document of the same plan with no
    work blocks: no note, problem, row or item field is added for an unshaded bar (R-90 (2)).
    Lead note: but where its work stopped, since LODESTAR 2.9 — of the split tasks alone (never of
    a withheld one)."""
    a, b = _derive(plan_xml()), _derive(plan_xml(QUIET))
    assert [int(it.uid) for it in a.items if it.pieces] == [1, 2, 3, 4, 12]
    assert not any(it.pieces for it in b.items)
    assert [dataclasses.replace(it, done_part=None, pieces=()) for it in a.items] == [
        dataclasses.replace(it, done_part=None) for it in b.items
    ]
    assert (a.notes, a.problems, a.rows, a.left_out) == (b.notes, b.problems, b.rows, b.left_out)
    # lead note: ...and the Unique IDs of the drawn tasks that could not be read (R-A193-24)
    assert (a.unread, b.unread) == (("5", "10", "11"), ())
