"""The timeline's CHOSEN rows (LODESTAR 2.10): up to three, each a unit and the way it is written.

**The choice, as data.** A :class:`Timescale` is always one the box can make: one to three rows,
the longest unit first, no unit twice. The usual timeline, years over months, is no choice at all:
``None`` (:func:`choose`), so it is never a step of the log and never a key of a record.

A row is held as two fixed words, a unit and a form (``("months", "short")``), never as the
example a reader sees (``Jan``): a spreadsheet that retypes ``1/4`` or drops the mark of ``'27``
cannot change it. :data:`UNITS` is the ONE table of the words people read.

A fiscal year runs October 1 to September 30 and is named for the year it ends in (the operator,
2026-12-24): :data:`FISCAL_FIRST_MONTH` is the one place that says so. Months, weeks and days are
always calendar ones, so ``fiscal`` changes only years, half years and quarters.

**The choice, laid out.** :func:`timescaled` is a pass over the FINISHED pages of a slide. It sets
``tiers``, ``year_y0``, ``year_y1``, the header's part of ``today_gaps`` and ``notes``, and nothing
else: no bar, row or swimlane moves. With no choice it is not run, and the usual timeline
(``onepager.timescale``) is what it was. The rules (lead A195's rulings R-A195-1 to -15, -27 to
-29, -34):

* The rows share the usual strip, y 48 to 72 (:data:`SLOTS`). ``x`` is the bars' own formula.
* A row is WRITTEN, or it is not there. Every WHOLE band's label fits its own band with
  :data:`AIR` either side, in the widest face of the painters; else a smaller size, then the next
  shorter form is tried; else the row is left out, and the notes say so. A band the slide's edge
  cuts never costs a row its place. One form a row, one answer a deck. No row at all: the usual
  timeline.
* A fiscal year always says FY. The TOP row carries its year itself. Where the data-date marker
  leaves no room for a name with its year, that ONE band is written without it (``H1``), if a band
  beside it says its year: between "H2 FY26" and "H2 FY27" it can be one only (R-A195-27). So is
  a half year, a quarter or a month that the slide's edge cuts too short for its whole name; one
  too short for any name, or beside a band whose year the marker took, is blank, and the notes say
  so (R-A195-34). Years
  are never cut so: the whole row takes ``FY27``, and a year the edge cuts may stay blank. A bare
  quarter or half year stands only under a year whose name shows. A bare day number needs a
  Months row, else ``1/4``. Two digits name a year only when every year on the slide is 2000 to
  2068.
* Years, half years, quarters and months are named in the middle of their band. A week's label
  stands just right of its own line and a day's label ON it: every bar ends at the START of its
  finish day (R-A194-2), so the bar of a task that finishes on the 8th ends at the "8".
* A week starts on Sunday. One the slide's left edge cuts has no label: its Sunday is not there.

Everything a painter needs comes finished in a :class:`Tier`. Std-lib only, so ``LODESTAR.pyz``
carries it verbatim.
"""

from __future__ import annotations

import datetime as dt
from collections.abc import Iterable, Iterator, Sequence
from dataclasses import dataclass, replace
from functools import lru_cache
from typing import TYPE_CHECKING, TypeVar

from schedule_forensics.reports import onepager_metrics as om
from schedule_forensics.reports.onepager import (
    CHART_GAP,
    MON_Y1,
    TODAY_MARK_HALF,
    YEAR_LABEL_PT,
    YEAR_LABEL_TRACK,
    YEAR_MARK_GAP,
    YEAR_Y0,
    YEAR_Y1,
    line_gaps,
)

if TYPE_CHECKING:
    from schedule_forensics.reports.onepager import Layout
    from schedule_forensics.reports.onepager_compare import CompareLayout

#: ``unit -> (its name, {form: an example of it})``: the units longest first (the order the rows
#: stand in, from the top) and each unit's forms, longest first. Weeks start on Sunday, and January
#: 3, 2027 is one.
UNITS: dict[str, tuple[str, dict[str, str]]] = {
    "years": ("Years", {"long": "2027", "short": "'27"}),
    "halves": ("Half years", {"long": "1st Half", "short": "H1"}),
    "quarters": ("Quarters", {"long": "Qtr 1", "short": "Q1"}),
    "months": ("Months", {"long": "January", "short": "Jan", "letter": "J"}),
    "weeks": ("Weeks", {"long": "Jan 3", "short": "1/3"}),
    "days": ("Days", {"long": "Mon 4", "short": "4"}),
}
#: The first month of a fiscal year: October. No other start is offered anywhere (R-A195-15).
FISCAL_FIRST_MONTH = 10
#: How the years run: the word a form, a record and a workbook hold, and what people read.
YEARS_RUN: dict[str, str] = {
    "calendar": "January to December (calendar years)",
    "fiscal": "October to September (fiscal years)",
}
#: What a fiscal year is named for, said under the box's list while they are chosen.
FISCAL_NAMED = "FY2027 ends September 30, 2027."
#: The most rows a timeline has.
MOST_ROWS = 3

Row = tuple[str, str]


def known(unit: object, form: object) -> bool:
    """Whether ``unit`` and ``form`` are two words of :data:`UNITS`."""
    return (
        isinstance(unit, str) and isinstance(form, str) and unit in UNITS and form in UNITS[unit][1]
    )


def problem(rows: Iterable[Row]) -> str:
    """What is wrong with ``rows`` in any order, as a sentence without its full stop; ``""`` when
    they can be a timeline's."""
    held = list(rows)
    if not held:
        return "A timeline shows at least one row"
    if len(held) > MOST_ROWS:
        return f"A timeline shows at most {MOST_ROWS} rows"
    if not all(known(unit, form) for unit, form in held):
        return "A row is not one of the timeline's"
    units = [unit for unit, _form in held]
    for unit, (name, _forms) in UNITS.items():
        if units.count(unit) > 1:
            return f"{name} are chosen for two rows, and a unit stands in one"
    return ""


@dataclass(frozen=True)
class Timescale:
    """One slide's timeline: ``rows``, one to three ``(unit, form)`` pairs of :data:`UNITS` with
    the longest unit first, and whether its years are ``fiscal``. Anything else is a
    ``ValueError``, so no session, layout or painter ever holds a timeline that cannot be."""

    rows: tuple[Row, ...]
    fiscal: bool = False

    def __post_init__(self) -> None:
        if wrong := problem(self.rows):
            raise ValueError(wrong)
        if self.rows != _longest_first(self.rows):
            raise ValueError("The longest unit stands on top")
        if not isinstance(self.fiscal, bool):
            raise ValueError("Years are calendar or fiscal")

    @property
    def years(self) -> str:
        """How the years run, by its word in :data:`YEARS_RUN`."""
        return "fiscal" if self.fiscal else "calendar"


def _longest_first(rows: Iterable[Row]) -> tuple[Row, ...]:
    order = list(UNITS)
    return tuple(sorted(rows, key=lambda row: order.index(row[0])))


#: The usual timeline, drawn while nothing is chosen: ``2027`` over ``Jan``, calendar years.
USUAL = Timescale((("years", "long"), ("months", "short")))


def choose(rows: Iterable[Row], fiscal: bool) -> Timescale | None:
    """The choice of ``rows``, whatever order they were picked in, or ``None`` when it is the
    :data:`USUAL` timeline. A ``ValueError`` says what cannot be (:func:`problem`)."""
    picked = tuple(rows)
    if wrong := problem(picked):
        raise ValueError(wrong)
    made = Timescale(_longest_first(picked), fiscal)
    return None if made == USUAL else made


@dataclass(frozen=True)
class RefusedChoice:
    """A choice the box was refused: the ``page`` it was sent from, the sentence ``said``, and what
    its lists were set to, so that one of them can be put right (R-A195-32). ``rows`` by their
    words from the top list, ``""`` for none; ``None``, also for ``years``: not sent, or no word of
    the list's."""

    page: str
    said: str
    rows: tuple[str | None, ...]
    years: str | None


def row_word(row: Row) -> str:
    """A row as a form and a workbook write it: ``months:short``."""
    return f"{row[0]}:{row[1]}"


def read_row(word: str) -> Row | None:
    """:func:`row_word` read back, or ``None`` when ``word`` is no row's."""
    unit, _colon, form = word.partition(":")
    return (unit, form) if known(unit, form) else None


def row_offers(fiscal: bool) -> list[tuple[str, str]]:
    """What a row can show, for a list: ``(row_word, what people read)``, longest first:
    ``("quarters:long", "Quarters: Qtr 1")``. A fiscal year's example says FY, as the slide does."""
    return [
        (
            row_word((unit, form)),
            f"{name}: {'FY' + example.lstrip(chr(39)) if fiscal and unit == 'years' else example}",
        )
        for unit, (name, forms) in UNITS.items()
        for form, example in forms.items()
    ]


# ── the calendar ─────────────────────────────────────────────────────────────────────────────

#: The months in each unit that is made of months.
_SPAN = {"years": 12, "halves": 6, "quarters": 3, "months": 1}
#: The most days one band of each unit holds.
_LONGEST = {"years": 366, "halves": 184, "quarters": 92, "months": 31, "weeks": 7, "days": 1}


def _month(index: int) -> dt.date:
    """The first day of month ``index``, counted from January of year 0."""
    return dt.date(index // 12, index % 12 + 1, 1)


def unit_bands(
    t0: dt.date, t1: dt.date, unit: str, fiscal: bool
) -> Iterator[tuple[dt.date, dt.date, bool]]:
    """Every band of ``unit`` that touches ``[t0, t1)``, in order: ``(its first day on the slide,
    the first day after it, whether that first day is the band's own)``. The day after may lie
    past the slide."""
    if unit in _SPAN:
        span = _SPAN[unit]
        first = FISCAL_FIRST_MONTH if fiscal and unit != "months" else 1
        at = t0.year * 12 + t0.month - 1
        at -= (t0.month - first) % span
        # counted in months, so a fiscal year that began before the calendar does is no error
        shown, own = t0, at >= 12 and _month(at) == t0
        while shown < t1:
            at += span
            yield shown, _month(at), own
            shown, own = _month(at), True
        return
    step = 7 if unit == "weeks" else 1
    back = t0.isoweekday() % 7 if unit == "weeks" else 0
    shown, own, after = t0, back == 0, t0 + dt.timedelta(days=step - back)
    while shown < t1:
        yield shown, after, own
        shown, own, after = after, True, after + dt.timedelta(days=step)


def fiscal_year(d: dt.date) -> int:
    """The fiscal year ``d`` lies in: the one it ends in."""
    return d.year + (d.month >= FISCAL_FIRST_MONTH)


# ── what a band is called ────────────────────────────────────────────────────────────────────


@dataclass(frozen=True)
class _Voice:
    """How a row speaks: whether its years are fiscal; whether it is the TOP row, which carries
    the year itself; whether a Months row stands above it; whether two digits name a year."""

    fiscal: bool
    top: bool
    months: bool
    two: bool

    def year(self, d: dt.date, short: bool, fiscal: bool) -> str:
        """The year of ``d``: four digits, or two where they name one year only."""
        y = fiscal_year(d) if fiscal else d.year
        if short and self.two:
            return f"{'FY' if fiscal else chr(39)}{y % 100:02d}"
        return f"{'FY' if fiscal else ''}{y:04d}"

    def name(self, d: dt.date, unit: str, form: str) -> str:
        """What the band of ``unit`` that ``d`` lies in is called (a week's or a day's: the one
        that starts on ``d``)."""
        short = form != "long"
        if unit == "years":
            return self.year(d, short, self.fiscal)
        if unit in ("halves", "quarters"):
            first = FISCAL_FIRST_MONTH if self.fiscal else 1
            n = (d.month - first) % 12 // _SPAN[unit] + 1
            if unit == "halves":
                word = f"H{n}" if short else ("1st Half", "2nd Half")[n - 1]
            else:
                word = f"Q{n}" if short else f"Qtr {n}"
            return f"{word} {self.year(d, short, self.fiscal)}" if self.top else word
        month = _MONTHS[d.month - 1]
        if unit == "months":
            word = month if form == "long" else month[:3] if form == "short" else month[0]
            return f"{word} {self.year(d, short, False)}" if self.top else word
        numbers = f"{d.month}/{d.day}"
        if self.top:
            numbers += f"/{self.year(d, True, False).lstrip(chr(39))}"
        if unit == "weeks":
            if short:
                return numbers
            return f"{month[:3]} {d.day}" + (f", {self.year(d, True, False)}" if self.top else "")
        number = str(d.day) if self.months and not self.top else numbers
        return number if short else f"{_DAYS[d.weekday()]} {number}"

    def yearless(self, d: dt.date, unit: str, form: str) -> list[str]:
        """What a top row's band of ``d`` is called without its year: in the row's own form, then
        in each shorter one. A year has no such name."""
        every = list(UNITS[unit][1])
        plain = replace(self, top=False, months=False)
        return [plain.name(d, unit, f) for f in every[every.index(form) :] if unit != "years"]

    def forms(self, unit: str, form: str) -> list[str]:
        """The forms to try, the chosen one first. Two digits that would not name one year are
        never tried; one letter cannot carry a year, so a top row chosen as ``J`` reads
        ``Jan '27``."""
        every = list(UNITS[unit][1])
        if unit == "years" and not self.two:
            every = ["long"]
        if unit == "months" and self.top:
            every = ["long", "short"]
        return every[every.index(form) :] if form in every else every[-1:]


#: In the calendar's own words, never the computer's language settings.
_MONTHS = (
    "January",
    "February",
    "March",
    "April",
    "May",
    "June",
    "July",
    "August",
    "September",
    "October",
    "November",
    "December",
)
_DAYS = ("Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun")


# ── the rows' places and sizes ───────────────────────────────────────────────────────────────


@dataclass(frozen=True)
class Size:
    """A row's type: ``pt`` and ``track`` on the page (a monospace face), ``export_pt`` in the
    PowerPoint and the PDF; ``bold`` in all three (the top row, R-A195-12)."""

    pt: float
    track: float
    export_pt: float
    bold: bool


#: The usual year row's type, in bold; the usual month row's two sizes; and with three rows 6 pt,
#: then for a lower row the smallest in use, 5.5 (R-A195-11).
_YEAR_SIZE = Size(YEAR_LABEL_PT, YEAR_LABEL_TRACK, 8.0, True)
_MONTH_SIZES = (Size(6.5, 0.0, 6.5, False), Size(5.5, 0.0, 5.5, False))
_SMALL_TOP = Size(6.0, 0.0, 6.0, True)
_SMALL_SIZES = (Size(6.0, 0.0, 6.0, False), Size(5.5, 0.0, 5.5, False))


@dataclass(frozen=True)
class Slot:
    """A row's place: its top, its foot and the sizes its labels may have, largest first."""

    y0: float
    y1: float
    sizes: tuple[Size, ...]


#: By the number of rows drawn (R-A195-1), all of them inside the usual strip. The top row of one
#: or two is in the usual size where it has room, else in the top size of three: without that, a
#: row left out would push out the one above it, which had room beside it.
SLOTS: dict[int, tuple[Slot, ...]] = {
    1: (Slot(YEAR_Y1, MON_Y1, (_YEAR_SIZE, _SMALL_TOP)),),
    2: (
        Slot(YEAR_Y0, YEAR_Y1, (_YEAR_SIZE, _SMALL_TOP)),
        Slot(YEAR_Y1, MON_Y1, _MONTH_SIZES),
    ),
    3: (
        Slot(YEAR_Y0, YEAR_Y0 + 8, (_SMALL_TOP,)),
        Slot(YEAR_Y0 + 8, YEAR_Y0 + 16, _SMALL_SIZES),
        Slot(YEAR_Y0 + 16, MON_Y1, _SMALL_SIZES),
    ),
}
#: Air either side of a label inside its band, in points.
AIR = 1.0
#: A band as wide as its label and the air, to the last digit, has room for it: without this a
#: limit said in days would hold from some first days and not from others (R-A195-29).
_SAME = 1e-6
#: What a top-row label keeps from the data-date marker's line: its head, and the air a year
#: label has always kept from that.
MARK_CLEAR = TODAY_MARK_HALF + YEAR_MARK_GAP
#: Every painter centres a row's label: its baseline is this far under the row's middle, in em.
_BASE_F = 0.35


def label_w(text: str, size: Size) -> float:
    """A label's width in the wider of the page's monospace face (as wide in bold) and the
    exports' Helvetica in the row's own weight."""
    face = om.HELVETICA_BOLD if size.bold else om.HELVETICA
    page = om.text_width(text, size.pt, om.MONO, track=size.track)
    return max(page, om.text_width(text, size.export_pt, face))


# ── what the painters are given ──────────────────────────────────────────────────────────────


@dataclass(frozen=True)
class TierBand:
    """One band as drawn: its visible part ``x0`` to ``x1``, and its label at ``label_x`` (what
    that is, the row's ``anchor`` says); ``None``: no label. ``shade``: 0 and 1 in turn. ``why``
    it has no label, one of :data:`WHY`; ``""``: it has one."""

    x0: float
    x1: float
    label: str
    label_x: float | None
    label_w: float
    shade: int
    why: str = ""


#: Why a band has no label: it is too narrow; its week began before the slide does; its label
#: would stand over the swimlane names; the data-date marker is in the way; no year over it; the
#: slide's edge cuts it, a period of the top row, too short; and so cut, it has room for a name
#: without its year, but the marker has taken the year beside it that such a name needs.
WHY = ("narrow", "cut", "names", "marker", "year", "edge", "alone")
#: The units the last two of them are said of. A year the edge cuts keeps its own rule, a week is
#: named by its Sunday, and a day is never cut (R-A195-34).
_EDGE_UNITS = ("halves", "quarters", "months")


@dataclass(frozen=True)
class Tier:
    """One row as every painter draws it. ``said`` is what the slide's foot calls it. ``base`` is
    its labels' baseline on the page; a label's ``label_x`` is its middle or its ``start``
    (``anchor``). ``lines`` are finished ``(x, y0, y1)`` strokes in ``style`` (``solid``,
    ``header`` or ``dotted``): no painter works out where one stops. ``rule`` is the hairline
    ``(x0, x1, y)`` that parts the row from the one above it; the top row has none."""

    unit: str
    form: str
    said: str
    y0: float
    y1: float
    base: float
    pt: float
    track: float
    export_pt: float
    bold: bool
    anchor: str
    style: str
    bands: tuple[TierBand, ...]
    lines: tuple[tuple[float, float, float], ...]
    rule: tuple[float, float, float] | None


@dataclass(frozen=True)
class Axis:
    """One page's time axis: ``[t0, t1)`` over ``x0`` to ``x1``, and the data-date line."""

    t0: dt.date
    t1: dt.date
    x0: float
    x1: float
    today_x: float | None

    @property
    def days(self) -> int:
        return (self.t1 - self.t0).days

    def x(self, d: dt.date) -> float:
        """The bars' own formula, held to the chart."""
        return min(self.x0 + (d - self.t0).days / self.days * (self.x1 - self.x0), self.x1)


# ── one row ──────────────────────────────────────────────────────────────────────────────────


def _beside_marker(x0: float, x1: float, width: float, mark: float | None) -> float | None:
    """Where a label ``width`` wide is centred in the band ``x0`` to ``x1``: its middle, or the
    nearer side of the data-date marker with room for it; ``None``: neither side has."""
    mid = (x0 + x1) / 2
    clear = width / 2 + MARK_CLEAR
    if mark is None or abs(mid - mark) >= clear:
        return mid
    sides = [
        c
        for c in (mark - clear, mark + clear)
        if c - width / 2 >= x0 + AIR and c + width / 2 <= x1 - AIR
    ]
    return min(sides, key=lambda c: abs(c - mid)) if sides else None


@dataclass(frozen=True)
class _Try:
    """A row in one form and one size: its bands, and what is wrong with it. ``written``: every
    whole band has room for its label, and one label at least shows. ``clear``: the data-date
    marker took no label away, and no year from one."""

    form: str
    size: Size
    bands: tuple[TierBand, ...]
    written: bool
    clear: bool


def _place(
    axis: Axis, unit: str, x0: float, x1: float, width: float, own: bool, mark: float | None
) -> tuple[float | None, str]:
    """Where a label ``width`` wide stands in its band ``x0`` to ``x1``, or ``None`` and which of
    :data:`WHY` it is. ``own``: the band's first day is on the slide."""
    if x1 - x0 < width + 2 * AIR - _SAME:
        return None, "narrow"
    if unit == "days":
        # past the chart's left edge a label has the gap beside the swimlane names, no more: a
        # long one on the slide's first day has no place, and that one day may stay blank
        if x0 - width / 2 < axis.x0 - CHART_GAP:
            return None, "names"
        taken = mark is not None and abs(x0 - mark) < width / 2 + MARK_CLEAR
        return (None, "marker") if taken else (x0, "")
    if unit == "weeks":
        at = x0 + AIR
        if not own:
            return None, "cut"
        taken = mark is not None and at - MARK_CLEAR < mark < at + width + MARK_CLEAR
        return (None, "marker") if taken else (at, "")
    beside = _beside_marker(x0, x1, width, mark)
    return beside, "marker" if beside is None else ""


def _try(axis: Axis, unit: str, form: str, size: Size, voice: _Voice, over: Tier | None) -> _Try:
    bands: list[TierBand] = []
    days: list[dt.date] = []
    written = True
    mark = axis.today_x if voice.top else None
    for n, (day, after, own) in enumerate(unit_bands(axis.t0, axis.t1, unit, voice.fiscal)):
        x0, x1 = axis.x(day), axis.x(after)
        text = voice.name(day, unit, form)
        width = label_w(text, size)
        at, why = _place(axis, unit, x0, x1, width, own, mark)
        if why == "narrow" and own and after <= axis.t1:
            written = False
        elif why == "narrow" and voice.top and unit in _EDGE_UNITS:
            why = "edge"
        if not (why or voice.top or unit not in ("halves", "quarters")) and not _named(
            over, (x0 + x1) / 2
        ):
            at, why = None, "year"
        bands.append(TierBand(x0, x1, "" if at is None else text, at, width, n % 2, why))
        days.append(day)
    lost = [n for n, b in enumerate(bands) if b.why == "marker"]
    short = [n for n, b in enumerate(bands) if b.why in ("marker", "edge")]
    beside = {n for n in short if any(b.label for b in bands[max(0, n - 1) : n + 2])}
    for n in sorted(beside):  # every label there is so far says its year
        for text in voice.yearless(days[n], unit, form):
            width = label_w(text, size)
            at, why = _place(axis, unit, bands[n].x0, bands[n].x1, width, True, mark)
            if at is not None:
                bands[n] = replace(bands[n], label=text, label_x=at, label_w=width, why=why)
                break
            if why == "marker":  # the edge leaves room for this name, and the marker stands there
                bands[n] = replace(bands[n], why=why)
    for n in (n for n in short if n not in beside and bands[n].why == "edge"):
        b, plain = bands[n], voice.yearless(days[n], unit, form)
        if any(b.x1 - b.x0 >= label_w(text, size) + 2 * AIR - _SAME for text in plain):
            bands[n] = replace(b, why="alone")
    return _Try(form, size, tuple(bands), written and any(b.label for b in bands), not lost)


def _named(over: Tier | None, x: float) -> bool:
    """Whether the TOP row's band over ``x`` shows its name, and with it the year."""
    return over is not None and any(b.x0 <= x <= b.x1 and b.label for b in over.bands)


def _best(
    axis: Axis, unit: str, form: str, slot: Slot, voice: _Voice, over: Tier | None
) -> _Try | None:
    """The row in the first form, and in it the first size, that has room; where the data-date
    marker takes a label, or the year of one, from that, in the next shorter form of that size
    that loses none, if one does. ``None``: no form has room."""
    # by count alone: a slide may span years 2 to 9998, and three million days are never listed
    if axis.days // _LONGEST[unit] * 2 * AIR > axis.x1 - axis.x0:
        return None
    forms = voice.forms(unit, form)
    for n, f in enumerate(forms):
        for size in slot.sizes:
            got = _try(axis, unit, f, size, voice, over)
            if not got.written:
                continue
            if got.clear:
                return got
            shorter = (_try(axis, unit, g, size, voice, over) for g in forms[n + 1 :])
            return next((t for t in shorter if t.written and t.clear), got)
    return None


# ── the rows together ────────────────────────────────────────────────────────────────────────


def _two_digits(axis: Axis, fiscal: bool) -> bool:
    """Whether every year the slide's rows may say is 2000 to 2068: calendar ones, and fiscal ones
    where the years are ``fiscal``."""
    ends = (axis.t0, axis.t1 - dt.timedelta(days=1))
    years = [d.year for d in ends] + [fiscal_year(d) for d in ends if fiscal]
    return all(2000 <= y <= 2068 for y in years)


def _rows(axis: Axis, rows: Sequence[Row], fiscal: bool) -> tuple[list[Tier], list[str]]:
    """``(the rows, the units that cannot be written)`` with ALL of ``rows`` in the strip."""
    two = _two_digits(axis, fiscal)
    out: list[Tier] = []
    failed: list[str] = []
    for n, ((unit, form), slot) in enumerate(zip(rows, SLOTS[len(rows)], strict=True)):
        months = any(t.unit == "months" for t in out)
        voice = _Voice(fiscal, not out, months, two)
        got = _best(axis, unit, form, slot, voice, out[0] if out else None)
        if got is None:
            failed.append(unit)
            continue
        out.append(
            Tier(
                unit,
                got.form,
                _said(unit, fiscal, not out),
                slot.y0,
                slot.y1,
                (slot.y0 + slot.y1) / 2 + _BASE_F * got.size.pt,
                got.size.pt,
                got.size.track,
                got.size.export_pt,
                got.size.bold,
                "start" if unit == "weeks" else "middle",
                "solid" if not out else "dotted" if n == len(rows) - 1 else "header",
                got.bands,
                (),
                None if not out else (axis.x0, axis.x1, slot.y0),
            )
        )
    return out, failed


def _drawn(axis: Axis, choice: Timescale) -> tuple[list[Tier], list[str]]:
    """``(the rows drawn, the units left out, longest first)``. The finest row that cannot be
    written goes first; with one row fewer the others are laid out again, in their larger type."""
    rows = choice.rows
    left: list[str] = []
    while rows:
        got, failed = _rows(axis, rows, choice.fiscal)
        if not failed:
            return got, left
        left.insert(0, failed[-1])
        rows = tuple(r for r in rows if r[0] != failed[-1])
    return [], left


def label_boxes(tiers: Sequence[Tier]) -> list[tuple[float, float, float, float]]:
    """Every label as ``(x0, x1, y0, y1)``: it holds the whole height of its row."""
    out = []
    for t in tiers:
        for b in t.bands:
            if b.label_x is not None:
                left = b.label_x - (b.label_w / 2 if t.anchor == "middle" else 0.0)
                out.append((left, left + b.label_w, t.y0, t.y1))
    return out


def _stroked(tiers: Sequence[Tier], foot: float) -> list[Tier]:
    """The rows with their strokes, one at each band's left edge (and one at the chart's end, the
    top row's): the TOP row's run down the slide, the BOTTOM row's from its own row down, a
    middle row's stay in its row. A stroke stops for the height of a row whose label it would
    cross: weeks do not nest in months, and a day's label stands on its line (R-A195-14)."""
    out = []
    held = label_boxes(tiers)
    for t in tiers:
        end = t.y1 if t.style == "header" else foot
        lines = []
        for x in [b.x0 for b in t.bands] + ([t.bands[-1].x1] if t is tiers[0] else []):
            y = t.y0
            for x0, x1, y0, y1 in held:
                if y0 >= y and y1 <= end and x0 - 0.5 < x < x1 + 0.5:
                    if y0 > y:
                        lines.append((x, y, y0))
                    y = y1
            if end > y:
                lines.append((x, y, end))
        out.append(replace(t, lines=tuple(lines)))
    return out


# ── the pass over the finished pages ─────────────────────────────────────────────────────────

_PageT = TypeVar("_PageT", bound="Layout | CompareLayout")


def axis_of(page: Layout | CompareLayout) -> Axis:
    """A page's time axis. Every page of a deck has the same one."""
    return Axis(
        dt.date.fromisoformat(page.t0),
        dt.date.fromisoformat(page.t1),
        page.x0,
        page.x1,
        page.today_x,
    )


def timescaled(pages: Sequence[_PageT], choice: Timescale | None) -> tuple[_PageT, ...]:
    """``pages`` with ``choice``'s rows in their strip, one answer for all of them: only
    ``tiers``, ``year_y0``, ``year_y1``, the header's part of ``today_gaps`` and ``notes`` are
    set. No choice: the pages themselves."""
    if choice is None:
        return tuple(pages)
    axis = axis_of(pages[0])
    rows, left = _drawn(axis, choice)
    notes = _notes(axis, choice, rows, left)
    out: list[_PageT] = []
    for page in pages:
        said = [*page.notes, *notes.values()]
        if not rows:
            out.append(replace(page, notes=said))
            continue
        body = [gap for gap in page.today_gaps if gap[1] > MON_Y1]
        out.append(
            replace(
                page,
                tiers=_stroked(rows, page.lanes_y1),
                year_y0=rows[0].y0,
                year_y1=rows[-1].y0,
                today_gaps=[*line_gaps(page.today_x, label_boxes(rows)), *body],
                notes=said,
            )
        )
    return tuple(out)


# ── what is said about it ────────────────────────────────────────────────────────────────────


def _said(unit: str, fiscal: bool, top: bool) -> str:
    """What the foot of the exported slide calls a row. How the years run is said once, on the
    row that says a year."""
    name = UNITS[unit][0].lower()
    if not (fiscal and top) or unit not in ("years", "halves", "quarters"):
        return name
    runs = f"({_MONTHS[FISCAL_FIRST_MONTH - 1]} to {_MONTHS[FISCAL_FIRST_MONTH - 2]})"
    return f"fiscal years {runs}" if unit == "years" else f"{name} of the fiscal year {runs}"


def _list(words: Sequence[str]) -> str:
    return words[0] if len(words) == 1 else f"{', '.join(words[:-1])} and {words[-1]}"


def rows_said(tiers: Sequence[Tier]) -> str:
    """The rows drawn, for the foot of the exported slide: ``fiscal years (October to September),
    quarters and months``."""
    return _list([t.said for t in tiers])


def months_said(page: Layout | CompareLayout) -> str:
    """The slide's first and last month, for the page's headline: ``October 2025 to March 2029``."""
    axis = axis_of(page)
    ends = (axis.t0, axis.t1 - dt.timedelta(days=1))
    return " to ".join(dict.fromkeys(f"{_MONTHS[d.month - 1]} {d.year:04d}" for d in ends))


#: Under this many days a length is said in days, else in months and years.
_IN_DAYS = 200


def _most_days(months: int) -> int:
    """The most days ``months`` months in a row can have."""
    return max((_month(at + months) - _month(at)).days for at in range(2024 * 12, 2028 * 12))


def _covers(axis: Axis) -> str:
    """How long the slide is, rounded UP to a month: ``11 years and 5 months``, ``92 days``."""
    if axis.days < _IN_DAYS:
        return "1 day" if axis.days == 1 else f"{axis.days} days"
    t0, t1 = axis.t0, axis.t1
    months = (t1.year - t0.year) * 12 + t1.month - t0.month + (t1.day > t0.day)
    if months < 24:
        return f"{months} months"
    years, rest = divmod(months, 12)
    return f"{years} years" + (f" and {rest} month{'s' if rest > 1 else ''}" if rest else "")


def _limit(days: int) -> str:
    """A limit in days, rounded DOWN to what every slide of that length keeps: ``10 years``."""
    if days < _IN_DAYS:
        return "1 day" if days == 1 else f"{days} days"
    months = days // 31
    while _most_days(months + 1) <= days:
        months += 1
    return f"{months} months" if months < 24 else f"{months // 12} years"


def _longest(axis: Axis, choice: Timescale, unit: str, form: str) -> tuple[int, str]:
    """``(the most days a slide this wide can have and still draw "unit" in "form", its rows as
    "choice" has them, an example of the form)``: whatever day it starts on, every whole band has
    room for its label, in this row and, in their shortest form, in each row above it. Without
    those the row would stand on top itself and need the year (R-A195-28)."""
    place = [u for u, _f in choice.rows].index(unit)
    two, sizes = _two_digits(axis, choice.fiscal), SLOTS[len(choice.rows)]
    most, example = [], ""
    for n, (u, picked) in enumerate(choice.rows[: place + 1]):
        months = any(v == "months" for v, _f in choice.rows[:n])
        voice = _Voice(choice.fiscal, n == 0, months, two)
        # what the row would write for it, or the shortest a row above may go to
        f = voice.forms(u, form)[0] if u == unit else voice.forms(u, picked)[-1]
        points = _points_a_day(u, f, sizes[n].sizes[-1], voice)
        most.append(int((axis.x1 - axis.x0) / points + _SAME))
        example = voice.name(_example(u, choice), u, f)
    return min(most), example


@lru_cache(maxsize=256)
def _points_a_day(unit: str, form: str, size: Size, voice: _Voice) -> float:
    """The points a day must have for every band of ``unit`` to hold its label, whichever they
    are: the most any band of four years, a leap year among them, asks for."""
    return max(
        (label_w(voice.name(day, unit, form), size) + 2 * AIR) / (after - day).days
        for day, after, own in unit_bands(
            dt.date(2024, 1, 1), dt.date(2028, 1, 1), unit, voice.fiscal
        )
        if own
    )


def _example(unit: str, choice: Timescale) -> dt.date:
    """The day a unit's example is of, as in :data:`UNITS`: 2027's first Sunday, its first Monday,
    January, or the first day of the year the rows speak of."""
    if unit in ("weeks", "days"):
        return dt.date(2027, 1, 3 if unit == "weeks" else 4)
    if choice.fiscal and unit in ("halves", "quarters"):
        return dt.date(2026, FISCAL_FIRST_MONTH, 1)
    return dt.date(2027, 1, 1)


def timescale_notes(page: Layout | CompareLayout, choice: Timescale | None) -> dict[str, str]:
    """What the slide could not show as ``choice`` asked: each row written shorter, the rows left
    out, and what fits, by the unit each speaks of (the first one left out, for them all).
    ``page`` is any page of the slide, with the choice laid out or not. The page's notes and the
    box that takes the choice both say these."""
    if choice is None:
        return {}
    axis = axis_of(page)
    return _notes(axis, choice, *_drawn(axis, choice))


#: What the notes say of a band without a name, by :data:`WHY`.
_AT_THE_LINE = "the red data-date line leaves no room for {them}."
_AT_THE_EDGE = ("the slide's edge cuts it too short.", "the slide's edges cut them too short.")
_NO_YEAR_BESIDE = (
    "A shorter name needs a year beside it, and the red data-date line has taken that year."
)
_OVER_NAMES = "it would stand over the swimlane names."


def _notes(
    axis: Axis, choice: Timescale, rows: Sequence[Tier], left: Sequence[str]
) -> dict[str, str]:
    wanted = dict(choice.rows)
    out = {}
    for n, t in enumerate(rows):
        name = UNITS[t.unit][0].lower()
        forms = list(UNITS[t.unit][1])
        said = []
        if forms.index(t.form) > forms.index(wanted[t.unit]):
            said = [f"{name} are written {_written(t)}.", _why_shorter(axis, choice, t.unit)]
        blank = _nameless(rows, n)
        if blank and not said:
            said = [f"{name} are shown, but {blank[0]}", *blank[1:]]
        elif blank:
            said += [blank[0][0].upper() + blank[0][1:], *blank[1:]]
        if said:
            out[t.unit] = f"Timeline: {' '.join(said)}"
    if left:
        out[left[0]] = _left_out(axis, choice, rows, left)
    return out


def _written(row: Tier) -> str:
    """How a row is written, by its first name that is whole; one letter is said, not shown: a
    fiscal year's first month is an "O" (R-A195-29)."""
    if row.form == "letter":
        return "as one letter"
    # the one of most parts: a name beside the data-date marker may lack its year ("1/3/27", "1/3")
    names = [b.label for b in row.bands if b.label]
    return f"“{max(names, key=lambda name: name.count(' ') + name.count('/'))}”"


def _why_shorter(axis: Axis, choice: Timescale, unit: str) -> str:
    """Why a row is not in the form it was picked in: the slide is too long for it; or it is one
    day, whose longer name would reach too far left; or the data-date marker is in the way."""
    most, example = _longest(axis, choice, unit, dict(choice.rows)[unit])
    if axis.days > most:
        return f"“{example}” fits a slide of up to {_limit(most)}."
    if axis.days == 1:
        return "The longer form would stand over the swimlane names."
    return "The longer form has no room beside the red data-date line."


def _nameless(rows: Sequence[Tier], n: int) -> list[str]:
    """What is said of the bands of a drawn row without a name: those at the data-date marker
    (never more than two, for a label with its year is wider than the marker), those the slide's
    edge cuts too short (it has two), the units under them that go without a year, and a first
    day."""
    row = rows[n]
    line = [b for b in row.bands if b.why == "marker"]
    edge = [b for b in row.bands if b.why in ("edge", "alone")]
    out = []
    if line:
        out.append(
            f"{'one has' if len(line) == 1 else 'two have'} no name: "
            + _AT_THE_LINE.format(them="it" if len(line) == 1 else "them")
        )
    if edge:
        one = len(edge) == 1
        first, more = ("one has", "Another has") if one else ("two have", "Two more have")
        out.append(f"{more if line else first} no name: {_AT_THE_EDGE[not one]}")
        out += [_NO_YEAR_BESIDE] if any(b.why == "alone" for b in edge) else []
    taken = [*line, *edge]
    under = [
        UNITS[t.unit][0].lower()
        for t in rows[n + 1 :]
        if any(
            b.why == "year" and any(a.x0 <= (b.x0 + b.x1) / 2 <= a.x1 for a in taken)
            for b in t.bands
        )
    ]
    if under:
        them = "it" if len(taken) == 1 else "them"
        out.append(f"The {_list(under)} under {them} have none either.")
    if any(b.why == "names" for b in row.bands):
        out.append(f"{'The' if out else 'the'} first has no name: {_OVER_NAMES}")
    return out


def _left_out(axis: Axis, choice: Timescale, rows: Sequence[Tier], left: Sequence[str]) -> str:
    """One note for the rows left out: how long the slide is, how long it may be for each, the
    finest coarser unit that fits, and the way to have them where only the year is missing."""
    names = _list([UNITS[u][0].lower() for u in left])
    out = [
        f"Timeline: {names} are not shown" + ("." if rows else ", so the usual timeline is drawn.")
    ]
    limits, other, long = [], [], []
    for unit in left:
        shortest = list(UNITS[unit][1])[-1]
        name = UNITS[unit][0]
        # the picked form's limit and the shortest's, once where they are one and the same
        said: dict[int, str] = {}
        for form in (dict(choice.rows)[unit], shortest):
            most, example = _longest(axis, choice, unit, form)
            said.setdefault(most, example)
        if axis.days > most:
            parts = [f"written “{e}” up to {_limit(days)}" for days, e in said.items()]
            limits.append(f"{name} {', and '.join(parts)}.".replace("” up", "” fit up", 1))
            long.append(unit)
        else:
            other += _why_missing(axis, choice, rows, unit)
    if limits:
        out += [f"This slide covers {_covers(axis)}.", *limits]
    out += dict.fromkeys(other)
    fits = _finest_that_fits(axis, choice, rows, left[0]) if limits else ""
    if fits:
        out.append(f"{UNITS[fits][0]} fit.")
    return " ".join([*out, *_with_years(axis, choice, long)])


def _why_missing(axis: Axis, choice: Timescale, rows: Sequence[Tier], unit: str) -> list[str]:
    """Why a row is not drawn on a slide that is not too long for it: none of its bands can say
    its name, each for a reason of its own (:data:`WHY`)."""
    order = list(UNITS)
    above = [t for t in rows if order.index(t.unit) < order.index(unit)]
    months = any(t.unit == "months" for t in above)
    voice = _Voice(choice.fiscal, not above, months, _two_digits(axis, choice.fiscal))
    size = SLOTS[len(choice.rows)][len(above)].sizes[-1]
    form = voice.forms(unit, list(UNITS[unit][1])[-1])[0]
    got = _try(axis, unit, form, size, voice, above[0] if above else None)
    whys = [b.why for b in got.bands if b.why]
    out = []
    if unit == "weeks" and set(whys) == {"cut"}:
        out.append("No week starts on this slide: a week starts on Sunday.")
    if "names" in whys:
        out.append(f"The first day has no room for its name: {_OVER_NAMES}")
    if "marker" in whys:
        them = "a name" if whys.count("marker") == 1 else "their names"
        out.append(f"{_AT_THE_LINE[0].upper()}{_AT_THE_LINE[1:].format(them=them)}")
    return out or [f"None of the {UNITS[unit][0].lower()} on this slide has room for its name."]


def _with_years(axis: Axis, choice: Timescale, long: Sequence[str]) -> list[str]:
    """What to do where rows the slide is too ``long`` for are missing only because no row above
    them carries the year (R-A195-28): with Years above them they are drawn. A choice of three
    rows has no list free, so its finest gives way."""
    if any(u == "years" for u, _f in choice.rows):
        return []
    held = choice.rows[: MOST_ROWS - 1]
    trial = Timescale((("years", "long"), *held), choice.fiscal)
    drawn = [t.unit for t in _drawn(axis, trial)[0]]
    names = [UNITS[u][0] for u in long if u in drawn]
    if not names:
        return []
    words = _list([names[0], *(n.lower() for n in names[1:])])
    gone = [UNITS[u][0].lower() for u, _f in choice.rows[MOST_ROWS - 1 :]]
    place = f", in place of {gone[0]}" if gone else ""
    return [
        f"{words} are missing only because no row above them carries the year. "
        f"Show Years above them{place}."
    ]


def _finest_that_fits(axis: Axis, choice: Timescale, rows: Sequence[Tier], unit: str) -> str:
    """The finest unit longer than ``unit`` that is drawn, or would be beside what is drawn."""
    held = {t.unit: dict(choice.rows)[t.unit] for t in rows}
    longer = list(UNITS)[: list(UNITS).index(unit)]
    for u in reversed(longer):
        if u in held:
            return u
        trial = _longest_first([*held.items(), (u, "long")])
        if len(trial) <= MOST_ROWS and not _rows(axis, trial, choice.fiscal)[1]:
            return u
    return ""
