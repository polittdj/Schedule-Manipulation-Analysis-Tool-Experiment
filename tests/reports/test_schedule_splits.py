"""Where a task's recorded work STOPS — LODESTAR's reader held to its oracles (LODESTAR 2.5, the
split-bars work, stage S0; lead rulings R-80, R-81, R-83).

**The seam.** :func:`schedule_forensics.reports.schedule_read.read_mspdi` gives each task
``SchedTask.segments``: ``()`` when the file records one run of work (or none, or the task is a
summary or a milestone, or the rule WITHHOLDS it), else the task's worked segments, two or more
``(start, end)`` instants in order (DESIGN-v2 §3, "the stoppage rule": every Type 1 / Type 2
time-phased block of EVERY booking of the task, the unassigned one included; a block with no work
is a hole; a hole is a STOP only when a whole working day of the task's own calendar lies in it).
Written BEFORE the reader (stage S1 builds it): at the head every test here that reads a schedule
fails on the missing field, and S1 turns them green without editing this file.

**The oracles, none of them the reader's own output.** ``splits_oracle.MPXJ_W``: MPXJ's
``getWorkSplits`` on each committed ``.mpp``, merged where MPXJ's own calendar finds no whole
working day (``GapSplits.java``, regenerated and compared below wherever Java is present).
``splits_oracle.SCREEN``: MS Project's own screen, hand-typed, for the four bars the operator
showed. The synthetic schedules below: hand-written MSPDI built in this file (no fixture file),
each expectation worked out by hand from the rule's words.
"""

from __future__ import annotations

import datetime as dt
import gzip
import hashlib
import shutil
import subprocess
from functools import lru_cache
from pathlib import Path

import pytest

from reports import splits_oracle as so
from schedule_forensics.lodestar import intake
from schedule_forensics.reports import schedule_read as sr

REPO = Path(__file__).resolve().parents[2]
GENERATOR = REPO / "tests" / "reports" / "GapSplits.java"
MPXJ_LIB = REPO / "tools" / "mpxj" / "lib"
#: The committed MSPDI conversion of the twin (``Large_Test_File.mpp``, revision 4): read here with
#: no Java, so the twin's table is checked on every machine.
TWIN_XML = REPO / "tests" / "fixtures" / "golden" / "ssi_uid152" / "Large_Test_File.mspdi.xml.gz"
#: The four bars the operator showed (MS Project's screenshot, 2026-12-10).
SHOWN = (6997, 5541, 5540, 5543)

_JAVA = shutil.which("java")
needs_java = pytest.mark.skipif(
    _JAVA is None, reason="no Java runtime here: a committed .mpp cannot be read"
)
_MINUTE = "%Y-%m-%dT%H:%M"


# --- the reader's segments, as the oracles write them -----------------------------------------


def _shown(segments: tuple[tuple[dt.datetime, dt.datetime], ...]) -> tuple[str, ...]:
    """``SchedTask.segments`` written the way the table writes a segment: ``start/end``, local
    wall time, to the minute."""
    return tuple(f"{start:{_MINUTE}}/{end:{_MINUTE}}" for start, end in segments)


def _split(schedule: sr.Schedule) -> dict[int, tuple[str, ...]]:
    """Every task of ``schedule`` the reader calls split (two or more segments)."""
    return {task.uid: _shown(task.segments) for task in schedule.tasks if task.segments}


def _expected(entry: so.OracleFile) -> dict[int, tuple[str, ...]]:
    """MPXJ_W less the tasks the rule withholds: what the reader must give, task for task."""
    return {uid: segs for uid, segs in entry.segments.items() if uid not in entry.withheld}


def _difference(got: dict[int, tuple[str, ...]], want: dict[int, tuple[str, ...]]) -> str:
    """Unique IDs only, never a task's content."""
    only_got = sorted(set(got) - set(want))
    only_want = sorted(set(want) - set(got))
    differ = sorted(uid for uid in set(got) & set(want) if got[uid] != want[uid])
    return (
        f"split by the reader only: {only_got}; split in the table only: {only_want}; "
        f"split in both, segments differ: {differ}"
    )


@lru_cache(maxsize=2)
def _through_the_bridge(relative: str) -> sr.Schedule:
    """The committed ``.mpp`` through LODESTAR's own route: ``intake.take`` sniffs it, the bridge
    converts it with the vendored MPXJ, ``read_mspdi`` reads the XML — what the studio does."""
    path = REPO / relative
    got = intake.take(path.read_bytes(), path.name)
    assert got.schedule is not None, got.refusal
    return got.schedule


# --- the oracles hold -------------------------------------------------------------------------


@pytest.mark.parametrize("relative", sorted([*so.MPXJ_W, *so.NO_SPLIT]))
def test_the_table_was_made_from_the_committed_bytes(relative: str) -> None:
    """Every file the table speaks for is still the file it was generated from: a re-uploaded
    intake file moves its sha256 and this names it (the table is then regenerated, not edited)."""
    entry = so.MPXJ_W.get(relative)
    sha = entry.sha256 if entry is not None else so.NO_SPLIT[relative][0]
    assert hashlib.sha256((REPO / relative).read_bytes()).hexdigest() == sha, relative


def test_the_twin_in_the_table_is_ms_projects_own_screen_to_the_day() -> None:
    """The only oracle independent of MPXJ: the ten segments MS Project draws on the operator's
    four split bars (hand-typed from the screenshot) equal MPXJ_W on the committed twin, day for
    day — the first day of each segment and its last day, inclusive."""
    twin = so.MPXJ_W[so.TWIN]
    for uid in SHOWN:
        days = tuple(
            (start[:10], end[:10]) for start, end in (seg.split("/") for seg in twin.segments[uid])
        )
        assert days == so.SCREEN[uid], uid
    assert sum(len(so.SCREEN[uid]) for uid in SHOWN) == 10
    assert set(so.SCREEN) == set(SHOWN) and so.SCREEN_DAYS == 1


def _parse_generator(out: str) -> tuple[dict[str, so.OracleFile], dict[str, tuple[str, int]]]:
    """GapSplits.java's ``F`` / ``S`` / ``W`` lines as the table's two dictionaries."""
    split: dict[str, so.OracleFile] = {}
    quiet: dict[str, tuple[str, int]] = {}
    head: list[str] = []
    segments: dict[int, tuple[str, ...]] = {}
    withheld: dict[int, str] = {}

    def close() -> None:
        if not head:
            return
        path, sha, tasks, raw, _w, milestones, off = head
        assert milestones == "0", (path, "a split milestone: the table has no place for it")
        if int(raw):
            split[path] = so.OracleFile(sha, int(tasks), int(raw), int(off), segments, withheld)
        else:
            assert not segments and not withheld, path
            quiet[path] = (sha, int(tasks))

    for line in out.splitlines():
        kind, *rest = line.split("\t")
        if kind == "F":
            close()
            head, segments, withheld = rest, {}, {}
        elif kind == "S":
            segments[int(rest[0])] = tuple(rest[1].split(";"))
        elif kind == "W":
            withheld[int(rest[0])] = rest[1]
    close()
    return split, quiet


@needs_java
def test_the_table_regenerates_from_the_committed_mpp_files(tmp_path: Path) -> None:
    """R-83 L8: the committed table is re-derived, not trusted. GapSplits.java is run on every
    file the table names with the vendored MPXJ (the source-file launcher compiles it in memory —
    nothing is written into the tree; MPXJ's own scratch copy goes to a temporary folder) and its
    output must equal the literals, file for file, task for task, to the minute. Measured: about
    13 s for the 25 files in one JVM."""
    listed = subprocess.run(
        [str(_JAVA), "--list-modules"], capture_output=True, text=True, timeout=120, check=False
    )
    if "jdk.compiler" not in listed.stdout:
        pytest.skip(
            "this Java has no jdk.compiler module: GapSplits.java cannot be run from source"
        )
    files = sorted([*so.MPXJ_W, *so.NO_SPLIT])
    ran = subprocess.run(
        [
            str(_JAVA),
            f"-Djava.io.tmpdir={tmp_path}",
            "-cp",
            f"{MPXJ_LIB}/*",
            str(GENERATOR),
            *files,
        ],
        cwd=REPO,
        capture_output=True,
        text=True,
        timeout=600,
        check=False,
    )
    assert ran.returncode == 0, ran.stderr[-2000:]
    split, quiet = _parse_generator(ran.stdout)
    assert sorted([*split, *quiet]) == files
    assert quiet == so.NO_SPLIT
    for path, entry in so.MPXJ_W.items():
        assert split[path] == entry, (path, _difference(split[path].segments, entry.segments))


# --- the reader against the table: the committed files ----------------------------------------


def test_the_reader_splits_the_twins_committed_xml_exactly_as_the_table_does() -> None:
    """The committed conversion of the twin, read with no Java: every task the reader calls split
    is in MPXJ_W with the same segments to the minute, and every MPXJ_W task is split by the
    reader — 27 tasks, the operator's four bars among them."""
    schedule = sr.read_mspdi(gzip.decompress(TWIN_XML.read_bytes()), TWIN_XML.name)
    want = _expected(so.MPXJ_W[so.TWIN])
    got = _split(schedule)
    assert got == want, _difference(got, want)
    assert len(got) == 27 and set(SHOWN) <= set(got)


@needs_java
@pytest.mark.parametrize("relative", sorted(so.MPXJ_W))
def test_the_reader_splits_each_committed_mpp_exactly_as_the_table_does(relative: str) -> None:
    """Each committed ``.mpp`` MPXJ finds a split in, through LODESTAR's real route: the reader's
    split tasks are MPXJ_W's, segment for segment, to the minute; a task the rule WITHHOLDS
    (a reversed block, a worked block outside the task's span) carries no segments; every other
    task carries none. Measured: under 7 s for the largest file (conversion and read)."""
    entry = so.MPXJ_W[relative]
    schedule = _through_the_bridge(relative)
    assert sum(1 for task in schedule.tasks if not task.summary) >= entry.tasks
    got = _split(schedule)
    want = _expected(entry)
    assert got == want, (relative, _difference(got, want))
    for uid in entry.withheld:
        assert uid not in got, (relative, uid, "withheld, yet the reader gave it segments")


@needs_java
def test_the_four_bars_the_operator_showed_read_as_ms_project_draws_them() -> None:
    """The reader against MS Project's own screen, with nothing of MPXJ_W between them: the
    committed twin through the bridge, and the drawn days of the operator's four split bars."""
    schedule = _through_the_bridge(so.TWIN)
    tasks = {task.uid: task for task in schedule.tasks}
    for uid in SHOWN:
        days = tuple((s.date().isoformat(), e.date().isoformat()) for s, e in tasks[uid].segments)
        assert days == so.SCREEN[uid], uid


# --- the rule on hand-written schedules -------------------------------------------------------
#
# March 2025: Monday the 3rd, 10th, 17th, 24th. The project calendar (UID 1) works Monday to
# Friday, 08-12 and 13-17. Calendar 2 is the same week with Wednesday 2025-03-05 a holiday.

_NS = 'xmlns="http://schemas.microsoft.com/project"'
_HOURS = (
    "<WorkingTimes><WorkingTime><FromTime>08:00:00</FromTime><ToTime>12:00:00</ToTime>"
    "</WorkingTime><WorkingTime><FromTime>13:00:00</FromTime><ToTime>17:00:00</ToTime>"
    "</WorkingTime></WorkingTimes>"
)


def _calendar(uid: int, holidays: tuple[str, ...] = ()) -> str:
    week = "".join(
        f"<WeekDay><DayType>{day}</DayType><DayWorking>0</DayWorking></WeekDay>"
        if day in (1, 7)
        else f"<WeekDay><DayType>{day}</DayType><DayWorking>1</DayWorking>{_HOURS}</WeekDay>"
        for day in range(1, 8)
    )
    off = "".join(
        f"<WeekDay><DayType>0</DayType><DayWorking>0</DayWorking><TimePeriod>"
        f"<FromDate>{day}T00:00:00</FromDate><ToDate>{day}T23:59:00</ToDate></TimePeriod>"
        "</WeekDay>"
        for day in holidays
    )
    return (
        f"<Calendar><UID>{uid}</UID><Name>Calendar {uid}</Name><IsBaseCalendar>1</IsBaseCalendar>"
        f"<BaseCalendarUID>-1</BaseCalendarUID><WeekDays>{week}{off}</WeekDays></Calendar>"
    )


def _task(
    uid: int,
    start: str,
    finish: str,
    *,
    calendar: int | str | None = None,
    percent: int = 0,
    stop: str = "",
    summary: bool = False,
    milestone: bool = False,
) -> str:
    parts = [
        f"<UID>{uid}</UID><ID>{uid}</ID><Name>Activity {uid}</Name>",
        f"<Start>{start}</Start><Finish>{finish}</Finish>",
        f"<PercentComplete>{percent}</PercentComplete>",
    ]
    if calendar is not None:
        parts.append(f"<CalendarUID>{calendar}</CalendarUID>")
    if stop:
        parts.append(f"<Stop>{stop}</Stop>")
    if summary:
        parts.append("<Summary>1</Summary>")
    if milestone:
        parts.append("<Milestone>1</Milestone>")
    return f"<Task>{''.join(parts)}</Task>"


def _block(kind: int, start: str, finish: str, value: str | None) -> str:
    """One ``TimephasedData`` block: ``kind`` 2 actual work, 1 remaining; ``value`` None writes no
    ``<Value>`` (MS Project's "no work here")."""
    stored = "" if value is None else f"<Value>{value}</Value>"
    return (
        f"<TimephasedData><Type>{kind}</Type><UID>1</UID><Start>{start}</Start>"
        f"<Finish>{finish}</Finish><Unit>2</Unit>{stored}</TimephasedData>"
    )


def _booking(task: int, *blocks: str, resource: int = -65535) -> str:
    """One assignment; by default MS Project's unassigned booking (ResourceUID -65535)."""
    return (
        f"<Assignment><UID>{task * 10 + max(resource, 0)}</UID><TaskUID>{task}</TaskUID>"
        f"<ResourceUID>{resource}</ResourceUID>{''.join(blocks)}</Assignment>"
    )


def _mspdi(
    tasks: str,
    bookings: str = "",
    *,
    resources: str = "",
    calendars: str = "",
    project: int = 1,
    bare: bool = False,
) -> bytes:
    """A schedule on calendars 1 and 2 (and ``calendars``, more of them); ``project`` names the
    project's calendar. ``bare``: a file that holds NO calendar at all and names none."""
    held = "" if bare else f"<CalendarUID>{project}</CalendarUID>"
    listed = "" if bare else f"{_calendar(1)}{_calendar(2, ('2025-03-05',))}{calendars}"
    return (
        f'<?xml version="1.0" encoding="UTF-8"?><Project {_NS}><Name>splits</Name>'
        "<StartDate>2025-03-03T08:00:00</StartDate><MinutesPerDay>480</MinutesPerDay>"
        f"{held}<Calendars>{listed}</Calendars><Tasks>{tasks}</Tasks>"
        f"<Resources>{resources}</Resources><Assignments>{bookings}</Assignments></Project>"
    ).encode()


def _at(day: int, clock: str = "08:00") -> str:
    """2025-03-<day> at ``clock``, as MSPDI writes it."""
    return f"2025-03-{day:02d}T{clock}:00"


def _seg(first: int, last: int, start: str = "08:00", end: str = "17:00") -> str:
    """A segment as the table writes it: 2025-03-<first> ``start`` to 2025-03-<last> ``end``."""
    return f"2025-03-{first:02d}T{start}/2025-03-{last:02d}T{end}"


def _shapes(task: int, *runs: tuple[str, str]) -> str:
    """An unassigned booking of ``task`` working each ``(start, finish)`` of ``runs`` (actual
    work; the Value is any positive span — the rule reads only that it is more than zero)."""
    return _booking(task, *(_block(2, start, finish, "PT8H0M0S") for start, finish in runs))


def _with_week(uid: int, wednesday: str, extra: str = "", base: int = -1) -> str:
    """A calendar like :func:`_calendar`'s whose Wednesday entry is ``wednesday`` and which carries
    ``extra`` after its week (its exceptions, its work weeks)."""
    week = "".join(
        f"<WeekDay><DayType>{day}</DayType><DayWorking>0</DayWorking></WeekDay>"
        if day in (1, 7)
        else wednesday
        if day == 4
        else f"<WeekDay><DayType>{day}</DayType><DayWorking>1</DayWorking>{_HOURS}</WeekDay>"
        for day in range(1, 8)
    )
    return (
        f"<Calendar><UID>{uid}</UID><Name>Calendar {uid}</Name><IsBaseCalendar>1</IsBaseCalendar>"
        f"<BaseCalendarUID>{base}</BaseCalendarUID><WeekDays>{week}</WeekDays>{extra}</Calendar>"
    )


_WEDNESDAY = f"<WeekDay><DayType>4</DayType><DayWorking>1</DayWorking>{_HOURS}</WeekDay>"
#: Calendar 3: the project's week, with Wednesday 2025-03-05 worked 08:00-12:00 only (a working
#: exception with its own hours).
_HALF_WEDNESDAY = _with_week(
    3,
    _WEDNESDAY,
    "<Exceptions><Exception><EnteredByOccurrences>0</EnteredByOccurrences><TimePeriod>"
    "<FromDate>2025-03-05T00:00:00</FromDate><ToDate>2025-03-05T23:59:00</ToDate></TimePeriod>"
    "<Occurrences>1</Occurrences><Name>Short day</Name><Type>1</Type><DayWorking>1</DayWorking>"
    "<WorkingTimes><WorkingTime><FromTime>08:00:00</FromTime><ToTime>12:00:00</ToTime>"
    "</WorkingTime></WorkingTimes></Exception></Exceptions>",
)
#: Calendar 4: Wednesday is a working day whose times are not stated.
_UNSTATED_WEDNESDAY = _with_week(
    4, "<WeekDay><DayType>4</DayType><DayWorking>1</DayWorking></WeekDay>"
)


def _recurring(uid: int, *, working: bool) -> str:
    """Calendar ``uid``: the project's week and an exception recurring every Wednesday of March
    2025 (four occurrences over a 29-day period: a recurrence the reader does not read), a
    holiday or a working day."""
    hours = (
        "<WorkingTimes><WorkingTime><FromTime>06:00:00</FromTime><ToTime>20:00:00</ToTime>"
        "</WorkingTime></WorkingTimes>"
        if working
        else ""
    )
    return _with_week(
        uid,
        _WEDNESDAY,
        "<Exceptions><Exception><EnteredByOccurrences>1</EnteredByOccurrences><TimePeriod>"
        "<FromDate>2025-03-05T00:00:00</FromDate><ToDate>2025-04-02T23:59:00</ToDate>"
        "</TimePeriod><Occurrences>5</Occurrences><Name>Wednesdays</Name><Type>6</Type>"
        f"<Period>1</Period><DaysOfWeek>8</DaysOfWeek>"
        f"<DayWorking>{int(working)}</DayWorking>{hours}</Exception></Exceptions>",
    )


#: Calendar 6: the project's week with an alternate work week over 2025-03-03 .. 03-09.
_WORK_WEEK = _with_week(
    6,
    _WEDNESDAY,
    "<WorkWeeks><WorkWeek><TimePeriod><FromDate>2025-03-03T00:00:00</FromDate>"
    "<ToDate>2025-03-09T23:59:00</ToDate></TimePeriod><Name>Short week</Name><WeekDays>"
    "<WeekDay><DayType>4</DayType><DayWorking>1</DayWorking><WorkingTimes><WorkingTime>"
    "<FromTime>08:00:00</FromTime><ToTime>12:00:00</ToTime></WorkingTime></WorkingTimes>"
    "</WeekDay></WeekDays></WorkWeek></WorkWeeks>",
)


#: The 6997 shape: a week worked, a week booked with no work, a week worked (actual then
#: remaining). It splits: one STOP over five working days.
def _stopped(task: int, *, hole: str | None = None, extra: str = "") -> str:
    return _booking(
        task,
        _block(2, _at(3), _at(7, "17:00"), "PT40H0M0S"),
        _block(2, _at(10), _at(14, "17:00"), hole),
        _block(2, _at(17), _at(19, "17:00"), "PT24H0M0S"),
        _block(1, _at(20), _at(21, "17:00"), "PT16H0M0S"),
        extra,
    )


_STOPPED = (_seg(3, 7), _seg(17, 21))
_WEEKS = _task(1, _at(3), _at(21, "17:00"), percent=50)

#: name -> (the document, Unique ID -> the segments the rule gives it, worked out by hand)
CASES: dict[str, tuple[bytes, dict[int, tuple[str, ...]]]] = {
    "a booked week with no Value is a stop over working days": (
        _mspdi(_WEEKS, _stopped(1)),
        {1: _STOPPED},
    ),
    "a booked week with a zero Value is the same stop": (
        _mspdi(_WEEKS, _stopped(1, hole="PT0H0M0S")),
        {1: _STOPPED},
    ),
    "a hole over a weekend is no stop": (
        _mspdi(
            _task(1, _at(3), _at(14, "17:00")),
            _booking(
                1,
                _block(2, _at(3), _at(7, "17:00"), "PT40H0M0S"),
                _block(2, _at(8, "00:00"), _at(9, "23:59"), None),
                _block(1, _at(10), _at(14, "17:00"), "PT40H0M0S"),
            ),
        ),
        {1: ()},
    ),
    "a hole over a holiday of the task's own calendar is no stop; on the project's it is": (
        _mspdi(
            _task(1, _at(3), _at(7, "17:00"), calendar=2) + _task(2, _at(3), _at(7, "17:00")),
            _booking(
                1,
                _block(2, _at(3), _at(4, "17:00"), "PT16H0M0S"),
                _block(1, _at(6), _at(7, "17:00"), "PT16H0M0S"),
            )
            + _booking(
                2,
                _block(2, _at(3), _at(4, "17:00"), "PT16H0M0S"),
                _block(1, _at(6), _at(7, "17:00"), "PT16H0M0S"),
            ),
        ),
        {1: (), 2: (_seg(3, 4), _seg(6, 7))},
    ),
    "an intraday hole holds no whole working day and is no stop": (
        _mspdi(
            _task(1, _at(3), _at(7, "17:00")),
            _booking(
                1,
                _block(2, _at(3), _at(4, "12:00"), "PT12H0M0S"),
                _block(1, _at(5, "13:00"), _at(7, "17:00"), "PT20H0M0S"),
            ),
        ),
        {1: ()},
    ),
    "work on a non-working Saturday opens a segment after a stop": (
        _mspdi(
            _task(1, _at(3), _at(14, "17:00")),
            _booking(
                1,
                _block(2, _at(3), _at(5, "17:00"), "PT24H0M0S"),
                _block(2, _at(8), _at(8, "17:00"), "PT8H0M0S"),
                _block(1, _at(10), _at(14, "17:00"), "PT40H0M0S"),
            ),
        ),
        {1: (_seg(3, 5), _seg(8, 14))},
    ),
    "a reversed block withholds that task's segments, and only that task's": (
        _mspdi(
            _WEEKS + _task(2, _at(3), _at(21, "17:00"), percent=50),
            _stopped(1, extra=_block(2, _at(12), _at(11, "17:00"), None)) + _stopped(2),
        ),
        {1: (), 2: _STOPPED},
    ),
    "a worked block outside the task's span withholds that task's segments": (
        _mspdi(
            _WEEKS + _task(2, _at(3), _at(21, "17:00"), percent=50),
            _stopped(1, extra=_block(1, _at(24), _at(24, "17:00"), "PT8H0M0S")) + _stopped(2),
        ),
        {1: (), 2: _STOPPED},
    ),
    "an unreadable Value in an unassigned booking withholds the task and refuses no file": (
        _mspdi(
            _WEEKS + _task(2, _at(3), _at(21, "17:00"), percent=50),
            _stopped(1, extra=_block(1, _at(21), _at(21, "17:00"), "MARK")) + _stopped(2),
        ),
        {1: (), 2: _STOPPED},
    ),
    "two bookings whose union closes each one's hole are one segment": (
        _mspdi(
            _task(1, _at(3), _at(7, "17:00")),
            _booking(
                1,
                _block(2, _at(3), _at(4, "17:00"), "PT16H0M0S"),
                _block(1, _at(7), _at(7, "17:00"), "PT8H0M0S"),
                resource=1,
            )
            + _booking(1, _block(2, _at(5), _at(6, "17:00"), "PT16H0M0S"), resource=2),
            resources=(
                "<Resource><UID>1</UID><Name>Crew A</Name></Resource>"
                "<Resource><UID>2</UID><Name>Crew B</Name></Resource>"
            ),
        ),
        {1: ()},
    ),
    "a one-day segment before a stop is a segment of its own": (
        _mspdi(
            _WEEKS,
            _booking(
                1,
                _block(2, _at(3), _at(3, "17:00"), "PT8H0M0S"),
                _block(2, _at(4), _at(14, "17:00"), None),
                _block(2, _at(17), _at(19, "17:00"), "PT24H0M0S"),
                _block(1, _at(20), _at(21, "17:00"), "PT16H0M0S"),
            ),
        ),
        {1: (_seg(3, 3), _seg(17, 21))},
    ),
    "a task at 0 % split in its remaining work only": (
        _mspdi(
            _task(1, _at(3), _at(21, "17:00")),
            _booking(
                1,
                _block(1, _at(3), _at(7, "17:00"), "PT40H0M0S"),
                _block(1, _at(10), _at(14, "17:00"), "PT0H0M0S"),
                _block(1, _at(17), _at(21, "17:00"), "PT40H0M0S"),
            ),
        ),
        {1: _STOPPED},
    ),
    "a task with no blocks at all carries no segments": (
        _mspdi(_WEEKS + _task(2, _at(3), _at(21, "17:00")), _booking(2)),
        {1: (), 2: ()},
    ),
    "a summary and a milestone carry no segments whatever their bookings hold": (
        _mspdi(
            _task(1, _at(3), _at(21, "17:00"), summary=True)
            + _task(2, _at(3), _at(21, "17:00"), milestone=True),
            _stopped(1) + _stopped(2),
        ),
        {1: (), 2: ()},
    ),
    # --- lead ruling R-99: a pause is a stop when ALL of some day's working hours lie inside
    # its INSTANTS (R-83 L1's words), the days at its two ends included (the 187 shape) ---
    "no work from 08:00 to 17:00 of a working Wednesday is a stop; on its holiday it is not": (
        _mspdi(
            _task(1, _at(3), _at(7, "17:00")) + _task(2, _at(3), _at(7, "17:00"), calendar=2),
            _shapes(1, (_at(3), _at(5)), (_at(5, "17:00"), _at(7, "17:00")))
            + _shapes(2, (_at(3), _at(5)), (_at(5, "17:00"), _at(7, "17:00"))),
        ),
        {1: (_seg(3, 5, end="08:00"), _seg(5, 7, start="17:00")), 2: ()},
    ),
    "no work over two whole working days between an 08:00 end and a 17:00 resume is a stop": (
        _mspdi(
            _task(1, _at(3), _at(10, "17:00")),
            _shapes(1, (_at(3), _at(4)), (_at(5, "17:00"), _at(10, "17:00"))),
        ),
        {1: (_seg(3, 4, end="08:00"), _seg(5, 10, start="17:00"))},
    ),
    "a pause from one midnight to the next over a working day is a stop": (
        _mspdi(
            _task(1, _at(3), _at(7, "17:00")),
            _shapes(1, (_at(3), _at(5, "00:00")), (_at(6, "00:00"), _at(7, "17:00"))),
        ),
        {1: (_seg(3, 5, end="00:00"), _seg(6, 7, start="00:00"))},
    ),
    "a pause a minute short of a working day's last minute is no stop": (
        _mspdi(
            _task(1, _at(3), _at(7, "17:00")),
            _shapes(1, (_at(3), _at(5)), (_at(5, "16:59"), _at(7, "17:00"))),
        ),
        {1: ()},
    ),
    "a pause from a minute past a working day's first minute is no stop": (
        _mspdi(
            _task(1, _at(3), _at(7, "17:00")),
            _shapes(1, (_at(3), _at(5, "08:01")), (_at(5, "17:00"), _at(7, "17:00"))),
        ),
        {1: ()},
    ),
    "a working exception's own hours decide its day; the week's hours do not": (
        _mspdi(
            _task(1, _at(3), _at(7, "17:00"), calendar=3) + _task(2, _at(3), _at(7, "17:00")),
            _shapes(1, (_at(3), _at(5)), (_at(5, "12:00"), _at(7, "17:00")))
            + _shapes(2, (_at(3), _at(5)), (_at(5, "12:00"), _at(7, "17:00"))),
            calendars=_HALF_WEDNESDAY,
        ),
        {1: (_seg(3, 5, end="08:00"), _seg(5, 7, start="12:00")), 2: ()},
    ),
    # Wednesday's HOURS cannot be read on calendar 8 (a working recurrence from Wednesday 03-05,
    # whose days the reader leaves unread, R-109) — a calendar of an ALLOWED shape (lead ruling
    # R-114). Until R-114 these two cases stood on calendar 4, a working Wednesday that states no
    # times: MS Project's reader works such a day NO hours (MPXJ, SPL-FIX1's probe B), so it is no
    # longer read here at all — it withholds (``_NOT_ALLOWED`` below).
    "a pause that ends at midnight needs nothing of the next day's hours": (
        _mspdi(
            _task(1, _at(3), _at(7, "17:00"), calendar=8),
            _shapes(1, (_at(3), _at(4, "17:00")), (_at(5, "00:00"), _at(7, "17:00"))),
            calendars=_recurring(8, working=True),
        ),
        {1: ()},
    ),
    "a whole working day strictly inside a pause decides it without any day's hours": (
        _mspdi(
            _task(1, _at(3), _at(7, "17:00"), calendar=8),
            _shapes(1, (_at(3), _at(4, "17:00")), (_at(6), _at(7, "17:00"))),
            calendars=_recurring(8, working=True),
        ),
        {1: (_seg(3, 4), _seg(6, 7))},
    ),
    "a recurring holiday the reader does not read is judged as a working day": (
        _mspdi(
            _task(1, _at(3), _at(7, "17:00"), calendar=5),
            _shapes(1, (_at(3), _at(5)), (_at(5, "17:00"), _at(7, "17:00"))),
            calendars=_recurring(5, working=False),
        ),
        {1: (_seg(3, 5, end="08:00"), _seg(5, 7, start="17:00"))},
    ),
    "a task naming a calendar the file does not hold is judged on the project's": (
        _mspdi(_task(1, _at(3), _at(21, "17:00"), calendar=99), _stopped(1)),
        {1: _STOPPED},
    ),
    "a block of a second booking inside a longer one leaves one run of work": (
        _mspdi(
            _task(1, _at(3), _at(21, "17:00")),
            _booking(
                1,
                _block(2, _at(3), _at(12, "17:00"), "PT64H0M0S"),
                _block(1, _at(13), _at(21, "17:00"), "PT56H0M0S"),
                resource=1,
            )
            + _booking(1, _block(2, _at(4), _at(4, "17:00"), "PT8H0M0S"), resource=2),
            resources=(
                "<Resource><UID>1</UID><Name>Crew A</Name></Resource>"
                "<Resource><UID>2</UID><Name>Crew B</Name></Resource>"
            ),
        ),
        {1: ()},
    ),
    # lead ruling R-111 (2): a file with NO project calendar keeps MS Project's default week —
    # Monday to Friday — and a day a pause covers from midnight to midnight is judged on it. A file
    # that holds NO calendar at all (R-114 (1)); until R-114 this case was written with calendars 1
    # and 2 in the file and a project CalendarUID (77) naming none of them — the re-verifier's F2
    # shape, which no longer judges a pause (``_FILE_NOT_ALLOWED`` below)
    "a file with no project calendar judges a day a pause covers whole on the default week": (
        _mspdi(
            _task(1, _at(3), _at(7, "17:00")),
            _shapes(1, (_at(3), _at(5, "00:00")), (_at(6, "00:00"), _at(7, "17:00"))),
            bare=True,
        ),
        {1: (_seg(3, 5, end="00:00"), _seg(6, 7, start="00:00"))},
    ),
    # R-102 / R-111: a HOLIDAY the reader IGNORES (Occurrences 3 over a two-day period, 03-04 ..
    # 03-05) withholds nothing, even where its one day — yearly, 6 March, a Thursday — lies
    # outside its period: it can only take time away, so ignoring it can only find a stop (MPXJ
    # takes Thursday 03-06 off and finds none — the named limit's direction, not a hidden stop)
    "an ignored holiday whose day falls outside its period withholds nothing": (
        _mspdi(
            _task(1, _at(3), _at(7, "17:00"), calendar=52),
            _shapes(1, (_at(3), _at(5, "17:00")), (_at(7), _at(7, "17:00"))),
            calendars=_with_week(
                52,
                _WEDNESDAY,
                "<Exceptions><Exception><EnteredByOccurrences>1</EnteredByOccurrences><TimePeriod>"
                "<FromDate>2025-03-04T00:00:00</FromDate><ToDate>2025-03-05T23:59:00</ToDate>"
                "</TimePeriod><Occurrences>3</Occurrences><Name>Holiday</Name><Type>2</Type>"
                "<Month>2</Month><MonthDay>6</MonthDay><DayWorking>0</DayWorking></Exception>"
                "</Exceptions>",
            ),
        ),
        {1: (_seg(3, 5), _seg(7, 7))},
    ),
    # --- lead ruling R-121, the second verifier's survivors (SPL-FIX2) ---
    # T-A (M6): the day a pause BEGINS on, judged by its hours when the pause ends on a LATER day —
    # every case above whose pause begins at 08:00 ends on the same day or at midnight. BY HAND:
    # the pause from Wednesday 08:00 to Thursday 08:00 holds all of Wednesday's working time
    # (08-12, 13-17), so the file records a stop; from Friday 08:00 to Monday 08:00 all of
    # Friday's. MPXJ splits both (SPL-FIX2's notes).
    "no work from 08:00 one working day to 08:00 the next is a stop": (
        _mspdi(
            _task(1, _at(3), _at(7, "17:00")),
            _shapes(1, (_at(3), _at(5)), (_at(6), _at(7, "17:00"))),
        ),
        {1: (_seg(3, 5, end="08:00"), _seg(6, 7))},
    ),
    "no work from Friday 08:00 to Monday 08:00 is a stop: Friday's working time lies in it": (
        _mspdi(
            _task(1, _at(3), _at(14, "17:00")),
            _shapes(1, (_at(3), _at(7)), (_at(10), _at(14, "17:00"))),
        ),
        {1: (_seg(3, 7, end="08:00"), _seg(10, 14))},
    ),
    # T-C (M23): a pause on 9999-12-31 — the last day a date can name — is judged without a date
    # stepped past it. BY HAND: Friday 9999-12-31 is worked 08-12 and 13-17; a pause from 09:00
    # to 10:00 holds none of a day's whole working time: one run of work.
    "a pause on the last day a date can name is judged with no date stepped past it": (
        _mspdi(
            _task(1, "9999-12-27T08:00:00", "9999-12-31T17:00:00"),
            _shapes(
                1,
                ("9999-12-27T08:00:00", "9999-12-31T09:00:00"),
                ("9999-12-31T10:00:00", "9999-12-31T17:00:00"),
            ),
        ),
        {1: ()},
    ),
    # T-B (M13): a block whose Value has more digits than a span of time can mean (the product's
    # decimal context overflows on it) is a block that cannot be read: task 1 withheld, task 2
    # judged, the file read — never an error out of the reader
    "a Value with more digits than a span can mean withholds the task and refuses no file": (
        _mspdi(
            _WEEKS + _task(2, _at(3), _at(21, "17:00"), percent=50),
            _stopped(1, extra=_block(1, _at(21), _at(21, "17:00"), f"PT{'9' * 1_000_001}H"))
            + _stopped(2),
        ),
        {1: (), 2: _STOPPED},
    ),
}

#: The cases above that lead ruling R-99 and the first verifier's survivors added (SPL-FIX1):
#: every task of each is JUDGED — none withheld — so a ``()`` there means one run of work.
JUDGED = (
    "no work from 08:00 to 17:00 of a working Wednesday is a stop; on its holiday it is not",
    "no work over two whole working days between an 08:00 end and a 17:00 resume is a stop",
    "a pause from one midnight to the next over a working day is a stop",
    "a pause a minute short of a working day's last minute is no stop",
    "a pause from a minute past a working day's first minute is no stop",
    "a working exception's own hours decide its day; the week's hours do not",
    "a pause that ends at midnight needs nothing of the next day's hours",
    "a whole working day strictly inside a pause decides it without any day's hours",
    "a recurring holiday the reader does not read is judged as a working day",
    "a task naming a calendar the file does not hold is judged on the project's",
    "a block of a second booking inside a longer one leaves one run of work",
    "a file with no project calendar judges a day a pause covers whole on the default week",
    "an ignored holiday whose day falls outside its period withholds nothing",
    # lead ruling R-121 (SPL-FIX2): the second verifier's survivors T-A and T-C
    "no work from 08:00 one working day to 08:00 the next is a stop",
    "no work from Friday 08:00 to Monday 08:00 is a stop: Friday's working time lies in it",
    "a pause on the last day a date can name is judged with no date stepped past it",
)


@pytest.mark.parametrize("name", JUDGED)
def test_a_judged_case_withholds_no_task(name: str) -> None:
    """Each R-99 case's ``()`` is a verdict, not a refusal: no task of it carries a withheld
    reason (a withheld task's segments are ``()`` too, so the case's own test cannot tell).

    Seen red: the day a pause ends on consulted for its hours when the pause ends at that day's
    midnight (the case "a pause that ends at midnight ..." is then withheld for hours unread)."""
    schedule = sr.read_mspdi(CASES[name][0], "splits.xml")
    assert {task.uid: task.segments_withheld for task in schedule.tasks} == {
        task.uid: "" for task in schedule.tasks
    }


#: name -> (the document, Unique ID -> the reason the reader WITHHOLDS it for) — a pause whose
#: verdict turns on a day whose working hours the reader cannot read (lead ruling R-99 (iii)):
#: never a guess, never taken for one run of work.
HOURS_UNREAD: dict[str, tuple[bytes, dict[int, str]]] = {
    "a pause beside a working day whose times the calendar does not state": (
        _mspdi(
            _task(1, _at(3), _at(7, "17:00"), calendar=4) + _task(2, _at(3), _at(7, "17:00")),
            _shapes(1, (_at(3), _at(4, "17:00")), (_at(5), _at(7, "17:00")))
            + _shapes(2, (_at(3), _at(4, "17:00")), (_at(5), _at(7, "17:00"))),
            calendars=_UNSTATED_WEDNESDAY,
        ),
        {1: sr.SEGMENTS_HOURS_UNREAD},
    ),
    "a pause in a schedule whose project calendar is not in the file": (
        _mspdi(
            _task(1, _at(3), _at(7, "17:00")),
            _shapes(1, (_at(3), _at(4, "17:00")), (_at(5), _at(7, "17:00"))),
            project=77,
        ),
        {1: sr.SEGMENTS_HOURS_UNREAD},
    ),
    "a pause beside a day a recurring working exception may work": (
        _mspdi(
            _task(1, _at(3), _at(7, "17:00"), calendar=5),
            _shapes(1, (_at(3), _at(4, "17:00")), (_at(5), _at(7, "17:00"))),
            calendars=_recurring(5, working=True),
        ),
        {1: sr.SEGMENTS_HOURS_UNREAD},
    ),
    "a pause beside a day of an alternate work week": (
        _mspdi(
            _task(1, _at(3), _at(7, "17:00"), calendar=6),
            _shapes(1, (_at(3), _at(4, "17:00")), (_at(5), _at(7, "17:00"))),
            calendars=_WORK_WEEK,
        ),
        {1: sr.SEGMENTS_HOURS_UNREAD},
    ),
    # lead ruling R-109 (MF15): a calendar not in the file is never taken for one whose hours
    # are known — not even on the days the default week does not work
    "a pause between two days off of a project calendar that is not in the file": (
        _mspdi(
            _task(1, _at(7), _at(10, "17:00")),
            _shapes(1, (_at(7), _at(8, "10:00")), (_at(9, "10:00"), _at(10, "17:00"))),
            project=77,
        ),
        {1: sr.SEGMENTS_HOURS_UNREAD},
    ),
    # the same two, in a file that holds NO calendar at all — since lead ruling R-114 the two
    # above are withheld before an hour is asked (calendars held, the project's naming none:
    # not an allowed shape); here the default week is read, and only its HOURS are unknown
    "a pause in a schedule that holds no calendar at all": (
        _mspdi(
            _task(1, _at(3), _at(7, "17:00")),
            _shapes(1, (_at(3), _at(4, "17:00")), (_at(5), _at(7, "17:00"))),
            bare=True,
        ),
        {1: sr.SEGMENTS_HOURS_UNREAD},
    ),
    "a pause between two days off of a schedule that holds no calendar at all": (
        _mspdi(
            _task(1, _at(7), _at(10, "17:00")),
            _shapes(1, (_at(7), _at(8, "10:00")), (_at(9, "10:00"), _at(10, "17:00"))),
            bare=True,
        ),
        {1: sr.SEGMENTS_HOURS_UNREAD},
    ),
    # lead ruling R-121, T-D (M33): two WORKING entries that give Wednesday 2025-03-05 different
    # hours — 08-17, then 08-12 — and a pause from 08:00 to 12:00 of it. MPXJ takes the LATER
    # entry's hours (a stop here; none with the two written the other way round: SPL-V2's demo33,
    # SPL-FIX2's probe_d0): which hours the file means cannot be read, so the task is withheld —
    # never one entry's hours taken for the file's. As <Exception>s, and as DayType-0 entries in a
    # calendar with no exceptions (the older form, which MPXJ then reads the same way).
    "a pause on a day two working exceptions give different hours": (
        _mspdi(
            _task(1, _at(3), _at(7, "17:00"), calendar=9),
            _shapes(1, (_at(3), _at(5)), (_at(5, "12:00"), _at(7, "17:00"))),
            calendars=_with_week(
                9,
                _WEDNESDAY,
                "<Exceptions>"
                + "".join(
                    "<Exception><EnteredByOccurrences>0</EnteredByOccurrences><TimePeriod>"
                    "<FromDate>2025-03-05T00:00:00</FromDate><ToDate>2025-03-05T23:59:00</ToDate>"
                    f"</TimePeriod><Occurrences>1</Occurrences><Name>{name}</Name><Type>1</Type>"
                    "<DayWorking>1</DayWorking><WorkingTimes><WorkingTime><FromTime>08:00:00"
                    f"</FromTime><ToTime>{end}:00</ToTime></WorkingTime></WorkingTimes></Exception>"
                    for name, end in (("Long", "17:00"), ("Short", "12:00"))
                )
                + "</Exceptions>",
            ),
        ),
        {1: sr.SEGMENTS_HOURS_UNREAD},
    ),
    "a pause on a day two working DayType-0 entries give different hours": (
        _mspdi(
            _task(1, _at(3), _at(7, "17:00"), calendar=10),
            _shapes(1, (_at(3), _at(5)), (_at(5, "12:00"), _at(7, "17:00"))),
            calendars=_with_week(
                10,
                _WEDNESDAY
                + "".join(
                    "<WeekDay><DayType>0</DayType><DayWorking>1</DayWorking><TimePeriod>"
                    "<FromDate>2025-03-05T00:00:00</FromDate><ToDate>2025-03-05T23:59:00</ToDate>"
                    "</TimePeriod><WorkingTimes><WorkingTime><FromTime>08:00:00</FromTime>"
                    f"<ToTime>{end}:00</ToTime></WorkingTime></WorkingTimes></WeekDay>"
                    for end in ("17:00", "12:00")
                ),
            ),
        ),
        {1: sr.SEGMENTS_HOURS_UNREAD},
    ),
}


@pytest.mark.parametrize("name", list(HOURS_UNREAD))
def test_a_pause_beside_a_day_whose_hours_are_not_read_withholds_the_task(name: str) -> None:
    """R-99 (iii): where a pause is a stop or not only by the hours of a day at one of its ends,
    and the reader cannot read that day's hours, the task's segments are WITHHELD by the fixed
    reason — ``()``, never taken for one run of work; any other task of the file is judged as
    ever (task 2 of the first case: the same pause on the project calendar, no stop), and the
    file is read.

    Seen red: the hours of an unstated day taken as the week's dominant day; the default
    calendar's hours taken as 08:00-17:00; a recurring working exception's period ignored; an
    alternate work week ignored; a calendar that is not in the file taken as known (MF15: the
    days off of the default week then read as no working time, and the pause from Saturday
    10:00 to Sunday 10:00 joined into one run); on the tree before R-121, two working entries
    that disagree taken as the later one's hours (M33: the pause from 08:00 to 12:00 of the
    exceptions' Wednesday then a stop; SPL-FIX2 — since R-121's F2 the same two are refused
    before an hour is asked, so M33 changes nothing and the check that withholds them now is
    the one that turns this red when it is removed)."""
    data, want = HOURS_UNREAD[name]
    schedule = sr.read_mspdi(data, "splits.xml")
    got = {task.uid: task.segments_withheld for task in schedule.tasks if task.segments_withheld}
    assert got == want
    for task in schedule.tasks:
        assert task.segments == (), task.uid


_EIGHT_TO_FIVE = (
    "<WorkingTimes><WorkingTime><FromTime>08:00:00</FromTime><ToTime>17:00:00</ToTime>"
    "</WorkingTime></WorkingTimes>"
)


def _exception(
    first: str, last: str, *, working: bool, occurrences: int = 1, weekly: str = ""
) -> str:
    """One calendar exception from 2025-03-<first> (or a full ``YYYY-MM-DD``) to ``last``, whole
    days; worked 08:00-17:00 when ``working``; ``weekly`` the bits of the days a WEEKLY recurrence
    falls on (a recurrence, which the reader does not read)."""
    first, last = (day if "-" in day else f"2025-03-{int(day):02d}" for day in (first, last))
    recurrence = f"<Period>1</Period><DaysOfWeek>{weekly}</DaysOfWeek>" if weekly else ""
    return (
        f"<Exception><EnteredByOccurrences>{int(bool(weekly))}</EnteredByOccurrences><TimePeriod>"
        f"<FromDate>{first}T00:00:00</FromDate><ToDate>{last}T23:59:00</ToDate></TimePeriod>"
        f"<Occurrences>{occurrences}</Occurrences><Name>Exception</Name>"
        f"<Type>{6 if weekly else 1}</Type>{recurrence}<DayWorking>{int(working)}</DayWorking>"
        f"{_EIGHT_TO_FIVE if working else ''}</Exception>"
    )


def _adding(
    uid: int, *exceptions: str, work_week: tuple[str, str, tuple[int, ...]] | None = None
) -> str:
    """Calendar ``uid``: the project's week, with ``exceptions`` and, where given, an alternate
    work week ``(first, last, day types it works 08:00-17:00)`` over 2025-03-<first> .. <last>."""
    extra = f"<Exceptions>{''.join(exceptions)}</Exceptions>" if exceptions else ""
    if work_week is not None:
        first, last, day_types = work_week
        days = "".join(
            f"<WeekDay><DayType>{day}</DayType><DayWorking>1</DayWorking>{_EIGHT_TO_FIVE}</WeekDay>"
            for day in day_types
        )
        extra += (
            f"<WorkWeeks><WorkWeek><TimePeriod><FromDate>2025-03-{int(first):02d}T00:00:00"
            f"</FromDate><ToDate>2025-03-{int(last):02d}T23:59:00</ToDate></TimePeriod>"
            f"<Name>Weekend shift</Name><WeekDays>{days}</WeekDays></WorkWeek></WorkWeeks>"
        )
    return _with_week(uid, _WEDNESDAY, extra)


#: A week of dated holidays (read), so that no weekday lies between a pause's two Saturdays.
_WEEK_OFF = _exception("10", "14", working=False)
#: Lead ruling R-109: name -> (the day the pause ends and the day the work resumes — Friday 17:00
#: to 08:00 of that day —, a calendar that ADDS working time on a date strictly between the two
#: by a DATED working exception, which the reader reads, and one that adds the same time by a
#: shape the reader does NOT read). Every pause lies over days the project's week does not work.
_ADDED_BETWEEN: dict[str, tuple[int, tuple[int, str], tuple[int, str]]] = {
    # SPL-FIX1's probe_hidden.py, the R-102 (b) survivor: Saturday and Sunday worked
    "an alternate work week over the weekend": (
        10,
        (11, _adding(11, _exception("8", "9", working=True))),
        (12, _adding(12, work_week=("8", "9", (1, 7)))),
    ),
    "a working Saturday that recurs every week": (
        17,
        (
            13,
            _adding(
                13,
                _WEEK_OFF,
                _exception("8", "8", working=True),
                _exception("15", "15", working=True),
            ),
        ),
        (
            14,
            _adding(14, _WEEK_OFF, _exception("8", "15", working=True, occurrences=2, weekly="64")),
        ),
    ),
    "a working exception's days past the reader's cap": (
        10,
        (15, _adding(15, _exception("8", "9", working=True))),
        # 2024-03-07 .. 2025-03-09 is 368 days: the first 366 (to Friday 2025-03-07) are read
        (16, _adding(16, _exception("2024-03-07", "2025-03-09", working=True))),
    ),
    "an alternate work week over the Sunday only (not the first date between)": (
        10,
        (17, _adding(17, _exception("9", "9", working=True))),
        (18, _adding(18, work_week=("9", "9", (1,)))),
    ),
    # lead ruling R-114: a calendar with a work week is no longer read at all (an alternate work
    # week is outside the allowlist), so the case above is withheld before R-109's check is
    # reached; the same Sunday, worked by a weekly RECURRENCE over that one day (an allowed
    # shape: two occurrences over a one-day period, unread, its pattern on the day), keeps
    # R-109's check on a date that is not the first strictly between
    "a working Sunday that recurs every week (not the first date between)": (
        10,
        (19, _adding(19, _exception("9", "9", working=True))),
        (20, _adding(20, _exception("9", "9", working=True, occurrences=2, weekly="1"))),
    ),
}


@pytest.mark.parametrize("name", list(_ADDED_BETWEEN))
def test_unread_time_a_calendar_adds_on_any_date_of_a_pause_withholds_the_task(name: str) -> None:
    """Lead ruling R-109 (R-99 (iii)'s "never a guess" on EVERY date of a pause). The same pause,
    from Friday 2025-03-07 17:00 to 08:00 of a later Monday, on two calendars: on task 1's the
    days between gain working time by a DATED exception, which the reader reads; on task 2's the
    same days gain it by a shape the reader does not read (an alternate work week, a weekly
    recurrence, the days of a working exception past :data:`sr._MAX_EXCEPTION_RANGE_DAYS`).
    BY HAND from R-83 L1's words: a day worked 08:00-17:00 lies wholly inside the pause, so the
    FILE records a stop — task 1 splits there. Task 2's calendar, as the reader builds it, works
    none of those days: judged on it the pause holds no working day, the bar would be shaded
    across a stop (a HIDDEN stop, LAW 2). So task 2 is WITHHELD, by the reason that names hours
    not read — never ``()`` with nothing withheld. (An unread shape that can only REMOVE time —
    a recurring holiday — withholds nothing: the test below and R-102.)

    Seen red: on the tree before R-109 (task 2 ``()``, withheld ``''``, in all four); the
    strictly-between check removed; the check limited to the first date strictly between (the
    Sunday-only work week)."""
    resume, (read_uid, read), (unread_uid, unread) = _ADDED_BETWEEN[name]
    end, start = _at(7, "17:00"), _at(resume)
    data = _mspdi(
        _task(1, _at(3), _at(21, "17:00"), calendar=read_uid)
        + _task(2, _at(3), _at(21, "17:00"), calendar=unread_uid),
        "".join(_shapes(uid, (_at(3), end), (start, _at(21, "17:00"))) for uid in (1, 2)),
        calendars=read + unread,
    )
    tasks = {task.uid: task for task in sr.read_mspdi(data, "splits.xml").tasks}
    assert _shown(tasks[1].segments) == (_seg(3, 7), _seg(resume, 21))
    assert tasks[1].segments_withheld == ""
    assert (_shown(tasks[2].segments), tasks[2].segments_withheld) == ((), sr.SEGMENTS_HOURS_UNREAD)


# --- lead ruling R-111: a pause is judged only on a calendar the reader reads FAITHFULLY ---------
#
# Calendars written the way the schema orders an exception's elements (EnteredByOccurrences,
# TimePeriod, Occurrences, Name, Type, Period, DaysOfWeek, MonthItem, MonthPosition, Month,
# MonthDay, DayWorking, WorkingTimes). An exception MS Project's readers take as a RECURRENCE is
# one of Type 2 to 6, or of Type 1 / 7 with a Period other than 1 (MPXJ's ``MSPDIReader``).


def _week_entries(working: tuple[int, ...], listed: tuple[int, ...] = tuple(range(1, 8))) -> str:
    """``<WeekDay>`` entries for the day types ``listed`` (1 = Sunday ... 7 = Saturday), those in
    ``working`` worked 08:00-17:00."""
    return "".join(
        f"<WeekDay><DayType>{day}</DayType><DayWorking>1</DayWorking>{_EIGHT_TO_FIVE}</WeekDay>"
        if day in working
        else f"<WeekDay><DayType>{day}</DayType><DayWorking>0</DayWorking></WeekDay>"
        for day in listed
    )


def _bare(uid: int, week: str | None, *exceptions: str, base: int = -1) -> str:
    """Calendar ``uid`` with the ``<WeekDays>`` entries ``week`` (``None``: no ``<WeekDays>`` at
    all) and ``exceptions``; derived from calendar ``base`` when it is not -1."""
    days = "" if week is None else f"<WeekDays>{week}</WeekDays>"
    extra = f"<Exceptions>{''.join(exceptions)}</Exceptions>" if exceptions else ""
    return (
        f"<Calendar><UID>{uid}</UID><Name>Calendar {uid}</Name>"
        f"<IsBaseCalendar>{int(base == -1)}</IsBaseCalendar>"
        f"<BaseCalendarUID>{base}</BaseCalendarUID>"
        f"{days}{extra}</Calendar>"
    )


def _shaped(first: str, last: str, fields: str, *, working: bool) -> str:
    """One exception over 2025-03-<first> .. <last> (or full dates), with ``fields`` (its
    Occurrences / Type / Period / pattern elements, as written) between the period and
    DayWorking."""
    first, last = (day if "-" in day else f"2025-03-{int(day):02d}" for day in (first, last))
    return (
        f"<Exception><EnteredByOccurrences>0</EnteredByOccurrences><TimePeriod>"
        f"<FromDate>{first}T00:00:00</FromDate><ToDate>{last}T23:59:00</ToDate></TimePeriod>"
        f"{fields}<DayWorking>{int(working)}</DayWorking>{_EIGHT_TO_FIVE if working else ''}"
        "</Exception>"
    )


_MON_TO_FRI = (2, 3, 4, 5, 6)
#: The pauses (where the work stops, where it resumes): over the weekend, over Saturday from
#: midnight to midnight, over Wednesday 2025-03-05, over Thursday 2025-03-06.
_OVER_WEEKEND = (_at(7, "17:00"), _at(10))
_OVER_SATURDAY = (_at(8, "00:00"), _at(9, "00:00"))
_OVER_WEDNESDAY = (_at(4, "17:00"), _at(6))
_OVER_THURSDAY = (_at(5, "17:00"), _at(7))
#: Calendar 41: Monday to Friday, and Saturday 2025-03-08 a DATED working day (read).
_SATURDAY_WORKED = _bare(
    41, _week_entries(_MON_TO_FRI), _shaped("8", "8", "<Occurrences>1</Occurrences>", working=True)
)
#: Calendar 44: Monday to Friday, and every Wednesday of March 2025 a DATED holiday (read).
_WEDNESDAYS_OFF = _bare(
    44,
    _week_entries(_MON_TO_FRI),
    *(
        _shaped(day, day, "<Occurrences>1</Occurrences>", working=False)
        for day in ("5", "12", "19", "26")
    ),
)


def _no_week_day_worked(uid: int) -> str:
    """Calendar ``uid`` as the file states it: NO weekday worked, its working days given by DATED
    exceptions (03-03 .. 03-07, Saturday 03-08, 03-10 .. 03-14) — a calendar the reader's
    single-pattern model cannot build."""
    return _bare(
        uid,
        _week_entries(()),
        _shaped("3", "7", "<Occurrences>5</Occurrences>", working=True),
        _shaped("8", "8", "<Occurrences>1</Occurrences>", working=True),
        _shaped("10", "14", "<Occurrences>5</Occurrences>", working=True),
    )


_WEEKLY_WEDNESDAY = "<Type>6</Type><Period>1</Period><DaysOfWeek>8</DaysOfWeek>"
#: name -> (the pause, the CONTROL — the calendar on which the reader reads the file's days, task 1
#: (None: the project's, calendar 1) —, the calendar the reader does not read faithfully, task 2
#: and task 3 (None: the project's, ``project``), the calendar's XML, the project's calendar UID).
#: BY HAND, from R-83 L1's words and each calendar's days as the schema gives them (MPXJ read
#: each file the same way: SPL-FIX1's notes, R-111): a day worked 08:00-17:00 lies wholly inside
#: each pause, so the FILE records a stop — task 1 splits there. On the calendar of task 2 the
#: reader's own reading finds none (a HIDDEN stop) or one the file may not have.
_UNFAITHFUL: dict[str, tuple[tuple[str, str], int | None, int | None, str, int]] = {
    # SPL-RV1's H-A: the task's own calendar is in the file and cannot be built
    "a task's calendar the file holds that the reader cannot build": (
        _OVER_WEEKEND,
        41,
        40,
        _SATURDAY_WORKED + _no_week_day_worked(40),
        1,
    ),
    # SPL-RV1's H-A2: the PROJECT's calendar is in the file and cannot be built (the Mon-Fri
    # default is for a file that holds no project calendar at all)
    "a project calendar the file holds that the reader cannot build": (
        _OVER_SATURDAY,
        41,
        None,
        _SATURDAY_WORKED + _no_week_day_worked(42),
        42,
    ),
    # SPL-RV1's H-D: a derived calendar listing only the day it changes; its base works Wednesday
    "a derived calendar that lists one weekday": (
        _OVER_WEDNESDAY,
        None,
        48,
        _bare(48, _week_entries((7,), (7,)), base=1),
        1,
    ),
    # R-111 (3): any derived calendar — even one that lists all seven days
    "a derived calendar that lists all seven days": (
        _OVER_WEDNESDAY,
        None,
        51,
        _bare(51, _week_entries((*_MON_TO_FRI, 7)), base=1),
        1,
    ),
    # SPL-RV1's H-F: a weekly holiday with NO <Occurrences>, read as a range of holidays
    "a weekly holiday written with no Occurrences": (
        _OVER_THURSDAY,
        44,
        43,
        _WEDNESDAYS_OFF
        + _bare(
            43, _week_entries(_MON_TO_FRI), _shaped("5", "26", _WEEKLY_WEDNESDAY, working=False)
        ),
        1,
    ),
    # the same class: Occurrences equal to the period's days is no proof every day is one
    "a weekly holiday whose Occurrences equal its period's days": (
        _OVER_THURSDAY,
        44,
        45,
        _WEDNESDAYS_OFF
        + _bare(
            45,
            _week_entries(_MON_TO_FRI),
            _shaped("5", "11", "<Occurrences>7</Occurrences>" + _WEEKLY_WEDNESDAY, working=False),
        ),
        1,
    ),
    # every second day, 03-05 and 03-07, off — Thursday 03-06 worked
    "a holiday every second day written with no Occurrences": (
        _OVER_THURSDAY,
        44,
        46,
        _WEDNESDAYS_OFF
        + _bare(
            46,
            _week_entries(_MON_TO_FRI),
            _shaped("5", "7", "<Type>1</Type><Period>2</Period>", working=False),
        ),
        1,
    ),
    # a WORKING yearly day (8 March) whose period (03-04 .. 03-05) it does not fall in: its day
    # lies outside the period the reader leaves unread
    "a working yearly day outside its own period": (
        _OVER_WEEKEND,
        41,
        47,
        _SATURDAY_WORKED
        + _bare(
            47,
            _week_entries(_MON_TO_FRI),
            _shaped(
                "4",
                "5",
                "<Occurrences>3</Occurrences><Type>2</Type><Month>2</Month><MonthDay>8</MonthDay>",
                working=True,
            ),
        ),
        1,
    ),
    # R-111 (3'): a week that does not list the seven days (every committed schedule lists
    # all seven)
    "a calendar whose week lists Saturday only": (
        _OVER_WEDNESDAY,
        None,
        49,
        _bare(49, _week_entries((7,), (7,))),
        1,
    ),
    # a calendar with no week at all: the reader would substitute the Mon-Fri default
    "a calendar with no week at all": (_OVER_WEDNESDAY, None, 50, _bare(50, None), 1),
}


def _unfaithful(name: str) -> bytes:
    """The case's schedule: tasks 1 and 2 hold the case's pause (task 1 on the control's calendar,
    task 2 on the unfaithful one); task 3, on the unfaithful calendar, one run of work."""
    (stop, resume), control, unfaithful, calendars, project = _UNFAITHFUL[name]
    last = _at(14, "17:00")
    return _mspdi(
        _task(1, _at(3), last, calendar=control)
        + _task(2, _at(3), last, calendar=unfaithful)
        + _task(3, _at(3), last, calendar=unfaithful),
        _shapes(1, (_at(3), stop), (resume, last))
        + _shapes(2, (_at(3), stop), (resume, last))
        + _shapes(3, (_at(3), last)),
        calendars=calendars,
        project=project,
    )


#: R-111's cases as withhold cases (``test_schedule_read`` pins the reader's counting note on them).
UNFAITHFUL: dict[str, tuple[bytes, dict[int, str]]] = {
    name: (_unfaithful(name), {2: sr.SEGMENTS_HOURS_UNREAD}) for name in _UNFAITHFUL
}


@pytest.mark.parametrize("name", list(_UNFAITHFUL))
def test_a_pause_on_a_calendar_the_reader_cannot_read_faithfully_withholds_the_task(
    name: str,
) -> None:
    """Lead ruling R-111 (R-99 (iii)'s "never a guess", for the CLASS): the reader JUDGES a pause
    only on a calendar it has read faithfully. Task 1 holds the pause on a calendar the reader
    reads — the file's own stop, by hand (above), so task 1 splits. Task 2 holds the same pause on
    a calendar the reader cannot read faithfully — one in the file it cannot build (the task's,
    the project's), a derived one, a week that does not list the seven days, an exception the
    schema makes a recurrence that the reader would take as a range (or a working one whose day
    falls outside the period it leaves unread): task 2 is WITHHELD by the fixed reason, never
    ``()`` with nothing withheld. Task 3 is on the same calendar with no pause: judged, ``()``,
    nothing withheld (the withhold is for a PAUSE, not for a calendar).

    Seen red: on the tree before R-111 (task 2 ``()`` withheld ``''`` — or, on a calendar with no
    week, split on the Mon-Fri default — in every case); each of the four conditions removed;
    the withhold applied to a task with no pause (task 3)."""
    (stop, resume), *_rest = _UNFAITHFUL[name]
    tasks = {task.uid: task for task in sr.read_mspdi(_unfaithful(name), "splits.xml").tasks}
    first, then = f"2025-03-03T08:00/{stop[:16]}", f"{resume[:16]}/2025-03-14T17:00"
    assert (_shown(tasks[1].segments), tasks[1].segments_withheld) == ((first, then), "")
    assert (_shown(tasks[2].segments), tasks[2].segments_withheld) == ((), sr.SEGMENTS_HOURS_UNREAD)
    assert (_shown(tasks[3].segments), tasks[3].segments_withheld) == ((), "")


#: A one-day holiday the schema makes a RECURRENCE, on a weekday of March 2025, and whether MPXJ
#: takes THAT day off — MEASURED, not derived: MPXJ 16.2.0 (``tools/mpxj``), its own
#: ``ProjectCalendar.getWork`` per day on each schedule, 2026-12-11 (SPL-FIX1's notes, R-111;
#: "throws" = MPXJ cannot read the file at all). name -> (the day, the exception's pattern
#: elements, MPXJ takes the day off). The reader may read such an exception as that one day only
#: where MPXJ does; elsewhere the calendar is not read faithfully.
_ONE_DAY_RECURRENCES: dict[str, tuple[int, str, bool | None]] = {
    "daily, every second day": (5, "<Type>1</Type><Period>2</Period>", True),
    "daily (type 7), every second day": (5, "<Type>7</Type><Period>2</Period>", True),
    "weekly on Wednesday, a Wednesday": (5, "<Type>6</Type><DaysOfWeek>8</DaysOfWeek>", True),
    "weekly on Wednesday, a Thursday": (6, "<Type>6</Type><DaysOfWeek>8</DaysOfWeek>", False),
    "weekly on Sunday and Monday, a Monday": (10, "<Type>6</Type><DaysOfWeek>3</DaysOfWeek>", True),
    "yearly on 5 March, 5 March": (5, "<Type>2</Type><Month>2</Month><MonthDay>5</MonthDay>", True),
    "yearly on 6 March, 5 March": (
        5,
        "<Type>2</Type><Month>2</Month><MonthDay>6</MonthDay>",
        False,
    ),
    "yearly on 5 April, 5 March": (
        5,
        "<Type>2</Type><Month>3</Month><MonthDay>5</MonthDay>",
        False,
    ),
    "monthly on the 5th, the 5th": (5, "<Type>4</Type><MonthDay>5</MonthDay>", True),
    "monthly on the 6th, the 5th": (5, "<Type>4</Type><MonthDay>6</MonthDay>", False),
    "the first Wednesday of March, 03-05": (
        5,
        "<Type>3</Type><MonthItem>6</MonthItem><MonthPosition>0</MonthPosition><Month>2</Month>",
        True,
    ),
    "the second Wednesday of March, 03-05": (
        5,
        "<Type>3</Type><MonthItem>6</MonthItem><MonthPosition>1</MonthPosition><Month>2</Month>",
        False,
    ),
    "the last Wednesday of March, 03-26": (
        26,
        "<Type>3</Type><MonthItem>6</MonthItem><MonthPosition>4</MonthPosition><Month>2</Month>",
        True,
    ),
    "the first Wednesday of April, 03-05": (
        5,
        "<Type>3</Type><MonthItem>6</MonthItem><MonthPosition>0</MonthPosition><Month>3</Month>",
        False,
    ),
    "the first Wednesday of each month, 03-05": (
        5,
        "<Type>5</Type><MonthItem>6</MonthItem><MonthPosition>0</MonthPosition>",
        True,
    ),
    "the first Wednesday of each month, 03-12": (
        12,
        "<Type>5</Type><MonthItem>6</MonthItem><MonthPosition>0</MonthPosition>",
        False,
    ),
    "the second Wednesday of each month, 03-12": (
        12,
        "<Type>5</Type><MonthItem>6</MonthItem><MonthPosition>1</MonthPosition>",
        True,
    ),
    "the first Thursday of each month, 03-06": (
        6,
        "<Type>5</Type><MonthItem>7</MonthItem><MonthPosition>0</MonthPosition>",
        True,
    ),
    "a MonthItem MPXJ cannot read": (
        5,
        "<Type>3</Type><MonthItem>2</MonthItem><MonthPosition>0</MonthPosition><Month>2</Month>",
        None,
    ),
}


@pytest.mark.parametrize("name", list(_ONE_DAY_RECURRENCES))
def test_a_one_day_recurrence_is_read_only_where_its_pattern_falls_on_that_day(name: str) -> None:
    """Lead ruling R-111 (4), against MPXJ's MEASURED reading (the literals above): a holiday whose
    period is one day and whose pattern falls on that day is that day off — the reader reads it
    (the committed reference schedules hold such: Labor Day 2018, yearly, one occurrence) and
    JUDGES a pause over it: no working day lies in the pause, no stop, nothing withheld. Where the
    pattern does not fall on that day (MPXJ then takes another day off, or none) or cannot be
    told, reading it as that day would be a MIS-reading: a pause on that calendar is WITHHELD.

    Seen red: the exception read as its one day whatever its pattern (the reader before R-111:
    every ``False`` row judged); the pattern check made to answer True always; the Sunday bit
    taken for Monday (the "Sunday and Monday" row); a "last" position counted as the fifth."""
    day, pattern, mpxj_off = _ONE_DAY_RECURRENCES[name]
    holiday = (
        "<Exceptions><Exception><EnteredByOccurrences>0</EnteredByOccurrences><TimePeriod>"
        f"<FromDate>2025-03-{day:02d}T00:00:00</FromDate><ToDate>2025-03-{day:02d}T23:59:00</ToDate>"
        f"</TimePeriod><Occurrences>1</Occurrences><Name>Holiday</Name>{pattern}"
        "<DayWorking>0</DayWorking></Exception></Exceptions>"
    )
    before = _at(day - 3, "17:00") if day == 10 else _at(day - 1, "17:00")  # Monday: from Friday
    data = _mspdi(
        _task(1, _at(3), _at(28, "17:00"), calendar=53),
        _shapes(1, (_at(3), before), (_at(day + 1), _at(28, "17:00"))),
        calendars=_with_week(53, _WEDNESDAY, holiday),
    )
    (task,) = sr.read_mspdi(data, "splits.xml").tasks
    if mpxj_off:
        assert (_shown(task.segments), task.segments_withheld) == ((), "")
    else:
        assert (_shown(task.segments), task.segments_withheld) == ((), sr.SEGMENTS_HOURS_UNREAD)


def test_the_reasons_a_task_is_withheld_are_fixed_words() -> None:
    """The closed set of :data:`sr.SEGMENTS_WITHHELD` (lead ruling R-85: fixed words, nothing of
    the file's — LAW 1), word for word, so that a sentence the studio shows ("— not read: <the
    reason>") cannot change unseen. The fourth was "the working hours of a day its recorded work
    pauses on cannot be read" until lead ruling R-111 widened what it covers (a pause on a
    calendar not read faithfully at all, far from any day whose hours are unread): its words
    now say what is true of every such pause.

    Seen red: the fourth reason's words put back as they were before R-111."""
    assert sr.SEGMENTS_WITHHELD == (
        "a block of its recorded work cannot be read",
        "a block of its recorded work ends before it starts",
        "it records work outside its own start and finish",
        "its recorded work pauses, and its calendar cannot be read in full",
    )


#: Two pauses around Wednesday 2025-03-05, each a stop ONLY by that Wednesday: one turns on the
#: day's HOURS (no work from 08:00 to 17:00 of the Wednesday itself: the boundary rule), one on
#: the day's DATE (no work from Tuesday 17:00 to Thursday 08:00: the Wednesday lies strictly
#: between — and neither Tuesday nor Thursday is covered from its first working minute to its last).
_AROUND_WEDNESDAY = {
    "the boundary rule": ((_at(3), _at(5)), (_at(5, "17:00"), _at(7, "17:00"))),
    "the dates strictly between": ((_at(3), _at(4, "17:00")), (_at(6), _at(7, "17:00"))),
}


@pytest.mark.parametrize("rule", list(_AROUND_WEDNESDAY))
def test_an_unread_recurring_holiday_can_only_add_a_stop_never_hide_one(rule: str) -> None:
    """THE NAMED LIMIT's DIRECTION (lead ruling R-102). The same pause, on three calendars of one
    file: task 1 on the project's (Wednesday worked 08-12, 13-17), task 2 on calendar 2 (the same
    week, Wednesday 2025-03-05 a DATED holiday — which the reader reads), task 3 on calendar 5 (the
    same week, a holiday RECURRING every Wednesday of March — which the reader does not read).
    BY HAND from R-83 L1's words: on the project's calendar the Wednesday's whole working time
    lies in the pause, a stop; with the Wednesday a holiday no working day lies in it, no stop —
    which is what the FILE says on calendar 5 too (MS Project and MPXJ read the recurrence). The
    reader, not reading it, answers on calendar 5 exactly as on the project's: a stop the file
    would not call one. So the unread recurrence can only ADD a stop (the bar is then left
    unshaded: no false "work done" is drawn) and never hide one; and it withholds nothing — a
    non-working recurrence is not an unread shape that could add working time. That is a
    recurrence the reader IGNORES (its Occurrences are not its period's days); one it would
    MIS-read as a range of holidays could hide a stop, and withholds (lead ruling R-111: the
    calendar-faithfulness test above).

    Seen red (SPL-FIX1, successor): a non-working recurrence counted among the unread periods
    (the first cut of R-99 (iii), which withheld 122 tasks of the reference file) — task 3
    is then withheld on the boundary rule, so its ``()`` no longer equals task 1's stop."""
    first, then = _AROUND_WEDNESDAY[rule]
    data = _mspdi(
        "".join(
            _task(uid, _at(3), _at(7, "17:00"), calendar=calendar)
            for uid, calendar in ((1, None), (2, 2), (3, 5))
        ),
        "".join(_shapes(uid, first, then) for uid in (1, 2, 3)),
        calendars=_recurring(5, working=False),
    )
    tasks = {task.uid: task for task in sr.read_mspdi(data, "splits.xml").tasks}
    stop = (f"{first[0][:16]}/{first[1][:16]}", f"{then[0][:16]}/{then[1][:16]}")
    assert _shown(tasks[1].segments) == stop  # the project's calendar: a stop
    assert _shown(tasks[2].segments) == ()  # the holiday read: no stop — the file's own answer
    assert _shown(tasks[3].segments) == stop  # the holiday unread: the stop the file has not
    assert [task.segments_withheld for task in tasks.values()] == ["", "", ""]


@pytest.mark.parametrize("name", list(CASES))
def test_the_stoppage_rule_on_a_hand_written_schedule(name: str) -> None:
    """Each case's segments as the rule's words give them, worked out by hand; no case refuses
    its file (a block the rule cannot judge withholds one task, never the schedule).

    Seen red (lead ruling R-121, the second verifier's survivors, SPL-FIX2): the day a pause
    begins on never judged by its hours (M6: the two "08:00 to 08:00" cases join into one run);
    the first day covered whole stepped to as the day after the pause's end date (M23: the
    9999-12-31 case raises OverflowError); the overflow guard round a block's Value removed (M13:
    the Value case raises decimal.Overflow)."""
    data, want = CASES[name]
    schedule = sr.read_mspdi(data, "splits.xml")
    tasks = {task.uid: task for task in schedule.tasks}
    assert set(want) <= set(tasks)
    assert {uid: _shown(tasks[uid].segments) for uid in want} == want


def test_a_done_point_on_a_segments_end_is_the_stored_stop() -> None:
    """The 5541 / 5540 shape: the file's Stop is the end of the segment before the stop. The
    reader's first segment ends exactly there — what a painter's "done ends at a segment's end"
    stands on — and the stored Stop is untouched."""
    stop = _at(7, "17:00")
    data = _mspdi(
        _task(1, _at(3), _at(21, "17:00"), percent=50, stop=stop),
        _booking(
            1,
            _block(2, _at(3), _at(7, "17:00"), "PT40H0M0S"),
            _block(1, _at(17), _at(21, "17:00"), "PT40H0M0S"),
        ),
    )
    (task,) = sr.read_mspdi(data, "splits.xml").tasks
    assert _shown(task.segments) == (_seg(3, 7), _seg(17, 21))
    assert sr.value(task, "std:Stop") == stop
    assert task.segments[0][1] == dt.datetime.fromisoformat(stop)


# --- lead ruling R-114: a pause is judged only on a calendar of an ALLOWED SHAPE -----------------
#
# R-109 and R-111 each closed a LIST of shapes the reader mis-reads, and each re-verify found the
# next (F2, F3, F4, T1; and SPL-FIX1's own probes before this change, MPXJ splitting where the
# reader answered "() ''": a DayType-0 holiday the calendar's <Exceptions> do not give — MPXJ
# reads only the Exceptions then —, a holiday exception that states working times — MPXJ works it,
# it never reads DayWorking —, a weekday's DayWorking written twice — MPXJ keeps the last). So
# R-114 turns it round: the reader judges a pause only where every calendar the judgement consults
# is of a shape it reads EXACTLY — the closed lists beside ``schedule_read._read_calendar``. Each
# case below breaks ONE condition of the list on a calendar that is otherwise the ALLOWED BASE
# below; the twins that keep every condition are judged (``_ALLOWED``). MPXJ read every document
# of both tables (SPL-FIX1's notes, R-114): it splits task 1 in each, as written by hand here.

_HOLIDAY_21 = _shaped(
    "21", "21", "<Occurrences>1</Occurrences><Name>Holiday</Name><Type>1</Type>", working=False
)
_YEARLY_21 = (
    "<Exception><EnteredByOccurrences>1</EnteredByOccurrences><TimePeriod><FromDate>"
    "2024-03-21T00:00:00</FromDate><ToDate>2026-03-21T23:59:00</ToDate></TimePeriod>"
    "<Occurrences>3</Occurrences><Name>Holiday</Name><Type>2</Type><Month>2</Month>"
    "<MonthDay>21</MonthDay><DayWorking>0</DayWorking></Exception>"
)
_WED_HOURS = (
    "<WeekDay><DayType>4</DayType><DayWorking>1</DayWorking>{0}</WeekDay>",
    "<WorkingTimes><WorkingTime><FromTime>{0}</FromTime><ToTime>{1}</ToTime></WorkingTime>"
    "</WorkingTimes>",
)


def _week_with(wednesday: str) -> str:
    """Monday to Friday 08:00-17:00, the Wednesday entry written as ``wednesday``."""
    return "".join(
        wednesday if day == 4 else _week_entries(_MON_TO_FRI, (day,)) for day in range(1, 8)
    )


def _allowed_base(
    uid: str = "70",
    *,
    head: str | None = None,
    week: str | None = None,
    dated: str = "",
    exceptions: str | None = None,
    tail: str = "",
) -> str:
    """Calendar ``uid`` of the ALLOWED shape — UID, Name, IsBaseCalendar, BaseCalendarUID -1, a
    week of the seven days (Monday to Friday 08:00-17:00), a holiday exception on Friday
    2025-03-21 (away from every pause below) — with one part replaced: ``head`` its elements before
    the week, ``week`` its seven entries, ``dated`` DayType-0 entries after them, ``exceptions``
    the exceptions ("" writes no ``<Exceptions>``), ``tail`` elements after them."""
    head = (
        f"<UID>{uid}</UID><Name>Calendar {uid}</Name><IsBaseCalendar>1</IsBaseCalendar>"
        "<BaseCalendarUID>-1</BaseCalendarUID>"
        if head is None
        else head
    )
    week = _week_entries(_MON_TO_FRI) if week is None else week
    exceptions = _HOLIDAY_21 if exceptions is None else exceptions
    held = f"<Exceptions>{exceptions}</Exceptions>" if exceptions else ""
    return f"<Calendar>{head}<WeekDays>{week}{dated}</WeekDays>{held}{tail}</Calendar>"


def _dated_day(day: str, *, working: bool, hours: str = _EIGHT_TO_FIVE) -> str:
    """A DayType-0 ``<WeekDay>`` (the older dated form) on 2025-03-<day>."""
    return (
        f"<WeekDay><DayType>0</DayType><DayWorking>{int(working)}</DayWorking><TimePeriod>"
        f"<FromDate>2025-03-{int(day):02d}T00:00:00</FromDate>"
        f"<ToDate>2025-03-{int(day):02d}T23:59:00</ToDate></TimePeriod>"
        f"{hours if working else ''}</WeekDay>"
    )


#: name -> calendar 70 as written, breaking ONE condition of the allowlist. A pause over Wednesday
#: 2025-03-05 (Tuesday 17:00 to Thursday 08:00) is judged on it for task 2; MPXJ's verdict on that
#: pause, measured, is in each comment ("splits": the reader's "() ''" was a HIDDEN stop before).
_NOT_ALLOWED: dict[str, str] = {
    # (4): MPXJ reads an alternate work week; the reader does not (anywhere on the calendar)
    "a calendar with an alternate work week away from the pause": _allowed_base(
        tail="<WorkWeeks><WorkWeek><TimePeriod><FromDate>2025-03-24T00:00:00</FromDate>"
        "<ToDate>2025-03-28T23:59:00</ToDate></TimePeriod><Name>Short</Name><WeekDays>"
        f"{_week_entries((2,), (2,))}</WeekDays></WorkWeek></WorkWeeks>"
    ),
    "a calendar element outside the list": _allowed_base(tail="<Comment>night shift</Comment>"),
    "a leaf element that holds an element": _allowed_base(
        head="<UID>70</UID><Name><b>Calendar</b></Name><BaseCalendarUID>-1</BaseCalendarUID>"
    ),
    "a calendar flag out of its range": _allowed_base(
        head="<UID>70</UID><IsBaseCalendar>2</IsBaseCalendar><BaseCalendarUID>-1</BaseCalendarUID>"
    ),
    # (3), the week. MPXJ keeps the LAST DayWorking (works Wednesday): splits
    "a weekday entry that carries DayWorking twice": _allowed_base(
        week=_week_with(
            "<WeekDay><DayType>4</DayType><DayWorking>0</DayWorking><DayWorking>1</DayWorking>"
            f"{_EIGHT_TO_FIVE}</WeekDay>"
        )
    ),
    # MPXJ works Wednesday NO hours (no split); the reader worked "the default day" (it split)
    "a working weekday that states no working times": _allowed_base(
        week=_week_with("<WeekDay><DayType>4</DayType><DayWorking>1</DayWorking></WeekDay>")
    ),
    "a day off that states working times": _allowed_base(
        week=_week_with(
            f"<WeekDay><DayType>4</DayType><DayWorking>0</DayWorking>{_EIGHT_TO_FIVE}</WeekDay>"
        )
    ),
    # MPXJ 8.99 hours on Wednesday (it reads the seconds)
    "a working time written with seconds": _allowed_base(
        week=_week_with(_WED_HOURS[0].format(_WED_HOURS[1].format("08:00:30", "17:00:00")))
    ),
    "a working time that ends before it starts": _allowed_base(
        week=_week_with(_WED_HOURS[0].format(_WED_HOURS[1].format("17:00:00", "08:00:00")))
    ),
    "a working time entry missing its end": _allowed_base(
        week=_week_with(
            _WED_HOURS[0].format(
                "<WorkingTimes><WorkingTime><FromTime>08:00:00</FromTime></WorkingTime>"
                "</WorkingTimes>"
            )
        )
    ),
    "a weekday entry with a time period": _allowed_base(
        week=_week_with(
            "<WeekDay><DayType>4</DayType><DayWorking>1</DayWorking><TimePeriod><FromDate>"
            "2025-03-24T00:00:00</FromDate><ToDate>2025-03-24T23:59:00</ToDate></TimePeriod>"
            f"{_EIGHT_TO_FIVE}</WeekDay>"
        )
    ),
    "a weekday entry with no DayType": _allowed_base(
        dated="<WeekDay><DayWorking>0</DayWorking></WeekDay>"
    ),
    "a week holding another element": _allowed_base(dated="<Note>x</Note>"),
    # MPXJ reads ONLY the <Exceptions> when there are any: Wednesday works, it splits
    "a DayType-0 holiday the calendar's exceptions do not give": _allowed_base(
        dated=_dated_day("5", working=False)
    ),
    "a DayType-0 working day whose hours the exceptions give otherwise": _allowed_base(
        dated=_dated_day(
            "21",
            working=True,
            hours=_WED_HOURS[1].format("06:00:00", "20:00:00"),
        ),
        exceptions=_shaped("21", "21", "<Occurrences>1</Occurrences>", working=True),
    ),
    # one exception takes Friday 03-21 off and another works it: the DayType-0 holiday is one
    # reading of that day, not THE reading MPXJ makes of the exceptions
    "a DayType-0 holiday one exception gives and another works": _allowed_base(
        dated=_dated_day("21", working=False),
        exceptions=_HOLIDAY_21 + _shaped("21", "21", "<Occurrences>1</Occurrences>", working=True),
    ),
    "a DayType-0 holiday longer than the reader's cap": _allowed_base(
        dated="<WeekDay><DayType>0</DayType><DayWorking>0</DayWorking><TimePeriod><FromDate>"
        "2024-03-01T00:00:00</FromDate><ToDate>2025-03-21T23:59:00</ToDate></TimePeriod>"
        "</WeekDay>",
        exceptions="",
    ),
    # (3), the exceptions. MPXJ keeps the LAST time period (Friday 03-21 off, Wednesday worked):
    # splits; the reader took the first (Wednesday off)
    "an exception that carries two time periods": _allowed_base(
        exceptions="<Exception><EnteredByOccurrences>0</EnteredByOccurrences><TimePeriod>"
        "<FromDate>2025-03-05T00:00:00</FromDate><ToDate>2025-03-05T23:59:00</ToDate></TimePeriod>"
        "<TimePeriod><FromDate>2025-03-21T00:00:00</FromDate><ToDate>2025-03-21T23:59:00</ToDate>"
        "</TimePeriod><Occurrences>1</Occurrences><Type>1</Type><DayWorking>0</DayWorking>"
        "</Exception>"
    ),
    # MPXJ never reads an exception's DayWorking: its working times make it a working day, splits
    "a holiday exception that states working times": _allowed_base(
        exceptions=_shaped("5", "5", "<Occurrences>1</Occurrences>", working=False).replace(
            "<DayWorking>0</DayWorking>", f"<DayWorking>0</DayWorking>{_EIGHT_TO_FIVE}"
        )
    ),
    "a working exception that states no working times": _allowed_base(
        exceptions=_shaped("5", "5", "<Occurrences>1</Occurrences>", working=True).replace(
            _EIGHT_TO_FIVE, ""
        )
    ),
    # the lane's own recurrences before R-114 wrote <PeriodFrequency>, an element MPXJ ignores
    "an exception element outside the list": _allowed_base(
        exceptions=_HOLIDAY_21.replace(
            "<Type>1</Type>", "<Type>1</Type><PeriodFrequency>1</PeriodFrequency>"
        )
    ),
    "an exception with no Occurrences": _allowed_base(
        exceptions=_HOLIDAY_21.replace("<Occurrences>1</Occurrences>", "")
    ),
    "an exception with no DayWorking": _allowed_base(
        exceptions=_HOLIDAY_21.replace("<DayWorking>0</DayWorking>", "")
    ),
    "an exception with no ToDate": _allowed_base(
        exceptions=_HOLIDAY_21.replace("<ToDate>2025-03-21T23:59:00</ToDate>", "")
    ),
    # N-a: a WORKING exception with no ToDate — MPXJ cannot read the file at all (it throws)
    "a working exception with no ToDate": _allowed_base(
        exceptions=_shaped("5", "5", "<Occurrences>1</Occurrences>", working=True).replace(
            "<ToDate>2025-03-05T23:59:00</ToDate>", ""
        )
    ),
    # F4: a WORKING weekly recurrence with Occurrences and no ToDate — MPXJ counts the
    # occurrences (Wednesdays 03-05 .. 03-19 worked 06-20): the reader read nothing
    "a working weekly recurrence with no ToDate": _allowed_base(
        exceptions="<Exception><EnteredByOccurrences>1</EnteredByOccurrences><TimePeriod>"
        "<FromDate>2025-03-05T00:00:00</FromDate></TimePeriod><Occurrences>3</Occurrences>"
        "<Type>6</Type><Period>1</Period><DaysOfWeek>8</DaysOfWeek><DayWorking>1</DayWorking>"
        + _WED_HOURS[1].format("06:00:00", "20:00:00")
        + "</Exception>"
    ),
    "an exception dated without seconds": _allowed_base(
        exceptions=_HOLIDAY_21.replace("2025-03-21T00:00:00", "2025-03-21T00:00")
    ),
    "an exception whose ToDate is before its FromDate": _allowed_base(
        exceptions=_HOLIDAY_21.replace("2025-03-21T23:59:00", "2025-03-20T23:59:00")
    ),
    "a holiday exception longer than the reader's cap": _allowed_base(
        exceptions=_shaped(
            "2024-03-01", "2025-03-21", "<Occurrences>1</Occurrences>", working=False
        )
    ),
    "an exception type outside one to seven": _allowed_base(
        exceptions=_HOLIDAY_21.replace("<Type>1</Type>", "<Type>8</Type>")
    ),
    "a weekly exception with no DaysOfWeek": _allowed_base(
        exceptions=_HOLIDAY_21.replace("<Type>1</Type>", "<Type>6</Type>")
    ),
    # a recurrence the reader IGNORES (three occurrences over fifteen days, a holiday) that lacks
    # an element its type reads: R-114 (3), "any missing element" — whatever MPXJ makes of it
    "an ignored weekly holiday with no DaysOfWeek": _allowed_base(
        exceptions=_shaped(
            "17",
            "31",
            "<Occurrences>3</Occurrences><Type>6</Type><Period>1</Period>",
            working=False,
        )
    ),
    "a plain exception that carries a weekday pattern": _allowed_base(
        exceptions=_HOLIDAY_21.replace(
            "<Type>1</Type>", "<Type>1</Type><DaysOfWeek>32</DaysOfWeek>"
        )
    ),
    "a yearly exception that carries a Period": _allowed_base(
        exceptions=_HOLIDAY_21.replace(
            "<Type>1</Type>",
            "<Type>2</Type><Period>1</Period><Month>2</Month><MonthDay>21</MonthDay>",
        )
    ),
    "an exceptions list holding another element": _allowed_base(
        exceptions=_HOLIDAY_21 + "<Note>x</Note>"
    ),
    # (1), T1: the task names 70, the file writes the UID 070 — the same calendar to an integer
    # compare (MPXJ), none to a text compare; the reader builds none from it
    "a calendar the task names 70 that the file writes 070": _allowed_base(
        head="<UID>070</UID><Name>Calendar 70</Name><BaseCalendarUID>-1</BaseCalendarUID>"
    ),
    # lead ruling R-121 (SPL-FIX2) — MPXJ splits task 2's pause over Wednesday 03-05 in each of the
    # ten cases below, F2's and F1's (SPL-FIX2's mpxj_new.out).
    # F2: two entries of the calendar that give ONE date unalike. MPXJ's reading
    # of such a pair turns on their order (the second verifier's fuzz: with a holiday range
    # written first and a working day inside it, MPXJ works the range's OTHER days too) — not a
    # reading this module can make faithfully. Holiday Tuesday 03-04 to Thursday 03-06, then
    # Tuesday worked: the reader took Wednesday off and saw no stop, MPXJ works Wednesday and
    # splits — a HIDDEN stop on the tree before R-121's F2.
    "two exceptions that give one date unalike: a holiday range, then a working day in it": (
        _allowed_base(
            exceptions=_shaped("4", "6", "<Occurrences>3</Occurrences>", working=False)
            + _shaped("4", "4", "<Occurrences>1</Occurrences>", working=True)
        )
    ),
    # the same pair as DayType-0 entries in a calendar with no exceptions (MPXJ reads them as
    # exceptions there: SPL-FIX2's probe_d0 D1, a hidden stop the same way)
    "two DayType-0 entries that give one date unalike, in a calendar with no exceptions": (
        _allowed_base(
            dated=_dated_day("4", working=False).replace(
                "2025-03-04T23:59:00", "2025-03-06T23:59:00"
            )
            + _dated_day("4", working=True),
            exceptions="",
        )
    ),
    # away from the pause: two working exceptions giving Wednesday 03-12 different hours; a
    # working day on a Wednesday an IGNORED weekly holiday (three occurrences over fifteen days)
    # falls on (MPXJ splits the pause over 03-05 in both, as the reader would: the calendar is
    # not read faithfully all the same, R-114's "anywhere on the calendar")
    "two working exceptions that give one date different hours": _allowed_base(
        exceptions=_shaped("12", "12", "<Occurrences>1</Occurrences>", working=True)
        + _shaped("12", "12", "<Occurrences>1</Occurrences>", working=True).replace(
            "<ToTime>17:00:00</ToTime>", "<ToTime>12:00:00</ToTime>"
        )
    ),
    "a working day on a day an ignored weekly holiday falls on": _allowed_base(
        exceptions=_shaped(
            "12", "26", f"<Occurrences>3</Occurrences>{_WEEKLY_WEDNESDAY}", working=False
        )
        + _shaped("19", "19", "<Occurrences>1</Occurrences>", working=True)
    ),
    # the days an unread recurrence gives, as this module counts them: past its own period where
    # its pattern misses the period (a yearly holiday on 19 March over 03-17 .. 03-18: MPXJ's
    # first day of it is the 19th, SPL-FIX1's measurement for R-111); every second Wednesday,
    # which this module does not count (a day it cannot tell counts as given — never a guess);
    # and a working Wednesday recurrence beside a Wednesday holiday recurrence, both unread
    "a working day an ignored yearly holiday gives past its own period": _allowed_base(
        exceptions=_shaped(
            "17",
            "18",
            "<Occurrences>3</Occurrences><Type>2</Type><Month>2</Month><MonthDay>19</MonthDay>",
            working=False,
        )
        + _shaped("19", "19", "<Occurrences>1</Occurrences>", working=True)
    ),
    "a working day inside a holiday recurring every second Wednesday": _allowed_base(
        exceptions=_shaped(
            "12",
            "26",
            "<Occurrences>2</Occurrences><Type>6</Type><Period>2</Period><DaysOfWeek>8</DaysOfWeek>",
            working=False,
        )
        + _shaped("15", "15", "<Occurrences>1</Occurrences>", working=True)
    ),
    "two unread recurrences read unalike whose periods meet": _allowed_base(
        exceptions=_shaped(
            "12", "26", f"<Occurrences>3</Occurrences>{_WEEKLY_WEDNESDAY}", working=False
        )
        + _shaped("12", "26", f"<Occurrences>3</Occurrences>{_WEEKLY_WEDNESDAY}", working=True)
    ),
    # the same meeting where a shorter holiday span lies between the two (a Thursday holiday
    # recurring over one day): the working span is held against the furthest reach so far
    "two unread recurrences read unalike whose periods meet, a third between them": _allowed_base(
        exceptions=_shaped(
            "12", "31", f"<Occurrences>3</Occurrences>{_WEEKLY_WEDNESDAY}", working=False
        )
        + _shaped(
            "13",
            "13",
            "<Occurrences>2</Occurrences><Type>6</Type><Period>1</Period><DaysOfWeek>16</DaysOfWeek>",
            working=False,
        )
        + _shaped("19", "26", f"<Occurrences>2</Occurrences>{_WEEKLY_WEDNESDAY}", working=True)
    ),
    # lead ruling R-121, F1: a calendar date at the end of year 9999 that the reading must step
    # past (the day after a period's last; a week after a "last Friday") — the tree before R-121
    # RAISED OverflowError out of the reader for the whole file, task 3 (one run) too
    "an exception on the last day a date can name, beside its DayType-0 twin": _allowed_base(
        dated="<WeekDay><DayType>0</DayType><DayWorking>0</DayWorking><TimePeriod>"
        "<FromDate>9999-12-31T00:00:00</FromDate><ToDate>9999-12-31T23:59:00</ToDate>"
        "</TimePeriod></WeekDay>",
        exceptions=_shaped(
            "9999-12-31", "9999-12-31", "<Occurrences>1</Occurrences>", working=False
        ),
    ),
    "a 'last Friday' recurrence on the last day a date can name": _allowed_base(
        exceptions=_shaped(
            "9999-12-31",
            "9999-12-31",
            "<Occurrences>1</Occurrences><Type>5</Type><Period>1</Period><MonthItem>8</MonthItem>"
            "<MonthPosition>4</MonthPosition>",
            working=False,
        )
    ),
    # lead ruling R-124 (correcting R-123): a date covered by two DIFFERENT entries — two ranges
    # with different first or last days, whatever their readings. MPXJ finds a date's exception by
    # a binary search over the exceptions in the order of their first days, which two different
    # ranges over one date break: its answer then turns on their order and nesting (SPL-FIX2's
    # fuzz: eight hidden stops, all of this class, on the tree before R-124). The first is such a
    # hidden stop at the pause: Tuesday 03-04 to Thursday 03-06 off, and Tuesday off again —
    # MPXJ works Wednesday and Thursday and splits task 2, the reader took them off and saw no
    # stop. The others, away from the pause, are the fuzz's other shapes, each a different entry
    # over a day another covers: an occurrence of a weekly, yearly or monthly holiday inside a
    # holiday range, a span of a holiday every second week over one, a working day inside a
    # working range, alike, two DayType-0 ranges nested in a calendar with no exceptions (MPXJ
    # reads them as exceptions there). MPXJ splits task 2's pause over Wednesday in all eleven
    # (SPL-FIX2's R-124 run of P2.java on these very documents): the reader, judging, split it
    # too in the ten away from the pause — withheld now, fail closed, never a guess.
    "a holiday on the first day of a holiday range around the pause": _allowed_base(
        exceptions=_shaped("4", "6", "<Occurrences>3</Occurrences>", working=False)
        + _shaped("4", "4", "<Occurrences>1</Occurrences>", working=False)
    ),
    # MOVED BY NAME from ``_ALLOWED`` (R-121 allowed it: one date given twice ALIKE); lead ruling
    # R-124: a range and a different range inside it — MPXJ's binary search over nested
    # different ranges
    "two exceptions that give one date alike: a holiday range and a holiday in it": _allowed_base(
        exceptions=_shaped("24", "26", "<Occurrences>3</Occurrences>", working=False)
        + _shaped("25", "25", "<Occurrences>1</Occurrences>", working=False)
    ),
    "a holiday on the last day of a holiday range": _allowed_base(
        exceptions=_shaped("24", "26", "<Occurrences>3</Occurrences>", working=False)
        + _shaped("26", "26", "<Occurrences>1</Occurrences>", working=False)
    ),
    "a one-day holiday written before the holiday range it lies in": _allowed_base(
        exceptions=_shaped("25", "25", "<Occurrences>1</Occurrences>", working=False)
        + _shaped("24", "28", "<Occurrences>5</Occurrences>", working=False)
    ),
    "two holiday ranges that overlap": _allowed_base(
        exceptions=_shaped("24", "26", "<Occurrences>3</Occurrences>", working=False)
        + _shaped("25", "27", "<Occurrences>3</Occurrences>", working=False)
    ),
    "a working day inside a working range with the same hours": _allowed_base(
        exceptions=_shaped("22", "28", "<Occurrences>7</Occurrences>", working=True)
        + _shaped("23", "23", "<Occurrences>1</Occurrences>", working=True)
    ),
    "a weekly holiday recurrence that gives a day inside a holiday range": _allowed_base(
        exceptions=_shaped(
            "12", "26", f"<Occurrences>3</Occurrences>{_WEEKLY_WEDNESDAY}", working=False
        )
        + _shaped("18", "20", "<Occurrences>3</Occurrences>", working=False)
    ),
    "a yearly holiday recurrence that gives a day inside a holiday range": _allowed_base(
        exceptions=_YEARLY_21 + _shaped("20", "22", "<Occurrences>3</Occurrences>", working=False)
    ),
    "a monthly holiday recurrence that gives a day inside a holiday range": _allowed_base(
        exceptions=_shaped(
            "2025-03-24",
            "2025-05-24",
            "<Occurrences>3</Occurrences><Type>4</Type><Period>1</Period><MonthDay>24</MonthDay>",
            working=False,
        )
        + _shaped("2025-04-23", "2025-04-25", "<Occurrences>3</Occurrences>", working=False)
    ),
    "a holiday every second week whose span holds a holiday range": _allowed_base(
        exceptions=_shaped(
            "12",
            "26",
            "<Occurrences>2</Occurrences><Type>6</Type><Period>2</Period><DaysOfWeek>8</DaysOfWeek>",
            working=False,
        )
        + _shaped("25", "27", "<Occurrences>3</Occurrences>", working=False)
    ),
    "two DayType-0 holiday ranges nested, in a calendar with no exceptions": _allowed_base(
        dated=_dated_day("24", working=False).replace("2025-03-24T23:59:00", "2025-03-26T23:59:00")
        + _dated_day("25", working=False),
        exceptions="",
    ),
}


def _judged_on(target: str) -> bytes:
    """Task 1 holds the pause over Wednesday 2025-03-05 on calendar 69, the ALLOWED base; task 2
    the same pause on calendar 70 (``target``); task 3 one run of work on calendar 70."""
    stop, resume = _OVER_WEDNESDAY
    last = _at(14, "17:00")
    return _mspdi(
        _task(1, _at(3), last, calendar=69)
        + _task(2, _at(3), last, calendar=70)
        + _task(3, _at(3), last, calendar=70),
        _shapes(1, (_at(3), stop), (resume, last))
        + _shapes(2, (_at(3), stop), (resume, last))
        + _shapes(3, (_at(3), last)),
        calendars=_allowed_base("69") + target,
    )


#: R-114's cases as withhold cases (``test_schedule_read`` pins the reader's counting note on them).
NOT_ALLOWED: dict[str, tuple[bytes, dict[int, str]]] = {
    name: (_judged_on(target), {2: sr.SEGMENTS_HOURS_UNREAD})
    for name, target in _NOT_ALLOWED.items()
}
_WEDNESDAY_STOP = ("2025-03-03T08:00/2025-03-04T17:00", "2025-03-06T08:00/2025-03-14T17:00")


@pytest.mark.parametrize("name", list(_NOT_ALLOWED))
def test_a_pause_on_a_calendar_of_a_shape_not_allowed_withholds_the_task(name: str) -> None:
    """Lead ruling R-114: calendar 70 breaks ONE condition of the allowlist (an element outside
    the closed list, an element twice, a text not in the one form read, a DayType-0 day the
    exceptions do not give, a range past the cap, a pattern element missing or extra, a base the
    reader would merge, a UID only an integer compare finds; and, lead ruling R-121, two entries
    that give one date unalike, a date the reading's arithmetic cannot step past; and, lead ruling
    R-124, a date covered by two DIFFERENT entries, alike or not). BY HAND from
    R-83 L1's words: task 1, on the allowed base, holds the file's stop — Wednesday 08:00-17:00
    lies wholly inside its pause. Task 2 holds the same pause on calendar 70: WITHHELD by the
    fixed reason — never judged, whichever way MPXJ reads it. Task 3, on calendar 70 with no
    pause: judged, ``()`` — and the file is read (F1's two once raised out of the reader).

    Seen red: on the tree before R-114 every case but the four the earlier rulings already
    withheld; each condition of the allowlist removed (SPL-FIX1's campaign, R-114); on the tree
    before R-121 the ten R-121 cases (SPL-FIX2: eight judged — two of them hidden stops, MPXJ
    splitting where the reader did not —, two raising OverflowError); each R-121 condition
    removed (SPL-FIX2's campaign); on the tree before R-124 the eleven R-124 cases, the one moved
    here from ``_ALLOWED`` among them (SPL-FIX2, R-124: all eleven judged — the first a hidden stop,
    MPXJ splitting where the reader did not); each R-124 condition removed (SPL-FIX2's R-124
    campaign: the rule back to R-121's unlike readings, an unread recurrence's day inside a range
    not counted, a day it cannot tell taken as not given)."""
    tasks = {
        task.uid: task for task in sr.read_mspdi(_judged_on(_NOT_ALLOWED[name]), "a.xml").tasks
    }
    assert (_shown(tasks[1].segments), tasks[1].segments_withheld) == (_WEDNESDAY_STOP, "")
    assert (_shown(tasks[2].segments), tasks[2].segments_withheld) == ((), sr.SEGMENTS_HOURS_UNREAD)
    assert (_shown(tasks[3].segments), tasks[3].segments_withheld) == ((), "")


#: name -> calendar 70 as written, of the ALLOWED shape: the over-withhold side of the same list.
#: Task 2's pause over Wednesday is judged on it exactly as task 1's on the base (MPXJ: splits).
_ALLOWED: dict[str, str] = {
    "the allowed base": _allowed_base(),
    "a calendar with no optional element": "<Calendar><UID>70</UID><WeekDays>"
    + _week_entries(_MON_TO_FRI)
    + "</WeekDays></Calendar>",
    "a calendar with every optional element": _allowed_base(
        head="<UID>70</UID><GUID>9F6AFA23-8180-F111-8971-00155D012A3C</GUID><Name>Night</Name>"
        "<IsBaseCalendar>0</IsBaseCalendar><IsBaselineCalendar>1</IsBaselineCalendar>"
        "<BaseCalendarUID>-1</BaseCalendarUID>"
    ),
    "an exception with no Type and no Name": _allowed_base(
        exceptions=_HOLIDAY_21.replace("<Name>Holiday</Name><Type>1</Type>", "")
    ),
    "a daily exception of Period 1 entered by occurrences": _allowed_base(
        exceptions=_HOLIDAY_21.replace(
            "<EnteredByOccurrences>0</EnteredByOccurrences>",
            "<EnteredByOccurrences>1</EnteredByOccurrences>",
        ).replace("<Type>1</Type>", "<Type>1</Type><Period>1</Period>")
    ),
    "a working exception with its own hours away from the pause": _allowed_base(
        exceptions=_shaped("22", "22", "<Occurrences>1</Occurrences>", working=True)
    ),
    "DayType-0 days the exceptions give": _allowed_base(
        dated=_dated_day("21", working=False) + _dated_day("22", working=True),
        exceptions=_HOLIDAY_21 + _shaped("22", "22", "<Occurrences>1</Occurrences>", working=True),
    ),
    "DayType-0 days with no exceptions": _allowed_base(
        dated=_dated_day("21", working=False) + _dated_day("22", working=True), exceptions=""
    ),
    "a DayType-0 holiday a yearly recurrence gives": _allowed_base(
        dated=_dated_day("21", working=False), exceptions=_YEARLY_21
    ),
    "a Wednesday worked around the clock": _allowed_base(
        week=_week_with(_WED_HOURS[0].format(_WED_HOURS[1].format("00:00:00", "00:00:00")))
    ),
    # lead ruling R-121, F2's other side: entries that give one date ALIKE (the committed
    # calendars hold 403 such, SPL-FIX2's census), and a working day inside an ignored weekly
    # holiday's period on a day its pattern does not fall on, give no date two readings.
    # (R-121's ALLOWED case "two exceptions that give one date alike: a holiday range and a
    # holiday in it" MOVED, BY NAME, to ``_NOT_ALLOWED`` under lead ruling R-124: two DIFFERENT
    # ranges over one date — MPXJ's binary search over nested different ranges.)
    # Lead ruling R-124's other side: an EXACT duplicate — the same range read the same way,
    # written twice — and a recurrence's occurrence equal to a one-day exception read the same
    # way stay allowed (MPXJ's search is not broken by them: SPL-FIX2's javap of
    # ``ProjectCalendar.getException``; the reference schedule's project calendar holds a yearly
    # Christmas holiday and one-day Christmas holidays on its dates)
    "two working exceptions that give one date the same hours": _allowed_base(
        exceptions=_shaped("12", "12", "<Occurrences>1</Occurrences>", working=True) * 2
    ),
    "two identical holiday ranges": _allowed_base(
        exceptions=_shaped("24", "26", "<Occurrences>3</Occurrences>", working=False) * 2
    ),
    "a yearly holiday and a one-day holiday on a day it gives": _allowed_base(
        exceptions=_YEARLY_21 + _HOLIDAY_21
    ),
    "a one-day holiday and a yearly holiday that gives its day, written after it": _allowed_base(
        exceptions=_HOLIDAY_21 + _YEARLY_21
    ),
    "two identical weekly holiday recurrences": _allowed_base(
        exceptions=_shaped(
            "12", "26", f"<Occurrences>3</Occurrences>{_WEEKLY_WEDNESDAY}", working=False
        )
        * 2
    ),
    "a working day inside an ignored weekly holiday's period, on a day it does not fall on": (
        _allowed_base(
            exceptions=_shaped(
                "12", "26", f"<Occurrences>3</Occurrences>{_WEEKLY_WEDNESDAY}", working=False
            )
            + _shaped("15", "15", "<Occurrences>1</Occurrences>", working=True)
        )
    ),
    "a working day inside an ignored holiday every second day, on a day it does not give": (
        _allowed_base(
            exceptions=_shaped(
                "11",
                "27",
                "<Occurrences>3</Occurrences><Type>7</Type><Period>2</Period>",
                working=False,
            )
            + _shaped("12", "12", "<Occurrences>1</Occurrences>", working=True)
        )
    ),
    # an ignored holiday recurrence in the last week a date can name whose pattern misses its
    # first day: the span it is compared over stops at 9999-12-31, never stepped past (F1)
    "an ignored holiday recurrence in the last week a date can name": _allowed_base(
        exceptions=_shaped(
            "9999-12-25",
            "9999-12-31",
            "<Occurrences>2</Occurrences><Type>3</Type><MonthItem>8</MonthItem>"
            "<MonthPosition>4</MonthPosition><Month>11</Month>",
            working=False,
        )
    ),
}


@pytest.mark.parametrize("name", list(_ALLOWED))
def test_a_pause_on_a_calendar_of_an_allowed_shape_is_judged(name: str) -> None:
    """Lead ruling R-114, the other side: a calendar that keeps every condition — the optional
    elements MPXJ reads no working time from (GUID, Name, IsBaseCalendar, IsBaselineCalendar), an
    exception with no Type (a plain range to both readers), EnteredByOccurrences (read by
    neither), DayType-0 days the exceptions give (MPXJ reads those exceptions; the reader both),
    a day worked from midnight to midnight — is JUDGED: task 2's pause over Wednesday splits
    exactly as task 1's on the base (BY HAND: Wednesday's working time lies wholly inside it),
    nothing withheld; task 3 one run of work.

    Seen red: each condition of the allowlist made to refuse what it allows (SPL-FIX1's campaign:
    an optional element taken as outside the list, a DayType-0 day not matched to its exception,
    the 24-hour day's midnight end refused); lead ruling R-121's check made to refuse what it
    allows (SPL-FIX2's campaign: a date given twice ALIKE taken as unalike, a day an unread
    recurrence does not give taken as given, its span stepped past the last day a date can
    name); lead ruling R-124's check made to refuse an exact duplicate (SPL-FIX2's R-124
    campaign: any date covered twice refused, R-123's first wording; an occurrence never equal to
    a one-day exception; two unread recurrences read alike refused where their spans meet)."""
    tasks = {task.uid: task for task in sr.read_mspdi(_judged_on(_ALLOWED[name]), "a.xml").tasks}
    for uid in (1, 2):
        assert (_shown(tasks[uid].segments), tasks[uid].segments_withheld) == (_WEDNESDAY_STOP, "")
    assert (_shown(tasks[3].segments), tasks[3].segments_withheld) == ((), "")


_MON_TO_SAT = (2, 3, 4, 5, 6, 7)


def _file(
    calendars: str,
    *,
    held: str = "<CalendarUID>1</CalendarUID>",
    task: int | str = 0,
    over: tuple[str, str] = _OVER_SATURDAY,
) -> bytes:
    """Task 1 holds a pause over Saturday 2025-03-08, from midnight to midnight (or ``over``:
    where its work stops, where it resumes); task 2 one run of work; both on calendar ``task``
    (0: none, the project's; a text is written as it stands). ``held`` is the project's own
    ``<CalendarUID>`` element(s); ``calendars`` the ``<Calendars>`` element(s), as written."""
    last = _at(14, "17:00")
    names: int | str | None = None if task == 0 else task
    return (
        f'<?xml version="1.0" encoding="UTF-8"?><Project {_NS}><Name>splits</Name>'
        "<StartDate>2025-03-03T08:00:00</StartDate><MinutesPerDay>480</MinutesPerDay>"
        f"{held}{calendars}<Tasks>"
        + _task(1, _at(3), last, calendar=names)
        + _task(2, _at(3), last, calendar=names)
        + "</Tasks><Assignments>"
        + _shapes(1, (_at(3), over[0]), (over[1], last))
        + _shapes(2, (_at(3), last))
        + "</Assignments></Project>"
    ).encode()


def _held_in(*calendars: str) -> str:
    return f"<Calendars>{''.join(calendars)}</Calendars>"


_SAT_1 = _bare(1, _week_entries(_MON_TO_SAT))  # calendar 1 works Monday to Saturday
_WEEK_1 = _bare(1, _week_entries(_MON_TO_FRI))  # the same UID, Monday to Friday
#: name -> (the file, breaking ONE condition of R-114 (1) or (2) for the PROJECT's calendar or the
#: calendars as a whole; its TWIN, every condition kept). Where the reader judged before R-114 it
#: answered "() ''" in the first six, and MPXJ splits each at the worked Saturday (SPL-RV1's hunt
#: x1b, x2b, x6, x4, and this fixer's probes): a HIDDEN stop.
_FILE_NOT_ALLOWED: dict[str, tuple[bytes, bytes]] = {
    # F2: no project CalendarUID while the file holds a calendar — MPXJ's default is the file's
    # "Standard"; the reader's was MS Project's Monday-to-Friday default
    "the project names no calendar while the file holds one": (
        _file(_held_in(_SAT_1), held=""),
        _file(_held_in(_SAT_1)),
    ),
    "the project's CalendarUID names no calendar of the file": (
        _file(_held_in(_SAT_1), held="<CalendarUID>5</CalendarUID>"),
        _file(_held_in(_SAT_1)),
    ),
    # F3: two calendars with one UID — MPXJ keeps the first, the reader the last
    "two calendars share the project's UID": (
        _file(_held_in(_SAT_1, _WEEK_1)),
        _file(_held_in(_SAT_1, _bare(2, _week_entries(_MON_TO_FRI)))),
    ),
    "two calendars share the task's UID": (
        _file(
            _held_in(
                _WEEK_1, _bare(5, _week_entries(_MON_TO_SAT)), _bare(5, _week_entries(_MON_TO_FRI))
            ),
            task=5,
        ),
        _file(
            _held_in(
                _WEEK_1, _bare(5, _week_entries(_MON_TO_SAT)), _bare(6, _week_entries(_MON_TO_FRI))
            ),
            task=5,
        ),
    ),
    # two project <CalendarUID>: MPXJ keeps the last (1), the reader read the first (2)
    "the project names its calendar twice": (
        _file(
            _held_in(_SAT_1, _bare(2, _week_entries(_MON_TO_FRI))),
            held="<CalendarUID>2</CalendarUID><CalendarUID>1</CalendarUID>",
        ),
        _file(_held_in(_SAT_1, _bare(2, _week_entries(_MON_TO_FRI)))),
    ),
    # two <Calendars>: MPXJ keeps the last, the reader read the first
    "the file holds its calendars twice": (
        _file(_held_in(_WEEK_1) + _held_in(_SAT_1)),
        _file(_held_in(_SAT_1)),
    ),
    "a calendar UID that is not a whole number": (
        _file(
            _held_in(
                _SAT_1, _bare(2, _week_entries(_MON_TO_FRI)).replace("<UID>2</UID>", "<UID>B</UID>")
            )
        ),
        _file(_held_in(_SAT_1, _bare(2, _week_entries(_MON_TO_FRI)))),
    ),
    "a calendar with no UID": (
        _file(_held_in(_SAT_1, _bare(2, _week_entries(_MON_TO_FRI)).replace("<UID>2</UID>", ""))),
        _file(_held_in(_SAT_1, _bare(2, _week_entries(_MON_TO_FRI)))),
    ),
    "the calendars list holding another element": (
        _file(_held_in(_SAT_1, "<Note>x</Note>")),
        _file(_held_in(_SAT_1)),
    ),
    # (2): BaseCalendarUID -1 ("no base") while the file holds a calendar -1, which the reader
    # would merge into calendar 1 as its base (its Saturday holiday)
    "a calendar UID -1, which a BaseCalendarUID of -1 would name": (
        _file(
            _held_in(
                _SAT_1,
                "<Calendar><UID>-1</UID><Name>Off</Name><WeekDays>"
                + _week_entries(_MON_TO_SAT)
                + _dated_day("8", working=False)
                + "</WeekDays></Calendar>",
            )
        ),
        _file(
            _held_in(
                _SAT_1,
                "<Calendar><UID>9</UID><Name>Off</Name><WeekDays>"
                + _week_entries(_MON_TO_SAT)
                + _dated_day("8", working=False)
                + "</WeekDays></Calendar>",
            )
        ),
    ),
    # (2): the project's calendar written 01 while the project names 1 — the same calendar to
    # MPXJ (an integer compare); the reader builds none from it (it looks the text up)
    "the project's calendar written 01, named 1": (
        _file(_held_in(_SAT_1.replace("<UID>1</UID>", "<UID>01</UID>"))),
        _file(_held_in(_SAT_1)),
    ),
}
FILE_NOT_ALLOWED: dict[str, tuple[bytes, dict[int, str]]] = {
    name: (data, {1: sr.SEGMENTS_HOURS_UNREAD}) for name, (data, _twin) in _FILE_NOT_ALLOWED.items()
}
_SATURDAY_STOP = ("2025-03-03T08:00/2025-03-08T00:00", "2025-03-09T00:00/2025-03-14T17:00")


@pytest.mark.parametrize("name", list(_FILE_NOT_ALLOWED))
def test_a_pause_where_the_files_calendars_are_not_of_an_allowed_shape_withholds_it(
    name: str,
) -> None:
    """Lead ruling R-114 (1) and (2), for the calendars as a whole and the project's: its
    CalendarUID present ONCE and naming exactly one calendar (or no calendar in the file at all),
    every calendar UID an integer, unique, compared as an integer; one list of calendars; the
    project's calendar built from the calendar it names. BY HAND: on the TWIN task 1's pause over
    the worked Saturday is a stop (Saturday's whole working time lies inside it) — it splits;
    on the file that breaks the condition task 1 is WITHHELD by the fixed reason, and task 2,
    with no pause, judged ``()``.

    Seen red: on the tree before R-114 the first six (judged, "()"); each condition removed; the
    integer compare made a text compare (the "01" case)."""
    broken, twin = _FILE_NOT_ALLOWED[name]
    tasks = {task.uid: task for task in sr.read_mspdi(twin, "twin.xml").tasks}
    assert (_shown(tasks[1].segments), tasks[1].segments_withheld) == (_SATURDAY_STOP, "")
    tasks = {task.uid: task for task in sr.read_mspdi(broken, "broken.xml").tasks}
    assert (_shown(tasks[1].segments), tasks[1].segments_withheld) == ((), sr.SEGMENTS_HOURS_UNREAD)
    assert (_shown(tasks[2].segments), tasks[2].segments_withheld) == ((), "")


def _named_twice() -> bytes:
    """``_judged_on``'s schedule with tasks 2 and 3 naming their calendar TWICE: calendar 2 (the
    project's week, Wednesday 2025-03-05 a holiday), then calendar 69 (the allowed base)."""
    twice = b"<CalendarUID>2</CalendarUID><CalendarUID>69</CalendarUID>"
    return _judged_on(_allowed_base()).replace(b"<CalendarUID>70</CalendarUID>", twice)


def test_a_task_that_names_its_calendar_twice_is_withheld_where_its_work_pauses() -> None:
    """Lead ruling R-114 (the closed list reaches the REFERENCE to a calendar too): a task whose
    ``<CalendarUID>`` is written twice — calendar 2 (Wednesday a holiday), then 69 (Wednesday
    worked) — is read here on the FIRST and by MPXJ on the LAST (JAXB keeps the last of a repeated
    element): the pause over Wednesday was "() ''" here, a stop to MPXJ — a HIDDEN stop (SPL-FIX1's
    notes, R-114). Task 2 is WITHHELD; task 3, the same twice-named calendar with no pause, judged;
    task 1, on the allowed base, holds the file's stop.

    Seen red: on the tree before the check (task 2 "() ''"); the check removed."""
    data = _named_twice()
    assert data.count(b"<CalendarUID>2</CalendarUID><CalendarUID>69</CalendarUID>") == 2
    tasks = {task.uid: task for task in sr.read_mspdi(data, "a.xml").tasks}
    assert (_shown(tasks[1].segments), tasks[1].segments_withheld) == (_WEDNESDAY_STOP, "")
    assert (_shown(tasks[2].segments), tasks[2].segments_withheld) == ((), sr.SEGMENTS_HOURS_UNREAD)
    assert (_shown(tasks[3].segments), tasks[3].segments_withheld) == ((), "")


# --- lead ruling R-117: ONE traversal — the check and the read cannot part -----------------------
#
# SPL-RV1's third re-verify (R-114's lens (i)) found five places where the allowlist's CHECK and
# the READER read the same calendar XML differently (U1-U5): a task's negative CalendarUID mapped
# to the project's before the check, UIDs past 32 bits (MPXJ wraps them), an element nested in an
# exception's <Name> (the reader's recursive walk found it), a padded leaf stripped before its
# form was matched (MPXJ drops it), a period checked by dates and read by datetimes. R-117: the
# calendars are parsed ONCE, into a validated record the pause is judged on — direct children
# only, every parsed leaf in its exact form with nothing stripped, a free-text <Name> a leaf whose
# text is never read, periods judged as datetimes, UIDs in 0 .. 2**31 - 1 with a task's -1 meaning
# "the project's". MPXJ read every document below (SPL-FIX1's notes, R-117): its verdict on task 1
# of each broken file is in the case's comment.

_MON_TO_SAT_WEEK = _week_entries(_MON_TO_SAT)
_MON_TO_FRI_WEEK = _week_entries(_MON_TO_FRI)
#: Over Friday 17:00 to Saturday 12:30 / 17:30: a pause that ends on a worked Saturday, judged by
#: that Saturday's hours (the boundary rule).
_TO_SATURDAY_NOON = (_at(7, "17:00"), _at(8, "12:30"))
_TO_SATURDAY_EVENING = (_at(7, "17:00"), _at(8, "17:30"))


def _sat_exception(
    *, working: bool, name: str = "Saturday", first: str = "00:00:00", last: str = "23:59:00"
) -> str:
    """One exception on Saturday 2025-03-08 — a holiday, or worked 08:00-17:00 — its ``<Name>``,
    and its period's two times, written as given."""
    return (
        "<Exception><EnteredByOccurrences>0</EnteredByOccurrences><TimePeriod>"
        f"<FromDate>2025-03-08T{first}</FromDate><ToDate>2025-03-08T{last}</ToDate></TimePeriod>"
        f"<Occurrences>1</Occurrences><Name>{name}</Name><Type>1</Type>"
        f"<DayWorking>{int(working)}</DayWorking>{_EIGHT_TO_FIVE if working else ''}</Exception>"
    )


_NESTED_HOLIDAY = _sat_exception(working=False, name="Nested")
#: name -> (the broken file, its twin with the one feature removed, the twin's task 1 BY HAND).
_READ_APART: dict[str, tuple[bytes, bytes, tuple[str, ...]]] = {
    # U1. MPXJ looks a task's CalendarUID up as a number; -1 is MS Project's "the project's"
    # (4,371 committed tasks), any other negative is not allowed. MPXJ: -2 names nothing, so the
    # project's — it splits; the reader agreed, but a negative UID is not the sentinel
    "a task naming calendar -2": (
        _file(_held_in(_SAT_1), task=-2),
        _file(_held_in(_SAT_1), task=-1),
        _SATURDAY_STOP,
    ),
    # y1b: MPXJ finds calendar -1 (Saturday worked) and splits; the reader took the project's
    "a calendar UID -1, which the task's -1 names": (
        _file(_held_in(_WEEK_1, _bare(-1, _MON_TO_SAT_WEEK)), task=-1),
        _file(_held_in(_WEEK_1, _bare(9, _MON_TO_SAT_WEEK)), task=9),
        _SATURDAY_STOP,
    ),
    # y1: the same with -2 (MPXJ splits; the reader took the project's)
    "a calendar UID -2, which the task names": (
        _file(_held_in(_WEEK_1, _bare(-2, _MON_TO_SAT_WEEK)), task=-2),
        _file(_held_in(_WEEK_1, _bare(9, _MON_TO_SAT_WEEK)), task=9),
        _SATURDAY_STOP,
    ),
    # U2, y2: MPXJ reads 4294967303 as 7 (BigInteger.intValue) and splits on calendar 7
    "a task naming 2**32 + 7": (
        _file(_held_in(_WEEK_1, _bare(7, _MON_TO_SAT_WEEK)), task=2**32 + 7),
        _file(_held_in(_WEEK_1, _bare(7, _MON_TO_SAT_WEEK)), task=7),
        _SATURDAY_STOP,
    ),
    # y2b: MPXJ reads the calendar 4294967303 as 7, which the task names: it splits
    "a calendar UID 2**32 + 7, which MPXJ reads as the 7 the task names": (
        _file(_held_in(_WEEK_1, _bare(2**32 + 7, _MON_TO_SAT_WEEK)), task=7),
        _file(_held_in(_WEEK_1, _bare(7, _MON_TO_SAT_WEEK)), task=7),
        _SATURDAY_STOP,
    ),
    # 2**31 is past MPXJ's largest UID (it wraps to -2**31, no calendar): MPXJ does not split,
    # and the reader did not either (the project's calendar)
    "a task naming 2**31": (
        _file(_held_in(_WEEK_1, _bare(2**31 - 1, _MON_TO_SAT_WEEK)), task=2**31),
        _file(_held_in(_WEEK_1, _bare(2**31 - 1, _MON_TO_SAT_WEEK)), task=2**31 - 1),
        _SATURDAY_STOP,
    ),
    # U3, y3: a Saturday holiday nested in another exception's <Name>: MPXJ reads no such holiday
    # and splits; the reader's recursive walk took Saturday off
    "an exception Name that holds an exception": (
        _file(
            _held_in(_bare(1, _MON_TO_SAT_WEEK, _HOLIDAY_21.replace("Holiday", _NESTED_HOLIDAY)))
        ),
        _file(_held_in(_bare(1, _MON_TO_SAT_WEEK, _HOLIDAY_21))),
        _SATURDAY_STOP,
    ),
    # y4: a working time 17:00-18:00 nested in a worked Saturday's <Name>: MPXJ works Saturday
    # 08-17 and splits at 17:30; the reader made the day end at 18:00
    "an exception Name that holds a working time": (
        _file(
            _held_in(
                _bare(
                    1,
                    _MON_TO_FRI_WEEK,
                    _sat_exception(
                        working=True,
                        name="W<WorkingTime><FromTime>17:00:00</FromTime><ToTime>18:00:00"
                        "</ToTime></WorkingTime>",
                    ),
                )
            ),
            over=_TO_SATURDAY_EVENING,
        ),
        _file(
            _held_in(_bare(1, _MON_TO_FRI_WEEK, _sat_exception(working=True, name="W"))),
            over=_TO_SATURDAY_EVENING,
        ),
        ("2025-03-03T08:00/2025-03-07T17:00", "2025-03-08T17:30/2025-03-14T17:00"),
    ),
    # U4 (SPL-RV1's y6 splits — MPXJ drops a holiday padded on both sides and works Saturday):
    # padded as here MPXJ cannot read the file at all (it throws); the reader stripped the dates
    # and took Saturday off
    "a holiday whose dates are padded": (
        _file(
            _held_in(
                _bare(
                    1,
                    _MON_TO_SAT_WEEK,
                    _sat_exception(working=False)
                    .replace("<FromDate>", "<FromDate> ")
                    .replace("</ToDate>", "\n</ToDate>"),
                )
            )
        ),
        _file(_held_in(_bare(1, _MON_TO_SAT_WEEK, _sat_exception(working=False)))),
        (),
    ),
    # y7: a worked Saturday 08-12 and " 13:00:00 "-17:00: MPXJ drops the padded block, works
    # 08-12 and splits at 12:30; the reader stripped it and made the day end at 17:00
    "a working time that is padded": (
        _file(
            _held_in(
                _bare(
                    1,
                    _MON_TO_FRI_WEEK,
                    _sat_exception(working=True).replace(
                        _EIGHT_TO_FIVE, _HOURS.replace("13", " 13")
                    ),
                )
            ),
            over=_TO_SATURDAY_NOON,
        ),
        _file(
            _held_in(
                _bare(
                    1,
                    _MON_TO_FRI_WEEK,
                    _sat_exception(working=True).replace(_EIGHT_TO_FIVE, _HOURS),
                )
            ),
            over=_TO_SATURDAY_NOON,
        ),
        (),
    ),
    # an exception's whole number padded: MPXJ splits, as the reader did — not exact all the same
    "a whole number that is padded": (
        _file(
            _held_in(
                _bare(
                    1,
                    _MON_TO_SAT_WEEK,
                    _HOLIDAY_21.replace("<Occurrences>1<", "<Occurrences>1 <"),
                )
            )
        ),
        _file(_held_in(_bare(1, _MON_TO_SAT_WEEK, _HOLIDAY_21))),
        _SATURDAY_STOP,
    ),
    # a boolean is 0 or 1: Saturday's DayWorking written "01" — MPXJ takes Saturday off (no split)
    # and so did the reader; not exact all the same
    "a weekday's DayWorking written 01": (
        _file(
            _held_in(
                _bare(
                    1,
                    _MON_TO_SAT_WEEK.replace(
                        "<DayType>7</DayType><DayWorking>1</DayWorking>",
                        "<DayType>7</DayType><DayWorking>01</DayWorking>",
                    ),
                )
            )
        ),
        _file(_held_in(_SAT_1)),
        _SATURDAY_STOP,
    ),
    # the three references padded: MPXJ splits, as the reader did; not exact all the same
    "a calendar UID that is padded": (
        _file(_held_in(_SAT_1.replace("<UID>1</UID>", "<UID> 1</UID>"))),
        _file(_held_in(_SAT_1)),
        _SATURDAY_STOP,
    ),
    "the project's CalendarUID padded": (
        _file(_held_in(_SAT_1), held="<CalendarUID>1 </CalendarUID>"),
        _file(_held_in(_SAT_1)),
        _SATURDAY_STOP,
    ),
    "a task's CalendarUID padded": (
        _file(_held_in(_WEEK_1, _bare(9, _MON_TO_SAT_WEEK)), task=" 9"),
        _file(_held_in(_WEEK_1, _bare(9, _MON_TO_SAT_WEEK)), task=9),
        _SATURDAY_STOP,
    ),
    # U5, y8: a worked Saturday whose ToDate's time (08:00) is before its FromDate's (12:00): MPXJ
    # works Saturday and splits; the reader read the period as no day at all
    "a period whose ToDate is before its FromDate on one date": (
        _file(
            _held_in(
                _bare(
                    1,
                    _MON_TO_FRI_WEEK,
                    _sat_exception(working=True, first="12:00:00", last="08:00:00"),
                )
            )
        ),
        _file(_held_in(_bare(1, _MON_TO_FRI_WEEK, _sat_exception(working=True)))),
        _SATURDAY_STOP,
    ),
}
READ_APART: dict[str, tuple[bytes, dict[int, str]]] = {
    name: (data, {1: sr.SEGMENTS_HOURS_UNREAD})
    for name, (data, _twin, _want) in _READ_APART.items()
}


@pytest.mark.parametrize("name", list(_READ_APART))
def test_a_pause_where_the_check_and_the_read_could_part_is_withheld(name: str) -> None:
    """Lead ruling R-117: a pause is judged only on calendars parsed ONCE into the record the
    judgement reads, so the check and the read cannot disagree — and what the record does not hold
    exactly withholds. BY HAND on the TWIN (the one feature removed): task 1's pause is a stop
    where the calendar works the Saturday it covers (its whole working time inside the pause),
    none where Saturday is off or its last working minute lies past the pause's end. On the BROKEN
    file task 1 is WITHHELD by the fixed reason; task 2, one run of work, judged ``()``.

    Seen red: on the tree before R-117 every case (judged: a hidden stop where MPXJ splits, or
    the twin's answer where the shape is merely not exact); each condition of the record removed
    (SPL-FIX1's campaign, R-117)."""
    broken, twin, want = _READ_APART[name]
    tasks = {task.uid: task for task in sr.read_mspdi(twin, "twin.xml").tasks}
    assert (_shown(tasks[1].segments), tasks[1].segments_withheld) == (want, "")
    tasks = {task.uid: task for task in sr.read_mspdi(broken, "broken.xml").tasks}
    assert (_shown(tasks[1].segments), tasks[1].segments_withheld) == ((), sr.SEGMENTS_HOURS_UNREAD)
    assert (_shown(tasks[2].segments), tasks[2].segments_withheld) == ((), "")


#: name -> a file of the ALLOWED shape at R-117's edges: judged as its calendar says (task 1 splits
#: at the worked Saturday). A <Name> is free text, never read: the committed files pad 107 of them
#: with a trailing space; -1 is the project's; 0 and 2**31 - 1 are UIDs MPXJ reads as themselves.
_READ_ALIKE: dict[str, bytes] = {
    "a calendar Name with a trailing space": _file(
        _held_in(_SAT_1.replace("<Name>Calendar 1</Name>", "<Name>Calendar 1 </Name>"))
    ),
    "an exception Name with a trailing space": _file(
        _held_in(_bare(1, _MON_TO_SAT_WEEK, _HOLIDAY_21.replace("Holiday", "Holiday \n")))
    ),
    "a task naming -1, the project's": _file(_held_in(_SAT_1), task=-1),
    "a task naming calendar 2**31 - 1": _file(
        _held_in(_WEEK_1, _bare(2**31 - 1, _MON_TO_SAT_WEEK)), task=2**31 - 1
    ),
    "a task naming calendar 0": _file(_held_in(_WEEK_1, _bare(0, _MON_TO_SAT_WEEK)), task="0"),
}


@pytest.mark.parametrize("name", list(_READ_ALIKE))
def test_a_pause_on_a_calendar_read_alike_by_check_and_reader_is_judged(name: str) -> None:
    """Lead ruling R-117, the other side: a <Name>'s text, padded as the committed files pad it,
    is never read; a task's CalendarUID -1 is the project's (MPXJ's sentinel); calendar UIDs 0 and
    2**31 - 1 are read as themselves. BY HAND: Saturday's whole working time lies inside task 1's
    pause — a stop; task 2 one run of work.

    Seen red: the Name's text checked or stripped; -1 not taken as the project's; the bounds of
    the UID range moved by one (SPL-FIX1's campaign, R-117)."""
    tasks = {task.uid: task for task in sr.read_mspdi(_READ_ALIKE[name], "a.xml").tasks}
    assert (_shown(tasks[1].segments), tasks[1].segments_withheld) == (_SATURDAY_STOP, "")
    assert (_shown(tasks[2].segments), tasks[2].segments_withheld) == ((), "")
