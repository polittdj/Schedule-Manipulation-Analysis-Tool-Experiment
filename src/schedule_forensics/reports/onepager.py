"""The One-Pager: an Excel list laid out as a swimlane timeline on ONE 16:9 slide.

The operator keeps a plain workbook — column A the swimlane name, column B the task or milestone
name, column C the **start** date, column D the **finish** date, column E **complete** (the layout
since 2026-09-29, ADR-0539: a row whose start and finish are the same day, or that carries only
one of them, is a **milestone**; otherwise it is an **activity**) — and wants the PowerPoint
one-pager that list implies: one tinted band per swimlane, a bar or diamond per row labelled with
its name and its dates (a bar's start and finish, a diamond's one date — ADR-0545), a month/year
header with dotted month lines, a red line at the data date, and a legend. The OLDER layout
(ADR-0446/0524: C the date — a single date or an ``A - B`` range — and D a status word) is
still read, and a sheet in it is NAMED as such (:func:`detect_layout`). Since
ADR-0545 a sheet whose header row heads column B "Unique ID" carries each task's own id there and
every other column one to the right (:func:`has_uid_column`); a list without that header reads
exactly as it always did. This module is the whole of that computation:

* :func:`parse_rows` reads the rows :func:`schedule_forensics.reports.xlsx_read.read_xlsx` hands
  back (every cell a string) and classifies each one — or reports, by row number, why it could
  not. Nothing is guessed silently: a row with an unreadable date is SKIPPED AND NAMED, a
  swimlane spelled two ways is merged AND NAMED, a missing swimlane cell inherits the one above
  AND IS NAMED. The example workbook this was built against carries all three.
* :func:`build_layout` places everything in **logical points on a 960 x 540 slide** (13.333 x
  7.5 in at 72 pt/in, so one unit is one point and 12,700 EMU). The browser paints that geometry
  as an SVG through a ``viewBox`` (``static/onepager.js``) and the .pptx export paints it as
  native shapes (:mod:`schedule_forensics.reports.pptx`) — ONE layout, two painters, which is
  what makes the page an honest preview of the slide and the layout testable without a browser.

Dates: the tool never invents one. A hand-typed ``05/2026`` (month only) spans the month; a
year typed with exactly TWO digits is 2000-2068 for ``00``-``68`` and 1969-1999 for ``69``-``99``,
in every spelling (``3/1/75`` and ``1-Mar-75`` are both 1975), and any other year token is the year
it spells (``3/1/0026`` is the year 26, as ``0026-03-01`` is — LODESTAR 2.7, debt B); a label
(:func:`mdy`) writes four digits for a year outside 2000-2068 (verify F7: the pivot's own
window, so a label reads back as its own date). An Excel date typed into a
General-formatted cell arrives as its serial (``46310``) and is recognised by range. Anything else
is a problem row, not a default.

The status column — E in the current layout, D in the older one (ADR-0524) — is an optional
STATUS word saying whether the item is complete — :func:`read_completion`. Its notes travel apart
from the parser's (``OnePagerDoc.completion_notes``) and name the column the sheet actually used.
Row numbers are the rows Excel shows: :func:`parse_numbered_workbook` takes them from
``read_xlsx_numbered``. Every item carries a stable KEY (:func:`item_keys`) the operator's logic
links (:mod:`schedule_forensics.reports.onepager_links`) refer to — its Unique ID's when the sheet
gives it one that identifies it (:func:`usable_uids`), else its swimlane and name.
"""

from __future__ import annotations

import calendar
import datetime as dt
import hashlib
import math
import re
from collections.abc import Callable, Iterable, Mapping, Sequence
from dataclasses import asdict, dataclass, field, fields, replace
from decimal import Decimal
from functools import lru_cache
from typing import TYPE_CHECKING, Any, Generic, Protocol, TypeVar

from schedule_forensics.reports import onepager_metrics as om
from schedule_forensics.reports.onepager_links import (
    HAND_KEY_RE as HAND_KEY_RE,
)
from schedule_forensics.reports.onepager_links import (
    Anchor,
    Grid,
    Link,
    Obstacle,
    PlacedLink,
    route_links,
)
from schedule_forensics.reports.onepager_splits import (
    DOTS_MIN,
    Pieces,
    Run,
    SplitBar,
    done_day,
    done_days,
    opens_on_resumed_work,
    piece_done,
    split_x,
    stretches,
)
from schedule_forensics.reports.tableset import Cell, Table, TableSet

if TYPE_CHECKING:  # for the checker only: no run-time import of either
    from schedule_forensics.reports.onepager_tiers import Tier
    from schedule_forensics.reports.schedule_read import FieldMapping, Schedule

# ── intake ────────────────────────────────────────────────────────────────────────────────────

#: Excel stores a date as days since 1899-12-30; a bare number in this range (1954..2119) in the
#: date column is one — the example workbook has two, typed into General-formatted cells.
_SERIAL_RE = re.compile(r"^\d{4,6}(?:\.\d+)?$")
_SERIAL_RANGE = (20000.0, 80000.0)
_EXCEL_EPOCH = dt.date(1899, 12, 30)
_MDY_RE = re.compile(r"^(\d{1,2})/(\d{1,2})/(\d{2}|\d{4})$")
_MY_RE = re.compile(r"^(\d{1,2})/(\d{4})$")
_ISO_RE = re.compile(r"^(\d{4})-(\d{1,2})-(\d{1,2})$")
#: Spelled-out forms a hand-typed cell may carry; ``%d``-less entries are month-only. ``%y`` reads
#: two digits with the same 1969-2068 pivot as :func:`_year` (:data:`PIVOT_19XX`); ``%Y`` four.
_TEXT_FORMATS = (
    "%d-%b-%y",
    "%d-%b-%Y",
    "%b %d, %Y",
    "%b %d %Y",
    "%d %b %Y",
    "%B %d, %Y",
    "%d %B %Y",
    "%b-%y",
    "%b %Y",
    "%B %Y",
)
#: A range separator: a spaced dash of any kind, ``to`` / ``through`` / ``thru``, or an unspaced
#: en/em dash (those never appear inside a date).
_SPLIT_RE = re.compile(
    r"\s+(?:-|\u2013|\u2014|to|through|thru)\s+|\s*[\u2013\u2014]\s*", re.IGNORECASE
)
_HEADER_RE = re.compile(r"swim|lane|task|milestone|activity|date|name|finish|start", re.IGNORECASE)

#: The two sheet layouts (ADR-0539). START_FINISH is the current one — A swimlane · B item ·
#: C start · D finish · E complete; DATE_STATUS the older ADR-0446/0524 one — A · B · C a date or
#: a range · D a status word.
START_FINISH = "start-finish"
DATE_STATUS = "date-status"
#: The two layouts' names, as the page and the upload's layout choice say them.
LAYOUT_NAMES = {
    START_FINISH: "C start · D finish · E complete",
    DATE_STATUS: "the older C date-or-range · D status",
}
#: Column D's HEADER is the only header cell that decides the layout (a C or E heading is too
#: often a comment column or a "Start - Finish" range to be trusted alone): a finish word is the
#: current layout, a status word the older one — whole words only ("Pending" is not "end"). A
#: date word makes a header a finish too, so "Complete By" / "Complete Date" / "Planned Complete"
#: say BOTH and decide nothing: column D's content decides them.
_FINISH_HEAD_RE = re.compile(
    r"\b(?:finish|end|due|by|date|target|forecast|planned|deadline|ecd|eta)\b", re.IGNORECASE
)
_STATUS_HEAD_RE = re.compile(r"\b(?:status|complete|completed|done|state)\b|%", re.IGNORECASE)
#: Header words that mark a row as a header when they fill D or E EXACTLY (never as substrings:
#: a first data row whose status reads "Complete" is not a header — its C or D holds a date).
_HEADER_WORDS = frozenset(
    {
        "start",
        "start date",
        "begin",
        "finish",
        "finish date",
        "end",
        "end date",
        "due",
        "due date",
        "status",
        "complete",
        "completed",
        "complete?",
        "% complete",
        "percent complete",
        "done",
        "state",
    }
)
#: Placeholders that say nothing about the layout — in either reading.
_NEUTRAL = frozenset({"tbd", "tba", "n/a", "na", "none", "-", "\u2013", "\u2014", "?", "--"})

# ── the Unique-ID column (ADR-0545) ───────────────────────────────────────────────────────────

#: Typographic twins a paste from Word or PowerPoint brings: every dash to a hyphen, every curly
#: quote to its straight form, zero-width characters and the soft hyphen dropped. A hyphen and a
#: SPACE stay different — only what a reader cannot tell apart on the page folds. (The compare's
#: ADR-0524 table, moved here so a Unique ID folds the way a name does.)
_TYPO = str.maketrans(
    {
        **dict.fromkeys("\u2010\u2011\u2012\u2013\u2014\u2015\u2212\ufe58\ufe63\uff0d", "-"),
        **dict.fromkeys("\u2018\u2019\u201a\u201b\u2032", "'"),
        **dict.fromkeys("\u201c\u201d\u201e\u201f\u2033", '"'),
        **dict.fromkeys("\u200b\u200c\u200d\u2060\ufeff\u00ad"),
    }
)
#: Column B's HEADER, folded to its letters and digits, when the column holds each task's Unique
#: ID (operator request 2026-11-30): "Unique ID", "UID", "ID", "Task ID", "Activity ID".
_UID_HEADS = frozenset({"uniqueid", "uid", "id", "taskid", "activityid"})
#: ...as a sentence names them.
UID_HEADS_TEXT = "Unique ID, UID, ID, Task ID or Activity ID"
#: A heading that says its column holds DATES. A sheet whose column B is headed "Activity ID" and
#: whose column C is headed "Start" is a list WITHOUT the Unique-ID column — B is its name column
#: (the plan attack's counter-example: 2.1 drew it, so 2.2 must). ONE vocabulary with the layout
#: detector: every word :data:`_FINISH_HEAD_RE` takes for a date heading in column D is one here
#: (but "by", which says who as often as when), and so are the start words and the schedule's
#: own names for a date column — Planned, Plan, Forecast, Actual, Baseline, Target. Without
#: those six a 2.1 list headed "Task ID · Planned · Forecast" was left to the CONTENT of column
#: C, which keeps the Unique-ID reading at a tie and on one stray word: the list was drawn as
#: items NAMED after its dates (the re-check of 2026-12-01). Whole words only — "Explanation"
#: holds "plan" and heads a column of names.
_DATE_HEAD_RE = re.compile(
    r"\b(?:start|begin|date|dates|finish|end|due|deadline|when|ecd|eta"
    r"|planned|plan|forecast|actual|baseline|target)\b",
    re.IGNORECASE,
)
_UID_WHOLE_RE = re.compile(r"^([0-9]+)\.0+$")
_UID_FLOAT_RE = re.compile(r"^[0-9]+\.[0-9]+$")
#: Excel shows at most 15 significant digits; a decimal stored with more is a binary-float
#: artefact (``1.1`` is stored as ``1.1000000000000001``), never what was typed.
_UID_ARTEFACT_DIGITS = 16
#: The header row the page tells the operator to add when a sheet with no header reads as nothing.
UID_HEADER_TEXT = "Swimlane Name · Unique ID · Task · Start · Finish · Complete"
#: How every remedy sentence begins (:func:`uid_remedy_of` finds one by it).
UID_REMEDY_LEAD = "no row could be read and "
#: The sentence a sheet gets when its first row is NOT a header, no row of it could be read and
#: its columns have the shape of a Unique-ID list (a name in C, a date in D): without the header
#: the reader cannot tell column B's ids from task names, so it says how to settle it — never
#: guesses. (A sheet WITH a header row that declares no such column: :func:`_uid_remedy`.)
UID_REMEDY = (
    f"{UID_REMEDY_LEAD}the sheet's first row is not a header row — if column B holds each "
    f"task's Unique ID, make its first row {UID_HEADER_TEXT} (or download the template) so the "
    "other columns are read one to the right"
)


def uid_remedy_of(notes: Sequence[str]) -> str:
    """The remedy sentence among a sheet's notes (:data:`UID_REMEDY`, or the one a sheet WITH a
    header row gets) — ``""`` when the sheet was told none. What the upload repeats in its
    message: the empty page lists only the rows it skipped."""
    return next((n for n in notes if n.startswith(UID_REMEDY_LEAD)), "")


def uid_text(cell: str) -> str:
    """A Unique-ID cell as the page prints it: trimmed; a whole number without the ``.0`` a
    float writer gives it (``101.0`` is ``101``); a binary-float artefact in its shortest form
    (``1.1000000000000001``, as Excel stores 1.1, is ``1.1``). Anything else — ``A-12``,
    ``1.10`` (an outline id is not a number), ``007`` — is the cell's own text."""
    t = cell.strip()
    whole = _UID_WHOLE_RE.match(t)
    if whole:
        return whole.group(1)
    if _UID_FLOAT_RE.match(t) and len(t.replace(".", "").lstrip("0")) >= _UID_ARTEFACT_DIGITS:
        short = repr(float(t))
        if re.fullmatch(r"[0-9]+\.[0-9]+", short):
            return short[:-2] if short.endswith(".0") else short
    return t


def read_uid(cell: str) -> str:
    """A Unique-ID cell read AS AN ID: :func:`uid_text`'s form — or ``""`` when the cell names
    no task: blank, one of the placeholders this reader knows (:data:`_NEUTRAL` — ``N/A``,
    ``TBD``, a dash, ``?``), or an Excel error value (``#N/A`` where a lookup failed, ``#REF!``
    — anything that starts with ``#``). Such a cell is the SAME text on unrelated rows, so read
    as an id it would make one task of two (the review of 2026-12-01: a failed lookup in each
    list drew a 203-day slip between two tasks that share nothing). The row is named in the
    sheet's notes and followed by its swimlane and name, exactly as a blank cell is."""
    t = uid_text(cell)
    return "" if t.casefold() in _NEUTRAL or t.startswith("#") else t


def uid_key(uid: str) -> str:
    """The form two Unique IDs are COMPARED in (never printed): :func:`uid_text`'s, then folded
    as a name is — typographic twins, whitespace collapsed, case — and an all-digit id without
    its leading zeros, so a numeric ``7``, the text ``7``, ``7.0`` and ``07`` are one id while
    ``1.1`` and ``1.10`` stay two."""
    t = " ".join(uid_text(uid).translate(_TYPO).split()).casefold()
    if t.isascii() and t.isdigit():
        return t.lstrip("0") or "0"
    return t


def twin_lane_key(lane: str) -> str:
    """A swimlane's key with its typographic twins folded — the compare's swimlane key."""
    return _lane_key(lane.translate(_TYPO))


def twin_name_key(name: str) -> str:
    """An item name's key: typographic twins folded, whitespace collapsed, case folded."""
    return " ".join(name.translate(_TYPO).split()).casefold()


@dataclass(frozen=True)
class _Cols:
    """The column letters a sheet's sentences name — the start (or the older layout's date)
    column, the finish (or status) column and the complete column: C, D and E, or one to the
    right when column B is the Unique ID — and the header row its remedy sentence spells."""

    c: str = "C"
    d: str = "D"
    e: str = "E"
    head: str = "Swimlane · Task · Start · Finish · Complete"


_COLS = _Cols()
_UID_COLS = _Cols("D", "E", "F", "Swimlane · Unique ID · Task · Start · Finish · Complete")


def layout_name(layout: str, uid_column: str = "") -> str:
    """A layout's name with the letters the sheet used: :data:`LAYOUT_NAMES`' for a list without
    the Unique-ID column, one letter to the right (``D start · E finish · F complete``) with it."""
    cols = _UID_COLS if uid_column else _COLS
    if layout == START_FINISH:
        return f"{cols.c} start · {cols.d} finish · {cols.e} complete"
    return f"the older {cols.c} date-or-range · {cols.d} status"


def older_layout_note(uid_column: str = "") -> str:
    """:data:`OLDER_LAYOUT_NOTE`, naming the columns a sheet with the Unique-ID column used."""
    cols = _UID_COLS if uid_column else _COLS
    return (
        f"read as the OLDER layout — column {cols.c} the date (one date, or a range such as "
        f"04/20/2027 - 06/20/2027) and column {cols.d} the status; the current layout is "
        f"{layout_name(START_FINISH, uid_column)} (download the template)"
    )


#: Column D: a status that STARTS with one of these words is complete, whatever follows it
#: ("Complete (late)", "Finished Late", "Completed 3/1/27") — the operator types status words.
_DONE_LEAD = ("complete", "completed", "done", "finished", "closed", "closeout")
_DONE_EXACT = frozenset(
    {"yes", "y", "x", "true", "\u2713", "\u2714", "\u2611", "\u2705", "\u221a"}
    | {"achieved", "met", "accomplished", "delivered"}
)
#: ...and a status that starts with one of these is known to be NOT complete (never named).
_OPEN_LEAD = (
    "in progress",
    "in-progress",
    "inprogress",
    "started",
    "ongoing",
    "active",
    "open",
    "pending",
    "planned",
    "scheduled",
    "underway",
    "on hold",
    "hold",
    "late",
    "delayed",
    "behind",
    "at risk",
    "on track",
    "in work",
    "wip",
    "tbd",
    "future",
)
_OPEN_EXACT = frozenset({"n", "false", "n/a", "na", "none", "-", "\u2013", "\u2014"})
#: A negation is never complete: "Not Complete", "No", "Not Yet Started", "Incomplete".
_NEGATION_RE = re.compile(r"^(?:not|no)\b|^(?:in|un|non)[\s-]?complet")
_PERCENT_RE = re.compile(r"^(\d+(?:\.\d+)?)\s*%")


def _leads(text: str, words: tuple[str, ...]) -> bool:
    """``text`` IS one of ``words`` or starts with one followed by a non-letter — so "Completely
    blocked" is never read as "Complete", and "Complete (late)" still is."""
    return any(text == w or (text.startswith(w) and not text[len(w)].isalnum()) for w in words)


def read_completion(text: str) -> tuple[bool, bool]:
    """The completion cell (column E; D in the older layout) -> ``(complete, recognised)``.
    Blank, a negation, a percent below 100 or a known open status is ``(False, True)``; a
    completion status ``(True, True)``; anything else — an unknown word, a bare number, a date —
    is ``(False, False)``: drawn as not complete, and NAMED by the caller so the operator can see
    the word this reader did not know."""
    t = " ".join(text.split()).casefold().strip(" .!;:,")
    if not t:
        return False, True
    if _NEGATION_RE.match(t):
        return False, True
    pct = _PERCENT_RE.match(t)
    if pct:
        return float(pct.group(1)) >= 100.0, True
    if t in _DONE_EXACT or _leads(t, _DONE_LEAD):
        return True, True
    if t in _OPEN_EXACT or _leads(t, _OPEN_LEAD):
        return False, True
    return False, False


#: The two-digit years that read in the 1900s (LODESTAR 2.7, build 2, debt B; the operator's
#: ruling of 2026-12-20): ``69``-``99`` are 1969-1999 and ``00``-``68`` are 2000-2068 — the pivot
#: Python's ``%y`` already reads with, so ``3/1/75`` and ``1-Mar-75`` are one year (1975).
PIVOT_19XX = 69


def _year(text: str) -> int:
    """A year TOKEN as typed -> the year: a century is added only to a token of exactly two
    digits (:data:`PIVOT_19XX`); any other token is the year it spells — ``0026`` is the year 26,
    never 2026 (until LODESTAR 2.7 the VALUE decided, so ``3/1/0026`` read as 2026 while
    ``0026-03-01`` read as the year 26)."""
    n = int(text)
    if len(text) != 2:
        return n
    return n + (1900 if n >= PIVOT_19XX else 2000)


#: MS Project's own text forms, as a paste from its grid arrives in Excel (ADR-0539): a leading
#: weekday (``Mon 9/1/26``) — CHECKED against the date, never just dropped — a trailing time of
#: day (``9/1/26 8:00 AM``), ``Sept`` for ``Sep``, and a period after a month abbreviation.
_WEEKDAY_RE = re.compile(
    r"^(mon|tue|tues|wed|thu|thur|thurs|fri|sat|sun)[a-z]*\.?,?\s+(?=\S)", re.IGNORECASE
)
_TIME_RE = re.compile(r"\s+\d{1,2}:\d{2}(?::\d{2})?\s*(?:[ap]\.?m\.?)?$", re.IGNORECASE)
_SEPT_RE = re.compile(r"\bsept\b\.?", re.IGNORECASE)
_ABBR_DOT_RE = re.compile(r"\b(jan|feb|mar|apr|jun|jul|aug|sep|oct|nov|dec)\.", re.IGNORECASE)
_WEEKDAYS = ("mon", "tue", "wed", "thu", "fri", "sat", "sun")


#: The dates a slide can draw (R-110 N3; the bound is the ruled one, R-180 Q9: the calendar's first
#: and last YEAR are left out). The layout's span is whole months round the data, joined by the data
#: date when that lies within 183 days of the data (:func:`plot_window`) — so the calendar's ends
#: are not where a span runs out of room: rows of 0001-07-03 … 05 plot and draw, and so do rows of
#: 9998-12-27 … 31 (measured before R4). What fails is date arithmetic that leaves the calendar:
#: plot_window's reach test (``lo - 183 days`` below 0001-07-03, ``hi + 183 days`` past 9999-07-01)
#: and the year band's Jan 1 of the NEXT year for any plotted day of 9999 — and then the page, its
#: state and every export answered HTTP 500 until the date was cleared. A date outside these two is
#: refused by name where it enters: a list's or a risk register's row, the date window, the data
#: date (typed, proposed, restored; a schedule's status date), a record, a schedule. The data date
#: is bounded too: the span widens to it within about six months of the data, so data ending
#: 9998-12-31 and a data date in 9999-06 laid the year band into year 10000 (ATTACK-R A-2,
#: measured). Default words: :data:`OUTSIDE_DRAWN`.
FIRST_DRAWN = dt.date(2, 1, 1)
LAST_DRAWN = dt.date(9998, 12, 31)
OUTSIDE_DRAWN = "a slide draws dates from 0002-01-01 to 9998-12-31 only"


def can_draw(*days: dt.date) -> bool:
    """Whether a slide can draw every one of ``days`` (:data:`FIRST_DRAWN` … :data:`LAST_DRAWN`).
    Checked where a read date BECOMES something drawn — never inside :func:`parse_date`, which
    also tells a header from a data row (a far date is still a date there)."""
    return all(FIRST_DRAWN <= day <= LAST_DRAWN for day in days)


def parse_date(text: str) -> tuple[dt.date, dt.date] | None:
    """One date token -> the ``(first, last)`` day it denotes, or ``None`` if it is not a date.

    A day is ``(d, d)``; a month-only token (``05/2026``, ``Jan 2027``) is the whole month. MS
    Project's pasted forms read too (:data:`_WEEKDAY_RE`): a weekday that does not match the date
    it prefixes makes the token unreadable — a contradiction is never resolved by picking a side.
    """
    t = text.strip().rstrip(".")
    if not t:
        return None
    weekday = _WEEKDAY_RE.match(t)
    if weekday:
        t = t[weekday.end() :]
    t = _TIME_RE.sub("", t)
    t = _ABBR_DOT_RE.sub(r"\1", _SEPT_RE.sub("Sep", t)).strip().rstrip(".")
    span = _parse_date_core(t)
    if (
        weekday
        and span is not None
        and (span[0] != span[1] or _WEEKDAYS[span[0].weekday()] != weekday.group(1)[:3].lower())
    ):
        return None
    return span


def _parse_date_core(t: str) -> tuple[dt.date, dt.date] | None:
    if not t:
        return None
    if _SERIAL_RE.match(t):
        n = float(t)
        if _SERIAL_RANGE[0] <= n <= _SERIAL_RANGE[1]:
            d = _EXCEL_EPOCH + dt.timedelta(days=int(n))
            return (d, d)
        return None
    m = _MDY_RE.match(t)
    if m:
        try:
            d = dt.date(_year(m.group(3)), int(m.group(1)), int(m.group(2)))
        except ValueError:
            return None
        return (d, d)
    m = _ISO_RE.match(t)
    if m:
        try:
            d = dt.date(int(m.group(1)), int(m.group(2)), int(m.group(3)))
        except ValueError:
            return None
        return (d, d)
    m = _MY_RE.match(t)
    if m:
        month, year = int(m.group(1)), int(m.group(2))
        if not 1 <= month <= 12 or year < dt.MINYEAR:
            return None  # "1/0000" is not a date (and never a 500 — ADR-0539)
        return (dt.date(year, month, 1), dt.date(year, month, calendar.monthrange(year, month)[1]))
    for fmt in _TEXT_FORMATS:
        try:
            d = dt.datetime.strptime(t, fmt).date()
        except ValueError:
            continue
        if "%d" not in fmt:
            last = calendar.monthrange(d.year, d.month)[1]
            return (d.replace(day=1), d.replace(day=last))
        return (d, d)
    return None


def _span_parts(text: str) -> list[str]:
    """The date tokens of one cell: one for a date, two for an ``A - B`` range."""
    t = text.strip()
    parts = [p for p in _SPLIT_RE.split(t) if p.strip()]
    if len(parts) == 1 and "-" in t and "/" in t and not re.search(r"[A-Za-z]", t):
        parts = [p for p in t.split("-") if p.strip()]  # ``1/1/27-2/2/27`` typed without spaces
    return parts


def is_range(text: str) -> bool:
    """Whether a cell is typed as an ``A - B`` range (two date tokens) rather than one date."""
    return len(_span_parts(text)) == 2


def parse_span(text: str) -> tuple[dt.date, dt.date] | None:
    """One date cell -> ``(start, finish)``: a single day is a milestone (``start == finish``); an
    ``A - B`` range is an activity from A's first day to B's last day; a lone month-only token
    spans that month. ``None`` when the cell is not a date at all."""
    parts = _span_parts(text)
    if len(parts) == 1:
        return parse_date(parts[0])
    if len(parts) == 2:
        a, b = parse_date(parts[0]), parse_date(parts[1])
        if a is None or b is None:
            return None
        return (a[0], b[1])
    return None


#: The fields an item and a document had in LODESTAR 2.4 — a repr prints them every time, as the
#: dataclass repr printed them; each field 2.5 adds is printed only while it holds something
#: other than its default (:func:`_repr_since_2_4`).
_ITEM_FIELDS_2_4 = ("lane", "name", "start", "finish", "row", "complete", "key", "uid")
_DOC_FIELDS_2_4 = (
    "source",
    "sheet",
    "items",
    "problems",
    "notes",
    "completion_notes",
    "layout",
    "status_column",
    "layout_note",
    "rows",
    "forced_layout",
    "uid_column",
)


def _repr_since_2_4(obj: Any, kept: tuple[str, ...]) -> str:
    """``obj``'s repr as the dataclass repr writes it, over: each field named in ``kept`` (the
    ones LODESTAR 2.4 printed); a later field only while it holds something other than its
    default — so an Excel list's item and document print exactly as they did — and never a field
    marked ``repr=False``: a document's schedule and its digest (CONTRACT G36: a repr reaches
    assertion messages and logs)."""
    shown = [
        f"{f.name}={getattr(obj, f.name)!r}"
        for f in fields(obj)
        if f.repr and (f.name in kept or getattr(obj, f.name) != f.default)
    ]
    return f"{type(obj).__qualname__}({', '.join(shown)})"


@dataclass(frozen=True)
class OnePagerItem:
    """One row of the list — or one task of a schedule: a milestone when the schedule marks it
    one, else (every Excel list) when ``start == finish``; otherwise an activity.

    ``complete`` is the status column read by :func:`read_completion`: ``None`` when the sheet
    has no status column at all — which is not the same as ``False``, "the sheet says it is not
    complete". ``key`` is the item's stable identity for logic links (:func:`item_keys`); empty
    on an item built outside a parsed document, where the layout derives it on demand. ``uid`` is
    the row's Unique ID as the sheet gives it (:func:`read_uid`; ``""`` — the sheet has no such
    column, or the cell is blank or holds a placeholder or an error value). It is what the sheet
    SAYS, kept even when it repeats: whether it identifies the row is :func:`usable_uids`' to
    say, never this field's truthiness.

    What a SCHEDULE's task adds (LODESTAR 2.5; each default says nothing, so an Excel list's item
    is what it was — and prints as it did): ``percent``, the task's stored % complete (``None``:
    the list says nothing); ``shape``, ``"task"`` or ``"milestone"`` as the file's Milestone field
    says (``""``: the dates decide, as for every Excel list) — a task the file marks Milestone is
    one whatever its dates, a Summary too, and a ``"task"`` whose dates fall on one day is a bar,
    never a diamond (CONTRACT G28); ``extras``, each selected field as ``(field KEY, shown
    value)``, its label standing once in :attr:`OnePagerDoc.extra_fields`; ``slack_days``, the
    driving slack to the pair's target AS SHOWN, two decimals (``None``: not on its path);
    ``done_part``, the share of the task's own Start-to-Finish span, in wall-clock time measured
    in exact microseconds (a stored fraction of a second to its sixth digit: the reader drops a
    seventh and later digit, E-09-F1), that the file's stored Stop says is done — MS Project's
    Gantt progress bar ends at Stop (CONTRACT ruling 24, the operator's "At the Stop date") —
    ROUNDED TO WHOLE DRAWN DAYS (the operator's "round it to whole days for now": ``k / days``
    of the bar's calendar days, half up, to six places), so this is the part of the bar a slide
    shades: set for a task, no milestone, with ``0 < percent <= 100`` whose share
    rounds to at least one day (``1.0`` for a complete one: the whole bar), ``None`` for
    a task in progress whose file stores no Stop (LAW 2: no guess), whose share rounds to no day
    or whose ``k / days`` rounds to nothing at six places, and for every Excel list's item. On a
    task with ``pieces`` the done day is never before the day a piece that was over by the Stop
    ended; where that is the bar's first day the part is the least six places can say, 0.000001
    (LODESTAR 2.9). A SUMMARY's ends (3.1.0, ADR-0598) at the file's status date, or at the first
    day work under it was left undone, in place of its Stop; to 3.0.0 it had none at any percent.

    ``file`` (LODESTAR 2.7, build 2, item 9): the name of the schedule the task came from, as a
    Timeline drawn from SEVERAL schedules shows it (``Schedule.mpp``, a second file of the same
    name ``Schedule.mpp (2)``) — set only on such a Timeline's merged document, ``""`` on every
    other item, so a one-file document is what it was. It goes in the tables and the Excel
    export, never on a bar's label.

    ``manual`` (LODESTAR 2.8, build 3, item 8): an item ADDED BY HAND on the Timeline — no file
    holds it: its key is ``m{n}`` (:func:`hand_key`), its Unique ID empty, its ``file``
    :data:`HAND_FILE`, its ``row`` 0 (no sheet has it). ``False`` on every item of a file, so
    such an item is what it was — and prints as it did.

    ``parent`` (LODESTAR 2.9, R-A193-22): the Unique ID of the nearest flagged SUMMARY task this
    task stands under in the outline of its own file, looked past the summaries nobody flagged;
    ``""`` under none, and on every item no schedule gave. It draws nothing: the slide's order
    reads it (:func:`waterfall`), so a summary bar stands above the tasks it sums.

    ``pieces`` (LODESTAR 2.9, R-A193-5): where the schedule's own work records say the task was
    WORKED, as ``(start, finish)`` dates in order — two or more, the first starting at the item's
    start and the last ending at its finish; two may touch on one date. ``()`` for a task worked
    in one run, one whose records could not be read, a summary, a milestone, an Excel list's item
    and a hand item."""

    lane: str
    name: str
    start: dt.date
    finish: dt.date
    row: int
    complete: bool | None = None
    key: str = ""
    uid: str = ""
    percent: float | None = None
    shape: str = ""
    extras: tuple[tuple[str, str], ...] = ()
    slack_days: Decimal | None = None
    done_part: float | None = None
    file: str = ""
    manual: bool = False
    parent: str = ""
    pieces: tuple[tuple[dt.date, dt.date], ...] = ()

    @property
    def milestone(self) -> bool:
        return self.shape == "milestone" or (not self.shape and self.start == self.finish)

    def __repr__(self) -> str:
        return _repr_since_2_4(self, _ITEM_FIELDS_2_4)


@dataclass(frozen=True)
class SlackInfo:
    """A Compare document's driving-slack state (CONTRACT G23). The PAIR's, held as identical
    copies in both documents: ``target``, the target's Unique ID (``None``: none set), and the two
    switches, ``show_slack`` ("show driving slack") and ``show_change`` ("show the change from
    PRIOR"). Then this document's own derivation: ``target_name``, the target's stored name while
    it is a DRAWN row of this document (``""`` otherwise: an undrawn target's name never leaves —
    G49); ``per_day``, the project calendar's minutes per day the slack is counted in
    (``SlackTable.per_day``); ``refusal``, ``""`` or the KIND of a refusal
    (``SlackUnavailable.kind``) — never its sentence; ``notes``, the ``(kind, count)`` pairs of
    ``SlackTable.note_kinds`` — never sentences (``schedule_slack.note_sentence`` writes them)."""

    target: int | None
    show_slack: bool
    show_change: bool
    target_name: str
    per_day: int
    refusal: str
    notes: tuple[tuple[str, int], ...]


@dataclass(frozen=True)
class OnePagerDoc:
    """A parsed workbook: the items, plus every row-level decision the parser made, by name.

    ``completion_notes`` are the status column's (the words it could not read) — kept apart from
    ``notes``. ``layout`` is the sheet layout the parser read (:data:`START_FINISH` or
    :data:`DATE_STATUS`) and ``status_column`` the letter of the column that carries the status
    (E, or D in the older layout; ``""`` when the sheet has none) — every sentence about
    completion names THAT column. ``layout_note`` states the layout when there is something to
    state (the older layout read from real evidence, a majority decision, a choice at upload).
    ``uid_column`` is the letter of the Unique-ID column the sheet's header declared (``"B"``;
    ``""`` for a list without one — ADR-0545): with it, every other column sits one to the right,
    so ``status_column`` is F (E in the older layout).

    What a document DERIVED from a schedule adds (LODESTAR 2.5; every default says nothing, so an
    Excel list's document is what it was — and prints as it did): ``derived``, ``"schedule"``
    (``""``: an Excel list); ``extra_fields``, ``(field key, label)`` of each extra field selected;
    ``left_out``, ``(Unique ID, kind)`` of each flagged task the selection left out, one per task
    and reason — never a name (CONTRACT G35); ``mapping``, the field mapping it was derived with;
    ``slack``, the driving-slack state (:class:`SlackInfo`: a Compare document's only); and
    ``schedule``, the schedule it was derived from — held so it can be derived again, and NEVER
    compared, hashed or printed: equality and every cache key go by ``schedule_digest``, the
    SHA-256 of the uploaded bytes, which is never printed either (G36). After a restore the
    schedule is ``None`` and the digest ``""``.

    ``files`` (LODESTAR 2.7, build 2, item 9): the shown names of the schedules a Timeline drawn
    from SEVERAL schedules merges, in their order — set only on that merged document
    (``web.lodestar_schedule.merge``), which holds no single schedule; ``()`` on every other.

    ``unread`` (LODESTAR 2.9, R-A193-24): the Unique IDs of a schedule's SELECTED tasks whose work
    records could not be read, so that where their work stops is not known, in the order of the
    rows — kept beside the schedule so that a restored document, which holds none, still names
    them; ``()`` on every Excel list's document and on a merged one (each part has its own)."""

    source: str
    sheet: str
    items: tuple[OnePagerItem, ...]
    problems: tuple[str, ...]
    notes: tuple[str, ...]
    completion_notes: tuple[str, ...] = ()
    layout: str = START_FINISH
    status_column: str = ""
    layout_note: str = ""
    #: The sheet's rows AS READ — ``(Excel row number, the cells of A to E; A to F for a list
    #: with the Unique-ID column)`` — and the layout the operator forced at upload (``None``:
    #: detected), kept so an export can carry the list and a restore can read it through this same
    #: parser again (ADR-0544): the same rows give the same items, keys, skipped rows and notes.
    rows: tuple[tuple[int, tuple[str, ...]], ...] = ()
    forced_layout: str | None = None
    uid_column: str = ""
    derived: str = ""
    extra_fields: tuple[tuple[str, str], ...] = ()
    left_out: tuple[tuple[int, str], ...] = ()
    mapping: FieldMapping | None = None
    slack: SlackInfo | None = None
    schedule: Schedule | None = field(default=None, compare=False, hash=False, repr=False)
    schedule_digest: str = field(default="", repr=False)
    #: DD (R-84 (3)): the schedule's own StatusDate, its calendar date; None for every Excel list
    status_date: dt.date | None = field(default=None, repr=False)
    files: tuple[str, ...] = ()
    unread: tuple[str, ...] = ()

    @property
    def completion(self) -> bool:
        """Whether the list carries a status column at all."""
        return any(it.complete is not None for it in self.items)

    def __repr__(self) -> str:
        return _repr_since_2_4(self, _DOC_FIELDS_2_4)


#: The sentence every surface (both pages, both Excel exports) states for a sheet read in the
#: older layout — so the operator sees WHICH reading a workbook got, never has to infer it.
OLDER_LAYOUT_NOTE = (
    "read as the OLDER layout — column C the date (one date, or a range such as "
    "04/20/2027 - 06/20/2027) and column D the status; the current layout is C start · D finish "
    "· E complete (download the template)"
)


# ── items added by hand (LODESTAR 2.8, build 3, item 8 — the Timeline only) ─────────────────

#: ``OnePagerDoc.derived`` of a Timeline that holds ONLY items added by hand (:func:`with_hand`).
HAND_DERIVED = "hand"
#: What the Schedule column of every table says of an item added by hand — its ``file``.
HAND_FILE = "Added by hand"
#: The legend's words for the mark a hand item is drawn with (default words, the operator's).
HAND_LEGEND = "Added by hand (dashed outline)"
#: The most items one Timeline holds by hand, and the longest name or new swimlane name typed.
MAX_HAND = 50
HAND_NAME_MAX = 120
#: A hand item's key, ``m`` and a whole number from 1 (:data:`~.onepager_links.HAND_KEY_RE`,
#: imported above: stated where the links' re-bind reads it — this module imports that one).


def hand_key(n: int) -> str:
    """The key of the ``n``-th item added by hand: ``m{n}``."""
    return f"m{n}"


def with_hand(doc: OnePagerDoc | None, hand: Sequence[OnePagerItem]) -> OnePagerDoc | None:
    """The Timeline as it is DRAWN (LODESTAR 2.8, item 8): ``doc`` — the document derived from
    the list or schedules, never holding a hand item — with the items added by hand AFTER its own
    (a new swimlane lands last: swimlanes are drawn in the order first seen). ``doc`` itself, the
    same object, when there is none — a Timeline without hand items is what it was. With no
    ``doc``, the hand items alone make a document of their own (:data:`HAND_DERIVED`: no rows, no
    source); ``None`` with neither."""
    if not hand:
        return doc
    if doc is None:
        return OnePagerDoc("", "", tuple(hand), (), (), derived=HAND_DERIVED)
    return replace(doc, items=(*doc.items, *hand))


def layout_notes(doc: OnePagerDoc) -> list[str]:
    """The sentence stating how the sheet's layout was read, when there is one."""
    return [doc.layout_note] if doc.layout_note else []


#: ``OnePagerDoc.derived`` of a document drawn from a schedule — what :func:`words` asks for.
FROM_SCHEDULE = "schedule"


@dataclass(frozen=True)
class Words:
    """What a sentence calls the things its documents are made of (LODESTAR 2.5; CONTRACT G30,
    G48) — an Excel list's words, or a schedule's.

    An Excel list IS a sheet: an item stands on a row, its Unique ID in column B, its
    completion in a status column, and the list carries no calendar. A document drawn from a
    SCHEDULE (a ``.mpp`` or its MS Project XML) has no sheet the operator ever saw: a sentence
    about it names a task by its Unique ID, says a task is 100 % complete where a list's names
    its status column, and never cites a row, a column, a sheet or a missing calendar.

    ``sides`` says, per document the sentence is about, whether it is a schedule's — ONE for a
    Timeline document, two (PRIOR, CURRENT) for a Compare pair. :func:`words` makes it, and is
    the only place ``derived`` is read for a sentence: every function that writes one asks it."""

    sides: tuple[bool, ...] = (False,)

    @property
    def schedule(self) -> bool:
        """Every document is a schedule's."""
        return all(self.sides)

    @property
    def mixed(self) -> bool:
        """A pair of one Excel list and one schedule."""
        return any(self.sides) and not all(self.sides)

    @property
    def row_column(self) -> bool:
        """Whether a table of the document has a row column: a schedule's has none (G34)."""
        return not self.schedule

    @property
    def list(self) -> str:
        """The document, named: a ``list`` — or a ``schedule``."""
        return "schedule" if self.schedule else "list"

    @property
    def sheet(self) -> str:
        """Where the document's items stand: a ``sheet`` — or a ``schedule``."""
        return "schedule" if self.schedule else "sheet"

    @property
    def row(self) -> str:
        """One item of the document, counted: a ``row`` — or a ``task``."""
        return "task" if self.schedule else "row"

    @property
    def marked(self) -> str:
        """How the document says an item is done: ``marked complete`` (its status column) — or
        ``100 % complete`` (the task's own percent)."""
        return "100 % complete" if self.schedule else "marked complete"

    @property
    def left_out(self) -> str:
        """The heading over what the document did not draw: a list's ``Rows skipped`` — a
        schedule skips no row: its ``Flagged tasks left out``."""
        return "Flagged tasks left out" if self.schedule else "Rows skipped"

    def at(self, row: int, uid: str) -> str:
        """Where one item stands: ``row 12`` — a schedule's task, ``Unique ID 152`` (G48)."""
        return f"Unique ID {uid}" if self.schedule else f"row {row}"

    def where(self, item: OnePagerItem) -> str:
        """Where ``item`` stands (:meth:`at`) — an item added by hand stands on no row and has no
        Unique ID: ``added by hand`` (LODESTAR 2.8, item 8)."""
        return "added by hand" if item.manual else self.at(item.row, item.uid)

    def ats(self, items: Sequence[OnePagerItem]) -> str:
        """Where several stand, in one phrase: ``rows 4, 9`` — ``Unique IDs 152, 160``."""
        many = "s" if len(items) > 1 else ""
        if self.schedule:
            return f"Unique ID{many} {', '.join(i.uid for i in items)}"
        return f"row{many} {', '.join(str(i.row) for i in items)}"


#: An Excel list's words — what a sentence says when it is handed none.
EXCEL_WORDS = Words()


def words(*derived: str) -> Words:
    """The words for a sentence about the document(s) whose ``derived`` these are — the ONE
    helper every sentence about a document answers through (CONTRACT G30): ``words(doc.derived)``
    for one document, ``words(prior.derived, current.derived)`` for a Compare pair, and
    ``words()`` an Excel list's."""
    return Words(tuple(d == FROM_SCHEDULE for d in derived) or (False,))


def nothing_drawn(doc: OnePagerDoc) -> str:
    """Why a SCHEDULE's document draws nothing, in the document's own words: its note says which
    field is still to choose, or that no task is flagged (``lodestar_schedule`` writes both);
    with neither, every flagged task was left out and its problems name them."""
    if doc.notes:
        return " ".join(doc.notes)
    if doc.problems:
        return "No task of the schedule is drawn: every flagged task is left out."
    return "No task of the schedule is drawn."


def waits_for_fields(doc: OnePagerDoc | None) -> bool:
    """Whether ``doc`` is a SCHEDULE's document that draws nothing because its swimlane field or
    its include flag is still to choose — the state every upload starts in. While one waits, its
    slot's pair is not compared (LODESTAR 2.5: a schedule with no field chosen has no task to
    lose, so "4 removed" would be false). NOT waiting: an Excel list; a schedule with both
    fields chosen that draws nothing (no task flagged, or every flagged task left out — an
    all-new or all-removed comparison of it is a comparison); a schedule rebuilt from a deck
    that lost its record, which draws its tasks with no field known."""
    if doc is None or doc.derived != FROM_SCHEDULE or doc.items:
        return False
    mapping = doc.mapping
    return mapping is None or not (mapping.lane and mapping.include)


def status_label(letters: Sequence[str]) -> str:
    """``column E`` / ``column D`` when every list that carries a status uses the same column,
    ``the status column`` when they differ, ``""`` when none says — so no sentence names a
    column a list did not use."""
    used = sorted({x for x in letters if x})
    if not used:
        return ""
    return f"column {used[0]}" if len(used) == 1 else "the status column"


def complete_legend(label: str) -> str:
    """The legend's words for the check: ``Complete (column E)``, or ``Complete``."""
    return f"Complete ({label})" if label else "Complete"


def usable_uids(items: Sequence[OnePagerItem]) -> frozenset[str]:
    """The Unique IDs (in :func:`uid_key`'s form) that identify ONE row of ``items`` (ADR-0545).

    An id carried by exactly one row does. So does an id carried only by rows that are the same
    row typed twice — same swimlane, name, dates and id — which the compare draws once. An id on
    two DIFFERENT rows identifies neither (the plan attack: picking the first made the answer
    depend on row order, which the operator ruled must not matter): every row carrying it is
    followed by its swimlane and name instead, and the reader and the compare both say so."""
    seen: dict[str, set[tuple[str, str, dt.date, dt.date]]] = {}
    for it in items:
        u = uid_key(it.uid) if it.uid else ""
        if u:
            seen.setdefault(u, set()).add(
                (twin_lane_key(it.lane), twin_name_key(it.name), it.start, it.finish)
            )
    return frozenset(u for u, kinds in seen.items() if len(kinds) == 1)


def item_keys(items: Sequence[OnePagerItem]) -> list[str]:
    """One stable key per item, in order — the identity the operator's logic links
    (:mod:`~schedule_forensics.reports.onepager_links`) refer to (ADR-0539).

    An item whose Unique ID identifies it (:func:`usable_uids`, ADR-0545) is keyed by that id
    alone — so a link survives the item being renamed, moved to another swimlane or slipping;
    every other item by :func:`name_keys`' rule, exactly as before. The two forms cannot meet:
    the id form starts with a separator no swimlane key can hold. Rows typed twice with one id
    are told apart only by their order, as identical rows always were."""
    usable = usable_uids(items)
    seen: dict[str, int] = {}
    out: list[str] = []
    for it, by_name in zip(items, name_keys(items), strict=True):
        u = uid_key(it.uid) if it.uid else ""
        if u not in usable:
            out.append(by_name)
            continue
        ident = f"\x1fuid\x1f{u}"
        n = seen[ident] = seen.get(ident, 0) + 1
        if n > 1:
            ident += f"\x1f#{n}"
        out.append(hashlib.sha256(ident.encode("utf-8")).hexdigest()[:16])
    return out


def key_aliases(items: Sequence[OnePagerItem]) -> dict[str, str]:
    """``{the key an item has by swimlane and name: the key it carries}`` for every item of a
    keyed list whose key is its Unique ID's — the key the SAME row had before the list gained
    its Unique-ID column (every LODESTAR 2.1 slide). A logic link made then finds its item by
    this alias (:func:`~schedule_forensics.reports.onepager_links.rebind`), whatever has
    happened to the item's dates since. A name key that is some item's own key is never an alias."""
    items = [it for it in items if not it.manual]  # a hand item answers to its own key alone
    live = {it.key for it in items}
    return {
        old: it.key
        for it, old in zip(items, name_keys(items), strict=True)
        if it.key and it.key != old and old not in live
    }


def name_keys(items: Sequence[OnePagerItem]) -> list[str]:
    """One key per item by swimlane and name alone — every item's key in a list without Unique
    IDs, and LODESTAR 2.1's key for every item (ADR-0539).

    The COMPARE's identity rule (ADR-0524), applied to one list: a swimlane-and-name that occurs
    ONCE is keyed by that pair alone — date-free, so a link survives the item slipping, and
    survives next month's update of the same list; a swimlane-and-name that REPEATS is keyed with
    its start and finish too, so a link resolves only to the copy with those exact dates and is
    never re-attached by position (a monthly review whose window rolled forward a month is a
    different review). Identical copies — same swimlane, name AND dates — are told apart only by
    their order, the one thing left. The swimlane half is the layout's own merge key and the name
    is compared with its whitespace collapsed and its case folded."""
    pairs = [(_lane_key(it.lane), " ".join(it.name.split()).casefold()) for it in items]
    counts: dict[tuple[str, str], int] = {}
    for pair in pairs:
        counts[pair] = counts.get(pair, 0) + 1
    seen: dict[str, int] = {}
    out: list[str] = []
    for it, (lane, name) in zip(items, pairs, strict=True):
        ident = f"{lane}\x1f{name}"
        if counts[(lane, name)] > 1:
            ident += f"\x1f{it.start.isoformat()}\x1f{it.finish.isoformat()}"
        n = seen[ident] = seen.get(ident, 0) + 1
        if n > 1:
            ident += f"\x1f#{n}"
        out.append(hashlib.sha256(ident.encode("utf-8")).hexdigest()[:16])
    return out


def item_ident(lane: str, name: str, start: dt.date, finish: dt.date) -> tuple[str, ...]:
    """An item's full identity — swimlane (the layout's merge key), name (whitespace collapsed,
    case folded), start and finish — what a logic link stores to find its item again when the
    item's KEY changes form (:func:`item_keys`; :func:`~.onepager_links.rebind`)."""
    return (
        _lane_key(lane),
        " ".join(name.split()).casefold(),
        start.isoformat(),
        finish.isoformat(),
    )


def keyed(items: Sequence[OnePagerItem]) -> list[OnePagerItem]:
    """``items`` with every key set — their own where present, else derived over ``items``."""
    if all(it.key for it in items):
        return list(items)
    return [
        it if it.key else replace(it, key=k) for it, k in zip(items, item_keys(items), strict=True)
    ]


def parse_rows(rows: list[list[str]]) -> tuple[list[OnePagerItem], list[str], list[str]]:
    """Rows (every cell a string, as ``read_xlsx`` returns them) -> ``(items, problems, notes)``.

    ``problems`` are rows that were skipped and why; ``notes`` are rows that were kept under a
    stated assumption (an inherited swimlane, swapped dates). Both carry the sheet row number.
    """
    items, problems, notes, _completion = parse_sheet(rows)
    return items, problems, notes


def _is_header(cells: list[str]) -> bool:
    """Whether the first row with content in A to C is a header (ADR-0539).

    Never when C holds a date. When D holds one — a finish-only first DATA row (``Milestones ·
    Program Start · · 9/1/2026``), or a status column headed by its status date (``Swimlane ·
    Task · Date · 9/1/2026``) — only when C itself is a column title. Otherwise by the header
    words over A to C, or by a header word filling D or E EXACTLY that is NOT also a status:
    "Status" or "Finish" is a header, but "Complete" or "Done" is what a first data row may hold,
    so it is never evidence alone — a row read as data and refused is NAMED, where a row mistaken
    for the header would vanish without a word."""
    a, b, c, d, e = [*cells, "", "", "", "", ""][:5]
    if parse_span(c) is not None:
        return False
    if parse_span(d) is not None:
        return bool(c) and bool(_HEADER_RE.search(c))
    return bool(_HEADER_RE.search(f"{a} {b} {c}")) or any(
        " ".join(x.split()).casefold() in _HEADER_WORDS and not read_completion(x)[1]
        for x in (d, e)
        if x
    )


@dataclass(frozen=True)
class LayoutRead:
    """How a sheet's layout was decided: the layout, and the sentence the page states about it
    (``""`` when the sheet is plainly one layout) — for a sheet the parser could not decide, the
    sentence that names the remedy. It is a note about the SHEET, never a skipped row."""

    layout: str
    note: str = ""


def detect_layout(rows: list[list[str]], header: int | None, cols: _Cols = _COLS) -> LayoutRead:
    """The sheet's layout (ADR-0539), decided ONCE for the whole sheet — never raising.

    Column D's CONTENT is the evidence: every non-blank D of a row with content in A to C is a
    date, a status word, a placeholder (``TBD``, ``N/A``, a dash — no evidence either way) or
    something else. In the current layout D must be a date, so a status word AND anything else
    count against it — and so does a date that cannot be the row's finish (before C's date, or not
    the end of a range typed in C): the current layout needs finishes to outnumber the rest; the
    older one wins when the rest outnumber the finishes.

    1. Column D's header, when it says a finish (:data:`START_FINISH`) or a status
       (:data:`DATE_STATUS`) and not both, decides — unless the content POSITIVELY and unanimously
       says the other (two or more dates and nothing else under "Complete By"; two or more
       status words and nothing else under "Past Due"): then the content, and the page says so.
       Words the reader cannot read never overrule a header.
    2. Otherwise the content: unanimous → that layout; mixed → the majority, with a note (the
       rows that do not fit are named row by row by the reading's own rules). Nothing in D reads
       as the current layout when column E holds anything (else E would be dropped unsaid), else
       as the older one — both draw C the same then.
    3. A tie keeps the older reading, with a note carrying the remedy: the header row, or the
       layout choice at upload.

    ``rows`` are the columns of a list WITHOUT the Unique-ID column (:func:`read_sheet` lifts
    column B out of a sheet that has one); ``cols`` only names the letters the sentences say."""
    remedy = f"add the header row {cols.head}, or choose the layout when you upload"
    names = {
        START_FINISH: f"{cols.c} start · {cols.d} finish · {cols.e} complete",
        DATE_STATUS: f"the older {cols.c} date-or-range · {cols.d} status",
    }
    head, hint = "", None
    if header is not None:
        head = [*rows[header], "", "", "", ""][3]
        new, old = bool(_FINISH_HEAD_RE.search(head)), bool(_STATUS_HEAD_RE.search(head))
        if new != old:
            hint = START_FINISH if new else DATE_STATUS
    dates = misfits = statuses = others = 0
    e_content = False
    for k, cells in enumerate(rows):
        if k == header or not any(cells[:3]):
            continue
        c, d, e = [*cells, "", "", "", "", ""][2:5]
        if e and e.casefold() not in _NEUTRAL:
            e_content = True
        if not d or d.casefold() in _NEUTRAL:
            continue
        span = parse_span(d)
        if span is not None:
            dates += 1
            at_c = parse_span(c)
            # a D date that CANNOT be this row's finish — before C's date, or not the end of a
            # range typed in C — is a note or a status date, evidence of the older layout
            if at_c is not None and (span[1] < at_c[0] or (is_range(c) and span[1] != at_c[1])):
                misfits += 1
        elif read_completion(d)[1]:
            statuses += 1
        else:
            others += 1
    finishes = dates - misfits
    against = misfits + statuses + others  # a D that cannot be a finish
    if hint is not None:
        if hint == DATE_STATUS and finishes >= 2 and not against:
            flip, holds = START_FINISH, "only dates"
        elif hint == START_FINISH and statuses >= 2 and not dates and not others:
            flip, holds = DATE_STATUS, "only status words"
        else:
            return LayoutRead(hint)
        return LayoutRead(
            flip,
            note=(
                f"column {cols.d} is headed “{head}” but holds {holds} — read as {names[flip]}; "
                "if that is wrong, choose the layout when you upload"
            ),
        )
    if not (finishes or against):
        return LayoutRead(START_FINISH if e_content else DATE_STATUS)
    if not against:
        return LayoutRead(START_FINISH)
    if not finishes:
        return LayoutRead(DATE_STATUS)
    misfit = (
        f" ({misfits} of them before column {cols.c}'s date or not the end of its range)"
        if misfits
        else ""
    )
    counted = (
        f"column {cols.d} holds {dates} date(s){misfit}, {statuses} status word(s) and {others} "
        "other value(s)"
    )
    if finishes == against:
        return LayoutRead(
            DATE_STATUS,
            note=(
                f"{counted} — the layout could not be decided, so the sheet was read in the older "
                f"layout ({cols.c} the date, {cols.d} the status); if {cols.c} is the start and "
                f"{cols.d} the finish, {remedy}"
            ),
        )
    layout = START_FINISH if finishes > against else DATE_STATUS
    return LayoutRead(
        layout,
        note=(
            f"{counted} — read as {names[layout]} (the majority); every row that does not "
            f"fit is named below. To be certain, {remedy}"
        ),
    )


def _row_span(
    c: str, d: str, where: str, cols: _Cols = _COLS
) -> tuple[tuple[dt.date, dt.date] | None, str | None, str | None]:
    """The current layout's dates for one row: ``(span, note, None)`` or ``(None, None, problem)``.

    C is the start and D the finish; either alone is the item's one date (a single day is a
    milestone; a range typed in the one cell still reads; a month-only token spans its month and
    SAYS so, because in this layout a lone date is a day). Both give start = C's first day and
    finish = D's last day. A RANGE in one cell with a date in the other agrees only when the
    range's own end matches the other cell — two different finishes (or starts) are refused,
    never picked between. A status word in C or D is refused with where it belongs (column E).
    ``cols`` names the letters a sheet with the Unique-ID column uses (D, E and F)."""
    sc, fc = cols.c, cols.d
    fix = f"put the start in {sc} and the finish in {fc}; skipped"

    def bad(cell: str, col: str, role: str) -> str:
        if read_completion(cell)[1] and cell.casefold() not in _NEUTRAL:
            return (
                f"{where}: column {col} holds “{cell}”, a status word — in this layout column "
                f"{col} is the {role} date and the status belongs in column {cols.e}; skipped"
            )
        return f"{where}: unreadable {role} date “{cell}” — skipped"

    if not c and not d:
        return None, None, f"{where}: no start or finish date — skipped"
    cs = parse_span(c) if c else None
    ds = parse_span(d) if d else None
    if c and cs is None:
        return None, None, bad(c, sc, "start")
    if d and ds is None:
        return None, None, bad(d, fc, "finish")
    if cs is not None and ds is not None:
        if is_range(c) and is_range(d):
            return None, None, f"{where}: date ranges in both {sc} and {fc} — {fix}"
        if is_range(c):
            if cs[1] != ds[1]:
                why = f"column {sc} holds the range “{c}” but column {fc} the finish “{d}”"
                return None, None, f"{where}: {why} — two different finishes; {fix}"
            return (
                (cs[0], ds[1]),
                f"{where}: the range in {sc} ends on {fc}'s finish — read as {c}",
                None,
            )
        if is_range(d):
            if ds[0] != cs[0]:
                why = f"column {fc} holds the range “{d}” but column {sc} the start “{c}”"
                return None, None, f"{where}: {why} — two different starts; {fix}"
            return (
                (cs[0], ds[1]),
                f"{where}: the range in {fc} starts on {sc}'s start — read as {d}",
                None,
            )
        return (cs[0], ds[1]), None, None
    one, cell = (cs, c) if cs is not None else (ds, d)
    if one is None:  # unreachable: one of C/D parsed, or a return above fired
        return None, None, f"{where}: no date — skipped"
    if one[0] != one[1] and not is_range(cell):
        month = f"{where}: “{cell}” names a month, not a day — drawn across the whole month"
        return one, month, None
    return one, None, None


def parse_sheet(
    rows: list[list[str]], numbers: list[int] | None = None
) -> tuple[list[OnePagerItem], list[str], list[str], list[str]]:
    """:func:`parse_rows` plus the status column: ``(items, problems, notes, completion_notes)``.

    ``numbers`` are the rows' Excel row numbers (``read_xlsx_numbered``); without them a row's
    number is its position, which is right only when no blank row was left out of the sheet.
    """
    read = read_sheet(rows, numbers)
    return read.items, read.problems, read.notes, read.completion_notes


@dataclass(frozen=True)
class SheetRead:
    """Everything one sheet's reading produced (:func:`read_sheet`)."""

    items: list[OnePagerItem]
    problems: list[str]
    notes: list[str]
    completion_notes: list[str]
    layout: str
    status_column: str
    layout_note: str
    #: ``"B"`` when the sheet's header declared a Unique-ID column (ADR-0545), else ``""``
    uid_column: str = ""


def _rows_text(numbers: Sequence[int]) -> str:
    """``row 4`` / ``rows 4 and 9`` / ``rows 2 to 6, 9 and 12`` — every row named, runs joined."""
    runs: list[list[int]] = []
    for n in sorted(set(numbers)):
        if runs and n == runs[-1][-1] + 1:
            runs[-1].append(n)
        else:
            runs.append([n])
    parts: list[str] = []
    for run in runs:
        parts.extend([f"{run[0]} to {run[-1]}"] if len(run) > 2 else [str(n) for n in run])
    if len(parts) == 1:
        return f"row{'s' if ' to ' in parts[0] else ''} {parts[0]}"
    return f"rows {', '.join(parts[:-1])} and {parts[-1]}"


def _uid_header(
    stripped: list[list[str]], numbers: Sequence[int] | None = None
) -> tuple[int | None, str]:
    """``(header row index, note)`` when the sheet's header DECLARES a Unique-ID column — else
    ``(None, sentence)``, the sentence saying why a column B headed like one was NOT read as one.
    Either sentence is ``""`` when there is nothing to say. The rule (ADR-0545, as its plan
    attack and then its review left it):

    * the first row with content in A to C is a header (:func:`_is_header`) whose column-B cell,
      folded to letters and digits, is one of :data:`_UID_HEADS`; AND
    * that header's column C is not a date heading (:data:`_DATE_HEAD_RE` — "Start", "Due",
      "Planned", "Actual", "Baseline"…): a heading that says dates is BELIEVED, whatever the
      column holds, and the sheet is the 2.1 list it always was with nothing said; AND
    * column C NAMES a task on some row — a sheet whose column C is blank (or a placeholder) on
      every row is a finish-only list whose NAME column is headed "Activity ID", which LODESTAR
      2.1 drew; AND
    * no more than HALF of what column C holds reads as dates. In a Unique-ID list C is the
      task's name, and a name may read as a date ("May 2027", a whole number in the serial
      range): one such name must not cost the list its ids, so the rows are named and kept.
      More than half dated is a 2.1 list — nothing is said when ALL of it is dated, the dated
      rows are named when only most of it is.

    A placeholder in column C (``TBD``, ``N/A``, a dash) is evidence of neither: it stands for a
    date not yet decided as often as for a name. A sheet with no header row never has the
    column: position alone cannot tell an id in B from a task name (a whole number is a legal
    name), so a list without the header reads exactly as LODESTAR 2.1 read it.

    This is the header's DECLARATION, decided on columns A to C alone. :func:`read_sheet` has
    the last word: a declared column that leaves no row to draw gives way to the reading
    without it when THAT one draws."""
    content = [k for k, cells in enumerate(stripped) if any(cells[:3])]
    if not content or not _is_header(stripped[content[0]]):
        return None, ""
    at = content[0]
    head = [*stripped[at], "", "", ""]
    if re.sub(r"[^a-z0-9]", "", head[1].casefold()) not in _UID_HEADS:
        return None, ""
    if _DATE_HEAD_RE.search(head[2]):
        return None, ""
    said = [
        k
        for k in content[1:]
        if len(stripped[k]) > 2 and stripped[k][2] and stripped[k][2].casefold() not in _NEUTRAL
    ]
    if not said:
        return None, ""
    dated = [k for k in said if parse_span(stripped[k][2]) is not None]
    if not dated:
        return at, ""
    if len(dated) == len(said):
        return None, ""
    at_rows = _rows_text([numbers[k] if numbers is not None else k + 1 for k in dated])
    if len(dated) * 2 > len(said):
        return None, (
            f"column B is headed “{head[1]}”, but {at_rows} of the sheet "
            f"hold{'s' if len(dated) == 1 else ''} a date in column C, where a list with a "
            "Unique ID column holds the task's name — read "
            "WITHOUT a Unique ID column (B the task, C its date); if column B is the Unique ID, "
            "correct column C on those rows"
        )
    held = ", ".join(f"“{v}”" for v in dict.fromkeys(stripped[k][2] for k in dated))
    return at, (
        f"{at_rows}: the task name in column C reads as a date ({held}) — kept as the name, "
        f"because column B is headed “{head[1]}” and no more than half of column C reads as "
        "dates; if column B is the task and column C its date, head column B “Task”"
    )


def has_uid_column(rows: Sequence[Sequence[str]]) -> bool:
    """Whether the sheet's header DECLARES a Unique-ID column (:func:`_uid_header`) — what the
    upload asks before it decides how many columns of the sheet to keep (A to F, or A to E as a
    list without the column always was). Decided on columns A to C alone, so the answer is the
    same at either width; whether the column is READ is :func:`read_sheet`'s to say, on the rows
    it is given."""
    return _uid_header([[c.strip() for c in row] for row in rows])[0] is not None


def read_sheet(
    rows: list[list[str]], numbers: list[int] | None = None, layout: str | None = None
) -> SheetRead:
    """:func:`parse_sheet` plus the layout it read (:func:`detect_layout`), the letter of the
    status column it found (``""`` for none) and the sentence stating the layout when there is
    one to state. ``layout`` forces a layout (the operator's choice at upload) over detection.

    A sheet whose header declares a Unique-ID column in B (:func:`_uid_header`, ADR-0545) is read
    with that column LIFTED OUT: what is left is a list without the column, cell for cell, and
    goes through the very same reading — only the letters its sentences name move one to the
    right, and every item takes its row's id (:func:`read_uid`: a placeholder is no id).

    NO LIST LODESTAR 2.1 DREW READS AS NOTHING (the review of 2026-12-01): when the reading with
    the column leaves no row to draw, the sheet is read WITHOUT it too — exactly as 2.1 read it —
    and if that reading draws a row it is the one returned, with a sentence saying so. The
    header alone is never trusted over a list that can be drawn."""
    if numbers is not None and len(numbers) != len(rows):
        raise ValueError("one row number per row")
    stripped = [[c.strip() for c in row] for row in rows]
    uid_at, uid_note = _uid_header(stripped, numbers)
    read = _read_sheet(rows, stripped, numbers, layout, uid_at, uid_note)
    if uid_at is None or read.items:
        return read
    plain = _read_sheet(rows, stripped, numbers, layout, None, "")
    if not plain.items:
        return read
    head = [*stripped[uid_at], ""][1]
    return replace(
        plain,
        notes=[
            f"column B is headed “{head}”, but read with a Unique ID column no row of the "
            f"sheet can be drawn, and read without one {len(plain.items)} can — read WITHOUT a "
            "Unique ID column (B the task, C its start or its date); if column B is the Unique "
            "ID, name each task in column C",
            *plain.notes,
        ],
    )


def _read_sheet(
    rows: list[list[str]],
    stripped: list[list[str]],
    numbers: list[int] | None,
    layout: str | None,
    uid_at: int | None,
    uid_note: str,
) -> SheetRead:
    """One reading of a sheet (:func:`read_sheet`): WITH the Unique-ID column when ``uid_at`` is
    the header row that declares it, without it when ``None``. ``stripped`` are ``rows`` with
    every cell trimmed; ``uid_note`` leads the notes."""
    uids: list[str] = []
    cols = _COLS
    not_ids: dict[int, str] = {}  # row index -> a column-B cell that is no id (a placeholder)
    if uid_at is not None:
        id_cells = [row[1] if len(row) > 1 else "" for row in stripped]
        uids = [read_uid(cell) for cell in id_cells]
        not_ids = {k: cell for k, cell in enumerate(id_cells) if cell and not uids[k]}
        stripped = [[*row[:1], *row[2:]] for row in stripped]
        cols = _UID_COLS
    # the header is looked for on the first row with content in A to C — a note typed alone in
    # D above the header ("As of 9/1/26") is never it
    content = [k for k, cells in enumerate(stripped) if any(cells[:3])]
    header = content[0] if content and _is_header(stripped[content[0]]) else None
    if uid_at is not None:
        header = uid_at  # the row that declared the column, whatever sits above it
    problems: list[str] = []
    if layout in (START_FINISH, DATE_STATUS):
        named = layout_name(layout, "B" if uid_at is not None else "")
        chosen = LayoutRead(layout, note=f"read as {named} — chosen at upload")
    elif uid_at is None:
        chosen = detect_layout(stripped, header)
    else:
        chosen = detect_layout(stripped, header, cols)
    new = chosen.layout == START_FINISH
    status_at = 4 if new else 3
    width = 4 if new else 3  # the columns that make a row content (the status alone does not)
    # a status column exists when any row but the header carries something in it
    has_status = any(
        len(cells) > status_at and cells[status_at]
        for k, cells in enumerate(stripped)
        if k != header
    )
    letter = (cols.e if new else cols.d) if has_status else ""
    note = chosen.note
    if (
        not note
        and not new
        and any(len(cells) > 3 and cells[3] for k, cells in enumerate(stripped) if k != header)
    ):
        # the older reading, with real evidence of it in the status column
        note = older_layout_note("B" if uid_at is not None else "")
    items: list[OnePagerItem] = []
    notes: list[str] = []
    unread: dict[str, list[int]] = {}
    stray: dict[int, str] = {}  # Excel row of an item read -> its column-B placeholder
    lane = ""
    for k, row in enumerate(stripped):
        i = numbers[k] if numbers is not None else k + 1
        cells = [*row, "", "", "", "", ""]
        a, b, c, d, e = cells[0], cells[1], cells[2], cells[3], cells[4]
        if not any(cells[:width]):
            continue  # a spacer row between swimlanes
        if k == header:
            continue  # the header row
        if a:
            lane = a
        elif lane:
            notes.append(f"row {i}: no swimlane name — placed under “{lane}”")
        else:
            problems.append(f"row {i}: no swimlane name and none above it — skipped")
            continue
        if not b:
            problems.append(f"row {i} ({lane}): no task or milestone name — skipped")
            continue
        where = f"row {i} ({lane} · {b})"
        if new:
            span, row_note, problem = _row_span(c, d, where, cols)
            if span is None:
                problems.append(problem or f"{where}: no date — skipped")
                continue
        else:
            row_note = None
            span = parse_span(c)
            if span is None:
                problems.append(f"{where}: unreadable date “{c or '—'}” — skipped")
                continue
        start, finish = span
        if not (can_draw(start) and can_draw(finish)):  # R-110 N3: read, but no slide can draw it
            problems.append(f"{where}: a date — {OUTSIDE_DRAWN}; skipped")
            continue
        if row_note:  # how the row is drawn — said only of a row that IS drawn (R34-V2 X1)
            notes.append(row_note)
        if finish < start:
            notes.append(f"{where}: finish before start — dates swapped")
            start, finish = finish, start
        complete: bool | None = None
        status = e if new else d
        if has_status:
            complete, recognised = read_completion(status)
            if not recognised:
                unread.setdefault(status, []).append(i)
        uid = uids[k] if uids else ""
        if k in not_ids:
            stray[i] = not_ids[k]
        items.append(OnePagerItem(lane, b, start, finish, i, complete, "", uid))
    sheet_notes = [uid_note] if uid_note else []
    if uid_at is not None:
        sheet_notes += _uid_notes(items, [*rows[uid_at], "", ""][1].strip(), stray)
    elif content and not items:
        remedy = _uid_remedy(stripped, content, header, numbers)
        if remedy:
            sheet_notes.append(remedy)
    notes[:0] = sheet_notes
    completion_notes = [
        f"column {letter} “{value}” ({'rows' if len(at) > 1 else 'row'} "
        f"{', '.join(str(n) for n in at)}): not a status read as complete — drawn as not complete"
        for value, at in unread.items()
    ]
    return SheetRead(
        items,
        problems,
        notes,
        completion_notes,
        chosen.layout,
        letter,
        note if content else "",
        "B" if uid_at is not None else "",
    )


def _uid_notes(
    items: Sequence[OnePagerItem], head: str, stray: Mapping[int, str] | None = None
) -> list[str]:
    """What a list WITH the Unique-ID column says about the ids it read (ADR-0545): the rows
    whose cell is blank, in ONE note; the rows whose cell holds a placeholder or an error value
    (``stray``: Excel row -> the cell, :func:`read_uid`), in one note that quotes what they hold;
    and every id that sits on two different rows — both by row number, because such a row is
    followed by its swimlane and name (:func:`usable_uids`)."""
    if not items:
        return []
    stray = stray or {}
    out: list[str] = []
    blank = [it.row for it in items if not it.uid and it.row not in stray]
    if all(not it.uid for it in items):
        out.append(
            f"column B is headed “{head}” but holds no Unique ID on any row read — every row is "
            "followed by its swimlane and name"
        )
    elif blank:
        out.append(f"{_rows_text(blank)}: no Unique ID in column B — followed by swimlane and name")
    if stray:
        held = ", ".join(f"“{v}”" for v in dict.fromkeys(stray.values()))
        out.append(
            f"{_rows_text(list(stray))}: column B holds {held} — a placeholder or an error "
            "value, not a Unique ID; followed by swimlane and name"
        )
    usable = usable_uids(items)
    repeated: dict[str, list[OnePagerItem]] = {}
    for it in items:
        u = uid_key(it.uid) if it.uid else ""
        if u and u not in usable:
            repeated.setdefault(u, []).append(it)
    for group in repeated.values():
        out.append(
            f"{_rows_text([it.row for it in group])}: the Unique ID “{group[0].uid}” is on "
            f"{len(group)} rows that are not the same row — it identifies none of them, so each "
            "is followed by its swimlane and name"
        )
    return out


def _uid_remedy(
    stripped: list[list[str]],
    content: Sequence[int],
    header: int | None,
    numbers: Sequence[int] | None,
) -> str:
    """What a sheet that read as NOTHING is told when it was read without a Unique-ID column and
    its rows have the shape of a list WITH one (:func:`_uid_shaped`) — ``""`` when there is
    nothing to say. With no header row: :data:`UID_REMEDY`. With one (the review of 2026-12-01:
    such a sheet was told nothing, every row an "unreadable start date"): which row was read as
    the header, why it declares no Unique-ID column — column B's heading is not one of
    :data:`_UID_HEADS`, or column C's is a heading for dates — and what the row must read. The
    row is named because it may be the sheet's first DATA row, taken for a header by a word in
    its task name ("PDR Milestone"), which is otherwise skipped without a word."""
    if not _uid_shaped(stripped, [k for k in content if k != header]):
        return ""
    if header is None:
        return UID_REMEDY
    b, c = [*stripped[header], "", "", ""][1:3]
    if re.sub(r"[^a-z0-9]", "", b.casefold()) not in _UID_HEADS:
        why = "column B has no heading"
        if b:
            why = f"column B is headed “{b}”, which is not one of {UID_HEADS_TEXT}"
    elif _DATE_HEAD_RE.search(c):
        why = (
            f"column C is headed “{c}”, which reads as a heading for dates, where a list with a "
            "Unique ID column names the task"
        )
    else:
        return ""  # the header declared the column and the rows decided against it: said there
    row = numbers[header] if numbers is not None else header + 1
    return (
        f"{UID_REMEDY_LEAD}row {row} was read as the header row, which declares no Unique ID "
        f"column ({why}) — if column B holds each task's Unique ID, the header row must read "
        f"{UID_HEADER_TEXT} (or download the template) so the other columns are read one to "
        "the right"
    )


def _uid_shaped(stripped: list[list[str]], content: Sequence[int]) -> bool:
    """Whether these rows (a sheet's content rows, its header row left out) have the shape of a
    Unique-ID list: on MORE THAN HALF of them, column C holds text that is not a date and the
    next filled cell (D, or E when D is blank) a date — the task's name, then its start or its
    finish. A workbook that is no list at all (a report dropped by mistake) has a few such rows
    at most and is told nothing about Unique IDs: the first rule here — ANY such row — spoke to
    six reports of the committed intake, where 21 to 31 of 763 rows have that shape (measured
    2026-11-30)."""
    hits = 0
    for k in content:
        c, d, e = [*stripped[k], "", "", "", "", ""][2:5]
        after = d or e
        if c and parse_span(c) is None and after and parse_span(after) is not None:
            hits += 1
    return hits * 2 > len(content)


def parse_workbook(
    sheets: dict[str, list[list[str]]], source: str, layout: str | None = None
) -> OnePagerDoc:
    """The first sheet with any content becomes the document (a one-pager list is one sheet)."""
    for name, rows in sheets.items():
        if any(any(cell.strip() for cell in row) for row in rows):
            raw = tuple((i + 1, tuple(cells)) for i, cells in enumerate(rows))
            return _doc(source, name, read_sheet(rows, layout=layout), raw, layout)
    return OnePagerDoc(source, "", (), ("the workbook has no rows",), ())


def parse_numbered_workbook(
    sheets: dict[str, list[tuple[int, list[str]]]], source: str, layout: str | None = None
) -> OnePagerDoc:
    """:func:`parse_workbook` over ``read_xlsx_numbered``'s rows: every row number the document
    cites is the row Excel shows. The numbers travel WITH their rows, so they cannot fall out of
    step with the sheet that is picked."""
    for name, numbered in sheets.items():
        if any(any(cell.strip() for cell in cells) for _n, cells in numbered):
            rows = [cells for _n, cells in numbered]
            read = read_sheet(rows, [n for n, _c in numbered], layout)
            raw = tuple((n, tuple(cells)) for n, cells in numbered)
            return _doc(source, name, read, raw, layout)
    return OnePagerDoc(source, "", (), ("the workbook has no rows",), ())


def _doc(
    source: str,
    sheet: str,
    read: SheetRead,
    rows: tuple[tuple[int, tuple[str, ...]], ...] = (),
    forced_layout: str | None = None,
) -> OnePagerDoc:
    """The document, every item keyed over the WHOLE sheet in sheet order (:func:`item_keys`)."""
    return OnePagerDoc(
        source,
        sheet,
        tuple(keyed(read.items)),
        tuple(read.problems),
        tuple(read.notes),
        tuple(read.completion_notes),
        read.layout,
        read.status_column,
        read.layout_note,
        rows,
        forced_layout if forced_layout in (START_FINISH, DATE_STATUS) else None,
        read.uid_column,
    )


# ── layout ────────────────────────────────────────────────────────────────────────────────────

W, H = 960.0, 540.0  # 13.333 in x 7.5 in at 72 pt/in — one unit is one point (12,700 EMU)
LANE_COL_X0, LANE_COL_X1 = 14.0, 108.0
X0, X1 = 112.0, 944.0  # the chart area (its left edge follows a widened name column — GUTTERS)
#: The swimlane-name column's right edge: today's, then the steps it widens to when a name
#: cannot be set WHOLE in it (ADR-0545, D5 — a swimlane name is never abbreviated). The chart
#: begins :data:`CHART_GAP` right of whichever is chosen, and every layout says which in its own
#: ``lane_col_x1`` / ``x0`` fields: no painter may assume 108 / 112.
GUTTERS: tuple[float, ...] = (108.0, 125.0, 142.0, 159.0, 176.0, 193.0, 210.0)
CHART_GAP = X0 - LANE_COL_X1
TITLE_Y, SUB_Y = 24.0, 35.0  # text baselines (one-line title, first subtitle line)
YEAR_Y0, YEAR_Y1, MON_Y1 = 48.0, 60.0, 72.0
LANES_Y0 = 75.0
LEGEND_H, BOTTOM = 26.0, 10.0
LEGEND_Y0 = H - BOTTOM - LEGEND_H
#: The gap between the last swimlane band and the legend's rule, which holds the data-date
#: caption: its baseline is :data:`TODAY_CAPTION_DY` under the band, and its 6-pt box — 0.2 em
#: under the baseline, where the slashes of its date reach — ends 0.3 pt above the legend's
#: tallest symbol and 0.45 above the rule's own stroke. That symbol is the "Data date" entry's:
#: a stroke 8 pt tall where a chip is 6, the only one that reaches ABOVE the rule (by half a
#: point). So 5.5 + 1.2 + 0.5, and 0.3 of air — a renderer rounds: poppler reads the PDF's
#: caption a tenth of a point lower than it is set. History (ADR-0545): 6.0, then 6.3 — sized
#: for the 6-pt chips, which left the caption's slashes on the rule on every slide and on that
#: symbol whenever the caption stood over it (review of 2026-12-01, V2's F5). The price is
#: stated, not hidden: floor(lane area / 3.6) is 115 rows for ONE swimlane where it was 116
#: (102 for eight and 86 for sixteen are unchanged) — a 116-row single-swimlane list leaves
#: its last row off the slide, by name.
CAPTION_ZONE = 7.5
LANES_Y1 = LEGEND_Y0 - CAPTION_ZONE
LANE_PAD, LANE_GAP = 2.5, 2.0
#: The line under a slide's LAST swimlane, below its band (:func:`lane_dividers`): 0.6 pt wide it
#: ends 0.8 under the band, and the data-date caption's ink begins 1.08 under it.
LAST_DIVIDER_DY = 0.5
#: The data-date caption's baseline below the last swimlane band (ADR-0541; was 4.5): at 4.5 the
#: 6-pt caption's text box sat 0.66 pt INTO the last band on every render (measured in Chromium,
#: ADR-0540's review), its ink 0.09 pt clear; at 5.5 the box clears the band by 0.34 pt and the
#: ink by 1.09.
TODAY_CAPTION_DY = 5.5
#: (row height, label size) floors, stepped down ONLY when the slide would otherwise overflow —
#: and the layout says so in its notes when it had to.
FLOORS = ((7.0, 5.0), (6.0, 4.6), (5.5, 4.2))
#: Past the last floor: the smallest sizes a slide is drawn at. A list that does not fit one
#: slide even at these leaves its last rows OFF the slide, by name (ADR-0545 — capacity).
EMERGENCY = (3.6, 3.4)
BAR_F, MS_F = 0.68, 0.62  # bar height / diamond size as fractions of the row
CHAR_W = 0.52  # the pre-ADR-0545 flat advance (kept for :func:`text_w`; no width is sized by it)
#: The advance of a MONOSPACE face — every glyph 0.6 em (IBM Plex Mono, measured in Chromium
#: against the vendored WOFF2 on 2026-10-01: 0.6000 on every sample; a generic ``monospace``
#: 0.602). LODESTAR paints the compare slide's summary strip, the NEW / REMOVED / DUPLICATE NAME
#: tags and a risk's impact run in it (``lodestar_studio.css``), so text wrapped or sized at
#: :data:`CHAR_W` painted 15% wider than its box (ADR-0544).
MONO_CHAR_W = 0.6
LANE_COLORS = 10  # the size of the ``--lane-N`` token set / the .pptx print palette
#: The swimlane colours by NAME (LODESTAR 2.8, item 11), in colour-index order — index ``c`` is
#: ``reports.pptx.LANE_PALETTE[c]`` in the exports and ``--lane-{c + 1}`` on LODESTAR's page. The
#: analyst chooses a lane's colour by one of these names; the record carries the name.
LANE_COLOUR_NAMES: tuple[str, ...] = (
    "Blue",
    "Orange",
    "Green",
    "Purple",
    "Gold",
    "Teal",
    "Rose",
    "Olive",
    "Steel",
    "Brown",
)
#: The swimlane BACKGROUNDS by name (LODESTAR 2.8.1): the whole swimlane — its band, its name block
#: and, on Compare, its CHANGE SUMMARY box — on white or on a neutral light grey in place of the
#: tint of its own colour. The bars, the 3-pt edge and the legend keep the swimlane's colour. The
#: analyst chooses by one of these names; the record carries the name (``""``: its own tint).
LANE_GROUND_NAMES: tuple[str, ...] = ("White", "Grey")

# ── the FULL-PAGE FILL (ADR-0540) ─────────────────────────────────────────────────────────

#: The rows always fill the slide (operator ruling 2026-09-29): a row is the lane area divided by
#: the rows it holds, so fewer items give larger bars and diamonds, more items smaller ones —
#: there is no upper cap on a row. The TEXT is capped: a label larger than the 16-pt title would
#: invert the slide's hierarchy, and the operator has not yet ruled on a readable size for a
#: tiny list (PROVISIONAL — the 3 / 10 / 40 / 144-item renders are delivered with ADR-0540).
LABEL_MAX = 14.0
#: The largest swimlane name, scaling with the labels (never below the pre-ADR-0540 sizes).
LANE_NAME_MAX = 12.0
#: The label's size as a fraction of its row, before the cap.
LABEL_F = 0.6
#: The cap on the height the bars and diamonds are sized from — the 10-item slide's, where a bar
#: is 27 pt and a diamond 25 — and the most a diamond may overhang the chart's edge (review F1:
#: uncapped, a 2-item list drew a 259-pt diamond 107 pt off the slide). A milestone is a date,
#: not a span; the rows still fill the slide (their pitch is uncapped).
GLYPH_MAX, MS_OVERHANG = 40.0, 3.0

# ── the PAGE-SPACE rules (ADR-0545: nothing off the slide, nothing on anything else) ──────

#: Item labels (ADR-0545, D4): an ACTIVITY shows both its dates (``Name (start, en dash,
#: finish)``, each as m/d/yy); a MILESTONE shows its one date, ``Name (m/d/yy)`` — the same date
#: twice would only repeat itself. FLAG F2, one constant: ``True`` writes both dates on a
#: milestone too.
MILESTONE_BOTH_DATES = False
#: DATES AT THE BAR (LODESTAR 2.4; operator ruling of 2026-12-01: "the start day for a task
#: should always be to the left and the finish to the right of the bar, or inside the bar
#: extents if necessary"). THE SWITCH, one constant: ``True`` — an ACTIVITY draws three runs, its
#: start date at its bar's left end, its finish date at the right end and its name
#: (:func:`place_runs`), on both slides; a milestone keeps ``Name (m/d/yy)``. ``False`` — every
#: label is 2.2's one string, placed by 2.2's own code path: each layout then equals 2.2's key
#: for key once the :data:`ADDED_2_4` keys are taken off it.
DATE_RUNS = True
#: THE % COMPLETE AS A NUMBER (LODESTAR 2.10; R-A195-18, 23). THE SWITCH OF THE BUILD, one constant
#: as :data:`DATE_RUNS` is: ``True`` — a schedule's bar in progress, a summary's too, has the file's
#: own % complete after its name (:func:`percent_text`), on both slides. ``False`` — none has, and
#: each layout equals 2.9's. (The ANALYST's switch, per slide, is the layouts' ``show_percent``.)
PERCENT_NUMBERS = True
#: A date run stands this far from the end of its bar. Why 5.0 and not :data:`LABEL_GAP`'s 3:
#: a logic link's arrowhead is 4.2 pt long with its tip ON the bar's edge
#: (:data:`~schedule_forensics.reports.onepager_links.HEAD`) — a Finish-to-Start or
#: Start-to-Start link enters at the very end a start date stands beside, a Finish-to-Finish or
#: Start-to-Finish at the finish date's — and a link never moves a label (ruling of 2026-10-01,
#: ADR-0543). At 3 pt the head lay on 1.2 pt of the text; at 5 it stands in the gap, 0.8 pt
#: clear of it. (A link's SHAFT still passes under a date as under any label: its vertical leg
#: comes as near the edge as :data:`~schedule_forensics.reports.onepager_links.STUB_IN`, 6 pt —
#: one point inside a date that stands beside it.)
DATE_GAP = 5.0
#: A date run set INSIDE its bar starts :data:`DATE_PAD` in from the bar's end — the pad
#: :func:`place_label` gives an inside label — and two runs inside one bar (the two dates, or a
#: date and the name) keep :data:`DATE_SPLIT` between them, the air two neighbours of a row keep.
DATE_PAD, DATE_SPLIT = 2.0, 4.0
#: The fields LODESTAR 2.4 adds to a layout's ITEMS (:class:`Placed`,
#: :class:`~.onepager_compare.PlacedCompare`), each with a default that draws nothing: the
#: contract's eight first; then the width the layout reserved for each run (``start_w``,
#: ``finish_w``) — a painter boxes a text in the cell the layout reserved for it (``label_w`` for
#: a label) and computes no geometry.
ADDED_2_4_ITEMS: tuple[str, ...] = (
    "start_label",
    "start_x",
    "start_anchor",
    "start_inside",
    "finish_label",
    "finish_x",
    "finish_anchor",
    "finish_inside",
    "start_w",
    "finish_w",
)
#: ... and to the SLIDE itself (:class:`Layout`, :class:`~.onepager_compare.CompareLayout`):
#: ``date_runs``, the switch as it stood when the slide was laid out (flag G20). The browser
#: painters read it to set a NAME inside its bar in the bar's contrast ink only while the
#: switch is on, as the two exporters do — with it off every painter paints what 2.2 painted.
ADDED_2_4_SLIDE: tuple[str, ...] = ("date_runs",)
#: EVERY key LODESTAR 2.4 adds to a layout, the slide's and its items': a digest that must
#: equal 2.2's strips exactly these, wherever they stand.
ADDED_2_4: tuple[str, ...] = (*ADDED_2_4_ITEMS, *ADDED_2_4_SLIDE)
#: The fields LODESTAR 2.5 adds to a layout's ITEMS (:class:`Placed`,
#: :class:`~.onepager_compare.PlacedCompare`), each LAST, each with a default that draws nothing:
#: ``progress`` (the percent complete a shaded bar states, clamped to 100), ``progress_x`` (where
#: its shading ends — :func:`progress_x`), ``slack`` (a Compare row's driving-slack run —
#: :func:`~.onepager_compare.slack_run`; never set on the Timeline: one tuple for both classes
#: keeps every strip symmetric, as :data:`ADDED_2_4_ITEMS` is) and ``done_part`` (the share of the
#: bar :func:`shade_part` gave, from which an oracle recomputes ``progress_x``). A digest that must
#: equal 2.4.0's strips these beside :data:`ADDED_2_4`. The slide itself gains no field.
ADDED_2_5_ITEMS: tuple[str, ...] = ("progress", "progress_x", "slack", "done_part")
#: EVERY key LODESTAR 2.5 adds to a layout.
ADDED_2_5: tuple[str, ...] = ADDED_2_5_ITEMS
#: The fields LODESTAR 2.8 adds to a Timeline's ITEMS (:class:`Placed`; item 8): ``manual`` and
#: ``dashed``, each ``False`` but on an item added by hand — and :func:`layout_json` writes each
#: ONLY where it is ``True``, so a layout without a hand item is key for key the one before.
ADDED_2_8_ITEMS: tuple[str, ...] = ("manual", "dashed")
#: The field LODESTAR 2.8.1 adds to a layout's LANES (:class:`Lane`, both slides'): ``ground``, a
#: chosen background's name — written by :func:`layout_json` and
#: :func:`~.onepager_compare.compare_layout_json` ONLY where one is chosen, so a slide with no
#: background chosen is the JSON it was.
ADDED_2_8_1_LANES: tuple[str, ...] = ("ground",)
#: The field LODESTAR 2.9 adds to a layout itself (both slides'): ``dividers``, the lines between
#: the swimlanes (:func:`lane_dividers`) — in every slide's JSON, empty where it has none.
ADDED_2_9_SLIDE: tuple[str, ...] = ("dividers",)
#: The field LODESTAR 2.10 adds to a layout itself (both slides'): ``tiers``, the chosen timeline
#: rows — written by :func:`layout_json` and :func:`~.onepager_compare.compare_layout_json` ONLY
#: where a row is drawn, so a slide with nothing chosen is the JSON it was.
ADDED_2_10_SLIDE: tuple[str, ...] = ("tiers",)
#: The fields LODESTAR 2.9 adds to a layout's ITEMS (both slides'), each LAST: a SPLIT bar as it is
#: drawn (:mod:`~schedule_forensics.reports.onepager_splits`) — and, on Compare, its prior ghost.
#: Each is ``None`` or empty but on such an item, and then in no JSON (:func:`plain_items`), so
#: every other item is the JSON it was.
ADDED_2_9_ITEMS: tuple[str, ...] = ("pieces", "dots", "shaded", "mark", "worked")
ADDED_2_9_GHOST: tuple[str, ...] = ("ghost_pieces", "ghost_worked")


#: The field LODESTAR 2.10 adds to a layout's ITEMS (both slides'), LAST: ``percent_label``, the %
#: complete written after the bar's name (:func:`percent_text`), which ``label`` or ``lines`` holds
#: already — for the page's hover. In no JSON where the bar has none (:func:`plain_items`).
ADDED_2_10_ITEMS: tuple[str, ...] = ("percent_label",)


def date_runs_on() -> bool:
    """:data:`DATE_RUNS` as it stands NOW — how another module reads the switch (a copy bound
    at import would not follow it), and what a layout's ``date_runs`` field records."""
    return DATE_RUNS


#: A swimlane's name is set at the largest size that holds it WHOLE: from :func:`lane_name_pt`
#: down to :data:`NAME_FLOOR` in the column as it is, then in a wider column
#: (:data:`GUTTERS`), then down to :data:`NAME_MIN`, then with blank rows under its swimlane,
#: and only then with a word broken where a line ends (no mark added). Line pitch
#: :data:`NAME_PITCH` em; the wrap width is the column's less :data:`NAME_INSET` (the text
#: starts 7 pt in and the exporters' text box ends 1 pt short of the column: an 86-pt CELL in
#: a 94-pt column, wrapped 2 pt inside it).
NAME_FLOOR, NAME_MIN, NAME_STEP, NAME_PITCH = 6.0, 4.5, 0.5, 1.2
NAME_INSET, NAME_CELL_INSET = 10.0, 8.0
#: A wrapped item label's line pitch, in em of the label size (every painter's).
LABEL_PITCH = 1.2
#: A text's box about its centre line, in em: every painter sets a centred run's baseline 0.35
#: em under the centre, and a face's ink lies within 0.8 em above and 0.2 em below a baseline.
TEXT_UP, TEXT_DOWN = 0.45, 0.55
#: How far inside its own row every shape stays, so that a label on the row above or below is
#: never under it: a diamond, a check and a move connector are held to the row's height less
#: the neighbouring label's reach and this margin (they only bind on rows under ~6.6 pt).
ROW_INSET = 0.15
#: The legend: its first entry's left edge (the default name column's right edge, whatever the
#: column widened to), the sizes it steps through to stay within two rows, and the lowest its
#: last row's ink may reach (the exporters' source line begins there). A legend that needs MORE
#: rows takes them: its zone grows UPWARD (``legend_y0`` rises) and the swimlanes get less.
LEGEND_X0 = LANE_COL_X1
LEGEND_SIZES: tuple[float, ...] = (6.5, 5.75, 5.0)
LEGEND_LEAD, LEGEND_ROW_GAP, LEGEND_FLOOR = 6.0, 4.5, 522.5
#: FLAG F6 (one constant, cheap to reverse): the legend's swimlane colour chips LEAVE the
#: legend when keeping them would leave a row off the slide. A chip repeats a name the swimlane
#: column already carries, on its colour — and past two legend rows every further row of chips
#: is taken from the swimlanes: 34 swimlanes drew 33 and left the last off the slide, 32 with
#: long names drew 27, for nothing but the chips (review of 2026-12-01, V2's F4). A slide that
#: holds its whole list WITH the chips keeps them, however many rows they take; one that drops
#: them says so (:func:`legend_chips_note` — the notices, a deck's notes, a PDF's text).
#: ``False``: the chips always stay and the rows give way, as before.
LEGEND_CHIPS_YIELD = True
#: The title and the subtitle: the sizes LODESTAR's slide sets them at when they fit one line
#: each (``.lss-title`` / ``.lss-sub``), the right edge both are held to, and the zone they are
#: fitted inside — under the exporters' marking strip, above the year band. The two exporters
#: have always set them larger (16 pt and 7.5 pt): a painter that keeps that proportion
#: multiplies the layout's ``title_pt`` / ``sub_pt`` by these factors, and the layout has
#: verified the fit at BOTH scales, in both faces.
TITLE_PT, SUB_PT = 15.0, 6.2
TITLE_EXPORT_F, SUB_EXPORT_F = 16.0 / 15.0, 7.5 / 6.2
HEAD_X1, HEAD_Y0, HEAD_Y1, HEAD_GAP = W - 16.0, 11.0, 47.5, 1.5
TITLE_MIN, SUB_MIN = 5.0, 4.0
#: The timescale's labels as every painter sets them (the layout breaks the data-date line
#: where it would cross one): a year label is this size and tracking, drawn in a band wider
#: than :data:`YEAR_MIN_BAND`.
YEAR_LABEL_PT, YEAR_LABEL_TRACK, YEAR_MIN_BAND = 7.0, 0.8, 18.0
#: The data-date marker's HEAD — LODESTAR's slide tops the line with a triangle this far either
#: side of it, in the year row — the air a year label keeps from that head, and how far inside
#: its own band a label moved aside stays (:func:`year_labels`; review of 2026-12-01, V2's F3).
TODAY_MARK_HALF, YEAR_MARK_GAP, YEAR_EDGE = 3.0, 2.0, 1.0

#: The faces one string is set in across the painters — LODESTAR's (IBM Plex Sans 400 / 600,
#: Space Grotesk 600) and the PDF's (Helvetica, Helvetica-Bold). A width is the LARGEST of them
#: (:mod:`~schedule_forensics.reports.onepager_metrics`), so what the layout reserves, each fits.
LABEL_FACES: tuple[str, ...] = (om.SANS_400, om.HELVETICA)
#: ... and a text set INSIDE a bar, which the two exporters and the Polaris² pages set BOLD.
INSIDE_FACES: tuple[str, ...] = (*LABEL_FACES, om.HELVETICA_BOLD)
NAME_FACES: tuple[str, ...] = (om.SANS_600, om.HELVETICA_BOLD)
TITLE_FACES: tuple[str, ...] = (om.DISPLAY_600, om.HELVETICA_BOLD)


def diamond_half(x: float, ms_w: float, x0: float, x1: float, cap: float = math.inf) -> float:
    """A diamond's half-width at ``x``: the slide's, clamped so it overhangs the chart's edges
    ``x0..x1`` by at most :data:`MS_OVERHANG` — and never under that overhang, so a diamond on
    the edge itself still shows (review F1) — and never over ``cap``, the most its own row
    holds (ADR-0545: the 6-pt minimum was taller than a row under 6 pt, on the labels above
    and below it)."""
    return min(cap, max(MS_OVERHANG, min(ms_w / 2, x - x0 + MS_OVERHANG, x1 - x + MS_OVERHANG)))


def row_reach(row_h: float, label_pt: float) -> float:
    """The most a shape may reach above or below its row's centre line without touching the
    label of the row above (whose box ends :data:`TEXT_DOWN` em under ITS centre)."""
    return max(0.3, row_h - TEXT_DOWN * label_pt - ROW_INSET)


def diamond_reserve(ms_w: float, row_h: float, label_pt: float) -> float:
    """The half-width a diamond is PACKED at — the most :func:`diamond_half` draws it on rows
    packed ``row_h`` apart: its slide size, the :data:`MS_OVERHANG` minimum where that is the
    larger, never over the row's reach. The minimum used to be drawn and not packed, so on rows
    under ~10 pt a diamond stood up to 1.9 pt nearer the label before it than the packing's gap
    — nearer than that label's own shape (review of 2026-12-01)."""
    return min(row_reach(row_h, label_pt), max(MS_OVERHANG, ms_w / 2))


def mdy(d: dt.date) -> str:
    """``9/1/26`` — the compact US form the operator's own lists use: two digits for a year of
    2000-2068, FOUR for every other year (``3/1/1975``, ``3/1/0026``, ``3/1/2075``; LODESTAR 2.7,
    debt B — a two-digit label of another century read as a 20yy date: ``3/1/26`` for the year
    26). The two-digit window is the pivot's own (:func:`_year`: ``00``-``68`` are 2000-2068), so
    every label reads back as its own date (verify F7: ``3/1/75`` for 2075 read back as 1975)."""
    if 2000 <= d.year <= 2068:
        return f"{d.month}/{d.day}/{d.year % 100:02d}"
    return f"{d.month}/{d.day}/{d.year:04d}"


def slide_label(name: str, start: dt.date, finish: dt.date, *, runs: bool = False) -> str:
    """An item's label on either slide (ADR-0545, D4): ``Name (m/d/yy \u2013 m/d/yy)`` for an
    activity, ``Name (m/d/yy)`` for a milestone (:data:`MILESTONE_BOTH_DATES`). ``runs``: the
    item's two dates are drawn as runs of their own at the ends of its bar (:data:`DATE_RUNS`,
    :func:`place_runs`) — its label is then the NAME alone, and still this one function's to
    say on both slides."""
    if runs:
        return name
    if start == finish and not MILESTONE_BOTH_DATES:
        return f"{name} ({mdy(finish)})"
    return f"{name} ({mdy(start)} \u2013 {mdy(finish)})"


def percent_text(milestone: bool, percent: float | None, schedule: bool) -> str:
    """The % complete a bar's name is written with (LODESTAR 2.10, R-A195-18): the FILE's own field,
    ``58%`` — on a bar of a ``schedule`` that is in progress, a task's and a summary's alike. ``""``
    for a bar at 0 %, a finished one (its check says so), a milestone, and an Excel list's or a hand
    item. It is never rounded, so 99.6 is never ``100%``; and it is not where the shading ends."""
    if not PERCENT_NUMBERS or milestone or not schedule or percent is None:
        return ""
    return f"{repr(float(percent)).removesuffix('.0')}%" if 0 < percent < 100 else ""


def with_percent(name: str, number: str) -> tuple[str, int]:
    """``name`` as a label writes it — ``number`` (:func:`percent_text`) after it, one blank between
    — and where that blank is, at which no line is broken (:func:`place_label`'s ``tied``; ``0``:
    there is none). With no number, ``name`` as it is."""
    if not number:
        return name, 0
    bare = name.rstrip()
    return (f"{bare} {number}" if bare else number), len(bare)


def number_at(name: str, number: str, lines: Sequence[str]) -> tuple[int, int] | None:
    """Where a label's ``number`` stands: ``(line, place in it)`` in the ``lines`` a painter draws;
    ``None``: it has none. Found by the place :func:`with_percent` gave it, right after the
    ``name``, never by searching for its digits: a name may hold "58%" itself. The letters are
    counted without their blanks, because a wrapped label loses some of them.
    ``lodestar_slide.js`` ``numberAt`` is its twin."""
    left = len("".join(name.split()))
    for n, line in enumerate(lines if number else ()):
        for i, ch in enumerate(line):
            if ch.isspace():
                continue
            if not left:
                return (n, i) if line.startswith(number, i) else None
            left -= 1
    return None


#: What stands for a tied blank while a label is wrapped: no file can hold it, no split sees it.
_TIE = "\x00"


def text_w(s: str, size: float, char_w: float = CHAR_W) -> float:
    """The width ``s`` takes at ``size`` pt in a face whose EVERY glyph advances ``char_w`` em —
    :data:`MONO_CHAR_W` for text a painter sets in a monospace face. (Proportional faces are
    sized glyph by glyph: :func:`label_width`, :func:`name_width`.)"""
    return len(s) * size * char_w


@lru_cache(maxsize=65536)
def _em(text: str, faces: tuple[str, ...]) -> float:
    """``text``'s width in em: the widest of ``faces`` (cached — a layout sizes one string at
    many sizes, and a width is linear in the size). The cache holds 65,536 strings (LODESTAR
    2.5, stage P): a deck's size search measures a 300-task list's wrapped labels at up to 19
    sizes — 37,392 distinct strings measured on the 300-task, 8-swimlane, six-field schedule,
    which 16,384 entries evicted and re-measured (the time a cache size buys, not a value)."""
    return om.widest(text, 1.0, faces)


def label_width(text: str, pt: float) -> float:
    """An item label's (or a legend entry's) width at ``pt`` — the widest of its faces."""
    return _em(text, LABEL_FACES) * pt


def name_width(text: str, pt: float) -> float:
    """A swimlane-name line's width at ``pt`` — the widest of its faces."""
    return _em(text, NAME_FACES) * pt


def mono_width(text: str, pt: float, char_w: float = MONO_CHAR_W) -> float:
    """The width of text a painter sets in a MONOSPACE face on the page (``char_w`` em a glyph)
    and in Helvetica in the PDF — the larger of the two."""
    return max(len(text) * char_w, _em(text, (om.HELVETICA,))) * pt


def _lane_key(name: str) -> str:
    return re.sub(r"\s+", "", name).casefold()


def colour_key(name: str) -> str:
    """A swimlane's identity for a CHOSEN colour (LODESTAR 2.8, item 11): its name with every
    whitespace removed, casefolded — the key under which the slide merges spellings of one lane
    (:func:`_lane_key`), so a choice follows its lane on either page and through a re-map."""
    return _lane_key(name)


def lane_colour(choices: Mapping[str, int] | None, key: str, default: int) -> int:
    """The colour index a swimlane is drawn in: the analyst's choice for its ``key`` when there is
    one and it names a colour (``0`` to ``LANE_COLORS - 1``), else ``default`` — its first-seen
    position modulo :data:`LANE_COLORS`, so a session with no choice draws what it always drew."""
    got = choices.get(key) if choices else None
    if isinstance(got, int) and not isinstance(got, bool) and 0 <= got < LANE_COLORS:
        return got
    return default


def lane_ground(choices: Mapping[str, str] | None, key: str) -> str:
    """The background a swimlane is drawn on (LODESTAR 2.8.1): the analyst's choice for its ``key``
    (:func:`colour_key`) when there is one and it is one of :data:`LANE_GROUND_NAMES`, else ``""``
    — the tint of its own colour, so a session with no choice draws what it always drew."""
    got = choices.get(key) if choices else None
    return got if got in LANE_GROUND_NAMES else ""


def lane_dividers(lanes: Sequence[Lane]) -> list[tuple[int, float]]:
    """``(lane position, y)`` of each line that rules a slide's swimlanes off (LODESTAR 2.9) — THE
    rule: under every swimlane but the slide's last, in the middle of the gap to the next, and
    under the last only when it is on White, where nothing else would say it ends. That one stands
    :data:`LAST_DIVIDER_DY` under its swimlane, not in a gap: there is none, and lower it would cut
    the top of the data-date caption. Both layouts carry the answer (``dividers``) and every
    painter draws it from there: none works out a line."""
    return [
        (i, ln.y1 + (LAST_DIVIDER_DY if i + 1 == len(lanes) else LANE_GAP / 2))
        for i, ln in enumerate(lanes)
        if i + 1 < len(lanes) or ln.ground == "White"
    ]


def _fit_chars(word: str, width: float, measure: Callable[[str], float]) -> int:
    """How many leading characters of ``word`` fit ``width`` (at least one)."""
    lo, hi = 1, len(word)
    while lo < hi:
        mid = (lo + hi + 1) // 2
        if measure(word[:mid]) <= width:
            lo = mid
        else:
            hi = mid - 1
    return lo


def wrap_lines(
    text: str,
    width: float,
    measure: Callable[[str], float],
    *,
    break_words: bool = True,
    whole: Callable[[str], bool] | None = None,
) -> list[str] | None:
    """Word-wrap ``text`` so that every line measures at most ``width`` — NOTHING is cut and no
    mark is added: the lines joined by spaces are the text (ADR-0545). Two words tied by
    :data:`_TIE` are one, and where even they are wider than a line, a letter of the first at least
    stays with the second (LODESTAR 2.10: a % complete never stands alone). A word wider than a line
    is broken where the line ends when ``break_words`` (the pieces join without a space), else
    the answer is ``None`` — the text does not fit that width. ``whole`` names a word that is
    kept unbroken on a line of its own although it measures over ``width`` (a swimlane name's
    word that fits its cell is never broken)."""
    lines: list[str] = []
    cur = ""
    for word in text.split():
        cand = f"{cur} {word}" if cur else word
        if measure(cand) <= width:
            cur = cand
            continue
        if cur:
            lines.append(cur)
            cur = ""
        if whole is not None and whole(word):
            lines.append(word)
            continue
        while measure(word) > width:
            if not break_words:
                return None
            n = _fit_chars(word, width, measure)
            if _TIE in word:
                n = max(1, min(n, word.index(_TIE) - 1))
            lines.append(word[:n])
            word = word[n:]
        cur = word
    if cur:
        lines.append(cur)
    return lines


def lane_name_pt(row_h: float, label_pt: float) -> float:
    """The swimlane name's LARGEST size: the pre-ADR-0540 size at least, growing with the
    labels."""
    base = 7.5 if row_h >= 9 else 6.5
    return min(LANE_NAME_MAX, max(base, label_pt * 0.95))


def _name_sizes(top: float, low: float) -> list[float]:
    sizes: list[float] = []
    pt = top
    while pt > low + 1e-9:
        sizes.append(pt)
        pt -= NAME_STEP
    return [*sizes, min(top, low)]


def name_lines(name: str, pt: float, gutter: float, *, break_words: bool) -> list[str] | None:
    """A swimlane's name as lines at ``pt`` in a name column whose right edge is ``gutter`` —
    whole, or ``None`` when a word does not fit a line and may not be broken. A word is broken
    only when it is wider than the column's CELL (never one that fits it)."""
    width = gutter - LANE_COL_X0 - NAME_INSET
    cell = gutter - LANE_COL_X0 - NAME_CELL_INSET

    def measure(s: str) -> float:
        return name_width(s, pt)

    def fits_cell(word: str) -> bool:
        return om.text_width(word, pt, om.SANS_600) <= cell

    return wrap_lines(
        name, width, measure, break_words=break_words, whole=fits_cell if break_words else None
    )


def name_block(lines: Sequence[str], pt: float) -> float:
    """The band height a swimlane's name needs to hold these lines at ``pt``."""
    return len(lines) * pt * NAME_PITCH + 1.0


def fit_name(
    name: str, top: float, low: float, gutter: float, band_h: float, *, break_words: bool
) -> tuple[float, list[str]] | None:
    """``(size, lines)`` — the largest size from ``top`` down to ``low`` at which the WHOLE name
    fits a band ``band_h`` tall, no word broken; failing every size and only when
    ``break_words``, the name at ``low`` with the words that cannot fit a line broken. ``None``:
    it does not fit this column and band."""
    for pt in _name_sizes(top, low):
        lines = name_lines(name, pt, gutter, break_words=False)
        if lines is not None and name_block(lines, pt) <= band_h + 1e-9:
            return pt, lines
    if break_words:
        pt = min(top, low)
        lines = name_lines(name, pt, gutter, break_words=True)
        if lines is not None and name_block(lines, pt) <= band_h + 1e-9:
            return pt, lines
    return None


def name_need(name: str, gutter: float) -> float:
    """The LEAST band height that holds the whole name in this column (at :data:`NAME_MIN`)."""
    lines = name_lines(name, NAME_MIN, gutter, break_words=False)
    if lines is None:
        lines = name_lines(name, NAME_MIN, gutter, break_words=True) or [name]
    return name_block(lines, NAME_MIN)


def size_notes(
    left_off: int,
    row_h: float,
    label_pt: float,
    n_items: int,
    total_rows: int,
    n_lanes: int,
    what: str,
    said: Words = EXCEL_WORDS,
) -> list[str]:
    """The density sentences: only when the floors had to step down — and, when the list does
    not fit one slide even at the smallest size, how many rows the slide leaves off (ADR-0545;
    it used to draw them off the page). ``said`` is the words of the document(s) laid out
    (:func:`words`): a schedule's tasks are the last of its FLAGGED TASKS, never "rows of the
    sheet", and the remedy is to flag fewer — it has no list to split."""
    lists = "list" if what == "list" else "lists"
    are = "are" if left_off != 1 else "is"

    def counted(n: int, word: str) -> str:
        # a SCHEDULE's count words agree with their number ("1 swimlane"); an Excel list's and
        # a mixed pair's keep 2.4.0's bytes ("1 swimlanes") — words only, no number moves (F2)
        return f"{n} {word}{'' if said.schedule and n == 1 else 's'}"

    if left_off and said.schedule:
        whose = "This schedule" if what == "list" else "This comparison"
        last = (
            f"the last {left_off} of its flagged tasks {are}"
            if what == "list"
            else f"the last {left_off} task{'s' if left_off != 1 else ''} {are}"
        )
        return [
            f"{whose} does not fit one slide even at the smallest size: {last} left off the "
            f"slide (named below) and {n_items} {'is' if n_items == 1 else 'are'} drawn, in "
            f"{counted(total_rows, 'row')} across {counted(n_lanes, 'swimlane')}. Flag fewer "
            "tasks, or split them between two one-pagers."
        ]
    if left_off:
        # a pair of one Excel list and one schedule has no one sheet its rows are the last of
        of = "" if said.mixed else " of the sheet"
        return [
            f"This {what} does not fit one slide even at the smallest size: the last {left_off} "
            f"row{'s' if left_off != 1 else ''}{of} "
            f"{are} left off the slide (named below) and "
            f"{n_items} are drawn, in {total_rows} rows across {n_lanes} swimlanes. Split the "
            f"{lists} into two one-pagers."
        ]
    split = (
        "flagging fewer tasks, or splitting them between two one-pagers"
        if said.schedule
        else f"splitting the {lists} into two one-pagers"
    )
    if row_h < FLOORS[-1][0]:
        return [
            f"Extremely dense {'one-pager' if what == 'list' else 'comparison'}: "
            f"{counted(n_items, 'item')} in {counted(total_rows, 'row')} — labels at "
            f"{label_pt:.1f} pt are too small to read "
            f"comfortably; consider {split}."
        ]
    if row_h < FLOORS[0][0]:
        return [
            f"Dense {'one-pager' if what == 'list' else 'comparison'}: "
            f"{counted(n_items, 'item')} across {counted(n_lanes, 'swimlane')} — labels reduced "
            f"to {label_pt:.1f} pt to fit one slide."
        ]
    return []


def left_off_note(left_off: Sequence[str], said: Words = EXCEL_WORDS) -> list[str]:
    """The notice naming every row the slide could not hold (ADR-0545) — the rows stay in the
    list, in ▦ DATA, in ⤓ EXCEL and in the session record. ``said`` is the words of the
    document(s) laid out (:func:`words`): a schedule is not a list — its selected TASKS do not
    fit (the lead's ruling on B11's V3); an Excel list's, and a mixed pair's, keep their bytes."""
    if not left_off:
        return []
    what = "the selected tasks do not" if said.schedule else "the list does not"
    return [
        f"left off the slide ({what} fit one page; still in the data and the "
        f"Excel export): {'; '.join(left_off)}"
    ]


def legend_chips_note(saved: int, said: Words = EXCEL_WORDS) -> str:
    """What a slide says when its legend gave up the swimlane colour chips
    (:data:`LEGEND_CHIPS_YIELD`): ``saved`` is how many MORE rows the slide would leave off
    with them — a schedule's slide, more TASKS (``said``, :func:`words`)."""
    more = f"{saved} more {said.row}{'s' if saved != 1 else ''}"
    return (
        f"The legend leaves out the swimlane colour chips on this slide: with them {more} "
        "would be left off it. Every swimlane's name stands on its own colour in the swimlane "
        "column."
    )


def left_off_subtitle(subtitle: str, left_off: int, said: Words = EXCEL_WORDS) -> str:
    """The subtitle with the count of rows left off — said on the slide itself; a schedule's
    slide counts its TASKS (``said``, :func:`words`)."""
    if not left_off:
        return subtitle
    count = f"{left_off} {said.row}{'s' if left_off != 1 else ''} left off (does not fit one slide)"
    return f"{subtitle} · {count}" if subtitle else count


def fit_rows(
    pack: Callable[[float, float], dict[int, int]],
    avail: float,
    *,
    floor: tuple[float, float] | None = None,
    label: float | None = None,
) -> tuple[float, float, float, bool]:
    """The sizes at which the rows fill ``avail`` (ADR-0540): ``pack(label_pt, row_h)`` returns
    the rows each swimlane needs at those sizes. The label only ever shrinks from its cap, so
    the iteration converges; the floors step down only when even the smallest label overflows
    the slide, and past the last floor the emergency size keeps it one slide.

    Returns ``(row_h, glyph_h, label_pt, fits)``: ``row_h`` is the row PITCH, always the lane
    area over the rows it holds (the fill); ``glyph_h`` the height the bars, diamonds and labels
    are sized from — the same, except where the packing has no fixed point (a larger diamond
    needs one more row, a row more makes the diamond smaller again, a two-cycle measured at 40
    items): then the glyphs keep the smaller size at which the rows were packed, at most a few
    percent under the pitch, and the pitch still fills the slide.

    A floor whose OWN sizes already need more rows than the area holds is skipped without
    iterating (ADR-0545: nothing larger can fit it either). Past the last floor the sizes carry
    on from it — the label following the row in the last floor's own proportion, down to the
    emergency sizes — instead of restarting from the cap, which landed every such slide on the
    smallest label whatever its rows turned out to be (with both dates on every label more
    lists pass the last floor). The last answer tried is the emergency sizes themselves, so
    ``fits`` is exactly "the rows packed at :data:`EMERGENCY` fit ``avail``" — the capacity a
    trial layout asks about (:func:`emergency_gutter`).

    THE DECK (LODESTAR 2.5, stage P — CONTRACT ruling 28: the text stops shrinking at a 5.0-pt
    label). ``floor`` given: the ladder is that ONE pair ``(row pitch, label)``, and its last check
    and the fallback are AT it — never :data:`EMERGENCY` and never a lower floor (the old ladder is
    reached only with ``floor`` left ``None``; nothing here compares a size with ``EMERGENCY`` on
    that path, so a deck's five-task list keeps its 14-pt label). ``label`` given (with ``floor``):
    the label is FIXED at it and only the pitch is iterated — ``max(row pitch floor, avail /
    rows)``, the fill — keeping the "a row more: size down to it" step, so ``glyph_h`` is still the
    pitch the rows were PACKED at. Both ``None``: exactly the old behaviour."""
    row_h = label_pt = 0.0
    last_row, last_label = FLOORS[-1]
    ladder = (*FLOORS, EMERGENCY) if floor is None else (floor,)
    for row_min, label_min in ladder:
        if label is not None:
            label_min = label
        if max(1, sum(pack(label_min, row_min).values())) * row_min > avail + 0.01:
            row_h, label_pt = row_min, label_min
            continue
        if floor is None and (row_min, label_min) == EMERGENCY:
            label_pt, row_h, ratio = last_label, last_row, last_label / last_row
        else:
            top = max(label_min, LABEL_MAX) if label is None else label
            label_pt, row_h, ratio = top, avail, LABEL_F
        for _ in range(12):
            rows = pack(label_pt, row_h)
            nr = max(row_min, avail / max(1, sum(rows.values())))
            nl = max(label_min, min(label_pt, min(LABEL_MAX, nr * ratio)))
            if label is not None:
                nl = label
            if abs(nr - row_h) < 0.05 and abs(nl - label_pt) < 0.05:
                break
            row_h, label_pt = nr, nl
        need = max(1, sum(pack(label_pt, row_h).values()))
        if need * row_h > avail + 0.01:  # the last pack asked for a row more: size down to it
            row_h = max(row_min, avail / need)
            need = max(1, sum(pack(label_pt, row_h).values()))
        if need * row_h <= avail + 0.01:
            return max(row_h, avail / need), row_h, label_pt, True
    row_min, label_min = EMERGENCY if floor is None else floor
    if label is not None:
        label_min = label
    need = max(1, sum(pack(label_min, row_min).values()))
    if need * row_min <= avail + 0.01:
        return avail / need, row_min, label_min, True
    return row_h, row_h, label_pt, False


# ── the swimlane ladder and the slide's capacity (ADR-0545, D5 / D6) ─────────────────────────

#: ``rows_at(gutter, label_pt, row_h)`` — the rows each swimlane's items pack into when the name
#: column ends at ``gutter`` (the chart begins :data:`CHART_GAP` right of it).
RowsAt = Callable[[float, float, float], dict[int, int]]


@dataclass(frozen=True)
class Frame:
    """What the swimlane ladder settled for one slide: the name column's right edge, the sizes
    at which the rows fill the slide (:func:`fit_rows`), the rows of every swimlane — its
    items', or more where its NAME needs the height (blank rows) — and every name as set:
    ``names[lane] = (size, lines)``, the lines joined by spaces being the whole name."""

    gutter: float
    row_h: float
    glyph_h: float
    label_pt: float
    rows: dict[int, int]
    names: dict[int, tuple[float, list[str]]]


def _band(rows: int, row_h: float) -> float:
    return rows * row_h + 2 * LANE_PAD


def _with_names(rows_at: RowsAt, gutter: float, need: Sequence[float]) -> RowsAt:
    """``rows_at`` with every swimlane given the rows its NAME needs at that row height."""

    def at(g: float, label_pt: float, row_h: float) -> dict[int, int]:
        packed = rows_at(g, label_pt, row_h)
        return {
            li: max(n, math.ceil((need[li] - 2 * LANE_PAD) / row_h - 1e-9))
            for li, n in packed.items()
        }

    return at


def emergency_gutter(
    lane_names: Sequence[str],
    avail: float,
    rows_at: RowsAt,
    *,
    size: tuple[float, float] | None = None,
    gutters: Sequence[float] | None = None,
) -> float | None:
    """THE CAPACITY TRIAL, shared by both slides: the name column (one of :data:`GUTTERS`) at
    which these swimlanes fit ``avail`` at the smallest sizes a slide is drawn at
    (:data:`EMERGENCY`), every swimlane given the rows its whole name needs — the one needing
    the fewest rows — or ``None``: the rows do not fit one slide. Capacity is ROWS.

    A deck (LODESTAR 2.5) asks it at its own ``size`` (:data:`DECK_FLOOR` or a pair of
    :data:`DECK_LADDER`) and in its ONE column (``gutters``); left ``None`` they are the old
    trial's, :data:`EMERGENCY` and :data:`GUTTERS` READ AT CALL TIME (a test rebinds them)."""
    row_min, label_min = EMERGENCY if size is None else size
    best: tuple[int, float] | None = None
    for gutter in GUTTERS if gutters is None else gutters:
        need = [name_need(name, gutter) for name in lane_names]
        rows = sum(_with_names(rows_at, gutter, need)(gutter, label_min, row_min).values())
        if rows * row_min <= avail + 0.01 and (best is None or rows < best[0]):
            best = (rows, gutter)
    return None if best is None else best[1]


def capacity_prefix(total: int, fits: Callable[[int], bool]) -> int:
    """The longest sheet-order prefix of ``total`` rows that ``fits`` (a trial layout) holds —
    found by bisection (dropping rows from the end never makes a slide fuller), every answer
    it returns having been tried. ``0`` when not even the first row fits."""
    if fits(total):
        return total
    lo, hi = 0, total  # fits(lo) or lo == 0; not fits(hi)
    while hi - lo > 1:
        mid = (lo + hi) // 2
        if fits(mid):
            lo = mid
        else:
            hi = mid
    return lo


def frame_lanes(
    lane_names: Sequence[str],
    avail: float,
    rows_at: RowsAt,
    *,
    force: bool = False,
    floor: tuple[float, float] | None = None,
    label: float | None = None,
    gutters: Sequence[float] | None = None,
) -> Frame | None:
    """Settle the name column and the sizes (ADR-0545, D5) — the ladder, in order:

    1. the column as it is, every name whole at :data:`NAME_FLOOR` or larger;
    2. a wider column (:data:`GUTTERS`, the narrowest that does it), same sizes;
    3. names down to :data:`NAME_MIN` — again in the narrowest column that does it, so a slide
       never pays the widest column AND the smallest name when a narrower one holds it;
    4. blank rows under a swimlane whose name is taller than its items' rows — granted only
       while the rows still fit the slide at the smallest sizes (:func:`emergency_gutter`);
    5. a word wider than a line broken where the line ends.

    ``None`` when not even step 5 fits: the caller leaves rows off (:func:`capacity_prefix`).
    ``force`` returns the smallest frame regardless (a slide is never refused outright).

    A DECK's page (LODESTAR 2.5) passes ``floor`` / ``label`` to :func:`fit_rows` (its one-page
    try: ``floor=DECK_FLOOR``; a page of a K-slide deck: the deck's pair, the label fixed) and its
    ONE name column as ``gutters``: steps 1-5 then run at that column alone (step 4's trial at
    ``floor``). The defaults are the old ladder, unchanged."""
    n = len(lane_names)
    solved: dict[float, tuple[float, float, float, bool, dict[int, int]]] = {}
    columns = GUTTERS if gutters is None else gutters  # read at CALL time (a test rebinds it)

    def solve(gutter: float, at: RowsAt) -> tuple[float, float, float, bool, dict[int, int]]:
        def pack(lp: float, rh: float) -> dict[int, int]:
            return at(gutter, lp, rh)

        # the old call exactly as HEAD made it (a test stands in for ``fit_rows`` with the old
        # two-argument signature); the deck's floor and label only when the deck asks
        if floor is None and label is None:
            row_h, glyph_h, label_pt, fits = fit_rows(pack, avail)
        else:
            row_h, glyph_h, label_pt, fits = fit_rows(pack, avail, floor=floor, label=label)
        return row_h, glyph_h, label_pt, fits, at(gutter, label_pt, glyph_h)

    def names_in(
        gutter: float, low: float, rows: dict[int, int], row_h: float, label_pt: float, brk: bool
    ) -> dict[int, tuple[float, list[str]]] | None:
        top = lane_name_pt(row_h, label_pt)
        out: dict[int, tuple[float, list[str]]] = {}
        for li in range(n):
            got = fit_name(
                lane_names[li], top, low, gutter, _band(rows[li], row_h), break_words=brk
            )
            if got is None:
                return None
            out[li] = got
        return out

    for low in (NAME_FLOOR, NAME_MIN):  # steps 1-2, then 3
        for gutter in columns:
            if any(name_lines(s, low, gutter, break_words=False) is None for s in lane_names):
                continue  # a word does not fit a line of this column at any size of this step
            if gutter not in solved:
                solved[gutter] = solve(gutter, rows_at)
            row_h, glyph_h, label_pt, fits, rows = solved[gutter]
            if not fits:
                break  # a wider column leaves the chart narrower: no fewer rows
            names = names_in(gutter, low, rows, row_h, label_pt, False)
            if names is not None:
                return Frame(gutter, row_h, glyph_h, label_pt, rows, names)
    trial = EMERGENCY if floor is None else (floor[0], floor[1] if label is None else label)
    chosen = emergency_gutter(lane_names, avail, rows_at, size=trial, gutters=columns)  # 4-5
    if chosen is None and not force:
        return None
    gutter = columns[-1] if chosen is None else chosen
    need = [name_need(name, gutter) for name in lane_names]
    row_h, glyph_h, label_pt, _fits, rows = solve(gutter, _with_names(rows_at, gutter, need))
    names = names_in(gutter, NAME_MIN, rows, row_h, label_pt, True)
    if names is None:  # only when forced: the names as they are at the smallest size
        names = {
            li: (
                NAME_MIN,
                name_lines(lane_names[li], NAME_MIN, gutter, break_words=True) or [lane_names[li]],
            )
            for li in range(n)
        }
    return Frame(gutter, row_h, glyph_h, label_pt, rows, names)


class _Trial(Protocol):
    """What :func:`settle_capacity` reads of a scene — either slide's."""

    @property
    def lane_names(self) -> list[str]: ...
    @property
    def avail(self) -> float: ...
    @property
    def rows_at(self) -> RowsAt: ...
    @property
    def legend_y0(self) -> float: ...


_SceneT = TypeVar("_SceneT", bound=_Trial)
_LayoutT = TypeVar("_LayoutT")


def settle_capacity(
    total: int,
    scene: Callable[[int, bool], _SceneT],
    draw: Callable[[_SceneT, Frame, int], _LayoutT],
) -> _LayoutT:
    """THE CAPACITY DECISION, shared by both slides (ADR-0545) — what is drawn when the list
    may not fit one slide. ``scene(k, with_chips)`` readies the first ``k`` rows of the sheet,
    its legend with or without one colour chip per swimlane; ``draw(scene, frame, saved)`` lays
    it out, ``saved`` being the rows the slide draws BECAUSE the chips left its legend (``0``:
    they are in it).

    1. The whole list with the whole legend, when the slide holds it.
    2. Otherwise the legend's swimlane chips give way before a row does
       (:data:`LEGEND_CHIPS_YIELD`): they repeat names the swimlane column already carries,
       and every legend row past the second is taken from the swimlanes. They leave only when
       that draws MORE rows — a legend of one or two rows costs the swimlanes nothing, and
       then the chips stay.
    3. What still does not fit leaves the LAST rows of the sheet off the slide, by name: the
       longest prefix the slide holds (:func:`capacity_prefix`), drawn at the smallest sizes."""

    def held(with_chips: bool) -> int:
        def fits(k: int) -> bool:
            sc = scene(k, with_chips)
            return emergency_gutter(sc.lane_names, sc.avail, sc.rows_at) is not None

        return max(1, capacity_prefix(total - 1, fits) if total > 1 else 0)

    def forced(k: int, with_chips: bool, saved: int) -> _LayoutT:
        kept = scene(k, with_chips)
        frame = frame_lanes(kept.lane_names, kept.avail, kept.rows_at, force=True)
        if frame is None:  # ``force`` always answers
            raise ValueError("nothing to lay out")
        return draw(kept, frame, saved)

    whole = scene(total, True)
    frame = frame_lanes(whole.lane_names, whole.avail, whole.rows_at)
    if frame is not None:
        return draw(whole, frame, 0)
    keep = held(True)
    bare = scene(total, False)
    if LEGEND_CHIPS_YIELD and bare.legend_y0 > whole.legend_y0:
        frame = frame_lanes(bare.lane_names, bare.avail, bare.rows_at)
        if frame is not None:
            return draw(bare, frame, total - keep)
        more = held(False)
        if more > keep:
            return forced(more, False, more - keep)
    return forced(keep, True, 0)


# ── where a label sits (ADR-0545, D6: never clipped) ─────────────────────────────────────────


@dataclass(frozen=True)
class DateRun:
    """One of a bar's two DATE RUNS, placed (:data:`DATE_RUNS`, :func:`place_runs`): ``text``
    (``m/d/yy``) on its bar's own row at ``x`` — ``anchor`` ``end``: it runs LEFT of ``x`` —
    either beside the bar or ``inside`` it, and ``width``, what the layout reserved for it (the
    bolder face too when it is inside, as for an inside label)."""

    text: str
    x: float
    anchor: str
    inside: bool
    width: float

    @property
    def span(self) -> tuple[float, float]:
        """The run's x-extent."""
        return (
            (self.x - self.width, self.x) if self.anchor == "end" else (self.x, self.x + self.width)
        )


@dataclass(frozen=True)
class LabelSpot:
    """One row's label, placed. ``anchor`` / ``x`` are the text's (``end``: it runs LEFT of
    ``x``); ``ext0..ext1`` everything the SHAPE's row holds for this item (shape, check, label
    or tag — and its date runs); ``done_x`` the check's centre (``None``: no check); ``tag_x``
    a NEW / REMOVED tag's left edge; ``width`` the label's own width (its widest line, the
    trailing run included). ``lines`` / ``below`` are set when the label sits on ROWS OF ITS
    OWN under the shape: its lines (one or more — never cut) and the x-extent those rows hold
    for it. ``start`` / ``finish`` are a bar's two date runs when it draws them
    (:func:`place_runs`) — the label is then its name alone; ``None`` each for every other
    item, whose one label carries its dates."""

    anchor: str
    x: float
    ext0: float
    ext1: float
    inside: bool
    done_x: float | None
    tag_x: float
    width: float
    lines: tuple[str, ...] = ()
    below: tuple[float, float] | None = None
    start: DateRun | None = None
    finish: DateRun | None = None


#: The painters stroke an outside label 0.42 em wide in the slide's ground (ADR-0543): this much
#: halo, in em, stands around its ink.
LABEL_HALO = 0.21
#: A label set BETWEEN a row's PRIOR ghost and its CURRENT shape stands :data:`LABEL_GAP` from
#: the shape it names and at least this far from the ghost — twice that gap, and never under an
#: em (:func:`place_label`).
LABEL_GAP, GHOST_CLEAR = 3.0, 6.0
#: The air an item's extent keeps BEYOND an outside date run that ends it (:func:`place_runs`).
#: Two neighbours of a row stand 4 pt apart (:func:`take_row`) — one point more than a label
#: stands from its own shape (:data:`LABEL_GAP`), so a label is always nearer its own shape
#: than the next item's. A date stands :data:`DATE_GAP` from its bar: without this air the next
#: item could stand 4 pt from a date whose own bar is 5 pt away, and the date would read as the
#: neighbour's. With it the neighbour is 6 pt away — the same one point further than the date's
#: own bar. ``0.0``: an item's extent is exactly what it draws (and that margin is gone).
DATE_AIR = DATE_GAP - LABEL_GAP


def place_label(
    label: str,
    left: float,
    right: float,
    bar: tuple[float, float] | None,
    chart: tuple[float, float],
    label_pt: float,
    *,
    extra_w: float = 0.0,
    tag_w: float = 0.0,
    done_r: float = 0.0,
    inside_first: bool = False,
    own: tuple[float, float] | None = None,
    gap: tuple[float, float] | None = None,
    shaft: tuple[float, float] | None = None,
    under: float | None = None,
    inside: bool = True,
    tied: int = 0,
) -> LabelSpot:
    """Where ``label`` goes for a row occupying ``left..right`` of the chart ``chart`` — the
    FIRST of these that holds the whole of it (ADR-0545, D6):

    0. inside its bar, where the slide has always put it there (``inside_first``);
    1. right of the shape;  2. left of it (end-anchored);
    3. INSIDE the bar — any solid bar ``bar``, matched, complete or thin — its check beside the
       bar where there is room, else inside it before the label;
    4. on rows of its own directly under the shape, wrapped to the chart's width when one line
       cannot hold it.

    WHOSE SHAPE (review of 2026-12-01). A compared row holds two shapes — where the item IS and
    the ghost of where it WAS — and the label states the CURRENT dates, so it never stands
    beside the ghost. ``own`` is the CURRENT shape's extent within ``left..right`` (``None``:
    the row is one shape). A side (1, 2) is taken only when the row ends there with the current
    shape; where the ghost ends it, the label goes

    2b. BETWEEN the two, beside the current shape, when ``gap`` — the free span between ghost
        and shape, ``None`` when there is none or the move's connector would cross a label
        there — holds it :data:`GHOST_CLEAR` (and an em) clear of the ghost;

    then 3 and 4 as above, and its own rows (4) start under the CURRENT shape. ``shaft`` is the
    x-span of the move's connector where it runs too LOW for a label inside the bar (a small
    row lowers it onto the bar): a label is not set inside (3) across it. The check of a label
    that is not beside its shape follows the same order — the current shape's side, the gap —
    before the row's end.

    It is never clipped and never leaves the chart. ``extra_w`` is the width of a run that
    follows the label (a risk's impact), ``tag_w`` of a tag box after it, ``done_r`` the check's
    radius (``0``: none). ``under`` is where a label on rows of its own (4) begins when that is
    not the current shape's left end — a bar's own left end, when ``own`` reaches further left
    than the bar because the bar's start date stands there (:func:`place_runs`).

    ``inside=False`` never sets the label inside its bar — steps 0 and 3 are passed over, so it
    goes beside the shape (1, 2, 2b) or on rows of its own (4): the one label of a bar whose
    dates have no place at its ends, with the dates at the bar (:data:`DATE_RUNS`; the
    operator's ruling of 2026-12-02: "put the start and finish next to the title one whichever
    side works").

    ``tied`` is the place in ``label`` of the blank before a % complete, where no line is broken
    (:func:`with_percent`; ``0``: none)."""
    x0, x1 = chart
    cl, cr = (left, right) if own is None else own
    lw = label_width(label, label_pt) + extra_w
    full = lw + (tag_w + 2 if tag_w else 0.0)
    # INSIDE its bar a label is set BOLD by the two exporters and the Polaris² pages (white on
    # the bar's colour), so there it must hold the bolder face too — "the larger wins". Sized
    # for the regular faces alone, over 850 inside labels of the seeded population were up to
    # 6 % wider in the PDF than the width reserved for them, held only by its squeeze (measured
    # by the painter stage, which asserts that no slide of that population needs a squeeze)
    lw_in = max(lw, om.text_width(label, label_pt, om.HELVETICA_BOLD) + extra_w)
    full_in = lw_in + (tag_w + 2 if tag_w else 0.0)
    chk = 2 * done_r + DONE_GAP if done_r else 0.0
    bar_w = bar[1] - bar[0] if bar is not None else 0.0
    if inside and inside_first and bar is not None and not done_r and full_in + 4 <= bar_w:
        return LabelSpot("start", bar[0] + 2, left, right, True, None, bar[0] + 4 + lw_in, lw_in)
    if cr >= right - 1e-6 and right + LABEL_GAP + chk + full <= x1 + 1:
        lx = right + LABEL_GAP + chk
        done_x = right + LABEL_GAP + done_r if done_r else None
        return LabelSpot("start", lx, left, lx + full, False, done_x, lx + lw + 2, lw)
    if cl <= left + 1e-6 and left - LABEL_GAP - chk - full >= x0 - 1:
        lx = left - LABEL_GAP - chk
        done_x = left - LABEL_GAP - done_r if done_r else None
        return LabelSpot("end", lx, lx - full, right, False, done_x, lx - tag_w, lw)
    if gap is not None:  # between the ghost and the current shape, beside the shape
        clear = max(GHOST_CLEAR, label_pt)
        if gap[1] <= cl + 1e-6 and cl - LABEL_GAP - chk - full >= gap[0] + clear:
            lx = cl - LABEL_GAP - chk
            done_x = cl - LABEL_GAP - done_r if done_r else None
            return LabelSpot("end", lx, left, right, False, done_x, lx - tag_w, lw)
        if gap[0] >= cr - 1e-6 and cr + LABEL_GAP + chk + full <= gap[1] - clear:
            lx = cr + LABEL_GAP + chk
            done_x = cr + LABEL_GAP + done_r if done_r else None
            return LabelSpot("start", lx, left, right, False, done_x, lx + lw + 2, lw)
    # the check when the label is not beside the shape: beside the CURRENT shape where the row
    # ends with it, else in the gap between it and its ghost, else at the row's end, else on it
    done_x, ext0, ext1, lead = None, left, right, 0.0
    if done_r:
        done_x, ext0, ext1 = _check_beside(left, right, (cl, cr), chart, label_pt, done_r, gap)
        if done_x is None:
            lead = chk
            done_x = (bar[0] if bar is not None else cl) + 2 + done_r
    if inside and bar is not None and full_in + 4 + lead <= bar_w:
        lx = bar[0] + 2 + lead
        if shaft is None or lx + lw_in <= shaft[0] or lx >= shaft[1]:
            return LabelSpot("start", lx, ext0, ext1, True, done_x, lx + lw_in + 2, lw_in)
    # rows of its own: the tag stays on the shape's row — after it, before it, else on it
    tag_x = 0.0
    if tag_w:
        if ext1 + 3 + tag_w <= x1 + 1:
            tag_x = ext1 + 3
            ext1 = tag_x + tag_w
        elif ext0 - 3 - tag_w >= x0 - 1:
            tag_x = ext0 - 3 - tag_w
            ext0 = tag_x
        else:
            tag_x = max(x0, min(left + 2 + lead, x1 - tag_w))
    room = x1 - x0 - 2

    def measure(s: str) -> float:
        return label_width(s.replace(_TIE, " ") if tied else s, label_pt)

    if lw <= room:
        lines, width = [label], lw
    else:
        whole = f"{label[:tied]}{_TIE}{label[tied + 1 :]}" if tied else label
        lines = wrap_lines(whole, room, measure) or [label]
        if extra_w and measure(lines[-1]) + extra_w > room:  # the run follows the LAST line
            tail = wrap_lines(lines[-1], max(room - extra_w, room * 0.25), measure) or [lines[-1]]
            lines = [*lines[:-1], *tail]
        lines = [s.replace(_TIE, " ") for s in lines]
        width = max([*(measure(s) for s in lines[:-1]), measure(lines[-1]) + extra_w])
    # under the CURRENT shape, not its ghost
    lx = max(x0 + 1, min(cl if under is None else under, x1 - 1 - width))
    return LabelSpot(
        "start", lx, ext0, ext1, False, done_x, tag_x, width, tuple(lines), (lx, lx + width)
    )


def _check_beside(
    left: float,
    right: float,
    own: tuple[float, float],
    chart: tuple[float, float],
    label_pt: float,
    done_r: float,
    gap: tuple[float, float] | None,
) -> tuple[float | None, float, float]:
    """``(done_x, ext0, ext1)``: the check of an item whose label is not beside its shape, and what
    the row then holds — beside the CURRENT shape ``own`` where the row ends with it, else in the
    ``gap`` between it and its ghost, else at the row's end. ``None``: only ON the shape."""
    room = LABEL_GAP + 2 * done_r
    fits_right, fits_left = right + room <= chart[1] + 1, left - room >= chart[0] - 1
    at_right, at_left = own[1] >= right - 1e-6, own[0] <= left + 1e-6
    in_gap = gap is not None and gap[1] - gap[0] >= room + max(GHOST_CLEAR, label_pt)
    if fits_right and (at_right or not ((fits_left and at_left) or in_gap)):
        return right + LABEL_GAP + done_r, left, right + room
    if fits_left and (at_left or not in_gap):
        return left - LABEL_GAP - done_r, left - room, right
    if gap is not None and in_gap:
        beside = gap[1] <= own[0] + 1e-6
        return (own[0] - LABEL_GAP - done_r if beside else own[1] + LABEL_GAP + done_r), left, right
    return None, left, right


def inside_width(text: str, pt: float) -> float:
    """The width a DATE RUN set inside its bar is given: the widest of the faces a painter sets
    an inside text in — a label's own and the bolder one of the two exporters and the Polaris²
    pages ("the larger wins", as :func:`place_label` sizes an inside label)."""
    return _em(text, INSIDE_FACES) * pt


def name_air(name: str, date: DateRun, label_pt: float, *, tag_far: bool = False) -> float:
    """The air a bar's NAME keeps beyond itself where it stands beyond its own OUTSIDE ``date``
    (:func:`place_runs`; the D1 attack's F5, 2026-12-02) — so that, in every face a painter
    sets them in, the name stands nearer its own date than any shape of another item.

    A date's cell is sized in the WIDEST face (:data:`LABEL_FACES`: IBM Plex Sans for digits
    and slashes), so in a narrower one (Helvetica in the PDF, Arial on a Polaris² page) its ink
    ends SHORT of the cell — and the name, set :data:`LABEL_GAP` beyond the cell, stands that
    much further from its date. The next item of the row stands 4 pt beyond the name's own
    cell (:func:`take_row`), plus whatever the NAME's ink lacks of its cell in that face. The
    name keeps the difference — the most it is in any of the faces, never below nothing — so
    the next item is one point further than the name's own date everywhere, the margin a label
    always had (4 against :data:`LABEL_GAP`). ``tag_far``: a tag ENDS the name's run (a tag
    after a start-anchored name) — its box stands where the layout put it in every face, so
    the name's own shortfall buys nothing there."""
    air = 0.0
    for face in LABEL_FACES:  # each width in em, cached (:func:`_em`), at the label's size
        lacks = date.width - _em(date.text, (face,)) * label_pt
        own = 0.0 if tag_far else (_em(name, LABEL_FACES) - _em(name, (face,))) * label_pt
        air = max(air, lacks - own)
    return air


def dots_air(label_pt: float) -> float:
    """What the dotted line keeps off a text that stands in a stop: its halo and half a point."""
    return LABEL_HALO * label_pt + 0.5


@dataclass(frozen=True)
class SplitRow:
    """A SPLIT bar's row, as its texts see it (LODESTAR 2.9, R-A193-18, 19). A text stands wholly
    in one piece (in the bar's inside ink), beside the bar, or wholly in one stop (as an OUTSIDE
    text, the dotted line broken under it) — never across an edge. A piece holds what its TRUE
    width holds, never what it was widened to; a stop what the widening left of it.

    ``ghosts`` are the prior ghost's shapes on that row (Compare): a text in a stop keeps
    ``max(GHOST_CLEAR, label_pt)`` off each. ``shaft`` is the move's connector where it runs too
    low for a text inside a bar, ``low`` where it runs too low for a text in a stop, which has a
    halo: neither is ever under one."""

    bar: SplitBar
    label_pt: float
    ghosts: tuple[Run, ...] = ()
    shaft: Run | None = None
    low: Run | None = None

    def rooms(self, taken: Iterable[Run] = ()) -> list[tuple[bool, float, float]]:
        """``(in a piece, x0, x1)``: every stretch of the bar a text may fill, left to right,
        clear of the texts already there (``taken``). A text in a stop leaves a dot at least on
        each side of it, so a stop never shows as a text alone."""
        spans, dot = list(taken), dots_air(self.label_pt) + DOTS_MIN
        apart = max(DATE_SPLIT, dots_air(self.label_pt) + dot)
        clear = max(GHOST_CLEAR, self.label_pt)
        in_piece = [
            *((a - DATE_SPLIT, b + DATE_SPLIT) for a, b in spans),
            *([self.shaft] if self.shaft is not None else []),
        ]
        in_stop = [
            *((a - apart, b + apart) for a, b in spans),
            *((a - clear, b + clear) for a, b in self.ghosts),
            *([self.low] if self.low is not None else []),
        ]
        out: list[tuple[bool, float, float]] = []
        last = len(self.bar.cells) - 1
        for n, cell in enumerate(self.bar.cells):
            if cell.worked:
                a, b = cell.true[0] + DATE_PAD, cell.true[1] - DATE_PAD
            else:  # the pad a text keeps from a shape beside it; a window's edge is no shape
                a = cell.drawn[0] + (max(LABEL_GAP, dot) if n else DATE_PAD)
                b = cell.drawn[1] - (max(LABEL_GAP, dot) if n < last else DATE_PAD)
            for u, v in sorted(in_piece if cell.worked else in_stop):
                if u >= b or v <= a:
                    continue
                if u > a:
                    out.append((cell.worked, a, u))
                a = v
            if b > a:
                out.append((cell.worked, a, b))
        return out

    def dates(
        self, start: str | None, finish: str | None
    ) -> tuple[DateRun | None, DateRun | None] | None:
        """The date runs that have no room beside the bar (``None``: it stands there), each at
        its own END of the bar in view, wholly in the stretch that ends there — the piece, or the
        stop a date window's edge cuts. Never in a piece further in: at a piece's end a date reads
        as that piece's own, and the task's is another. ``None``: no place."""
        rooms, first, last = self.rooms(), self.bar.cells[0], self.bar.cells[-1]
        one = two = None
        if start is not None:
            wide = (inside_width if first.worked else label_width)(start, self.label_pt)
            one = DateRun(start, first.true[0] + DATE_PAD, "start", first.worked, wide)
        if finish is not None:
            wide = (inside_width if last.worked else label_width)(finish, self.label_pt)
            two = DateRun(finish, last.true[1] - DATE_PAD, "end", last.worked, wide)
        for run in (one, two):
            if run is not None and not any(
                a - 1e-6 <= run.span[0] and run.span[1] <= b + 1e-6
                for piece, a, b in rooms
                if piece is run.inside
            ):
                return None
        if one is not None and two is not None and one.span[1] + DATE_SPLIT > two.span[0] + 1e-6:
            return None
        return one, two

    def settle(
        self,
        spot: LabelSpot,
        label: str,
        left: float,
        right: float,
        own: Run,
        chart: Run,
        *,
        extra_w: float = 0.0,
        tag_w: float = 0.0,
        done_r: float = 0.0,
        gap: Run | None = None,
        dates: Iterable[DateRun] = (),
        first: bool = False,
        pieces: bool = True,
    ) -> LabelSpot:
        """``spot`` — where :func:`place_label` puts ``label`` when it is given no bar to set it
        in — unless that is on rows of its own and the bar still has a place for it: a piece that
        holds the whole of it (``pieces``; ``first``: such a piece comes before the bar's sides),
        else a stop that does, in the middle of what is free. A check with no room beside the bar
        stands wholly on one piece, and so does the tag of a label on rows of its own."""
        if spot.below is None and not first:
            return spot
        pt, taken = self.label_pt, [run.span for run in dates]
        done_x: float | None = None
        ext0, ext1 = left, right
        if done_r:
            done_x, ext0, ext1 = _check_beside(left, right, own, chart, pt, done_r, gap)
        on_bar = bool(done_r) and done_x is None
        lead = 2 * done_r + DONE_GAP if on_bar else 0.0
        tag = tag_w + 2 if tag_w else 0.0
        if pieces:
            lw = max(label_width(label, pt), om.text_width(label, pt, om.HELVETICA_BOLD)) + extra_w
            for piece, a, b in self.rooms(taken):
                if piece and lead + lw + tag <= b - a:
                    lx, at = a + lead, a + done_r if on_bar else done_x
                    return LabelSpot("start", lx, ext0, ext1, True, at, lx + lw + 2, lw)
        if spot.below is None:
            return spot

        def on(width: float, else_at: float) -> float:
            """Where a mark ``width`` wide begins: in the first piece with room, else a stop."""
            rooms = sorted(self.rooms(taken), key=lambda room: not room[0])
            return next((a for _p, a, b in rooms if width <= b - a), else_at)

        if on_bar and spot.done_x is not None:
            done_x = on(2 * done_r, spot.done_x - done_r) + done_r
            taken.append((done_x - done_r, done_x + done_r))
        lw = label_width(label, pt) + extra_w
        for piece, a, b in self.rooms(taken):
            if not piece and lw + tag <= b - a:
                lx = (a + b - lw - tag) / 2
                return LabelSpot("start", lx, ext0, ext1, False, done_x, lx + lw + 2, lw)
        at = spot.tag_x
        if tag_w and left <= at + 1e-6 and at + tag_w <= right + 1e-6:
            at = on(tag_w, at)
        return replace(spot, done_x=done_x, tag_x=at)


def place_runs(
    name: str,
    start: str,
    finish: str,
    bar: tuple[float, float],
    chart: tuple[float, float],
    label_pt: float,
    *,
    solid: bool = True,
    left: float | None = None,
    right: float | None = None,
    extra_w: float = 0.0,
    tag_w: float = 0.0,
    done_r: float = 0.0,
    inside_first: bool = False,
    gap: tuple[float, float] | None = None,
    shaft: tuple[float, float] | None = None,
    split: SplitRow | None = None,
    tied: int = 0,
) -> LabelSpot | None:
    """THE THREE RUNS OF A BAR (:data:`DATE_RUNS`; operator ruling of 2026-12-01) — its start
    date at its left end, its finish date at its right end, and its ``name`` — or ``None``: the
    item is drawn exactly as 2.2 drew it, ONE label carrying both dates (:func:`place_label`,
    which the caller then calls with 2.2's own arguments). ``None`` is the answer whenever the
    switch is off, and — all or nothing for an item — whenever a date has no place.

    ``bar`` is the shape the dates stand at, ``left..right`` everything else the row holds for
    the item (a compared row's PRIOR ghost and its move's connector; default: the bar alone),
    ``start`` / ``finish`` the two dates as text.

    EACH DATE, the first place that holds it:

    1. BESIDE the bar — the start date end-anchored :data:`DATE_GAP` left of the bar's start,
       the finish date :data:`DATE_GAP` right of its end — inside the chart, and by the three
       rules :func:`place_label` already keeps for a label: that side only where the row ENDS
       with this bar; where a ghost ends it instead, the free span between ghost and bar
       (``gap`` — ``None`` when the move's connector would cross a text there),
       ``max(GHOST_CLEAR, label_pt)`` clear of the ghost;
    2. INSIDE the bar at that end, :data:`DATE_PAD` in — a ``solid`` bar only (a ghost is an
       outline: nothing is set inside one), wide enough for what must be inside it
       (:func:`inside_width`, :data:`DATE_SPLIT` between the two dates), and never ACROSS a
       connector that runs too low (``shaft``).

    THE NAME is then placed by :func:`place_label` itself — its order, its check, its tag, its
    trailing run (``extra_w``, ``tag_w``, ``done_r``, ``inside_first`` are passed through): the
    bar PLUS its outside dates is the shape it stands beside, the room the inside dates leave
    is the bar it may stand inside, and on rows of its own it begins under the bar's own left
    end. The check stays with the name (ADR-0526).

    A complete bar's check and a tag have a last resort ON the bar; when either would stand on
    a date the item is 2.2's too (``None``) — a date is never drawn under a mark of its own
    item, and nothing is ever dropped.

    THE EXTENT the row holds for the item (``ext0..ext1``) is everything it draws, and
    :data:`DATE_AIR` beyond a date that ends it — so that the item packed next to it stands
    further from that date than the date's own bar does — or, where the NAME ends it beyond a
    date, :func:`name_air` beyond the name: the next item then stands further from the name
    than the name's own date does, in every face a painter sets them in. Between a date and
    the PRIOR ghost (``gap``) the name holds that ghost ``LABEL_GAP + 1 +`` its air off, where
    that is more than ``max(GHOST_CLEAR, label_pt)``.

    A SPLIT bar (``split``, LODESTAR 2.9): beside it nothing changes. A date with no room there
    goes where :meth:`SplitRow.dates` finds one; the name first in a piece where a solid bar would
    take it first (``inside_first``), then beside the bar, then where :meth:`SplitRow.settle` finds
    it a place, and only then on rows of its own.

    ``tied``: as :func:`place_label`'s."""
    if not DATE_RUNS:
        return None
    x0, x1 = chart
    b0, b1 = bar
    row_l = b0 if left is None else left
    row_r = b1 if right is None else right
    sw, fw = label_width(start, label_pt), label_width(finish, label_pt)
    sw_in, fw_in = inside_width(start, label_pt), inside_width(finish, label_pt)
    clear = max(GHOST_CLEAR, label_pt)
    if b0 <= row_l + 1e-6:  # the row ends there with this bar
        s_out = b0 - DATE_GAP - sw >= x0 - 1
    else:  # a ghost or a connector stands there: only BETWEEN it and the bar
        s_out = gap is not None and gap[1] <= b0 + 1e-6 and b0 - DATE_GAP - sw >= gap[0] + clear
    if b1 >= row_r - 1e-6:
        f_out = b1 + DATE_GAP + fw <= x1 + 1
    else:
        f_out = gap is not None and gap[0] >= b1 - 1e-6 and b1 + DATE_GAP + fw <= gap[1] - clear
    held_in: tuple[DateRun | None, DateRun | None] | None = None
    if split is not None:
        held_in = split.dates(None if s_out else start, None if f_out else finish)
        if held_in is None:
            return None
    elif not (s_out and f_out):
        if not solid:
            return None
        held = (0.0 if s_out else sw_in) + (0.0 if f_out else fw_in)
        apart = 0.0 if s_out or f_out else DATE_SPLIT
        if 2 * DATE_PAD + held + apart > b1 - b0:
            return None
        if shaft is not None:
            if not (s_out or b0 + DATE_PAD + sw_in <= shaft[0] or b0 + DATE_PAD >= shaft[1]):
                return None
            if not (f_out or b1 - DATE_PAD <= shaft[0] or b1 - DATE_PAD - fw_in >= shaft[1]):
                return None
    s_run = (
        DateRun(start, b0 - DATE_GAP, "end", False, sw)
        if s_out
        else DateRun(start, b0 + DATE_PAD, "start", True, sw_in)
    )
    f_run = (
        DateRun(finish, b1 + DATE_GAP, "start", False, fw)
        if f_out
        else DateRun(finish, b1 - DATE_PAD, "end", True, fw_in)
    )
    if held_in is not None:
        s_run, f_run = held_in[0] or s_run, held_in[1] or f_run
    # the name's shape: the bar and the dates beside it; its bar: the room the inside dates
    # leave (place_label sets an inside label 2 pt in from each end of the bar it is given —
    # DATE_PAD — so the name stands DATE_SPLIT from an inside date)
    own = (s_run.span[0] if s_out else b0, f_run.span[1] if f_out else b1)
    room: tuple[float, float] | None = None
    if solid and split is None:
        room = (
            b0 if s_out else b0 + sw_in + DATE_SPLIT,
            b1 if f_out else b1 - fw_in - DATE_SPLIT,
        )
    # a name that stands beyond an outside date keeps air beyond itself (name_air): what the
    # date's ink lacks of its cell in a narrower face, less what the name's own ink lacks
    if gap is not None:  # a date between ghost and bar leaves the name the rest of that span,
        # its ghost held off the name one point further than the name's own date
        if s_out and b0 > row_l + 1e-6:
            air = name_air(name, s_run, label_pt)
            gap = (gap[0] + max(0.0, LABEL_GAP + 1.0 + air - clear), own[0])
        if f_out and b1 < row_r - 1e-6:
            air = name_air(name, f_run, label_pt, tag_far=tag_w > 0)
            gap = (own[1], gap[1] - max(0.0, LABEL_GAP + 1.0 + air - clear))
    whole = (min(row_l, own[0]), max(row_r, own[1]))
    spot = place_label(
        name,
        *whole,
        room,
        chart,
        label_pt,
        extra_w=extra_w,
        tag_w=tag_w,
        done_r=done_r,
        inside_first=inside_first and solid,
        own=own,
        gap=gap,
        shaft=shaft,
        under=b0,
        tied=tied,
    )
    if split is not None:
        spot = split.settle(
            spot,
            name,
            *whole,
            own,
            chart,
            extra_w=extra_w,
            tag_w=tag_w,
            done_r=done_r,
            gap=gap,
            dates=(s_run, f_run),
            first=inside_first and solid and not done_r,
        )
    marks: list[tuple[float, float]] = []
    if spot.below is None:  # the name (and a tag before an end-anchored one) on the bar's row
        if spot.anchor == "end":
            marks.append((spot.x - spot.width - (tag_w + 2 if tag_w else 0.0), spot.x))
        else:
            marks.append((spot.x, spot.x + spot.width))
    if spot.done_x is not None:
        marks.append((spot.done_x - done_r, spot.done_x + done_r))
    if tag_w:
        marks.append((spot.tag_x, spot.tag_x + tag_w))
    for run in (s_run, f_run):
        a, b = run.span
        if any(min(b, m1) - max(a, m0) > 1e-6 for m0, m1 in marks):
            return None
    # a date that ENDS the item's extent (nothing of the item stands beyond it) keeps its air;
    # a name that ends it BEYOND a date (its run — tag included — the last thing out there)
    # keeps the name's (name_air)
    full = spot.width + (tag_w + 2 if tag_w else 0.0)
    beside = spot.below is None and not spot.inside
    ends_left = beside and spot.anchor == "end" and spot.x <= own[0] + 1e-6
    ends_right = beside and spot.anchor == "start" and spot.x >= own[1] - 1e-6
    ext0, ext1 = spot.ext0, spot.ext1
    if s_out and ext0 >= own[0] - 1e-6:
        ext0 = own[0] - DATE_AIR
    elif s_out and ends_left and ext0 >= spot.x - full - 1e-6:
        ext0 -= name_air(name, s_run, label_pt)
    if f_out and ext1 <= own[1] + 1e-6:
        ext1 = own[1] + DATE_AIR
    elif f_out and ends_right and ext1 <= spot.x + full + 1e-6:
        ext1 += name_air(name, f_run, label_pt, tag_far=tag_w > 0)
    return replace(spot, ext0=ext0, ext1=ext1, start=s_run, finish=f_run)


def rows_below(lines: int, label_pt: float, row_h: float) -> int:
    """The rows a label of ``lines`` lines takes UNDER its shape's row: its first line sits no
    lower than a row's own label would (:func:`label_drop` sets it just under the shape's row),
    its last no lower than one would."""
    return 1 + math.ceil((lines - 1) * LABEL_PITCH * label_pt / row_h - 1e-9)


#: A NEW / REMOVED / DUPLICATE NAME tag's box about its row's centre line, in em of the label
#: size: every painter draws it 1.2 em tall, centred on the row.
TAG_HALF = 0.6


def row_ink(
    bar_h: float, ms_half: float, done_r: float, label_pt: float, *, tags: bool = False
) -> float:
    """The furthest UNDER its centre line a row of the slide draws anything — what a label set
    on the rows below must clear, wherever along the row it stands: half a bar (``bar_h``; a
    ghost bar is as tall), half the largest diamond (``ms_half`` — a milestone's, a ghost's, and
    a risk's triangle stands in the same square), the complete-check's disc (``done_r``), the
    ink of a label set beside a shape (:data:`TEXT_DOWN` em) and, on a slide that draws them
    (``tags``), a tag's box (:data:`TAG_HALF` em). A move's connector runs ABOVE the line."""
    return max(bar_h / 2, ms_half, done_r, (TAG_HALF if tags else TEXT_DOWN) * label_pt)


def label_drop(row_h: float, ink: float, label_pt: float) -> float:
    """How far under its shape's centre line the FIRST line of a label on rows of its own is
    centred: just under the ink of the shape's row (``ink``, :func:`row_ink`) —
    :data:`LABEL_GAP` of air, then the label's halo and the rise of its text — and never further
    than the row pitch ``row_h``, where it stood before.

    The rows FILL the slide (ADR-0540), so a label set one row PITCH under its shape stood 70 pt
    under its diamond on a list of six rows, and up to 138.8 pt in the seeded population — with
    nothing but empty slide between them, it read as nobody's (lead's finding of 2026-12-01,
    ADR-0545). It moves INSIDE the rows the packing reserved for it (:func:`rows_below`,
    :func:`take_row` — unchanged): nothing is packed differently, a wrapped label keeps its
    pitch and its last line ends no lower than before; and on rows too small for the gap it
    stays one pitch under, so a slide at capacity does not change.

    ONE drop for the whole slide, not one per shape: a label's rows hold no shape, and a label
    line must not stand at the height of ANOTHER item's shape anywhere along the row above
    (it would read as that item's) — so the drop clears the tallest thing a row can hold, and
    two labels sharing a row of labels stand on one line."""
    return min(row_h, ink + LABEL_GAP + (TEXT_UP + LABEL_HALO) * label_pt)


#: The most items one row of a slide holds, and the label size under which a deck may take that
#: many (LODESTAR 2.9, R-A193-21): one task per row, unless the list then needs more slides than it
#: has to, or type smaller than this (:func:`paginate`). Both are read at CALL time.
SHARE_MOST = 2
SHARE_UNDER = 7.0
#: Two label sizes closer than this are one size (pt): a rounding error is no gain in type.
_SAME_PT = 1e-6


def take_row(
    row_end: list[float],
    label_rows: set[int],
    spot: LabelSpot,
    label_pt: float,
    row_h: float,
    held: dict[int, int],
    per_row: int,
    floor: int = 0,
) -> int:
    """The row the NEXT item of a swimlane stands on; items arrive in the swimlane's own order
    (:func:`waterfall`), so the slide reads as a waterfall, top to bottom (LODESTAR 2.9).

    One item per row (``per_row`` 1): always a new row. Two (R-A193-21): the first row, at or
    after the last row already shared, that holds ONE item ending 4 pt before this one begins —
    else a new row. The first items of the rows then run down in order, and so do the second.
    ``held`` counts the items of each row that holds any. No row above ``floor`` is taken: it is
    the row under the lowest summary bar that sums this item (R-A193-22).

    ``row_end`` is each row's rightmost extent so far. A row holds SHAPES — each with its label
    beside or inside it — or LABELS on rows of their own, never both (review of 2026-12-01: a
    label set on a row where another item's shapes stood read as THAT item's label).
    ``label_rows`` are the rows of the second kind: no shape is ever set on one, and a label's rows
    are the ones directly under its shape's (two such labels may share a row, each under its own
    shape). An item whose label's rows are not free there takes a new row."""
    span = rows_below(len(spot.lines), label_pt, row_h) if spot.below is not None else 0

    def free(row: int) -> bool:
        if row in label_rows or held.get(row, 0) >= per_row or row_end[row] + 4 > spot.ext0:
            return False
        below = spot.below
        return below is None or all(
            row + j >= len(row_end) or (row + j in label_rows and row_end[row + j] + 4 <= below[0])
            for j in range(1, span + 1)
        )

    new = len(row_end)
    row = new
    if per_row > 1:
        shared = max((r for r, n in held.items() if n > 1), default=0)
        row = next((r for r in range(max(floor, shared), new) if free(r)), new)
    while len(row_end) < row + span + 1:
        row_end.append(-math.inf)
    row_end[row] = spot.ext1
    held[row] = held.get(row, 0) + 1
    if spot.below is not None:
        for j in range(1, span + 1):
            row_end[row + j] = spot.below[1]
            label_rows.add(row + j)
    return row


# ── the order inside a swimlane (LODESTAR 2.9, R-A193-1 and 22) ──────────────────────────────

#: What orders one item: its two dates AS DRAWN, which list its row number is of (0; a Compare's
#: prior-only row 1 — the two lists' numbers are never compared with each other), and that number.
Turn = tuple[dt.date, dt.date, int, int]


def turn_key(turn: Turn) -> tuple[dt.date, dt.date, int, int]:
    """The waterfall's sort key: earliest FINISH first, then the earlier start, then the row."""
    start, finish, side, row = turn
    return finish, start, side, row


def waterfall(
    members: Sequence[int], turns: Sequence[Turn], over: Sequence[Sequence[int]]
) -> list[int]:
    """One swimlane's items, by position, in the order the slide draws them: THE one place either
    slide's order comes from, asked once for the WHOLE swimlane — a page of a deck keeps it.

    Earliest finish first (:func:`turn_key`; then the place in the list, so the order is total).
    One exception, the operator's (R-A193-22): a flagged SUMMARY bar stands directly above the
    first of its OWN items of this swimlane, the outer summary above the inner — not where its own
    finish, the latest of them all, would put it. ``over[i]`` are the summaries item ``i`` stands
    under, all of them (:func:`over_all`); a summary with no item of its own here is ordered like
    any other. An outline that loops (no file has one, a damaged record may) drops nothing."""
    here = set(members)
    ordered = sorted(members, key=lambda i: turn_key(turns[i]))
    summing = {j for i in members for j in over[i]}
    out: dict[int, None] = {}
    # a summary waits for the first item under it; what is still out after that is a loop's
    for i in [*(i for i in ordered if i not in summing), *ordered]:
        if i in out:
            continue
        for j in sorted((j for j in over[i] if j in here), key=lambda j: len(over[j])):
            out.setdefault(j)  # the outer one stands under fewer
        out.setdefault(i)
    return list(out)


def over_all(direct: Sequence[Iterable[int]]) -> list[tuple[int, ...]]:
    """Every summary each item stands under — ``direct`` followed to its end, an item never its
    own (:func:`waterfall`'s ``over``)."""
    out: list[tuple[int, ...]] = []
    for i, first in enumerate(direct):
        seen: dict[int, None] = dict.fromkeys(first)
        todo = list(seen)
        while todo:
            for j in direct[todo.pop()]:
                if j not in seen:
                    seen[j] = None
                    todo.append(j)
        seen.pop(i, None)
        out.append(tuple(seen))
    return out


def summaries_over(items: Sequence[OnePagerItem]) -> list[tuple[int, ...]]:
    """The flagged summaries of ``items`` each one stands under (:attr:`OnePagerItem.parent`),
    nearest first, by position. A Unique ID names a task of its own FILE only: two schedules on
    one Timeline may both hold it."""
    at: dict[tuple[str, str], int] = {}
    for n, it in enumerate(items):
        if it.uid:
            at.setdefault((it.file, it.uid), n)
    out: list[tuple[int, ...]] = []
    for n, it in enumerate(items):
        found: dict[int, None] = {}
        up = it
        while up.parent:
            p = at.get((it.file, up.parent))
            if p is None or p == n or p in found:
                break
            found[p] = None
            up = items[p]
        out.append(tuple(found))
    return out


# ── the legend, the title and the data-date line's gaps ──────────────────────────────────────


@dataclass(frozen=True)
class LegendEntry:
    kind: str  # activity | milestone | today | lane
    label: str
    x: float
    y: float
    w: float
    color: int


def _legend_rows(
    entries: Sequence[tuple[str, str, int]], pt: float, x_right: float
) -> list[tuple[str, str, int, float, int, float]]:
    """Each entry as ``(kind, label, colour, x, row, width)`` at ``pt``: a 10-pt symbol, the
    text 13 pt in, 9 pt clear before the next entry; a new row when the next would pass
    ``x_right``."""
    out: list[tuple[str, str, int, float, int, float]] = []
    x, row = LEGEND_X0, 0
    for kind, lab, color in entries:
        w = 12 + label_width(lab, pt) + 10
        if x + w > x_right and x > LEGEND_X0:
            row += 1
            x = LEGEND_X0
        out.append((kind, lab, color, x, row, w))
        x += w
    return out


def legend_zone(entries: Sequence[tuple[str, str, int]], x_right: float) -> tuple[float, float]:
    """``(size, legend_y0)`` for these entries: the largest of :data:`LEGEND_SIZES` that keeps
    them to two rows, else the smallest with every row it needs — the zone then growing UPWARD
    from :data:`LEGEND_FLOOR` (ADR-0545: the rows used to run off the bottom of the slide). An
    entry wider than a whole row steps the size down until it fits one. The shaded bar's entry
    counts at its longest words (:data:`_PROGRESS_LEGEND_MAX`)."""
    entries = [(k, _PROGRESS_LEGEND_MAX if k == "progress" else lab, c) for k, lab, c in entries]
    pt = LEGEND_SIZES[-1]
    for pt in LEGEND_SIZES:
        if max((r[4] for r in _legend_rows(entries, pt, x_right)), default=0) <= 1:
            break
    widest = max((label_width(lab, 1.0) for _k, lab, _c in entries), default=0.0)
    if widest and 22 + widest * pt > x_right - LEGEND_X0:
        pt = max(2.0, (x_right - LEGEND_X0 - 22) / widest)
    rows = max((r[4] for r in _legend_rows(entries, pt, x_right)), default=0)
    reach = LEGEND_LEAD + rows * (pt + LEGEND_ROW_GAP) + 0.2 * pt
    return pt, min(LEGEND_Y0, LEGEND_FLOOR - reach)


def place_legend(
    entries: Sequence[tuple[str, str, int]], pt: float, y0: float, x_right: float
) -> list[LegendEntry]:
    """The entries at the size and zone :func:`legend_zone` gave — ``legend_pt`` IS the size
    these positions were computed at (it used to be returned one step smaller)."""
    return [
        LegendEntry(kind, lab, x, y0 + LEGEND_LEAD + row * (pt + LEGEND_ROW_GAP), w, color)
        for kind, lab, color, x, row, w in _legend_rows(entries, pt, x_right)
    ]


@dataclass(frozen=True)
class Header:
    """The title and the subtitle as fitted (ADR-0545): each a list of lines — joined, the
    whole text — its size, and the baseline of its first line; line ``j`` sits ``j * 1.2`` em
    lower."""

    title_pt: float
    title_lines: list[str]
    title_y: float
    sub_pt: float
    subtitle_lines: list[str]
    sub_y: float


def _title_width(text: str, pt: float) -> float:
    return max(
        om.text_width(text, pt, om.DISPLAY_600),
        om.text_width(text, pt * TITLE_EXPORT_F, om.HELVETICA_BOLD),
    )


def _sub_width(text: str, pt: float) -> float:
    return max(len(text) * MONO_CHAR_W * pt, om.text_width(text, pt * SUB_EXPORT_F, om.HELVETICA))


def fit_header(title: str, subtitle: str) -> Header:
    """Fit the title and the subtitle INSIDE their zone (ADR-0545; a long title ran off the
    slide's right edge — LODESTAR's default Compare title is two file names). The title steps
    down in size to stay on one line, then wraps to two and to three lines; the subtitle wraps
    to the lines it needs under it and steps down only when they do not fit the zone. Nothing is
    cut. Widths and heights hold for LODESTAR's faces at these sizes AND the exporters' at
    theirs (:data:`TITLE_EXPORT_F`, :data:`SUB_EXPORT_F`)."""
    width = HEAD_X1 - LANE_COL_X0
    sub_sizes = [SUB_PT - 0.2 * i for i in range(int((SUB_PT - SUB_MIN) / 0.2 + 1e-9) + 1)]

    def title_at(pt: float) -> tuple[list[str], float, float]:
        """The title at ``pt``: ``(lines, first baseline, where its box ends)``."""
        lines = wrap_lines(title, width, lambda s: _title_width(s, pt)) or []
        y = TITLE_Y if len(lines) <= 1 else HEAD_Y0 + 0.8 * TITLE_EXPORT_F * pt
        return lines, y, y + (max(0, len(lines) - 1) * 1.2 + 0.2) * TITLE_EXPORT_F * pt

    def sub_at(pt: float, bottom: float) -> tuple[list[str], float, float]:
        """The subtitle at ``pt`` under a box ending at ``bottom``: ``(lines, y, its end)``."""
        lines = wrap_lines(subtitle, width, lambda s: _sub_width(s, pt)) or []
        y = max(SUB_Y, bottom + HEAD_GAP + 0.8 * SUB_EXPORT_F * pt)
        return lines, y, y + (max(0, len(lines) - 1) * 1.2 + 0.2) * SUB_EXPORT_F * pt

    tried: list[tuple[int, float]] = [(1, TITLE_PT - 0.5 * i) for i in range(9)]  # 15 .. 11
    tried += [(2, 11.0 - 0.5 * i) for i in range(7)]  # 11 .. 8
    tried += [(3, 8.0 - 0.5 * i) for i in range(7)]  # 8 .. 5
    largest: float | None = None
    for most, pt in tried:
        lines, y, bottom = title_at(pt)
        if len(lines) > most:
            continue
        largest = pt if largest is None else largest
        for sub_pt in sub_sizes:
            sub, sub_y, end = sub_at(sub_pt, bottom)
            if end <= HEAD_Y1 + 1e-9:
                return Header(pt, lines, y, sub_pt, sub, sub_y)
    # past every candidate (a title or a subtitle of many hundred characters — the pages cap a
    # title at 120): the title at the largest size that held it, the subtitle at its smallest,
    # both wrapped whole. The one case the zone cannot hold; nothing is cut even then.
    pt = TITLE_MIN if largest is None else largest
    lines, y, bottom = title_at(pt)
    sub, sub_y, _end = sub_at(SUB_MIN, bottom)
    return Header(pt, lines, y, SUB_MIN, sub, sub_y)


def line_gaps(
    x: float | None, boxes: Iterable[tuple[float, float, float, float]]
) -> list[tuple[float, float]]:
    """The y-spans where the data-date line at ``x`` is NOT drawn: one per text box
    ``(x0, x1, y0, y1)`` it would cross (within a point either side), overlapping spans merged
    (ADR-0545, critic 1f — the line used to be painted over the labels)."""
    if x is None:
        return []
    spans = sorted((y0, y1) for x0, x1, y0, y1 in boxes if x0 - 1.0 < x < x1 + 1.0)
    out: list[tuple[float, float]] = []
    for y0, y1 in spans:
        if out and y0 <= out[-1][1]:
            out[-1] = (out[-1][0], max(out[-1][1], y1))
        else:
            out.append((y0, y1))
    return out


def label_box(
    anchor: str, x: float, width: float, y: float, lines: int, pt: float
) -> tuple[float, float, float, float]:
    """A label's box ``(x0, x1, y0, y1)`` as painted: ``lines`` lines from the centre line
    ``y`` down, a tenth of an em of air around the ink."""
    x0 = x - width if anchor == "end" else x
    top = y - (TEXT_UP + 0.1) * pt
    return x0, x0 + width, top, y + ((lines - 1) * LABEL_PITCH + TEXT_DOWN + 0.1) * pt


def header_boxes(
    months: Sequence[Tick], years: Sequence[Band], month_pt: float
) -> list[tuple[float, float, float, float]]:
    """The timescale's labels as boxes: a year label holds its row of the header (the year
    band's), a month label its own — the data-date line is broken across the whole row cell."""
    out: list[tuple[float, float, float, float]] = []
    for band in years:
        if band.label_x is not None:
            half = year_label_half(band.label)
            out.append((band.label_x - half, band.label_x + half, YEAR_Y0, YEAR_Y1))
    for tick in months:
        if tick.label:
            half = len(tick.label) * month_pt * MONO_CHAR_W / 2
            out.append((tick.label_x - half, tick.label_x + half, YEAR_Y1, MON_Y1))
    return out


@dataclass(frozen=True)
class Placed:
    name: str
    lane: int
    row: int
    milestone: bool
    start: str
    finish: str
    x0: float
    x1: float
    y: float
    label: str
    label_x: float
    label_anchor: str
    label_w: float
    inside: bool
    done: bool
    done_x: float | None
    done_r: float
    #: the item's stable identity (:func:`item_keys`) — what a logic link and the page's
    #: click-to-select name it by
    key: str = ""
    #: a milestone's own diamond size — the slide's, clamped to the chart's edges (ADR-0540
    #: review F1) and to its own row (ADR-0545); ``0`` for a bar
    ms: float = 0.0
    #: ``"item"`` for a task or milestone, ``"risk"`` for a row of the risk register (ADR-0544): a
    #: risk is a single moment (``x0 == x1``, ``milestone``) drawn as a TRIANGLE in the colour of
    #: ``prob`` (high / medium / low / unknown), its ``impact`` text set after the label in that
    #: colour (``impact +30 cal d``, or the register's own words)
    kind: str = "item"
    prob: str = ""
    impact: str = ""
    #: ADR-0545 — a label that fits neither side of its shape nor inside its bar sits on ROWS
    #: OF ITS OWN directly under the shape: ``lines`` are then what a painter draws INSTEAD of
    #: ``label`` (joined, they are the label — nothing is cut), start-anchored at ``label_x``,
    #: line ``j`` centred on ``label_y + j * 1.2 * label_pt``; a risk's ``impact`` run follows the
    #: LAST line. ``lines`` is empty for every other label, which is drawn as one run centred on
    #: ``label_y`` — the item's own ``y``. ``label_w`` is the widest line. Under its shape the
    #: first line stands just under the ink of the shape's row (:func:`label_drop`), never a
    #: row pitch of empty slide below it.
    lines: list[str] = field(default_factory=list)
    label_y: float | None = None
    #: the row's Unique ID as its sheet prints it (``""``: none) — for a deck's alt-text record
    uid: str = ""
    #: LODESTAR 2.4 (:data:`DATE_RUNS`, :data:`ADDED_2_4`) — a BAR's two DATE RUNS, drawn on its
    #: own row, centred on ``y`` like a label there: ``start_label`` (``m/d/yy``) at ``start_x``,
    #: ``start_anchor`` ``end`` when it runs LEFT of that x (beside the bar's start edge) and
    #: ``start`` when it begins there (``start_inside``: inside the bar at its left end, set in
    #: the bar's contrast colour); ``finish_*`` mirrors it at the bar's right end. ``label`` is
    #: then the item's NAME alone. ``start_w`` / ``finish_w`` are the widths the layout reserved
    #: for the two runs — a painter's cell for each, as ``label_w`` is the label's. The defaults
    #: draw nothing: every milestone and risk, and a bar whose date has no place (it is then
    #: drawn as 2.2 drew it — ``label`` carries both dates).
    start_label: str = ""
    start_x: float | None = None
    start_anchor: str = ""
    start_inside: bool = False
    finish_label: str = ""
    finish_x: float | None = None
    finish_anchor: str = ""
    finish_inside: bool = False
    start_w: float = 0.0
    finish_w: float = 0.0
    #: LODESTAR 2.5 (:data:`ADDED_2_5_ITEMS`) — the bar's FINISHED PART, shaded from its left end
    #: to ``progress_x`` (``None``: nothing shaded — a milestone, a risk, a bar not started, a
    #: task whose file stores no Stop, every Excel list's bar, and a bar whose done
    #: part lies wholly before a date window's left edge); ``progress`` the percent complete the
    #: shaded bar states, clamped to 100, set exactly when ``progress_x`` is; ``slack`` is the
    #: Compare row's (``""`` here, always); ``done_part`` the share of the UNCUT bar
    #: :func:`shade_part` gave for it — whether or not a window hides it — ``None`` with none.
    #: Painters read ``progress_x``; an oracle recomputes it from ``done_part`` and the item's
    #: dates. The shading is NOT ``progress`` per cent of the bar: it ends at a date of the file
    #: (CONTRACT ruling 24; ADR-0598), so the legend says what it is (:data:`PROGRESS_LEGEND`).
    progress: float | None = None
    progress_x: float | None = None
    slack: str = ""
    done_part: float | None = None
    #: LODESTAR 2.8 (:data:`ADDED_2_8_ITEMS`, item 8) — ``manual``: an item ADDED BY HAND (always
    #: said — a deck's alt text carries it whatever the mark); ``dashed``: drawn with the mark, a
    #: dashed outline (the analyst's switch on). Both ``False`` on every other item, and then
    #: absent from :func:`layout_json`.
    manual: bool = False
    dashed: bool = False
    #: LODESTAR 2.9 (:data:`ADDED_2_9_ITEMS`) — a SPLIT bar, drawn from these four lists and from
    #: nothing else: ``pieces``, the x-extent of each piece it was worked in, in order; ``dots``,
    #: each dotted run over a stop, on the bar's centre line, already broken under every text that
    #: stands there; ``shaded``, the finished run of each piece the work done reaches; ``mark``,
    #: the 1-pt mark where that work ends INSIDE a piece (``None``: it ends at a piece's end or in
    #: a stop). ``pieces`` is ``None`` for every item that shows no stop — a solid bar, a
    #: milestone — and EMPTY where a date window lies wholly inside a stop: the dotted line alone,
    #: never a solid bar. ``x0`` / ``x1`` are the bar's own ends as ever. A split bar's
    #: ``progress_x`` is ``None``: a run from the bar's left end would cross its stops.
    #: ``worked`` is not drawn: every piece's true ``(start, finish)`` dates, those a date window
    #: hides included, for the page's hover.
    pieces: list[Run] | None = None
    dots: list[Run] = field(default_factory=list)
    shaded: list[Run] = field(default_factory=list)
    mark: Run | None = None
    worked: list[tuple[str, str]] = field(default_factory=list)
    #: LODESTAR 2.10 (:data:`ADDED_2_10_ITEMS`) — the file's % complete as ``label`` writes it after
    #: the name (``58%``), for the page's hover; ``""``: none, and then in no JSON
    percent_label: str = ""


class _Dated(Protocol):
    """What the two slides' placed items say of their date runs (:data:`ADDED_2_4`)."""

    @property
    def start_label(self) -> str: ...
    @property
    def start_x(self) -> float | None: ...
    @property
    def start_anchor(self) -> str: ...
    @property
    def start_w(self) -> float: ...
    @property
    def finish_label(self) -> str: ...
    @property
    def finish_x(self) -> float | None: ...
    @property
    def finish_anchor(self) -> str: ...
    @property
    def finish_w(self) -> float: ...


def date_fields(spot: LabelSpot) -> dict[str, Any]:
    """A placed row's two date runs as the layout fields of :data:`ADDED_2_4` — ``{}`` when it
    draws none, so the fields keep their defaults."""
    out: dict[str, Any] = {}
    for side, run in (("start", spot.start), ("finish", spot.finish)):
        if run is not None:
            out[f"{side}_label"] = run.text
            out[f"{side}_x"] = run.x
            out[f"{side}_anchor"] = run.anchor
            out[f"{side}_inside"] = run.inside
            out[f"{side}_w"] = run.width
    return out


def date_spans(p: _Dated) -> list[tuple[float, float]]:
    """The x-extent of each date run a placed item draws on its shape's row (none for a
    milestone, a risk, and a bar drawn as 2.2 drew it) — what the data-date line is broken at
    and a logic link's vertical leg passes behind, exactly as at a label."""
    out: list[tuple[float, float]] = []
    for text, x, anchor, w in (
        (p.start_label, p.start_x, p.start_anchor, p.start_w),
        (p.finish_label, p.finish_x, p.finish_anchor, p.finish_w),
    ):
        if text and x is not None:
            out.append((x - w, x) if anchor == "end" else (x, x + w))
    return out


def worked_dates(pieces: Pieces) -> list[tuple[str, str]]:
    """The pieces' own dates as a layout says them (``Placed.worked``), uncut and never widened."""
    return [(start.isoformat(), finish.isoformat()) for start, finish in pieces]


def split_fields(
    split: SplitBar | None,
    pieces: Pieces,
    spot: LabelSpot,
    label_pt: float,
    done: int | None,
    *,
    tag_w: float = 0.0,
    done_r: float = 0.0,
) -> dict[str, Any]:
    """A placed split bar as the layout fields of :data:`ADDED_2_9_ITEMS` — ``{}`` for a bar that
    shows no stop. ``pieces``: the task's own, as dates. ``done``: the day its finished part
    reaches (``None``: nothing is shaded). The dots are broken under each text of the row and the
    check, by its halo and half a point."""
    if split is None:
        return {}
    texts = [run.span for run in (spot.start, spot.finish) if run is not None]
    if spot.below is None:
        texts.append(
            (spot.x - spot.width, spot.x) if spot.anchor == "end" else (spot.x, spot.x + spot.width)
        )
    if tag_w:
        texts.append((spot.tag_x, spot.tag_x + tag_w))
    if spot.done_x is not None:
        texts.append((spot.done_x - done_r, spot.done_x + done_r))
    shaded, mark = split.shade(done) if done is not None else ([], None)
    return {
        "pieces": split.pieces,
        "dots": split.dots(texts, dots_air(label_pt)),
        "shaded": shaded,
        "mark": mark,
        "worked": worked_dates(pieces),
    }


@dataclass(frozen=True)
class Lane:
    name: str
    lines: list[str]
    name_pt: float
    index: int
    y0: float
    y1: float
    rows: int
    color: int
    merged_from: list[str]
    #: LODESTAR 2.8.1 (:data:`ADDED_2_8_1_LANES`): the background chosen for it, one of
    #: :data:`LANE_GROUND_NAMES`, or ``""`` — the tint of its own colour
    ground: str = ""


@dataclass(frozen=True)
class Tick:
    x: float
    label: str
    label_x: float


@dataclass(frozen=True)
class Band:
    x0: float
    x1: float
    label: str
    shade: int
    #: where the year label is CENTRED — the band's middle, or beside the data-date marker when
    #: that stands there (:func:`year_labels`); ``None``: this band draws no label. Every
    #: painter reads it (ADR-0545): none decides for itself whether or where a year is written.
    label_x: float | None = None


@dataclass(frozen=True)
class Layout:
    """Everything either painter needs, in slide points. No painter computes geometry."""

    w: float
    h: float
    title: str
    subtitle: str
    title_y: float
    sub_y: float
    x0: float
    x1: float
    year_y0: float
    year_y1: float
    mon_y1: float
    lanes_y0: float
    lanes_y1: float
    lane_col_x0: float
    lane_col_x1: float
    t0: str
    t1: str
    row_h: float
    bar_h: float
    ms: float
    label_pt: float
    month_pt: float
    lanes: list[Lane]
    items: list[Placed]
    months: list[Tick]
    years: list[Band]
    today_iso: str
    today_x: float | None
    today_label: str
    today_label_x: float
    today_label_y: float
    today_label_anchor: str
    today_note: str
    legend: list[LegendEntry]
    legend_y0: float
    legend_pt: float
    notes: list[str]
    #: the operator's logic links as drawn (ADR-0539), every one NOT drawn named in
    #: ``link_notes``, and the letter of the status column the legend's check names
    links: list[PlacedLink] = field(default_factory=list)
    link_notes: list[str] = field(default_factory=list)
    status_label: str = ""
    #: ADR-0545 — the title and the subtitle AS FITTED (:func:`fit_header`): the size each is
    #: set at and its lines (joined, the whole text); line ``j`` of the title sits on the
    #: baseline ``title_y + j * 1.2 * title_pt``, of the subtitle on ``sub_y + j * 1.2 * sub_pt``.
    #: ``subtitle`` carries the count of rows left off, when there are any.
    title_pt: float = TITLE_PT
    title_lines: list[str] = field(default_factory=list)
    sub_pt: float = SUB_PT
    subtitle_lines: list[str] = field(default_factory=list)
    #: the y-spans ``(y0, y1)`` where the data-date line is NOT drawn: it is broken wherever it
    #: would cross a label, a bar's date run, a tag or a timescale label (:func:`line_gaps`)
    today_gaps: list[tuple[float, float]] = field(default_factory=list)
    #: the rows this slide could not hold at the smallest sizes, each named
    #: (``swimlane · item (dates, row N)``) — the LAST rows of the sheet (:func:`capacity_prefix`);
    #: they stay in the list, its tables and the session record
    left_off: list[str] = field(default_factory=list)
    #: the sentence saying the legend left out the swimlane colour chips so that more rows fit
    #: (:data:`LEGEND_CHIPS_YIELD`, :func:`legend_chips_note`) — also among ``notes``; ``""``
    #: when the legend carries them
    legend_note: str = ""
    #: LODESTAR 2.4 (:data:`ADDED_2_4_SLIDE`, flag G20) — whether this slide was laid out with
    #: its dates at the bar (:data:`DATE_RUNS`): a painter sets a NAME inside its bar in the
    #: bar's contrast ink only when it is, and paints 2.2's slide when it is not. The default
    #: says what 2.2's slide said: nothing.
    date_runs: bool = False
    #: LODESTAR 2.9 (:data:`ADDED_2_9_SLIDE`) — ``(lane position, y)`` of each line between the
    #: swimlanes (:func:`lane_dividers`), drawn from ``lane_col_x0`` to ``x1``
    dividers: list[tuple[int, float]] = field(default_factory=list)
    #: LODESTAR 2.10 (:data:`ADDED_2_10_SLIDE`) — the CHOSEN timeline rows, which every LODESTAR
    #: painter draws INSTEAD of ``years`` and ``months``
    #: (:func:`~.onepager_tiers.timescaled`); empty: nothing chosen, and in no JSON
    tiers: list[Tier] = field(default_factory=list)


def _first_of_month(d: dt.date) -> dt.date:
    return d.replace(day=1)


def _next_month(d: dt.date) -> dt.date:
    return dt.date(d.year + 1, 1, 1) if d.month == 12 else dt.date(d.year, d.month + 1, 1)


# ── the date window (operator request 2026-09-23, ADR-0527) ──────────────────────────────────

#: An operator-chosen ``(first day, last day)``, both inclusive. With one, the timescale runs from
#: the first day to the END of the last day — never widened to whole months or to today — an item
#: wholly outside it is left off, and one that runs past an edge is CUT at that edge.
Window = tuple[dt.date, dt.date]


def overlaps(start: dt.date, finish: dt.date, window: Window) -> bool:
    """Whether ``start..finish`` (inclusive days) touches the window at all."""
    return start <= window[1] and finish >= window[0]


def window_items(
    items: list[OnePagerItem] | tuple[OnePagerItem, ...], window: Window
) -> tuple[list[OnePagerItem], list[OnePagerItem]]:
    """``(kept, omitted)``: an item touching the window stays (a straddler is cut when drawn);
    only an item WHOLLY outside it is omitted — and the caller names every one of those. A
    milestone is its finish (:func:`drawn_dates`). A kept item whose nearest flagged summary is
    omitted stands under the next one out that is kept (:attr:`OnePagerItem.parent`)."""
    inside = [overlaps(*drawn_dates(i), window) for i in items]
    kept: list[OnePagerItem] = []
    for it, stays, over in zip(items, inside, summaries_over(items), strict=True):
        if not stays:
            continue
        if over and not inside[over[0]]:
            it = replace(it, parent=next((items[p].uid for p in over if inside[p]), ""))
        kept.append(it)
    return kept, [i for i, stays in zip(items, inside, strict=True) if not stays]


def window_text(window: Window) -> str:
    return f"{mdy(window[0])} \u2013 {mdy(window[1])}"


def item_when(it: OnePagerItem) -> str:
    return mdy(it.finish) if it.milestone else f"{mdy(it.start)} to {mdy(it.finish)}"


def when_drawn(start: dt.date, finish: dt.date, milestone: bool | None) -> tuple[dt.date, dt.date]:
    """``(start, finish)`` as the LAYOUT reads an item, on both slides — where it stands, sorts
    and packs, the dates its label states, whether a date window holds it, the date its status
    is judged on: a MILESTONE is its FINISH, ``(finish, finish)``. A task the schedule marks
    Milestone stands at its finish whatever its stored start — a Summary too (CONTRACT G28,
    G42; the operator's ruling 7); an Excel list's milestone is a one-day row, its two dates
    one. Anything else is its two dates — a one-day TASK too: a bar at the 3-pt minimum (G41).
    The ITEM keeps its stored dates: every table, :class:`Placed`'s ``start`` / ``finish`` and
    a deck's alt text state them (G28)."""
    return (finish, finish) if milestone else (start, finish)


def drawn_dates(it: OnePagerItem) -> tuple[dt.date, dt.date]:
    """One item's :func:`when_drawn`."""
    return when_drawn(it.start, it.finish, it.milestone)


def item_done(it: OnePagerItem) -> bool | None:
    """Whether ``it`` is complete — the ONE answer the slide's check, the legend's entry for it
    and a deck's alt text all give, on both slides (CONTRACT G8, G29): a schedule's task by its
    stored % complete, complete at 100 % (its ``complete`` is ``None``: a schedule has no status
    column); every other item — every Excel list's — by its status column, ``complete`` as the
    parser read it (``None``: the list has none)."""
    return it.percent >= 100 if it.percent is not None else it.complete


#: The legend's words for a shaded bar (LODESTAR 2.5). NOT "% complete": the shading ends at a date
#: of the file (CONTRACT ruling 24) — a task 51 % complete can be 74 % shaded — so the words say
#: what is drawn. To 3.0.0 they went on "through the Stop date", which is not where a summary's ends
#: (ADR-0598). The operator's to change: ONE constant.
PROGRESS_LEGEND = "Shaded: work done"
#: ... and the longer words of 3.0.0, which the legend's zone is still sized for, so that no bar of
#: any slide moved when they were cut.
_PROGRESS_LEGEND_MAX = "Shaded: work done through the Stop date"
#: ... for the number after a bar's name (LODESTAR 2.10, R-A195-20) — its key is a bare ``%``: a
#: sample number would stand on slides that hold no such bar.
PERCENT_LEGEND = "The file's own % complete"
PERCENT_KEY = "%"
#: ... and for the dotted line over a stop of a split bar (LODESTAR 2.9, R-A193-9).
SPLIT_LEGEND = "Dotted: work stopped"


def shade_part(
    milestone: bool, percent: float | None, done_part: float | None, schedule: bool
) -> float | None:
    """The share of a bar the slide shades — the ONE answer the legend and the span both give,
    on both slides — or ``None``: nothing. A milestone, an item with no percent (every Excel
    list's) and one not started shade nothing. A SCHEDULE's task (``schedule``: its item carries
    the file's shape) shades exactly its ``done_part`` — the file's word only, so a task in
    progress with no Stop, or a summary the file does not say enough of, draws nothing (LAW 2).
    Any other item with a percent (no Stop, no summaries) shades the whole bar when complete."""
    if milestone or percent is None or percent <= 0:
        return None
    if schedule:
        return done_part
    return 1.0 if percent >= 100 else None


def shade_shows(
    start: dt.date,
    finish: dt.date,
    part: float | None,
    window: Window | None,
    pieces: Pieces = (),
) -> bool:
    """Whether a bar from ``start`` to ``finish`` (its drawn dates) shows any of its shaded
    ``part`` — decided in DAYS, scale-free, so the legend (decided before the slide's x scale is
    known) and the span (drawn after) are one computation. With no window every positive part
    shows. With one, a bar wholly outside shows nothing; a bar whose left end is not cut shows it;
    a bar cut at the window's LEFT edge shows it only when its done point lies past the window's
    first day. A 3-pt bar cut at that edge is decided here too, never in points.

    That last test is in WHOLE DAYS (A176 L-16), in EXACT decimal arithmetic on the part AS
    WRITTEN — its ``repr``, the six places a record carries and a restore reads back (E-10-F1:
    the float product ``0.58 * 25`` is ``14.499999999999998``, a tie a day LOW; ``Fraction(0.58)``
    is the binary value just under 0.58, low too). A schedule's done point is day ``k`` of its bar
    (``part`` is ``k / days`` to six places, L-15), so ``part * days`` is ``k`` to within 5e-7 of
    a day per day of the bar and rounding it half up gives ``k`` back exactly below 1,000,000 days
    — never the 6th decimal deciding (``0.666667 * 3`` is ``2.000001``). A done point EXACTLY on
    the window's first day shows NOTHING: no span, no legend entry. A part off the ``k / days``
    grid (only a hand-made record carries one: the restore checks no part against its row's
    dates) is decided at its nearest whole day, half up — ``0.58`` of 25 days is day 15. Past
    1,000,000 days (a slide draws up to about 3,650,000) a grid part can land a day off ``k``
    (measured: ``1 / 1,500,001`` is ``0.000001``, day 2).

    A bar that shows a stop (``pieces``, LODESTAR 2.9) is shaded on its pieces alone, so it shows
    its part only where a piece IN VIEW was worked before the done point: a window whose pieces
    all lie after it shows no shading, and needs no legend entry for one."""
    if part is None or (window is not None and not overlaps(start, finish, window)):
        return False
    days = stretches(pieces, window)
    if days:
        done = done_day(part, start, finish)
        return any(piece_done(s, done) > 0 for s in days)
    if window is None:
        return True  # part > 0, so a + part * (b - a) > a, the drawn left end
    if part >= 1.0 or start >= window[0]:
        return True  # the bar's left end is not cut
    # whole days, half up, exactly
    return done_days(part, (finish - start).days) > (window[0] - start).days


def progress_x(part: float, a: float, b: float, drawn: tuple[float, float]) -> float:
    """Where the shading of a bar ends: ``part`` of the UNCUT bar ``a..b`` (``b`` already floored
    to ``a + 3``), held to the bar as drawn (``drawn``, after a window's cut) — and, for a whole
    bar, EXACTLY its drawn right end (never re-derived: ``a + 1.0 * (b - a)`` need not equal it,
    and a bar relocated inside a window's edge ends elsewhere)."""
    if part >= 1.0:
        return drawn[1]
    return min(max(a + part * (b - a), drawn[0]), drawn[1])


def record_complete(
    done: bool, kind: str, status_label: str, legend: Sequence[LegendEntry]
) -> bool | None:
    """What a deck's alt text records of a placed item's completion: the layout's own answer —
    ``done``, the check it draws (:func:`item_done`) — wherever the slide carries completion at
    all: the list has a status column (``status_label``), or the legend explains the check (a
    schedule's percent: its document has no status column). ``None`` elsewhere — "the list says
    nothing", not "not complete" — and for a risk, which has no such column."""
    if kind == "risk":
        return None
    return done if status_label or any(e.kind == "done" for e in legend) else None


def timescale(
    t0: dt.date, t1: dt.date, x0: float, x1: float, windowed: bool
) -> tuple[list[Tick], list[Band], float]:
    """The header over ``[t0, t1)``: a dotted line and a letter or abbreviation per month, and the
    year bands; returns ``(months, years, month_pt)``. Without a window ``t0`` and ``t1`` are whole
    months and every month is one uniform width (the ADR-0446 header, unchanged); with one, an
    edge month is only its visible part, labelled only when the label fits it."""
    total = (t1 - t0).days

    def x_of(d: dt.date) -> float:
        return x0 + (d - t0).days / total * (x1 - x0)

    months: list[Tick] = []
    years: list[Band] = []
    if windowed:
        month_w = (x1 - x0) * 30.44 / total  # a whole month's width, for the label size
    else:
        n_months = (t1.year - t0.year) * 12 + (t1.month - t0.month)
        month_w = (x1 - x0) / max(1, n_months)
    month_pt = 6.5 if month_w >= 20 else 5.5
    d = t0 if not windowed else _first_of_month(t0)
    while d < t1:
        if windowed:
            vis0, vis1 = max(d, t0), min(_next_month(d), t1)
            width = x_of(vis1) - x_of(vis0)
            fit = min(width, month_w)
            x, label_x = x_of(vis0), x_of(vis0) + width / 2
        else:
            fit = month_w
            x, label_x = x_of(d), x_of(d) + month_w / 2
        if fit >= 20:
            lab = calendar.month_abbr[d.month]
        elif fit >= 6.5:
            lab = calendar.month_abbr[d.month][0]
        else:
            lab = ""
        months.append(Tick(x, lab, label_x))
        d = _next_month(d)
    yb = t0
    while yb < t1:
        ye = min(dt.date(yb.year + 1, 1, 1), t1)
        years.append(Band(x_of(yb), x_of(ye), str(yb.year), len(years) % 2))
        yb = ye
    return months, year_labels(years, None), month_pt


def year_label_half(label: str) -> float:
    """Half the width a year label is given: its digits in the widest face a painter sets it
    in (LODESTAR's tracked mono; the exporters' 8-pt bold is narrower)."""
    return len(label) * (YEAR_LABEL_PT * MONO_CHAR_W + YEAR_LABEL_TRACK) / 2


def year_labels(years: Sequence[Band], today_x: float | None) -> list[Band]:
    """Each band with its year label PLACED (``label_x``) — clear of the data-date marker.

    A band wider than :data:`YEAR_MIN_BAND` writes its year in its middle, as it always has.
    When the marker stands there — its head reaches :data:`TODAY_MARK_HALF` either side of
    ``today_x`` and the label would come within :data:`YEAR_MARK_GAP` of it — the label moves
    to the nearer side of the marker that holds it inside its own band; a band with no such
    room on either side draws no label (the neighbouring bands, the caption and the legend
    still say the year). The line was already broken where it crossed a year label, but the
    marker's head stayed, its tip in the digits (review of 2026-12-01, V2's F3); a label moved
    aside leaves the marker whole — head and line — in the year row."""
    out: list[Band] = []
    for band in years:
        at: float | None = None
        if band.x1 - band.x0 > YEAR_MIN_BAND:
            mid = at = (band.x0 + band.x1) / 2
            half = year_label_half(band.label)
            clear = half + TODAY_MARK_HALF + YEAR_MARK_GAP
            if today_x is not None and abs(mid - today_x) < clear:
                sides = [
                    c
                    for c in (today_x - clear, today_x + clear)
                    if c - half >= band.x0 + YEAR_EDGE and c + half <= band.x1 - YEAR_EDGE
                ]
                at = min(sides, key=lambda c: abs(c - mid)) if sides else None
        out.append(replace(band, label_x=at))
    return out


def plot_window(
    lo: dt.date, hi: dt.date, today: dt.date, window: Window | None
) -> tuple[dt.date, dt.date, str]:
    """``(t0, t1, today_note)`` — the plotted span ``[t0, t1)``. Without a window: whole months
    around the data, widened to the data date when it is within ~6 months of it (ADR-0446).
    With one: exactly the window, and the data date is drawn only when it falls inside it.

    ``today`` is the slide's DATA DATE — the operator's own when one is set, else (in LODESTAR)
    the schedule's status date, else the computer's date (ADR-0541) — and every sentence names
    it as such."""
    if window is not None:
        t0, t1 = window[0], window[1] + dt.timedelta(days=1)
        note = (
            ""
            if t0 <= today < t1
            else f"Data date ({mdy(today)}) lies outside the chosen date window and is not drawn."
        )
        return t0, t1, note
    today_note = ""
    if lo - dt.timedelta(days=183) <= today <= hi + dt.timedelta(days=183):
        lo, hi = min(lo, today), max(hi, today)
    else:
        today_note = f"Data date ({mdy(today)}) lies outside the plotted window and is not drawn."
    return _first_of_month(lo), _next_month(hi), today_note


@dataclass(frozen=True)
class _Row:
    """One item's packed placement, before its swimlane's y is known."""

    it: OnePagerItem
    row: int
    x0: float
    x1: float
    spot: LabelSpot
    label: str
    impact: str
    done_r: float
    split: SplitBar | None = None


#: Column D's check (ADR-0526): a disc this fraction of the label size in radius, drawn BESIDE the
#: shape on its label's side — never on the bar — with this gap before the label text. The SAME
#: mark and proportions as the One-Pager COMPARE (``reports.onepager_compare.DONE_F``).
DONE_F, DONE_GAP = 0.55, 1.5
#: The longest words the legend's link entry can carry — what the legend's zone is sized for
#: before the links are routed (the entry as drawn is never longer).
_LINK_LEGEND_MAX = "Logic link (finish-to-start; FF/SF/SS tagged)"
#: Why a link's end is not drawn when its row is one the slide had to leave off.
LEFT_OFF_REASON = "is left off the slide (the list does not fit one page)"
#: ... when the slide is a schedule's, or a pair of schedules' (a schedule is not a list).
LEFT_OFF_TASKS_REASON = "is left off the slide (the selected tasks do not fit one page)"


# ── the DECK (LODESTAR 2.5, stage P — PLAN-R 1.2; CONTRACT rulings 23, 25-28) ────────────────

#: The one-page try's floor and a K-slide deck's smallest size (ruling 28: the text stops
#: shrinking at a 5.0-pt LABEL): the first floor, ``(row pitch, label)``. Every function reads it
#: at CALL time (a test may patch it). NUMBERS — the lead's model checks this.
DECK_FLOOR: tuple[float, float] = FLOORS[0]
#: The sizes a K-slide deck may be drawn at — ONE per deck, the LARGEST that keeps the fewest
#: slides, searched top-down (:func:`build_deck`): the floor, then a label of 5.5, 6.0 … 14.0 pt
#: with the row pitch it fills at (``L / LABEL_F``) — 19 pairs, none under a 5.0-pt label, built
#: from integers (``k / 2``), never by adding 0.5 in a loop. Read at CALL time. NUMBERS.
DECK_LADDER: tuple[tuple[float, float], ...] = (
    DECK_FLOOR,
    *((k / 2 / LABEL_F, k / 2) for k in range(11, 29)),
)
#: How a swimlane's LATER part is named on its page — its name AND its legend chip (the operator:
#: "its name ends with '(continued)'"). A DRAWING only: every data write takes the bare name from
#: ``Deck.continued``, never by stripping this (a real swimlane may be named "X (continued)").
CONTINUED = " (continued)"
#: Why a link's end is not drawn on a page: it is drawn on another slide of the deck (``m`` counts
#: from 1). A link across two pages is drawn on neither and named on both (route_links' notes).
ON_SLIDE_REASON = "is on slide {m}"


def slide_of(k: int, n: int) -> str:
    """A K-slide deck's page mark, set at the end of each page's subtitle: ``" · slide k of n"``."""
    return f" · slide {k} of {n}"


def slides_note(k: int, said: Words, compare: bool = False, windowed: bool = False) -> str:
    """The deck's sentence, first among page 1's notes when ``k >= 2`` (default words — the
    operator's to change; NUMBERS / LAW 1: counts only). ``said`` is the document's words — the
    pair's for a comparison (:func:`words`): a schedule's task is never a row (CONTRACT G48), so
    a schedule says "every flagged task", a list "every row of the list", a comparison "every
    compared row" — of a pair of schedules, "every compared task". Under a date window
    (``windowed``) a row wholly outside it is on no slide, so the sentence says "… not wholly
    outside the date window is drawn once" (E-12-F4, lead ruling R-195). The size is
    :data:`DECK_FLOOR`'s label, read at call time."""
    if compare:
        what, every = "comparison", f"every compared {said.row}"
    elif said.schedule:
        what, every = "schedule", "every flagged task"
    else:
        what, every = "list", "every row of the list"
    kept = " not wholly outside the date window" if windowed else ""
    return (
        f"This {what} needs {k} slides so that its labels stay readable (at least "
        f"{DECK_FLOOR[1]:.1f} pt): {every}{kept} is drawn once."
    )


@dataclass(frozen=True)
class Deck:
    """The slides a One-Pager needs (LODESTAR 2.5, stage P): ``pages`` — one :class:`Layout` (or
    ``CompareLayout``) per slide, every item on exactly one of them and NOTHING left off; ``size``
    — the deck's ONE ``(row pitch floor, label)`` (a one-slide deck: its own ``(row_h,
    label_pt)``); ``continued[k]`` / ``more[k]`` — the lane POSITIONS on page ``k`` that continue
    a swimlane FROM an earlier page / ONTO a later one (a later part's drawn name carries
    :data:`CONTINUED`; its bare name is the swimlane's — read it by these, never by the suffix);
    ``per_row`` — the most items a row of it may hold, ONE choice for the deck (:func:`paginate`:
    1, or :data:`SHARE_MOST`)."""

    pages: tuple[Any, ...]
    size: tuple[float, float]
    continued: tuple[tuple[int, ...], ...]
    more: tuple[tuple[int, ...], ...]
    per_row: int = 1


@dataclass(frozen=True)
class _Unit:
    """One thing a page holds, in DECK order: its deck swimlane (``lane``, first-seen over the
    whole list), ``kind`` (``"item"`` / ``"risk"``), ``at`` (its place among the list's items —
    a Compare's rows — or its risks) and ``key`` (a link end's key; ``""`` for a risk or a row
    with none)."""

    lane: int
    kind: str
    at: int
    key: str


@dataclass(frozen=True)
class _Pick:
    """One page's explicit selection (the OLD seam's ``scene(k)`` is the selection "first k"):
    ``units`` (indices into the engine's units, deck order), the deck swimlanes ``continued``
    from an earlier page, the ``links`` handed to it (those with an end on it; page 1 also those
    with no end on any page), ``elsewhere`` — a link end on another page and why
    (:data:`ON_SLIDE_REASON`) — its ``subtitle`` and the notes that open it (``lead``)."""

    units: tuple[int, ...]
    continued: frozenset[int] = frozenset()
    links: tuple[Link, ...] = ()
    elsewhere: Mapping[str, str] = field(default_factory=dict)
    subtitle: str = ""
    lead: tuple[str, ...] = ()


class _PageLike(Protocol):
    """What the deck reads of a laid-out page (either slide)."""

    @property
    def row_h(self) -> float: ...
    @property
    def label_pt(self) -> float: ...
    @property
    def lane_col_x1(self) -> float: ...


class _PickScene(_Trial, Protocol):
    """What the deck reads of a page's scene (either slide)."""

    @property
    def index(self) -> list[int]: ...
    @property
    def seq(self) -> Sequence[object]: ...


_PickSceneT = TypeVar("_PickSceneT", bound=_PickScene)
_PageT = TypeVar("_PageT", bound=_PageLike)


@dataclass(frozen=True)
class _Engine(Generic[_PickSceneT, _PageT]):
    """A list made ready to lay out, for the old seam AND the deck: ``scene(k | pick, chips)`` and
    ``draw(scene, frame, saved)`` (the old seam's own two), the ``units`` in DECK order (the
    swimlanes first-seen in the whole list — the items in sheet order, then a risk-only swimlane;
    inside a swimlane :func:`waterfall`'s order), the deck swimlanes' ``names`` (first
    spelling), the operator's ``links``, the ``subtitle``, the document's words (``said``),
    whether it is a comparison (``compare``) and whether a date window is set (``windowed``) —
    the last three for :func:`slides_note`. ``scene`` packs at most ``per_row`` items on a row;
    ``packed(n)`` is the scene at ``n``, and :meth:`at` the whole engine."""

    total: int
    scene: Callable[[int | _Pick, bool], _PickSceneT]
    draw: Callable[[_PickSceneT, Frame, int], _PageT]
    units: tuple[_Unit, ...]
    names: tuple[str, ...]
    links: tuple[Link, ...]
    subtitle: str
    said: Words
    compare: bool
    windowed: bool
    packed: Callable[[int], Callable[[int | _Pick, bool], _PickSceneT]]
    per_row: int = 1

    def at(self, per_row: int) -> _Engine[_PickSceneT, _PageT]:
        """This list with at most ``per_row`` items on a row."""
        return replace(self, scene=self.packed(per_row), per_row=per_row)


def deck_gutter(names: Sequence[str]) -> float:
    """The deck's ONE name column (every page at it — the timescale's x then agrees on every
    page): the narrowest of :data:`GUTTERS` in which every swimlane name of the list is set WHOLE
    (no word broken) at :data:`NAME_FLOOR`, else at :data:`NAME_MIN`; else the widest (its words
    then break where a line ends, :func:`frame_lanes` step 5). A default, the lead's to rule."""
    for low in (NAME_FLOOR, NAME_MIN):
        for gutter in GUTTERS:
            if all(name_lines(s, low, gutter, break_words=False) is not None for s in names):
                return gutter
    return GUTTERS[-1]


class _Pager(Generic[_PickSceneT, _PageT]):
    """THE PAGES of one list (PLAN-R 1.2): the fit trial over an explicit run of units, the FILL
    (fewest slides), the whole-swimlane cut (L-9), the one size per deck, and the pages drawn.

    ``fits(i, j, first, size)`` lays out units ``i .. j-1`` as ONE page — its own legend (the
    swimlane chips always), the links it would be handed — in the deck's one column at ``size``
    (the label fixed), and answers whether :func:`frame_lanes` holds them. A longer run never fits
    where a shorter one does not (its rows, its swimlanes and its legend only grow), so the
    longest run that fits is found by bisection."""

    def __init__(self, engine: _Engine[_PickSceneT, _PageT], gutter: float | None = None) -> None:
        self.e = engine
        self.n = len(engine.units)
        self.gutter = deck_gutter(engine.names) if gutter is None else gutter
        ends = {u.key for u in engine.units if u.key}
        self.nowhere = frozenset(
            i for i, ln in enumerate(engine.links) if ln.pred not in ends and ln.succ not in ends
        )
        self.seen: dict[tuple[int, int, bool, tuple[float, float]], bool] = {}

    def continued(self, i: int) -> frozenset[int]:
        """The deck swimlane a page starting at unit ``i`` continues (none, or its first)."""
        units = self.e.units
        if 0 < i < self.n and units[i - 1].lane == units[i].lane:
            return frozenset({units[i].lane})
        return frozenset()

    def handed(self, i: int, j: int, first: bool) -> tuple[Link, ...]:
        """The links a page of units ``i .. j-1`` is handed: those with an end on it, and on the
        FIRST page also those with no end on any page (one note, the old words)."""
        keys = {self.e.units[u].key for u in range(i, j)} - {""}
        return tuple(
            ln
            for n, ln in enumerate(self.e.links)
            if ln.pred in keys or ln.succ in keys or (first and n in self.nowhere)
        )

    def frame(
        self, sc: _PickSceneT, size: tuple[float, float], force: bool = False
    ) -> Frame | None:
        return frame_lanes(
            sc.lane_names,
            sc.avail,
            sc.rows_at,
            force=force,
            floor=size,
            label=size[1],
            gutters=(self.gutter,),
        )

    def fits(self, i: int, j: int, first: bool, size: tuple[float, float]) -> bool:
        """Whether units ``i .. j-1`` make ONE page at ``size`` — exactly "the page's frame
        (:meth:`frame`) is not ``None``". Asked first the cheap way: when the rows, every
        swimlane given the rows its name needs, fit at the size's OWN sizes in the deck's column
        (:func:`emergency_gutter` at ``size``), :func:`frame_lanes` answers a frame — its steps
        1-3 do, or step 4 finds that very column — so the whole ladder is run only when they
        do not."""
        at = (i, j, first, size)
        if at not in self.seen:
            pick = _Pick(tuple(range(i, j)), self.continued(i), self.handed(i, j, first))
            sc = self.e.scene(pick, True)
            roomy = emergency_gutter(
                sc.lane_names, sc.avail, sc.rows_at, size=size, gutters=(self.gutter,)
            )
            self.seen[at] = roomy is not None or self.frame(sc, size) is not None
        return self.seen[at]

    def longest(self, i: int, lo: int, hi: int, first: bool, size: tuple[float, float]) -> int:
        """The largest ``j`` in ``lo .. hi`` with ``fits(i, j)`` (``fits(i, lo)`` holds or
        ``lo == i``) — at least ``i + 1``: an empty page takes one unit, drawn forced. Found by
        GALLOPING up from ``lo`` (1, 2, 4 … units more), then bisecting the last step: a trial
        packs only the units it asks about, so the small runs are tried first."""
        good, step = lo, 1
        while good < hi:
            j = min(hi, good + step)
            if not self.fits(i, j, first, size):
                hi = j
                break
            good, step = j, step * 2
        else:
            return max(good, i + 1)
        while hi - good > 1:
            mid = (good + hi) // 2
            if self.fits(i, mid, first, size):
                good = mid
            else:
                hi = mid
        return max(good, i + 1)

    def fill(
        self, size: tuple[float, float], cap: int | None = None
    ) -> list[tuple[int, int]] | None:
        """FEWEST slides at ``size``: each page the longest run in deck order that fits — a
        swimlane cut at the longest prefix of its own order (:func:`waterfall`). ``None`` past
        ``cap`` slides."""
        runs: list[tuple[int, int]] = []
        i = 0
        while i < self.n:
            if cap is not None and len(runs) >= cap:
                return None
            j = self.longest(i, i, self.n, not runs, size)
            runs.append((i, j))
            i = j
        return runs

    def lanes_whole(self, size: tuple[float, float], cap: int) -> list[tuple[int, int]] | None:
        """The whole-swimlane cut at ``size`` (planP b.3): a swimlane goes on the page while it
        fits there; one that does not but fits an EMPTY page starts the next page; one taller than
        an empty page fills the room left with the longest prefix of its own order and goes on.
        ``None`` once it needs more than ``cap`` slides."""
        spans: list[tuple[int, int]] = []
        for u, unit in enumerate(self.e.units):
            if spans and self.e.units[spans[-1][0]].lane == unit.lane:
                spans[-1] = (spans[-1][0], u + 1)
            else:
                spans.append((u, u + 1))
        runs: list[tuple[int, int]] = []
        cur = 0
        for a, b in spans:
            if self.fits(cur, b, not runs, size):
                continue
            if cur < a and self.fits(a, b, False, size):
                runs.append((cur, a))
                cur = a
            else:
                while cur < b and not self.fits(cur, b, not runs, size):
                    j = self.longest(cur, max(cur, a), b, not runs, size)
                    runs.append((cur, j))
                    cur = j
            if len(runs) + (cur < self.n) > cap:  # the pages closed, and the one still open
                return None
        if cur < self.n:
            runs.append((cur, self.n))
        return runs if len(runs) <= cap else None

    def plan(self) -> tuple[list[tuple[int, int]], tuple[float, float], int, bool]:
        """``(runs, size, least, whole)``: the pages as unit runs, the deck's ONE size, the fewest
        slides at :data:`DECK_FLOOR` (K_min) and whether the whole-swimlane cut was taken.

        ONE SIZE PER DECK: the first pair of :data:`DECK_LADDER` TOP-DOWN whose fill still needs
        no more than K_min slides (a trial is abandoned past K_min; the count is not monotone in
        the size, so the search is top-down, never a bisection). THEN, at that size, the
        whole-swimlane cut when it needs the SAME number of slides as the fill (L-9), else the
        fill. Both are defaults, the lead's to rule (GA-Pa-06)."""
        floor = DECK_FLOOR
        least = self.fill(floor)
        if least is None:  # no cap: never
            raise ValueError("nothing to lay out")
        runs, size = least, floor
        for pair in reversed(DECK_LADDER):
            got = least if pair == floor else self.fill(pair, cap=len(least))
            if got is not None:
                runs, size = got, pair
                break
        whole = self.lanes_whole(size, len(runs))
        if whole is not None and len(whole) == len(runs):
            return whole, size, len(least), True
        return runs, size, len(least), False

    def draw(self, runs: Sequence[tuple[int, int]], size: tuple[float, float]) -> Deck:
        """Every page of ``runs`` at ``size`` in the deck's one column: page ``k``'s subtitle
        ends ``slide_of(k, K)`` (K >= 2), page 1's notes open with :func:`slides_note`, a link
        end on another page is ``"is on slide m"``."""
        e, units, count = self.e, self.e.units, len(runs)
        page_of = {units[u].key: k for k, (i, j) in enumerate(runs) for u in range(i, j)}
        page_of.pop("", None)
        pages: list[_PageT] = []
        continued: list[tuple[int, ...]] = []
        more: list[tuple[int, ...]] = []
        for k, (i, j) in enumerate(runs):
            links = self.handed(i, j, k == 0)
            elsewhere = {
                key: ON_SLIDE_REASON.format(m=page_of[key] + 1)
                for ln in links
                for key in (ln.pred, ln.succ)
                if key in page_of and page_of[key] != k
            }
            pick = _Pick(
                tuple(range(i, j)),
                self.continued(i),
                links,
                elsewhere,
                e.subtitle + (slide_of(k + 1, count) if count >= 2 else ""),
                (slides_note(count, e.said, e.compare, e.windowed),)
                if k == 0 and count >= 2
                else (),
            )
            sc = e.scene(pick, True)
            frame = self.frame(sc, size) or self.frame(sc, size, force=True)
            if frame is None:  # ``force`` always answers
                raise ValueError("nothing to lay out")
            pages.append(e.draw(sc, frame, 0))
            onto = units[j - 1].lane if j < self.n and units[j].lane == units[j - 1].lane else -1
            continued.append(tuple(p for p, d in enumerate(sc.index) if d in pick.continued))
            more.append(tuple(p for p, d in enumerate(sc.index) if d == onto))
        if count == 1:
            size = (pages[0].row_h, pages[0].label_pt)
        return Deck(tuple(pages), size, tuple(continued), tuple(more), e.per_row)


def one_page(
    engine: _Engine[_PickSceneT, _PageT],
) -> tuple[_PickSceneT, Frame] | None:
    """The whole list on ONE slide a deck may draw — its whole legend (the chips KEPT), the old
    ladder down to :data:`DECK_FLOOR` and no lower — or ``None``: it needs more."""
    whole = engine.scene(engine.total, True)
    frame = frame_lanes(whole.lane_names, whole.avail, whole.rows_at, floor=DECK_FLOOR)
    return None if frame is None else (whole, frame)


@dataclass(frozen=True)
class _Plan:
    """A deck decided and not yet drawn (:func:`paginate` compares two): its slide count, its
    label size and what draws it."""

    slides: int
    label_pt: float
    draw: Callable[[], Deck]


def _plan(engine: _Engine[_PickSceneT, _PageT]) -> _Plan:
    """ONE PAGE FIRST (PLAN-R 1.2, ruling 28; :func:`one_page`): that slide is the old seam's, byte
    for byte, wherever the old seam fits at 5.0 pt or more. Else THE PAGES (:class:`_Pager`):
    nothing is left off, every item on exactly one page. The rows are COUNTED here; nothing is
    drawn (a link is routed once a slide, whatever was compared)."""
    one = one_page(engine)
    if one is not None:
        whole, frame = one

        def slide() -> Deck:
            page = engine.draw(whole, frame, 0)
            return Deck((page,), (page.row_h, page.label_pt), ((),), ((),), engine.per_row)

        return _Plan(1, frame.label_pt, slide)
    pager = _Pager(engine)
    runs, size, _least, _whole = pager.plan()
    return _Plan(len(runs), size[1], lambda: pager.draw(runs, size))


def paginate(engine: _Engine[_PickSceneT, _PageT]) -> Deck:
    """THE DECK, with its ONE choice of how many items share a row (LODESTAR 2.9, R-A193-21).

    One item per row, so that a swimlane reads as a waterfall. Only when that takes more than one
    slide, or type under :data:`SHARE_UNDER`, is :data:`SHARE_MOST` a row looked at — and it is
    taken only for a gain: fewer slides, or as many at a larger type where the type was under
    :data:`SHARE_UNDER`. A deck that reads well as it is keeps one a row."""
    one = _plan(engine.at(1))
    small = one.label_pt < SHARE_UNDER
    if SHARE_MOST > 1 and (one.slides > 1 or small):
        two = _plan(engine.at(SHARE_MOST))
        if two.slides < one.slides or (
            small and two.slides == one.slides and two.label_pt > one.label_pt + _SAME_PT
        ):
            return two.draw()
    return one.draw()


def one_slide(engine: _Engine[_PickSceneT, _PageT]) -> _Engine[_PickSceneT, _PageT]:
    """The engine at the packing its ONE slide is drawn at (the old seam, which draws no deck).
    Where a deck needs one slide, :func:`paginate`'s own choice — so the old slide is that deck's.
    Past that no deck draws the slide; two a row are taken where that leaves fewer rows off, or as
    many at a larger type."""
    one = engine.at(1)
    strict = one_page(one)
    if SHARE_MOST <= 1 or (strict is not None and strict[1].label_pt >= SHARE_UNDER):
        return one
    two = engine.at(SHARE_MOST)
    roomy = one_page(two)
    if strict is not None or roomy is not None:
        better = roomy is not None and (
            strict is None or roomy[1].label_pt > strict[1].label_pt + _SAME_PT
        )
        return two if better else one
    drawn, label = settle_capacity(one.total, one.scene, _capacity)
    more, larger = settle_capacity(two.total, two.scene, _capacity)
    return two if more > drawn or (more == drawn and larger > label + _SAME_PT) else one


def _capacity(sc: _PickScene, frame: Frame, _saved: int) -> tuple[int, float]:
    """How many rows a settled slide draws, and at what label size — without drawing it."""
    return len(sc.seq), frame.label_pt


def pager_trial(
    engine: _Engine[_PickSceneT, _PageT], deck: Deck
) -> Callable[[Sequence[str]], bool]:
    """The layout's OWN one-page trial for ``deck`` (``deck_oracle``'s ``slide_minimal`` (a) — NOT
    independent): do the items of two CONSECUTIVE pages, given by their placed keys in page
    order, fit ONE page at the deck's size and in its column (the same :meth:`_Pager.fits` that
    cut the deck), at the deck's own choice of items per row. Pages are runs of units, so page
    ``k`` starts where the pages before it end."""
    pager = _Pager(engine.at(deck.per_row), deck.pages[0].lane_col_x1)
    keys = [[str(p.key) for p in page.items] for page in deck.pages]
    starts = [0]
    for page in deck.pages:
        starts.append(starts[-1] + len(page.items))

    def trial(asked: Sequence[str]) -> bool:
        for k in range(len(deck.pages) - 1):
            if list(asked) == keys[k] + keys[k + 1]:
                return pager.fits(starts[k], starts[k + 2], k == 0, deck.size)
        raise ValueError("not the items of two consecutive pages of this deck")

    return trial


def deck_lanes(deck: Deck) -> int:
    """The deck's distinct swimlanes (either program's deck): one per deck index, a risk-only
    swimlane included — what the subtitle and the headline count. NUMBERS."""
    return len({lane.index for page in deck.pages for lane in page.lanes})


def deck_links(deck: Deck) -> list[PlacedLink]:
    """Every link DRAWN on the deck, in page order (a link across pages is drawn on none)."""
    return [ln for page in deck.pages for ln in page.links]


def deck_link_notes(deck: Deck) -> list[str]:
    """Every link note of the deck, each once, in page order."""
    return list(dict.fromkeys(n for page in deck.pages for n in page.link_notes))


def deck_notes(deck: Deck) -> list[str]:
    """Every page note of the deck, each once, in page order (page 1's first: the K-slides
    sentence on a deck of two or more)."""
    return list(dict.fromkeys(n for page in deck.pages for n in page.notes))


def deck_json(deck: Deck) -> dict[str, Any]:
    """The deck as plain JSON values: ``{"pages": [layout_json…], "size", "continued", "more"}``."""
    return {
        "pages": [layout_json(p) for p in deck.pages],
        "size": list(deck.size),
        "continued": [list(c) for c in deck.continued],
        "more": [list(m) for m in deck.more],
    }


@dataclass(frozen=True)
class _Scene:
    """One prefix of the list, ready to lay out: its swimlanes, the legend's zone (so the lane
    area is known) and the packer — what a capacity trial and the slide itself both start
    from. ``by_lane`` holds each swimlane's items by their place in the whole list, in the
    swimlane's own order (:func:`waterfall`); ``pack`` takes them in that order."""

    shown: list[OnePagerItem]
    risks: list[RiskLike]
    risk_of: dict[str, RiskLike]
    seq: list[OnePagerItem]
    lane_names: list[str]
    merged: dict[int, list[str]]
    by_lane: dict[int, list[int]]
    notes: list[str]
    head: list[tuple[str, str, int]]
    chips: list[tuple[str, str, int]]
    legend_pt: float
    legend_y0: float
    avail: float
    pack: Callable[[Sequence[int], float, float, float], tuple[list[_Row], int]]
    rows_at: RowsAt
    #: the deck's explicit selection (``None``: the old seam's "first k"), and each lane
    #: position's DECK swimlane (its first-seen index over the whole list; the old seam's own)
    pick: _Pick | None = None
    index: list[int] = field(default_factory=list)
    #: each lane position's COLOUR (LODESTAR 2.8, item 11): the analyst's choice for its name,
    #: else its deck index modulo :data:`LANE_COLORS` — what the lane and its chip are drawn in
    colours: list[int] = field(default_factory=list)
    #: each lane position's BACKGROUND (LODESTAR 2.8.1), by the same names as its colour
    grounds: list[str] = field(default_factory=list)


def build_layout(
    items: list[OnePagerItem] | tuple[OnePagerItem, ...],
    today: dt.date,
    title: str,
    subtitle: str = "",
    window: Window | None = None,
    links: Sequence[Link] = (),
    names: Mapping[str, str] | None = None,
    absent: Mapping[str, str] | None = None,
    status_column: str = "",
    risks: Sequence[RiskLike] = (),
    risk_impacts: Mapping[str, str] | None = None,
    derived: str = "",
    extra_fields: Sequence[tuple[str, str]] = (),
    lane_colours: Mapping[str, int] | None = None,
    hand_mark: bool = True,
    lane_grounds: Mapping[str, str] | None = None,
    show_percent: bool = True,
) -> Layout:
    """Place every item on the slide. Raises ``ValueError`` with nothing to place.

    ``extra_fields`` (``OnePagerDoc.extra_fields``) is accepted and draws NOTHING since LODESTAR
    2.7 (build 2, item 10 — the operator: added fields go "to the export file in Excel but not
    ... in PowerPoint or .pdf exports"): no label carries a field's value — the slide, the PDF
    and the page's preview paint this one layout — and the fields reach the Excel export's
    tables, the DATA drawer and the record alone. A bar's FINISHED PART is shaded to
    ``progress_x`` (:func:`shade_part`, :func:`shade_shows`, :func:`progress_x`) and the legend
    says so (:data:`PROGRESS_LEGEND`) exactly when some kept item's shading shows.

    ``derived`` is the document's (``OnePagerDoc.derived``): it changes no placement — only the
    WORDS of the sentences the layout writes about what it left off (:func:`words`: a schedule's
    task is named by its Unique ID, never by a row of a sheet — CONTRACT G48).

    ``show_percent`` (LODESTAR 2.10, R-A195-19): the analyst's switch of the % complete. On, a
    schedule's bar in progress has the file's number after its name (:func:`percent_text`) and the
    legend says whose it is (:data:`PERCENT_LEGEND`). Off takes away the number, the finished part
    and both their entries; the check of a complete item stays.

    ``risks`` (ADR-0544) are the register's rows the caller scoped to the window: each is packed
    into its swimlane's rows by its date like a milestone — a swimlane the list does not carry gets
    a band of its own, named in the notes — and drawn as a triangle in its probability's colour
    with ``risk_impacts[key]`` (its impact text) after its label. A risk is never a link's end.

    With a ``window`` (ADR-0527) the timescale is exactly that window; the caller has already left
    off the items wholly outside it (:func:`window_items`), and an item running past an edge is
    drawn cut at that edge — its label keeps its true dates and the notes name it.

    ``links`` are the operator's logic links (ADR-0539), routed over the placed items
    (:func:`~schedule_forensics.reports.onepager_links.route_links`); ``names`` labels every
    item key for them (defaults to the items' own) and ``absent`` gives the reason for a key that
    is in the list but not on this slide. ``status_column`` is the letter the legend's check
    names (E, D for a sheet in the older layout, ``""`` unsaid).

    The rows FILL the slide (ADR-0540) and the slide is laid out ONCE: the links are routed over
    the placed items by the Console rule (ADR-0543) — shafts under the items, heads and tags over
    them — so a link never moves an item, and every link whose two ends are on the slide is
    drawn.

    NOTHING leaves the slide and nothing lies on anything else (ADR-0545): swimlane names are
    set whole (:func:`frame_lanes`), a label is never clipped (:func:`place_label`), the title,
    the subtitle and the legend are fitted (:func:`fit_header`, :func:`legend_zone`), the
    data-date line is broken where it would cross a text (``today_gaps``) — and a list that does
    not fit one slide at the smallest sizes leaves its LAST rows off it, by name (``left_off``,
    the notes and the subtitle: the risks first, then the items from the end of the sheet) —
    after the legend has given up its swimlane colour chips, when it is they that cost a row
    (``legend_note``; :func:`settle_capacity`, the one decision both slides share). A year
    label stands clear of the data-date marker (``years[].label_x``, :func:`year_labels`).

    DATES AT THE BAR (:data:`DATE_RUNS`, LODESTAR 2.4): an activity's start date stands at its
    bar's left end and its finish date at the right end — beside the bar, or inside it where the
    chart has no room beside — and its label is its name alone (:func:`place_runs`; the
    ``start_*`` / ``finish_*`` fields of :class:`Placed`). They are part of the item's extent
    when the rows are packed, the data-date line is broken at them, and a link's shaft passes
    under them. A milestone, a risk and a bar with no place for a date keep ONE label carrying
    the dates — such a bar's beside it or on a line of its own, never inside it (the operator's
    ruling of 2026-12-02). The slide says which it is (``date_runs``)."""
    e = _timeline(
        items,
        today,
        title,
        subtitle,
        window,
        links,
        names,
        absent,
        status_column,
        risks,
        risk_impacts,
        derived,
        extra_fields,
        lane_colours,
        hand_mark,
        lane_grounds,
        show_percent,
    )
    e = one_slide(e)
    return settle_capacity(e.total, e.scene, e.draw)


def _timeline(
    items: list[OnePagerItem] | tuple[OnePagerItem, ...],
    today: dt.date,
    title: str,
    subtitle: str = "",
    window: Window | None = None,
    links: Sequence[Link] = (),
    names: Mapping[str, str] | None = None,
    absent: Mapping[str, str] | None = None,
    status_column: str = "",
    risks: Sequence[RiskLike] = (),
    risk_impacts: Mapping[str, str] | None = None,
    derived: str = "",
    extra_fields: Sequence[tuple[str, str]] = (),
    lane_colours: Mapping[str, int] | None = None,
    hand_mark: bool = True,
    lane_grounds: Mapping[str, str] | None = None,
    show_percent: bool = True,
) -> _Engine[_Scene, Layout]:
    """:func:`build_layout`'s list made ready to lay out — its ``scene`` and ``draw`` (the old
    seam's two, byte for byte on ``scene(k, …)``) and the DECK's units (:func:`build_deck`)."""
    if not items and not risks:
        raise ValueError("nothing to lay out")
    all_items = keyed(items)
    all_risks = list(risks)
    if window is not None:
        outside = [i for i in all_items if not overlaps(*drawn_dates(i), window)]
        if outside:
            raise ValueError(f"{len(outside)} item(s) lie wholly outside the window")
        if any(not window[0] <= r.date <= window[1] for r in all_risks):
            raise ValueError("a risk lies outside the window")
    impacts = dict(risk_impacts or {})
    total = len(all_items) + len(all_risks)
    # the timescale is the WHOLE list's (a row left off at capacity does not move the others):
    # whole months, and today when it is anywhere near the data — or the operator's window (a
    # milestone is its finish: :func:`drawn_dates`)
    lo = min([*(drawn_dates(i)[0] for i in all_items), *(r.date for r in all_risks)])
    hi = max([*(i.finish for i in all_items), *(r.date for r in all_risks)])
    t0, t1, today_note = plot_window(lo, hi, today, window)
    days = (t1 - t0).days
    x1 = X1
    labels = dict(names) if names is not None else {}
    for it in all_items:
        labels.setdefault(it.key, item_label(it))

    def x_of(d: dt.date, x0: float) -> float:
        return x0 + (d - t0).days / days * (x1 - x0)

    def part_of(it: OnePagerItem) -> float | None:
        """The share of ``it``'s bar the slide shades (:func:`shade_part`) — a schedule's task
        is the one whose item carries the file's shape."""
        if not show_percent:
            return None
        return shade_part(it.milestone, it.percent, it.done_part, bool(it.shape))

    def number_of(it: OnePagerItem) -> str:
        """The % complete ``it``'s name is written with (:func:`percent_text`), ``""`` for none."""
        return percent_text(it.milestone, it.percent, bool(it.shape)) if numbered else ""

    # every size tried asks it of every item: a list with none to write is asked once
    numbered = show_percent
    numbered = any(map(number_of, items))

    def risk_item(r: RiskLike) -> OnePagerItem:
        # a risk packs as a milestone of its lane: a synthetic item at its date, keyed by the
        # register's own key (never an item's)
        return OnePagerItem(r.lane, r.name, r.date, r.date, r.row, None, r.key)

    # THE DECK's view of the WHOLE list (stage P): its swimlanes first-seen over the items, then
    # the risks — each named by its FIRST spelling, its variants merged — and its units: the
    # swimlanes in that order, inside one the waterfall's (:func:`waterfall`), decided HERE for
    # the whole swimlane and only kept by every page
    whole = [*all_items, *(risk_item(r) for r in all_risks)]
    deck_of: dict[str, int] = {}
    deck_names: list[str] = []
    deck_merged: dict[int, list[str]] = {}
    for it in whole:
        key = _lane_key(it.lane)
        if key not in deck_of:
            deck_of[key] = len(deck_names)
            deck_names.append(it.lane)
        elif it.lane != deck_names[deck_of[key]] and it.lane not in deck_merged.setdefault(
            deck_of[key], []
        ):
            deck_merged[deck_of[key]].append(it.lane)
    listed_all = {_lane_key(i.lane) for i in all_items}
    n_items = len(all_items)
    over = summaries_over(whole)
    turns: list[Turn] = [(*drawn_dates(i), 0, i.row) for i in whole]
    members: list[list[int]] = [[] for _ in deck_names]
    for n, it in enumerate(whole):
        members[deck_of[_lane_key(it.lane)]].append(n)
    order = [s for lane in members for s in waterfall(lane, turns, over)]
    rank = {s: n for n, s in enumerate(order)}
    units = tuple(
        _Unit(deck_of[_lane_key(whole[s].lane)], "item", s, whole[s].key)
        if s < n_items
        else _Unit(deck_of[_lane_key(whole[s].lane)], "risk", s - n_items, "")
        for s in order
    )
    lane_cache: dict[tuple[tuple[int, ...], float, float, float, int], int] = {}

    def packed(per_row: int) -> Callable[[int | _Pick, bool], _Scene]:
        return lambda k, with_chips: scene(k, with_chips, per_row)

    def scene(k: int | _Pick, with_chips: bool, per_row: int) -> _Scene:
        """The first ``k`` rows — the items, then the risks — ready to lay out; ``with_chips``
        puts one colour chip per swimlane in the legend (:data:`LEGEND_CHIPS_YIELD`), ``per_row``
        is the most items a row holds. A DECK's
        page passes its explicit selection (a :class:`_Pick`) instead of ``k``: its swimlanes in
        deck order under the deck's names (a later part's with :data:`CONTINUED`) and colours,
        the notes judged over the WHOLE list (the far risks, a swimlane named only in the risk
        register, a merge — the last two once, on the swimlane's first part)."""
        pick: _Pick | None = None
        if isinstance(k, _Pick):
            pick = k
            on = [units[u] for u in pick.units]
            places = [u.at for u in on if u.kind == "item"]
            places += [n_items + u.at for u in on if u.kind == "risk"]
        else:  # the old seam: the first ``k``
            places = list(range(k))
        shown = [all_items[s] for s in places if s < n_items]
        risks_in = [all_risks[s - n_items] for s in places if s >= n_items]
        notes: list[str] = []
        # a risk packs as a milestone of its lane: a synthetic item at its date, keyed by the
        # register's own key (never an item's), remembered here so its placement is marked a risk
        risk_of: dict[str, RiskLike] = {r.key: r for r in risks_in}
        seq = [whole[s] for s in places]
        listed = {_lane_key(i.lane) for i in shown}
        # swimlanes in first-seen order; spacing/case variants of one name merge, and say so
        lane_of: dict[str, int] = {}
        lane_names: list[str] = []
        merged: dict[int, list[str]] = {}
        index: list[int] = []
        if pick is not None:
            index = sorted({units[u].lane for u in pick.units})
            for li, d in enumerate(index):
                lane_of[_lane_key(deck_names[d])] = li
                lane_names.append(deck_names[d] + (CONTINUED if d in pick.continued else ""))
                if deck_merged.get(d):
                    merged[li] = list(deck_merged[d])
                if d in pick.continued:
                    continue
                if _lane_key(deck_names[d]) not in listed_all:
                    notes.append(
                        f"swimlane “{deck_names[d]}” is named only in the risk register — drawn "
                        "as a band of its own, holding its risks alone"
                    )
                notes += [
                    f"swimlane “{v}” merged into “{deck_names[d]}” "
                    "(same name, different spacing or case)"
                    for v in deck_merged.get(d, [])
                ]
        for it in seq if pick is None else ():
            key = _lane_key(it.lane)
            if key not in lane_of:
                lane_of[key] = len(lane_names)
                lane_names.append(it.lane)
                if key not in listed:
                    notes.append(
                        f"swimlane “{it.lane}” is named only in the risk register — drawn as a "
                        "band of its own, holding its risks alone"
                    )
            elif it.lane != lane_names[lane_of[key]] and it.lane not in merged.setdefault(
                lane_of[key], []
            ):
                merged[lane_of[key]].append(it.lane)
                notes.append(
                    f"swimlane “{it.lane}” merged into “{lane_names[lane_of[key]]}” "
                    "(same name, different spacing or case)"
                )
        if pick is None:
            index = list(range(len(lane_names)))
        # each lane's colour: the analyst's choice for its name (item 11), else its index's
        keys = [
            _lane_key(deck_names[d]) if pick is not None else _lane_key(lane_names[li])
            for li, d in enumerate(index)
        ]
        colours = [
            lane_colour(lane_colours, key, index[li] % LANE_COLORS) for li, key in enumerate(keys)
        ]
        grounds = [lane_ground(lane_grounds, key) for key in keys]
        # the far risks: judged over the list's OWN span — on a deck's page the WHOLE list's
        span = shown if pick is None else all_items
        if risks_in and span:
            lo_i, hi_i = min(drawn_dates(i)[0] for i in span), max(i.finish for i in span)
            far = [r for r in risks_in if r.date < lo_i or r.date > hi_i]
            if far and window is None:
                notes.append(
                    f"{len(far)} risk(s) dated outside the list's own span ({mdy(lo_i)} to "
                    f"{mdy(hi_i)}) widen the timescale: "
                    + "; ".join(f"{r.name} ({mdy(r.date)})" for r in far)
                )
        if window is not None:
            cut = [i for i in seq if drawn_dates(i)[0] < window[0] or i.finish > window[1]]
            if cut:
                notes.append(
                    f"{len(cut)} item(s) run past the date window's edge and are drawn cut at "
                    "it — each label keeps its true finish date: "
                    + "; ".join(f"{i.name} ({item_when(i)})" for i in cut)
                )
        by_lane: dict[int, list[int]] = {}
        for s in sorted(places, key=rank.__getitem__):
            by_lane.setdefault(lane_of[_lane_key(whole[s].lane)], []).append(s)
        n_lanes = len(lane_names)
        # the legend first: its rows are part of what the slide must hold (capacity)
        probs = {risk_prob(r.prob) for r in risks_in}
        head: list[tuple[str, str, int]] = [
            ("activity", "Activity (start \u2013 finish)", -1),
            ("milestone", "Milestone (date)", -1),
            # an item added by hand (LODESTAR 2.8, item 8): ONE entry for the dashed outline,
            # while the analyst's mark is on and this page draws such an item
            *([("manual", HAND_LEGEND, -1)] if hand_mark and any(i.manual for i in shown) else []),
            *(
                [("done", complete_legend(status_label([status_column])), -1)]
                if any(item_done(i) is not None for i in seq)
                else []
            ),
            # the finished part: decided in DAYS, as :meth:`draw` decides each span
            *(
                [("progress", PROGRESS_LEGEND, -1)]
                if any(shade_shows(*drawn_dates(i), part_of(i), window, i.pieces) for i in shown)
                else []
            ),
            # the % complete after a name: every item shown draws its own bar
            *([("percent", PERCENT_LEGEND, -1)] if any(map(number_of, shown)) else []),
            # the dotted line over a stop: a stop IN VIEW, as :meth:`draw` decides each bar's
            *(
                [("split", SPLIT_LEGEND, -1)]
                if any(stretches(i.pieces, window) for i in shown)
                else []
            ),
            ("today", f"Data date ({mdy(today)})", -1),
            *((f"risk-{p}", RISK_LEGEND[p], -1) for p in RISK_PROBS if p in probs),
        ]
        chips = [("lane", name, colours[li]) for li, name in enumerate(lane_names) if with_chips]
        handed = links if pick is None else pick.links
        reserve = [*head, *([("link", _LINK_LEGEND_MAX, -1)] if handed else []), *chips]
        legend_pt, legend_y0 = legend_zone(reserve, X1)
        lanes_max = legend_y0 - CAPTION_ZONE
        avail = (lanes_max - LANES_Y0) - n_lanes * 2 * LANE_PAD - (n_lanes - 1) * LANE_GAP

        def pack(
            lane_items: Sequence[int], label_pt: float, row_h: float, x0: float
        ) -> tuple[list[_Row], int]:
            """One swimlane's rows, its items taken in the order given: each on the row
            :func:`take_row` finds for its FULL extent (bar or diamond PLUS its label, and a
            bar's two date runs), under every summary bar of this page that sums it; the label
            goes where :func:`place_label` puts it, a bar's dates and name where
            :func:`place_runs` does."""
            out: list[_Row] = []
            row_end: list[float] = []
            label_rows: set[int] = set()
            held: dict[int, int] = {}
            row_of: dict[int, int] = {}
            g = min(row_h, GLYPH_MAX)
            ms_w, bar_h = g * MS_F, g * BAR_F
            ms_half = diamond_reserve(ms_w, row_h, label_pt)
            done_r = min(label_pt * DONE_F, row_reach(row_h, label_pt))
            # a milestone stands and is labelled at its FINISH (:func:`drawn_dates`)
            for s in lane_items:
                it = whole[s]
                start, finish = drawn_dates(it)
                xs, xe = x_of(start, x0), x_of(finish, x0)
                risk = risk_of.get(it.key)
                named, tied = with_percent(it.name, number_of(it))
                impact, extra_w = "", 0.0
                if risk is not None:
                    label, impact = risk_label(risk), impacts.get(it.key, "")
                    extra_w = mono_width(f" {impact}", label_pt) if impact else 0.0
                    if extra_w > (x1 - x0) / 2:  # an impact no row can end with: part of the label
                        label, impact, extra_w = f"{label} {impact}", "", 0.0
                else:
                    label = slide_label(named, start, finish)
                bar: tuple[float, float] | None = None
                if it.milestone:
                    left, right = xs - ms_half, xs + ms_half
                else:
                    xe = max(xe, xs + 3)
                    if window is not None:  # cut at the window's edges (a no-op for an inside bar)
                        xs, xe = max(xs, x0), min(xe, x1)
                        if xe - xs < 3:  # keep the 3-pt floor INSIDE the chart
                            xs, xe = (xs, xs + 3) if xs + 3 <= x1 else (xe - 3, xe)
                    left, right = xs, xe
                    bar = (xs, xe)
                done = item_done(it) is True
                check_r = done_r if done else 0.0
                # a complete item's label stays outside where it can (its check beside it)
                inside_first = bar is not None and not done and bar_h >= label_pt
                # a BAR draws its dates at its two ends and its name apart (DATE_RUNS) ...
                spot: LabelSpot | None = None
                split = split_x(it.pieces, bar, lambda d: x_of(d, x0), window) if bar else None
                on_split = SplitRow(split, label_pt) if split is not None else None
                if bar is not None and not opens_on_resumed_work(it.pieces, window):
                    name = slide_label(named, it.start, it.finish, runs=True)
                    spot = place_runs(
                        name,
                        mdy(it.start),
                        mdy(it.finish),
                        bar,
                        (x0, x1),
                        label_pt,
                        done_r=check_r,
                        inside_first=inside_first,
                        split=on_split,
                        tied=tied,
                    )
                    if spot is not None:
                        label = name
                # ... every other item ONE label, as 2.2 drew it: a milestone, a risk, a bar
                # with no place for a date, and every bar with the switch off. A BAR whose
                # dates have no place keeps that label beside it, never inside it (ruling 5): so
                # does one whose start date would head a piece work RESUMED with (LODESTAR 2.9)
                if spot is None:
                    spot = place_label(
                        label,
                        left,
                        right,
                        bar if on_split is None else None,
                        (x0, x1),
                        label_pt,
                        extra_w=extra_w,
                        done_r=check_r,
                        inside_first=inside_first,
                        inside=not (DATE_RUNS and bar is not None),
                        tied=tied,
                    )
                    if on_split is not None:
                        spot = on_split.settle(
                            spot,
                            label,
                            left,
                            right,
                            (left, right),
                            (x0, x1),
                            done_r=check_r,
                            pieces=not DATE_RUNS,
                        )
                floor = max((row_of[p] + 1 for p in over[s] if p in row_of), default=0)
                row = take_row(row_end, label_rows, spot, label_pt, row_h, held, per_row, floor)
                row_of[s] = row
                end = xs if it.milestone else xe
                out.append(_Row(it, row, xs, end, spot, label, impact, done_r, split))
            return out, len(row_end)

        cache: dict[tuple[float, float, float], dict[int, int]] = {}
        # each swimlane part's rows kept across the trials (the same items pack the same rows at
        # the same sizes, whatever else the page holds)
        parts = {li: tuple(by_lane[li]) for li in range(n_lanes)}

        def rows_at(gutter: float, label_pt: float, row_h: float) -> dict[int, int]:
            at = (gutter, label_pt, row_h)
            if at not in cache:
                got: dict[int, int] = {}
                for li, items in parts.items():
                    part = (items, gutter, label_pt, row_h, per_row)
                    if part not in lane_cache:
                        lane_cache[part] = pack(items, label_pt, row_h, gutter + CHART_GAP)[1]
                    got[li] = lane_cache[part]
                cache[at] = got
            return cache[at]

        return _Scene(
            shown,
            risks_in,
            risk_of,
            seq,
            lane_names,
            merged,
            by_lane,
            notes,
            head,
            chips,
            legend_pt,
            legend_y0,
            avail,
            pack,
            rows_at,
            pick,
            index,
            colours,
            grounds,
        )

    def draw(sc: _Scene, frame: Frame, chips_saved: int) -> Layout:
        row_h, label_pt, x0 = frame.row_h, frame.label_pt, frame.gutter + CHART_GAP
        spoken = words(derived)
        legend_note = legend_chips_note(chips_saved, spoken) if chips_saved else ""
        glyph = min(frame.glyph_h, GLYPH_MAX)
        bar_h, ms_w = glyph * BAR_F, glyph * MS_F
        # a diamond is drawn no larger than it was PACKED (the size the rows were packed at)
        reach = row_reach(frame.glyph_h, label_pt)
        # a label on rows of its own stands just under the ink of its shape's row
        ms_most = diamond_reserve(ms_w, frame.glyph_h, label_pt)
        ink = row_ink(bar_h, ms_most, min(label_pt * DONE_F, reach), label_pt)
        drop = label_drop(row_h, ink, label_pt)
        n_lanes = len(sc.lane_names)
        pick = sc.pick
        # on a deck's page nothing is "left off": an item not on it is on another page
        late = all_items[len(sc.shown) :] if pick is None else []
        gone = [
            *(f"{i.lane} · {i.name} ({item_when(i)}, {spoken.where(i)})" for i in late),
            *(
                f"risk: {r.lane} · {r.name} ({mdy(r.date)}, row {r.row})"
                for r in (all_risks[len(sc.risks) :] if pick is None else [])
            ),
        ]
        rows_total = sum(frame.rows.values())
        notes = [
            *(pick.lead if pick is not None else ()),
            *sc.notes,
            *size_notes(
                len(gone), row_h, label_pt, len(sc.seq), rows_total, n_lanes, "list", spoken
            ),
            *left_off_note(gone, spoken),
            *([legend_note] if legend_note else []),
        ]
        # lanes top-down
        lanes: list[Lane] = []
        placed: list[Placed] = []
        y = LANES_Y0
        for li in range(n_lanes):
            h = _band(frame.rows[li], row_h)
            pt, lines = frame.names[li]
            lanes.append(
                Lane(
                    sc.lane_names[li],
                    lines,
                    pt,
                    sc.index[li],
                    y,
                    y + h,
                    frame.rows[li],
                    sc.colours[li],
                    sc.merged.get(li, []),
                    sc.grounds[li],
                )
            )
            for p in sc.pack(sc.by_lane[li], label_pt, frame.glyph_h, x0)[0]:
                it, spot = p.it, p.spot
                cy = y + LANE_PAD + p.row * row_h + row_h / 2
                risky = it.key in sc.risk_of
                # the finished part: the SAME decision the legend made in :meth:`scene`, then
                # its x on the UNCUT bar, held to the bar as drawn
                part = part_of(it)
                shows = shade_shows(*drawn_dates(it), part, window, it.pieces)
                shaded: float | None = None
                if part is not None and shows and p.split is None:
                    a = x_of(drawn_dates(it)[0], x0)
                    b = max(x_of(drawn_dates(it)[1], x0), a + 3)
                    shaded = progress_x(part, a, b, (p.x0, p.x1))
                placed.append(
                    Placed(
                        it.name,
                        li,
                        p.row,
                        it.milestone,
                        it.start.isoformat(),
                        it.finish.isoformat(),
                        p.x0,
                        p.x1,
                        cy,
                        p.label,
                        spot.x,
                        spot.anchor,
                        spot.width,
                        spot.inside,
                        spot.done_x is not None,
                        spot.done_x,
                        p.done_r,
                        it.key,
                        ms=2 * diamond_half(p.x0, ms_w, x0, x1, reach) if it.milestone else 0.0,
                        kind="risk" if risky else "item",
                        prob=risk_prob(sc.risk_of[it.key].prob) if risky else "",
                        impact=p.impact if risky else "",
                        lines=list(spot.lines),
                        label_y=cy + drop if spot.below is not None else cy,
                        uid="" if risky else it.uid,
                        **date_fields(spot),
                        progress=(
                            min(100.0, it.percent) if shows and it.percent is not None else None
                        ),
                        progress_x=shaded,
                        done_part=part,
                        manual=it.manual,
                        dashed=it.manual and hand_mark,
                        **split_fields(
                            p.split,
                            it.pieces,
                            spot,
                            label_pt,
                            None if part is None else done_day(part, *drawn_dates(it)),
                            done_r=p.done_r,
                        ),
                        percent_label=number_of(it),
                    )
                )
            y += h + LANE_GAP
        lanes_y1 = y - LANE_GAP
        reason = LEFT_OFF_TASKS_REASON if spoken.schedule else LEFT_OFF_REASON
        missing = {
            **{i.key: reason for i in late},
            **(pick.elsewhere if pick is not None else {}),
            **(absent or {}),
        }
        drawn, link_notes = _logic(
            sc.shown,
            placed,
            ms_w,
            row_h,
            label_pt,
            sc.legend_y0 - CAPTION_ZONE,
            window,
            links if pick is None else pick.links,
            labels,
            missing,
        )
        # the header: a dotted line per month, a letter or abbreviation as room allows, year bands
        months, years, month_pt = timescale(t0, t1, x0, x1, window is not None)
        # today: the DD line spans header + lanes — broken where it would cross a text — and its
        # dated caption sits in the gap below the lanes
        today_x = None if today_note else x_of(today, x0)
        years = year_labels(years, today_x)
        tl_anchor = "end" if today_x is not None and today_x > x1 - 110 else "start"
        tl_x = (today_x or x0) + (-3 if tl_anchor == "end" else 3)
        boxes = [
            label_box(
                p.label_anchor,
                p.label_x,
                p.label_w,
                p.y if p.label_y is None else p.label_y,
                max(1, len(p.lines)),
                label_pt,
            )
            for p in placed
        ]
        # ... and a bar's two date runs, each a one-line text on the bar's own row
        boxes += [
            label_box("start", a, b - a, p.y, 1, label_pt) for p in placed for a, b in date_spans(p)
        ]
        gaps = line_gaps(today_x, [*boxes, *header_boxes(months, years, month_pt)])
        # the legend: symbols first, then one chip per swimlane — none when the chips gave way
        # (:func:`settle_capacity`) — at the size and in the zone sized before the rows were (the
        # link entry as drawn is never longer than the one the zone was sized for)
        link_entry: list[tuple[str, str, int]] = [("link", link_legend(drawn), -1)] if drawn else []
        entries = [*sc.head, *link_entry, *sc.chips]
        said = left_off_subtitle(subtitle if pick is None else pick.subtitle, len(gone), spoken)
        head = fit_header(title, said)
        return Layout(
            W,
            H,
            title,
            said,
            head.title_y,
            head.sub_y,
            x0,
            x1,
            YEAR_Y0,
            YEAR_Y1,
            MON_Y1,
            LANES_Y0,
            lanes_y1,
            LANE_COL_X0,
            frame.gutter,
            t0.isoformat(),
            t1.isoformat(),
            row_h,
            bar_h,
            ms_w,
            label_pt,
            month_pt,
            lanes,
            placed,
            months,
            years,
            today.isoformat(),
            today_x,
            f"DATA DATE {mdy(today)}",
            tl_x,
            lanes_y1 + TODAY_CAPTION_DY,
            tl_anchor,
            today_note,
            place_legend(entries, sc.legend_pt, sc.legend_y0, X1),
            sc.legend_y0,
            sc.legend_pt,
            notes,
            drawn,
            link_notes,
            status_label([status_column]),
            title_pt=head.title_pt,
            title_lines=head.title_lines,
            sub_pt=head.sub_pt,
            subtitle_lines=head.subtitle_lines,
            today_gaps=gaps,
            left_off=gone,
            legend_note=legend_note,
            date_runs=DATE_RUNS,
            dividers=lane_dividers(lanes),
        )

    return _Engine(
        total,
        packed(1),
        draw,
        units,
        tuple(deck_names),
        tuple(links),
        subtitle,
        words(derived),
        False,
        window is not None,
        packed,
    )


def build_deck(
    items: list[OnePagerItem] | tuple[OnePagerItem, ...],
    today: dt.date,
    title: str,
    subtitle: str = "",
    window: Window | None = None,
    links: Sequence[Link] = (),
    names: Mapping[str, str] | None = None,
    absent: Mapping[str, str] | None = None,
    status_column: str = "",
    risks: Sequence[RiskLike] = (),
    risk_impacts: Mapping[str, str] | None = None,
    derived: str = "",
    extra_fields: Sequence[tuple[str, str]] = (),
    lane_colours: Mapping[str, int] | None = None,
    hand_mark: bool = True,
    lane_grounds: Mapping[str, str] | None = None,
    show_percent: bool = True,
) -> Deck:
    """THE PAGES of a One-Pager (LODESTAR 2.5, stage P — PLAN-R 1.2): :func:`build_layout`'s
    parameters exactly. ONE PAGE FIRST — the old slide itself wherever it fits at 5.0 pt or more
    (:func:`paginate`) — else the fewest slides at the largest size that keeps them, every item
    drawn ONCE and nothing left off. Raises ``ValueError`` with nothing to place."""
    return paginate(
        _timeline(
            items,
            today,
            title,
            subtitle,
            window,
            links,
            names,
            absent,
            status_column,
            risks,
            risk_impacts,
            derived,
            extra_fields,
            lane_colours,
            hand_mark,
            lane_grounds,
            show_percent,
        )
    )


def deck_trial(
    deck: Deck,
    items: list[OnePagerItem] | tuple[OnePagerItem, ...],
    today: dt.date,
    title: str,
    subtitle: str = "",
    window: Window | None = None,
    links: Sequence[Link] = (),
    names: Mapping[str, str] | None = None,
    absent: Mapping[str, str] | None = None,
    status_column: str = "",
    risks: Sequence[RiskLike] = (),
    risk_impacts: Mapping[str, str] | None = None,
    derived: str = "",
    extra_fields: Sequence[tuple[str, str]] = (),
    lane_colours: Mapping[str, int] | None = None,
    hand_mark: bool = True,
    lane_grounds: Mapping[str, str] | None = None,
    show_percent: bool = True,
) -> Callable[[Sequence[str]], bool]:
    """``deck``'s OWN one-page trial (:func:`pager_trial`) — ``deck`` built by :func:`build_deck`
    from these same parameters."""
    return pager_trial(
        _timeline(
            items,
            today,
            title,
            subtitle,
            window,
            links,
            names,
            absent,
            status_column,
            risks,
            risk_impacts,
            derived,
            extra_fields,
            lane_colours,
            hand_mark,
            lane_grounds,
            show_percent,
        ),
        deck,
    )


def item_label(it: OnePagerItem) -> str:
    """``swimlane · item (date)`` — how a logic link and its dropdowns name an item."""
    return f"{it.lane} · {it.name} ({item_when(it)})"


class RiskLike(Protocol):
    """What the layout reads of a risk (ADR-0544): :class:`~.onepager_risks.OnePagerRisk` is one,
    structurally — this module never imports the register's module (it imports this one)."""

    @property
    def lane(self) -> str: ...
    @property
    def name(self) -> str: ...
    @property
    def date(self) -> dt.date: ...
    @property
    def prob(self) -> str: ...
    @property
    def row(self) -> int: ...
    @property
    def key(self) -> str: ...


#: The four probability words a risk is drawn in (the register's reader folds every spelling to
#: these), and the legend's words for each (ADR-0544). ``unknown`` is a probability the reader could
#: not read — drawn neutral and NAMED, never guessed.
RISK_PROBS: tuple[str, ...] = ("high", "medium", "low", "unknown")
RISK_LEGEND: Mapping[str, str] = {
    "high": "Risk — high probability",
    "medium": "Risk — medium probability",
    "low": "Risk — low probability",
    "unknown": "Risk — probability not read",
}


def risk_label(r: RiskLike) -> str:
    """``RISK · name (m/d/yy)`` — the risk's name and its date of occurrence, prefixed so the reader
    never takes it for a task or a milestone (ADR-0544)."""
    return f"RISK · {r.name} ({mdy(r.date)})"


def risk_prob(prob: str) -> str:
    return prob if prob in RISK_PROBS else "unknown"


class _RiskPlaced(Protocol):
    @property
    def kind(self) -> str: ...
    @property
    def prob(self) -> str: ...


def risk_legend_entries(placed: Sequence[_RiskPlaced]) -> list[tuple[str, str, int]]:
    """One legend entry per probability DRAWN on the slide, in the order high · medium · low ·
    not read (ADR-0544) — ``("risk-high", "Risk — high probability", -1)`` and so on."""
    drawn = {p.prob for p in placed if p.kind == "risk"}
    return [(f"risk-{prob}", RISK_LEGEND[prob], -1) for prob in RISK_PROBS if prob in drawn]


def link_legend(drawn: Sequence[PlacedLink]) -> str:
    """The legend's words for the drawn links: the default type, and the tags when any show."""
    tags = sorted({ln.tag for ln in drawn if ln.tag})
    return "Logic link (finish-to-start" + (f"; {'/'.join(tags)} tagged)" if tags else ")")


def _logic(
    items: Sequence[OnePagerItem],
    placed: Sequence[Placed],
    ms: float,
    row_h: float,
    label_pt: float,
    limit: float,
    window: Window | None,
    links: Sequence[Link],
    labels: Mapping[str, str],
    absent: Mapping[str, str] | None,
) -> tuple[list[PlacedLink], list[str]]:
    """Route the operator's links over the placed items (ADR-0543): one anchor per keyed item —
    its shape's two edges (a milestone's centre ± half its OWN diamond, as both painters draw
    it) at its centre line, and its true dates — and one obstacle per item, the extent of its
    shape and of its label, which a vertical leg passes BEHIND (the column it takes is the one
    behind the fewest). A bar's two date runs (:data:`DATE_RUNS`) are names on its own row
    like its label: a leg passes behind them, a head and a type tag are drawn over them, and no
    link moves one (ADR-0543)."""
    if not links:
        return [], []
    anchors: dict[str, Anchor] = {}
    obstacles: list[Obstacle] = []
    by_key = {it.key: it for it in items}
    for p in placed:
        half = (p.ms or ms) / 2
        left, right = (p.x0 - half, p.x0 + half) if p.milestone else (p.x0, p.x1)
        name = (
            (p.label_x - p.label_w, p.label_x)
            if p.label_anchor == "end"
            else (p.label_x, p.label_x + p.label_w)
        )
        dates = tuple(date_spans(p))
        if p.lines and p.label_y is not None:  # a label on rows of its own: a name on THEM
            obstacles.append(Obstacle(p.key, p.y, left, right, dates))
            for j in range(len(p.lines)):
                at = p.label_y + j * LABEL_PITCH * label_pt
                obstacles.append(Obstacle(p.key, at, math.inf, -math.inf, (name,)))
        else:
            obstacles.append(Obstacle(p.key, p.y, left, right, (name, *dates)))
        it = by_key.get(p.key)
        if it is not None and p.key not in anchors:
            # a link's end is on the slide when the date it is DRAWN at is (a milestone's finish)
            anchors[p.key] = Anchor(left, right, p.y, *drawn_dates(it))
    grid = Grid(row_h, tuple(obstacles), limit, window)
    return route_links(links, anchors, labels, grid, absent)


def layout_json(layout: Layout) -> dict[str, Any]:
    """The layout as the JSON the page hands ``onepager.js`` (dataclasses -> plain dicts) — an
    item's :data:`ADDED_2_8_ITEMS` written only where set (a painter reads a missing one as
    ``false``), so a slide without a hand item is the JSON it always was — and a lane's
    :data:`ADDED_2_8_1_LANES` the same way (:func:`plain_lanes`), and a split bar's fields
    (:func:`plain_items`), and the chosen timeline rows (:func:`plain_slide`)."""
    out = asdict(layout)
    for item in out["items"]:
        for name in ADDED_2_8_ITEMS:
            if not item.get(name):
                item.pop(name, None)
    return plain_slide(plain_lanes(plain_items(out)))


def plain_slide(as_json: dict[str, Any]) -> dict[str, Any]:
    """A layout's plain JSON (either slide's) with its :data:`ADDED_2_10_SLIDE` left out where
    empty: a slide with no timeline row chosen has no key for one."""
    for name in ADDED_2_10_SLIDE:
        if not as_json[name]:
            del as_json[name]
    return as_json


def plain_items(as_json: dict[str, Any]) -> dict[str, Any]:
    """A layout's plain JSON (either slide's) with each item's :data:`ADDED_2_9_ITEMS` left out
    where its bar shows no stop, its :data:`ADDED_2_9_GHOST` where its ghost shows none, and its
    :data:`ADDED_2_10_ITEMS` where its name has no % complete."""
    for item in as_json["items"]:
        for name in ADDED_2_10_ITEMS:
            if not item.get(name):
                item.pop(name, None)
        for names in (ADDED_2_9_ITEMS, ADDED_2_9_GHOST):
            if item.get(names[0]) is None:
                for name in names:
                    item.pop(name, None)
    return as_json


def plain_lanes(as_json: dict[str, Any]) -> dict[str, Any]:
    """A layout's plain JSON (either slide's) with each lane's :data:`ADDED_2_8_1_LANES` left out
    where it is not set: a slide with no background chosen has no key for one."""
    for lane in as_json["lanes"]:
        for name in ADDED_2_8_1_LANES:
            if not lane.get(name):
                lane.pop(name, None)
    return as_json


def subtitle_for(
    doc: OnePagerDoc,
    layout_lanes: int,
    today: dt.date,
    window: Window | None = None,
    prepared: dt.date | None = None,
    risks: int = 0,
) -> str:
    """The slide's subtitle. ``today`` is the DATA DATE the slide draws; ``prepared`` the day the
    slide was made (the computer's date — ``today`` itself when not given). When the two differ
    (a data date other than the day the slide was made, ADR-0541) the subtitle says both:
    "Prepared" on the data date would be a false statement on the slide. ``risks`` is how many
    of the register's risks the slide draws (ADR-0544) — named only when there are any."""
    ms = sum(i.milestone for i in doc.items)
    made = today if prepared is None else prepared
    one = words(doc.derived).schedule  # a SCHEDULE's count words agree with one (F2, words only);
    # an Excel list's keep 2.4.0's bytes ("1 swimlanes")
    n, acts = len(doc.items), len(doc.items) - ms
    return (
        f"Prepared {made.isoformat()} · "
        + (f"data date {today.isoformat()} · " if made != today else "")
        + (f"window {window_text(window)} · " if window is not None else "")
        + f"{n} item{'' if one and n == 1 else 's'} · "
        f"{layout_lanes} swimlane{'' if one and layout_lanes == 1 else 's'} · "
        f"{ms} milestone{'' if one and ms == 1 else 's'} · "
        f"{acts} {'activity' if one and acts == 1 else 'activities'}"
        + (f" · {risks} risk{'s' if risks != 1 else ''}" if risks else "")
    )


def windowed_doc(doc: OnePagerDoc, window: Window | None) -> tuple[OnePagerDoc, list[str]]:
    """``(doc, omitted)``: the document scoped to the window — its items only those touching it —
    and one sentence per item left off. Without a window the document itself, unchanged."""
    if window is None:
        return doc, []
    kept, omitted = window_items(doc.items, window)
    said = words(doc.derived)
    # a Timeline drawn from several schedules names each task's file too (item 9): one Unique ID
    # may stand in two of them
    return replace(doc, items=tuple(kept)), [
        f"{i.lane} · {i.name} ({item_when(i)}, {said.where(i)}"
        + (f", {i.file})" if i.file and not i.manual else ")")
        for i in omitted
    ]


# ── the ⤓ EXCEL side: the normalised list, with every parser decision alongside ─────────────


def onepager_tableset(
    doc: OnePagerDoc,
    window: Window | None = None,
    omitted: list[str] | tuple[str, ...] = (),
    extra_notes: Sequence[str] = (),
) -> TableSet:
    """The list — scoped to the date window when one is set, with the window and every item it
    left off stated in the Notes table (ADR-0527). A list read WITH the Unique-ID column
    (ADR-0545) carries each task's id in a last column — appended, so every column an older
    export had keeps its letter. LODESTAR 2.6 appends, after every other column, an empty
    "Unique ID" column for a list WITHOUT the column (it has no id to give) and a "Schedule"
    column: the FILE the task came from (``doc.source``, never a project title inside it).

    A document DERIVED from a schedule (LODESTAR 2.5, CONTRACT G34) has no sheet the operator
    saw, so no "Source row" column — its Unique ID is the task's identity — and one "<label>"
    column per selected field after the Unique ID, in selection order, a task's value read by
    the field's KEY (``None``, an empty cell, where the task holds none). This table has no
    complete column, and gains none. Its second table lists what the document did not draw
    under the document's own words (:func:`words`): a list's "Skipped rows" — a schedule skips
    no row, and its table is "Flagged tasks left out"."""
    ids = bool(doc.uid_column)
    said = words(doc.derived)
    sheet_row = said.row_column

    def extras(it: OnePagerItem) -> tuple[Cell, ...]:
        held = dict(it.extras)
        return tuple(held.get(key) or None for key, _label in doc.extra_fields)

    rows: tuple[tuple[Cell, ...], ...] = tuple(
        (
            it.lane,
            it.name,
            "Milestone" if it.milestone else "Activity",
            it.start.isoformat(),
            it.finish.isoformat(),
            # an item added by hand stands on no row of any sheet (LODESTAR 2.8, item 8)
            *((None if it.manual else it.row,) if sheet_row else ()),
            *((it.uid or None,) if ids else ()),
            *extras(it),
            *(() if ids else (None,)),
            # the FILE each task came from: a Timeline of several schedules names it per task
            # (LODESTAR 2.7, item 9); every other document's tasks are all of its one file
            it.file or doc.source,
        )
        for it in doc.items
    )
    head = (
        "Swimlane",
        "Item",
        "Type",
        "Start",
        "Finish",
        *(("Source row",) if sheet_row else ()),
        *(("Unique ID",) if ids else ()),
        *(label for _key, label in doc.extra_fields),
        # LODESTAR 2.6 (the operator's request of 2026-12-18): every task's Unique ID and the
        # FILE it came from — appended last, so every column an older export had keeps its
        # letter. A list read with its Unique-ID column already carries it above; a list without
        # one gets an empty "Unique ID" column here (it has no id to give)
        *(() if ids else ("Unique ID",)),
        "Schedule",
    )
    tables = [
        Table(f"One-Pager items — {doc.source}", head, rows),
        Table(
            said.left_out if said.schedule else "Skipped rows",
            ("Problem",),
            tuple((p,) for p in doc.problems) or (("none",),),
        ),
        Table(
            "Notes",
            ("Note",),
            tuple(
                (n,)
                for n in (
                    *extra_notes,
                    *doc.notes,
                    *_window_notes(
                        window,
                        omitted,
                        "off this workbook's One-Pager items table — each is named below",
                    ),
                )
            )
            or (("none",),),
        ),
    ]
    return TableSet("POLARIS² — One-Pager", tuple(tables))


def _window_notes(
    window: Window | None, omitted: list[str] | tuple[str, ...], off: str = "this workbook"
) -> list[str]:
    """The window's sentence and one ``left off (outside the window)`` line naming each item it
    leaves off — so ``off`` names where they are NOT (the One-Pager items table, E-13-X1, lead
    ruling R-195: the Notes name each one and the record carries it). The Compare workbook
    replaces the sentence with its own when handed the whole comparison (``full`` of
    :func:`~.onepager_compare.compare_tableset`, which its one program door always hands); a
    caller that hands none keeps the default, 2.4.0's words (E-13-X1 measured them false of the
    Timeline's workbook: its Notes name each item)."""
    if window is None:
        return []
    return [
        f"date window {window[0].isoformat()} to {window[1].isoformat()}: {len(omitted)} item(s) "
        f"wholly outside it left off the slide and {off}"
    ] + [f"left off (outside the window): {o}" for o in omitted]
