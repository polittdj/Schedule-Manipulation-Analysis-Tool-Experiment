"""The timeline's CHOSEN rows (LODESTAR 2.10): up to three, each a unit and the way it is written.

This is the choice as DATA: what the analyst asked for, for ONE slide (the Timeline or Compare).
A :class:`Timescale` is always one the box can make: one to three rows, the longest unit first,
no unit twice. The usual timeline, years over months, is no choice at all: ``None``
(:func:`choose`), so it is never a step of the log and never a key of a record.

A row is held as two fixed words, a unit and a form (``("months", "short")``), never as the
example a reader sees (``Jan``): a spreadsheet that retypes ``1/4`` or drops the mark of ``'27``
cannot change it. :data:`UNITS` is the ONE table of the words people read.

A fiscal year runs October 1 to September 30 and is named for the year it ends in (the operator,
2026-12-24): :data:`FISCAL_FIRST_MONTH` is the one place that says so. Months, weeks and days are
always calendar ones, so ``fiscal`` changes only years, half years and quarters.

Pure and std-lib only, so ``LODESTAR.pyz`` carries it verbatim.
"""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass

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
    "fiscal": "October to September (fiscal years): FY2027 ends September 30, 2027",
}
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


def row_word(row: Row) -> str:
    """A row as a form and a workbook write it: ``months:short``."""
    return f"{row[0]}:{row[1]}"


def read_row(word: str) -> Row | None:
    """:func:`row_word` read back, or ``None`` when ``word`` is no row's."""
    unit, _colon, form = word.partition(":")
    return (unit, form) if known(unit, form) else None
