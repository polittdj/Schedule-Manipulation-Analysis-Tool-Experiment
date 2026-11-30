"""The One-Pager: an Excel list laid out as a swimlane timeline on ONE 16:9 slide.

The operator keeps a plain workbook — column A the swimlane name, column B the task or milestone
name, column C the **start** date, column D the **finish** date, column E **complete** (the layout
since 2026-09-29, ADR-0539: a row whose start and finish are the same day, or that carries only
one of them, is a **milestone**; otherwise it is an **activity**) — and wants the PowerPoint
one-pager that list implies: one tinted band per swimlane, a bar or diamond per row labelled with
its name and finish date, a month/year header with dotted month lines, a red line at today, and a
legend. The OLDER layout (ADR-0446/0524: C the date — a single date or an ``A - B`` range — and D
a status word) is still read, and a sheet in it is NAMED as such (:func:`detect_layout`). Since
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
two-digit year is 20xx; an Excel date typed into a General-formatted cell arrives as its serial
(``46310``) and is recognised by range. Anything else is a problem row, not a default.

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
import re
from collections.abc import Callable, Mapping, Sequence
from dataclasses import asdict, dataclass, field, replace
from typing import Any, Protocol

from schedule_forensics.reports.onepager_links import (
    Anchor,
    Grid,
    Link,
    Obstacle,
    PlacedLink,
    route_links,
)
from schedule_forensics.reports.tableset import Cell, Table, TableSet

# ── intake ────────────────────────────────────────────────────────────────────────────────────

#: Excel stores a date as days since 1899-12-30; a bare number in this range (1954..2119) in the
#: date column is one — the example workbook has two, typed into General-formatted cells.
_SERIAL_RE = re.compile(r"^\d{4,6}(?:\.\d+)?$")
_SERIAL_RANGE = (20000.0, 80000.0)
_EXCEL_EPOCH = dt.date(1899, 12, 30)
_MDY_RE = re.compile(r"^(\d{1,2})/(\d{1,2})/(\d{2}|\d{4})$")
_MY_RE = re.compile(r"^(\d{1,2})/(\d{4})$")
_ISO_RE = re.compile(r"^(\d{4})-(\d{1,2})-(\d{1,2})$")
#: Spelled-out forms a hand-typed cell may carry; ``%d``-less entries are month-only.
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
#: A heading that says its column holds DATES. A sheet whose column B is headed "Activity ID" and
#: whose column C is headed "Start" is a list WITHOUT the Unique-ID column — B is its name column
#: (the plan attack's counter-example: 2.1 drew it, so 2.2 must).
_DATE_HEAD_RE = re.compile(
    r"\b(?:start|begin|date|dates|finish|end|due|deadline|when|ecd|eta)\b", re.IGNORECASE
)
_UID_WHOLE_RE = re.compile(r"^([0-9]+)\.0+$")
_UID_FLOAT_RE = re.compile(r"^[0-9]+\.[0-9]+$")
#: Excel shows at most 15 significant digits; a decimal stored with more is a binary-float
#: artefact (``1.1`` is stored as ``1.1000000000000001``), never what was typed.
_UID_ARTEFACT_DIGITS = 16
#: The header row the page tells the operator to add when a sheet with no header reads as nothing.
UID_HEADER_TEXT = "Swimlane Name · Unique ID · Task · Start · Finish · Complete"
#: The sentence a sheet gets when its first row is NOT a header, no row of it could be read and
#: its columns have the shape of a Unique-ID list (a name in C, a date in D): without the header
#: the reader cannot tell column B's ids from task names, so it says how to settle it — never
#: guesses.
UID_REMEDY = (
    "no row could be read and the sheet's first row is not a header row — if column B holds each "
    f"task's Unique ID, make its first row {UID_HEADER_TEXT} (or download the template) so the "
    "other columns are read one to the right"
)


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


def _year(text: str) -> int:
    n = int(text)
    return n + 2000 if n < 100 else n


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


@dataclass(frozen=True)
class OnePagerItem:
    """One row of the list: a milestone when ``start == finish``, otherwise an activity.

    ``complete`` is the status column read by :func:`read_completion`: ``None`` when the sheet
    has no status column at all — which is not the same as ``False``, "the sheet says it is not
    complete". ``key`` is the item's stable identity for logic links (:func:`item_keys`); empty
    on an item built outside a parsed document, where the layout derives it on demand. ``uid`` is
    the row's Unique ID as the sheet gives it (:func:`uid_text`; ``""`` — the sheet has no such
    column, or the cell is blank). It is what the sheet SAYS, kept even when it repeats: whether
    it identifies the row is :func:`usable_uids`' to say, never this field's truthiness."""

    lane: str
    name: str
    start: dt.date
    finish: dt.date
    row: int
    complete: bool | None = None
    key: str = ""
    uid: str = ""

    @property
    def milestone(self) -> bool:
        return self.start == self.finish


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
    so ``status_column`` is F (E in the older layout)."""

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

    @property
    def completion(self) -> bool:
        """Whether the list carries a status column at all."""
        return any(it.complete is not None for it in self.items)


#: The sentence every surface (both pages, both Excel exports) states for a sheet read in the
#: older layout — so the operator sees WHICH reading a workbook got, never has to infer it.
OLDER_LAYOUT_NOTE = (
    "read as the OLDER layout — column C the date (one date, or a range such as "
    "04/20/2027 - 06/20/2027) and column D the status; the current layout is C start · D finish "
    "· E complete (download the template)"
)


def layout_notes(doc: OnePagerDoc) -> list[str]:
    """The sentence stating how the sheet's layout was read, when there is one."""
    return [doc.layout_note] if doc.layout_note else []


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
    """``(header row index, "")`` when the sheet declares a Unique-ID column — else ``(None,
    sentence)``, the sentence saying why a column B headed like one was NOT read as one (``""``
    when there is nothing to say). The rule (ADR-0545, as its plan attack left it):

    * the first row with content in A to C is a header (:func:`_is_header`) whose column-B cell,
      folded to letters and digits, is one of :data:`_UID_HEADS`; AND
    * that header's column C is not a date heading (:data:`_DATE_HEAD_RE`); AND
    * no other row's column C reads as a date — in a Unique-ID list C is the task's NAME.

    A sheet with no header row never has the column: position alone cannot tell an id in B from
    a task name (a whole number is a legal name), so a list without the header reads exactly as
    LODESTAR 2.1 read it. When every C under such a header is a date the sheet is plainly a list
    whose NAME column is headed "Activity ID", and nothing is said; when only some are, the
    sheet is read without the column and the rows that decided it are named."""
    content = [k for k, cells in enumerate(stripped) if any(cells[:3])]
    if not content or not _is_header(stripped[content[0]]):
        return None, ""
    at = content[0]
    head = [*stripped[at], "", "", ""]
    if re.sub(r"[^a-z0-9]", "", head[1].casefold()) not in _UID_HEADS:
        return None, ""
    if _DATE_HEAD_RE.search(head[2]):
        return None, ""
    filled = [k for k in content[1:] if len(stripped[k]) > 2 and stripped[k][2]]
    dated = [k for k in filled if parse_span(stripped[k][2]) is not None]
    if not dated:
        return at, ""
    if len(dated) == len(filled):
        return None, ""
    at_rows = _rows_text([numbers[k] if numbers is not None else k + 1 for k in dated])
    return None, (
        f"column B is headed “{head[1]}”, but {at_rows} of the sheet "
        f"hold{'s' if len(dated) == 1 else ''} a date in column C, where a list with a Unique ID "
        "column holds the task's name — read "
        "WITHOUT a Unique ID column (B the task, C its date); if column B is the Unique ID, "
        "correct column C on those rows"
    )


def has_uid_column(rows: Sequence[Sequence[str]]) -> bool:
    """Whether :func:`read_sheet` reads these rows as a list WITH the Unique-ID column — what
    the upload asks before it decides how many columns of the sheet to keep (A to F, or A to E
    as a list without the column always was)."""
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
    right, and every item takes its row's id (:func:`uid_text`)."""
    if numbers is not None and len(numbers) != len(rows):
        raise ValueError("one row number per row")
    stripped = [[c.strip() for c in row] for row in rows]
    uid_at, uid_note = _uid_header(stripped, numbers)
    uids: list[str] = []
    cols = _COLS
    if uid_at is not None:
        uids = [uid_text(row[1]) if len(row) > 1 else "" for row in stripped]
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
            if row_note:
                notes.append(row_note)
        else:
            span = parse_span(c)
            if span is None:
                problems.append(f"{where}: unreadable date “{c or '—'}” — skipped")
                continue
        start, finish = span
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
        items.append(OnePagerItem(lane, b, start, finish, i, complete, "", uid))
    sheet_notes = [uid_note] if uid_note else []
    if uid_at is not None:
        sheet_notes += _uid_notes(items, [*rows[uid_at], "", ""][1].strip())
    elif header is None and content and not items and _uid_shaped(stripped, content):
        sheet_notes.append(UID_REMEDY)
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


def _uid_notes(items: Sequence[OnePagerItem], head: str) -> list[str]:
    """What a list WITH the Unique-ID column says about the ids it read (ADR-0545): the rows
    whose cell is blank, in ONE note, and every id that sits on two different rows — both by row
    number, because such a row is followed by its swimlane and name (:func:`usable_uids`)."""
    if not items:
        return []
    blank = [it.row for it in items if not it.uid]
    if len(blank) == len(items):
        return [
            f"column B is headed “{head}” but holds no Unique ID on any row read — every row is "
            "followed by its swimlane and name"
        ]
    out: list[str] = []
    if blank:
        out.append(f"{_rows_text(blank)}: no Unique ID in column B — followed by swimlane and name")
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


def _uid_shaped(stripped: list[list[str]], content: Sequence[int]) -> bool:
    """Whether a sheet with no header has the shape of a Unique-ID list: on MORE THAN HALF of
    its rows, column C holds text that is not a date and the next filled cell (D, or E when D is
    blank) a date — the task's name, then its start or its finish. A workbook that is no list at
    all (a report dropped by mistake) has a few such rows at most and is told nothing about
    Unique IDs: the first rule here — ANY such row — spoke to six reports of the committed
    intake, where 21 to 31 of 763 rows have that shape (measured 2026-11-30)."""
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
X0, X1 = 112.0, 944.0  # the chart area
TITLE_Y, SUB_Y = 24.0, 35.0  # text baselines
YEAR_Y0, YEAR_Y1, MON_Y1 = 48.0, 60.0, 72.0
LANES_Y0 = 75.0
LEGEND_H, BOTTOM = 26.0, 10.0
LEGEND_Y0 = H - BOTTOM - LEGEND_H
LANES_Y1 = LEGEND_Y0 - 6.0
LANE_PAD, LANE_GAP = 2.5, 2.0
#: The data-date caption's baseline below the last swimlane band (ADR-0541; was 4.5): at 4.5 the
#: 6-pt caption's text box sat 0.66 pt INTO the last band on every render (measured in Chromium,
#: ADR-0540's review), its ink 0.09 pt clear; at 5.5 the box clears the band by 0.34 pt and the
#: ink by 1.09, the ink staying 0.5 pt above the legend rule (the box crosses that rule by 0.36).
TODAY_CAPTION_DY = 5.5
#: (row height, label size) floors, stepped down ONLY when the slide would otherwise overflow —
#: and the layout says so in its notes when it had to.
FLOORS = ((7.0, 5.0), (6.0, 4.6), (5.5, 4.2))
#: Past the last floor: still one slide, but the layout's notes say to split the list.
EMERGENCY = (3.6, 3.4)
BAR_F, MS_F = 0.68, 0.62  # bar height / diamond size as fractions of the row
CHAR_W = 0.52  # Calibri's average advance as a fraction of the font size (a safe over-estimate)
#: The advance of a MONOSPACE face — every glyph 0.6 em (IBM Plex Mono, measured in Chromium
#: against the vendored WOFF2 on 2026-10-01: 0.6000 on every sample; a generic ``monospace``
#: 0.602). LODESTAR paints the compare slide's summary strip, the NEW / REMOVED / DUPLICATE NAME
#: tags and every calendar-day delta in it (``lodestar_studio.css``), so text wrapped or sized at
#: :data:`CHAR_W` painted 15% wider than its box (ADR-0544). Every other face a painter uses —
#: Calibri in the .pptx, IBM Plex Sans (0.44 to 0.51 measured) on the page — is narrower, so what
#: fits at 0.6 fits everywhere.
MONO_CHAR_W = 0.6
LANE_COLORS = 10  # the size of the ``--lane-N`` token set / the .pptx print palette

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


def diamond_half(x: float, ms_w: float, x0: float, x1: float) -> float:
    """A diamond's half-width at ``x``: the slide's, clamped so it overhangs the chart's edges
    ``x0..x1`` by at most :data:`MS_OVERHANG` — and never under that overhang, so a diamond on
    the edge itself still shows (review F1)."""
    return max(MS_OVERHANG, min(ms_w / 2, x - x0 + MS_OVERHANG, x1 - x + MS_OVERHANG))


def mdy(d: dt.date) -> str:
    """``9/1/26`` — the compact US form the operator's own lists use."""
    return f"{d.month}/{d.day}/{d.year % 100:02d}"


def text_w(s: str, size: float, char_w: float = CHAR_W) -> float:
    """The width ``s`` takes at ``size`` pt in a face whose average advance is ``char_w`` em —
    :data:`CHAR_W` for the labels, :data:`MONO_CHAR_W` for text a painter sets in a monospace
    face."""
    return len(s) * size * char_w


def _lane_key(name: str) -> str:
    return re.sub(r"\s+", "", name).casefold()


def wrap(
    text: str, size: float, width: float, max_lines: int = 2, char_w: float = CHAR_W
) -> list[str]:
    """Word-wrap ``text`` to ``width`` at ``size`` pt — at most ``max_lines``, the last one
    ellipsised — in a face of average advance ``char_w`` (:func:`text_w`)."""
    lines: list[str] = []
    cur = ""
    for word in text.split():
        cand = f"{cur} {word}".strip()
        if cur and text_w(cand, size, char_w) > width:
            lines.append(cur)
            cur = word
        else:
            cur = cand
    if cur:
        lines.append(cur)
    if len(lines) > max_lines:
        lines = lines[:max_lines]
        keep = max(1, int(width / (size * char_w)) - 1)
        lines[-1] = lines[-1][:keep] + "…"
    return lines


def lane_name_pt(row_h: float, label_pt: float) -> float:
    """The swimlane name's size: the pre-ADR-0540 size at least, growing with the labels."""
    base = 7.5 if row_h >= 9 else 6.5
    return min(LANE_NAME_MAX, max(base, label_pt * 0.95))


def size_notes(
    fits: bool,
    row_h: float,
    label_pt: float,
    n_items: int,
    total_rows: int,
    n_lanes: int,
    what: str,
) -> list[str]:
    """The density sentences (unchanged since ADR-0446): only when the floors had to step down."""
    if not fits:
        return [
            f"This {what} does not fit one slide even at the smallest size ({total_rows} rows of "
            f"items across {n_lanes} swimlanes) — the lowest swimlanes run off the page. Split "
            f"the {'list' if what == 'list' else 'lists'} into two one-pagers."
        ]
    if row_h < FLOORS[-1][0]:
        return [
            f"Extremely dense {'one-pager' if what == 'list' else 'comparison'}: {n_items} items "
            f"in {total_rows} rows — labels at {label_pt:.1f} pt are too small to read "
            f"comfortably; consider splitting the {'list' if what == 'list' else 'lists'} into "
            "two one-pagers."
        ]
    if row_h < FLOORS[0][0]:
        return [
            f"Dense {'one-pager' if what == 'list' else 'comparison'}: {n_items} items across "
            f"{n_lanes} swimlanes — labels reduced to {label_pt:.1f} pt to fit one slide."
        ]
    return []


def fit_rows(
    pack: Callable[[float, float], dict[int, int]], avail: float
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
    percent under the pitch, and the pitch still fills the slide."""
    row_h = label_pt = 0.0
    fits = False
    for row_min, label_min in (*FLOORS, EMERGENCY):
        label_pt = max(label_min, LABEL_MAX)
        row_h = avail
        for _ in range(12):
            rows = pack(label_pt, row_h)
            nr = max(row_min, avail / max(1, sum(rows.values())))
            nl = max(label_min, min(label_pt, min(LABEL_MAX, nr * LABEL_F)))
            if abs(nr - row_h) < 0.05 and abs(nl - label_pt) < 0.05:
                break
            row_h, label_pt = nr, nl
        need = max(1, sum(pack(label_pt, row_h).values()))
        if need * row_h > avail + 0.01:  # the last pack asked for a row more: size down to it
            row_h = max(row_min, avail / need)
            need = max(1, sum(pack(label_pt, row_h).values()))
        fits = need * row_h <= avail + 0.01
        if fits:
            return max(row_h, avail / need), row_h, label_pt, True
    return row_h, row_h, label_pt, fits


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
    clipped: bool
    done: bool
    done_x: float | None
    done_r: float
    #: the item's stable identity (:func:`item_keys`) — what a logic link and the page's
    #: click-to-select name it by
    key: str = ""
    #: a milestone's own diamond size — the slide's, clamped to the chart's edges (ADR-0540
    #: review F1); ``0`` for a bar
    ms: float = 0.0
    #: ``"item"`` for a task or milestone, ``"risk"`` for a row of the risk register (ADR-0544): a
    #: risk is a single moment (``x0 == x1``, ``milestone``) drawn as a TRIANGLE in the colour of
    #: ``prob`` (high / medium / low / unknown), its ``impact`` text set after the label in that
    #: colour (``impact +30 cal d``, or the register's own words)
    kind: str = "item"
    prob: str = ""
    impact: str = ""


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


@dataclass(frozen=True)
class LegendEntry:
    kind: str  # activity | milestone | today | lane
    label: str
    x: float
    y: float
    w: float
    color: int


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
    only an item WHOLLY outside it is omitted — and the caller names every one of those."""
    kept = [i for i in items if overlaps(i.start, i.finish, window)]
    omitted = [i for i in items if not overlaps(i.start, i.finish, window)]
    return kept, omitted


def window_text(window: Window) -> str:
    return f"{mdy(window[0])} \u2013 {mdy(window[1])}"


def item_when(it: OnePagerItem) -> str:
    return mdy(it.finish) if it.milestone else f"{mdy(it.start)} to {mdy(it.finish)}"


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
    return months, years, month_pt


def plot_window(
    lo: dt.date, hi: dt.date, today: dt.date, window: Window | None
) -> tuple[dt.date, dt.date, str]:
    """``(t0, t1, today_note)`` — the plotted span ``[t0, t1)``. Without a window: whole months
    around the data, widened to the data date when it is within ~6 months of it (ADR-0446).
    With one: exactly the window, and the data date is drawn only when it falls inside it.

    ``today`` is the slide's DATA DATE — the operator's own when one is set, else the
    computer's date (ADR-0541) — and every sentence names it as such."""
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


_PackRow = tuple[
    OnePagerItem, int, float, float, str, float, bool, bool, str, float, float | None, float
]
#: Column D's check (ADR-0526): a disc this fraction of the label size in radius, drawn BESIDE the
#: shape on its label's side — never on the bar — with this gap before the label text. The SAME
#: mark and proportions as the One-Pager COMPARE (``reports.onepager_compare.DONE_F``).
DONE_F, DONE_GAP = 0.55, 1.5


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
) -> Layout:
    """Place every item on the slide. Raises ``ValueError`` with nothing to place.

    ``risks`` (ADR-0544) are the register's rows the caller scoped to the window: each is packed
    into its swimlane's rows by its date like a milestone — a swimlane the list does not carry gets
    a band of its own, named in the notes — and drawn as a triangle in its probability's colour
    with ``risk_impacts[key]`` (its impact text) after its label. A risk is never a link's end.

    With a ``window`` (ADR-0527) the timescale is exactly that window; the caller has already left
    off the items wholly outside it (:func:`window_items`), and an item running past an edge is
    drawn cut at that edge — its label keeps its true finish date and the notes name it.

    ``links`` are the operator's logic links (ADR-0539), routed over the placed items
    (:func:`~schedule_forensics.reports.onepager_links.route_links`); ``names`` labels every
    item key for them (defaults to the items' own) and ``absent`` gives the reason for a key that
    is in the list but not on this slide. ``status_column`` is the letter the legend's check
    names (E, D for a sheet in the older layout, ``""`` unsaid).

    The rows FILL the slide (ADR-0540) and the slide is laid out ONCE: the links are routed over
    the placed items by the Console rule (ADR-0543) — shafts under the items, heads and tags over
    them — so a link never moves an item, and every link whose two ends are on the slide is
    drawn."""
    if not items and not risks:
        raise ValueError("nothing to lay out")
    items = keyed(items)
    if window is not None:
        outside = [i for i in items if not overlaps(i.start, i.finish, window)]
        if outside:
            raise ValueError(f"{len(outside)} item(s) lie wholly outside the window")
        if any(not window[0] <= r.date <= window[1] for r in risks):
            raise ValueError("a risk lies outside the window")
    notes: list[str] = []
    # a risk packs as a milestone of its lane: a synthetic item at its date, keyed by the
    # register's own key (never an item's), remembered here so its placement is marked a risk
    risk_of: dict[str, RiskLike] = {r.key: r for r in risks}
    impacts = dict(risk_impacts or {})
    all_items = [
        *items,
        *(OnePagerItem(r.lane, r.name, r.date, r.date, r.row, None, r.key) for r in risks),
    ]
    risk_lanes = {_lane_key(i.lane) for i in items}
    # swimlanes in first-seen order; spacing/case variants of one name merge, and say so
    lane_of: dict[str, int] = {}
    lane_names: list[str] = []
    merged: dict[int, list[str]] = {}
    for it in all_items:
        key = _lane_key(it.lane)
        if key not in lane_of:
            lane_of[key] = len(lane_names)
            lane_names.append(it.lane)
            if key not in risk_lanes:
                notes.append(
                    f"swimlane “{it.lane}” is named only in the risk register — drawn as a band of "
                    "its own, holding its risks alone"
                )
        elif it.lane != lane_names[lane_of[key]] and it.lane not in merged.setdefault(
            lane_of[key], []
        ):
            merged[lane_of[key]].append(it.lane)
            notes.append(
                f"swimlane “{it.lane}” merged into “{lane_names[lane_of[key]]}” "
                "(same name, different spacing or case)"
            )
    if risks and items:
        lo_i, hi_i = min(i.start for i in items), max(i.finish for i in items)
        far = [r for r in risks if r.date < lo_i or r.date > hi_i]
        if far and window is None:
            notes.append(
                f"{len(far)} risk(s) dated outside the list's own span ({mdy(lo_i)} to "
                f"{mdy(hi_i)}) widen the timescale: "
                + "; ".join(f"{r.name} ({mdy(r.date)})" for r in far)
            )
    items = all_items
    # the window: whole months, and today when it is anywhere near the data — or the operator's
    lo = min(i.start for i in items)
    hi = max(i.finish for i in items)
    t0, t1, today_note = plot_window(lo, hi, today, window)
    total = (t1 - t0).days
    if window is not None:
        cut = [i for i in items if i.start < window[0] or i.finish > window[1]]
        if cut:
            notes.append(
                f"{len(cut)} item(s) run past the date window's edge and are drawn cut at it — "
                "each label keeps its true finish date: "
                + "; ".join(f"{i.name} ({item_when(i)})" for i in cut)
            )
    by_lane: dict[int, list[OnePagerItem]] = {}
    for it in items:
        by_lane.setdefault(lane_of[_lane_key(it.lane)], []).append(it)
    n_lanes = len(lane_names)
    labels = dict(names) if names is not None else {}
    for it in items:
        if it.key not in risk_of:
            labels.setdefault(it.key, item_label(it))

    x1, lanes_max = X1, LANES_Y1

    def x_of(d: dt.date) -> float:
        return X0 + (d - t0).days / total * (x1 - X0)

    def pack(lane_items: list[OnePagerItem], label_pt: float, row_h: float) -> list[_PackRow]:
        """First-fit rows: an item takes the first row whose last extent ends before its own
        (bar or diamond PLUS its label) begins. Labels sit right of the item, inside a bar
        wide and tall enough to hold them, or left of it when the right edge has no room."""
        out: list[_PackRow] = []
        row_end: list[float] = []
        g = min(row_h, GLYPH_MAX)
        ms_w, bar_h = g * MS_F, g * BAR_F
        done_r = label_pt * DONE_F
        for it in sorted(lane_items, key=lambda i: (i.start, i.finish, i.row)):
            xs, xe = x_of(it.start), x_of(it.finish)
            risk = risk_of.get(it.key)
            if risk is not None:
                label = risk_label(risk)
                impact = impacts.get(it.key, "")
                lw = text_w(label, label_pt) + (
                    text_w(f" {impact}", label_pt, MONO_CHAR_W) if impact else 0.0
                )
            else:
                label = f"{it.name} ({mdy(it.finish)})"
                lw = text_w(label, label_pt)
            inside = clipped = False
            done = it.complete is True
            chk = 2 * done_r + DONE_GAP if done else 0.0
            done_x: float | None = None
            if it.milestone:
                left, right = xs - ms_w / 2, xs + ms_w / 2
            else:
                xe = max(xe, xs + 3)
                if window is not None:  # cut at the window's edges (a no-op for an inside bar)
                    xs, xe = max(xs, X0), min(xe, x1)
                    if xe - xs < 3:  # keep the 3-pt floor INSIDE the chart
                        xs, xe = (xs, xs + 3) if xs + 3 <= x1 else (xe - 3, xe)
                left, right = xs, xe
                # a complete item's label stays outside: its check sits beside the bar
                inside = not done and lw + 4 <= xe - xs and bar_h >= label_pt
            if inside:
                anchor, lx, ext0, ext1 = "start", xs + 2, left, right
            else:
                anchor, lx, ext0, ext1 = "start", right + 3 + chk, left, right + 3 + chk + lw
                done_x = right + 3 + done_r if done else None
                if ext1 > x1 + 1:
                    anchor, lx, ext0, ext1 = "end", left - 3 - chk, left - 3 - chk - lw, right
                    done_x = left - 3 - done_r if done else None
                    if ext0 < X0 - 1:
                        clipped = True
                        ext0 = X0
            row = next((r for r, end in enumerate(row_end) if end + 4 <= ext0), None)
            if row is None:
                row = len(row_end)
                row_end.append(ext1)
            else:
                row_end[row] = ext1
            out.append(
                (
                    it,
                    row,
                    xs,
                    xs if it.milestone else xe,
                    anchor,
                    lx,
                    inside,
                    clipped,
                    label,
                    lw,
                    done_x,
                    done_r,
                )
            )
        return out

    def rows_at(label_pt: float, row_h: float) -> dict[int, int]:
        return {
            li: 1 + max(p[1] for p in pack(by_lane[li], label_pt, row_h)) for li in range(n_lanes)
        }

    avail = (lanes_max - LANES_Y0) - n_lanes * 2 * LANE_PAD - (n_lanes - 1) * LANE_GAP
    row_h, glyph_h, label_pt, fits = fit_rows(rows_at, avail)
    glyph_h = min(glyph_h, GLYPH_MAX)
    bar_h, ms_w = glyph_h * BAR_F, glyph_h * MS_F
    packed = {li: pack(by_lane[li], label_pt, glyph_h) for li in range(n_lanes)}
    rows = {li: 1 + max(p[1] for p in packed[li]) for li in range(n_lanes)}
    total_rows = sum(rows.values())
    notes += size_notes(fits, row_h, label_pt, len(items), total_rows, n_lanes, "list")
    # lanes top-down
    lanes: list[Lane] = []
    placed: list[Placed] = []
    y = LANES_Y0
    col_w = LANE_COL_X1 - LANE_COL_X0 - 10
    for li in range(n_lanes):
        h = rows[li] * row_h + 2 * LANE_PAD
        pt = lane_name_pt(row_h, label_pt)
        lines = wrap(lane_names[li], pt, col_w)
        while len(lines) * pt * 1.2 > h - 1 and pt > 4.5:  # a one-row lane cannot hold two
            pt -= 0.5
            lines = wrap(lane_names[li], pt, col_w)
        lanes.append(
            Lane(
                lane_names[li],
                lines,
                pt,
                li,
                y,
                y + h,
                rows[li],
                li % LANE_COLORS,
                merged.get(li, []),
            )
        )
        for p in packed[li]:
            it, row, xs, xe, anchor, lx, inside, clipped, label, lw, done_x, done_r = p
            cy = y + LANE_PAD + row * row_h + row_h / 2
            placed.append(
                Placed(
                    it.name,
                    li,
                    row,
                    it.milestone,
                    it.start.isoformat(),
                    it.finish.isoformat(),
                    xs,
                    xe,
                    cy,
                    label,
                    lx,
                    anchor,
                    lw,
                    inside,
                    clipped,
                    done_x is not None,
                    done_x,
                    done_r,
                    it.key,
                    ms=2 * diamond_half(xs, ms_w, X0, x1) if it.milestone else 0.0,
                    kind="risk" if it.key in risk_of else "item",
                    prob=risk_prob(risk_of[it.key].prob) if it.key in risk_of else "",
                    impact=impacts.get(it.key, "") if it.key in risk_of else "",
                )
            )
        y += h + LANE_GAP
    lanes_y1 = y - LANE_GAP
    real_items = [i for i in items if i.key not in risk_of]
    drawn, link_notes = _logic(
        real_items, placed, ms_w, row_h, lanes_max, window, links, labels, absent
    )
    # the header: a dotted line per month, a letter or abbreviation as room allows, year bands
    months, years, month_pt = timescale(t0, t1, X0, x1, window is not None)
    # today: the DD line spans header + lanes; its dated caption sits in the gap below the lanes
    today_x = None if today_note else x_of(today)
    tl_anchor = "end" if today_x is not None and today_x > x1 - 110 else "start"
    tl_x = (today_x or X0) + (-3 if tl_anchor == "end" else 3)
    # the legend: symbols first, then one chip per swimlane; two rows at most, shrinking to fit
    legend: list[LegendEntry] = []
    legend_pt = 6.5
    entries: list[tuple[str, str, int]] = [
        ("activity", "Activity (start \u2013 finish)", -1),
        ("milestone", "Milestone (date)", -1),
        *(
            [("done", complete_legend(status_label([status_column])), -1)]
            if any(i.complete is not None for i in items)
            else []
        ),
        ("today", f"Data date ({mdy(today)})", -1),
        *risk_legend_entries(placed),
        *([("link", link_legend(drawn), -1)] if drawn else []),
    ] + [("lane", ln.name, ln.color) for ln in lanes]
    for _ in range(3):
        legend = []
        x = X0 - 4
        row = 0
        for kind, lab, color in entries:
            w = 12 + text_w(lab, legend_pt) + 10
            if x + w > X1 and x > X0 - 4:
                row += 1
                x = X0 - 4
            legend.append(
                LegendEntry(kind, lab, x, LEGEND_Y0 + 6 + row * (legend_pt + 4.5), w, color)
            )
            x += w
        if row <= 1:
            break
        legend_pt -= 0.75
    return Layout(
        W,
        H,
        title,
        subtitle,
        TITLE_Y,
        SUB_Y,
        X0,
        x1,
        YEAR_Y0,
        YEAR_Y1,
        MON_Y1,
        LANES_Y0,
        lanes_y1,
        LANE_COL_X0,
        LANE_COL_X1,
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
        legend,
        LEGEND_Y0,
        legend_pt,
        notes,
        drawn,
        link_notes,
        status_label([status_column]),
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
    behind the fewest)."""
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
        obstacles.append(Obstacle(p.key, p.y, left, right, (name,)))
        it = by_key.get(p.key)
        if it is not None and p.key not in anchors:
            anchors[p.key] = Anchor(left, right, p.y, it.start, it.finish)
    grid = Grid(row_h, tuple(obstacles), limit, window)
    return route_links(links, anchors, labels, grid, absent)


def layout_json(layout: Layout) -> dict[str, Any]:
    """The layout as the JSON the page hands ``onepager.js`` (dataclasses -> plain dicts)."""
    return asdict(layout)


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
    (the operator set a data date, ADR-0541) the subtitle says both: "Prepared" on the data date
    would be a false statement on the slide. ``risks`` is how many of the register's risks the
    slide draws (ADR-0544) — named only when there are any."""
    ms = sum(i.milestone for i in doc.items)
    made = today if prepared is None else prepared
    return (
        f"Prepared {made.isoformat()} · "
        + (f"data date {today.isoformat()} · " if made != today else "")
        + (f"window {window_text(window)} · " if window is not None else "")
        + f"{len(doc.items)} items · {layout_lanes} swimlanes · "
        f"{ms} milestones · {len(doc.items) - ms} activities"
        + (f" · {risks} risk{'s' if risks != 1 else ''}" if risks else "")
    )


def windowed_doc(doc: OnePagerDoc, window: Window | None) -> tuple[OnePagerDoc, list[str]]:
    """``(doc, omitted)``: the document scoped to the window — its items only those touching it —
    and one sentence per item left off. Without a window the document itself, unchanged."""
    if window is None:
        return doc, []
    kept, omitted = window_items(doc.items, window)
    return replace(doc, items=tuple(kept)), [
        f"{i.lane} · {i.name} ({item_when(i)}, row {i.row})" for i in omitted
    ]


# ── the ⤓ EXCEL side: the normalised list, with every parser decision alongside ─────────────


def onepager_tableset(
    doc: OnePagerDoc,
    window: Window | None = None,
    omitted: list[str] | tuple[str, ...] = (),
    extra_notes: Sequence[str] = (),
) -> TableSet:
    """The list — scoped to the date window when one is set, with the window and every item it
    left off stated in the Notes table (ADR-0527)."""
    rows: tuple[tuple[Cell, ...], ...] = tuple(
        (
            it.lane,
            it.name,
            "Milestone" if it.milestone else "Activity",
            it.start.isoformat(),
            it.finish.isoformat(),
            it.row,
        )
        for it in doc.items
    )
    tables = [
        Table(
            f"One-Pager items — {doc.source}",
            ("Swimlane", "Item", "Type", "Start", "Finish", "Source row"),
            rows,
        ),
        Table("Skipped rows", ("Problem",), tuple((p,) for p in doc.problems) or (("none",),)),
        Table(
            "Notes",
            ("Note",),
            tuple((n,) for n in (*extra_notes, *doc.notes, *_window_notes(window, omitted)))
            or (("none",),),
        ),
    ]
    return TableSet("POLARIS² — One-Pager", tuple(tables))


def _window_notes(window: Window | None, omitted: list[str] | tuple[str, ...]) -> list[str]:
    if window is None:
        return []
    return [
        f"date window {window[0].isoformat()} to {window[1].isoformat()}: {len(omitted)} item(s) "
        "wholly outside it left off the slide and this workbook"
    ] + [f"left off (outside the window): {o}" for o in omitted]
