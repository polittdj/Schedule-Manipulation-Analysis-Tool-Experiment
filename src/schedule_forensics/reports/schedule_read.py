"""A schedule read from MS Project's XML (MSPDI) with nothing but the standard library.

LODESTAR is one file that runs on Python 3.10 with no third-party package, so it cannot carry the
product's importer (:mod:`schedule_forensics.importers.mspdi` needs pydantic and Python 3.11).
This module reads the same document the same way, for the part a One-Pager needs: the tasks, the
logic links, the calendars and every field a task carries. A native ``.mpp`` reaches it as the
MSPDI the vendored converter writes; an ``.xml`` reaches it directly.

**Held to the product, not to its own reading.** ``tests/reports/test_schedule_read.py`` reads
every tracked MSPDI fixture through this module and through ``parse_mspdi`` and requires the two to
agree task for task, link for link and calendar field for calendar field. Where this module reads
something the product does not (the row number, the baselines numbered 1 to 10, a custom field
with no value) the value is the file's own text, never a derived one.

**What a task carries.** ``SchedTask.values`` holds the text the file stores, under one key per
field: ``std:<MS Project field name>`` for a catalogued standard field (``std:Start``,
``std:% Complete``, ``std:Unique ID``), ``bl:<n>:<Start|Finish|Duration>`` for baseline ``n``
(0 is "Baseline", 3 is "Baseline3"), and ``ext:<FieldID>`` for a custom field. A schedule offers
(:attr:`Schedule.fields`) the standard and baseline fields at least one of its tasks carries,
then the custom fields the file defines for TASKS: a definition whose number lies in MS Project's
task block, or any definition a task holds a value under. The definition list of a real file
also names resource fields, sometimes under the same raw name; those are not a task's.
:func:`display` turns a stored value into what a page shows, and shows it as stored when it is
not what its field's kind expects.

**Where each unit rule comes from** (the product lines this module matches):

* a date is ISO-8601 local wall time; an offset is dropped, not applied, and a year before 1985 is
  the source's "not set" (``importers/_common.py:91-113``). ``datetime.fromisoformat`` reads fewer
  forms on Python 3.10 than on 3.11, so the forms are spelled out here — the ones MS Project and
  the converter write — and anything else is not read: never a different date than the product
  reads. "Not read" is never silent. A task's start or finish in another form is taken as not
  stored and a note says so (the task is then named wherever it is left out); a status date
  likewise; a calendar exception dated in another form refuses the file, because the product
  may read it and count the days differently;
* ``Duration`` / ``RemainingDuration`` / ``ActualDuration`` / ``Work`` and a baseline's
  ``Duration`` are ISO-8601 spans of WORKING time (``PT16H0M0S`` is 960 minutes), summed exactly
  and rounded half up to the minute (``_common.py:80-85, 121-152``). All are shown in days of
  the file's own day — work too, which is minutes of effort over that same day. A NEGATIVE
  span, which only a custom Duration field holds, is read as the vendored converter writes it
  (its ``XsdDuration.print`` puts one minus sign before the first non-zero digit);
* ``DurationFormat`` 4, 6, 8, 10, 12, 20, 36, 38, 40, 42, 44 and 52 are the ELAPSED formats: the
  span is clock time, 1,440 minutes to the day (``importers/mspdi.py:75-77``);
* ``TotalSlack`` / ``FreeSlack`` are tenths of a minute, read to the minute by rounding half to
  even (``mspdi.py:350-372``); ``LinkLag`` is tenths of a minute, read to the minute by rounding
  half up, sign kept (``mspdi.py:954-957``);
* ``MinutesPerDay`` is the file's own length of a day for showing a duration in days
  (``mspdi.py:172-186``); the project CALENDAR's dominant day is a second number, the one driving
  slack is counted in (``mspdi.py:597``). They are equal in every tracked fixture that sets one,
  and a note says so when a file makes them differ;
* a cost is stored in hundredths of the currency unit (``mspdi.py:336-347``); the vendored
  converter writes a custom Cost value the same way (its ``printCustomFieldCurrency`` multiplies by
  100);
* a calendar is the product's single-pattern model: the weekday pattern of the first calendar in
  the base chain that declares one, the dominant day length (ties to the longer), its intraday
  blocks when there is more than one, and the exceptions of the whole chain (``mspdi.py:496-646``).
  Alternate work weeks, the working times of an exception and a recurring exception are not read
  there and are not read here.

**What is refused, by name.** A file over :data:`MAX_SCHEDULE_BYTES`; bytes that are not
well-formed XML; any document type or entity declaration; a root that is not ``<Project>``; no
usable project start; a task with no Unique ID, or two tasks sharing one; and a value a NUMBER
would be built on that cannot be read (a task's duration, percent complete or calendar, a link's
predecessor, type, lag or lag format, the file's ``MinutesPerDay``, a project calendar whose day
cannot be placed inside a day) — the product refuses those files too. Three more, which the
product takes: two calendars that read as the same calendar Unique ID (its registry keeps
whichever a set yields last, so there is nothing to equal), a lag of more than a billion
minutes, and a calendar exception dated in a form this module does not read. The product also
refuses files this module reads — for a value in a field no number here is built on (a
constraint or task type, a stored slack, a remaining duration or work, a resource): those are
shown as stored, or not read at all.
Nothing is defaulted in silence: what the reader did that an operator should know is in
:attr:`Schedule.notes`, as sentences with counts and none of the file's content.

**Why the XML guard is a parser hook.** The product refuses a document whose text contains a
declaration keyword. That test is a substring test, and a UTF-16 document with no byte-order mark
passes it while expat still reads the declaration. Here the refusal is expat's own
document-type callback: it fires after the parser has decoded the document, whatever the encoding,
and stops the parse before an entity is declared — so there is nothing left to expand.
"""

from __future__ import annotations

import datetime as dt
import re
import xml.etree.ElementTree as ET  # nosec B405  # builds the tree only; _parse_document parses
from dataclasses import dataclass
from decimal import ROUND_HALF_EVEN, ROUND_HALF_UP, Decimal
from xml.parsers import expat

#: The largest document read. The 2,126-task reference schedule converts to 23.8 MB, so this is
#: about 5,700 tasks at that density; checked before a byte is parsed.
MAX_SCHEDULE_BYTES = 64 * 1024 * 1024

_MIN_REAL_YEAR = 1985
_DEFAULT_MINUTES_PER_DAY = 480
_MINUTES_PER_CALENDAR_DAY = 1440
_MAX_EXCEPTION_RANGE_DAYS = 366
_TASK_FIELD_BLOCK = 0x0B4  # FieldID >> 20 of a task custom field (0x0C4 is a resource's)
_UNREADABLE_FORMAT = -1
_MAX_LAG_MINUTES = 10**9  # about 1,900 years: past it a lag is not a lag
_MAX_SHOWN_EXPONENT = 15  # a number is written out in full up to this many places either way

#: ``DurationFormat`` / ``LagFormat`` codes that mean elapsed (clock) time.
ELAPSED_FORMATS = frozenset({4, 6, 8, 10, 12, 20, 36, 38, 40, 42, 44, 52})
#: The ``LagFormat`` codes the product reads as a share of the predecessor's duration.
_PERCENT_LAG_FORMATS = frozenset({19, 20})
#: The ``LagFormat`` codes whose ``LinkLag`` IS working time: minutes, hours, days, weeks and
#: months, and their estimated forms. Any other code with a non-zero lag is not converted.
_WORKING_LAG_FORMATS = frozenset({3, 5, 7, 9, 11, 35, 37, 39, 41, 43})
_LINK_KIND = {0: "FF", 1: "FS", 2: "SF", 3: "SS"}
_OLE2_MAGIC = b"\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1"


class ScheduleError(ValueError):
    """The file cannot be read as a schedule. The message names why and quotes none of it."""


class _UnreadDate(Exception):
    """A calendar exception is dated in a form this module does not read. Not a ``ValueError``:
    it must pass the handler that reads an unbuildable calendar as absent."""


@dataclass(frozen=True)
class FieldDef:
    """One field a task of this file carries (or, for a custom field, that the file defines)."""

    key: str
    label: str
    kind: str
    group: str
    raw: str
    alias: str = ""


@dataclass(frozen=True)
class SchedCalendar:
    """A working-time pattern — the product ``Calendar``'s pattern, field for field."""

    uid: int = 0
    name: str = "Standard"
    minutes_per_day: int = _DEFAULT_MINUTES_PER_DAY
    work_weekdays: tuple[int, ...] = (0, 1, 2, 3, 4)
    holidays: tuple[dt.date, ...] = ()
    working_days: tuple[dt.date, ...] = ()
    day_segments: tuple[tuple[int, int], ...] = ()


@dataclass(frozen=True)
class SchedTask:
    """One task. ``values`` holds ``(FieldDef.key, text as stored)`` for every field it carries;
    ``duration_formats`` the format code beside each duration value that has one."""

    uid: int
    id: int | None
    name: str
    start: dt.datetime | None
    finish: dt.datetime | None
    percent: float
    milestone: bool
    summary: bool
    active: bool
    manual: bool
    calendar_uid: int | None
    duration_minutes: int
    outline_level: int
    wbs: str
    values: tuple[tuple[str, str], ...]
    duration_formats: tuple[tuple[str, int], ...] = ()


@dataclass(frozen=True)
class SchedLink:
    """One logic link. ``exact`` is False when the lag is in a format whose minutes are the
    importer's reading and not a conversion — such a lag must not feed a shown number."""

    pred: int
    succ: int
    kind: str
    lag_minutes: int
    lag_format: int | None
    exact: bool


@dataclass(frozen=True)
class Schedule:
    """A schedule as read. ``minutes_per_day`` is the project calendar's day (the day driving
    slack is counted in); ``declared_minutes_per_day`` the file's own ``MinutesPerDay``."""

    source: str
    title: str
    project_start: dt.datetime
    status_date: dt.datetime | None
    minutes_per_day: int
    calendar: SchedCalendar
    calendars: tuple[SchedCalendar, ...]
    tasks: tuple[SchedTask, ...]
    links: tuple[SchedLink, ...]
    fields: tuple[FieldDef, ...]
    notes: tuple[str, ...]
    declared_minutes_per_day: int | None = None


@dataclass(frozen=True)
class FieldMapping:
    """Which field is the swimlane, which selects the tasks to draw, which are shown beside."""

    lane: str = ""
    include: str = ""
    extras: tuple[str, ...] = ()


@dataclass(frozen=True)
class Selection:
    """The tasks a mapping selects, in file order, each with its swimlane text."""

    tasks: tuple[SchedTask, ...]
    lanes: tuple[str, ...]
    left_out: tuple[str, ...]
    ready: bool


# --- the standard-field catalogue -----------------------------------------------------------


@dataclass(frozen=True)
class _Standard:
    element: str
    name: str
    kind: str
    unit: str = ""


#: MSPDI ``<Task>`` child element -> MS Project field name and kind. ``unit`` separates the three
#: ways a ``duration`` is stored. An element that is not here is not offered: its meaning has not
#: been established, so it is not shown.
_CATALOGUE: tuple[_Standard, ...] = (
    _Standard("ID", "ID", "number"),
    _Standard("UID", "Unique ID", "number"),
    _Standard("Name", "Name", "text"),
    _Standard("WBS", "WBS", "text"),
    _Standard("OutlineNumber", "Outline Number", "text"),
    _Standard("OutlineLevel", "Outline Level", "number"),
    _Standard("Duration", "Duration", "duration", "span"),
    _Standard("Start", "Start", "date"),
    _Standard("Finish", "Finish", "date"),
    _Standard("ActualStart", "Actual Start", "date"),
    _Standard("ActualFinish", "Actual Finish", "date"),
    _Standard("EarlyStart", "Early Start", "date"),
    _Standard("EarlyFinish", "Early Finish", "date"),
    _Standard("LateStart", "Late Start", "date"),
    _Standard("LateFinish", "Late Finish", "date"),
    _Standard("TotalSlack", "Total Slack", "duration", "tenths"),
    _Standard("FreeSlack", "Free Slack", "duration", "tenths"),
    _Standard("PercentComplete", "% Complete", "percent"),
    _Standard("PercentWorkComplete", "% Work Complete", "percent"),
    _Standard("PhysicalPercentComplete", "Physical % Complete", "percent"),
    _Standard("RemainingDuration", "Remaining Duration", "duration", "span"),
    _Standard("ActualDuration", "Actual Duration", "duration", "span"),
    _Standard("Work", "Work", "duration", "work"),
    _Standard("ActualWork", "Actual Work", "duration", "work"),
    _Standard("RemainingWork", "Remaining Work", "duration", "work"),
    _Standard("Cost", "Cost", "cost"),
    _Standard("ActualCost", "Actual Cost", "cost"),
    _Standard("ConstraintType", "Constraint Type", "text", "constraint"),
    _Standard("ConstraintDate", "Constraint Date", "date"),
    _Standard("Deadline", "Deadline", "date"),
    _Standard("Priority", "Priority", "number"),
    _Standard("Critical", "Critical", "bool"),
    _Standard("Milestone", "Milestone", "bool"),
    _Standard("Summary", "Summary", "bool"),
    _Standard("Active", "Active", "bool"),
    _Standard("CreateDate", "Created", "date"),
    _Standard("Resume", "Resume", "date"),
    _Standard("Stop", "Stop", "date"),
)
_STANDARD_BY_KEY = {f"std:{s.name}": s for s in _CATALOGUE}
#: The duration values that take the task's own ``DurationFormat``.
_TASK_FORMAT_KEYS = ("std:Duration", "std:Remaining Duration", "std:Actual Duration")
#: MS Project's constraint names by ``ConstraintType`` code (the codes of ``mspdi.py:80-89``).
_CONSTRAINT_NAMES = {
    "0": "As Soon As Possible",
    "1": "As Late As Possible",
    "2": "Must Start On",
    "3": "Must Finish On",
    "4": "Start No Earlier Than",
    "5": "Start No Later Than",
    "6": "Finish No Earlier Than",
    "7": "Finish No Later Than",
}
_BASELINE_PARTS = (("Start", "date"), ("Finish", "date"), ("Duration", "duration"))
_BASELINE_NUMBER_RE = re.compile(r"(?:0|[1-9]|10)", re.ASCII)
_BASELINE_KEY_RE = re.compile(r"bl:(0|[1-9]|10):(Start|Finish|Duration)", re.ASCII)
#: A custom field's family, read from its ``FieldName`` (``Text9``, ``Enterprise Flag16``,
#: ``Enterprise Project Date1``). A name outside the families is shown as the text it holds.
_CUSTOM_FAMILY_RE = re.compile(
    r"(?:Enterprise )?(?:Project )?"
    r"(Text|Flag|Number|Duration|Cost|Date|Start|Finish|Outline Code)\s*\d+",
    re.ASCII,
)
_CUSTOM_KIND = {
    "Text": "text",
    "Outline Code": "text",
    "Flag": "flag",
    "Number": "number",
    "Duration": "duration",
    "Cost": "cost",
    "Date": "date",
    "Start": "date",
    "Finish": "date",
}
_TEXT_FIELD_RE = re.compile(r"Text([1-9]|[12][0-9]|30)", re.ASCII)
_FLAG_FIELD_RE = re.compile(r"Flag([1-9]|1[0-9]|20)", re.ASCII)


# --- scalar readers (importers/_common.py, spelled for Python 3.10) --------------------------

#: The ISO-8601 forms read: a date; a date and ``HH:MM``; with seconds; with a fraction; and,
#: after a time only, ``Z`` or ``+HH:MM``. ASCII digits only — ``fromisoformat`` reads no others.
_DATETIME_RE = re.compile(
    r"(\d{4})-(\d{2})-(\d{2})"
    r"(?:[T ](\d{2}):(\d{2})(?::(\d{2})(?:\.(\d{1,6})\d*)?)?"
    r"(?:Z|[+-](\d{2}):(\d{2}))?)?",
    re.ASCII,
)
# The product's own pattern, character for character (``_common.py:80-85``): no sign, no weeks.
_ISO_DURATION_RE = re.compile(
    r"^P(?:(?P<days>\d+(?:\.\d+)?)D)?"
    r"(?:T(?:(?P<hours>\d+(?:\.\d+)?)H)?"
    r"(?:(?P<minutes>\d+(?:\.\d+)?)M)?"
    r"(?:(?P<seconds>\d+(?:\.\d+)?)S)?)?$"
)
_CLOCK_RE = re.compile(r"^(\d{1,2}):(\d{2})(?::\d{2})?$")  # ``_common.py:209``, as written there


def _parse_iso(value: str | None) -> dt.datetime | None:
    """The wall-clock instant ``value`` spells, or ``None`` when it is not one of the forms read.
    An offset is dropped, not applied: the working-time axis is local wall time."""
    if value is None:
        return None
    match = _DATETIME_RE.fullmatch(value.strip())
    if match is None:
        return None
    year, month, day, hour, minute, second, fraction, off_hour, off_minute = match.groups()
    if off_hour is not None and (int(off_hour) > 23 or int(off_minute) > 59):
        return None
    try:
        return dt.datetime(
            int(year),
            int(month),
            int(day),
            int(hour or 0),
            int(minute or 0),
            int(second or 0),
            int((fraction or "0").ljust(6, "0")),
        )
    except ValueError:
        return None


def _parse_datetime(value: str | None) -> dt.datetime | None:
    """:func:`_parse_iso`, with the sources' pre-1985 "not set" sentinel read as absent."""
    parsed = _parse_iso(value)
    return None if parsed is None or parsed.year < _MIN_REAL_YEAR else parsed


def _span_minutes(value: str | None) -> int | None:
    """An ISO-8601 span in whole minutes (half up), ``0`` when absent or empty, ``None`` when
    it is not a span the product reads."""
    if value is None or not value.strip():
        return 0
    match = _ISO_DURATION_RE.match(value.strip())
    if match is None:
        return None
    try:
        total = (
            Decimal(match["days"] or 0) * _MINUTES_PER_CALENDAR_DAY
            + Decimal(match["hours"] or 0) * 60
            + Decimal(match["minutes"] or 0)
            + Decimal(match["seconds"] or 0) / 60
        )
        return int(total.quantize(Decimal(1), rounding=ROUND_HALF_UP))
    except ArithmeticError:  # more digits than a span of time can mean
        return None


def _signed_span_minutes(value: str) -> int | None:
    """:func:`_span_minutes` for a value that may be negative. The vendored converter writes one
    minus sign before the first non-zero digit and every component as its absolute value
    (``PT-5H36M0S`` is minus 5 h 36 min, ``PT0H-35M0S`` minus 35 min); the XML Schema form puts
    the sign first (``-PT5H36M0S``). Both are read; any other use of a sign is not a span (a
    second sign is left in the text, and the product's pattern takes none)."""
    text = value.strip()
    if "-" not in text:
        return _span_minutes(text)
    at = text.index("-")
    if at != 0 and not text[at + 1 : at + 2].isdecimal():
        return None
    minutes = _span_minutes(text[:at] + text[at + 1 :])
    return None if minutes is None else -minutes


def _decimal(value: str) -> Decimal | None:
    """``value`` as an exact number, ``None`` when it is not one."""
    try:
        return Decimal(value.strip())
    except ArithmeticError:
        return None


def _tenths_to_minutes(tenths: int) -> int:
    """A stored slack (tenths of a minute) in whole minutes — half to even, the rounding the
    product's ``round(raw / 10)`` performs (``mspdi.py:372``)."""
    return int((Decimal(tenths) / 10).to_integral_value(rounding=ROUND_HALF_EVEN))


def _clock_minutes(value: str | None) -> int | None:
    if value is None:
        return None
    match = _CLOCK_RE.match(value.strip())
    if match is None:
        return None
    hours, minutes = int(match.group(1)), int(match.group(2))
    if hours > 24 or minutes > 59:
        return None
    return hours * 60 + minutes


def _working_time_span(start: str | None, finish: str | None) -> tuple[int, int] | None:
    """One working-time block as minutes from midnight; a finish of ``00:00`` is 24:00."""
    from_minute, to_minute = _clock_minutes(start), _clock_minutes(finish)
    if from_minute is None or to_minute is None:
        return None
    if to_minute == 0:
        to_minute = _MINUTES_PER_CALENDAR_DAY
    return None if to_minute <= from_minute else (from_minute, to_minute)


def _dominant_day_minutes(day_totals: list[int]) -> int | None:
    """The most common positive day length; a tie goes to the LONGER day."""
    counts: dict[int, int] = {}
    for minutes in day_totals:
        if minutes > 0:
            counts[minutes] = counts.get(minutes, 0) + 1
    if not counts:
        return None
    return max(counts, key=lambda minutes: (counts[minutes], minutes))


# --- XML ---------------------------------------------------------------------------------------


def _refuse_declaration(*_args: object) -> None:
    raise ScheduleError(
        "The file carries a document type or entity declaration, which an MS Project "
        "schedule never needs; it was not read."
    )


def _parse_document(data: bytes) -> ET.Element:
    """The document as an element tree with every namespace dropped from its tags.

    expat parses and the C ``TreeBuilder`` builds, so the document-type hook below is expat's own
    and no parser that lacks it is ever given the bytes. A hook that raises stops expat at once.
    """
    if not data:
        raise ScheduleError("The file is empty.")
    if data.startswith(_OLE2_MAGIC):
        raise ScheduleError(
            "This is a native MS Project file (.mpp), not its XML form; it has to be "
            "converted before it can be read."
        )
    builder = ET.TreeBuilder()
    parser = expat.ParserCreate(None, "}")
    parser.buffer_text = True
    # every declaration lives inside a document type, whose START this fires on
    parser.StartDoctypeDeclHandler = _refuse_declaration
    parser.StartElementHandler = builder.start
    parser.EndElementHandler = builder.end
    parser.CharacterDataHandler = builder.data
    try:
        parser.Parse(data, True)
        root = builder.close()
    except ScheduleError:
        raise
    except expat.ExpatError as exc:
        raise ScheduleError(
            f"The file is not well-formed XML ({expat.ErrorString(exc.code)}, "
            f"line {exc.lineno}, column {exc.offset})."
        ) from None
    except (LookupError, ValueError):  # an encoding expat is not given a decoder for
        raise ScheduleError(
            "The file declares a text encoding that cannot be read; save it as UTF-8."
        ) from None
    for element in root.iter():
        tag = element.tag
        if "}" in tag:
            element.tag = tag.split("}", 1)[1]
    return root


def _text(parent: ET.Element, tag: str) -> str | None:
    """The stripped text of the FIRST ``tag`` child, ``None`` when absent or empty."""
    child = parent.find(tag)
    if child is None or child.text is None:
        return None
    return child.text.strip() or None


def _int(parent: ET.Element, tag: str, where: str = "") -> int | None:
    """An integer child, ``None`` when absent. Text that is not an integer refuses the file."""
    raw = _text(parent, tag)
    if raw is None:
        return None
    try:
        return int(raw)
    except ValueError:
        raise ScheduleError(
            f"{where or 'The file'} carries a <{tag}> that is not a whole number."
        ) from None


def _lenient_int(parent: ET.Element, tag: str) -> int | None:
    """An integer child of a field no number is built on; unreadable text is absent."""
    raw = _text(parent, tag)
    if raw is None:
        return None
    try:
        return int(raw)
    except ValueError:
        return None


def _bool(parent: ET.Element, tag: str, default: bool) -> bool:
    raw = _text(parent, tag)
    return default if raw is None else raw.lower() in {"1", "true"}


# --- calendars (importers/mspdi.py:432-646) --------------------------------------------------


def _calendars_by_uid(root: ET.Element) -> dict[str, ET.Element]:
    """``<Calendars>`` by UID text; a later calendar with the same UID replaces the earlier."""
    out: dict[str, ET.Element] = {}
    calendars = root.find("Calendars")
    for element in [] if calendars is None else calendars.findall("Calendar"):
        uid = _text(element, "UID")
        if uid is not None:
            out[uid] = element
    return out


def _exception_range(period: ET.Element | None, occurrences: int | None = None) -> set[dt.date]:
    """A ``TimePeriod``'s ``FromDate`` to ``ToDate``, inclusive, capped at 366 days. A period whose
    ``Occurrences`` is more than one and not its number of days is a recurrence pattern, which the
    single-pattern model cannot hold: it contributes nothing."""
    if period is None:
        return set()
    stored = (_text(period, "FromDate"), _text(period, "ToDate"))
    if any(text is not None and _parse_iso(text) is None for text in stored):
        # the product may read it (its parser takes more forms than are spelled out here), and
        # then the days differ: there is nothing to equal
        raise _UnreadDate
    start, finish = _parse_datetime(stored[0]), _parse_datetime(stored[1])
    if start is None or finish is None or finish < start:
        return set()
    days = (finish.date() - start.date()).days + 1
    if occurrences is not None and occurrences > 1 and occurrences != days:
        return set()
    days = min(days, _MAX_EXCEPTION_RANGE_DAYS)
    return {start.date() + dt.timedelta(days=offset) for offset in range(days)}


def _build_calendar(target_uid: str | None, by_uid: dict[str, ET.Element]) -> SchedCalendar | None:
    """One calendar, walking its base chain; ``None`` when the chain declares a week with no
    working day. Raises :class:`ValueError` where the product's model refuses the result."""
    calendar = by_uid.get(target_uid) if target_uid is not None else None
    if calendar is None or target_uid is None:
        return None

    chain: list[ET.Element] = []
    seen: set[str] = set()
    cursor: ET.Element | None = calendar
    cursor_uid = target_uid
    while cursor is not None and cursor_uid not in seen:
        chain.append(cursor)
        seen.add(cursor_uid)
        base_uid = _text(cursor, "BaseCalendarUID")
        cursor = by_uid.get(base_uid) if base_uid is not None else None
        cursor_uid = base_uid or ""

    work_weekdays: set[int] = set()
    day_totals: list[int] = []
    segments_by_total: dict[int, tuple[tuple[int, int], ...]] = {}
    holidays: set[dt.date] = set()
    working: set[dt.date] = set()
    pattern_found = False
    for member in chain:
        week = member.find("WeekDays")
        entries = [] if week is None else week.findall("WeekDay")
        for entry in entries:  # a dated entry (DayType 0) is an exception, at every chain level
            if (_int(entry, "DayType") or 0) != 0:
                continue
            sink = working if _bool(entry, "DayWorking", False) else holidays
            sink.update(_exception_range(entry.find("TimePeriod")))
        day_entries = [entry for entry in entries if (_int(entry, "DayType") or 0) != 0]
        if day_entries and not pattern_found:
            pattern_found = True
            for entry in day_entries:
                day_type = _int(entry, "DayType") or 0
                if not 1 <= day_type <= 7 or not _bool(entry, "DayWorking", False):
                    continue
                work_weekdays.add((day_type + 5) % 7)  # 1 = Sunday ... 7 = Saturday -> Mon = 0
                spans = [
                    span
                    for block in entry.iter("WorkingTime")
                    if (
                        span := _working_time_span(_text(block, "FromTime"), _text(block, "ToTime"))
                    )
                ]
                minutes = sum(end - start for start, end in spans)
                if minutes <= 0:  # a working day with no usable times works the default day
                    day_totals.append(_DEFAULT_MINUTES_PER_DAY)
                    continue
                day_totals.append(minutes)
                segments_by_total.setdefault(minutes, tuple(sorted(spans)))
        for exception in member.iter("Exception"):
            sink = working if _bool(exception, "DayWorking", False) else holidays
            sink.update(
                _exception_range(exception.find("TimePeriod"), _int(exception, "Occurrences"))
            )

    if not work_weekdays:
        if pattern_found:
            return None
        work_weekdays = set(range(5))  # no pattern anywhere: MS Project's default week
        day_totals.append(_DEFAULT_MINUTES_PER_DAY)
    minutes_per_day = _dominant_day_minutes(day_totals) or _DEFAULT_MINUTES_PER_DAY
    segments = segments_by_total.get(minutes_per_day, ())
    day_segments = segments if len(segments) > 1 else ()
    if any(not 0 <= start < end <= _MINUTES_PER_CALENDAR_DAY for start, end in day_segments):
        raise ValueError("a working-time block lies outside the day")
    return SchedCalendar(
        uid=int(target_uid) if target_uid.lstrip("-").isdecimal() else 0,
        name=_text(calendar, "Name") or "Standard",
        minutes_per_day=minutes_per_day,
        work_weekdays=tuple(sorted(work_weekdays)),
        holidays=tuple(sorted(day for day in holidays if day.weekday() in work_weekdays)),
        working_days=tuple(
            sorted(day for day in working if day.weekday() not in work_weekdays or day in holidays)
        ),
        day_segments=day_segments,
    )


def _try_calendar(target_uid: str | None, by_uid: dict[str, ET.Element]) -> SchedCalendar | None:
    """:func:`_build_calendar`, with a calendar that cannot be built read as absent — the product
    never lets one calendar sink a file (``mspdi.py:394-398, 469-475``). An exception date in a
    form this module does not read is not that case: the file is refused."""
    try:
        return _build_calendar(target_uid, by_uid)
    except _UnreadDate:
        raise ScheduleError(
            "A calendar of the file carries an exception whose date is not written as a date "
            "this program reads (a year, month and day, with or without a time); its working "
            "days cannot be told."
        ) from None
    except (ValueError, ArithmeticError):
        return None


def _anchored_start(start: dt.datetime, calendar: SchedCalendar) -> tuple[dt.datetime, bool]:
    """The project start, moved to the calendar's first working minute when a full working day
    would not fit in the rest of its calendar day (``_common.anchored_project_start``)."""
    per_day = calendar.minutes_per_day
    start_minute = start.hour * 60 + start.minute
    if start_minute + per_day <= _MINUTES_PER_CALENDAR_DAY:
        return start, False
    shift = min((first for first, _ in calendar.day_segments), default=0)
    if shift + per_day > _MINUTES_PER_CALENDAR_DAY:
        raise ScheduleError(
            f"The project calendar works {per_day} minutes a day starting at "
            f"{shift // 60:02d}:{shift % 60:02d}, which does not fit inside a day; "
            "the schedule cannot be placed on it."
        )
    moved = start.replace(hour=shift // 60, minute=shift % 60, second=0, microsecond=0)
    return moved, True


# --- tasks, fields and links ------------------------------------------------------------------


def _field_definitions(root: ET.Element) -> dict[str, tuple[str, str]]:
    """``FieldID`` -> ``(FieldName, Alias)`` in file order; a repeated FieldID keeps its first
    place and takes its last definition (``mspdi.py:652-665``)."""
    out: dict[str, tuple[str, str]] = {}
    container = root.find("ExtendedAttributes")
    for definition in [] if container is None else container.findall("ExtendedAttribute"):
        field_id = _text(definition, "FieldID")
        if field_id is not None:
            out[field_id] = (_text(definition, "FieldName") or "", _text(definition, "Alias") or "")
    return out


def _custom_kind(raw_name: str) -> str:
    match = _CUSTOM_FAMILY_RE.fullmatch(raw_name)
    return "text" if match is None else _CUSTOM_KIND[match.group(1)]


def _custom_field(field_id: str, raw_name: str, alias: str) -> FieldDef:
    if alias and raw_name and not alias.endswith(f"({raw_name})"):
        label = f"{alias} ({raw_name})"
    else:
        label = alias or raw_name or field_id
    return FieldDef(f"ext:{field_id}", label, _custom_kind(raw_name), "custom", raw_name, alias)


def _is_task_field(field_id: str) -> bool:
    try:
        return int(field_id) >> 20 == _TASK_FIELD_BLOCK
    except ValueError:
        return False


@dataclass
class _Counts:
    null_rows: int = 0
    unread_dates: int = 0
    undefined_values: int = 0
    undefined_tasks: int = 0
    self_links: int = 0
    external_links: int = 0
    duplicate_links: int = 0


def _format_code(parent: ET.Element) -> int | None:
    """The ``DurationFormat`` beside a duration: its code, ``None`` when absent, and
    :data:`_UNREADABLE_FORMAT` when present and not a number (the value is then shown as stored)."""
    raw = _text(parent, "DurationFormat")
    if raw is None:
        return None
    try:
        return int(raw)
    except ValueError:
        return _UNREADABLE_FORMAT


def _read_task(
    element: ET.Element, definitions: dict[str, tuple[str, str]], counts: _Counts
) -> SchedTask:
    uid = _int(element, "UID", "A task")
    if uid is None:
        raise ScheduleError("A task of the file carries no Unique ID.")
    where = f"The task with Unique ID {uid}"
    first: dict[str, ET.Element] = {}
    for child in element:
        first.setdefault(child.tag, child)

    def text(tag: str) -> str | None:
        child = first.get(tag)
        if child is None or child.text is None:
            return None
        return child.text.strip() or None

    def flag(tag: str, default: bool) -> bool:
        raw = text(tag)
        return default if raw is None else raw.lower() in {"1", "true"}

    calendar_uid = _int(element, "CalendarUID", where)
    if calendar_uid is not None and calendar_uid < 0:  # -1 is "the project calendar"
        calendar_uid = None
    duration = _span_minutes(text("Duration"))
    if duration is None:
        raise ScheduleError(f"{where} carries a duration that cannot be read.")
    percent_text = text("PercentComplete")
    percent = 0.0
    if percent_text is not None:
        complete = _decimal(percent_text)
        if complete is None:
            raise ScheduleError(f"{where} carries a percent complete that is not a number.")
        if complete.is_finite():
            percent = min(100.0, max(0.0, float(complete)))

    values: list[tuple[str, str]] = []
    formats: list[tuple[str, int]] = []
    for standard in _CATALOGUE:
        stored = text(standard.element)
        if stored is not None:
            values.append((f"std:{standard.name}", stored))
    task_format = _format_code(element)
    if task_format is not None:
        formats.extend((key, task_format) for key in _TASK_FORMAT_KEYS)
    seen: set[str] = set()
    for baseline in element.findall("Baseline"):
        number = _text(baseline, "Number")
        if number is None or _BASELINE_NUMBER_RE.fullmatch(number) is None or number in seen:
            continue
        seen.add(number)
        for part, _kind in _BASELINE_PARTS:
            stored = _text(baseline, part)
            if stored is not None:
                values.append((f"bl:{number}:{part}", stored))
        baseline_format = _format_code(baseline)
        if baseline_format is not None:
            formats.append((f"bl:{number}:Duration", baseline_format))
    seen = set()
    undefined = 0
    for attribute in element.findall("ExtendedAttribute"):
        field_id = _text(attribute, "FieldID")
        stored = _text(attribute, "Value")
        if field_id is None or stored is None:
            continue
        if field_id not in definitions:
            undefined += 1
            continue
        key = f"ext:{field_id}"
        if key in seen:
            continue
        seen.add(key)
        values.append((key, stored))
        value_format = _format_code(attribute)
        if value_format is not None:
            formats.append((key, value_format))
    if undefined:
        counts.undefined_values += undefined
        counts.undefined_tasks += 1
    if any(
        stored is not None and _parse_iso(stored) is None
        for stored in (text("Start"), text("Finish"))
    ):
        counts.unread_dates += 1

    return SchedTask(
        uid=uid,
        id=_lenient_int(element, "ID"),
        name=text("Name") or f"Task {uid}",
        start=_parse_datetime(text("Start")),
        finish=_parse_datetime(text("Finish")),
        percent=percent,
        milestone=flag("Milestone", False),
        summary=flag("Summary", False) or uid == 0,
        active=flag("Active", True),
        manual=flag("Manual", False),
        calendar_uid=calendar_uid,
        duration_minutes=duration,
        outline_level=_lenient_int(element, "OutlineLevel") or 0,
        wbs=text("WBS") or "",
        values=tuple(values),
        duration_formats=tuple(formats),
    )


def _read_links(
    raw_links: list[tuple[int, ET.Element]], tasks: dict[int, SchedTask], counts: _Counts
) -> tuple[SchedLink, ...]:
    """Every ``<PredecessorLink>`` as a link, the way ``mspdi.py:877-976`` reads it: a link of a
    task to itself, to a task that is not in the file, or repeating a link (same two tasks, same
    type) is dropped and counted."""
    links: list[SchedLink] = []
    seen: set[tuple[int, int, str]] = set()
    for succ, element in raw_links:
        where = f"A link into the task with Unique ID {succ}"
        pred = _int(element, "PredecessorUID", where)
        if pred is None:
            raise ScheduleError(f"{where} names no predecessor.")
        if pred == succ:
            counts.self_links += 1
            continue
        code = _int(element, "Type", where)
        kind = _LINK_KIND.get(1 if code is None else code, "FS")
        lag_format = _int(element, "LagFormat", where)
        raw = _text(element, "LinkLag")
        tenths = Decimal(0) if raw is None else _decimal(raw)
        if tenths is None:
            raise ScheduleError(f"{where} carries a lag that is not a number.")
        if not tenths.is_finite():
            tenths = Decimal(0)
        try:
            if lag_format in _PERCENT_LAG_FORMATS:  # the product's reading: tenths of a percent
                exact_lag = tenths / 1000 * (tasks[pred].duration_minutes if pred in tasks else 0)
            else:
                exact_lag = tenths / 10
            if abs(exact_lag) > _MAX_LAG_MINUTES:
                raise ArithmeticError
            lag = int(exact_lag.to_integral_value(rounding=ROUND_HALF_UP))
        except ArithmeticError:
            raise ScheduleError(f"{where} carries a lag that cannot be read.") from None
        if pred not in tasks:
            counts.external_links += 1
            continue
        if (pred, succ, kind) in seen:
            counts.duplicate_links += 1
            continue
        seen.add((pred, succ, kind))
        exact = tenths == 0 or lag_format is None or lag_format in _WORKING_LAG_FORMATS
        links.append(SchedLink(pred, succ, kind, lag, lag_format, exact))
    return tuple(links)


def _fields(
    tasks: list[SchedTask], definitions: dict[str, tuple[str, str]]
) -> tuple[FieldDef, ...]:
    carried = {key for task in tasks for key, _ in task.values}
    out = [
        FieldDef(f"std:{standard.name}", standard.name, standard.kind, "standard", "")
        for standard in _CATALOGUE
        if f"std:{standard.name}" in carried
    ]
    for number in range(11):
        prefix = "Baseline" if number == 0 else f"Baseline{number}"
        for part, kind in _BASELINE_PARTS:
            key = f"bl:{number}:{part}"
            if key in carried:
                out.append(FieldDef(key, f"{prefix} {part}", kind, "standard", ""))
    for field_id, (raw_name, alias) in definitions.items():
        if f"ext:{field_id}" in carried or _is_task_field(field_id):
            out.append(_custom_field(field_id, raw_name, alias))
    return tuple(out)


def _plural(count: int, one: str, many: str) -> str:
    return f"{count} {one if count == 1 else many}"


def _notes(
    tasks: list[SchedTask],
    links: tuple[SchedLink, ...],
    counts: _Counts,
    *,
    calendar_defaulted: bool,
    unresolved_calendars: int,
    start_moved: tuple[dt.datetime, dt.datetime] | None,
    minutes_per_day: int,
    declared: int | None,
    status_unread: bool,
) -> tuple[str, ...]:
    notes: list[str] = []
    if counts.null_rows:
        notes.append(
            f"{_plural(counts.null_rows, 'blank row', 'blank rows')} of the file "
            f"{'was' if counts.null_rows == 1 else 'were'} skipped."
        )
    dropped = counts.external_links + counts.self_links + counts.duplicate_links
    if dropped:
        notes.append(
            f"{_plural(dropped, 'logic link was', 'logic links were')} not read: "
            f"{counts.external_links} to a task that is not in this file, "
            f"{counts.self_links} from a task to itself, "
            f"{counts.duplicate_links} repeating a link already read."
        )
    summaries = {task.uid for task in tasks if task.summary}
    on_summary = sum(1 for link in links if link.pred in summaries or link.succ in summaries)
    if on_summary:
        notes.append(
            f"{_plural(on_summary, 'logic link touches', 'logic links touch')} a summary task; "
            "driving slack does not follow a link through a summary."
        )
    inexact = sum(1 for link in links if not link.exact)
    if inexact:
        notes.append(
            f"{_plural(inexact, 'logic link carries', 'logic links carry')} a lag in a percent, "
            "an elapsed or an unrecognised format; driving slack is not shown for a path "
            "that crosses one."
        )
    undated = [task for task in tasks if task.start is None or task.finish is None]
    if undated:
        scheduled = sum(1 for task in undated if task.active and not task.summary)
        notes.append(
            f"{_plural(len(undated), 'task carries', 'tasks carry')} no stored start or finish "
            f"({scheduled} of them active and not a summary); such a task cannot be drawn, and "
            "driving slack is not shown for a path that crosses one."
        )
    if counts.unread_dates:
        notes.append(
            f"{_plural(counts.unread_dates, 'task carries', 'tasks carry')} a start or a finish "
            "that is not written as a date this program reads; it is taken as not stored."
        )
    if status_unread:
        notes.append(
            "The file's status date is not written as a date this program reads; no status "
            "date is shown."
        )
    if counts.undefined_values:
        notes.append(
            f"{_plural(counts.undefined_values, 'custom value', 'custom values')} on "
            f"{_plural(counts.undefined_tasks, 'task', 'tasks')} "
            f"{'names' if counts.undefined_values == 1 else 'name'} a field the file does "
            "not define and cannot be offered."
        )
    if calendar_defaulted:
        notes.append(
            "The file names no project calendar that can be read; working time is counted on "
            "the standard calendar (8 hours a day, Monday to Friday)."
        )
    if unresolved_calendars:
        notes.append(
            f"{_plural(unresolved_calendars, 'task names', 'tasks name')} a calendar the file "
            "does not define; the project calendar is used for them."
        )
    if start_moved is not None:
        was, now = start_moved
        notes.append(
            f"The project start's time of day was read as {now:%H:%M}, not {was:%H:%M}: a "
            "full working day would otherwise run past midnight."
        )
    if declared is not None and declared != minutes_per_day:
        notes.append(
            f"The file counts {declared} minutes to a day for durations while its project "
            f"calendar works {minutes_per_day} minutes a day; a duration is shown in days of "
            f"{declared} minutes, driving slack in days of {minutes_per_day}."
        )
    return tuple(notes)


def read_mspdi(data: bytes, source: str = "") -> Schedule:
    """Read an MSPDI document. ``source`` is a name for citations; it is recorded, never opened.

    Raises :class:`ScheduleError` for a document that cannot be read as a schedule.
    """
    data = bytes(data)
    if len(data) > MAX_SCHEDULE_BYTES:
        raise ScheduleError(
            f"The file is {len(data) / (1024 * 1024):.1f} MB; a schedule of at most "
            f"{MAX_SCHEDULE_BYTES // (1024 * 1024)} MB can be read."
        )
    root = _parse_document(data)
    if root.tag != "Project":
        raise ScheduleError(
            "The XML is not an MS Project schedule: its outermost element is not <Project>."
        )
    stored_start = _parse_datetime(_text(root, "StartDate"))
    if stored_start is None:
        raise ScheduleError("The schedule carries no usable project start date.")

    by_uid = _calendars_by_uid(root)
    project_uid = _text(root, "CalendarUID")
    project_calendar = _try_calendar(project_uid, by_uid)
    calendar_defaulted = project_calendar is None
    if project_calendar is None:
        project_calendar = SchedCalendar()
    declared = _int(root, "MinutesPerDay")
    if declared is not None and declared <= 0:
        declared = None
    project_start, moved = _anchored_start(stored_start, project_calendar)

    definitions = _field_definitions(root)
    counts = _Counts()
    tasks: list[SchedTask] = []
    by_task: dict[int, SchedTask] = {}
    raw_links: list[tuple[int, ET.Element]] = []
    container = root.find("Tasks")
    for element in [] if container is None else container.findall("Task"):
        if _text(element, "IsNull") == "1":  # a blank row, not an activity
            counts.null_rows += 1
            continue
        task = _read_task(element, definitions, counts)
        if task.uid in by_task:
            raise ScheduleError(f"Unique ID {task.uid} is carried by more than one task.")
        by_task[task.uid] = task
        tasks.append(task)
        raw_links.extend((task.uid, link) for link in element.findall("PredecessorLink"))
    links = _read_links(raw_links, by_task, counts)

    # every calendar a task is scheduled on, beside the project's own (mspdi.py:462-475)
    registry: dict[int, SchedCalendar] = {}
    needed = ([] if project_uid is None else [project_uid]) + sorted(
        {str(task.calendar_uid) for task in tasks if task.calendar_uid is not None}
    )
    for uid_text in dict.fromkeys(needed):
        built = _try_calendar(uid_text, by_uid)
        if built is None:
            continue
        if built.uid in registry:
            # the product keeps whichever of the two a set happens to yield last
            raise ScheduleError(
                f"Two calendars of the file read as calendar Unique ID {built.uid}; which one "
                "a task is scheduled on cannot be told."
            )
        registry[built.uid] = built
    unresolved = sum(
        1 for task in tasks if task.calendar_uid is not None and task.calendar_uid not in registry
    )

    status_text = _text(root, "StatusDate")
    return Schedule(
        source=source,
        title=_text(root, "Title") or "",
        project_start=project_start,
        status_date=_parse_datetime(status_text),
        minutes_per_day=project_calendar.minutes_per_day,
        calendar=project_calendar,
        calendars=tuple(registry[uid] for uid in sorted(registry)),
        tasks=tuple(tasks),
        links=links,
        fields=_fields(tasks, definitions),
        notes=_notes(
            tasks,
            links,
            counts,
            calendar_defaulted=calendar_defaulted,
            unresolved_calendars=unresolved,
            start_moved=(stored_start, project_start) if moved else None,
            minutes_per_day=project_calendar.minutes_per_day,
            declared=declared,
            status_unread=status_text is not None and _parse_iso(status_text) is None,
        ),
        declared_minutes_per_day=declared,
    )


# --- what a page asks of a schedule -------------------------------------------------------------


def _numbered(schedule: Schedule, pattern: re.Pattern[str]) -> tuple[FieldDef, ...]:
    found: list[tuple[int, int, FieldDef]] = []
    for position, field in enumerate(schedule.fields):
        match = pattern.fullmatch(field.raw) if field.group == "custom" else None
        if match is not None:
            found.append((int(match.group(1)), position, field))
    return tuple(field for _, _, field in sorted(found, key=lambda item: item[:2]))


def text_fields(schedule: Schedule) -> tuple[FieldDef, ...]:
    """The custom fields named ``Text1`` to ``Text30`` — the swimlane choices — in number order."""
    return _numbered(schedule, _TEXT_FIELD_RE)


def flag_fields(schedule: Schedule) -> tuple[FieldDef, ...]:
    """The custom fields named ``Flag1`` to ``Flag20`` — the include choices — in number order."""
    return _numbered(schedule, _FLAG_FIELD_RE)


def value(task: SchedTask, key: str) -> str:
    """The text the task stores under ``key``; ``""`` when it carries none."""
    for stored_key, stored in task.values:
        if stored_key == key:
            return stored
    return ""


def _trim(number: Decimal) -> str:
    """``number`` to at most two decimals (half up), with no trailing zero."""
    text = format(number.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP), "f")
    text = text.rstrip("0").rstrip(".")
    return "0" if text in {"-0", ""} else text


def _show_date(raw: str) -> str:
    parsed = _parse_iso(raw)
    if parsed is None:
        return raw
    if parsed.year < _MIN_REAL_YEAR:
        return ""
    return f"{parsed.month}/{parsed.day}/{parsed.year % 100:02d}"


def _show_duration(schedule: Schedule, task: SchedTask, key: str, raw: str, unit: str) -> str:
    per_day = schedule.declared_minutes_per_day or schedule.minutes_per_day
    if unit == "tenths":
        try:
            tenths = int(raw)
        except ValueError:
            return raw
        return f"{_trim(Decimal(_tenths_to_minutes(tenths)) / per_day)} d"
    minutes = _signed_span_minutes(raw)
    if minutes is None:
        return raw
    code = None if unit == "work" else dict(task.duration_formats).get(key)
    if code == _UNREADABLE_FORMAT:
        return raw
    if code in ELAPSED_FORMATS:
        return f"{_trim(Decimal(minutes) / _MINUTES_PER_CALENDAR_DAY)} ed"
    return f"{_trim(Decimal(minutes) / per_day)} d"


def _show_number(raw: str) -> str:
    number = _decimal(raw)
    if number is None or not number.is_finite():
        return raw
    if abs(number.adjusted()) > _MAX_SHOWN_EXPONENT:  # 1E+999999999 written out is a gigabyte
        return raw
    text = format(number, "f")
    if "." in text:
        text = text.rstrip("0").rstrip(".")
    return "0" if text in {"-0", ""} else text


def _show_percent(raw: str) -> str:
    number = _decimal(raw)
    if number is None or not number.is_finite():
        return raw
    return f"{_trim(min(Decimal(100), max(Decimal(0), number)))}%"


def _show_cost(raw: str) -> str:
    number = _decimal(raw)
    if number is None or not number.is_finite():
        return raw
    return format((number / 100).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP), ",f")


def _field_of(schedule: Schedule, key: str) -> tuple[str, str]:
    """``(kind, unit)`` of ``key``; ``("", "")`` when it names nothing this module shows."""
    standard = _STANDARD_BY_KEY.get(key)
    if standard is not None:
        return standard.kind, standard.unit
    match = _BASELINE_KEY_RE.fullmatch(key)
    if match is not None:
        return ("duration", "span") if match.group(2) == "Duration" else ("date", "")
    for field in schedule.fields:
        if field.key == key:
            return field.kind, "span" if field.kind == "duration" else ""
    return "", ""


def display(schedule: Schedule, task: SchedTask, key: str) -> str:
    """What a slide or a table shows for ``key``: a date as ``9/1/26``; a duration or a slack in
    working days of the file's own day (``12 d``, ``2.5 d``; an elapsed duration ``3 ed``); a
    percent as ``45%``; a cost in currency units; a flag as ``Yes`` / ``No``; a number without a
    trailing ``.0``; text as stored. ``""`` when the task carries nothing — never a zero the file
    does not hold. A value that is not what its field's kind expects is shown as stored."""
    raw = value(task, key)
    kind, unit = _field_of(schedule, key)
    if not raw or not kind:
        return ""
    if kind == "date":
        return _show_date(raw)
    if kind in {"duration", "percent", "cost", "number"}:
        try:
            if kind == "duration":
                return _show_duration(schedule, task, key, raw, unit)
            if kind == "percent":
                return _show_percent(raw)
            return _show_cost(raw) if kind == "cost" else _show_number(raw)
        except ArithmeticError:  # a number too large to round: shown as stored
            return raw
    if kind == "bool":
        return "Yes" if raw.lower() in {"1", "true"} else "No"
    if kind == "flag":
        return "Yes" if _stored_true(raw) else "No"
    if unit == "constraint":
        return _CONSTRAINT_NAMES.get(raw, raw)
    return raw


def _stored_true(raw: str) -> bool:
    """A custom flag's stored truth, as the product coerces one (``msp_field_resolver.py:266``)."""
    return raw.strip().lower() in {"1", "true", "yes"}


def _named(tasks: list[SchedTask]) -> str:
    return "; ".join(f"Unique ID {task.uid} ({task.name})" for task in tasks)


def select(schedule: Schedule, mapping: FieldMapping) -> Selection:
    """The tasks whose include flag is stored true, with their swimlane text.

    Nothing is selected until ``mapping`` names a swimlane field and a flag field this file
    defines — never "every task". A flagged summary is selected (it is drawn over its own dates);
    a flagged task that is inactive, has no stored start or finish, or has no swimlane value is
    left out and named.
    """
    by_key = {field.key: field for field in schedule.fields}
    lane = by_key.get(mapping.lane)
    include = by_key.get(mapping.include)
    if lane is None or include is None or include.kind not in {"flag", "bool"}:
        return Selection((), (), (), False)
    chosen: list[SchedTask] = []
    lanes: list[str] = []
    inactive: list[SchedTask] = []
    undated: list[SchedTask] = []
    unplaced: list[SchedTask] = []
    for task in schedule.tasks:
        stored = value(task, include.key)
        if not (
            _stored_true(stored) if include.kind == "flag" else stored.lower() in {"1", "true"}
        ):
            continue
        lane_text = display(schedule, task, lane.key)
        if not task.active:
            inactive.append(task)
        if task.start is None or task.finish is None:
            undated.append(task)
        if not lane_text:
            unplaced.append(task)
        if task.active and task.start is not None and task.finish is not None and lane_text:
            chosen.append(task)
            lanes.append(lane_text)
    left_out: list[str] = []
    for group, reason in (
        (unplaced, f"no value in the swimlane field ({lane.label})"),
        (undated, "no stored start or finish"),
        (inactive, "been made inactive in the schedule"),
    ):
        if group:
            left_out.append(
                f"{_plural(len(group), 'flagged task has', 'flagged tasks have')} {reason} "
                f"and {'is' if len(group) == 1 else 'are'} not drawn: {_named(group)}."
            )
    return Selection(tuple(chosen), tuple(lanes), tuple(left_out), True)


def guess_mapping(schedule: Schedule) -> FieldMapping:
    """A starting mapping: the one Text field whose alias says "swimlane" and the one Flag field
    whose alias says "one pager". ``""`` where no field, or more than one, says so."""

    def only(fields: tuple[FieldDef, ...], words: tuple[str, ...]) -> str:
        found = [
            field.key for field in fields if any(word in field.alias.casefold() for word in words)
        ]
        return found[0] if len(found) == 1 else ""

    return FieldMapping(
        lane=only(text_fields(schedule), ("swimlane",)),
        include=only(flag_fields(schedule), ("one pager", "one-pager", "onepager")),
    )
