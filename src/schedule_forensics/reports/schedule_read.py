"""A schedule read from MS Project's XML (MSPDI) with nothing but the standard library.

LODESTAR is one file that runs on Python 3.10 with no third-party package, so it cannot carry the
product's importer (:mod:`schedule_forensics.importers.mspdi` needs pydantic and Python 3.11).
This module reads the same document the same way, for the part a One-Pager needs: the tasks, the
logic links, the calendars and every field a task carries — and, since LODESTAR 2.5, one thing the
product does not read at all: where a task's recorded work STOPS (its worked segments, the last
section below). A native ``.mpp`` reaches it as the MSPDI the vendored converter writes; an
``.xml`` reaches it directly.

**Held to the product, not to its own reading.** ``tests/reports/test_schedule_read.py`` reads
every tracked MSPDI fixture through this module and through ``parse_mspdi`` and requires the two to
agree task for task, link for link and calendar field for calendar field. Where this module reads
something the product does not (the row number, the baselines numbered 1 to 10, a custom field
with no value) the value is the file's own text, never a derived one — save ONE reading, named:
a task's worked segments are DERIVED — from the work blocks of every booking of the task, the
unassigned booking's among them, which the product never reads (it reads a resourced booking's,
for its own purposes) — and are held to MPXJ and to MS Project's own screen instead
(``tests/reports/test_schedule_splits.py``).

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
  span is clock time, 1,440 minutes to the day (``importers/mspdi.py:78-80``);
* ``TotalSlack`` / ``FreeSlack`` are tenths of a minute, read to the minute by rounding half to
  even (``mspdi.py:403-425``); ``LinkLag`` is tenths of a minute, read to the minute by rounding
  half up, sign kept (``mspdi.py:1007-1010``);
* ``MinutesPerDay`` is the file's own length of a day for showing a duration in days
  (``mspdi.py:170-184``); the project CALENDAR's dominant day is a second number, the one driving
  slack is counted in (``mspdi.py:650``). They are equal in every tracked fixture that sets one,
  and a note says so when a file makes them differ;
* a cost is stored in hundredths of the currency unit (``mspdi.py:389-400``); the vendored
  converter writes a custom Cost value the same way (its ``printCustomFieldCurrency`` multiplies by
  100);
* a calendar is the product's single-pattern model: the weekday pattern of the first calendar in
  the base chain that declares one, the dominant day length (ties to the longer), its intraday
  blocks when there is more than one, and the exceptions of the whole chain (``mspdi.py:549-699``).
  Alternate work weeks, the working times of an exception and a recurring exception are not read
  there and are not read here — into that calendar, which every number but a task's worked
  segments is built on (the stoppage rule reads more of a calendar, the last section below).

**What is refused, by name: every file the product refuses** (G14 — LODESTAR reads exactly the
files POLARIS² reads — save where this module refuses MORE, below). The bytes are read as UTF-8,
a leading mark dropped, the parser then told the text is UTF-8 (``importers/mspdi.py:138``,
``web/app.py:8046``); where the product replaces a byte that is not UTF-8 and passes over a
declared encoding, this module refuses the file (E-08-F2, below). Refused: a file
over :data:`MAX_SCHEDULE_BYTES`; one that begins with a UTF-16 or UTF-32 byte-order mark; text
that is not well-formed XML; the words of a document type or entity declaration anywhere in the
text; a root that is not ``<Project>``; no usable project start; a project calendar whose day
cannot be placed inside a day; a task with no Unique ID, or two tasks sharing one. And a value
that is not what its field holds in ANY field the product reads, whether or not a number here is
built on it: the file's minutes per day and week and days per month; a task's duration,
remaining duration, work and actual work, percent and physical percent complete, cost and actual
cost, total slack, constraint and task type, duration format, leveling delay and calendar; the
cost, duration and work of the baseline the product reads as a task's primary (the first numbered
0, else the first) — a blank row's too, where the product looks at it; a link's predecessor,
type, lag and lag format; a resource's Unique ID, type, units, rates and calendar, its units or
the rate in force below zero, two resources sharing a Unique ID; an assignment's task and
resource, work, remaining work, units, leveling delay, time-phased values, baseline cost and
actual cost (``mspdi.py:760-1408``; ``model/resource.py``, ``model/schedule.py``). Where the
product passes a field over (a blank summary row, a baseline that is not the primary, an
unnamed resource, a rate table other than A, an assignment of no resource, a block it skips), so
does every refusal of this module. (An assignment of no resource IS read, for one thing only and
leniently: its work blocks, for a task's worked segments — the last section below; nothing read
there refuses the file.) The sentence names the field and quotes nothing of the file.

**Where this module refuses MORE than the product** — the safe direction, each said in its
sentence. G14's three: two calendars that read as the same calendar Unique ID (the product's
registry keeps whichever a set yields last, so there is nothing to equal); a lag of more than a
billion minutes; a calendar exception, on a calendar the schedule uses, dated in a form this
module does not read (Python 3.11's parser, the product's, reads more forms than are spelled out
here). And two more: a project start dated in a form only the product's parser reads; and a
value whose reading turns on a date this module does not read but the product's parser may (a
text that begins as a date does): a resource's rate below zero in any row of its table when a
row's start or the status date is such a text, an unreadable value in a booking's time-phased
block dated by one. (A third stood here until ADR-0550: a document type declaration in a UTF-16
file without a byte-order mark, which the product read, its entities expanded. The product now
refuses it too — the XML guard below.) And since LODESTAR 2.5 (E-08-F2, lead rulings R-89 and
R-177) two that overrule G14 for exactly these files: bytes that are not UTF-8 text, which the
product reads with each such byte REPLACED (a garbled name drawn on the slide), are refused
(:data:`NOT_UTF8_REFUSED`); and an XML declaration naming an encoding other than UTF-8 (compared
without regard to case; ``UTF8`` names none), which the product passes over, is refused
(:data:`OTHER_ENCODING_REFUSED`) — even over bytes that are all ASCII and would read right. The
product's own twin of this refusal (pull request 748, ADR-0558) is not merged: named, not
touched.
Nothing is defaulted in silence: what the reader did that an operator should know is in
:attr:`Schedule.notes`, as sentences with counts and none of the file's content.

**A deviation from the product: the calendars built.** :attr:`Schedule.calendars` holds the
project calendar and every calendar a task names — the calendars the product's
``parse_calendar_registry`` builds first (``mspdi.py:515-528``). The product's registry also holds
the calendar of each WORK resource assigned to a task wherever its pattern is not the project
calendar's (``mspdi.py:529-545``); none of those is built here. No number here depends on one:
the engine measures a link on its successor TASK's calendar (``engine/driving_slack.py:297-299``),
and a resource's calendar never enters that look-up.

**Why the XML guard is the product's keyword test AND a parser hook.** The product refuses a
document whose decoded text contains a declaration keyword, and so does this module, first. That
test is a substring test, and a UTF-16 document with no byte-order mark passes it while expat
still reads the declaration (the NUL bytes between its letters hide the keyword). So the
refusal is also expat's own document-type callback: it fires after the parser has decoded the
document, whatever the encoding, and stops the parse before an entity is declared — so there is
nothing left to expand. Since ADR-0550 the product refuses with the same pair, in the same order
(``importers/mspdi.py:307-317``): the callback is no longer this module refusing more than the
product, it is G14 itself — remove it and a file the product refuses is read here.

**A deviation from the product: where a task's work stops** (LODESTAR 2.5; lead rulings R-80,
R-83, R-85). :attr:`SchedTask.segments` holds a task's worked segments when its recorded work
stops for a working day or more. They are read from the Type 1 (remaining) and Type 2 (actual)
time-phased blocks of EVERY booking of the task, MS Project's unassigned booking (``ResourceUID``
-65535) included. The product's importer reads the Type 1 / Type 2 blocks of a booking that HAS
a resource (``importers/mspdi.py``, ``_timephased_pieces``, for its own work pieces) but never the
unassigned booking's: it skips an assignment of no resource before reading anything in it (its
``resource_uid < 0`` skip),
and so does :func:`_refuse_unread_assignments` here — the open product finding A0923-CPM-002
(``tests/audit/test_audit_20260923_cpm.py``, a strict xfail) records that the skip drops an
unresourced task's split. This module reads the unassigned booking all the same because it is
often the ONLY record of where such a task's work stopped: the reference schedule's four split
bars carry their only booking there. So these values are derived, not the file's text; they are
held to MPXJ (``getWorkSplits`` on the ``.mpp``, every gap merged in which MPXJ's own calendar
finds no day ALL of whose working time lies inside the gap) and to MS Project's own screen, not
to the product; and reading them refuses NOTHING and raises nothing — G14 stands as written
above (a calendar whose dates the reading's arithmetic cannot step past is not allowed, below:
lead ruling R-121).

The rule (the "stoppage rule", DESIGN-v2 §3): a block is WORKED when its ``Value`` is a span of
more than zero minutes; one with no ``Value`` or a zero one is a hole, which neither opens nor
closes a segment. The worked blocks of every booking of the task, sorted by start then finish,
are walked: each joins the open segment when it starts at or before that segment's end, or when
the pause between them holds no WHOLE working day of the task's own calendar — no day ALL of
whose working time lies inside the pause's instants (lead ruling R-83 L1's words, as R-99 reads
them); else it opens a new segment. A day the pause covers from midnight to midnight is judged by
whether it is a working day — the product's ``Calendar.is_worked`` model, on the day sets of the
calendar's RECORD (:func:`_judging_calendar`; the calendar the task's own, the project's where it
names none, or one the file does not hold; the record below). A day it covers only part of (the
day it begins on, the day it ends on) is judged by that day's working HOURS, read from the same
RECORD (:class:`_DayHours`: the week's working times, a working exception's own), so a pause from
08:00 to 17:00 of a day worked 08:00-17:00 is a stop. One segment, or none,
is ``()``, and nothing about the task changes. A summary or a milestone gets none. What reads
them: LODESTAR's slide draws such a bar in its pieces with a dotted line over each stop, and
shades its finished part on the pieces (LODESTAR 2.9; from 2.5 to 2.8.1 it drew no stop and left
the shading off a bar whose work stopped before its done point). A task with a block that cannot
be read, a block that ends before it starts, work outside its own start and finish by more than
a minute, a pause that turns on a day whose working hours cannot be read (R-99 (iii): never a
guess), or a pause on a calendar of a shape this module does not read (R-111, R-114, below) has
its segments WITHHELD — ``()``, with :attr:`SchedTask.segments_withheld` naming which
(:data:`SEGMENTS_WITHHELD`), so a withheld task is never taken for one with no stop — and
:attr:`Schedule.notes` counts such tasks, naming none.

A pause is judged only on a calendar of an ALLOWED shape (lead ruling R-114, which replaced
the lists of mis-read shapes of R-109 and R-111 — each re-verify had found the next — by a list of
what IS read exactly), and only on the one READING of it the check makes (lead ruling R-117: a
re-verify found the check and the reading walking the same XML two ways). Each calendar a pause
consults is PARSED ONCE into a record (:class:`_ReadCalendar`, :func:`_read_calendar`) — its
direct children only, never a recursive walk; every date, time, whole number and 0 / 1 flag in its
exact form, NOTHING stripped (MPXJ drops a padded date or time); a free-text ``Name`` or ``GUID``
a leaf whose text is never read; a period's two datetimes in order AS DATETIMES — and the pause is
judged on that record alone: its day sets, its hours, its recurrences. The file's calendars as a
whole must be allowed: one ``<Calendars>``, holding ``<Calendar>`` only, each with one UID, no two
alike; the project's ``<CalendarUID>`` stated once and naming one of them. A UID is read as MPXJ
reads it as itself — an INTEGER (``07`` is calendar 7) from 0 to 2**31 - 1 written as digits
alone (MPXJ wraps a larger one: 4294967303 is calendar 7 there); a task's ``<CalendarUID>``,
written once, may also be -1, MS Project's "the project's", and nothing else below 0. And the
calendar the judgement consults — the task's own where the file holds it, else the project's, as
MPXJ falls back to it — must be the one this module builds for the task from that very calendar
(not the project's, nor the default, in its place), not derived (a ``BaseCalendarUID`` other than
-1: MPXJ takes a weekday the calendar does not list from its base, this module the whole week from
one calendar), with a week of the seven days once each,
and nothing in it but the elements of the closed lists beside :func:`_read_calendar`, each at
most once (MPXJ keeps the LAST of a repeated element, this module the first), each in the one
form read exactly: a working day states its working times and a day off none (MPXJ makes an
exception a working day by its times, never by its ``DayWorking``); a range read as days no
longer than the cap; an exception's pattern elements exactly those its type reads, and a
recurrence read exactly (one day its pattern falls on), IGNORED (below) or left unread (R-109,
below); a DayType-0 day only where the calendar's exceptions give that day alike (MPXJ reads
only the exceptions where there are any); no date covered by two DIFFERENT entries, DayType-0
days and exceptions alike — two ranges with different first or last days, or one range read
differently (lead ruling R-124, correcting R-123 and widening R-121's unlike readings: MPXJ finds
a date's exception by a binary search that two different ranges over one date break, so its
reading turns on their ORDER and NESTING; :func:`_one_entry_a_date`), an exact duplicate, and a
recurrence's one-day occurrence equal to a one-day exception, allowed; and no date so near the
last a date can name that the reading's
arithmetic cannot step past it (R-121: such a calendar once made the reader RAISE for the whole
file). Any other shape, of any kind: the task is withheld where its work pauses. A file that
holds no calendar at all keeps MS Project's default week (Monday to Friday, 8 hours), as before:
a day a pause covers whole is judged on it, and a day it covers in part withholds the task — the
default's hours are not in the file. A task with one run of work is judged as ever, whatever its
calendar.

A NAMED LIMIT, and which way it errs (lead ruling R-102). A recurring exception whose
``Occurrences`` are more than one and not its period's days is not read (above): a holiday that
RECURS ("every Wednesday", "every 25 December") is then counted here as a working day — and
allowed, for the direction it errs in. An unread NON-working recurrence can only make this module
find a stop the file would not have; it can never hide one: the file works such a day NO hours,
this module the week's, so a pause over it may be called a stop the file would not call one (the
bar is then left unshaded: no false "work done" is drawn), never the reverse. Such a holiday
withholds nothing. That holds for a recurrence this module IGNORES, never for one it would
MIS-read: a recurrence taken as a range of dates removes days the file works and could hide a
stop, so its calendar is not allowed (R-111, R-114).
Time an unread WORKING recurrence ADDS is the other way round: judged as if absent it could HIDE
a stop (a working day inside the pause that this module does not see). So where a pause shows no
stop and such a recurrence's period covers ANY of its dates — the two it begins and ends on, or
any date strictly between — the pause is not judged: the task is withheld (lead ruling R-109;
R-99 (iii): never a guess).
"""

from __future__ import annotations

import dataclasses
import datetime as dt
import re
import xml.etree.ElementTree as ET  # nosec B405  # builds the tree only; _parse_document parses
from bisect import bisect_left, bisect_right
from dataclasses import dataclass, replace
from decimal import ROUND_HALF_EVEN, ROUND_HALF_UP, Decimal
from xml.parsers import expat

#: The largest document read. The 2,126-task reference schedule converts to 23.8 MB, so this is
#: about 5,700 tasks at that density; checked before a byte is parsed.
MAX_SCHEDULE_BYTES = 64 * 1024 * 1024
#: The most task rows a schedule may hold — every ``<Task>`` of the project's task table, a blank
#: row too (LODESTAR 2.5, CONTRACT G31: an extra refusal, G14's safe direction). Counted AS THE
#: ELEMENTS ARRIVE in :func:`_parse_document`, so a file past it is refused before the rest of
#: its tree is built. Measured (stage B10): 200,000 dated, linked tasks (39 MB) read in about 10 s
#: and hold about 260 MB each once read; more than twice what 64 MB holds at the densest tracked
#: file's tasks per byte (85,950), and every tracked file holds under a tenth of it (the largest:
#: 2,126).
MAX_SCHEDULE_TASKS = 200_000
#: The most XML elements a document may hold, counted the same way — a ``<Project>`` of tiny
#: elements that are no tasks escapes a task cap (64 MB of ``<a/>`` is 16.8 million elements,
#: read as no tasks at about +1.4 GB). About 2.2 times what 64 MB holds at the densest tracked
#: file's elements per byte (2,259,407), and every tracked file holds under a tenth of it (the
#: largest: 484,889).
MAX_SCHEDULE_ELEMENTS = 5_000_000

_MIN_REAL_YEAR = 1985
_DEFAULT_MINUTES_PER_DAY = 480
_MINUTES_PER_CALENDAR_DAY = 1440
_MAX_EXCEPTION_RANGE_DAYS = 366
_TASK_FIELD_BLOCK = 0x0B4  # FieldID >> 20 of a task custom field (0x0C4 is a resource's)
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
#: The byte-order marks of UTF-16 (either order) and of UTF-32 (either order: the little-endian
#: one begins with UTF-16's). The product decodes every file as UTF-8, where each of these is no
#: character a document may begin with, and refuses it.
_WIDE_MARKS = (b"\xff\xfe", b"\xfe\xff", b"\x00\x00\xfe\xff")
#: The product's keyword test (``mspdi.py:307``): either word anywhere in the decoded text.
_DECLARATION_WORDS = ("<!DOCTYPE", "<!ENTITY")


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
    ``duration_formats`` the ``DurationFormat`` beside each duration value that has one, as
    stored — :func:`display` reads it as a code, and shows the value as stored when it is none.

    ``segments`` (LODESTAR 2.5): the task's worked segments, two or more ``(start, end)``
    instants in order, when its recorded work stops for a whole working day or more (some day's
    working time lies wholly inside a pause between two of them); ``()`` otherwise
    (one run of work, none recorded, a summary, a milestone — or withheld). ``segments_withheld``:
    ``""`` when the rule judged the task, else which of :data:`SEGMENTS_WITHHELD` kept its
    segments from being read (they are then ``()``). Both DERIVED, by the stoppage rule of the
    module docstring; nothing else about a task depends on them."""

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
    duration_formats: tuple[tuple[str, str], ...] = ()
    segments: tuple[tuple[dt.datetime, dt.datetime], ...] = ()
    segments_withheld: str = ""
    #: LODESTAR 2.7: the task's ``<LevelingDelay>`` as the file stores it — tenths of a minute,
    #: ``0`` when it stores none — and its ``<LevelingDelayFormat>`` code (``None`` when absent or
    #: not a whole number; 8 is elapsed days). Read for ONE use: the "leveling delay" reason a
    #: slipped task's driving predecessors give (:mod:`.schedule_push`). Never a field: not in
    #: :attr:`values`, never offered, never shown as a number (premise P13: as a field it would be
    #: offered on 16 of 29 files and an elapsed delay shown in working days).
    leveling_delay: int = 0
    leveling_delay_format: int | None = None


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
    slack is counted in); ``declared_minutes_per_day`` the file's own ``MinutesPerDay``.
    ``converted_by`` is set only for a native ``.mpp``, by LODESTAR's intake: ``(the converter's
    folder, its class file's SHA-256)`` — what the studio PAGE says read the file (lane CONV,
    R-139 D3). Page-only: it takes no part in a comparison or a repr, and nothing that writes
    an export, a record or a document's notes reads it (a path can hold the account's name)."""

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
    converted_by: tuple[str, str] | None = dataclasses.field(
        default=None, compare=False, repr=False
    )


#: The most extra fields a mapping carries (CONTRACT G7; the operator kept six for LODESTAR 2.7): a
#: mapping with more is refused. Since 2.7 (build 2, item 10) each is a column of the Excel
#: export, the DATA drawer and the record, and never on a slide, the PowerPoint or the PDF.
MAX_EXTRAS = 6

#: Why :func:`select` leaves a flagged task out, in the order it lists them: no value in the
#: swimlane field, no stored start or finish, inactive, no name, a finish before its start — and
#: the project summary task, Unique ID 0 (CONTRACT G51, the operator's ruling 13), never drawn.
LEFT_OUT_REASONS = ("lane", "undated", "inactive", "nameless", "reversed", "project")


@dataclass(frozen=True)
class FieldMapping:
    """Which field is the swimlane, which selects the tasks to draw, which are shown beside —
    at most :data:`MAX_EXTRAS` of those: a seventh is refused here, where the mapping is built,
    by a sentence that says so."""

    lane: str = ""
    include: str = ""
    extras: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        if len(self.extras) > MAX_EXTRAS:
            raise ValueError(
                f"At most {MAX_EXTRAS} Excel columns can be added at once; "
                f"{len(self.extras)} were chosen."
            )


@dataclass(frozen=True)
class Selection:
    """The tasks a mapping selects, in file order, each with its swimlane text; and each flagged
    task it leaves out, as ``(Unique ID, name, reason)`` — the name as the file stores it (``""``
    when it stores none), the reason one of :data:`LEFT_OUT_REASONS` — once per reason that
    applies to it, so a task left out for two reasons is named under both.

    The project summary task, Unique ID 0, is listed with ``""`` for its name under every reason,
    whatever the file names it: MPXJ, the converter, often names it after the schedule's Title,
    which enters no document, record, sentence or export (G35, ruling 13), and a file written
    another way need not. The rule that finds the task reads its Unique ID, never its name."""

    tasks: tuple[SchedTask, ...]
    lanes: tuple[str, ...]
    left_out: tuple[tuple[int, str, str], ...]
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
#: MS Project's constraint names by ``ConstraintType`` code (the codes of ``mspdi.py:83-92``).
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


def _exact_span(value: str | None) -> Decimal | None:
    """An ISO-8601 span in minutes, unrounded (``iso_duration_to_exact_minutes``): ``0`` when
    absent or empty, ``None`` when it is not a span the product reads. The arithmetic is the
    product's, in the same decimal context, and may raise ``ArithmeticError`` where its does."""
    if value is None or not value.strip():
        return Decimal(0)
    match = _ISO_DURATION_RE.match(value.strip())
    if match is None:
        return None
    return (
        Decimal(match["days"] or 0) * _MINUTES_PER_CALENDAR_DAY
        + Decimal(match["hours"] or 0) * 60
        + Decimal(match["minutes"] or 0)
        + Decimal(match["seconds"] or 0) / 60
    )


def _span_minutes(value: str | None) -> int | None:
    """An ISO-8601 span in whole minutes (half up), ``0`` when absent or empty, ``None`` when
    it is not a span the product reads — or one it cannot round (``iso_duration_to_minutes``)."""
    try:
        total = _exact_span(value)
        if total is None:
            return None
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
    product's ``round(raw / 10)`` performs (``mspdi.py:425``)."""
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


_DECLARATION_REFUSED = (
    "The file carries a document type or entity declaration, which an MS Project "
    "schedule never needs; it was not read."
)


def _refuse_declaration(*_args: object) -> None:
    raise ScheduleError(_DECLARATION_REFUSED)


#: E-08-F2 (lead rulings R-89, R-177): the file's text is UTF-8 or it is not read — never read by
#: its declaration, never drawn with a replaced letter. Default words, the operator's to change;
#: fixed words: nothing of the file is in them (LAW 1).
NOT_UTF8_REFUSED = (
    "The file's bytes are not UTF-8 text, so its letters cannot be read as written; an MS "
    "Project XML file is read as UTF-8 only. Save it as XML again from MS Project, which "
    "writes UTF-8."
)
OTHER_ENCODING_REFUSED = (
    "The file declares a text encoding other than UTF-8; an MS Project XML file is read as "
    "UTF-8 only. Save it as XML again from MS Project, which writes UTF-8."
)


def _refuse_other_encoding(_version: str, encoding: str | None, _standalone: int) -> None:
    """expat's own reading of the XML declaration: an ``encoding`` other than UTF-8 (compared
    as XML 1.0 compares encoding names: without regard to case) refuses the file — even over
    bytes that are all ASCII (R-177, Q1), and ``UTF8`` too, which names no encoding (Q2).
    ``None`` — a declaration naming no encoding — is UTF-8 by XML 1.0 section 4.3.3."""
    if encoding is not None and encoding.upper() != "UTF-8":
        raise ScheduleError(OTHER_ENCODING_REFUSED)


class _Census:
    """The parse's element handlers: each element counted as expat reports its START, then handed
    to the tree builder — so a document past :data:`MAX_SCHEDULE_ELEMENTS` elements, or past
    :data:`MAX_SCHEDULE_TASKS` rows in the project's task table (the ``<Task>`` children of the
    root's first ``<Tasks>``: what :func:`read_mspdi` walks), is refused before the element past
    the cap is built, and nothing after it is parsed (CONTRACT G31). The sentences name the count
    allowed, never the file's."""

    def __init__(self, builder: ET.TreeBuilder) -> None:
        self._start = builder.start
        self._end = builder.end
        self._elements = 0
        self._tasks = 0
        self._depth = 0
        self._in_tasks = False
        self._seen_tasks = False

    def start(self, tag: str, attrs: dict[str, str]) -> None:
        self._elements += 1
        if self._elements > MAX_SCHEDULE_ELEMENTS:
            raise ScheduleError(
                f"The file holds more than {MAX_SCHEDULE_ELEMENTS:,} XML elements, the most a "
                "schedule may have; it was not read."
            )
        depth = self._depth
        if depth == 2:
            if self._in_tasks and (tag == "Task" or tag.endswith("}Task")):
                self._tasks += 1
                if self._tasks > MAX_SCHEDULE_TASKS:
                    raise ScheduleError(
                        f"The file holds more than {MAX_SCHEDULE_TASKS:,} tasks, the most a "
                        "schedule may have; it was not read."
                    )
        elif depth == 1:
            # the root's FIRST <Tasks> is the table read_mspdi walks (``root.find("Tasks")``)
            self._in_tasks = not self._seen_tasks and (tag == "Tasks" or tag.endswith("}Tasks"))
            self._seen_tasks = self._seen_tasks or self._in_tasks
        self._depth = depth + 1
        self._start(tag, attrs)

    def end(self, tag: str) -> None:
        self._depth -= 1
        self._end(tag)


def _parse_document(data: bytes) -> ET.Element:
    """The document as an element tree with every namespace dropped from its tags.

    The text is the bytes decoded as UTF-8 with a leading mark dropped — STRICTLY: a byte that is
    not UTF-8 refuses the file (:data:`NOT_UTF8_REFUSED`), where the product replaces it — then
    handed to expat as text, which tells it the text is UTF-8; an XML declaration naming another
    encoding refuses the file (:func:`_refuse_other_encoding`, expat's own reading of the
    declaration), where the product passes over it (E-08-F2). A file that passes both is
    well-formed here exactly when it is well-formed in the product. expat parses and the C
    ``TreeBuilder`` builds, so the document-type hook below is expat's own and no parser that
    lacks it is ever given the text. A hook that raises stops expat at once — which is how the
    task and element caps refuse a document as its elements ARRIVE (:class:`_Census`), before the
    rest of its tree is built.
    """
    if not data:
        raise ScheduleError("The file is empty.")
    if data.startswith(_OLE2_MAGIC):
        raise ScheduleError(
            "This is a native MS Project file (.mpp), not its XML form; it has to be "
            "converted before it can be read."
        )
    if data.startswith(_WIDE_MARKS):
        raise ScheduleError(
            "The file begins with a UTF-16 or UTF-32 byte-order mark; an MS Project XML file is "
            "read as UTF-8, so save it as UTF-8."
        )
    try:
        text = data.decode("utf-8-sig")  # strict: a byte that is not UTF-8 is never replaced
    except UnicodeDecodeError:
        raise ScheduleError(NOT_UTF8_REFUSED) from None
    if any(word in text for word in _DECLARATION_WORDS):
        raise ScheduleError(_DECLARATION_REFUSED)
    builder = ET.TreeBuilder()
    parser = expat.ParserCreate(None, "}")
    parser.buffer_text = True
    # every declaration lives inside a document type, whose START this fires on
    parser.StartDoctypeDeclHandler = _refuse_declaration
    # the XML declaration, as expat reads it, fires before the first element (E-08-F2)
    parser.XmlDeclHandler = _refuse_other_encoding
    census = _Census(builder)
    parser.StartElementHandler = census.start
    parser.EndElementHandler = census.end
    parser.CharacterDataHandler = builder.data
    try:
        parser.Parse(text, True)  # text, not bytes: expat is told it is UTF-8
        root = builder.close()
    except ScheduleError:
        raise
    except expat.ExpatError as exc:
        raise ScheduleError(
            f"The file is not well-formed XML ({expat.ErrorString(exc.code)}, "
            f"line {exc.lineno}, column {exc.offset})."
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


# --- calendars (importers/mspdi.py:485-699) --------------------------------------------------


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
    never lets one calendar sink a file (``mspdi.py:447-451, 522-475``). An exception date in a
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
    place and takes its last definition (``mspdi.py:705-718``)."""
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


def _format_code(parent: ET.Element) -> str | None:
    """The ``DurationFormat`` beside a duration, as stored; ``None`` when absent. Kept as text:
    every whole number is a code the file may store, so none can stand for "unreadable"."""
    return _text(parent, "DurationFormat")


# --- what the product refuses that no number here is built on (G14) --------------------------

#: A task's fields the product reads as a whole number (``mspdi.py:774, 804, 838, 841``), beside
#: the Unique ID, the calendar and the stored slack, which are read on their own.
_TASK_WHOLE_NUMBERS = ("ConstraintType", "DurationFormat", "Type", "LevelingDelay")
#: A task's fields the product reads as an ISO-8601 span (``mspdi.py:806, 832-780``).
_TASK_SPANS = ("RemainingDuration", "Work", "ActualWork")
#: A task's fields the product reads as a number (``mspdi.py:818-830``).
_TASK_NUMBERS = ("PhysicalPercentComplete", "Cost", "ActualCost")


def _article(tag: str) -> str:
    return "an" if tag[0] in "AEIO" else "a"


def _not_a_span(raw: str | None) -> bool:
    """True where the product's ``iso_duration_to_minutes`` raises on ``raw``: not its span, or
    one too long to round to a minute (``_common.py:121-152``)."""
    return raw is not None and _span_minutes(raw) is None


def _not_a_number(raw: str | None) -> bool:
    """True where the product's ``parse_float`` raises on ``raw`` (``_common.py:182-196``)."""
    return raw is not None and _decimal(raw) is None


def _float_of(raw: str | None) -> float | None:
    """The product's ``parse_float`` of a readable ``raw``: ``None`` when absent or not finite."""
    number = None if raw is None else _decimal(raw)
    return float(number) if number is not None and number.is_finite() else None


def _tenths_as_float(tenths: int) -> float | None:
    """``tenths / 10``, the quotient the product rounds a stored slack or a booking's leveling
    delay from (``mspdi.py:425, 1311``); ``None`` where it is too large for a float and the
    product's arithmetic raises."""
    try:
        return tenths / 10
    except OverflowError:
        return None


#: How every text Python 3.11+'s ``fromisoformat`` — the product's parser — reads as a date
#: BEGINS: a four-digit year, then a calendar date (``-MM-DD`` or ``MMDD``) or a week (``-Www`` or
#: ``Www``). What follows it is not looked at: that parser takes a time in more shapes than a
#: pattern here could hold (``08:00:000Z``, ``08:00:00/Z``). A NECESSARY condition, not a parser —
#: measured against ``fromisoformat`` on 3.11, 3.12 and 3.13 (``tests/reports/
#: test_schedule_read.py``): a text that does not begin so is no date to the product.
_PRODUCT_DATE_START = re.compile(r"(\d{4})(?:-(\d{2})-(\d{2})|(\d{2})(\d{2})|-?W\d{2})", re.ASCII)


def _may_be_a_date_to_the_product(text: str) -> bool:
    """False where the product's ``parse_datetime`` certainly reads no date from ``text`` of 1985
    or later: it does not begin as such a date does, its year is before 1985, or its calendar day
    does not exist. True leaves it open."""
    match = _PRODUCT_DATE_START.match(text.strip())
    if match is None or int(match.group(1)) < _MIN_REAL_YEAR:
        return False
    month, day = match.group(2) or match.group(4), match.group(3) or match.group(5)
    if month is not None and day is not None:  # a calendar date, not a week
        try:
            dt.date(int(match.group(1)), int(month), int(day))
        except ValueError:
            return False
    return True


def _products_date(raw: str | None) -> tuple[bool, dt.datetime | None]:
    """The product's ``parse_datetime`` of ``raw`` where this module can tell it — ``(True, the
    date or None)`` — and ``(False, None)`` for a form only the product's parser may read."""
    if raw is None:
        return True, None
    parsed = _parse_iso(raw)
    if parsed is None:
        return not _may_be_a_date_to_the_product(raw), None
    return True, None if parsed.year < _MIN_REAL_YEAR else parsed


def _refuse_unread_number(raw: str | None, tag: str, where: str) -> None:
    if _not_a_number(raw):
        raise ScheduleError(f"{where} carries {_article(tag)} <{tag}> that is not a number.")


def _refuse_unread_span(raw: str | None, tag: str, where: str) -> None:
    if _not_a_span(raw):
        raise ScheduleError(f"{where} carries {_article(tag)} <{tag}> that cannot be read.")


def _refuse_below_zero(raw: str | None, tag: str, where: str) -> None:
    """The product reads ``raw`` and then holds it at zero or more (``model/resource.py``)."""
    _refuse_unread_number(raw, tag, where)
    value = _float_of(raw)
    if value is not None and value < 0:
        raise ScheduleError(f"{where} carries {_article(tag)} <{tag}> below zero.")


def _primary_baseline(element: ET.Element) -> ET.Element | None:
    """The block the product reads as the task's baseline: the first numbered ``0``, else the
    first of all (``mspdi.py:873-902``)."""
    blocks = element.findall("Baseline")
    for block in blocks:
        if _text(block, "Number") == "0":
            return block
    return blocks[0] if blocks else None


def _refuse_unread_baseline(element: ET.Element, where: str) -> None:
    block = _primary_baseline(element)
    if block is None:
        return
    if _not_a_number(_text(block, "Cost")):
        raise ScheduleError(f"{where} carries a baseline <Cost> that is not a number.")
    for tag in ("Duration", "Work"):
        if _not_a_span(_text(block, tag)):
            raise ScheduleError(f"{where} carries a baseline <{tag}> that cannot be read.")


def _refuse_unread_blank_row(element: ET.Element) -> None:
    """A blank row is no task, but the product reads its Unique ID and its baseline as it looks
    for the project's baseline finish — and refuses the file there (``mspdi.py:905-924``)."""
    where = "A blank row of the file"
    if _bool(element, "Summary", False) or _int(element, "UID", where) == 0:
        return
    if _bool(element, "Active", True):
        _refuse_unread_baseline(element, where)


def _value_in_effect(rows: list[tuple[dt.datetime | None, float]], when: dt.datetime) -> float:
    """The product's rate in force at ``when`` (``model/resource.py::value_in_effect`` over the
    rows sorted as ``mspdi.py:1124`` sorts them): the latest row begun, else the earliest."""
    ordered = sorted(rows, key=lambda row: (row[0] is not None, row[0] or dt.datetime.min))
    begun = [row for row in ordered if row[0] is None or row[0] <= when]
    if begun:
        return max(begun, key=lambda row: row[0] or dt.datetime.min)[1]
    return min(ordered, key=lambda row: row[0] or dt.datetime.min)[1]


def _refuse_unread_rate(
    element: ET.Element, tag: str, when: dt.datetime | None, where: str
) -> None:
    """Cost-rate table A's ``tag`` as the product reads it (``mspdi.py:1107-1125``): every row's
    rate read, the one in force at ``when`` held at zero or more; with no row, the resource's own
    element. Where the instant or a row's start is in a form only the product's parser reads,
    which row is in force cannot be told, and a row below zero refuses."""
    table = element.find("Rates")
    rows: list[tuple[bool, dt.datetime | None, float]] = []
    for row in [] if table is None else table.findall("Rate"):
        if (_text(row, "RateTable") or "0").strip() != "0":
            continue
        raw = _text(row, tag)
        _refuse_unread_number(raw, tag, where)
        value = _float_of(raw)
        if value is not None:
            known, since = _products_date(_text(row, "RatesFrom"))
            rows.append((known, since, value))
    if not rows:
        _refuse_below_zero(_text(element, tag), tag, where)
        return
    if when is None or not all(known for known, _, _ in rows):
        in_force = [value for _, _, value in rows]
    else:
        in_force = [_value_in_effect([(since, value) for _, since, value in rows], when)]
    if any(value < 0 for value in in_force):
        raise ScheduleError(f"{where} carries {_article(tag)} <{tag}> below zero.")


def _refuse_unread_resources(root: ET.Element, when: dt.datetime | None) -> None:
    """Every resource as the product reads it (``mspdi.py:1035-1104``, ``model/resource.py``,
    ``model/schedule.py``); none of it feeds a number here. ``when`` is the instant the product
    resolves a rate table at, ``None`` where the status date is in a form only its parser reads."""
    container = root.find("Resources")
    seen: set[int] = set()
    for element in [] if container is None else container.findall("Resource"):
        uid = _int(element, "UID", "A resource of the file")
        if uid is None or _text(element, "Name") is None:
            continue  # the unnamed placeholder MS Project writes: the product skips it
        where = f"The resource with Unique ID {uid}"
        _int(element, "Type", where)
        periods = element.find("AvailabilityPeriods")
        stated = 0
        for period in [] if periods is None else periods.findall("AvailabilityPeriod"):
            raw = _text(period, "AvailableUnits")
            _refuse_below_zero(raw, "AvailableUnits", where)
            stated += _float_of(raw) is not None
        if not stated:  # with a table the product reads its units; without one, the scalar
            _refuse_below_zero(_text(element, "MaxUnits"), "MaxUnits", where)
        for tag in ("StandardRate", "OvertimeRate"):
            _refuse_unread_rate(element, tag, when, where)
        _int(element, "CalendarUID", where)
        if uid in seen:
            raise ScheduleError(f"Two resources of the file carry Unique ID {uid}.")
        seen.add(uid)


def _may_be_dated(block: ET.Element, *, ordered: bool = False) -> bool:
    """Whether the product may find a time-phased ``block`` dated — its start and finish read
    (and, ``ordered``, the finish after the start), which is when it reads the block's value
    (``mspdi.py:1184-1238``). A date in a form only the product's parser reads may be one."""
    known_start, start = _products_date(_text(block, "Start"))
    known_finish, finish = _products_date(_text(block, "Finish"))
    if (known_start and start is None) or (known_finish and finish is None):
        return False
    return not (ordered and start is not None and finish is not None and finish <= start)


def _unread_record(blocks: list[ET.Element], kind: str) -> bool:
    """True where the product's ``_performed_seconds`` raises on the ``kind`` series of a
    booking's record: a value that is not its span, or a sum too large to round
    (``mspdi.py:1163-1181``)."""
    total = Decimal(0)
    try:
        for block in blocks:
            if _text(block, "Type") == kind:
                exact = _exact_span(_text(block, "Value"))
                if exact is None:
                    return True
                total += exact
        (total * 60).quantize(Decimal(1), rounding=ROUND_HALF_UP)
    except ArithmeticError:
        return True
    return False


def _refuse_unread_assignments(root: ET.Element) -> None:
    """Every assignment as the product reads it (``mspdi.py:1241-1368``): refused where the
    product refuses, passed over where it passes over — an assignment of no resource among them;
    nothing this function reads feeds a number. The work blocks of every booking, that one
    included, are read once more, leniently and for a task's worked segments only, by
    :func:`_worked_segments`, which refuses nothing (lead ruling R-83 L2: this function's code
    did not move when they came)."""
    container = root.find("Assignments")
    for element in [] if container is None else container.findall("Assignment"):
        task_uid = _int(element, "TaskUID", "An assignment of the file")
        resource_uid = _int(element, "ResourceUID", "An assignment of the file")
        if task_uid is None or resource_uid is None or resource_uid < 0:
            continue  # the product skips it before reading anything else
        where = f"The assignment of resource {resource_uid} to the task with Unique ID {task_uid}"
        for tag in ("Work", "RemainingWork"):
            _refuse_unread_span(_text(element, tag), tag, where)
        _refuse_unread_number(_text(element, "Units"), "Units", where)
        delay = _int(element, "LevelingDelay", where)
        if delay and _tenths_as_float(delay) is None:
            raise ScheduleError(f"{where} carries a <LevelingDelay> too large to be read.")
        blocks = element.findall("TimephasedData")
        for block in blocks:
            kind, value = _text(block, "Type"), _text(block, "Value")
            if kind in {"1", "2"} and _may_be_dated(block) and _not_a_span(value):
                raise ScheduleError(f"{where} carries a time-phased <Value> that cannot be read.")
            if kind == "5" and _may_be_dated(block, ordered=True) and _not_a_number(value):
                raise ScheduleError(f"{where} carries a time-phased <Value> that is not a number.")
        if any(_text(block, "Type") in {"1", "2", "3"} for block in blocks) and (
            _unread_record(blocks, "2") or _unread_record(blocks, "3")
        ):
            raise ScheduleError(f"{where} carries a time-phased <Value> that cannot be read.")
        primary = next(
            (b for b in element.findall("Baseline") if (_text(b, "Number") or "0").strip() == "0"),
            None,
        )
        if primary is not None and _not_a_number(_text(primary, "Cost")):
            raise ScheduleError(f"{where} carries a baseline <Cost> that is not a number.")
        _refuse_unread_number(_text(element, "ActualCost"), "ActualCost", where)


# --- where a task's recorded work stops (LODESTAR 2.5: the stoppage rule, DESIGN-v2 §3) -------

#: Why a task's worked segments are WITHHELD (:attr:`SchedTask.segments_withheld`; lead rulings
#: R-85, R-99, R-109, R-111, R-114, R-117): a block of its recorded work that cannot be read, one
#: that ends before it starts, work it records outside its own start and finish, or a pause in its
#: work on a calendar this module cannot read in full — the working hours of a day the pause turns
#: on, time a recurrence it leaves unread may add over the pause, or a calendar (or the task's
#: reference to one) of a shape it does not read at all (:func:`_judged_on`) — so whether a whole
#: working day lies in the pause cannot be told. Fixed words, nothing of the file's (LAW 1).
#: Where more than one applies, the first of :data:`SEGMENTS_WITHHELD` is named.
SEGMENTS_UNREADABLE = "a block of its recorded work cannot be read"
SEGMENTS_REVERSED = "a block of its recorded work ends before it starts"
SEGMENTS_OUTSIDE = "it records work outside its own start and finish"
SEGMENTS_HOURS_UNREAD = "its recorded work pauses, and its calendar cannot be read in full"
SEGMENTS_WITHHELD = (
    SEGMENTS_UNREADABLE,
    SEGMENTS_REVERSED,
    SEGMENTS_OUTSIDE,
    SEGMENTS_HOURS_UNREAD,
)
#: The time-phased series read for segments: 1 is remaining work, 2 actual work.
_WORK_SERIES = frozenset({"1", "2"})
#: How far past its task's start or finish a block with work in it may lie and still be inside
#: the task's span (DESIGN-v2 §3, refusal R-a: "by more than one minute").
_SPAN_GRACE = dt.timedelta(minutes=1)

_Segments = tuple[tuple[dt.datetime, dt.datetime], ...]


def _a_working_day_between(calendar: SchedCalendar, after: dt.date, before: dt.date) -> bool:
    """Whether a WORKING DAY of ``calendar`` lies strictly between ``after`` and ``before``: a
    day the calendar lists as worked, or a working weekday that is not a holiday — the product's
    ``Calendar.is_worked`` (``model/calendar.py``), day for day. COUNTED, not walked, so two
    blocks centuries apart cost what two days apart do: the working weekdays in the interval
    against its holidays, which :func:`_build_calendar` keeps sorted, unique and on working
    weekdays only, and the worked days, which it keeps sorted the same way."""
    total = (before - after).days - 1  # the days strictly between
    if total <= 0:
        return False
    first = after + dt.timedelta(days=1)
    worked = calendar.working_days
    if bisect_left(worked, before) > bisect_left(worked, first):
        return True
    weekdays = frozenset(calendar.work_weekdays)
    weeks, rest = divmod(total, 7)
    count = weeks * len(weekdays) + sum(
        1 for step in range(rest) if (first.weekday() + step) % 7 in weekdays
    )
    holidays = calendar.holidays
    return count > bisect_left(holidays, before) - bisect_left(holidays, first)


def _is_worked(calendar: SchedCalendar, day: dt.date) -> bool:
    """The product's ``Calendar.is_worked`` on one day: a day the calendar lists as worked, or a
    working weekday that is not a holiday (both lists kept sorted by :func:`_build_calendar`)."""
    worked, holidays = calendar.working_days, calendar.holidays
    at = bisect_left(worked, day)
    if at < len(worked) and worked[at] == day:
        return True
    at = bisect_left(holidays, day)
    return day.weekday() in calendar.work_weekdays and not (
        at < len(holidays) and holidays[at] == day
    )


_Spans = tuple[tuple[int, int], ...]


class _DayHours:
    """A calendar's working HOURS on a given day — what the stoppage rule needs for the two days a
    pause in the work begins and ends on (lead ruling R-99 (ii)), and the periods it does not read
    that may add working time to a day between them (R-109), which the day sets
    (:func:`_judging_calendar`) do not hold. Read from the calendar's RECORD
    (:class:`_ReadCalendar`), never from its XML: the record is the one reading the check made
    (lead ruling R-117), so an alternate work week, a range past :data:`_MAX_EXCEPTION_RANGE_DAYS`,
    a working day that states no times and a weekday listed twice never reach it. :meth:`on`
    answers ``None`` — the hours cannot be READ, and never a guess (R-99 (iii)) — for a day inside
    a period this module does not read and that may ADD working time (a WORKING recurrence it
    leaves unread, :func:`_read_exactly`), a day two working exceptions give different times (a
    second guard: since lead ruling R-121 such a calendar is not allowed, so no record reaching
    this class holds that day — :func:`_one_entry_a_date`), and every day of a calendar that is
    not in the file at all (``read`` ``None``: the default one
    MS Project falls back to, whose hours the file does not hold)."""

    def __init__(self, read: _ReadCalendar | None) -> None:
        self.known = read is not None
        self.week: dict[int, _Spans] = {}
        self.dated: dict[dt.date, _Spans | None] = {}
        self.unread: list[tuple[dt.date, dt.date]] = []
        if read is None:
            return
        self.week = {weekday: spans for weekday, spans in enumerate(read.week) if spans}
        for entry in read.dated:
            if entry.working:
                self._add(_days_read(entry.first, entry.last, None), entry.spans)
        for exception in read.exceptions:
            if not exception.working:
                # A NON-working exception only ever takes working time away. Where this module
                # does not read its days (a recurrence it IGNORES, :func:`_read_exactly`) the
                # calendar still works them, where the file works them NO hours: a pause judged on
                # them may be called a stop the file would not call one, never the reverse — no
                # stop is hidden (R-99 (iii)'s concern) — the limit the dates strictly between a
                # pause's ends already carry (R-83 L1, a named limit; R-102).
                continue
            days = _days_read(exception.first, exception.last, exception.occurrences)
            if not days:  # a recurrence: the days it works are not read
                self.unread.append((exception.first.date(), exception.last.date()))
            self._add(days, exception.spans)

    def _add(self, days: list[dt.date], spans: _Spans) -> None:
        for day in days:
            if day in self.dated and self.dated[day] != spans:
                self.dated[day] = None  # two working exceptions that disagree
            else:
                self.dated[day] = spans

    def on(self, calendar: SchedCalendar, day: dt.date) -> _Spans | None:
        """``day``'s working times as minutes from midnight, ``()`` for a day ``calendar`` (the day
        sets :func:`_judging_calendar` made of the same record) does not work, ``None`` when they
        cannot be read."""
        if not self.known or any(first <= day <= last for first, last in self.unread):
            return None
        if not _is_worked(calendar, day):
            return ()
        if day in self.dated:
            return self.dated[day]
        return self.week.get(day.weekday())


def _days_read(first: dt.datetime, last: dt.datetime, occurrences: int | None) -> list[dt.date]:
    """The days this module reads a period of a calendar's record as — :func:`_exception_range`'s
    reading, on the record's two datetimes (the check made ``first`` not after ``last``): every date
    from the first to the last, capped at :data:`_MAX_EXCEPTION_RANGE_DAYS` — none where
    ``occurrences`` are more than one and not the period's days (a recurrence, not read)."""
    days = (last.date() - first.date()).days + 1
    if occurrences is not None and occurrences > 1 and occurrences != days:
        return []
    start = first.date()
    return [start + dt.timedelta(days=step) for step in range(min(days, _MAX_EXCEPTION_RANGE_DAYS))]


def _judging_calendar(read: _ReadCalendar) -> SchedCalendar:
    """The day sets a pause is judged on — the product's ``Calendar.is_worked`` model, which
    :func:`_is_worked` and :func:`_a_working_day_between` count on — built from the calendar's
    RECORD alone (lead ruling R-117), as :func:`_build_calendar` builds them from a calendar of
    one member: the weekdays the week works; every day a dated day or an exception reads
    (:func:`_days_read`) off or worked; a holiday kept only on a working weekday, a worked day only
    where the week does not work it or a holiday also takes it. Only those three fields are read."""
    weekdays = {weekday for weekday, spans in enumerate(read.week) if spans}
    holidays: set[dt.date] = set()
    working: set[dt.date] = set()
    for entry in read.dated:
        (working if entry.working else holidays).update(_days_read(entry.first, entry.last, None))
    for exception in read.exceptions:
        (working if exception.working else holidays).update(
            _days_read(exception.first, exception.last, exception.occurrences)
        )
    return SchedCalendar(
        work_weekdays=tuple(sorted(weekdays)),
        holidays=tuple(sorted(day for day in holidays if day.weekday() in weekdays)),
        working_days=tuple(
            sorted(day for day in working if day.weekday() not in weekdays or day in holidays)
        ),
    )


def _a_whole_working_day_in(
    calendar: SchedCalendar, hours: _DayHours, end: dt.datetime, start: dt.datetime
) -> bool | None:
    """Whether ALL the working time of some day of ``calendar`` lies inside the pause from
    ``end`` to ``start`` (``end < start``) — lead ruling R-83 L1's words, as R-99 reads them. A
    day the pause covers from midnight to midnight — every day strictly between the two dates,
    and the day the pause begins on when it begins at that day's midnight — holds all its working
    time inside, so it decides by whether it is a working day at all
    (:func:`_a_working_day_between`, the question the rule always asked). A day the pause covers
    only part of — the day it begins on after midnight, the day it ends on after midnight — decides
    by its working HOURS (:class:`_DayHours`): the pause must begin at or before the day's first
    working minute and end at or after its last. ``None`` when that turns on a day whose hours
    cannot be read, or when no stop is found and a day the pause covers whole lies in a period
    :class:`_DayHours` does not read that may ADD working time (R-99 (iii), R-109: the task's
    segments are then withheld, never assumed one run)."""
    midnight = dt.time()
    # the days covered whole lie strictly between ``before_whole`` and the date the pause ends
    # on (no date is stepped past: a pause near the last representable day reads too)
    before_whole = end.date() - dt.timedelta(days=1) if end.time() == midnight else end.date()
    if _a_working_day_between(calendar, before_whole, start.date()):
        return True
    partial = [end.date()] if end.time() != midnight else []
    if start.time() != midnight and start.date() not in partial:
        partial.append(start.date())
    unread = False
    for day in partial:
        spans = hours.on(calendar, day)
        if spans is None:
            unread = True
            continue
        if not spans:
            continue
        opened = dt.datetime.combine(day, midnight)
        first = dt.timedelta(minutes=spans[0][0])  # the day's first and last working minutes
        last = dt.timedelta(minutes=max(to for _from, to in spans))
        if end - opened <= first and last <= start - opened:
            return True
    if unread:
        return None
    # A day the pause covers whole that an unread shape may ADD working time to (lead ruling
    # R-109) may be a whole working day the calendar built here does not see: a hidden stop. The
    # pause is then not judged. Compared without stepping a date (no overflow near the last day).
    if (start.date() - before_whole).days > 1 and any(
        first < start.date() and before_whole < last for first, last in hours.unread
    ):
        return None
    return False


#: MS Project's ``<Exception><Type>`` codes that make the exception a RECURRENCE, as MPXJ's
#: ``MSPDIReader`` reads them (``getRecurrenceType``): 1 and 7 daily, 2 and 3 yearly, 4 and 5
#: monthly, 6 weekly. Any other code, or none, is a plain range of dates — and a daily one with a
#: ``<Period>`` of 1 (or none) is one too.
_DAILY_TYPES = frozenset({1, 7})
_RECURRING_TYPES = frozenset(range(1, 8))


# --- lead rulings R-114 and R-117: the calendars a pause is judged on — ONE reading, allowed ---
#
# Lead rulings R-109 and R-111 each closed a LIST of calendar shapes this module mis-reads, and
# each re-verify found the next: a list of what is wrong cannot be complete. So R-114 stated the
# test the other way round: a pause in a task's work is judged only where every calendar the
# judgement consults is of an ALLOWED shape — every element in the closed lists below, AT MOST
# ONCE (MPXJ, which reads the file as MS Project does, keeps the LAST of a repeated element where
# this module reads the FIRST), its text in the one form this module parses exactly. Anything
# else, of any kind, is not allowed. And R-117, after a re-verify found the check and the reading
# walking the same XML two ways (U1-U5): there is ONE traversal. A calendar is PARSED ONCE —
# direct children only, as MPXJ's reader walks them (never a recursive walk), every leaf it parses
# (a date, a time, a whole number, a 0 / 1 flag) in its exact form with NOTHING stripped (MPXJ
# drops a padded date or time; this module once stripped it), a free-text leaf (``Name``,
# ``GUID``) required to be a leaf but its text never read, a period judged as the datetimes it is
# read as — into a record (:class:`_ReadCalendar`), and the pause is judged on that record only:
# its day sets (:func:`_judging_calendar`), its hours (:class:`_DayHours`), its recurrences
# (:func:`_read_exactly`, :func:`_recurrence_falls_on`). UIDs are read as MPXJ reads them as
# themselves: 0 to 2**31 - 1 (``BigInteger.intValue()`` wraps a larger one: 4294967303 is
# calendar 7 there). MPXJ's own reading is the reference for each entry
# (``org.mpxj.mspdi.MSPDIReader`` 16.2.0: ``readCalendar``, ``readDay``, ``readException``,
# ``readRecurringData``): what it reads for working time, this module reads the same way, leaves
# unread in a way its rule accounts for (a holiday recurrence it IGNORES, R-102; a working one it
# leaves unread, R-109) or does not allow — and where MPXJ's own reading turns on the ORDER or the
# NESTING of two different entries over one date (its binary search over the exceptions), the
# shape is not allowed either (lead ruling R-121 for two unlike readings; R-124 for any two
# DIFFERENT entries, a shorter range inside a longer one read alike included — MPXJ then works
# the longer one's later days; an exact duplicate does not break the search and stays allowed).
# The product's own calendar (:func:`_build_calendar`, held to the product's importer for every
# other number) is NOT this reading: the judgement asks of it only that it was
# built from the very calendar element the record was parsed from (:func:`_judged_on`).

#: The children a ``<Calendar>`` may carry. ``GUID``, ``Name``, ``IsBaseCalendar`` and
#: ``IsBaselineCalendar`` carry no working time to either reader (``readCalendar`` takes none of
#: them for it); ``WorkWeeks`` (alternate work weeks, which this module does not read) and every
#: other element are not in the list.
_CALENDAR_CHILDREN = frozenset(
    {
        "UID",
        "GUID",
        "Name",
        "IsBaseCalendar",
        "IsBaselineCalendar",
        "BaseCalendarUID",
        "WeekDays",
        "Exceptions",
    }
)
#: The children of a ``<WeekDay>``: a day of the week (``DayType`` 1 Sunday ... 7 Saturday) or a
#: DATED day (``DayType`` 0, with its ``TimePeriod``) — the older form of an exception.
_WEEKDAY_CHILDREN = frozenset({"DayType", "DayWorking", "TimePeriod", "WorkingTimes"})
#: The children of an ``<Exception>``: the schema's own list. ``Name`` carries no working time
#: (a leaf, its text never read); ``EnteredByOccurrences`` is read by neither reader (MPXJ ends a
#: recurrence at its ``ToDate`` whenever there is one: ``RecurringData.moreDates``).
_EXCEPTION_CHILDREN = frozenset(
    {
        "EnteredByOccurrences",
        "TimePeriod",
        "Occurrences",
        "Name",
        "Type",
        "Period",
        "DaysOfWeek",
        "MonthItem",
        "MonthPosition",
        "Month",
        "MonthDay",
        "DayWorking",
        "WorkingTimes",
    }
)
_PERIOD_CHILDREN = frozenset({"FromDate", "ToDate"})
_TIME_CHILDREN = frozenset({"FromTime", "ToTime"})
#: An exception's PATTERN elements; and for each ``Type`` (``None``: none written, a plain range)
#: the ones it must carry and the ones it may (``readRecurringData``): a daily one (1, 7) a
#: ``Period`` at most; a weekly one (6) its ``DaysOfWeek``; a yearly one (2) ``Month`` and
#: ``MonthDay``, (3) ``Month``, ``MonthItem`` and ``MonthPosition``; a monthly one (4)
#: ``MonthDay``, (5) ``MonthItem`` and ``MonthPosition`` — a ``Period`` on the daily, weekly and
#: monthly ones only (MPXJ gives a yearly one no frequency). One missing, or one its type does
#: not read, is not allowed.
_PATTERN_CHILDREN = frozenset(
    {"Period", "DaysOfWeek", "MonthItem", "MonthPosition", "Month", "MonthDay"}
)
_PATTERN_BY_TYPE: dict[int | None, tuple[frozenset[str], frozenset[str]]] = {
    None: (frozenset(), frozenset()),
    1: (frozenset(), frozenset({"Period"})),
    2: (frozenset({"Month", "MonthDay"}), frozenset()),
    3: (frozenset({"Month", "MonthItem", "MonthPosition"}), frozenset()),
    4: (frozenset({"MonthDay"}), frozenset({"Period"})),
    5: (frozenset({"MonthItem", "MonthPosition"}), frozenset({"Period"})),
    6: (frozenset({"DaysOfWeek"}), frozenset({"Period"})),
    7: (frozenset(), frozenset({"Period"})),
}
#: The whole numbers an allowed calendar holds and the range of each (``None``: no upper bound):
#: written in digits only — a ``MonthItem`` outside 3 .. 9 MPXJ itself cannot read. The four
#: ranged 0 to 1 are FLAGS, written ``0`` or ``1`` and nothing else (:data:`_FLAG_FORM`).
_WHOLE_NUMBERS: dict[str, tuple[int, int | None]] = {
    "DayType": (0, 7),
    "DayWorking": (0, 1),
    "IsBaseCalendar": (0, 1),
    "IsBaselineCalendar": (0, 1),
    "EnteredByOccurrences": (0, 1),
    "Occurrences": (1, None),
    "Type": (1, 7),
    "Period": (1, None),
    "DaysOfWeek": (1, 127),
    "Month": (0, 11),
    "MonthDay": (1, 31),
    "MonthItem": (3, 9),
    "MonthPosition": (0, 4),
}
#: The largest UID MPXJ reads as itself (``BigInteger.intValue()``: past it a UID wraps).
_MAX_UID = 2**31 - 1
#: A calendar's UID and the project's ``CalendarUID``: digits only, read as an INTEGER (MPXJ
#: compares numbers: ``07`` is calendar 7); a task's ``CalendarUID`` may also be negative (MS
#: Project's -1 is "the project's").
_UID_FORM = re.compile(r"\d+", re.ASCII)
_REFERENCE_FORM = re.compile(r"-?\d+", re.ASCII)
_WHOLE_FORM = re.compile(r"\d+", re.ASCII)
_FLAG_FORM = re.compile(r"[01]", re.ASCII)
#: A date as MS Project writes one; MPXJ reads the seconds of a time, so they must be ``00``.
_STAMP_FORM = re.compile(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}", re.ASCII)
_CLOCK_FORM = re.compile(r"(?:[01]\d|2[0-3]):[0-5]\d:00", re.ASCII)


class _NotAllowed(Exception):
    """A calendar, or the file's calendars as a whole, of a shape lead rulings R-114 and R-117 do
    not allow: no pause is judged on it."""


@dataclass(frozen=True)
class _ReadDay:
    """A DayType-0 ``<WeekDay>`` — a dated day, the older form of an exception — as parsed."""

    first: dt.datetime
    last: dt.datetime
    working: bool
    spans: _Spans


@dataclass(frozen=True)
class _ReadException:
    """One ``<Exception>`` as parsed: its period, whether it works (and when), its
    ``Occurrences``, its ``Type`` (``None``: none written) and the pattern elements its type
    reads (``None`` where it carries none)."""

    first: dt.datetime
    last: dt.datetime
    working: bool
    spans: _Spans
    occurrences: int
    kind: int | None
    period: int | None
    days_of_week: int | None
    month: int | None
    month_day: int | None
    month_item: int | None
    month_position: int | None


@dataclass(frozen=True)
class _ReadCalendar:
    """One calendar of an ALLOWED shape, PARSED ONCE (lead ruling R-117): the record the pause is
    judged on, and the only reading of the calendar's XML the judgement makes. ``element`` is the
    ``<Calendar>`` it was parsed from (compared by identity only); ``week`` its working times by
    weekday, Monday first, ``()`` a day off; ``dated`` its DayType-0 days; ``exceptions`` its
    exceptions, in the file's order."""

    element: ET.Element
    week: tuple[_Spans, ...]
    dated: tuple[_ReadDay, ...]
    exceptions: tuple[_ReadException, ...]


def _children(element: ET.Element, allowed: frozenset[str]) -> dict[str, ET.Element]:
    """``element``'s DIRECT children by tag: each in ``allowed``, none twice."""
    found: dict[str, ET.Element] = {}
    for child in element:
        if child.tag not in allowed or child.tag in found:
            raise _NotAllowed
        found[child.tag] = child
    return found


def _leaf(element: ET.Element) -> str:
    """The text of an element that holds no element — as written, NOTHING stripped (lead ruling
    R-117: a leaf this module parses must be in its exact form; MPXJ drops a padded date or
    time)."""
    if len(element):
        raise _NotAllowed
    return element.text or ""


def _whole(fields: dict[str, ET.Element], tag: str) -> int | None:
    """The whole number ``tag`` holds — digits only (a flag ``0`` or ``1``), inside its range —
    or ``None`` when absent."""
    element = fields.get(tag)
    if element is None:
        return None
    text = _leaf(element)
    low, high = _WHOLE_NUMBERS[tag]
    form = _FLAG_FORM if (low, high) == (0, 1) else _WHOLE_FORM
    if not form.fullmatch(text):
        raise _NotAllowed
    value = int(text)
    if value < low or (high is not None and value > high):
        raise _NotAllowed
    return value


def _required(fields: dict[str, ET.Element], tag: str) -> int:
    """:func:`_whole`, for an element the shape must carry."""
    value = _whole(fields, tag)
    if value is None:
        raise _NotAllowed
    return value


def _allowed_period(
    element: ET.Element | None, *, as_range: bool
) -> tuple[dt.datetime, dt.datetime]:
    """A ``<TimePeriod>``'s two datetimes: both stated, each ``YYYY-MM-DDTHH:MM:SS``, the first
    NOT AFTER the second as the datetimes they are read as (lead ruling R-117: a period checked by
    its dates was read by its datetimes) — and, where this module reads the period as a RANGE of
    days (``as_range``), no longer than :data:`_MAX_EXCEPTION_RANGE_DAYS` (it does not read the
    days past it)."""
    if element is None:
        raise _NotAllowed
    fields = _children(element, _PERIOD_CHILDREN)
    stamps: list[dt.datetime] = []
    for tag in ("FromDate", "ToDate"):
        stamp = _leaf(fields[tag]) if tag in fields else ""
        when = _parse_iso(stamp) if _STAMP_FORM.fullmatch(stamp) else None
        if when is None:
            raise _NotAllowed
        stamps.append(when)
    first, last = stamps
    if last < first or (
        as_range and (last.date() - first.date()).days >= _MAX_EXCEPTION_RANGE_DAYS
    ):
        raise _NotAllowed
    return first, last


def _allowed_times(fields: dict[str, ET.Element], working: bool) -> _Spans:
    """A day's working times: one or more on a working day, each ``HH:MM:00`` and ending after it
    starts (``00:00`` ends at midnight), none on a day off. MPXJ makes an exception a working day
    by its working times (it never reads the exception's ``DayWorking``) and gives a working
    weekday that states none no hours: only the two together read alike."""
    element = fields.get("WorkingTimes")
    if not working:
        if element is not None:
            raise _NotAllowed
        return ()
    if element is None or not len(element):
        raise _NotAllowed
    spans: list[tuple[int, int]] = []
    for block in element:
        if block.tag != "WorkingTime":
            raise _NotAllowed
        times = _children(block, _TIME_CHILDREN)
        start, end = (_leaf(times[tag]) if tag in times else "" for tag in ("FromTime", "ToTime"))
        exact = _CLOCK_FORM.fullmatch(start) and _CLOCK_FORM.fullmatch(end)
        span = _working_time_span(start, end) if exact else None
        if span is None:
            raise _NotAllowed
        spans.append(span)
    return tuple(sorted(spans))


def _recurrence_falls_on(exception: _ReadException, day: dt.date) -> bool | None:
    """Whether the recurrence ``exception`` (one of :data:`_RECURRING_TYPES`) falls on ``day`` —
    the schema's pattern elements as MPXJ reads them: a weekly one's ``DaysOfWeek`` bits (1 is
    Sunday ... 64 Saturday); a yearly one's ``Month`` (0 is January) and ``MonthDay``, or its
    ``MonthItem`` (3 is Sunday ... 9 Saturday) and ``MonthPosition`` (0 to 3 the first to the
    fourth, 4 the last) in that month; a monthly one's the same without the month; a daily one
    falls on the first day of its period. ``None`` where the pattern cannot be told (an element
    missing — which the record of an allowed calendar never lacks)."""
    kind = exception.kind
    if kind in _DAILY_TYPES:
        return True
    if kind == 6:
        bits = exception.days_of_week
        return None if bits is None else bool(bits & (1 << ((day.weekday() + 1) % 7)))
    month = exception.month
    if kind in (2, 3) and (month is None or not 0 <= month <= 11):
        return None
    if kind in (2, 3) and day.month != (month or 0) + 1:
        return False
    if kind in (2, 4):
        month_day = exception.month_day
        return None if month_day is None else day.day == month_day
    item, position = exception.month_item, exception.month_position
    if item is None or not 3 <= item <= 9 or position is None or not 0 <= position <= 4:
        return None
    if (day.weekday() + 1) % 7 != item - 3:
        return False
    if position == 4:  # the last such weekday of the month: none follows it in the month
        return (day + dt.timedelta(days=7)).month != day.month
    return (day.day - 1) // 7 == position


def _read_exactly(exception: _ReadException) -> bool:
    """Whether this module reads ``exception``'s days — its period, as the record holds it —
    exactly as the schema gives them, or leaves them unread in a way its rule accounts for (lead
    ruling R-111 (4)). A plain range is read as one. A RECURRENCE (:data:`_RECURRING_TYPES`) is
    read exactly only where this module's reading of it — every day of its period
    (:func:`_days_read`), or none where its ``Occurrences`` are more than one and not its period's
    days — is the recurrence's own: a period of ONE day the pattern falls on. Not read and
    NON-working, it can only take time away: IGNORED, R-102's named limit. Not read and WORKING,
    its period is what :class:`_DayHours` leaves unread (R-109) — exact only when the pattern
    falls on the period's first day (else MPXJ puts a day of it outside the period). Taken as a
    range in any other case — one ``Occurrences``, or as many as the period's days (a weekly
    holiday then removes every day of its period) — it is MIS-read."""
    kind, period = exception.kind, exception.period
    if kind not in _RECURRING_TYPES or (kind in _DAILY_TYPES and period in (None, 1)):
        return True
    first, last = exception.first.date(), exception.last.date()
    days = (last - first).days + 1
    unread = exception.occurrences > 1 and exception.occurrences != days
    if unread and not exception.working:
        return True
    if _recurrence_falls_on(exception, first) is not True:
        return False
    return unread or days == 1


def _dated_days_agree(dated: list[_ReadDay], exceptions: list[_ReadException]) -> bool:
    """Where a calendar holds ``<Exceptions>``, MPXJ reads ONLY them and passes over its DayType-0
    entries (``readCalendar``); this module reads both. So each DayType-0 day must be a day the
    exceptions give, alike — off where they take it off, worked with the same working times where
    they work it — and no exception may give it otherwise. An exception's days inside its period:
    every day of a plain range, every ``Period``-th day of a daily recurrence, the days a weekly,
    monthly or yearly pattern falls on; a weekly or monthly one with a ``Period`` above 1 that
    reaches a DayType-0 day, whose days this module does not count, fails the test."""
    wanted: dict[dt.date, tuple[bool, _Spans]] = {}
    for entry in dated:
        first, last = entry.first.date(), entry.last.date()
        for offset in range((last - first).days + 1):
            day = first + dt.timedelta(days=offset)
            if wanted.setdefault(day, (entry.working, entry.spans)) != (entry.working, entry.spans):
                return False
    order = sorted(wanted)
    given: dict[dt.date, set[tuple[bool, _Spans]]] = {}
    for exception in exceptions:
        kind = exception.kind
        period = exception.period or 1
        first, last = exception.first.date(), exception.last.date()
        reached = order[bisect_left(order, first) : bisect_left(order, last + dt.timedelta(days=1))]
        if reached and period > 1 and kind not in _DAILY_TYPES and kind in _RECURRING_TYPES:
            return False
        for day in reached:
            if kind not in _RECURRING_TYPES:
                falls: bool | None = True
            elif kind in _DAILY_TYPES:
                falls = (day - first).days % period == 0
            else:
                falls = _recurrence_falls_on(exception, day)
            if falls:
                given.setdefault(day, set()).add((exception.working, exception.spans))
    return all(given.get(day) == {wanted[day]} for day in order)


#: How far past its ``ToDate`` an unread recurrence may still give a day: MPXJ puts a
#: recurrence's FIRST day after its period where its pattern misses the period (SPL-FIX1's
#: measurement, lead ruling R-111), and no pattern skips more than eight years (29 February:
#: 2096, then 2104).
_RECURRENCE_REACH = dt.timedelta(days=8 * 366)


def _gives(exception: _ReadException, day: dt.date) -> bool | None:
    """Whether the unread recurrence ``exception`` gives ``day`` — every ``Period``-th day of a
    daily one from its first, the days a weekly, monthly or yearly pattern falls on — or ``None``
    where this module cannot tell (a weekly or monthly one with a ``Period`` above 1)."""
    period = exception.period or 1
    if exception.kind in _DAILY_TYPES:
        return (day - exception.first.date()).days % period == 0
    return None if period > 1 else _recurrence_falls_on(exception, day)


def _one_entry_a_date(dated: list[_ReadDay], exceptions: list[_ReadException]) -> bool:
    """Whether no date is covered by two DIFFERENT entries of the calendar — its DayType-0 days and
    its exceptions —: two ranges with different first or last days, or one range read differently
    (off by one and worked by another, or worked with different times) (lead ruling R-124, which
    corrected R-123 and replaced R-121's narrower check of unlike readings alone). MPXJ finds a
    date's exception by a BINARY SEARCH over the calendar's exceptions in the order of their first
    days (``ProjectCalendar.getException``): two different entries over one date break that order,
    so its answer turns on where the search lands — on the entries' ORDER and NESTING (the second
    verifier's fuzz: a holiday range written first and a working day inside it, MPXJ works the
    range's other days; SPL-FIX2's: a holiday inside a holiday range, MPXJ works the range's later
    days) — which no reading here can follow: never a guess. An EXACT duplicate — the same range
    read the same way, written twice — does not break it and stays allowed, and so does a
    recurrence's occurrence equal to a one-day exception read the same way: MPXJ makes each day a
    recurrence gives an entry of ONE day (``getExpandedExceptions``; a daily one of ``Period`` 1,
    and a plain range, stay one entry), and the reference schedule's own project calendar holds
    both a yearly Christmas holiday and one-day Christmas holidays on its dates (SPL-FIX2's census).
    The entries compared: each this module reads (:func:`_days_read`) as the range of days it
    reads; for a recurrence it leaves unread, the one-day entry of each day inside its span — its
    first day to its last, or to :data:`_RECURRENCE_REACH` past the last where its pattern misses
    its first day — that its pattern gives (:func:`_gives`; a day it cannot tell counts as given);
    and two unread recurrences read unalike whose spans meet fail the test outright (their days
    are not counted here; two read alike give one-day entries that are duplicates). A date this
    arithmetic cannot step past is no concern here: the caller does not allow the calendar (lead
    ruling R-121, F1)."""
    covered: dict[dt.date, tuple[dt.date, dt.date, bool, _Spans]] = {}
    unread: list[_ReadException] = []
    entries: list[_ReadDay | _ReadException] = [*dated, *exceptions]
    for entry in entries:
        occurrences = entry.occurrences if isinstance(entry, _ReadException) else None
        days = _days_read(entry.first, entry.last, occurrences)
        if not days and isinstance(entry, _ReadException):
            unread.append(entry)
            continue
        key = (entry.first.date(), entry.last.date(), entry.working, entry.spans)
        for day in days:
            if covered.setdefault(day, key) != key:
                return False
    order = sorted(covered)
    spans: list[tuple[dt.date, dt.date, tuple[bool, _Spans]]] = []
    for exception in unread:
        reading = (exception.working, exception.spans)
        first, last = exception.first.date(), exception.last.date()
        reach = last
        if not _recurrence_falls_on(exception, first):  # never past the last day a date can name
            reach += min(_RECURRENCE_REACH, dt.date.max - last)
        spans.append((first, reach, reading))
        for day in order[bisect_left(order, first) : bisect_right(order, reach)]:
            if covered[day] != (day, day, *reading) and _gives(exception, day) is not False:
                return False
    # in order of their first days, against the span that reaches furthest so far: while no two
    # spans read unalike have met, two that both hold a day read alike, so a span read unlike
    # this one that reaches its first day can only be that furthest one
    furthest: tuple[dt.date, tuple[bool, _Spans]] | None = None
    for first, reach, reading in sorted(spans, key=lambda span: (span[0], span[1])):
        if furthest is not None and furthest[1] != reading and furthest[0] >= first:
            return False
        if furthest is None or reach > furthest[0]:
            furthest = (reach, reading)
    return True


def _read_exception(entry: ET.Element) -> _ReadException:
    """One ``<Exception>``, parsed — or :class:`_NotAllowed`: an element outside the list or twice,
    a ``Name`` that is not a leaf, a number not in its form or range, working times that do not
    match ``DayWorking``, pattern elements not exactly those its ``Type`` reads, a period not
    allowed (:func:`_allowed_period`), a recurrence not read exactly (:func:`_read_exactly`)."""
    if entry.tag != "Exception":
        raise _NotAllowed
    held = _children(entry, _EXCEPTION_CHILDREN)
    if "Name" in held:
        _leaf(held["Name"])  # free text: a leaf, its text never read (lead ruling R-117)
    _whole(held, "EnteredByOccurrences")
    occurrences = _required(held, "Occurrences")
    working = _required(held, "DayWorking") == 1
    spans = _allowed_times(held, working)
    kind = _whole(held, "Type")
    must, may = _PATTERN_BY_TYPE[kind]
    pattern = set(held) & _PATTERN_CHILDREN
    if not must <= pattern or pattern - must - may:
        raise _NotAllowed
    values = {tag: _required(held, tag) for tag in pattern}
    period = values.get("Period")
    plain = kind not in _RECURRING_TYPES or (kind in _DAILY_TYPES and period in (None, 1))
    first, last = _allowed_period(held.get("TimePeriod"), as_range=plain)
    exception = _ReadException(
        first=first,
        last=last,
        working=working,
        spans=spans,
        occurrences=occurrences,
        kind=kind,
        period=period,
        days_of_week=values.get("DaysOfWeek"),
        month=values.get("Month"),
        month_day=values.get("MonthDay"),
        month_item=values.get("MonthItem"),
        month_position=values.get("MonthPosition"),
    )
    if not _read_exactly(exception):
        raise _NotAllowed
    return exception


def _read_calendar(calendar: ET.Element) -> _ReadCalendar:
    """One ``<Calendar>``, PARSED ONCE into its record (lead rulings R-114 (2) to (4), R-117), or
    :class:`_NotAllowed`. Its ``UID`` is the file's (:func:`_calendar_file`); ``GUID`` and ``Name``
    leaves whose text is never read; the two base-calendar flags ``0`` or ``1``. Not allowed
    besides: a DERIVED calendar (a ``BaseCalendarUID`` other than -1, "none": this module does not
    merge a base as MPXJ does — a weekday the calendar does not list is the base's there, R-111
    (3)); no ``<WeekDays>``, or a week that does not list the seven days once each (R-111; MPXJ
    cannot read fewer); a weekday entry with a period, a dated one (DayType 0) without one; an
    exception not allowed (:func:`_read_exception`); a DayType-0 day the exceptions do not give
    alike (:func:`_dated_days_agree`); a date covered by two different entries
    (:func:`_one_entry_a_date`, lead ruling R-124)."""
    fields = _children(calendar, _CALENDAR_CHILDREN)
    for tag in ("UID", "GUID", "Name"):
        if tag in fields:
            _leaf(fields[tag])
    for tag in ("IsBaseCalendar", "IsBaselineCalendar"):
        _whole(fields, tag)
    if "BaseCalendarUID" in fields:
        base = _leaf(fields["BaseCalendarUID"])
        if not _REFERENCE_FORM.fullmatch(base) or int(base) != -1:
            raise _NotAllowed
    if "WeekDays" not in fields:
        raise _NotAllowed
    week: dict[int, _Spans] = {}
    dated: list[_ReadDay] = []
    for entry in fields["WeekDays"]:
        if entry.tag != "WeekDay":
            raise _NotAllowed
        day = _children(entry, _WEEKDAY_CHILDREN)
        day_type = _required(day, "DayType")
        working = _required(day, "DayWorking") == 1
        spans = _allowed_times(day, working)
        if day_type == 0:
            first, last = _allowed_period(day.get("TimePeriod"), as_range=True)
            dated.append(_ReadDay(first, last, working, spans))
            continue
        weekday = (day_type + 5) % 7  # 1 = Sunday ... 7 = Saturday -> Monday = 0
        if "TimePeriod" in day or weekday in week:
            raise _NotAllowed
        week[weekday] = spans
    if len(week) != 7:
        raise _NotAllowed
    exceptions = [_read_exception(entry) for entry in fields.get("Exceptions", ())]
    if dated and exceptions and not _dated_days_agree(dated, exceptions):
        raise _NotAllowed
    if not _one_entry_a_date(dated, exceptions):
        raise _NotAllowed
    return _ReadCalendar(
        element=calendar,
        week=tuple(week[weekday] for weekday in range(7)),
        dated=tuple(dated),
        exceptions=tuple(exceptions),
    )


def _uid(element: ET.Element) -> int:
    """A calendar UID as MPXJ reads it as itself: digits only, nothing around them, from 0 to
    :data:`_MAX_UID`; anything else is :class:`_NotAllowed`."""
    text = _leaf(element)
    if not _UID_FORM.fullmatch(text) or int(text) > _MAX_UID:
        raise _NotAllowed
    return int(text)


class _CalendarFile:
    """The file's calendars as a whole, of an allowed shape (lead ruling R-114 (1), R-117):
    ``elements`` each ``<Calendar>`` by its UID, an integer; ``project`` the UID the project's
    ``<CalendarUID>`` names (-1 where the file holds no calendar at all). :meth:`read` parses a
    calendar ONCE, the first time a judgement consults it."""

    def __init__(self, elements: dict[int, ET.Element], project: int) -> None:
        self.elements = elements
        self.project = project
        self._records: dict[int, _ReadCalendar | None] = {}

    def read(self, number: int) -> _ReadCalendar | None:
        """Calendar ``number``'s record, ``None`` where it is not of an allowed shape — and where
        its dates lie so near the last day a date can name that the reading's arithmetic cannot
        step past them (lead ruling R-121, the second verifier's F1: an exception on 9999-12-31
        once RAISED out of the reader for the whole file; now no pause is judged on such a
        calendar, and every other task reads as before)."""
        if number not in self._records:
            try:
                self._records[number] = _read_calendar(self.elements[number])
            except (_NotAllowed, OverflowError):
                self._records[number] = None
        return self._records[number]


def _calendar_file(root: ET.Element) -> _CalendarFile | None:
    """The file's calendars when, as a whole, they are of an allowed shape (lead ruling R-114 (1),
    R-117): one ``<Calendars>``, holding ``<Calendar>`` only, each with ONE UID (:func:`_uid`: an
    integer from 0 to 2**31 - 1 written as digits alone), no two alike; the project's
    ``<CalendarUID>`` stated ONCE, in the same form, and naming one of them. A file that holds no
    calendar at all is allowed — MS Project's default week is then read, as before (R-111 (2)).
    ``None`` otherwise: no pause of the file is judged (MPXJ takes a calendar the project does not
    name from the file — its "Standard", or its only one — where this module took the default;
    the first of two calendars with one UID, where it took the last; the last of two
    ``<Calendars>`` or ``<CalendarUID>``, where it took the first; a UID past 2**31 - 1 as a
    smaller one, wrapped)."""
    lists = root.findall("Calendars")
    held = root.findall("CalendarUID")
    if len(lists) > 1 or len(held) > 1:
        return None
    elements: dict[int, ET.Element] = {}
    try:
        for calendar in lists[0] if lists else ():
            uids = calendar.findall("UID") if calendar.tag == "Calendar" else []
            if len(uids) != 1:
                return None
            number = _uid(uids[0])
            if number in elements:
                return None
            elements[number] = calendar
        if not elements:
            return _CalendarFile({}, -1)
        project = _uid(held[0]) if held else -1
    except _NotAllowed:
        return None
    return _CalendarFile(elements, project) if project in elements else None


def _calendar_named(references: list[ET.Element]) -> int | None:
    """The calendar a task's ``<CalendarUID>`` elements name, as MPXJ reads them: ``None`` where
    they name none — no element, or MS Project's ``-1``, "the project's" (4,371 committed tasks
    write it) — else the UID, from 0 to 2**31 - 1. :class:`_NotAllowed` for anything else (lead
    rulings R-114, R-117): the element twice (MPXJ keeps the last, this module reads the first), a
    form not exact, any other negative number (this module once took every negative for "the
    project's", MPXJ looks the number up), a number past 2**31 - 1 (MPXJ wraps it: 4294967303
    names calendar 7 there)."""
    if not references:
        return None
    if len(references) > 1:
        raise _NotAllowed
    text = _leaf(references[0])
    if not _REFERENCE_FORM.fullmatch(text):
        raise _NotAllowed
    number = int(text)
    if number == -1:
        return None
    if not 0 <= number <= _MAX_UID:
        raise _NotAllowed
    return number


_Judged = tuple[SchedCalendar, _DayHours]


def _judged_on(
    task: SchedTask,
    references: list[ET.Element],
    calendars: _CalendarFile | None,
    registry: dict[int, SchedCalendar],
    by_uid: dict[str, ET.Element],
    sources: dict[int | None, str | None],
    views: dict[int, _Judged | None],
) -> _Judged | None:
    """The day sets and hours a pause of ``task`` is judged on, or ``None`` where it is not judged
    (lead rulings R-114, R-117). The calendar consulted is the one the task names
    (:func:`_calendar_named`) where the file holds it, else the project's — MPXJ falls back to it
    too. Not judged: the file's calendars as a whole not allowed (:func:`_calendar_file`), the
    task's reference not allowed, the consulted calendar not of an allowed shape
    (:meth:`_CalendarFile.read`), or the calendar this program builds for the task
    (:func:`read_mspdi`'s ``registry`` and ``sources``, the product's reading) not built from that
    very ``<Calendar>`` element — not the project's, nor the default, in its place. A file that
    holds no calendar at all is judged on MS Project's default week (a day a pause covers whole;
    its hours are not in the file). ``views`` keeps each calendar's day sets and hours once made."""
    if calendars is None:
        return None
    try:
        named = _calendar_named(references)
    except _NotAllowed:
        return None
    if not calendars.elements:
        return SchedCalendar(), _DayHours(None)
    own = named if named in calendars.elements else None
    number = calendars.project if own is None else own
    key = task.calendar_uid if task.calendar_uid in registry else None
    source = sources.get(None) if own is None else sources.get(key)
    if own is not None and key is None:
        return None
    if source is None or by_uid.get(source) is not calendars.elements[number]:
        return None
    if number not in views:
        read = calendars.read(number)
        views[number] = None if read is None else (_judging_calendar(read), _DayHours(read))
    return views[number]


def _stoppage(
    task: SchedTask,
    blocks: list[ET.Element],
    calendar: SchedCalendar,
    hours: _DayHours,
    *,
    allowed: bool = True,
) -> tuple[_Segments, str]:
    """``(segments, why withheld)`` of one task from the work blocks of all its bookings, by the
    stoppage rule (the module docstring): ``((), reason)`` where a block cannot be judged, or
    where the work PAUSES and ``allowed`` is False (a calendar the pause would be judged on is not
    of an allowed shape, lead rulings R-114, R-117); ``((), "")`` for one run of work or none;
    else two or more ``(start, end)`` in order."""
    worked: list[tuple[dt.datetime, dt.datetime]] = []
    unreadable = reversed_block = outside = False
    for block in blocks:
        start = _parse_datetime(_text(block, "Start"))
        finish = _parse_datetime(_text(block, "Finish"))
        try:
            minutes = _exact_span(_text(block, "Value"))
        except ArithmeticError:  # more digits than a span of time can mean
            minutes = None
        if start is None or finish is None or minutes is None:
            unreadable = True
            continue
        if finish < start:
            reversed_block = True
        if minutes <= 0:  # no Value, or a zero one: a hole, which neither opens nor closes
            continue
        if (task.start is not None and task.start - start > _SPAN_GRACE) or (
            task.finish is not None and finish - task.finish > _SPAN_GRACE
        ):
            outside = True
        worked.append((start, finish))
    for reason, applies in zip(
        (SEGMENTS_UNREADABLE, SEGMENTS_REVERSED, SEGMENTS_OUTSIDE),
        (unreadable, reversed_block, outside),
        strict=True,
    ):
        if applies:
            return (), reason
    segments: list[tuple[dt.datetime, dt.datetime]] = []
    for start, finish in sorted(worked):
        if segments:
            opened, end = segments[-1]
            if start > end and not allowed:  # a pause, on a calendar of a shape not allowed
                return (), SEGMENTS_HOURS_UNREAD
            stop = start > end and _a_whole_working_day_in(calendar, hours, end, start)
            if stop is None:
                return (), SEGMENTS_HOURS_UNREAD
            if not stop:
                segments[-1] = (opened, max(end, finish))
                continue
        segments.append((start, finish))
    return (tuple(segments) if len(segments) > 1 else ()), ""


def _worked_segments(
    root: ET.Element,
    by_task: dict[int, SchedTask],
    registry: dict[int, SchedCalendar],
    by_uid: dict[str, ET.Element],
    sources: dict[int | None, str | None],
    references: dict[int, list[ET.Element]],
) -> dict[int, tuple[_Segments, str]]:
    """Each task's ``(segments, why withheld)`` where either is not empty, from the Type 1 and
    Type 2 time-phased blocks of EVERY booking of a task that is neither a summary nor a
    milestone — the unassigned one too, which the product and :func:`_refuse_unread_assignments`
    pass over. Read leniently: nothing here refuses the file. ``registry`` and ``sources`` are the
    calendars :func:`read_mspdi` builds — the product's reading — and the ``<Calendar>`` each was
    built from (its UID text; the project's is keyed ``None``, and is ``None`` itself where the
    project calendar was not built); ``references`` each task's ``<CalendarUID>`` elements.

    A PAUSE is judged only on a calendar of an ALLOWED shape, and only on its RECORD — parsed once,
    the one reading of the calendar's XML the judgement makes (lead rulings R-114, R-117:
    :func:`_judged_on`); else the task is WITHHELD where its work pauses. A task with one run of
    work is judged as ever."""
    blocks: dict[int, list[ET.Element]] = {}
    container = root.find("Assignments")
    for element in [] if container is None else container.findall("Assignment"):
        task_uid = _lenient_int(element, "TaskUID")
        task = None if task_uid is None else by_task.get(task_uid)
        if task is None or task.summary or task.milestone:
            continue
        blocks.setdefault(task.uid, []).extend(
            block
            for block in element.findall("TimephasedData")
            if _text(block, "Type") in _WORK_SERIES
        )
    out: dict[int, tuple[_Segments, str]] = {}
    calendars = _calendar_file(root)
    views: dict[int, _Judged | None] = {}
    for uid, found in blocks.items():
        task = by_task[uid]
        judged = _judged_on(
            task, references.get(uid, []), calendars, registry, by_uid, sources, views
        )
        # not judged: no pause of the task is judged, so no calendar is consulted
        calendar, hours = (SchedCalendar(), _DayHours(None)) if judged is None else judged
        segments, withheld = _stoppage(task, found, calendar, hours, allowed=judged is not None)
        if segments or withheld:
            out[uid] = (segments, withheld)
    return out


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
    # the fields no number here is built on, which the product reads (and refuses) all the same
    for tag in _TASK_WHOLE_NUMBERS:
        _int(element, tag, where)
    leveling = _int(element, "LevelingDelay", where) or 0  # a reason's fact, never a field
    slack = _int(element, "TotalSlack", where)
    if slack is not None and _tenths_as_float(slack) is None:
        raise ScheduleError(f"{where} carries a <TotalSlack> too large to be read.")
    for tag in _TASK_SPANS:
        _refuse_unread_span(text(tag), tag, where)
    for tag in _TASK_NUMBERS:
        _refuse_unread_number(text(tag), tag, where)
    _refuse_unread_baseline(element, where)

    values: list[tuple[str, str]] = []
    formats: list[tuple[str, str]] = []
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
        leveling_delay=leveling,
        leveling_delay_format=_lenient_int(element, "LevelingDelayFormat"),
    )


def _read_links(
    raw_links: list[tuple[int, ET.Element]], tasks: dict[int, SchedTask], counts: _Counts
) -> tuple[SchedLink, ...]:
    """Every ``<PredecessorLink>`` as a link, the way ``mspdi.py:930-1029`` reads it: a link of a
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
    withheld: int = 0,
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
    if withheld:
        notes.append(
            f"{_plural(withheld, 'task has', 'tasks have')} recorded work this program cannot "
            "place (a block that cannot be read, that ends before it starts, or that lies outside "
            "the task's start and finish, or a pause in it on a calendar this program cannot read "
            "in full); where the work on "
            f"{'it' if withheld == 1 else 'them'} stopped is not read."
        )
    return tuple(notes)


def read_mspdi(data: bytes, source: str = "") -> Schedule:
    """Read an MSPDI document. ``source`` is a name for citations; it is recorded, never opened.

    Raises :class:`ScheduleError` for a document that cannot be read as a schedule.
    """
    data = bytes(data)
    if len(data) > MAX_SCHEDULE_BYTES:
        # in exact bytes: a size rounded to MB read "64.0 MB" one byte over the 64 MB cap
        raise ScheduleError(
            f"The file is {len(data):,} bytes, larger than the "
            f"{MAX_SCHEDULE_BYTES // (1024 * 1024)} MB ({MAX_SCHEDULE_BYTES:,} bytes) a schedule "
            "may be."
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
    for tag in ("MinutesPerWeek", "DaysPerMonth"):  # the product reads both (``mspdi.py:175-176``)
        _int(root, tag)
    project_start, moved = _anchored_start(stored_start, project_calendar)
    status_text = _text(root, "StatusDate")
    status_known, status = _products_date(status_text)
    _refuse_unread_resources(root, (status or project_start) if status_known else None)
    _refuse_unread_assignments(root)

    definitions = _field_definitions(root)
    counts = _Counts()
    tasks: list[SchedTask] = []
    by_task: dict[int, SchedTask] = {}
    raw_links: list[tuple[int, ET.Element]] = []
    references: dict[int, list[ET.Element]] = {}
    container = root.find("Tasks")
    for element in [] if container is None else container.findall("Task"):
        if _text(element, "IsNull") == "1":  # a blank row, not an activity
            counts.null_rows += 1
            _refuse_unread_blank_row(element)
            continue
        task = _read_task(element, definitions, counts)
        # the task's own <CalendarUID> elements, as written: what a pause is judged on (R-117)
        references[task.uid] = element.findall("CalendarUID")
        if task.uid in by_task:
            raise ScheduleError(f"Unique ID {task.uid} is carried by more than one task.")
        by_task[task.uid] = task
        tasks.append(task)
        raw_links.extend((task.uid, link) for link in element.findall("PredecessorLink"))
    links = _read_links(raw_links, by_task, counts)

    # every calendar a task is scheduled on, beside the project's own (mspdi.py:515-528)
    registry: dict[int, SchedCalendar] = {}
    sources: dict[int | None, str | None] = {None: None if calendar_defaulted else project_uid}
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
        sources[built.uid] = uid_text
    unresolved = sum(
        1 for task in tasks if task.calendar_uid is not None and task.calendar_uid not in registry
    )
    # where each task's recorded work stops: derived, read leniently, refusing nothing (R-83)
    stopped = _worked_segments(root, by_task, registry, by_uid, sources, references)
    tasks = [
        replace(task, segments=stopped[task.uid][0], segments_withheld=stopped[task.uid][1])
        if task.uid in stopped
        else task
        for task in tasks
    ]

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
            withheld=sum(1 for segments, why in stopped.values() if why),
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
    """A stored date as a slide, an Excel column and the DATA drawer show it: ``onepager.mdy``'s
    form and window — two digits for 2000-2068 only, four for every other year — so a cell re-read
    as a list (``onepager.parse_date``) is its own date (lead A189's round-2 ruling: ``3/1/75``
    for 2075 read back as 1975); ``""`` before the first real year, the text as stored when it is
    no date."""
    parsed = _parse_iso(raw)
    if parsed is None:
        return raw
    if parsed.year < _MIN_REAL_YEAR:
        return ""
    if 2000 <= parsed.year <= 2068:
        return f"{parsed.month}/{parsed.day}/{parsed.year % 100:02d}"
    return f"{parsed.month}/{parsed.day}/{parsed.year:04d}"


def _shown_day(schedule: Schedule) -> int:
    """The minutes of the day a duration is shown in (``d``): the file's own declared day, else
    its project calendar's — :func:`display` and :func:`duration_day` read it here, once."""
    return schedule.declared_minutes_per_day or schedule.minutes_per_day


def duration_day(schedule: Schedule, key: str) -> str:
    """The day ``key``'s values are counted in, for a heading — ``"d = 8 h"`` — when ``key`` is a
    duration kind :func:`display` shows in ``d``; ``""`` for every other kind (E-11-F2, lead
    ruling R-91: the day is named to the reader where the figure stands). An elapsed value
    (``ed``) names its own 24-hour day. ``""`` too for a day too long to round to two decimals
    (a declared ``MinutesPerDay`` of 6e27 or more: :func:`_trim` raises): the heading then names
    no day over the values such a day shows (``0 d``: measured), never an HTTP 500 (R34-V2 P1,
    lead ruling R-195)."""
    kind, _unit = _field_of(schedule, key)
    if kind != "duration":
        return ""
    try:
        hours = _trim(Decimal(_shown_day(schedule)) / 60)
    except ArithmeticError:  # a day past what two decimals can hold: no day named, never a 500
        return ""
    return f"d = {hours} h"


def _show_duration(schedule: Schedule, task: SchedTask, key: str, raw: str, unit: str) -> str:
    per_day = _shown_day(schedule)
    if unit == "tenths":
        try:
            tenths = int(raw)
        except ValueError:
            return raw
        return f"{_trim(Decimal(_tenths_to_minutes(tenths)) / per_day)} d"
    minutes = _signed_span_minutes(raw)
    if minutes is None:
        return raw
    stored = None if unit == "work" else dict(task.duration_formats).get(key)
    try:
        code = None if stored is None else int(stored)
    except ValueError:  # a format that is no code: the value is shown as stored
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


def select(schedule: Schedule, mapping: FieldMapping) -> Selection:
    """The tasks whose include flag is stored true, with their swimlane text.

    Nothing is selected until ``mapping`` names a swimlane field and a flag field this file
    defines — never "every task". A flagged summary is selected (it is drawn over its own dates),
    all but one. A flagged task is left out, and listed in :attr:`Selection.left_out`, when it has
    no swimlane value (``lane``), no stored start or finish (``undated``), is inactive
    (``inactive``), has no name (``nameless``: the file stores none — the reader's "Task N" is no
    name, and a name of white space alone reads as none), a stored finish before its start
    (``reversed``), or is the project summary task (``project``). It is listed once per reason
    that applies, the reasons in that order and the tasks of each in file order — the order in
    which this function's sentences named them before LODESTAR 2.5.

    The project summary task is Unique ID 0 — the rule by which this reader, like the product's
    importer, makes it a summary (:func:`_read_task`; ``importers/mspdi.py``) — never a name: its
    name is often the schedule's Title (the converter writes it so). It is never drawn and its
    name is never listed, ``""`` under every reason, so the Title enters no selection, document or
    export by it (CONTRACT G51, the operator's ruling 13: "(a), leave task 0 out"; G35).
    Unflagged, it is not selected and not listed, as any unflagged task.
    """
    by_key = {field.key: field for field in schedule.fields}
    lane = by_key.get(mapping.lane)
    include = by_key.get(mapping.include)
    if lane is None or include is None or include.kind not in {"flag", "bool"}:
        return Selection((), (), (), False)
    chosen: list[SchedTask] = []
    lanes: list[str] = []
    left: dict[str, list[tuple[int, str]]] = {reason: [] for reason in LEFT_OUT_REASONS}
    for task in schedule.tasks:
        stored = value(task, include.key)
        if not (
            _stored_true(stored) if include.kind == "flag" else stored.lower() in {"1", "true"}
        ):
            continue
        lane_text = display(schedule, task, lane.key)
        start, finish = task.start, task.finish
        project = task.uid == 0  # the project summary task: the reader's own rule (summary)
        reasons = [
            reason
            for reason, applies in (
                ("lane", not lane_text),
                ("undated", start is None or finish is None),
                ("inactive", not task.active),
                ("nameless", not value(task, "std:Name")),
                ("reversed", start is not None and finish is not None and finish < start),
                ("project", project),
            )
            if applies
        ]
        name = "" if project else value(task, "std:Name")
        for reason in reasons:
            left[reason].append((task.uid, name))
        if not reasons:
            chosen.append(task)
            lanes.append(lane_text)
    left_out = tuple(
        (uid, name, reason) for reason in LEFT_OUT_REASONS for uid, name in left[reason]
    )
    return Selection(tuple(chosen), tuple(lanes), left_out, True)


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
