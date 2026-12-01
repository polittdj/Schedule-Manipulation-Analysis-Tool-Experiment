"""LODESTAR's standard-library driving slack, held to the product engine and to SSI's exports.

``reports/schedule_slack.py`` repeats ``engine.driving_slack.compute_driving_slack`` (predecessors,
default options) with no dependency LODESTAR cannot carry. Three independent oracles judge it:

* **the engine**, over every tracked MSPDI fixture: the same tasks in the trace and the same
  working minutes for each, target after target — read through LODESTAR's own reader on one side
  and the product importer on the other;
* **the SSI add-in's exports**, as committed in ``tests/fixtures/golden/ssi_*/case.json`` — the
  assertions the product's parity tests make, with their tolerances, on this module's numbers;
* **arithmetic done by hand**, shown beside each small document below, for the rules the fixtures
  cannot tell apart (the mutation record: six rules survive every tracked file) and for the
  refusals. Each hand-built case is also put to the engine, so the three must agree.

Every test was seen to fail first — the docstring names the break. Nothing here needs Java.
"""

from __future__ import annotations

import gzip
import io
import json
import xml.etree.ElementTree as ET
from collections import Counter
from decimal import Decimal
from functools import cache
from pathlib import Path

import pytest

from schedule_forensics.engine.driving_slack import compute_driving_slack
from schedule_forensics.importers.mspdi import parse_mspdi_text
from schedule_forensics.model.schedule import Schedule as ProductSchedule
from schedule_forensics.model.units import minutes_to_days
from schedule_forensics.reports import schedule_read as sr
from schedule_forensics.reports import schedule_slack as ss
from schedule_forensics.reports.schedule_slack import SlackUnavailable

FIXTURES = Path(__file__).resolve().parents[1] / "fixtures"
GOLDEN = FIXTURES / "golden"
NS = 'xmlns="http://schemas.microsoft.com/project"'
#: The targets the committed SSI goldens were exported for.
GOLDEN_TARGETS = frozenset({67, 145, 152, 155})


# --- small documents (2026-03-02 is a Monday) ------------------------------------------------


def _times(*spans: tuple[str, str]) -> str:
    blocks = "".join(
        f"<WorkingTime><FromTime>{a}</FromTime><ToTime>{b}</ToTime></WorkingTime>" for a, b in spans
    )
    return f"<WorkingTimes>{blocks}</WorkingTimes>"


_DAY = _times(("08:00:00", "12:00:00"), ("13:00:00", "17:00:00"))


def _week(days: dict[int, str | None] | None = None) -> str:
    """``<WeekDay>`` rows, 1 = Sunday; by default Monday to Friday, 08-12 and 13-17."""
    plan = {1: None, 2: _DAY, 3: _DAY, 4: _DAY, 5: _DAY, 6: _DAY, 7: None}
    plan.update(days or {})
    return "".join(
        f"<WeekDay><DayType>{day_type}</DayType><DayWorking>{int(times is not None)}</DayWorking>"
        f"{times or ''}</WeekDay>"
        for day_type, times in plan.items()
    )


def _calendar(uid: int, body: str, name: str = "Standard") -> str:
    return f"<Calendar><UID>{uid}</UID><Name>{name}</Name>{body}</Calendar>"


def _dated(day_from: str, day_to: str, *, working: bool = False) -> str:
    return (
        f"<WeekDay><DayType>0</DayType><DayWorking>{int(working)}</DayWorking><TimePeriod>"
        f"<FromDate>{day_from}T00:00:00</FromDate><ToDate>{day_to}T23:59:00</ToDate>"
        "</TimePeriod></WeekDay>"
    )


_STANDARD = _calendar(1, f"<WeekDays>{_week()}</WeekDays>")


def _task(uid: int, start: str = "", finish: str = "", *children: str) -> str:
    parts = [f"<UID>{uid}</UID><Name>Activity {uid}</Name>"]
    if start:
        parts.append(f"<Start>2026-{start}:00</Start>")
    if finish:
        parts.append(f"<Finish>2026-{finish}:00</Finish>")
    return f"<Task>{''.join(parts)}{''.join(children)}</Task>"


def _link(pred: int, kind: int = 1, lag: int = 0, fmt: int = 7) -> str:
    """A predecessor link: ``kind`` 0 FF, 1 FS, 2 SF, 3 SS; ``lag`` in tenths of a minute."""
    return (
        f"<PredecessorLink><PredecessorUID>{pred}</PredecessorUID><Type>{kind}</Type>"
        f"<LinkLag>{lag}</LinkLag><LagFormat>{fmt}</LagFormat></PredecessorLink>"
    )


def _doc(
    tasks: str, calendars: str = _STANDARD, start: str = "2026-03-02T08:00:00", head: str = ""
) -> str:
    return (
        f'<?xml version="1.0" encoding="UTF-8"?><Project {NS}><StartDate>{start}</StartDate>'
        f"<CalendarUID>1</CalendarUID>{head}<Calendars>{calendars}</Calendars>"
        f"<Tasks>{tasks}</Tasks></Project>"
    )


def _table(document: str, target: int) -> ss.SlackTable:
    return ss.driving_slack(sr.read_mspdi(document.encode("utf-8"), "synthetic.xml"), target)


def _minutes_of(table: ss.SlackTable, uid: int) -> int:
    minutes = table.of(uid)
    assert minutes is not None, f"UID {uid} is not on the trace"
    return minutes


def _days_of(table: ss.SlackTable, uid: int) -> Decimal:
    days = table.days(uid)
    assert days is not None, f"UID {uid} is not on the trace"
    return days


def _slack(document: str, target: int) -> dict[int, int]:
    """The module's driving-slack minutes by Unique ID — after the ENGINE has been put the same
    document and has given the same tasks and the same minutes."""
    table = _table(document, target)
    engine = compute_driving_slack(parse_mspdi_text(document), target)
    assert dict(table.minutes) == {uid: r.driving_slack_minutes for uid, r in engine.items()}
    assert {uid: table.days(uid) for uid, _ in table.minutes} == {
        uid: r.driving_slack_days for uid, r in engine.items()
    }
    return dict(table.minutes)


# --- by hand: the rules of the trace ---------------------------------------------------------

_MON, _WED = ("03-02T08:00", "03-02T17:00"), ("03-04T08:00", "03-04T17:00")


@pytest.mark.parametrize(
    ("link", "minutes"),
    [
        (_link(1, 1), 480),  # FS: successor start 960 - predecessor finish 480
        (_link(1, 3), 960),  # SS: successor start 960 - predecessor start 0
        (_link(1, 0), 960),  # FF: successor finish 1,440 - predecessor finish 480
        (_link(1, 2), 1440),  # SF: successor finish 1,440 - predecessor start 0
        (_link(1, 1, 4800), 0),  # FS + 1 day: 480 free - 480 lag
        (_link(1, 1, -4800), 960),  # FS - 1 day (a lead): 480 free + 480
        (_link(1, 3, 2400), 720),  # SS + half a day: 960 - 240
    ],
    ids=["FS", "SS", "FF", "SF", "FS plus a day", "FS less a day", "SS plus half a day"],
)
def test_one_link_by_hand_each_type_and_the_lag(link: str, minutes: int) -> None:
    """A works Monday, B Wednesday (08:00-17:00, an 8-hour day with lunch at 12). In working
    minutes from Monday 08:00: A starts at 0 and finishes at 480; B starts at 2 x 480 = 960 and
    finishes at 1,440. The target is B; the expected slack of A is worked beside each case.

    Seen red: FS and FF codes swapped; SS and SF swapped; the lag added instead of subtracted;
    the lag ignored."""
    document = _doc(_task(1, *_MON) + _task(2, *_WED, link))
    assert _slack(document, 2) == {1: minutes, 2: 0}
    assert _table(document, 2).days(1) == Decimal(minutes) / 480


def test_slack_adds_up_along_a_chain_and_days_are_of_the_project_calendars_day() -> None:
    """A (Mon) -> B (Wed) -> C (Fri), one free day at each link.

    * C starts Friday 08:00 = 4 x 480 = 1,920; B finishes Wednesday 17:00 = 1,440: slack(B) = 480.
    * B starts Wednesday 08:00 = 960; A finishes Monday 17:00 = 480: 480 free, plus B's own 480:
      slack(A) = 960, which is 2.00 d of the calendar's 480-minute day — also in a file whose
      own ``MinutesPerDay`` says 600 (that is the day a DURATION is shown in, not a slack).

    Seen red: the successor's own slack not added (A reads 480); days taken on the file's
    declared day (A reads 1.60 d)."""
    tasks = (
        _task(1, *_MON)
        + _task(2, *_WED, _link(1))
        + _task(3, "03-06T08:00", "03-06T17:00", _link(2))
    )
    assert _slack(_doc(tasks), 3) == {1: 960, 2: 480, 3: 0}
    declared = _doc(tasks, head="<MinutesPerDay>600</MinutesPerDay>")
    assert _slack(declared, 3) == {1: 960, 2: 480, 3: 0}
    table = _table(declared, 3)
    assert (table.per_day, table.days(1), ss.format_days(_days_of(table, 2))) == (
        480,
        Decimal("2.00"),
        "1.00 d",
    )


def test_the_least_of_a_tasks_successor_links_is_its_slack() -> None:
    """A (Mon) drives D (Fri) through B (Tue, one day) and through C (Tue to Thu, three days).

    * D starts Friday 08:00 = 4 x 480 = 1,920.
    * B finishes Tuesday 17:00 = 960, so slack(B) = 1,920 - 960 = 960.
    * C finishes Thursday 17:00 = 3 x 480 + 480 = 1,920, so slack(C) = 0.
    * A finishes at 480; B and C both start at 480 (Tuesday 08:00), so both links have 0 free:
      slack(A) = min(0 + 960, 0 + 0) = 0.

    Seen red: the greatest link taken instead of the least (A reads 960)."""
    document = _doc(
        _task(1, *_MON)
        + _task(2, "03-03T08:00", "03-03T17:00", _link(1))
        + _task(3, "03-03T08:00", "03-05T17:00", _link(1))
        + _task(4, "03-06T08:00", "03-06T17:00", _link(2), _link(3))
    )
    assert _slack(document, 4) == {1: 0, 2: 960, 3: 0, 4: 0}


@pytest.mark.parametrize(
    ("finish", "minutes"),
    [
        ("03-02T15:00:00", 120),  # 08-12 is 240, 13-15 is 120: finish at 360; 480 - 360
        ("03-02T12:30:00", 240),  # in the lunch hour: finish at 240
        ("03-02T16:59:45", 0),  # +30 s is 17:00:15, the minute 17:00: finish at 480
        ("03-02T16:59:29", 1),  # +30 s is 16:59:59, the minute 16:59: finish at 479
        ("03-02T17:00:00", 0),
        ("03-02T19:30:00", 0),  # after hours is the day's end
    ],
)
def test_lunch_is_not_working_time_and_a_stored_second_rounds_to_the_minute(
    finish: str, minutes: int
) -> None:
    """A finishes on Monday at the time given; B starts Tuesday 08:00 = 480.

    Seen red: the day read as one block from 08:00 (15:00 is then 420, slack 60); the +30 s
    rounding dropped (16:59:45 reads 479, slack 1)."""
    document = _doc(
        f"<Task><UID>1</UID><Start>2026-03-02T08:00:00</Start><Finish>2026-{finish}</Finish></Task>"
        + _task(2, "03-03T08:00", "03-03T17:00", _link(1))
    )
    assert _slack(document, 2) == {1: minutes, 2: 0}


def test_a_holiday_is_no_working_day_and_an_instant_on_it_is_the_days_start() -> None:
    """Wednesday 4 March is a holiday. A works Tuesday (finish 480 + 480 = 960).

    * B starts Thursday 08:00: Mon, Tue = 2 working days = 960 -> slack(A) = 0 (480 without the
      holiday).
    * C starts ON the holiday at 12:00: 2 whole days = 960 and nothing for the day itself ->
      slack(A) to C = 0 as well.

    Seen red: holidays dropped (A reads 480 to B); a holiday's clock time counted (240 to C)."""
    calendar = _calendar(1, f"<WeekDays>{_week()}{_dated('2026-03-04', '2026-03-04')}</WeekDays>")
    tasks = (
        _task(1, "03-03T08:00", "03-03T17:00")
        + _task(2, "03-05T08:00", "03-05T17:00", _link(1))
        + _task(3, "03-04T12:00", "03-05T17:00", _link(1))
    )
    assert _slack(_doc(tasks, calendar), 2) == {1: 0, 2: 0}
    assert _slack(_doc(tasks, calendar), 3) == {1: 0, 3: 0}
    assert _slack(_doc(tasks), 2) == {1: 480, 2: 0}


def test_a_date_before_the_project_start_counts_backwards() -> None:
    """A finishes Thursday 26 February 15:00, before the project start (Monday 2 March 08:00).

    From the start backwards: Thursday and Friday are 2 working days = -960; within Thursday the
    blocks worked by 15:00 are 240 + 120 = 360, so A finishes at -960 + 360 = -600. B starts at
    0: slack(A) = 600 (the two hours left of Thursday and all of Friday).

    Seen red: the forward (segment) ruler used before the start (A's finish reads +360, slack
    -360); a date before the start counted forwards (A's finish reads +1,320)."""
    document = _doc(
        _task(1, "02-26T08:00", "02-26T15:00") + _task(2, "03-02T08:00", "03-02T17:00", _link(1))
    )
    assert _slack(document, 2) == {1: 600, 2: 0}


def test_both_ends_of_a_link_are_measured_on_the_successors_calendar() -> None:
    """A finishes Friday 17:00; B starts the Monday after. Calendar 2 also works Saturdays.

    * B on calendar 2: A's finish is 4 x 480 + 480 = 2,400; B's start is Mon-Sat = 6 x 480 =
      2,880. slack(A) = 480 — the Saturday is working time to B.
    * A on calendar 2 and B on the project calendar: measured on B's, 5 x 480 - 2,400 = 0.
    * B on a calendar the file does not define (99): the project calendar, 0 — and a note.

    Seen red: the predecessor's calendar used (the first two swap); the project calendar used
    for every link (the first reads 0)."""
    six = _calendar(2, f"<WeekDays>{_week({7: _DAY})}</WeekDays>", "Six days")

    def document(a_calendar: str, b_calendar: str) -> str:
        return _doc(
            _task(1, "03-06T08:00", "03-06T17:00", a_calendar)
            + _task(2, "03-09T08:00", "03-09T17:00", b_calendar, _link(1)),
            _STANDARD + six,
        )

    on_two = "<CalendarUID>2</CalendarUID>"
    assert _slack(document("", on_two), 2) == {1: 480, 2: 0}
    assert _slack(document(on_two, ""), 2) == {1: 0, 2: 0}
    missing = document("", "<CalendarUID>99</CalendarUID>")
    assert _slack(missing, 2) == {1: 0, 2: 0}
    assert _table(missing, 2).notes == (
        "1 task on this path names a calendar the file does not define; the project calendar "
        "is used for them.",
    )
    assert _table(document("", on_two), 2).notes == ()


def test_an_instant_on_a_day_off_is_that_days_start() -> None:
    """A finishes on SATURDAY 7 March at 10:00 on the standard calendar: Mon-Fri = 5 x 480 =
    2,400 and nothing for the Saturday. B starts Monday 9 March 08:00 = 2,400. slack(A) = 0.

    Seen red: a day off's clock time counted (A's finish 2,520, slack -120)."""
    document = _doc(
        _task(1, "03-06T08:00", "03-07T10:00") + _task(2, "03-09T08:00", "03-09T17:00", _link(1))
    )
    assert _slack(document, 2) == {1: 0, 2: 0}


@pytest.mark.parametrize(
    ("finish", "minutes"),
    [
        ("02-27T15:00", 360),  # A at -480 + (360 worked by 15:00 - 120 by 10:00) = -240
        ("02-27T09:00", 600),  # A at -480 + max(60 - 120, 0) = -480
        ("02-27T19:00", 240),  # A at -480 + (480 - 120) = -120
    ],
)
def test_a_project_start_inside_the_working_day_keeps_the_engines_two_origins(
    finish: str, minutes: int
) -> None:
    """The project starts Monday 2 March at 10:00 — two working hours into the day. The engine
    then measures on two rulers with two origins, and this module repeats both:

    * B starts at the project start itself. An instant AT or AFTER the start is counted through
      the day's blocks from midnight: 08-10 is 120, so B starts at 120 (not 0).
    * A finishes the Friday BEFORE the start. An instant before the start is counted backwards
      from the start: one working day back is -480, plus the blocks worked by the instant LESS
      the 120 worked by the start's own time of day, held between 0 and a day:
      15:00 -> -480 + (360 - 120) = -240; 09:00 -> -480 + max(60 - 120, 0) = -480;
      19:00 -> -480 + (480 - 120) = -120.
    * slack(A) = 120 - (-240) = 360; 120 - (-480) = 600; 120 - (-120) = 240.

    (The clock says two fewer hours in each case; the 120 is the engine's, and is repeated.)

    Seen red: the start's own worked minutes not subtracted before the start (15:00 reads 240);
    the floor at zero dropped (09:00 reads 660); the segment ruler used before the start."""
    document = _doc(
        _task(1, "02-27T08:00", finish) + _task(2, "03-02T10:00", "03-02T17:00", _link(1)),
        start="2026-03-02T10:00:00",
    )
    assert _slack(document, 2) == {1: minutes, 2: 0}


# --- by hand: the six rules no tracked fixture can tell apart ---------------------------------


def test_blind_spot_1_an_extra_working_day_counts_within_its_own_day() -> None:
    """Saturday 7 March is a worked Saturday. A finishes that Saturday at 12:00; B starts Monday.

    * A's finish: Mon-Fri = 5 x 480 = 2,400; the Saturday is worked, and 08-12 of it is 240 ->
      2,640.
    * B's start, Monday 9 March 08:00: 5 weekdays + the worked Saturday = 6 x 480 = 2,880.
    * slack(A) = 2,880 - 2,640 = 240.

    Seen red: the day test ignoring extra working days (A's finish is 2,400, slack 480)."""
    calendar = _calendar(
        1, f"<WeekDays>{_week()}{_dated('2026-03-07', '2026-03-07', working=True)}</WeekDays>"
    )
    document = _doc(
        _task(1, "03-06T08:00", "03-07T12:00") + _task(2, "03-09T08:00", "03-09T17:00", _link(1)),
        calendar,
    )
    assert _slack(document, 2) == {1: 240, 2: 0}


@pytest.mark.parametrize(("occurrences", "minutes"), [("2", 2400), ("5", 0), ("1", 0), ("", 0)])
def test_blind_spot_2_a_recurring_exception_is_skipped(occurrences: str, minutes: int) -> None:
    """The calendar carries one exception spanning Monday 9 to Friday 13 March. A finishes Friday
    6 March 17:00 = 4 x 480 + 480 = 2,400; B starts Monday 16 March 08:00.

    * ``Occurrences`` 2 over a 5-day span is a recurrence pattern: skipped, the week is worked,
      B starts at 10 x 480 = 4,800 and slack(A) = 2,400.
    * ``Occurrences`` 5 (the days of the span), 1, or none: the five days are holidays, B starts
      at 5 x 480 = 2,400 and slack(A) = 0.

    Seen red: the ``Occurrences`` rule dropped (the first case reads 0)."""
    count = f"<Occurrences>{occurrences}</Occurrences>" if occurrences else ""
    calendar = _calendar(
        1,
        f"<WeekDays>{_week()}</WeekDays><Exceptions><Exception><TimePeriod>"
        "<FromDate>2026-03-09T00:00:00</FromDate><ToDate>2026-03-13T23:59:00</ToDate>"
        f"</TimePeriod>{count}<DayWorking>0</DayWorking></Exception></Exceptions>",
    )
    document = _doc(
        _task(1, "03-06T08:00", "03-06T17:00") + _task(2, "03-16T08:00", "03-16T17:00", _link(1)),
        calendar,
    )
    assert _slack(document, 2) == {1: minutes, 2: 0}


def test_blind_spot_3_a_one_block_calendar_does_not_count_an_extra_working_day() -> None:
    """The calendar works ONE block a day, 08:00-16:00, and a worked Saturday (7 March). With no
    intraday segments the engine measures on its contiguous ruler, which knows no extra working
    days. A finishes Friday 16:00 = 4 x 480 + (16:00 - 08:00 = 480) = 2,400; B starts Monday 9
    March 08:00 = 5 x 480 = 2,400. slack(A) = 0 — the Saturday is not counted.

    Seen red: the contiguous ruler counting extra working days (slack 480)."""
    block = _times(("08:00:00", "16:00:00"))
    calendar = _calendar(
        1,
        f"<WeekDays>{_week(dict.fromkeys(range(2, 7), block))}"
        f"{_dated('2026-03-07', '2026-03-07', working=True)}</WeekDays>",
    )
    document = _doc(
        _task(1, "03-06T08:00", "03-06T16:00") + _task(2, "03-09T08:00", "03-09T16:00", _link(1)),
        calendar,
    )
    schedule = sr.read_mspdi(document.encode())
    assert (schedule.calendar.day_segments, len(schedule.calendar.working_days)) == ((), 1)
    assert _slack(document, 2) == {1: 0, 2: 0}


@pytest.mark.parametrize(
    ("finish", "minutes"),
    [
        ("03-06T19:00", 0),  # 4 x 480 + min(19:00 - 08:00 = 660, 480) = 2,400; B at 2,400
        ("03-06T12:00", 240),  # 4 x 480 + 240 = 2,160
        ("02-27T12:00", 2640),  # before the start: -1 x 480 + 240 = -240
        ("03-07T12:00", 0),  # the worked Saturday is a day off to this ruler: 5 x 480 + 0
    ],
)
def test_a_one_block_day_is_held_between_its_start_and_its_length(
    finish: str, minutes: int
) -> None:
    """The same one-block calendar (08:00-16:00, a worked Saturday it does not count). B starts
    Monday 9 March 08:00 = 5 x 480 = 2,400; A's finish is worked beside each case.

    Seen red: the ceiling of a day's length dropped (19:00 reads 2,580, slack -180); a date
    before the start counted forwards (slack 2,400)."""
    block = _times(("08:00:00", "16:00:00"))
    calendar = _calendar(
        1,
        f"<WeekDays>{_week(dict.fromkeys(range(2, 7), block))}"
        f"{_dated('2026-03-07', '2026-03-07', working=True)}</WeekDays>",
    )
    document = _doc(
        _task(1, "02-26T08:00", finish) + _task(2, "03-09T08:00", "03-09T16:00", _link(1)),
        calendar,
    )
    assert _slack(document, 2) == {1: minutes, 2: 0}


def test_blind_spot_4_a_tie_of_day_lengths_goes_to_the_longer_day() -> None:
    """Monday and Tuesday work 08-12 and 13-17 (480); Wednesday and Thursday 07-12 and 13-18
    (600); Friday is off. Two days each: the tie goes to 600, and the 600-minute day's blocks
    (07-12, 13-18) are the calendar's blocks on EVERY day.

    * A finishes Monday 17:00: 07-12 is 300, 13-17 is 240 -> 540.
    * B starts Tuesday 08:00: one day of 600, and 07-08 of the next is 60 -> 660.
    * slack(A) = 120, which is 120 / 600 = 0.20 d.

    Seen red: the tie broken to the shorter day (A's finish 480, B's start 480, slack 0)."""
    long_day = _times(("07:00:00", "12:00:00"), ("13:00:00", "18:00:00"))
    calendar = _calendar(1, f"<WeekDays>{_week({4: long_day, 5: long_day, 6: None})}</WeekDays>")
    document = _doc(
        _task(1, "03-02T08:00", "03-02T17:00") + _task(2, "03-03T08:00", "03-03T17:00", _link(1)),
        calendar,
    )
    assert _slack(document, 2) == {1: 120, 2: 0}
    table = _table(document, 2)
    assert (table.per_day, table.days(1)) == (600, Decimal("0.20"))


@pytest.mark.parametrize(("lag", "minutes", "days"), [(0, 900, "1.88"), (4800, 420, "0.88")])
def test_blind_spot_5_a_one_block_day_is_counted_from_the_project_starts_clock_time(
    lag: int, minutes: int, days: str
) -> None:
    """B is on a 24-hour calendar (one block, midnight to midnight, seven days); the project
    starts Monday 08:00. On a one-block calendar the engine counts a day's minutes from the
    PROJECT START'S time of day, not from midnight:

    * A finishes Tuesday 05:00: one day of 1,440, and 05:00 is before 08:00 -> + 0 = 1,440.
    * B starts Tuesday 23:00: 1,440 + (23:00 - 08:00 = 900) = 2,340.
    * slack(A) = 900 (the clock time between them is 18 h = 1,080; 900 is the engine's rule).
    * in days of the PROJECT calendar: 900 / 480 = 1.875 -> 1.88.
    * with a lag of 480 minutes: 900 - 480 = 420 -> 0.875 -> 0.88; the lag is subtracted as
      stored, not re-measured on the 24-hour calendar.

    Seen red: the day counted from midnight (1,080); the floor at the start's clock time
    dropped (05:00 reads -180, slack 1,080); the lag added, or ignored; the predecessor's or the
    project calendar used for the link."""
    around = _times(("00:00:00", "00:00:00"))
    full = _calendar(2, f"<WeekDays>{_week(dict.fromkeys(range(1, 8), around))}</WeekDays>", "24h")
    document = _doc(
        _task(1, "03-02T08:00", "03-03T05:00")
        + _task(2, "03-03T23:00", "03-04T23:00", "<CalendarUID>2</CalendarUID>", _link(1, 1, lag)),
        _STANDARD + full,
    )
    assert _slack(document, 2) == {1: minutes, 2: 0}
    table = _table(document, 2)
    assert (table.per_day, table.days(1)) == (480, Decimal(days))


def test_blind_spot_6_a_link_through_a_summary_or_an_inactive_task_leads_nowhere() -> None:
    """A -> S -> B where S is a summary, X -> I -> B where I is inactive, and D -> B directly.
    Only D can drive B: the trace is {B, D}. D finishes Monday 17:00 = 480; B starts Wednesday
    08:00 = 960; slack(D) = 480.

    Seen red: summaries left in the network (A and S join the trace); inactive tasks left in."""
    document = _doc(
        _task(1, *_MON)
        + _task(2, "03-02T08:00", "03-04T17:00", "<Summary>1</Summary>", _link(1))
        + _task(3, *_WED, _link(2), _link(4), _link(6))
        + _task(4, *_MON)
        + _task(5, *_MON)
        + _task(6, "03-03T08:00", "03-03T17:00", "<Active>0</Active>", _link(5))
    )
    assert _slack(document, 3) == {3: 0, 4: 480}
    table = _table(document, 3)
    assert [table.of(uid) for uid in (1, 2, 5, 6)] == [None, None, None, None]
    assert table.notes == (
        "1 logic link into this path comes from a summary task and is not followed.",
    )


# --- what is refused, and what is not ---------------------------------------------------------


def _refusal(document: str, target: int) -> SlackUnavailable:
    with pytest.raises(SlackUnavailable) as refused:
        _table(document, target)
    assert str(refused.value) == refused.value.reason and refused.value.reason.endswith(".")
    return refused.value


def test_a_target_that_is_not_a_scheduled_task_is_refused_as_the_engine_refuses_it() -> None:
    """An unknown Unique ID, a summary and an inactive task: the engine raises ``KeyError`` for
    all three; this module says which.

    Seen red: each check removed in turn (an unknown target raises ``KeyError`` from the walk; a
    summary target returns a table)."""
    document = _doc(
        _task(1, *_MON)
        + _task(2, *_WED, "<Summary>1</Summary>", _link(1))
        + _task(3, *_WED, "<Active>0</Active>", _link(1))
    )
    expected = {
        99: ("unknown", "Unique ID 99 is not a task of this schedule."),
        2: (
            "summary",
            "Unique ID 2 is a summary task; driving slack is measured to a task or a milestone, "
            "not to a summary.",
        ),
        3: (
            "inactive",
            "Unique ID 3 is an inactive task; it is not part of the schedule's logic.",
        ),
    }
    for target, (kind, reason) in expected.items():
        refused = _refusal(document, target)
        assert (refused.kind, refused.reason, refused.uids) == (kind, reason, (target,))
        with pytest.raises(KeyError):
            compute_driving_slack(parse_mspdi_text(document), target)


def test_a_task_of_the_trace_with_no_stored_date_is_refused_by_unique_id() -> None:
    """The engine would solve the whole network for an undated task; this module carries no
    solver, so it names the tasks. 3 has no finish and 5 no start; both drive 2.

    Seen red: the check removed (a ``KeyError`` on the missing date, not a sentence)."""
    document = _doc(
        _task(1, *_MON)
        + _task(2, *_WED, _link(1), _link(3))
        + _task(3, "03-02T08:00", "", _link(5))
        + _task(5, "", "03-02T17:00")
    )
    refused = _refusal(document, 2)
    assert (refused.kind, refused.uids) == ("undated", (3, 5))
    assert refused.reason == (
        "Driving slack to Unique ID 2 cannot be shown: Unique ID 3, 5 on its path carry no "
        "stored start or finish, and this program does not calculate a date the file leaves out."
    )
    one = _refusal(_doc(_task(1, "03-02T08:00", "") + _task(2, *_WED, _link(1))), 2)
    assert "Unique ID 1 on its path carries no stored start or finish" in one.reason


def test_an_undated_task_off_the_trace_changes_nothing() -> None:
    """Task 3 has no dates but only FOLLOWS the target, and task 4 stands alone: neither is on
    the path to 2, so the table is the one-link answer (480) — and the engine, which solves the
    network for them, returns the same.

    Seen red: refusing whenever ANY task of the file is undated."""
    document = _doc(
        _task(1, *_MON) + _task(2, *_WED, _link(1)) + _task(3, "", "", _link(2)) + _task(4)
    )
    assert _slack(document, 2) == {1: 480, 2: 0}


@pytest.mark.parametrize(
    ("fmt", "what"),
    [(19, "percent"), (20, "elapsed percent"), (8, "elapsed days"), (99, "unknown")],
)
def test_a_lag_this_program_cannot_convert_refuses_the_trace_that_crosses_it(
    fmt: int, what: str
) -> None:
    """A non-zero lag in a percent, an elapsed or an unknown format is on the link 1 -> 2. The
    product's reading of those is an open question, so its engine is no oracle here: refused,
    naming both ends. The SAME lag on a link off the trace (4 -> 5) refuses nothing.

    Seen red: the check removed (the importer's minutes are subtracted and a number is shown)."""
    crossed = _doc(_task(1, *_MON) + _task(2, *_WED, _link(1, 1, 250, fmt)))
    refused = _refusal(crossed, 2)
    assert (refused.kind, refused.uids) == ("lag", (1, 2)), what
    assert refused.reason == (
        "Driving slack to Unique ID 2 cannot be shown: the lag on the link from Unique ID 1 to "
        "2 is in a percent, an elapsed or an unrecognised format, which this program does not "
        "convert to working time."
    )
    off_the_trace = _doc(
        _task(1, *_MON)
        + _task(2, *_WED, _link(1))
        + _task(4, *_MON)
        + _task(5, *_WED, _link(4, 1, 250, fmt))
    )
    assert _slack(off_the_trace, 2) == {1: 480, 2: 0}
    # a ZERO lag is the same instant in any format
    assert _slack(_doc(_task(1, *_MON) + _task(2, *_WED, _link(1, 1, 0, fmt))), 2) == {1: 480, 2: 0}


def test_logic_that_loops_on_the_trace_is_refused_and_a_loop_elsewhere_is_not() -> None:
    """1 -> 2 -> 1 with 2 -> 3: the trace of 3 holds the loop and the engine raises
    ``ValueError``. A loop between 8 and 9, which do not drive 3, is never walked.

    Seen red: the loop check removed (a ``KeyError`` on a slack not yet computed)."""
    looped = _doc(
        _task(1, *_MON, _link(2))
        + _task(2, *_MON, _link(1))
        + _task(3, *_WED, _link(2))
        + _task(7, *_MON)
    )
    refused = _refusal(looped, 3)
    assert (refused.kind, refused.uids) == ("cycle", (1, 2))  # 3 only follows the loop
    assert refused.reason == (
        "Driving slack to Unique ID 3 cannot be shown: the logic on its path loops back on "
        "itself (Unique ID 1, 2)."
    )
    with pytest.raises(ValueError, match="cycle"):
        compute_driving_slack(parse_mspdi_text(looped), 3)
    elsewhere = _doc(
        _task(1, *_MON)
        + _task(3, *_WED, _link(1))
        + _task(8, *_MON, _link(9))
        + _task(9, *_MON, _link(8))
    )
    assert _slack(elsewhere, 3) == {1: 480, 3: 0}


def test_a_long_refusal_names_ten_unique_ids_and_counts_the_rest() -> None:
    """Seen red: every Unique ID spelled out (the sentence grows with the file)."""
    tasks = _task(1, *_WED, *(_link(uid) for uid in range(2, 15)))
    tasks += "".join(_task(uid) for uid in range(2, 15))
    refused = _refusal(_doc(tasks), 1)
    assert refused.uids == tuple(range(2, 15))
    assert "Unique ID 2, 3, 4, 5, 6, 7, 8, 9, 10, 11 and 3 more on its path carry" in refused.reason


def test_a_file_with_no_project_calendar_is_measured_on_the_standard_one() -> None:
    """With no calendar in the file the product falls back to 8 hours, Monday to Friday, ONE
    block a day — so the engine's contiguous ruler applies: A finishes Monday 17:00 =
    min(17:00 - 08:00, 480) = 480, B starts Wednesday 08:00 = 2 x 480 = 960, slack(A) = 480.
    The reader says so in the schedule's notes; the table has nothing of its own to add.

    Seen red: a one-block day counted from midnight (A's finish is then capped at 480 all the
    same, but B's start reads 960 + 480: slack 960)."""
    document = _doc(_task(1, *_MON) + _task(2, *_WED, _link(1)), calendars="")
    assert _slack(document, 2) == {1: 480, 2: 0}
    schedule = sr.read_mspdi(document.encode())
    assert schedule.calendar == sr.SchedCalendar() and schedule.notes == (
        "The file names no project calendar that can be read; working time is counted on "
        "the standard calendar (8 hours a day, Monday to Friday).",
    )
    assert _table(document, 2).notes == ()


# --- the table's own surface -----------------------------------------------------------------


def test_days_are_the_products_minutes_to_days_and_format_days_writes_them_one_way() -> None:
    """``SlackTable.days`` is ``model.units.minutes_to_days`` for every minute tried and four day
    lengths (480 x 0.005 = 2.4 is no whole minute, so 600 carries the ties: 3 / 600 = 0.005).

    Seen red: rounding half to even (3 minutes of a 600-minute day reads 0.00, the product
    0.01); a negative zero printed as ``-0.00 d``; a Unicode minus."""
    for per_day in (480, 600, 720, 1440):
        table = ss.SlackTable(1, tuple((m, m) for m in range(-3000, 3001)), per_day, ())
        for minutes in range(-3000, 3001):
            assert table.days(minutes) == minutes_to_days(minutes, minutes_per_day=per_day)
    ties = ss.SlackTable(1, ((1, 3), (2, -3), (3, 9), (4, -1)), 600, ())
    assert [str(ties.days(uid)) for uid in (1, 2, 3, 4)] == ["0.01", "-0.01", "0.02", "-0.00"]
    assert (ties.of(5), ties.days(5), ties.of(0)) == (None, None, None)
    written = {
        "12": "12.00 d",
        "-3.5": "-3.50 d",
        "1234.5": "1234.50 d",
        "0.005": "0.01 d",
        "-0.005": "-0.01 d",
        "-0.001": "0.00 d",
        "-0.00": "0.00 d",
        "0": "0.00 d",
    }
    assert {text: ss.format_days(Decimal(text)) for text in written} == written
    assert ss.format_days(_days_of(ties, 4)) == "0.00 d"
    assert "\u2212" not in ss.format_days(Decimal("-3.5"))


def test_a_delta_is_current_less_prior_and_absent_when_either_is() -> None:
    """Seen red: an absent side read as zero (the delta is then a number)."""
    assert ss.delta_days(Decimal("5.00"), Decimal("7.25")) == Decimal("-2.25")
    assert ss.delta_days(Decimal("7.25"), Decimal("5.00")) == Decimal("2.25")
    assert ss.delta_days(Decimal("0.00"), Decimal("0.00")) == Decimal("0.00")
    assert ss.delta_days(None, Decimal("5.00")) is None
    assert ss.delta_days(Decimal("5.00"), None) is None
    assert ss.delta_days(None, None) is None


# --- the engine, over every tracked fixture --------------------------------------------------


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


def _corpus() -> list[str]:
    """Every MSPDI fixture: an ``.xml`` / ``.xml.gz`` under ``tests/fixtures`` rooted at
    ``<Project>``."""
    found = []
    for path in sorted(FIXTURES.rglob("*")):
        if path.name.endswith((".xml", ".xml.gz")) and path.is_file():
            relative = path.relative_to(FIXTURES).as_posix()
            if _root_tag(_bytes(relative)) == "Project":
                found.append(relative)
    return found


CORPUS = _corpus()


@cache
def _pair(relative: str) -> tuple[ProductSchedule, sr.Schedule]:
    data = _bytes(relative)
    text = data.decode("utf-8-sig", errors="replace")
    return parse_mspdi_text(text, source_file=relative), sr.read_mspdi(data, relative)


def _targets(product: ProductSchedule) -> list[int]:
    """Every scheduled task of a file of 80 or fewer; otherwise every k-th to reach about 60,
    and the SSI goldens' own targets where the file has them."""
    scheduled = sorted(t.unique_id for t in product.tasks if not t.is_summary and t.is_active)
    if len(scheduled) <= 80:
        return scheduled
    step = max(1, len(scheduled) // 60)
    return sorted(set(scheduled[::step]) | GOLDEN_TARGETS.intersection(scheduled))


@cache
def _differential(relative: str) -> tuple[int, int, tuple[str, ...], tuple[str, ...]]:
    """``(targets, values compared, what differs, refusals by class)`` for one fixture."""
    product, mine = _pair(relative)
    values = 0
    differs: list[str] = []
    refused: list[str] = []
    targets = _targets(product)
    for target in targets:
        engine = compute_driving_slack(product, target)
        try:
            table = ss.driving_slack(mine, target)
        except SlackUnavailable as unavailable:
            refused.append(unavailable.kind)
            continue
        ours = dict(table.minutes)
        if set(ours) != set(engine):
            differs.append(f"target {target}: the trace differs by {set(ours) ^ set(engine)}")
            continue
        if table.per_day != product.calendar.working_minutes_per_day or ours[target] != 0:
            differs.append(f"target {target}: per-day or the target's own slack differs")
        for uid, result in engine.items():
            values += 1
            if result.driving_slack_minutes != ours[uid]:
                differs.append(
                    f"target {target} UID {uid}: engine {result.driving_slack_minutes}, "
                    f"module {ours[uid]}"
                )
            elif result.driving_slack_days != table.days(uid):
                differs.append(f"target {target} UID {uid}: days differ")
    return len(targets), values, tuple(differs), tuple(refused)


@pytest.mark.parametrize("relative", CORPUS)
def test_corpus_fixture_gives_the_engines_trace_and_the_engines_minutes(relative: str) -> None:
    """THE differential: for each target, the same set of tasks as ``compute_driving_slack`` and,
    for each of them, the same working minutes and the same days; and no refusal — no tracked
    file has an undated scheduled task, a percent or elapsed lag, or a loop.

    Seen red on the corpus itself: the lunch break not counted, the +30 s rounding dropped, the
    predecessor's calendar used, the lag sign flipped, the greatest link taken, holidays dropped."""
    targets, values, differs, refused = _differential(relative)
    assert not differs, differs[:5]
    assert not refused, Counter(refused)
    assert targets > 0 and values >= targets


def test_corpus_measures_what_was_compared_and_refuses_nothing() -> None:
    """Pinned on the day it was written: 29 fixtures, 1,414 targets, 61,697 slack values, 0
    mismatches, and 0 refusals of any class. A floor, so a fixture added later moves nothing.

    Seen red: ``_targets`` cut to one target per file (29 targets, 3,682 values)."""
    targets = values = 0
    refusals: Counter[str] = Counter()
    for relative in CORPUS:
        file_targets, file_values, differs, refused = _differential(relative)
        assert not differs
        targets += file_targets
        values += file_values
        refusals.update(refused)
    assert len(CORPUS) >= 29
    assert (targets >= 1414, values >= 61_697) == (True, True), (targets, values)
    assert refusals == Counter()


def test_corpus_targets_are_the_documented_ones() -> None:
    """The golden targets are in the population wherever their file is, and a large file is
    sampled, not skipped.

    Seen red: the golden targets left out of the sample (152 is not every-35th of its file)."""
    by_name = {relative: _targets(_pair(relative)[0]) for relative in CORPUS}
    assert {67, 145} <= set(by_name["golden/project2_5/Project5.mspdi.xml"])
    assert 152 in by_name["golden/ssi_uid152_leveled/Large_Test_File_Leveled.mspdi.xml.gz"]
    assert 155 in by_name["golden/ssi_hardfile_24h_uid155/Hard_File_updated4_24h.mspdi.xml.gz"]
    assert 60 <= len(by_name["golden/ssi_uid152/Large_Test_File.mspdi.xml.gz"]) <= 70
    assert len(by_name["test_projects/TP2_Bridge_4x10_Calendar.xml"]) == 16  # every scheduled task


# --- SSI's own exports, through LODESTAR's reader --------------------------------------------


def _case(name: str) -> dict:
    return json.loads((GOLDEN / name / "case.json").read_text(encoding="utf-8"))


def _golden_table(relative: str, target: int) -> ss.SlackTable:
    return ss.driving_slack(_pair(relative)[1], target)


def _tier(minutes: int, per_day: int) -> str:
    """The product's day bands on whole working days (``driving_slack._classify``, 10 / 20)."""
    whole = minutes // per_day
    if whole <= 0:
        return "DRIVING"
    return "SECONDARY" if whole <= 10 else "TERTIARY" if whole <= 20 else "BEYOND"


def test_ssi_project5_focus_67_the_driving_path_is_exact() -> None:
    """``test_parity_gate.test_ssi_driving_slack_uid67_exact`` on this module's numbers: the tasks
    at exactly 0 minutes are SSI's 20-task Path 01, all in the driving band, the focus at 0.

    Seen red: holidays dropped from the calendar (the zero set changes)."""
    case = _case("ssi_uid67")
    table = _golden_table("golden/project2_5/Project5.mspdi.xml", case["focus_task_uid"])
    path = set(map(int, case["driving_slack_days_by_uid"]))
    assert len(path) == 20 and path == set(case["driving_path_uids"])
    assert {uid for uid, minutes in table.minutes if minutes == 0} == path
    assert all(_tier(_minutes_of(table, uid), table.per_day) == "DRIVING" for uid in path)
    assert table.of(case["focus_task_uid"]) == 0


def test_ssi_project5_focus_145_every_dependency_is_exact() -> None:
    """``test_ssi_driving_slack_uid145_exact``: SSI's 108 dependencies and no other task; each
    one's whole days; every slack a whole day; the 2 / 3 / 8 / 95 tier counts.

    Seen red: the lunch break not counted (slacks stop being whole days)."""
    case = _case("ssi_uid145")
    table = _golden_table("golden/project2_5/Project5.mspdi.xml", case["focus_task_uid"])
    expected = {int(uid): days for uid, days in case["driving_slack_days_by_uid"].items()}
    assert len(expected) == 108
    assert {uid: int(_days_of(table, uid)) for uid, _ in table.minutes} == expected
    assert all(minutes % 480 == 0 for _, minutes in table.minutes)
    assert table.of(case["focus_task_uid"]) == 0
    tiers = Counter(_tier(minutes, table.per_day) for _, minutes in table.minutes)
    assert dict(tiers) == case["tier_counts_default_bands"]
    on_path = {uid for uid, minutes in table.minutes if _tier(minutes, 480) == "DRIVING"}
    assert on_path == set(case["driving_path_uids"]) == {144, 145}


def test_ssi_large_test_file_focus_152_the_76_task_path_is_exact() -> None:
    """``test_ssi_driving_slack_uid152_exact``: the tasks under one day of slack are SSI's 76, and
    each reads the golden's 0 days.

    Seen red: the successor's calendar replaced by the project calendar (the set changes)."""
    case = _case("ssi_uid152")
    table = _golden_table("golden/ssi_uid152/Large_Test_File.mspdi.xml.gz", 152)
    path = set(map(int, case["driving_slack_days_by_uid"]))
    assert len(path) == 76
    assert {u for u, m in table.minutes if _tier(m, table.per_day) == "DRIVING"} == path
    for uid in path:
        assert float(_days_of(table, uid)) == case["driving_slack_days_by_uid"][str(uid)]
    assert table.of(152) == 0


def test_ssi_leveled_large_test_file_focus_152_all_783_dependencies() -> None:
    """``test_ssi_leveled_uid152``'s two assertions with its tolerances: the 60 critical tasks
    at 0.0 d and on the path; the trace is SSI's 783 tasks exactly; at least 775 within 0.02 d
    and none further than 1.01 d. (Measured: this module, like the engine's default mode it
    repeats, is within 0.02 d on 783 of 783, the worst 0.0058 d; the product's own test runs the
    engine with SSI's two "ignore" options, which gives 777 and a worst of 1.00 d.)

    Seen red: extra working days not counted; the +30 s rounding dropped."""
    case = _case("ssi_uid152_leveled")
    table = _golden_table(
        "golden/ssi_uid152_leveled/Large_Test_File_Leveled.mspdi.xml.gz", case["focus_task_uid"]
    )
    critical = {int(uid) for uid in case["critical_path_01_slack_by_uid"]}
    assert len(critical) == 60
    assert all(_tier(_minutes_of(table, uid), table.per_day) == "DRIVING" for uid in critical)
    assert all(float(_days_of(table, uid)) == 0.0 for uid in critical)
    every = {int(u): d for u, d in case["all_dependencies_driving_slack_by_uid"].items()}
    assert len(every) == 783 and {uid for uid, _ in table.minutes} == set(every)
    off = {uid: abs(float(_days_of(table, uid)) - days) for uid, days in every.items()}
    assert sum(1 for difference in off.values() if difference < 0.02) >= 775
    assert max(off.values()) <= 1.01
    assert sum(1 for difference in off.values() if difference < 0.02) == 783  # as measured


@pytest.mark.parametrize("snapshot", ["Hard_File", "Hard_File_updated"])
def test_ssi_hard_file_focus_155_the_nine_task_path(snapshot: str) -> None:
    """``test_ssi_hardfile_uid155``: the tasks at exactly 0 minutes are SSI's nine-task Path 01,
    in the driving band, at 0 whole days.

    Seen red: the lag ignored (a tenth task reaches 0)."""
    case = _case("ssi_hardfile_uid155")
    table = _golden_table(f"golden/fuse_hardfile/{snapshot}.mspdi.xml.gz", case["focus_task_uid"])
    path = set(case[snapshot]["driving_path_uids_ordered"])
    assert len(path) == 9
    assert {uid for uid, minutes in table.minutes if minutes == 0} == path
    assert all(_tier(_minutes_of(table, uid), table.per_day) == "DRIVING" for uid in path)
    days = {int(u): d for u, d in case[snapshot]["driving_slack_days_by_uid"].items()}
    assert {uid: int(_days_of(table, uid)) for uid in days} == days


@pytest.mark.parametrize("snapshot", ["Hard_File_updated3", "Hard_File_updated4_24h"])
def test_ssi_hard_file_8_hour_and_24_hour_every_row_within_a_hundredth(snapshot: str) -> None:
    """``test_ssi_hardfile_24h_uid155``: each of SSI's 100 rows within 0.01 d — fractions and
    negatives included — and the headline: 32 days on the 8-hour file, 18 on the 24-hour one.

    Seen red: the one-block day counted from midnight (the 24-hour rows move); the predecessor's
    calendar used."""
    case = _case("ssi_hardfile_24h_uid155")
    table = _golden_table(
        f"golden/ssi_hardfile_24h_uid155/{snapshot}.mspdi.xml.gz", case["focus_task_uid"]
    )
    expected = case[snapshot]["driving_slack_days_by_uid"]
    assert len(expected) == 100 and min(expected.values()) <= 0.0 < max(expected.values())
    off = {
        uid: (days, _days_of(table, int(uid)))
        for uid, days in expected.items()
        if abs(float(_days_of(table, int(uid))) - days) > 0.01
    }
    assert not off, off
    headline = 32.0 if snapshot == "Hard_File_updated3" else 18.0
    assert [float(_days_of(table, uid)) for uid in (379, 321, 381)] == [headline] * 3
